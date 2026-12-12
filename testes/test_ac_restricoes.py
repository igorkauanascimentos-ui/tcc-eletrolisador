"""Todos os sensores de processo entram na decisão: cada limite restringe a carga de forma verificável."""
import pytest
from fastapi.testclient import TestClient

from api import clp_cliente
from api import main as APP
from controlador import premissas as K

NORMAL = {"potencia_solar": 900.0, "temperatura_pilha": 45.0, "pureza_h2_o2": 0.3, "pressao": 30.0,
          "condutividade": 0.5, "corrente_A": 0.0, "corrente_BC": 0.0, "vazao_h2": 0.0,
          "temperatura_ar": 25.0, "umidade_ar": 90.0}


def test_normal_nao_restringe():
    cargas_max, motivos = APP.restricoes(NORMAL, [])
    assert cargas_max == {"A": 1.0, "BC": 1.0} and motivos == []


def test_temperatura_alta_limita_a_carga():
    cargas_max, motivos = APP.restricoes({**NORMAL, "temperatura_pilha": 75.0}, [])
    assert cargas_max["A"] == K.CARGA_MAX_COM_TEMP_ALTA
    assert any("temperatura" in m for m in motivos)


@pytest.mark.parametrize("campo,valor", [("pureza_h2_o2", 3.0), ("pressao", 40.0), ("condutividade", 2.0)])
def test_qualidade_ou_pressao_fora_da_faixa_para_as_pilhas(campo, valor):
    cargas_max, motivos = APP.restricoes({**NORMAL, campo: valor}, [])
    assert cargas_max == {"A": 0.0, "BC": 0.0}
    assert motivos


def test_sensor_com_falha_para_as_pilhas():
    cargas_max, motivos = APP.restricoes(NORMAL, ["temperatura_pilha"])
    assert cargas_max == {"A": 0.0, "BC": 0.0}
    assert any("falha" in m for m in motivos)


@pytest.fixture()
def cliente(monkeypatch):
    APP._estado.cargas = {"A": 0.0, "BC": 0.0}
    return TestClient(APP.app)


def test_api_com_temperatura_alta_nunca_pede_carga_acima_do_limite(cliente, monkeypatch):
    def sensores():
        return ({**NORMAL, "temperatura_pilha": 75.0}, [])
    monkeypatch.setattr(clp_cliente, "ler_todos_sensores", sensores)
    r = cliente.post("/decisao", json={"hora": 12, "previsao_kw": [900.0] * 12, "preco_rs_mwh": 0})
    assert r.status_code == 200, r.text
    assert r.json()["carga"] <= K.CARGA_MAX_COM_TEMP_ALTA + 1e-9
    assert "temperatura" in r.json()["motivo"]


def test_api_com_pureza_alta_para_as_pilhas(cliente, monkeypatch):
    monkeypatch.setattr(clp_cliente, "ler_todos_sensores", lambda: ({**NORMAL, "pureza_h2_o2": 3.0}, []))
    r = cliente.post("/decisao", json={"hora": 12, "previsao_kw": [900.0] * 12, "preco_rs_mwh": 0})
    assert r.json()["carga"] == 0 and r.json()["carga_bc"] == 0
