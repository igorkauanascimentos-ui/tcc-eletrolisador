"""A API decide com o sol que o CLP recebeu do sensor (não do que a requisição mandou)."""
import pytest
from fastapi.testclient import TestClient

from api import clp_cliente
from api import main as APP
from planta_virtual import ambiente as AM
from planta_virtual import medicoes as MD
from planta_virtual import planta as PL


@pytest.fixture()
def cliente():
    APP._estado.cargas = {"A": 0.0, "BC": 0.0}
    return TestClient(APP.app)


def test_api_sem_sol_na_requisicao_le_o_sol_do_clp(cliente):
    cargas = {"A": 0.6, "BC": 0.0}
    leitura = PL.passo(PL.Hora(12, 1000.0, 0, 5, 200), cargas)
    MD.publicar(900.0, cargas, leitura)       # a planta registra 900 kW de sol
    AM.publicar_ambiente(12, 0.6)
    import time
    time.sleep(2.0)                           # o sensor lê a planta e o CLP lê o sensor
    r = cliente.post("/decisao", json={"hora": 12, "previsao_kw": [900.0] * 12, "preco_rs_mwh": 0})
    assert r.status_code == 200, r.text
    corpo = r.json()
    assert "sol de 9" in corpo["motivo"] or "sol de 8" in corpo["motivo"]   # ~900 kW, dentro do erro do sensor


def test_sensor_de_sol_com_falha_gera_503_e_nao_decide(cliente, monkeypatch):
    monkeypatch.setattr(clp_cliente, "ler_todos_sensores",
                        lambda: ({"potencia_solar": None}, ["potencia_solar"]))
    r = cliente.post("/decisao", json={"hora": 12, "previsao_kw": [], "preco_rs_mwh": 0})
    assert r.status_code == 503
    assert "falha" in r.json()["detail"]
