"""Etapa 4: o firmware em C++ decide igual à lógica em Python."""
import numpy as np
import pytest

from simulacao import config as C
from simulacao import logica_modulo as lm
from simulacao import gerar_firmware as gf
from simulacao import verificar_firmware as vf


@pytest.fixture(scope="module")
def resultado():
    return vf.executar()


def test_firmware_decide_igual_em_todas_as_janelas(resultado):
    assert resultado["estados_iguais"], resultado["janelas_diferentes"]
    assert resultado["janelas"] >= 1000


def test_firmware_mede_igual_ao_python(resultado):
    assert resultado["erro_rel_max_pp"] < 1e-3          # float de 32 bits contra 64 bits
    assert resultado["erro_max_capacitancia"] < 1e-3


def test_roteiro_exercita_espera_e_troca(resultado):
    assert lm.ESPERA in resultado["comandos_vistos"] and lm.NORMAL in resultado["comandos_vistos"]
    assert lm.TROCA in resultado["estados_filtro_vistos"]


def test_parametros_do_firmware_estao_em_dia():
    atual = gf.ARQ.read_text(encoding="utf-8")
    assert atual == gf.texto(), "rode: python -m simulacao.gerar_firmware"


def test_tabela_do_filtro_e_crescente_e_cobre_o_intervalo():
    r, c, r1 = lm.tabela_filtro()
    assert np.all(np.diff(r) > 0) and c.min() <= 0.1 and c.max() >= 1.1
    assert abs(float(np.interp(r1, r, c)) - 1.0) < 2e-3


def test_logica_python_basica():
    par = lm.Parametros(dt_s=0.05, tau_s=3.0, rearme_s=2.0, confirmacoes=3)
    lg = lm.LogicaModulo(par)
    for _ in range(5):                                   # ripple nocivo depois do filtro por 3 janelas seguidas
        s = lg.processar_medidas(0.1, 1.0, 0.045, 1.0)
    assert s["cmd"] == lm.ESPERA and s["ripple_nocivo"]
    for _ in range(40):                                  # rearme depois de 2 s (40 janelas)
        s = lg.processar_medidas(0, 0, 0, 0)
    assert s["cmd"] == lm.NORMAL
