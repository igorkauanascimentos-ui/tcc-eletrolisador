"""Trilha de análise da API (GET /analise) e o que _responder grava nela e em /ultima_decisao."""
from fastapi.testclient import TestClient

import api.main as M
from controlador import premissas as K
from controlador.evidencias import Evidencia, Registro


def _clp_falso(monkeypatch, aceito=True):
    def enviar(disponivel, a, bc):
        return {"aceito": aceito, "situacao": 0 if aceito else 5,
                "carga_aplicada": {"A": a, "BC": bc}}
    monkeypatch.setattr(M.clp_cliente, "enviar", enviar)


def test_responder_grava_trilha_e_carga_aplicada(monkeypatch):
    M.reiniciar()
    _clp_falso(monkeypatch)
    M._responder(800.0, {"A": 0.5, "BC": 0.0}, "operar", "teste", [], {}, [], [], hora=9)
    registro = TestClient(M.app).get("/analise?n=5").json()
    assert len(registro) == 1
    assert registro[0]["hora"] == 9
    assert registro[0]["hipotese"] == "SEM_FALHA"
    assert registro[0]["resultado"] == "CLP aceitou"
    ultima = TestClient(M.app).get("/ultima_decisao").json()
    assert ultima["clp_carga_aplicada"] == 0.5
    assert ultima["clp_carga_aplicada_bc"] == 0.0


def test_responder_registra_recusa_e_falha_de_sensor(monkeypatch):
    M.reiniciar()
    _clp_falso(monkeypatch, aceito=False)
    M._responder(800.0, {"A": 0.0, "BC": 0.0}, "esperar", "teste", ["x"], {}, ["temperatura_pilha"], [], hora=3)
    ev = M._trilha.ultimas(1)[0]
    assert ev.hipotese == "FALHA_SENSOR"
    assert ev.resultado.startswith("CLP recusou")


def test_hora_sem_decisao_registra_clp_fora(monkeypatch):
    M.reiniciar()
    TestClient(M.app).post("/hora_sem_decisao")
    ev = M._trilha.ultimas(1)[0]
    assert ev.hora is None
    assert ev.hipotese == "FALHA_CLP"


def test_endpoint_analise_recusa_n_acima_do_limite():
    assert TestClient(M.app).get(f"/analise?n={K.TRILHA_LIMITE + 1}").status_code == 422


def test_registro_descarta_o_mais_antigo_ao_passar_do_limite():
    r = Registro(2)
    for i in range(3):
        r.registrar(Evidencia(hora=i, fonte="x", dado="", hipotese="SEM_FALHA", decisao="", resultado=""))
    assert [e.hora for e in r.ultimas(5)] == [1, 2]
