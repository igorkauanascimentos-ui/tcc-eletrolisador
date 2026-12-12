from controlador.hipoteses import Hipotese, classificar
from controlador import premissas as K


def leitura_com_queda(pct, rad_base=800.0):
    return {"rad": rad_base * (1 - pct / 100), "temp": 30.0, "queda_pct": pct}


def test_queda_curta_com_ceu_limpo_e_sombra():
    assert classificar(leitura_com_queda(40), previsao_rad=800, minutos_queda=3, historico=[]) == Hipotese.SOMBRA_PASSAGEIRA


def test_queda_longa_vira_queda_real():
    assert classificar(leitura_com_queda(40), previsao_rad=800, minutos_queda=30, historico=[]) == Hipotese.QUEDA_REAL


def test_queda_curta_sem_ceu_limpo_vira_queda_real():
    assert classificar(leitura_com_queda(40), previsao_rad=200, minutos_queda=3, historico=[]) == Hipotese.QUEDA_REAL


def test_radiacao_negativa_e_falha_de_sensor():
    assert classificar({"rad": -5.0, "temp": 30.0, "queda_pct": 0.0}, 800, 0, []) == Hipotese.FALHA_SENSOR


def test_temperatura_ausente_e_falha_de_sensor():
    assert classificar({"rad": 800.0, "temp": None, "queda_pct": 0.0}, 800, 0, []) == Hipotese.FALHA_SENSOR


def test_sem_leitura_e_falha_do_clp():
    assert classificar(None, 800, 0, []) == Hipotese.FALHA_CLP


def test_desgaste_acima_do_limite():
    l = {"rad": 800.0, "temp": 30.0, "queda_pct": 0.0, "desgaste_uv_h": K.DESG_ALTO_UV_H + 1}
    assert classificar(l, 800, 0, []) == Hipotese.DESGASTE_ALTO


def test_leitura_normal():
    l = {"rad": 800.0, "temp": 30.0, "queda_pct": 0.0, "desgaste_uv_h": 6.0}
    assert classificar(l, 800, 0, []) == Hipotese.NORMAL


def test_falha_de_sensor_vence_queda():
    l = {"rad": -1.0, "temp": 30.0, "queda_pct": 50.0}
    assert classificar(l, 800, 2, []) == Hipotese.FALHA_SENSOR
