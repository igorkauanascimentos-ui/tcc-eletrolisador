"""O controlador aprende a taxa de desgaste com as medições de tensão (cenário A, ano de 2025).

Planta virtual: a taxa verdadeira é 9 µV/h (escondida do controlador). A literatura diz 6 µV/h.
Todo dia, o controlador decide com a taxa que ele tem. Depois do dia, a planta mede a tensão
(com ruído) e o estimador recursivo (RLS) corrige a taxa. A margem é avaliada com a taxa verdadeira.

Três casos, para comparar:
  - "literatura":   o controlador nunca aprende e usa 6 µV/h;
  - "aprendendo":   o controlador começa em 6 µV/h e aprende com as medições;
  - "referência":   o controlador conhece a taxa verdadeira (limite superior, não é alcançável).
"""
import random

from planta_virtual import planta as PL

from estimacao.rls import EstimadorRLS
from estimacao.rls2 import EstimadorRLS2

from . import anual as AN
from . import comparar as CM
from . import contexto as X
from . import decisao as D
from . import modelo as M
from . import premissas as K

TAXA_VERDADEIRA = 9e-6
TAXA_LITERATURA = 6e-6
RUIDO_V = 2e-4


COEF_TEMP_VERDADEIRO = 5e-6     # V/(°C·h) pelo aquecimento na planta virtual (escondido; ESTIMATIVA)


def _temp_ar_por_dia():
    """Temperatura do ar por dia e hora (Open-Meteo, arquivo do SAM): {'2025-04-28': [24 valores]}."""
    import csv as _csv
    from pathlib import Path as _P
    arq = _P(__file__).resolve().parent.parent / "dados_demo" / "sam" / "clima_pecem_2025.csv"
    linhas = list(_csv.reader(open(arq, encoding="utf-8")))[3:]
    saida = {}
    for r in linhas:
        d = f"{int(r[0]):04d}-{int(r[1]):02d}-{int(r[2]):02d}"
        saida.setdefault(d, [0.0] * 24)[int(r[3])] = float(r[8])
    return saida


def _dias_b():
    """Dias do cenário B: contexto real e previsão (corte do dia anterior, PLD do dia)."""
    linhas = AN._ler_b()
    dias = AN._por_dia(linhas, "data_hora")
    ordem = sorted(dias)
    saida = []
    for i, d in enumerate(ordem):
        horas = dias[d]
        if len(horas) != 24:
            continue
        ant = dias[ordem[i - 1]] if i > 0 else horas
        real = [X.ctx_b(float(x["corte_kw"]), float(x["pld_r_mwh"]), int(x["data_hora"][11:13])) for x in horas]
        prev = [X.ctx_b(float(y["corte_kw"]), float(x["pld_r_mwh"]), int(x["data_hora"][11:13]))
                for x, y in zip(horas, ant)]
        saida.append((real, prev))
    return saida


def rodar(caso: str, semente: int = 7, cenario: str = "A"):
    rnd = random.Random(semente)
    dias_datas = []
    if cenario == "B":
        dias_lista = _dias_b()
    else:
        linhas = AN._ler_ou_baixar_sol()
        dias = AN._por_dia(linhas, "data_hora")
        dias_lista = []
        dias_datas = []
        for d in sorted(dias):
            horas = dias[d]
            if len(horas) != 24:
                continue
            dias_datas.append(d)
            reais = [X.ctx_a(PL.potencia_solar_kw(float(x["real_w_m2"]))) for x in horas]
            previs = [X.ctx_a(PL.potencia_solar_kw(float(x["previsao_w_m2"]))) for x in horas]
            dias_lista.append((reais, previs))
    est = EstimadorRLS(taxa=TAXA_LITERATURA)
    est2 = EstimadorRLS2(taxa=TAXA_LITERATURA, coef_temp=0.0)   # com a correção pela temperatura (item 5)
    temp_ar = _temp_ar_por_dia() if cenario == "A" else {}
    S = 0.0                          # desgaste acumulado em horas ponderadas pelo fator de carga
    TT = 0.0                         # soma de (T da pilha − 27 °C) em °C·h (item 5)
    datas = dias_datas if cenario == "A" else []
    margem_total = 0.0
    trajetoria = []
    for i_dia, (reais, previs) in enumerate(dias_lista):
        if caso == "referência":
            K.TAXA_OPERACAO_V_H = TAXA_VERDADEIRA
        elif caso == "literatura":
            K.TAXA_OPERACAO_V_H = TAXA_LITERATURA
        else:
            K.TAXA_OPERACAO_V_H = est2.taxa      # decide com o estimador de duas grandezas (item 5)
        D._CACHE_G.clear()

        estado = D.Estado()
        cargas = []
        for i, c in enumerate(reais):
            cargas.append(D.decidir(estado, c, previs[i + 1: i + 13])["cargas"])

        # avaliação com a taxa verdadeira (é a física da planta)
        K.TAXA_OPERACAO_V_H = TAXA_VERDADEIRA
        margem_total += CM.avaliar(reais, cargas)["margem_r"]

        # medição de tensão no fim do dia e aprendizado
        ar_dia = temp_ar.get(datas[i_dia], [25.0] * 24) if datas else [25.0] * 24
        for h_idx, carga in enumerate(cargas):
            o = next(o for o in M.TABELA["A"] if o.carga == carga["A"])
            if o.liga:
                S += o.fator
            TT += (ar_dia[h_idx] + 33.0 * carga["A"]) - 27.0
        dv_medido = TAXA_VERDADEIRA * S + COEF_TEMP_VERDADEIRO * TT + rnd.gauss(0.0, RUIDO_V)
        if caso == "aprendendo":
            est.atualizar(S, dv_medido)
            est2.atualizar(S, TT, dv_medido)
        trajetoria.append(est2.taxa if caso == "aprendendo" else est.taxa)

    K.TAXA_OPERACAO_V_H = TAXA_LITERATURA
    D._CACHE_G.clear()
    if cenario == "B":
        margem_total -= K.CUSTO_DEMANDA_ANUAL_R
    return {"cenario": cenario, "caso": caso, "margem_r": round(margem_total),
            "taxa_final_uV_h": round((est2.taxa if caso == "aprendendo" else est.taxa) * 1e6, 2),
            "taxa_meio_ano_uV_h": round(trajetoria[len(trajetoria) // 2] * 1e6, 2)}


if __name__ == "__main__":
    import sys
    cen = sys.argv[1]
    for caso in sys.argv[2:]:
        print(rodar(caso, cenario=cen), flush=True)
