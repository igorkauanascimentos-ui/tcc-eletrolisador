import numpy as np
import pytest

from simulacao import config as C
from simulacao import planta
from simulacao.atuadores import SupercapPassivo, Filme, Indutor, todos
from simulacao.buck import rede_base, com_atuador, remocao_pp
from simulacao import comparacao as cmp

MOD = planta.modulo(4)


class Nulo:
    """Atuador sem efeito, para o teste de que 'sem atuador' dá remoção zero."""
    def ramos_paralelo(self): return []
    def serie(self): return None


def test_atuador_nulo_nao_remove():
    pt = planta.ponto_operacao(1.0, MOD)
    sem = rede_base(pt, MOD)
    assert remocao_pp(sem, com_atuador(sem, Nulo())) == pytest.approx(0.0, abs=1e-9)


def test_supercap_dimensionamento_na_escala():
    a = SupercapPassivo(MOD, strings=4)
    assert a.n_celulas == 148
    assert a.capacitancia_f() == pytest.approx(4 * 3000 / 37, rel=1e-6)
    ramo = a.ramos_paralelo()[0]
    assert ramo.R(np.array([1e3]))[0] == pytest.approx(0.29e-3 * 37 / 4, rel=1e-6)
    e = a.energia_nominal_j()
    assert e == pytest.approx(0.5 * a.capacitancia_f() * MOD.v_nom_v ** 2)
    assert e / 3600 == pytest.approx(220, rel=0.05)           # Wh do banco de 4 strings


def test_surto_sem_e_com_espera():
    a = SupercapPassivo(MOD, strings=4)
    sem = a.surto_a(MOD.v_nom_v)
    com = a.surto_a(C.DELTA_V_ESPERA_V)
    assert sem > 5000 and com == pytest.approx(sem * C.DELTA_V_ESPERA_V / MOD.v_nom_v)
    assert a.energia_manobra_j(C.DELTA_V_ESPERA_V) < 1e-3 * a.energia_manobra_j(MOD.v_nom_v)


def test_perda_de_espera_por_string_e_nao_por_celula():
    a = SupercapPassivo(MOD, strings=4)
    fuga = MOD.v_nom_v * C.FUGA_CELULA_SC_A * 4
    assert a.perda_espera_w() == pytest.approx(fuga + 148 * (70.3 / 37) ** 2 / 1000, rel=0.02)
    assert a.perda_espera_w() < 2.0


def test_mais_tamanho_remove_mais():
    for a in todos(MOD):
        r = [cmp.avaliar(a.com_tamanho(a.tamanho() * k))["remocao_pp"] for k in (0.5, 1.0, 2.0, 4.0)]
        assert all(y >= x - 1e-9 for x, y in zip(r, r[1:])), (a.nome, r)


def test_remocao_entre_zero_e_um_e_perdas_positivas():
    for a in todos(MOD):
        av = cmp.avaliar(a)
        assert 0.0 <= av["remocao_pp"] < 1.0
        assert av["perda_total_w"] >= 0.0


def test_indutor_so_perde_com_corrente_continua():
    a = Indutor(MOD)
    assert a.perda_cc_w(4000.0) == pytest.approx(4000.0 ** 2 * a.r_dc_ohm())
    assert a.perda_cc_w(0.0) == 0.0
    assert a.seletivo_por_desvio


def test_dimensionar_para_alvo_atinge_alvo():
    for a in todos(MOD):
        final, av = cmp.dimensionar_para_alvo(a, alvo=0.5)
        assert final is not None, a.nome
        assert av["remocao_pp"] >= 0.5 - 1e-6
        menor = cmp.avaliar(a.com_tamanho(final.tamanho() * 0.7))["remocao_pp"]
        assert menor < 0.5 + 1e-6 or final.tamanho() <= 1.0


def test_sensibilidade_ao_esr_em_alta_frequencia():
    r1 = cmp.avaliar(SupercapPassivo(MOD, esr_mult=1.0))["remocao_pp"]
    r3 = cmp.avaliar(SupercapPassivo(MOD, esr_mult=3.0))["remocao_pp"]
    assert r3 < r1


def test_lbuck_pequeno_reduz_a_remocao_do_banco():
    a = SupercapPassivo(MOD)
    grande = cmp.avaliar(a, l_fator=100.0)["remocao_pp"]
    pequeno = cmp.avaliar(a, l_fator=0.01)["remocao_pp"]
    assert pequeno < grande
