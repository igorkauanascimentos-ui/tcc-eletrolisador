"""Etapa 2: envelhecimento do filtro, atenuação medida por dois sensores e estimativa da capacitância."""
import numpy as np

from simulacao import config as C
from simulacao import comparacao as cmp
from simulacao import filtro as fl
from simulacao import planta
from simulacao.atuadores import Filme


def test_envelhecimento_chega_ao_criterio_na_idade_eol():
    assert abs(fl.capacitancia_rel(C.T_EOL_ANOS) - (1 - C.PERDA_C_NO_EOL)) < 1e-12
    assert fl.capacitancia_rel(0.0) == 1.0
    for c in (0.97, 0.95, 0.7):
        assert abs(fl.capacitancia_rel(fl.idade_para_capacitancia(c)) - c) < 1e-9


def test_razao_cresce_quando_a_capacitancia_cai():
    c = np.linspace(0.3, 1.0, 15)
    r = fl.razao(c)
    assert np.all(np.diff(r) < 0)
    assert 1.0 < fl.sensibilidade_razao() < 4.0        # cerca de 2% de razão por 1% de capacitância


def test_razao_igual_ao_modelo_de_harmonicas():
    mod = planta.modulo(C.M_MODULOS)
    from simulacao import planta as pl
    from simulacao.buck import rede_base, com_atuador
    pt = pl.ponto_operacao(0.8, mod)
    sem = rede_base(pt, mod)
    com = com_atuador(sem, Filme(mod, C.UNIDADES_FILTRO))
    h = com.harmonicas(3)
    razao_modelo = abs(h["i_stack"][0] / h["i_l"][0])      # i_stack / corrente que sai do indutor do buck
    assert abs(razao_modelo - fl.razao(1.0)) < 1e-9


def test_ripple_do_stack_bate_com_a_comparacao():
    mod = planta.modulo(C.M_MODULOS)
    for p in (0.3, 1.0):
        esperado = cmp.avaliar(Filme(mod, C.UNIDADES_FILTRO), p)["ripple_pp_com_pu"]
        assert abs(fl.ripple_stack_pp(1.0, p) - esperado) / esperado < 0.01
        assert abs(fl.ripple_stack_pp(0.0, p) - cmp.avaliar(Filme(mod, 1.0), p)["ripple_pp_sem_pu"]) < 1e-9


def test_filtro_quase_sem_capacitancia_pode_amplificar():
    assert fl.ripple_stack_pp(0.2, 0.2) > fl.ripple_stack_pp(0.0, 0.2)       # ressonância com a indutância do cabo


def test_capacitancia_critica():
    c = fl.capacitancia_critica()
    assert 0.2 < c < 0.7
    assert fl.ripple_stack_pp(c * 1.05, C.P_MIN_OPERACAO_PU) < C.LIMITE_DANO_PP < fl.ripple_stack_pp(c * 0.95, C.P_MIN_OPERACAO_PU)


def test_estimativa_sem_erros_e_exata():
    r = fl.razao(np.array([1.0, 0.9, 0.6]))
    est = fl.capacitancia_de_razao(r, razao_cal=fl.razao(1.0))
    assert np.allclose(est, [1.0, 0.9, 0.6], atol=2e-3)


def test_erro_da_estimativa_e_pequeno_perto_do_limite_de_troca():
    e = fl.erro_da_estimativa([1.0, 0.97, 0.95, 0.9], idade_anos=4.0, n=200)
    assert max(e["erro_p95_abs"]) < 0.015            # menos de 1,5 ponto percentual
    e0 = fl.erro_da_estimativa([1.0], idade_anos=0.0, n=100)
    assert e0["erro_p95_abs"][0] < 1e-4               # a calibração na instalação zera o erro de ganho
