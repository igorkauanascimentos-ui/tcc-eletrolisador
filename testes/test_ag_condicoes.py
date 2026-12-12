"""Item 4 do checklist: cada condição do catálogo tem o comportamento esperado do controlador."""
import pytest

from controlador import condicoes as C
from controlador import premissas as K
from planta_virtual import planta as PL


def test_nuvem_passando_nao_forca_pilha_abaixo_do_minimo():
    r = C.decidir_condicao("nuvem_passando", previsao_kw=[900.0] * 12)
    for c in r["cargas"].values():
        assert c == 0 or c >= K.CARGAS_GRADE[1] - 1e-9
    assert PL.potencia_eletrica_kw(r["cargas"]) <= 150.0 + 1e-6


def test_temperatura_alta_limita_a_carga():
    r = C.decidir_condicao("temperatura_alta")
    assert all(c <= K.CARGA_MAX_COM_TEMP_ALTA + 1e-9 for c in r["cargas"].values())
    assert any("temperatura" in m for m in r["motivos"])


@pytest.mark.parametrize("nome", ["agua_fora_da_faixa", "pureza_do_gas_fora", "sensor_com_falha"])
def test_condicoes_de_parada_deixam_as_pilhas_desligadas(nome):
    r = C.decidir_condicao(nome)
    assert r["cargas"] == {"A": 0.0, "BC": 0.0}
    assert r["motivos"]


def test_todas_as_condicoes_do_catalogo_tem_problema_e_resultado_esperado():
    for nome, c in C.CONDICOES.items():
        assert c["problema"] and c["esperado"], nome
