"""O ano de 2025, dia a dia, nos dois cenários.

Cenário A (sol, Pecém): sol real do Open-Meteo e previsão do dia anterior (Open-Meteo, execuções anteriores).
Cenário B (corte e rede, João Câmara III): corte real do Conj. Cumaru (ONS) e PLD horário do Nordeste (CCEE).
    A previsão do corte é a do mesmo horário do dia anterior (premissa); o PLD é o publicado antes,
    por isso é conhecido de antemão e entra como previsão.

Os dados ficam em dados_demo/ para repetir a conta sem internet.
"""
import csv
import json
import urllib.request
from collections import defaultdict
from pathlib import Path

from planta_virtual import planta as PL

from . import comparar as CM
from . import contexto as X
from . import premissas as K

RAIZ = Path(__file__).resolve().parent.parent
ARQ_SOL = RAIZ / "dados_demo" / "ano_2025_sol.csv"
ARQ_B = RAIZ / "dados_demo" / "cenario_B_2025_cumaru.csv"
URL = ("https://previous-runs-api.open-meteo.com/v1/forecast?latitude=-3.55&longitude=-38.87"
       "&start_date=2025-01-01&end_date=2025-12-31&hourly=shortwave_radiation_previous_day1,shortwave_radiation"
       "&timezone=America%2FFortaleza")


def _ler_ou_baixar_sol():
    if ARQ_SOL.exists():
        with open(ARQ_SOL, encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f, delimiter=";"))
    h = json.load(urllib.request.urlopen(URL, timeout=120))["hourly"]
    linhas = [{"data_hora": t, "previsao_w_m2": p or 0.0, "real_w_m2": r or 0.0}
              for t, p, r in zip(h["time"], h["shortwave_radiation_previous_day1"], h["shortwave_radiation"])]
    with open(ARQ_SOL, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), delimiter=";")
        w.writeheader(); w.writerows(linhas)
    return linhas


def _ler_b():
    with open(ARQ_B, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def _por_dia(linhas, campo_data):
    dias = defaultdict(list)
    for l in linhas:
        dias[l[campo_data][:10]].append(l)
    return dias


def rodar(cenario: str, incluir_otimo=True, dia_limite=None):
    """cenario: 'A' ou 'B'. Devolve margem, H2 e partidas por estratégia, somadas no ano."""
    totais = defaultdict(lambda: {"margem_r": 0.0, "h2_kg": 0.0, "partidas": 0, "energia_kwh": 0.0})
    dias_usados = 0
    if cenario == "A":
        linhas = _ler_ou_baixar_sol()
        dias = _por_dia(linhas, "data_hora")
        datas = sorted(dias)
        for d in datas:
            horas = dias[d]
            if len(horas) != 24:
                continue
            real = [X.ctx_a(PL.potencia_solar_kw(float(x["real_w_m2"]))) for x in horas]
            prev = [X.ctx_a(PL.potencia_solar_kw(float(x["previsao_w_m2"]))) for x in horas]
            tab, _ = CM.resumo(real, prev, incluir_otimo)
            _acumular(totais, tab)
            dias_usados += 1
            if dia_limite and dias_usados >= dia_limite:
                break
    elif cenario == "B":
        linhas = _ler_b()
        dias = _por_dia(linhas, "data_hora")
        datas = sorted(dias)
        anterior_corte = None
        for i, d in enumerate(datas):
            horas = dias[d]
            if len(horas) != 24:
                continue
            real = [X.ctx_b(float(x["corte_kw"]), float(x["pld_r_mwh"]), int(x["data_hora"][11:13])) for x in horas]
            if i == 0:
                prev_corte = [float(x["corte_kw"]) for x in horas]
            else:
                prev_corte = [float(x["corte_kw"]) for x in dias[datas[i - 1]]]
            prev = [X.ctx_b(c, float(x["pld_r_mwh"]), int(x["data_hora"][11:13])) for c, x in zip(prev_corte, horas)]
            tab, _ = CM.resumo(real, prev, incluir_otimo)
            _acumular(totais, tab)
            dias_usados += 1
            if dia_limite and dias_usados >= dia_limite:
                break
    else:
        raise ValueError(cenario)
    if cenario == "B":   # custo fixo de demanda contratada (igual para todas as estratégias)
        for v in totais.values():
            v["margem_r"] -= K.CUSTO_DEMANDA_ANUAL_R
    return {"dias": dias_usados, "totais": {k: dict(v) for k, v in totais.items()}}


def _acumular(totais, tab):
    for t in tab:
        k = totais[t["estrategia"]]
        k["margem_r"] += t["margem_r"]
        k["h2_kg"] += t["h2_kg"]
        k["partidas"] += t["partidas"]
        k["energia_kwh"] += t["energia_comprada_kwh"]


if __name__ == "__main__":
    import sys
    cen = sys.argv[1] if len(sys.argv) > 1 else "A"
    r = rodar(cen)
    print(f"cenário {cen}: dias simulados {r['dias']}")
    for k, v in r["totais"].items():
        print(f"{k:12s} margem {v['margem_r']:>14,.0f} R$   H2 {v['h2_kg'] / 1000:8.2f} t   "
              f"partidas {v['partidas']:5d}   energia comprada {v['energia_kwh'] / 1000:9.1f} MWh")
