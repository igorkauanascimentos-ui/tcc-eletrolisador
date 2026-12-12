"""Etapa 4 (parte 1): a planta virtual responde ao dia de 28/04/2025 sem passar da energia do sol."""
from pathlib import Path

import pytest

from planta_virtual import planta as PL

RAIZ = Path(__file__).resolve().parent.parent
DIA = RAIZ / "dados_demo" / "dia_A_2025-04-28.csv"


def test_dia_tem_24_horas():
    horas = PL.ler_dia(DIA)
    assert [h.hora for h in horas] == list(range(24))


def test_sem_sol_a_planta_nao_produz():
    h = PL.Hora(0, 0.0, 100, 10, 270)
    leitura = PL.passo(h, {"A": 1.0, "BC": 1.0})
    assert leitura.potencia_consumida_kw == 0
    assert leitura.h2_kg_h == 0


def test_potencia_consumida_nunca_passa_da_disponivel():
    for h in PL.ler_dia(DIA):
        leitura = PL.passo(h, {"A": 1.0, "BC": 1.0})
        assert leitura.potencia_consumida_kw <= leitura.potencia_disponivel_kw + 1e-6


def test_pedido_dentro_do_sol_e_entregue_integralmente():
    h = PL.Hora(12, 1000.0, 0, 5, 200)   # sol de 1000 W/m² → 2.534 kW disponíveis
    leitura = PL.passo(h, {"A": 0.6, "BC": 0.6})
    assert leitura.carga_entregue == pytest.approx({"A": 0.6, "BC": 0.6}, rel=1e-3)


def test_pedido_acima_do_sol_e_reduzido():
    h = PL.Hora(8, 150.0, 0, 5, 250)     # sol fraco
    leitura = PL.passo(h, {"A": 1.0, "BC": 1.0})
    assert leitura.carga_entregue["A"] < 1.0
    assert leitura.potencia_consumida_kw == pytest.approx(leitura.potencia_disponivel_kw, rel=1e-3)


def test_sol_fraco_abaixo_da_carga_minima_nao_produz():
    h = PL.Hora(18, 10.0, 0, 5, 300)     # sol muito fraco: menos que 15% das duas pilhas
    leitura = PL.passo(h, {"A": 1.0, "BC": 1.0})
    assert leitura.carga_entregue == {"A": 0.0, "BC": 0.0}
    assert leitura.h2_kg_h == 0


def test_nenhuma_carga_entregue_fica_entre_zero_e_o_minimo():
    for h in PL.ler_dia(DIA):
        leitura = PL.passo(h, {"A": 1.0, "BC": 1.0})
        for v in leitura.carga_entregue.values():
            assert v == 0 or v >= PL.CARGA_MINIMA - 1e-9


def test_potencia_solar_do_pecem_perto_de_3_mwp_por_pico():
    # 2.979 kWp × 0,85 × 1000 W/m² → cerca de 2,5 MW no pico (TCC, Tabela 1)
    assert PL.potencia_solar_kw(1000.0) == pytest.approx(2979 * 0.76, rel=1e-3)
