import numpy as np
import pytest

from simulacao import config as C
from simulacao import perfil_solar as ps
from simulacao import planta
from simulacao.buck import rede_base, ripple_pp_pu


def test_perfil_forma_do_dia():
    h = ps.grade_horas()
    p = ps.potencia_pu(h)
    assert p[h < 5].max() == 0.0 and p[h > 18].max() == 0.0
    assert p.max() == pytest.approx(1.0)           # limitada à potência nominal
    assert p.min() >= 0.0


def test_ripple_cresce_quando_a_potencia_cai():
    d = ps.ripple_do_dia()
    ok = d["opera"]
    p, r = d["p_pu"][ok], d["ripple_pp_pu"][ok]
    ordem = np.argsort(p)
    r_ord = r[ordem]
    # em média o ripple relativo cai quando a potência sobe (tolerância para empates)
    assert r_ord[: len(r_ord) // 4].mean() > r_ord[-len(r_ord) // 4:].mean() * 2.0


def test_eventos_nocivos_so_nas_faixas_de_baixa_potencia():
    d = ps.ripple_do_dia()
    assert d["nocivo"].any()
    assert d["p_pu"][d["nocivo"]].max() < d["p_pu"][d["opera"] & ~d["nocivo"]].min() + 1e-9
    h = d["hora"][d["nocivo"]]
    assert h.min() < 8 or h.max() > 15           # começo ou fim do dia
    meio = (d["hora"] > 10) & (d["hora"] < 13)
    assert not d["nocivo"][meio].any()


def test_nada_abaixo_da_potencia_minima():
    d = ps.ripple_do_dia()
    assert not d["opera"][d["p_pu"] < C.P_MIN_OPERACAO_PU].any()
    assert (d["ripple_pp_pu"][~d["opera"]] == 0).all()


def test_limite_de_dano_e_parametro():
    a = ps.ripple_do_dia(limite_dano=0.05)["nocivo"].sum()
    b = ps.ripple_do_dia(limite_dano=0.20)["nocivo"].sum()
    assert a > b


def test_sem_modo_descontinuo_na_faixa_de_operacao():
    d = ps.ripple_do_dia()
    assert (d["regime"] == "descontinuo").sum() == 0


def test_resumo():
    d = ps.ripple_do_dia()
    r = ps.resumo_dia(d)
    assert 0.0 < r["fracao_nociva_f_h"] < 1.0
    assert 2000 < r["horas_operacao_ano"] < 5000
    assert r["ripple_max_pp_pu"] > r["ripple_min_pp_pu"]


def test_ripple_do_dia_confere_com_modelo_no_ponto():
    d = ps.ripple_do_dia()
    k = int(np.argmax(d["opera"] & (d["p_pu"] < 0.35)))
    pt = planta.ponto_operacao(d["p_pu"][k], d["mod"])
    # a tabela é interpolada: aceita erro de interpolação de 0,1%
    assert d["ripple_pp_pu"][k] == pytest.approx(ripple_pp_pu(rede_base(pt, d["mod"])), rel=1e-3)
