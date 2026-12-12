"""Etapa 5: o CLP aceita pedidos válidos, recusa os inválidos e leva a planta ao modo padrão."""
from clp.clp import Clp, WATCHDOG_S


def test_pedido_valido_e_aceito():
    c = Clp()
    r = c.receber(0, {"A": 0.6, "BC": 0.0}, potencia_disponivel_kw=2000)
    assert r.aceito
    assert r.carga_aplicada == {"A": 0.6, "BC": 0.0}


def test_carga_acima_de_um_e_recusada():
    r = Clp().receber(0, {"A": 1.2, "BC": 0.0}, potencia_disponivel_kw=2000)
    assert not r.aceito
    assert r.carga_aplicada == {"A": 0.0, "BC": 0.0}


def test_carga_abaixo_do_minimo_e_recusada():
    r = Clp().receber(0, {"A": 0.05, "BC": 0.0}, potencia_disponivel_kw=2000)
    assert not r.aceito
    assert "abaixo do mínimo" in r.motivo


def test_pedido_acima_do_sol_e_recusado():
    # 0,9 da pilha A consome mais de 300 kW: com só 300 kW de sol, o CLP recusa
    r = Clp().receber(0, {"A": 0.9, "BC": 0.0}, potencia_disponivel_kw=300)
    assert not r.aceito
    assert "acima" in r.motivo


def test_recusa_fica_no_registro():
    c = Clp()
    c.receber(0, {"A": 0.05, "BC": 0.0}, potencia_disponivel_kw=2000)
    c.receber(60, {"A": 0.6, "BC": 0.0}, potencia_disponivel_kw=2000)
    assert len(c.registro) == 2
    assert c.registro[0]["aceito"] is False
    assert c.registro[1]["aceito"] is True


def test_watchdog_leva_ao_modo_padrao_quando_o_controlador_fica_mudo():
    c = Clp()
    c.receber(0, {"A": 0.6, "BC": 0.0}, potencia_disponivel_kw=2000)
    assert c.verificar_watchdog(WATCHDOG_S - 1) is None
    r = c.verificar_watchdog(WATCHDOG_S + 1)
    assert r is not None
    assert r.carga_aplicada == {"A": 0.0, "BC": 0.0}
    assert "watchdog" in r.motivo
