"""Ramos de correção: amplitude por frequência, histerese e comando ao CLP (simulacao/correcao_ramos.py)."""
import numpy as np

from simulacao import config as C
from simulacao.correcao_ramos import CorrecaoRamos, amplitude_em

N = int(C.FS_HZ * C.JANELA_S)
T = np.arange(N) / C.FS_HZ


def _janela(a120=0.0, a10k=0.0, a1k=0.0):
    return 1.0 + a120 * np.sin(2 * np.pi * 120 * T) + a10k * np.sin(2 * np.pi * 10000 * T) \
        + a1k * np.sin(2 * np.pi * 1000 * T)


def test_amplitude_recupera_a_senoide_nos_bins_exatos():
    assert abs(amplitude_em(_janela(a10k=0.05), 10000) - 0.05) < 1e-9
    assert abs(amplitude_em(_janela(a120=0.02), 120) - 0.02) < 1e-9
    assert amplitude_em(_janela(a10k=0.05), 1000) < 1e-9


def test_ripple_em_10k_liga_so_o_ramo_de_10k():
    ramos = CorrecaoRamos()
    for _ in range(C.CORRECAO_JANELAS_LIGA):
        r = ramos.passo(_janela(a10k=0.05))
    assert r["ligado"][10000.0] is True
    assert r["ligado"][1000.0] is False and r["ligado"][120.0] is False
    assert r["comando"][10000.0] == "ligar"


def test_ripple_abaixo_do_limite_nao_liga():
    ramos = CorrecaoRamos()
    for _ in range(10):
        r = ramos.passo(_janela(a120=0.02))   # pp equivalente abaixo do limite
    assert not any(r["ligado"].values())


def test_histerese_so_desliga_depois_de_janelas_seguidas_abaixo():
    ramos = CorrecaoRamos()
    for _ in range(C.CORRECAO_JANELAS_LIGA):
        ramos.passo(_janela(a1k=0.05))
    assert ramos.ligado[1000.0] is True
    for _ in range(C.CORRECAO_JANELAS_DESLIGA - 1):
        r = ramos.passo(_janela())
    assert r["ligado"][1000.0] is True          # ainda não desligou
    r = ramos.passo(_janela())
    assert r["ligado"][1000.0] is False and r["comando"][1000.0] == "desligar"


def test_comando_ligar_so_no_passo_da_troca():
    ramos = CorrecaoRamos()
    cmds = [ramos.passo(_janela(a10k=0.05))["comando"][10000.0] for _ in range(C.CORRECAO_JANELAS_LIGA + 2)]
    assert cmds.count("ligar") == 1 and cmds[-1] == "manter"


def test_ramo_ligado_reduz_o_ripple_na_frequencia_dele():
    from simulacao.correcao_ramos import atenuacao, ripple_depois
    assert atenuacao(10000, {10000.0: True}) < 0.05          # ressonância: quase tudo desviado
    assert atenuacao(10000, {}) == 1.0                       # sem ramo, nada muda
    depois = ripple_depois({10000.0: 0.2, 120.0: 0.2}, {10000.0: True})
    assert depois[10000.0] < 0.01 and abs(depois[120.0] - 0.2 * atenuacao(120, {10000.0: True})) < 1e-12


def test_mascara_bit_i_e_o_ramo_i():
    from simulacao import config as C
    from simulacao.correcao_ramos import mascara
    assert mascara({C.CORRECAO_RAMOS_HZ[0]: True}) == 1
    assert mascara({C.CORRECAO_RAMOS_HZ[3]: True}) == 8
    assert mascara({}) == 0


def test_passo_por_amplitudes_tem_a_mesma_histerese():
    ramos = CorrecaoRamos()
    for _ in range(C.CORRECAO_JANELAS_LIGA):
        r = ramos.passo_amplitudes({10000.0: 0.2})
    assert r["ligado"][10000.0] is True
