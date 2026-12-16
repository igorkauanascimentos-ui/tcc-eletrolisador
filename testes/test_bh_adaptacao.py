"""Módulo de adaptação: perfil, perda (Faraday) e investigação com regras de classificação."""
from fastapi.testclient import TestClient

from api.main import app
from controlador import investigacao as INV
from controlador import perda as PERDA
from controlador import perfil as PF
from controlador import premissas as K
from planta_virtual import faraday as F


def _reg(carga, teorica, perda, hora=0):
    return {"hora": hora, "carga_media": carga, "teorica_kg": teorica, "perda_kg": perda, "potencial_kg": 0.0}


def _perfil():
    return PF.carregar()


def test_perfil_marca_sensor_ausente_como_nao_instalado():
    p = _perfil()
    assert PF.sensor_instalado(p, "vazao_h2")
    assert not PF.sensor_instalado(p, "vazao_o2")
    assert "vazao_o2" in PF.nao_instalados(p)
    assert not PF.sensor_instalado(p, "sensor_que_nao_existe")


def test_perda_e_faraday():
    assert PERDA.perda_kg_h(10.0, None) is None
    assert abs(PERDA.perda_kg_h(10.0, 8.0) - 2.0) < 1e-12
    assert PERDA.potencial_kg_h(0) == 0.0
    assert PERDA.potencial_kg_h(10_000) <= F.producao_planta_kg_h() + 1e-9


def test_sem_horas_medidas_nao_inventa_hipotese():
    r = INV.investigar([], _perfil())
    assert r["hipoteses"] == [] and r["alertas"] == []


def test_perda_abaixo_do_limite_descarta_tudo():
    regs = [_reg(0.9, 10.0, 0.01) for _ in range(6)]
    r = INV.investigar(regs, _perfil())
    assert r["alertas"] == []
    assert all(h["status"] == "descartada" for h in r["hipoteses"])


def test_perda_em_baixa_carga_confirma_cruzamento_e_gera_alerta_com_fonte():
    baixa = [_reg(0.2, 10.0, 1.5, hora=h) for h in range(6)]   # 15 % de perda em baixa carga
    alta = [_reg(0.9, 10.0, 0.0, hora=h + 6) for h in range(6)]
    r = INV.investigar(baixa + alta, _perfil())
    por_nome = {h["nome"]: h for h in r["hipoteses"]}
    assert por_nome[INV.CRUZAMENTO]["status"] == "confirmada"
    assert por_nome[INV.MEDIDOR_H2]["status"] == "plausível"     # nunca confirmada sem referência
    assert por_nome[INV.SEM_O2]["status"] == "plausível"          # sensor de O2 ausente
    alerta = [h for h in r["alertas"] if h["nome"] == INV.CRUZAMENTO][0]
    assert alerta["fontes_detalhe"][0]["url"].startswith("https://")
    assert alerta["custo"].startswith("a levantar")
    assert r["perda"]["perda_r_mes"] > 0


def test_tendencia_crescente_confirma_degradacao():
    regs = [_reg(0.9, 10.0, 0.0 if h < 6 else 1.0, hora=h) for h in range(12)]
    r = INV.investigar(regs, _perfil())
    por_nome = {h["nome"]: h for h in r["hipoteses"]}
    assert por_nome[INV.DEGRADACAO]["status"] == "confirmada"


def test_endpoint_adaptacao_responde():
    body = TestClient(app).get("/adaptacao").json()
    assert set(body) >= {"perda", "passos", "hipoteses", "alertas"}
    assert TestClient(app).get("/perfil").json()["nome"].startswith("Pecém")
