from controlador.aprendizado_painel import curva_aprendizado
from controlador import premissas as K


def test_primeiro_ponto_e_a_literatura_e_lista_tem_dias_mais_um():
    c = curva_aprendizado(dias=60, semente=7)
    assert len(c["estimada_uv_h"]) == 61
    assert c["dia"][0] == 0 and c["dia"][-1] == 60
    assert abs(c["estimada_uv_h"][0] - c["literatura_uv_h"]) < 1e-9


def test_nunca_fica_negativa():
    c = curva_aprendizado(dias=60, semente=7)
    assert min(c["estimada_uv_h"]) >= 0.0


def test_se_aproxima_da_verdadeira():
    c = curva_aprendizado(dias=60, semente=7)
    inicio = abs(c["estimada_uv_h"][0] - c["verdadeira_uv_h"])
    fim = abs(c["estimada_uv_h"][-1] - c["verdadeira_uv_h"])
    assert fim < inicio


def test_mesma_semente_mesma_curva():
    assert curva_aprendizado(dias=10, semente=3) == curva_aprendizado(dias=10, semente=3)


def test_valores_batem_com_premissas():
    c = curva_aprendizado(dias=1, semente=7)
    assert abs(c["verdadeira_uv_h"] - K.TAXA_VERDADEIRA_V_H * 1e6) < 1e-12
    assert abs(c["literatura_uv_h"] - K.DESG_OPERACAO_V_H * 1e6) < 1e-12
