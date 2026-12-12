import pytest

from simulacao import config as C
from simulacao import economia as ec


def test_reproduz_a_tabela_3_do_tcc():
    t = {round(x["f_h"], 2): x for x in ec.tabela3_do_tcc()}
    assert t[0.0]["d"] == pytest.approx(1.0) and t[0.0]["vida_anos"] == pytest.approx(15.0)
    assert t[0.1]["d"] == pytest.approx(1.39, abs=0.005)
    assert t[0.5]["d"] == pytest.approx(2.95, abs=0.005)
    assert t[1.0]["d"] == pytest.approx(4.90, abs=0.005)
    assert t[0.1]["vida_anos"] == pytest.approx(10.8, abs=0.05)
    assert t[0.5]["vida_anos"] == pytest.approx(5.1, abs=0.05)
    assert t[1.0]["vida_anos"] == pytest.approx(3.1, abs=0.05)
    assert t[0.0]["custo_rs_h"] == pytest.approx(8.33, abs=0.01)
    assert t[0.1]["custo_rs_h"] == pytest.approx(11.59, abs=0.01)
    assert t[0.5]["custo_rs_h"] == pytest.approx(24.60, abs=0.01)
    assert t[1.0]["custo_rs_h"] == pytest.approx(40.86, abs=0.02)


def test_rho_sem_arredondar_e_vida_de_43153_horas():
    assert C.RHO == pytest.approx(4.904, abs=1e-3)
    d = ec.taxa_desgaste(0.10, 0.0)
    assert ec.vida_h(d) == pytest.approx(43153, abs=2)


def test_limites_da_formula():
    assert ec.taxa_desgaste(0.5, 1.0) == pytest.approx(1.0)       # remove tudo: sem agravamento
    assert ec.taxa_desgaste(0.0, 0.3) == pytest.approx(1.0)       # sem exposição: nada a melhorar
    assert ec.taxa_desgaste(1.0, 0.0) == pytest.approx(C.RHO)


def test_expoentes_de_sensibilidade_ordenam_o_ganho():
    # com r = 0,5: (1-r)^2 < (1-r) < (1-r)^0,5, então o ganho é maior no quadrado e menor na raiz
    dq = ec.taxa_desgaste(0.3, 0.5, 2.0)
    dp = ec.taxa_desgaste(0.3, 0.5, 1.0)
    dr = ec.taxa_desgaste(0.3, 0.5, 0.5)
    assert dq < dp < dr


def _dia(f_h=0.057, r=0.6, energia=1.0, manobras=0):
    return {"f_h": f_h, "remocao_efetiva_na_exposicao": r, "horas_operacao_dia": 11.0,
            "energia_perdas_kwh_dia": energia, "manobras_por_dia": manobras}


def test_economia_positiva_quando_ha_exposicao_e_remocao():
    e = ec.avaliar(_dia(), (1e4, 5e4))
    assert e["economia_capital_ano_brl"] > 0
    assert e["vida_com_modulo_anos"] > e["vida_sem_modulo_anos"]
    assert e["payback_anos"]["melhor"] < e["payback_anos"]["pior"]


def test_sem_exposicao_nao_ha_economia_e_payback_infinito():
    e = ec.avaliar(_dia(f_h=0.0), (1e4, 5e4))
    assert e["economia_capital_ano_brl"] == pytest.approx(0.0, abs=1e-6)
    assert e["payback_anos"]["melhor"] == float("inf")


def test_perdas_altas_anulam_o_ganho():
    e = ec.avaliar(_dia(energia=1e6), (1e4, 5e4))
    assert e["economia_liquida_ano_brl"] < 0
    assert e["payback_anos"]["pior"] == float("inf")


def test_cenarios_do_tcc_para_f_h():
    for f in C.FH_CENARIOS:
        e = ec.avaliar(_dia(), (1e4, 5e4), f_h=f)
        assert e["f_h"] == f


def test_fracao_do_capex_afetado_escala_o_ganho():
    a = ec.avaliar(_dia(), (1e4, 5e4), frac_capex=1.0)["economia_capital_ano_brl"]
    b = ec.avaliar(_dia(), (1e4, 5e4), frac_capex=0.4)["economia_capital_ano_brl"]
    assert b == pytest.approx(0.4 * a)
