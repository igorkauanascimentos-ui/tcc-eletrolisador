"""Etapa 3 (parte 1): produção de hidrogênio pela lei de Faraday, com os números da Tabela 1."""
import pytest

from planta_virtual import faraday as F


def test_producao_plena_carga_bate_com_a_conta_a_mao():
    # Pilha A: 120 × 3.750 A / (2 × 96.485) × 2,016 g/mol → ≈ 16,9 kg/h
    assert F.producao_kg_h(120, 3750) == pytest.approx(16.9, rel=0.01)
    # Pilha BC: 142 × 900 A → ≈ 4,8 kg/h
    assert F.producao_kg_h(142, 900) == pytest.approx(4.8, rel=0.01)


def test_planta_inteira_a_plena_carga_produz_cerca_de_21_7_kg_h():
    assert F.producao_planta_kg_h() == pytest.approx(21.7, rel=0.01)


def test_producao_cresce_com_a_corrente():
    baixa = F.producao_planta_kg_h({"A": 0.5, "BC": 0.5})
    alta = F.producao_planta_kg_h({"A": 1.0, "BC": 1.0})
    assert baixa == pytest.approx(alta / 2, rel=1e-9)


def test_pilha_desligada_nao_produz():
    assert F.producao_planta_kg_h({"A": 0.0, "BC": 0.0}) == 0.0
