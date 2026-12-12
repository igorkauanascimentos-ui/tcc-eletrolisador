"""Simula o dia 28/04/2025 pela malha completa, nos cenários A e B, com e sem eventos.

  python -m malha.simular

Sobe os programas (malha/subir_tudo.py), roda cada rodada, reinicia o estado da API entre elas,
grava um CSV por rodada em dados_demo/ e para tudo no fim.

Rodadas:
  A normal     sol do dia, previsão do dia anterior
  A nuvem      nuvem entre 11h e 13h (sol real cai para 30 %; a previsão não sabe)
  B normal     dia 27/04/2025: corte do Cumaru e PLD do dia; previsão do corte = mesmo horário de 26/04
  B eventos    corte cai a zero entre 8h e 15h (ONS corta tudo) e PLD triplica na ponta (18h a 20h)

Cada rodada começa com os programas zerados. Os CSV vão para dados_demo/malha_<rodada>.csv.
"""
import csv
import subprocess
import sys
import urllib.request
from pathlib import Path

from planta_virtual import malha as M
from planta_virtual import planta as PL

RAIZ = Path(__file__).resolve().parent.parent
DATA = "2025-04-28"              # dia do cenário A (sol de Pecém)
DATA_B = "2025-04-27"            # dia do cenário B: no 28/04 o Cumaru não teve corte, então o teste não serviria
DATA_B_ANTERIOR = "2025-04-26"   # previsão do corte de B = mesmo horário deste dia
API = "http://127.0.0.1:8000"


def _reiniciar_api():
    req = urllib.request.Request(API + "/reiniciar", data=b"", method="POST")
    with urllib.request.urlopen(req, timeout=20) as r:
        assert r.status == 200


def _subir():
    subprocess.run([sys.executable, "-m", "malha.subir_tudo", "subir"], cwd=RAIZ, check=True,
                   stdout=subprocess.DEVNULL)


def _parar():
    subprocess.run([sys.executable, "-m", "malha.subir_tudo", "parar"], cwd=RAIZ, check=True,
                   stdout=subprocess.DEVNULL)


def _dia_a():
    dia = PL.ler_dia(RAIZ / "dados_demo" / "dia_A_2025-04-28.csv")
    with open(RAIZ / "dados_demo" / "previsao_A_2025-04-28.csv", encoding="utf-8", newline="") as f:
        previsao = [PL.potencia_solar_kw(float(r["irradiacao_prevista_dia_anterior_w_m2"]))
                    for r in csv.DictReader(f, delimiter=";")]
    return dia, previsao


def _dia_b():
    """Lê o cenário B do arquivo anual: corte e PLD do dia, e o corte do dia anterior como previsão."""
    with open(RAIZ / "dados_demo" / "cenario_B_2025_cumaru.csv", encoding="utf-8", newline="") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    por_hora = {r["data_hora"]: r for r in linhas}
    corte_anterior = [float(por_hora[f"{DATA_B_ANTERIOR}T{h:02d}"]["corte_kw"]) for h in range(24)]
    horas = []
    for h in range(24):
        r = por_hora[f"{DATA_B}T{h:02d}"]
        # previsão do corte: as próximas 12 horas do dia anterior (premissa simples, ver limitacoes.md)
        previsao = [corte_anterior[(h + k) % 24] for k in range(1, 13)]
        horas.append({"hora": h, "corte_kw": float(r["corte_kw"]), "pld_r_mwh": float(r["pld_r_mwh"]),
                      "previsao_corte_kw": previsao})
    return horas


def _resumo(nome, linhas):
    partidas = 0
    for pilha in ("carga_A_aplicada", "carga_BC_aplicada"):
        anterior = 0.0
        for l in linhas:
            if anterior == 0 and l[pilha] > 0:
                partidas += 1
            anterior = l[pilha]
    h2 = sum(l["h2_kg_h"] for l in linhas)
    recusas = sum(1 for l in linhas if not l["clp_aceito"])
    tanque = linhas[-1].get("tanque_kg")
    if "custo_compra_r" in linhas[0]:
        comprada = sum(l["comprada_kw"] for l in linhas)
        custo = sum(l["custo_compra_r"] for l in linhas)
        extra = f"compra {comprada:8.1f} kWh  custo R$ {custo:9,.2f}"
    else:
        extra = ""
    print(f"{nome:14s} H2 {h2:7.2f} kg  partidas {partidas}  recusas do CLP {recusas}  "
          f"tanque {tanque} kg  {extra}")


def _salvar(linhas, nome):
    import os
    sufixo = f"_partida{os.environ['PEM_DESG_PARTIDA_UV']}uV" if os.environ.get("PEM_DESG_PARTIDA_UV") else ""
    caminho = RAIZ / "dados_demo" / f"malha_{nome}{sufixo}.csv"
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)
    return caminho


def _rodada(nome, rotulo, executar, quais=None):
    """Cada rodada começa com os programas zerados (tanque, planta e API), senão o estado passa de uma para outra."""
    if quais and nome not in quais:
        return
    try:
        _subir()                 # se algum programa não abrir, a rodada para aqui (e o finally encerra tudo)
        _reiniciar_api()
        linhas = executar()
        _salvar(linhas, nome)
        _resumo(rotulo, linhas)
    finally:
        _parar()


# Falhas: o sensor de corrente da pilha A (ou o CLP inteiro) para entre 10h e 13h (horas 10, 11 e 12).
FALHA_SENSOR = [{"tipo": "sensor", "nome": "corrente_A", "ini": 10, "fim": 13}]
FALHA_CLP = [{"tipo": "clp", "ini": 10, "fim": 13}]


def main():
    quais = sys.argv[1:]          # ex.: python -m malha.simular A_falha_sensor B_falha_clp  (só essas)
    dia, previsao = _dia_a()
    _rodada("A_normal", "A normal", lambda: M.rodar(dia, M.decidir_por_http, previsao), quais)
    nuvem = {11: 0.3, 12: 0.3, 13: 0.3}
    _rodada("A_nuvem", "A nuvem", lambda: M.rodar(dia, M.decidir_por_http, previsao, eventos=nuvem), quais)
    _rodada("A_falha_sensor", "A falha sensor",
            lambda: M.rodar(dia, M.decidir_por_http, previsao, falhas=FALHA_SENSOR), quais)
    _rodada("A_falha_clp", "A falha CLP",
            lambda: M.rodar(dia, M.decidir_por_http, previsao, falhas=FALHA_CLP), quais)

    horas_b = _dia_b()
    _rodada("B_normal", "B normal", lambda: M.rodar_b(horas_b), quais)
    eventos_b = {h: {"corte_kw": 0.0} for h in range(8, 16)}   # ONS corta tudo no pico de vento
    for h in range(18, 21):                                    # PLD triplica na ponta
        base = next(x for x in horas_b if x["hora"] == h)["pld_r_mwh"]
        eventos_b[h] = {"pld_r_mwh": base * 3}
    _rodada("B_eventos", "B eventos", lambda: M.rodar_b(horas_b, eventos=eventos_b), quais)
    _rodada("B_falha_sensor", "B falha sensor",
            lambda: M.rodar_b(horas_b, falhas=FALHA_SENSOR), quais)
    _rodada("B_falha_clp", "B falha CLP",
            lambda: M.rodar_b(horas_b, falhas=FALHA_CLP), quais)


if __name__ == "__main__":
    main()
