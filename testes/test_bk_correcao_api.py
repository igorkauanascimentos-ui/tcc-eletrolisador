"""Ramos na API (POST /ramos envia a máscara ao CLP) e teto de carga do diagnóstico em /decisao."""
from fastapi.testclient import TestClient

import api.main as M
from controlador import diagnostico as DG
from controlador import premissas as K


def test_post_ramos_envia_mascara_ao_clp(monkeypatch):
    enviados = []
    monkeypatch.setattr(M.clp_cliente, "enviar_ramos", lambda m: enviados.append(m) or m)
    M.reiniciar()
    r = TestClient(M.app).post("/ramos", json={"pp": {"10000": 0.2}}).json()
    assert r["ligado"]["10000.0"] is False          # histerese: ainda não ligou
    for _ in range(3):
        r = TestClient(M.app).post("/ramos", json={"pp": {"10000": 0.2}}).json()
    assert r["ligado"]["10000.0"] is True
    assert r["mascara"] == 8 and enviados[-1] == 8 and r["eco_clp"] == 8
    assert r["pp_depois"]["10000.0"] < r["pp_antes"]["10000.0"] * 0.05


def test_teto_de_carga_do_diagnostico():
    assert DG.teto_de_carga({"tipo_principal": "parar"}) == 0.0
    # Decisão de 15/12: reduzir é só alerta, sem corte de carga
    assert DG.teto_de_carga({"tipo_principal": "reduzir"}) is None
    assert DG.teto_de_carga({"tipo_principal": "verificar_sensor"}) is None
    assert DG.teto_de_carga({"tipo_principal": "manter"}) is None


def test_diagnostico_parar_zera_os_limites_da_decisao():
    M.reiniciar()
    for _ in range(K.RECUSAS_PARAR):
        M._trilha.registrar(M.Evidencia(hora=1, fonte="CLP", dado="", hipotese="SEM_FALHA", decisao="",
                                        resultado="CLP recusou (situação 5)"))
    cargas, motivos = M._com_diagnostico({"A": 1.0, "BC": 1.0}, [])
    assert cargas == {"A": 0.0, "BC": 0.0}
    assert any("diagnóstico: parar" in m for m in motivos)
    M.reiniciar()
