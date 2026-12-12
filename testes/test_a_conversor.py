import numpy as np
import pytest

from simulacao import config as C
from simulacao import planta
from simulacao import buck
from simulacao import validacao_tempo as vt
from simulacao.buck import Ramo, rede_base, ripple_pp_pu


def test_estimativas_existem_no_config():
    for nome in C.ESTIMATIVA | C.PUBLICO:
        assert hasattr(C, nome), nome
    assert C.tipo("H2_KG_H") == "publico"
    assert C.tipo("J_A_CM2") == "estimativa"
    assert C.tipo("N_PERSISTENCIA") == "parametro"


def test_semente_fixa():
    assert isinstance(C.SEMENTE_GLOBAL, int)


def test_faraday_planta():
    assert planta.produto_celulas_corrente_a() == pytest.approx(593e3, rel=0.01)
    mod = planta.modulo(4)
    assert mod.n_celulas == 37
    assert mod.i_nom_a == pytest.approx(4000.0)
    assert mod.v_nom_v == pytest.approx(70.3, abs=0.1)
    assert mod.n_celulas * mod.m == pytest.approx(148, abs=4)
    # tensão média por célula do sistema (inclui auxiliares) perto de 2,1 V
    assert C.POTENCIA_PLANTA_W / planta.produto_celulas_corrente_a() == pytest.approx(2.1, abs=0.05)


def test_ponto_operacao_nominal():
    mod = planta.modulo(4)
    pt = planta.ponto_operacao(1.0, mod)
    assert pt.i_dc_a == pytest.approx(4000.0, rel=1e-6)
    assert pt.v_saida_v == pytest.approx(mod.v_nom_v, rel=1e-6)
    assert pt.d == pytest.approx(0.5, abs=0.01)
    pt_baixo = planta.ponto_operacao(0.2, mod)
    assert pt_baixo.i_dc_a < 0.2 * 4000 * 1.2 and pt_baixo.v_saida_v < mod.v_nom_v


def test_ripple_modelo_confere_com_formula_do_buck():
    mod = planta.modulo(4)
    for p in (0.3, 0.6, 1.0):
        pt = planta.ponto_operacao(p, mod)
        modelo = ripple_pp_pu(rede_base(pt, mod))
        formula = buck.ripple_formula_pp_pu(pt)
        assert modelo == pytest.approx(formula, rel=0.03), (p, modelo, formula)


def test_caso_limite_fonte_de_corrente_ideal():
    """Com L_buck enorme o modelo recupera Zc / (Zc + Zel)."""
    mod = planta.modulo(4)
    pt = planta.ponto_operacao(1.0, mod)
    banco = Ramo(2.7e-3, 9e-8, 324.0)
    r = rede_base(pt, mod)
    r.l_buck = 1e3
    r.paralelos = [banco]
    h = r.harmonicas(1)
    zc, zel = h["zb"][0][0], h["zs"][0]
    esperado = abs(zc / (zc + zel))
    sem = rede_base(pt, mod)
    sem.l_buck = 1e3
    h0 = sem.harmonicas(1)
    obtido = abs(h["i_stack"][0]) / abs(h0["i_stack"][0])
    assert obtido == pytest.approx(esperado, rel=1e-3)


def test_caso_limite_atuador_sem_efeito():
    mod = planta.modulo(4)
    pt = planta.ponto_operacao(0.5, mod)
    sem = rede_base(pt, mod)
    com = rede_base(pt, mod)
    com.paralelos = [Ramo(1e9, 1e-9, None)]
    assert buck.remocao_pp(sem, com) == pytest.approx(0.0, abs=1e-6)


def test_banco_remove_ripple():
    mod = planta.modulo(4)
    pt = planta.ponto_operacao(1.0, mod)
    sem = rede_base(pt, mod)
    com = rede_base(pt, mod)
    com.paralelos = [Ramo(2.7e-3, 9e-8, 324.0)]
    r = buck.remocao_pp(sem, com)
    assert 0.3 < r < 0.95


def test_dominio_do_tempo_confere_com_frequencia():
    """Verificação independente: equações diferenciais no tempo contra o modelo em frequência."""
    mod = planta.modulo(4)
    pt = planta.ponto_operacao(1.0, mod)
    pontos = 4096
    r = rede_base(pt, mod)
    r.d = round(pt.d * pontos) / pontos
    r.paralelos = [Ramo(2.7e-3, 1.1e-7, 324.0)]
    tempo, d_eff = vt.harmonicas_tempo(r, pontos=pontos, nmax=7)
    freq = vt.harmonicas_frequencia(r, nmax=7)
    assert d_eff == pytest.approx(r.d)
    # fundamental e terceira harmônica (a segunda é quase nula com D ≈ 0,5)
    assert tempo[0] == pytest.approx(freq[0], rel=0.01)
    assert tempo[2] == pytest.approx(freq[2], rel=0.01)


def test_dominio_do_tempo_com_indutor_em_serie():
    mod = planta.modulo(4)
    pt = planta.ponto_operacao(1.0, mod)
    pontos = 4096
    r = rede_base(pt, mod)
    r.d = round(pt.d * pontos) / pontos
    r.stack = Ramo(r.stack.R + 1e-4, r.stack.L + 10e-6, None)
    tempo, _ = vt.harmonicas_tempo(r, pontos=pontos, nmax=5)
    freq = vt.harmonicas_frequencia(r, nmax=5)
    assert tempo[0] == pytest.approx(freq[0], rel=0.01)
    assert tempo[2] == pytest.approx(freq[2], rel=0.02)
