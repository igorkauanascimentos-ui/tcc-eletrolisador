"""Etapa 3 (parte 2): a curva de tensão reproduz os pontos medidos por Silva (2024), base PCS."""
import numpy as np
import pytest

from planta_virtual import curva as C


def test_ajuste_passa_perto_dos_quatro_pontos_medidos():
    for carga, eficiencia in zip(C.CARGA_MEDIDA, C.EFICIENCIA_MEDIDA):
        v_modelo = C.tensao_celula(carga)
        v_medido = C.V_FARADAY / eficiencia
        assert abs(v_modelo - v_medido) < 0.05, (carga, v_modelo, v_medido)


def test_tensao_fica_na_faixa_de_celula_pem_do_projeto():
    # a curva deve ficar entre 1,8 e 2,2 V nas cargas medidas (faixa da revisão teórica do TCC)
    for carga in C.CARGA_MEDIDA:
        assert 1.8 <= C.tensao_celula(carga) <= 2.2


def test_consumo_do_stack_medio_bate_com_a_eficiencia_global_de_silva():
    # Silva (2024, Tabela 7): eficiência média do stack de 73,67%
    kwh = C.consumo_stack_kwh_kg(0.7367)
    assert kwh == pytest.approx(53.5, abs=0.2)


def test_consumo_da_planta_com_eficiencia_media_fecha_com_63_04():
    # Medido por Silva: 63,04 kWh/kg. Com a eficiência média de 73,67% e as perdas fixas
    # do TCC (auxiliares 10,65%, retificador 94,61%), o modelo deve chegar perto desse valor.
    kwh = C.consumo_planta_kwh_kg(0.7367)
    assert kwh == pytest.approx(63.04, rel=0.01)


def test_consumo_aumenta_quando_a_eficiencia_cai():
    assert C.consumo_planta_kwh_kg(0.70) > C.consumo_planta_kwh_kg(0.79)
