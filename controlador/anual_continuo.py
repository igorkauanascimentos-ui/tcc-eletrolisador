"""Rodada anual contínua de 2025 (cenário A): 8.760 horas com o estado das pilhas preservado de um dia para o outro.

Diferença para controlador/anual.py: lá, cada dia começa com as pilhas zeradas (estado novo a cada dia).
Aqui o desgaste e as partidas acumulam no ano. Com diagnostico=True, o teto de carga do diagnóstico
(parar ou reduzir) entra em cada hora, como na API. A margem usa a mesma conta de controlador/comparar.py.
"""
from controlador import anual as A
from controlador import comparar as CM
from controlador import contexto as X
from controlador import decisao as D
from controlador import diagnostico as DG
from controlador import premissas as K
from controlador import saude as S
from planta_virtual import faraday as F
from planta_virtual import planta as PL


def horas_do_ano():
    """Horas completas de 2025 (dias com 24 horas), em ordem. Devolve contextos, previsões e sol (kW)."""
    dias = A._por_dia(A._ler_ou_baixar_sol(), "data_hora")
    contextos, previsao, sol = [], [], []
    for d in sorted(dias):
        horas = dias[d]
        if len(horas) != 24:
            continue
        for x in sorted(horas, key=lambda r: r["data_hora"]):
            kw = PL.potencia_solar_kw(float(x["real_w_m2"]))
            contextos.append(X.ctx_a(kw))
            previsao.append(X.ctx_a(PL.potencia_solar_kw(float(x["previsao_w_m2"]))))
            sol.append(kw)
    return contextos, previsao, sol


def rodar(contextos, previsao, sol, diagnostico: bool):
    estado = D.Estado()
    cargas_hist, trilha = [], []
    cortes = 0
    vida_max = 0.0
    for i, c in enumerate(contextos):
        cargas_max = None
        if diagnostico and trilha:
            saude = {s: S.previsao_troca(h) for s, h in estado.saude.items()}
            vida_max = max(vida_max, max(v["fracao_vida_usada"] for v in saude.values()))
            teto = DG.teto_de_carga(DG.diagnosticar(trilha[-24:], saude))
            if teto is not None:
                cargas_max = {"A": teto, "BC": teto}
                cortes += 1
        futuros = previsao[i + 1: i + 1 + K.HORIZONTE_PREVISAO_H]
        cargas = D.decidir(estado, c, futuros, cargas_max)["cargas"]
        cargas_hist.append(cargas)
        teorica = F.producao_planta_kg_h({"A": cargas["A"], "BC": cargas["BC"]})
        trilha.append({"resultado": "CLP aceitou", "hipotese": "SEM_FALHA", "teorica_kg": teorica,
                       "medido_kg": teorica, "perda_kg": 0.0, "sol_kw": sol[i],
                       "carga_media": (cargas["A"] + cargas["BC"]) / 2})
    saude = {s: S.previsao_troca(h) for s, h in estado.saude.items()}
    vida_max = max(vida_max, max(v["fracao_vida_usada"] for v in saude.values()))
    margem = CM.avaliar(contextos, cargas_hist)
    return {"margem_r": round(margem["margem_r"], 0), "h2_kg": round(margem["h2_kg"], 1),
            "partidas": margem["partidas"], "horas_com_corte": cortes,
            "vida_usada_maxima_pct": round(100 * vida_max, 2),
            "vida_usada_final_pct": {s: round(100 * v["fracao_vida_usada"], 2) for s, v in saude.items()}}


if __name__ == "__main__":
    ctx, prev, sol = horas_do_ano()
    print("horas", len(ctx))
    for nome, flag in (("sem diagnóstico", False), ("com diagnóstico", True)):
        print(nome, rodar(ctx, prev, sol, flag))
