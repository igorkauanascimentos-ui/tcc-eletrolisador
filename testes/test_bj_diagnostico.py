"""Diagnóstico com aprendizado pelas saídas (controlador/diagnostico.py): tipos de decisão recomendados."""
from fastapi.testclient import TestClient

from api.main import app
from controlador import diagnostico as DG
from controlador import premissas as K


def _h(medido=None, teorica=10.0, resultado="CLP aceitou", sol=800.0, carga=0.5, hip="SEM_FALHA"):
    return {"teorica_kg": teorica, "medido_kg": medido, "resultado": resultado, "sol_kw": sol,
            "carga_media": carga, "hipotese": hip}


def test_sem_dados_recomenda_manter():
    d = DG.diagnosticar([], None)
    assert d["tipo_principal"] == "manter" and d["fator_producao"] is None


def test_recusas_repetidas_recomendam_parar():
    regs = [_h(resultado="CLP recusou (situação 5)") for _ in range(K.RECUSAS_PARAR)]
    assert DG.diagnosticar(regs, None)["tipo_principal"] == "parar"


def test_desgaste_alto_recomenda_manutencao_e_medio_reduzir():
    assert DG.diagnosticar([], {"A": {"fracao_vida_usada": 0.85}})["tipo_principal"] == "pedir_manutencao"
    assert DG.diagnosticar([], {"A": {"fracao_vida_usada": 0.55}})["tipo_principal"] == "reduzir"


def test_producao_abaixo_do_esperado_recomenda_verificar_sensor():
    regs = [_h(medido=8.0) for _ in range(10)]   # 80 % da teórica
    d = DG.diagnosticar(regs, None)
    assert d["tipo_principal"] == "verificar_sensor"
    assert abs(d["fator_producao"] - 0.8) < 1e-9


def test_fator_de_producao_aprende_com_as_saidas():
    regs = [_h(medido=10.0) for _ in range(5)] + [_h(medido=5.0)]
    f = DG.fator_producao(regs)
    assert 0.5 < f < 1.0                          # a última hora pesa ALFA_PRODUCAO


def test_sol_baixo_com_pilhas_paradas_recomenda_monitorar():
    regs = [_h(medido=None, teorica=0.0, sol=0.0, carga=0.0) for _ in range(K.HORAS_SOL_BAIXO)]
    assert DG.diagnosticar(regs, None)["tipo_principal"] == "monitorar"


def test_endpoint_adaptacao_traz_o_diagnostico_so_leitura():
    body = TestClient(app).get("/adaptacao").json()
    assert body["diagnostico"]["so_recomenda"] is True
    assert body["diagnostico"]["tipo_principal"] in DG.TIPOS
