"""Etapa 5: um ano simulado para o aplicativo."""
import json

import pytest

from simulacao import ano_simulado as an
from simulacao import config as C


@pytest.fixture(scope="module")
def pacote():
    return an.gerar()


def test_ano_com_troca_tem_aviso_troca_e_manutencao(pacote):
    a = pacote["anos"]["troca"]
    tipos = [x["tipo"] for x in a["alertas"]]
    assert tipos == ["aviso", "troca", "manutencao"]
    d_aviso, d_troca, d_man = (x["dia"] for x in a["alertas"])
    assert d_aviso < d_troca < d_man
    assert abs((d_man - d_troca) - C.ATRASO_TROCA_DIAS) <= 1
    # o alerta de troca vem perto do dia em que a capacitância real chega a 95%
    c = [x["c_real"] for x in a["dias"]]
    assert abs(c[d_troca] - C.C_TROCA_FRACAO) < 0.004
    assert c[d_man + 1] > 0.99


def test_estimativa_acompanha_a_real(pacote):
    for x in pacote["anos"]["troca"]["dias"][::20]:
        assert abs(x["c_est"] - x["c_real"]) < 0.015


def test_ano_ignorado_chega_ao_ripple_perigoso_e_espera(pacote):
    a = pacote["anos"]["ignorado"]
    assert sum(x["horas_espera"] for x in a["dias"]) > 10.0
    assert any(x["tipo"] == "ripple" for x in a["alertas"])
    assert max(x["ripple_depois_max"] for x in a["dias"]) > C.LIMITE_DANO_PP
    assert a["dias"][-1]["c_real"] < 0.45
    assert not any(x["tipo"] == "manutencao" for x in a["alertas"])


def test_prejuizo_evitado_acumulado_cresce_no_ano_com_troca(pacote):
    ac = [x["prejuizo_evitado_acum_brl"] for x in pacote["anos"]["troca"]["dias"]]
    assert ac[-1] > 5e4 and all(b >= a - 1e-6 for a, b in zip(ac, ac[1:]))


def test_arquivos_do_app_existem_e_batem(pacote):
    j = json.loads((an.SAIDA / "ano_simulado.json").read_text(encoding="utf-8"))
    assert j["meta"]["aviso"].startswith("DADOS SIMULADOS")
    assert (an.SAIDA / "ano_simulado.js").read_text(encoding="utf-8").startswith("window.ANO_SIMULADO")
    am = j["anos"]["troca"]["amostras"]
    assert len({len(v) for v in am.values()}) == 1
