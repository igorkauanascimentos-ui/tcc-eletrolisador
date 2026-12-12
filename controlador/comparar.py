"""Compara as estratégias no mesmo dia, para o cenário A (sol) ou o B (corte e rede).

Regra de ouro: o controlador só usa o que é medido agora e a previsão das próximas horas.
As regras fixas usam só o que é medido agora. O ótimo vê o dia inteiro (é a régua).
"""
import csv
from pathlib import Path

from planta_virtual import planta as PL

from . import contexto as X
from . import decisao as D
from . import modelo as M
from . import otimo as O
from . import premissas as K
from . import regras as R

RAIZ = Path(__file__).resolve().parent.parent


def avaliar(contextos, cargas_por_hora):
    """Margem do dia (R$), hidrogênio (kg) e partidas, com as mesmas regras de custo para todos.

    Regra de religar (item 2): pilha parada até JANELA_ESPERA_H horas está em espera, e religar não custa partida.
    """
    anterior = {"A": 0.0, "BC": 0.0}
    horas_parada = {"A": 999, "BC": 999}
    margem = 0.0
    h2 = 0.0
    partidas = 0
    energia_kwh = 0.0
    for ctx, cargas in zip(contextos, cargas_por_hora):
        opa = next(o for o in M.TABELA["A"] if o.carga == cargas["A"])
        opb = next(o for o in M.TABELA["BC"] if o.carga == cargas["BC"])
        for s, o in (("A", opa), ("BC", opb)):
            ant = anterior[s]
            custa = ant == 0 and o.carga > 0 and horas_parada[s] > K.JANELA_ESPERA_H
            if custa:
                partidas += 1
            margem += M.margem_hora(o, partida=custa)
            h2 += o.h2_kg_h
            horas_parada[s] = 0 if o.carga > 0 else horas_parada[s] + 1
        consumo = opa.consumo_kw + opb.consumo_kw
        margem -= X.energia_custo_r(consumo, ctx)
        energia_kwh += max(0.0, consumo - ctx.gratis_kw)
        anterior = {"A": cargas["A"], "BC": cargas["BC"]}
    return {"margem_r": margem, "h2_kg": h2, "partidas": partidas, "energia_comprada_kwh": energia_kwh}


def resumo(contextos, previsao_contextos, incluir_otimo=True):
    """contextos: o que acontece de fato (medido), por hora. previsao_contextos: o que se previa."""
    saida = {}
    saida["ingênua"] = [R.ingenua(c) for c in contextos]
    saida["escalonada"] = [R.escalonada(c) for c in contextos]
    estado = D.Estado()
    controlador = []
    for i, c in enumerate(contextos):
        futuros = previsao_contextos[i + 1: i + 1 + K.HORIZONTE_PREVISAO_H]
        controlador.append(D.decidir(estado, c, futuros)["cargas"])
    saida["controlador"] = controlador
    if incluir_otimo:
        saida["ótimo"] = O.resolver(contextos)["cargas"]

    tabela = []
    for nome, cargas in saida.items():
        r = avaliar(contextos, cargas)
        tabela.append({"estrategia": nome, "margem_r": round(r["margem_r"], 0), "h2_kg": round(r["h2_kg"], 1),
                       "partidas": r["partidas"], "energia_comprada_kwh": round(r["energia_comprada_kwh"], 0)})
    if incluir_otimo:
        otimo = next(t["margem_r"] for t in tabela if t["estrategia"] == "ótimo")
        for t in tabela:
            t["distancia_do_otimo_pct"] = round(100 * (otimo - t["margem_r"]) / abs(otimo), 1) if otimo else 0.0
    return tabela, saida


def contextos_a_partir_do_dia(dia, previsao_sol_w_m2):
    reais = [X.ctx_a(PL.potencia_solar_kw(h.irradiacao_w_m2)) for h in dia]
    previstos = [X.ctx_a(PL.potencia_solar_kw(w)) for w in previsao_sol_w_m2]
    return reais, previstos


if __name__ == "__main__":
    from planta_virtual.planta import ler_dia
    dia = ler_dia(RAIZ / "dados_demo" / "dia_A_2025-04-28.csv")
    with open(RAIZ / "dados_demo" / "previsao_A_2025-04-28.csv", encoding="utf-8", newline="") as f:
        previsao = [float(r["irradiacao_prevista_dia_anterior_w_m2"]) for r in csv.DictReader(f, delimiter=";")]
    reais, previstos = contextos_a_partir_do_dia(dia, previsao)
    tabela, _ = resumo(reais, previstos)
    print(f"{'estratégia':12s} {'margem (R$)':>12s} {'H2 (kg)':>9s} {'partidas':>9s} {'distância do ótimo':>20s}")
    for t in tabela:
        print(f"{t['estrategia']:12s} {t['margem_r']:12,.0f} {t['h2_kg']:9.1f} {t['partidas']:9d} "
              f"{t['distancia_do_otimo_pct']:19.1f}%")
    caminho = RAIZ / "dados_demo" / "comparacao_A_2025-04-28.csv"
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(tabela[0].keys()), delimiter=";")
        w.writeheader(); w.writerows(tabela)
    print("\nsalvo em", caminho)
