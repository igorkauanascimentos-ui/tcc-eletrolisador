"""Etapa 4 (malha): o dia A roda inteiro, com a API decidindo e o CLP aplicando, sem passar da energia do sol."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app
from planta_virtual import malha as M
from planta_virtual import planta as PL

RAIZ = Path(__file__).resolve().parent.parent
DIA = RAIZ / "dados_demo" / "dia_A_2025-04-28.csv"
PORTA_CLP = 5020


def _porta_aberta(porta, tentativas=50):
    for _ in range(tentativas):
        try:
            with socket.create_connection(("127.0.0.1", porta), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.1)
    return False


@pytest.fixture(scope="module", autouse=True)
def clp_no_ar():
    if _porta_aberta(PORTA_CLP, tentativas=1):
        yield
        return
    processo = subprocess.Popen([sys.executable, "-m", "clp.servidor"], cwd=RAIZ,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        assert _porta_aberta(PORTA_CLP)
        yield
    finally:
        processo.terminate()
        processo.wait(timeout=10)


@pytest.fixture(scope="module")
def linhas():
    from api import main as APP
    APP._estado.cargas = {"A": 0.0, "BC": 0.0}
    cliente = TestClient(app)

    def decidir(hora, sol_kw, preco, previsao_kw):
        r = cliente.post("/decisao", json={"hora": hora, "potencia_disponivel_kw": sol_kw,
                                           "previsao_kw": list(previsao_kw), "preco_rs_mwh": preco})
        assert r.status_code == 200, r.text
        return r.json()

    import csv
    with open(RAIZ / "dados_demo" / "previsao_A_2025-04-28.csv", encoding="utf-8", newline="") as f:
        previsao = [PL.potencia_solar_kw(float(r["irradiacao_prevista_dia_anterior_w_m2"]))
                    for r in csv.DictReader(f, delimiter=";")]
    return M.rodar(PL.ler_dia(DIA), decidir, previsao)


def test_o_dia_tem_24_horas(linhas):
    assert len(linhas) == 24


def test_nunca_se_consome_mais_do_que_o_sol_da_hora(linhas):
    for l in linhas:
        assert l["consumo_kw"] <= l["sol_kw"] + 1e-6, l


def test_de_noite_nao_ha_producao(linhas):
    for l in linhas:
        if l["sol_kw"] == 0:
            assert l["h2_kg_h"] == 0


def test_pelo_menos_uma_hora_produz_hidrogenio(linhas):
    assert sum(l["h2_kg_h"] for l in linhas) > 0


def test_o_clp_aceita_todas_as_cargas_da_malha(linhas):
    recusadas = [l for l in linhas if not l["clp_aceito"]]
    assert not recusadas, recusadas
