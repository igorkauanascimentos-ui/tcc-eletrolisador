"""Gera os dados da tela "Funciona?" (painel/prova.html): as estratégias sobre os mesmos dias de 2025.

Não tem conta nova de controle: chama controlador/comparar.py (resumo e avaliar), o mesmo código que
produz a Tabela 3 do TCC. Antes de salvar, confere os totais do ano contra a Tabela 3 e para se não bater.

Uso (cerca de 5 minutos, por causa do ótimo):
    python painel/gerar_comparacao.py      -> painel/dados/comparacao.js
"""
import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from controlador import anual as AN                 # noqa: E402
from controlador import comparar as CM              # noqa: E402
from controlador import contexto as X               # noqa: E402
from controlador import decisao as D                # noqa: E402
from controlador import modelo as M                 # noqa: E402
from controlador import premissas as K              # noqa: E402
from controlador import regras as R                 # noqa: E402
from planta_virtual import planta as PL             # noqa: E402

SAIDA = RAIZ / "painel" / "dados" / "comparacao.js"

# Tabela 3 do TCC, margem do ano em milhares de reais. Serve só de conferência.
TABELA_3 = {
    "A": {"ingênua": 118, "escalonada": 155, "controlador": 422, "ótimo": 431},
    "B": {"ingênua": -789, "escalonada": -962, "controlador": 718, "ótimo": 925},
}


def _hora_a_hora(contextos, cargas):
    """Consumo (kW) e margem acumulada (R$) ao fim de cada hora, pela mesma avaliação do total."""
    consumo = [round(sum(next(o for o in M.TABELA[s] if o.carga == c[s]).consumo_kw for s in ("A", "BC")))
               for c in cargas]
    acumulada = [round(CM.avaliar(contextos[: h + 1], cargas[: h + 1])["margem_r"]) for h in range(len(cargas))]
    return consumo, acumulada


def _estrategia(contextos, cargas):
    r = CM.avaliar(contextos, cargas)
    consumo, acumulada = _hora_a_hora(contextos, cargas)
    return {"margem": round(r["margem_r"]), "h2": round(r["h2_kg"], 1), "partidas": r["partidas"],
            "consumo": consumo, "acumulada": acumulada}


def _dias(cenario):
    """(data, contextos reais, contextos previstos, potência grátis por hora, PLD por hora), como em anual.rodar."""
    if cenario == "A":
        dias = AN._por_dia(AN._ler_ou_baixar_sol(), "data_hora")
        for d in sorted(dias):
            hs = dias[d]
            if len(hs) != 24:
                continue
            real = [X.ctx_a(PL.potencia_solar_kw(float(x["real_w_m2"]))) for x in hs]
            prev = [X.ctx_a(PL.potencia_solar_kw(float(x["previsao_w_m2"]))) for x in hs]
            yield d, real, prev, [round(c.gratis_kw) for c in real], None
    else:
        dias = AN._por_dia(AN._ler_b(), "data_hora")
        datas = sorted(dias)
        for i, d in enumerate(datas):
            hs = dias[d]
            if len(hs) != 24:
                continue
            ant = hs if i == 0 else dias[datas[i - 1]]
            real = [X.ctx_b(float(x["corte_kw"]), float(x["pld_r_mwh"]), int(x["data_hora"][11:13])) for x in hs]
            prev = [X.ctx_b(float(a["corte_kw"]), float(x["pld_r_mwh"]), int(x["data_hora"][11:13]))
                    for a, x in zip(ant, hs)]
            yield d, real, prev, [round(c.gratis_kw) for c in real], [round(float(x["pld_r_mwh"])) for x in hs]


def cenario(nome):
    D._CACHE_G.clear()
    totais = {}
    dias = []
    for data, real, prev, gratis, pld in _dias(nome):
        tabela, cargas = CM.resumo(real, prev)
        for t in tabela:
            totais[t["estrategia"]] = totais.get(t["estrategia"], 0) + t["margem_r"]
        dia = {"data": data, "gratis": gratis, "e": {k: _estrategia(real, v) for k, v in cargas.items()}}
        if pld is not None:
            dia["pld"] = pld
        dias.append(dia)
        if len(dias) % 60 == 0:
            print(f"  {nome}: {len(dias)} dias", flush=True)
    fixo = K.CUSTO_DEMANDA_ANUAL_R if nome == "B" else 0
    ano = {k: round((v - fixo) / 1000) for k, v in totais.items()}
    if ano != TABELA_3[nome]:
        sys.exit(f"cenário {nome}: o ano deu {ano} e a Tabela 3 diz {TABELA_3[nome]}. Nada foi salvo.")
    print(f"  {nome}: confere com a Tabela 3 {ano}")
    return {"ano": ano, "dias": dias}


def problemas():
    """28/04 com os eventos de malha/simular.py. Cargas do controlador: CSVs gravados pela malha.
    A regra ingênua recebe o mesmo sol e fica parada nas mesmas horas de falha."""
    dia = PL.ler_dia(RAIZ / "dados_demo" / "dia_A_2025-04-28.csv")
    casos = [
        ("nuvem", "Nuvem das 11h às 13h", "O sol real cai para 30% e a previsão não avisa.", {11: .3, 12: .3, 13: .3}, ()),
        ("falha_sensor", "Sensor de corrente fora, 10h às 12h", "O programa do sensor é derrubado. O controlador para as pilhas.", {}, (10, 11, 12)),
        ("falha_clp", "CLP fora, 10h às 12h", "O programa do CLP é derrubado. As horas ficam sem decisão e as pilhas paradas.", {}, (10, 11, 12)),
    ]
    saida = []
    for chave, titulo, texto, fator, fora in casos:
        with open(RAIZ / "dados_demo" / f"malha_A_{chave}.csv", encoding="utf-8", newline="") as f:
            linhas = list(csv.DictReader(f, delimiter=";"))
        ctx = [X.ctx_a(PL.potencia_solar_kw(h.irradiacao_w_m2) * fator.get(h.hora, 1)) for h in dia]
        ctrl = [{"A": float(l["carga_A_aplicada"]), "BC": float(l["carga_BC_aplicada"])} for l in linhas]
        ing = [{"A": 0.0, "BC": 0.0} if h in fora else R.ingenua(c) for h, c in enumerate(ctx)]
        saida.append({"chave": chave, "data": "2025-04-28", "titulo": titulo, "texto": texto,
                      "gratis": [round(c.gratis_kw) for c in ctx],
                      "e": {"ingênua": _estrategia(ctx, ing), "controlador": _estrategia(ctx, ctrl)}})
    return saida


if __name__ == "__main__":
    dados = {"preco_h2": K.PRECO_H2_R_KG, "partida_uv": round(K.DESG_PARTIDA_V * 1e6),
             "A": cenario("A"), "B": cenario("B"), "problemas": problemas()}
    texto = "// Gerado por painel/gerar_comparacao.py. Tudo aqui é resultado de simulação.\nwindow.COMPARACAO = "
    SAIDA.write_text(texto + json.dumps(dados, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"salvo em {SAIDA} ({SAIDA.stat().st_size / 1024:.0f} KB)")
