"""Etapa 4 e 8: a API responde ao teste de conexão, decide com o controlador de custo e envia ao CLP."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api import clp_cliente
from api import main as APP

RAIZ = Path(__file__).resolve().parent.parent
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
    """A API precisa do CLP. Se ele não estiver rodando, sobe um para o teste."""
    if _porta_aberta(PORTA_CLP, tentativas=1):
        yield
        return
    processo = subprocess.Popen([sys.executable, "-m", "clp.servidor"], cwd=RAIZ,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        assert _porta_aberta(PORTA_CLP), "o CLP não abriu a porta"
        yield
    finally:
        processo.terminate()
        processo.wait(timeout=10)


@pytest.fixture()
def cliente():
    APP._estado.cargas = {"A": 0.0, "BC": 0.0}   # cada teste começa com as pilhas paradas
    return TestClient(APP.app)


def test_oi_responde(cliente):
    r = cliente.get("/oi")
    assert r.status_code == 200
    assert "mensagem" in r.json()


def test_sem_sol_a_decisao_e_esperar_e_o_clp_aceita(cliente):
    r = cliente.post("/decisao", json={"hora": 3, "potencia_disponivel_kw": 0, "preco_rs_mwh": 0})
    corpo = r.json()
    assert r.status_code == 200
    assert corpo["acao"] == "esperar"
    assert corpo["carga"] == 0 and corpo["carga_bc"] == 0
    assert corpo["clp_aceito"] is True


def test_com_sol_a_api_opera_e_o_clp_aplica_a_mesma_carga(cliente):
    previsao = [750.0] * 12
    r = cliente.post("/decisao", json={"hora": 12, "potencia_disponivel_kw": 750,
                                       "previsao_kw": previsao, "preco_rs_mwh": 0})
    corpo = r.json()
    assert r.status_code == 200
    assert corpo["clp_aceito"] is True
    assert abs(corpo["clp_carga_aplicada"] - corpo["carga"]) < 1e-3
    assert abs(corpo["clp_carga_aplicada_bc"] - corpo["carga_bc"]) < 1e-3


def test_a_decisao_nunca_pede_mais_do_que_o_sol(cliente):
    from planta_virtual import planta as PL
    for sol in (150.0, 400.0, 800.0, 2000.0):
        cliente.post("/decisao", json={"hora": 12, "potencia_disponivel_kw": sol,
                                       "previsao_kw": [sol] * 12, "preco_rs_mwh": 0})
        cargas = {"A": APP._estado.cargas["A"], "BC": APP._estado.cargas["BC"]}
        assert PL.potencia_eletrica_kw(cargas) <= sol + 1e-6


def test_entrada_invalida_e_recusada(cliente):
    r = cliente.post("/decisao", json={"hora": 25, "potencia_disponivel_kw": 100, "preco_rs_mwh": 0})
    assert r.status_code == 422


def test_sem_clp_a_api_responde_503(cliente, monkeypatch):
    def fora(*args, **kwargs):
        raise clp_cliente.ConexaoClp("sem conexão com o CLP")
    monkeypatch.setattr(clp_cliente, "enviar", fora)
    r = cliente.post("/decisao", json={"hora": 12, "potencia_disponivel_kw": 750, "preco_rs_mwh": 0})
    assert r.status_code == 503
