"""Item 6: a API entrega o que o painel da IA mostra (sensores, última decisão, saúde) e aceita o painel."""
from fastapi.testclient import TestClient

from api import clp_cliente
from api import main as APP


def test_sensores_e_ultima_decisao_sao_entregues(monkeypatch):
    monkeypatch.setattr(clp_cliente, "ler_todos_sensores", lambda: ({"potencia_solar": 900.0}, []))
    c = TestClient(APP.app)
    assert c.get("/sensores").json()["valores"]["potencia_solar"] == 900.0
    r = c.post("/decisao", json={"hora": 12, "previsao_kw": [900.0] * 12, "preco_rs_mwh": 0})
    assert r.status_code == 200
    ult = c.get("/ultima_decisao").json()
    assert "acao" in ult and "motivo" in ult and "sensores" in ult


def test_api_aceita_o_painel_da_ia_por_cors():
    c = TestClient(APP.app)
    r = c.get("/saude", headers={"Origin": "http://127.0.0.1:8090"})
    assert r.headers.get("access-control-allow-origin") == "http://127.0.0.1:8090"
