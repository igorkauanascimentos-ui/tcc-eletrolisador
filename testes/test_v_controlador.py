"""Etapas 6 e 7: controlador de custo, regras fixas e ótimo, nos cenários A (sol) e B (corte e rede)."""
import csv
from pathlib import Path

import pytest

from controlador import comparar as CM
from controlador import contexto as X
from controlador import decisao as D
from controlador import modelo as M
from controlador import premissas as K
from controlador import regras as R
from planta_virtual import planta as PL

RAIZ = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def dia_a():
    dia = PL.ler_dia(RAIZ / "dados_demo" / "dia_A_2025-04-28.csv")
    with open(RAIZ / "dados_demo" / "previsao_A_2025-04-28.csv", encoding="utf-8", newline="") as f:
        previsao = [float(r["irradiacao_prevista_dia_anterior_w_m2"]) for r in csv.DictReader(f, delimiter=";")]
    return CM.contextos_a_partir_do_dia(dia, previsao)


@pytest.fixture(scope="module")
def resumo_a(dia_a):
    reais, previstos = dia_a
    tabela, cargas = CM.resumo(reais, previstos)
    return {t["estrategia"]: t for t in tabela}, cargas


def test_custo_de_troca_segue_a_conta_do_tcc():
    assert K.CUSTO_TROCA_R == pytest.approx(0.15 * 1400 * 1250 * 5.5)


def test_partida_custa_uma_fracao_da_troca():
    custo = K.custo_desgaste_r(K.DESG_PARTIDA_V)
    assert 900 < custo < 1100


def test_fator_de_carga_baixa_e_maior_que_na_media():
    assert K.fator_carga(0.15) == pytest.approx(3.5)
    assert K.fator_carga(0.5) == pytest.approx(1.0)
    assert K.fator_carga(0.15) > K.fator_carga(0.3) > K.fator_carga(0.5)


def test_controlador_nunca_consome_mais_do_que_o_sol(dia_a):
    reais, previstos = dia_a
    estado = D.Estado()
    for i, c in enumerate(reais):
        d = D.decidir(estado, c, previstos[i + 1: i + 13])
        consumo = PL.potencia_eletrica_kw(d["cargas"])
        assert consumo <= c.gratis_kw + 1e-6


def test_controlador_bate_as_duas_regras_fixas(resumo_a):
    tab, _ = resumo_a
    assert tab["controlador"]["margem_r"] > tab["ingênua"]["margem_r"]
    assert tab["controlador"]["margem_r"] > tab["escalonada"]["margem_r"]


def test_otimo_nao_perde_para_o_controlador(resumo_a):
    tab, _ = resumo_a
    assert tab["ótimo"]["margem_r"] >= tab["controlador"]["margem_r"] - 1e-6


def test_otimo_respeita_o_sol_em_todas_as_horas(dia_a, resumo_a):
    reais, _ = dia_a
    _, cargas = resumo_a
    for c, carga in zip(reais, cargas["ótimo"]):
        assert PL.potencia_eletrica_kw(carga) <= c.gratis_kw + 1e-6


def test_regra_ingenua_liga_as_duas_pilhas_com_a_mesma_carga():
    for sol in (300.0, 900.0, 2000.0):
        c = R.ingenua(X.ctx_a(sol))
        assert c["A"] == c["BC"]
        assert PL.potencia_eletrica_kw(c) <= sol + 1e-6


def test_regra_escalonada_enche_a_pilha_A_antes_da_BC():
    c = R.escalonada(X.ctx_a(900.0))
    if c["BC"] > 0:
        assert c["A"] >= 0.9


def test_fora_do_sol_ninguem_opera():
    d = D.decidir_sol(D.Estado(), 0.0, [0.0] * 12)
    assert d["cargas"] == {"A": 0.0, "BC": 0.0}


def test_margem_tem_sinal_coerente_com_o_preco_do_h2():
    o = M.TABELA["A"][10]   # carga 0,6
    assert M.margem_hora(o, partida=False) > M.margem_hora(o, partida=True)


def test_cenario_b_cobra_energia_comprada_e_nao_cobra_o_corte():
    ctx = X.ctx_b(corte_kw=0.0, pld_r_mwh=300.0)
    assert X.energia_custo_r(1000.0, ctx) == pytest.approx(1000.0 * (300 + K.TARIFA_FORA_PONTA_R_MWH) / 1000)
    ctx_corte = X.ctx_b(corte_kw=1000.0, pld_r_mwh=300.0)
    assert X.energia_custo_r(1000.0, ctx_corte) == 0.0


def test_cenario_b_limita_a_compra_a_potencia_da_rede():
    ctx = X.ctx_b(corte_kw=0.0, pld_r_mwh=300.0)
    assert X.viavel(K.GRID_MAX_KW, ctx)
    assert not X.viavel(K.GRID_MAX_KW + 1, ctx)


def test_otimo_do_cenario_b_roda_em_um_dia_e_nao_perde_para_a_regra_sempre_ligada():
    dia = [X.ctx_b(corte_kw=k, pld_r_mwh=p) for k, p in
           [(0, 250), (0, 250), (0, 260), (0, 280), (0, 300), (0, 300), (200, 300), (400, 320),
            (600, 320), (500, 300), (300, 280), (0, 260), (0, 250), (0, 250), (0, 260), (0, 280),
            (0, 300), (0, 300), (0, 320), (0, 320), (0, 300), (0, 280), (0, 260), (0, 250)]]
    tab, cargas = CM.resumo(dia, dia)
    por_nome = {t["estrategia"]: t for t in tab}
    assert por_nome["ótimo"]["margem_r"] >= por_nome["ingênua"]["margem_r"] - 1e-6


def test_tarifa_de_ponta_e_muito_maior_e_o_controlador_precisa_evitar_a_ponta():
    fora = X.ctx_b(corte_kw=0.0, pld_r_mwh=300.0, hora=12)
    ponta = X.ctx_b(corte_kw=0.0, pld_r_mwh=300.0, hora=19)
    assert ponta.preco_kwh > 5 * fora.preco_kwh


def test_custo_fixo_de_demanda_segue_a_tabela_aneel():
    assert K.CUSTO_DEMANDA_ANUAL_R == pytest.approx(28.73 * 1250 * 12 * 1.41)
