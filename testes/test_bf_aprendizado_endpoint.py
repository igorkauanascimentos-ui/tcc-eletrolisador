from fastapi.testclient import TestClient
from api.main import app
from controlador import premissas as K


def test_endpoint_aprendizado_devolve_a_curva():
    r = TestClient(app).get("/aprendizado?dias=10").json()
    assert len(r["estimada_uv_h"]) == 11
    assert abs(r["literatura_uv_h"] - K.DESG_OPERACAO_V_H * 1e6) < 1e-9


def test_endpoint_aprendizado_recusa_dias_invalidos():
    assert TestClient(app).get("/aprendizado?dias=0").status_code == 422
    assert TestClient(app).get("/aprendizado?dias=366").status_code == 422
