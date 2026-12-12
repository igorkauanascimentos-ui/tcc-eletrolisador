"""Etapa 9: falhas injetadas. O sistema tem que aguentar cada falha sem colocar a planta em risco."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pymodbus.client import ModbusTcpClient

from api import clp_cliente
from api import main as APP
from clp.clp import Clp, WATCHDOG_S

RAIZ = Path(__file__).resolve().parent.parent
PORTA = 5020


def _porta_aberta(porta, tentativas=50):
    for _ in range(tentativas):
        try:
            with socket.create_connection(("127.0.0.1", porta), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.1)
    return False


@pytest.fixture(scope="module", autouse=True)
def clp_no_ar():
    if _porta_aberta(PORTA, tentativas=1):
        yield
        return
    processo = subprocess.Popen([sys.executable, "-m", "clp.servidor"], cwd=RAIZ,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        assert _porta_aberta(PORTA)
        yield
    finally:
        processo.terminate()
        processo.wait(timeout=10)


@pytest.fixture()
def cliente():
    APP._estado.cargas = {"A": 0.0, "BC": 0.0}
    return TestClient(APP.app)


def test_falha_1_api_sem_clp_responde_503_e_nao_cai(cliente, monkeypatch):
    def fora(*a, **k):
        raise clp_cliente.ConexaoClp("sem conexão com o CLP")
    monkeypatch.setattr(clp_cliente, "enviar", fora)
    r = cliente.post("/decisao", json={"hora": 12, "potencia_disponivel_kw": 750, "preco_rs_mwh": 0})
    assert r.status_code == 503
    # depois da falha, a API continua respondendo
    assert cliente.get("/oi").status_code == 200


def test_falha_2_sensor_fora_da_faixa_e_recusado_pela_api(cliente):
    r = cliente.post("/decisao", json={"hora": 12, "potencia_disponivel_kw": -50, "preco_rs_mwh": 0})
    assert r.status_code == 422


def test_falha_3_clp_recusa_pedido_acima_do_sol():
    c = ModbusTcpClient("127.0.0.1", port=PORTA)
    assert c.connect()
    try:
        c.write_registers(2, [100])             # sol de 100 kW
        c.write_registers(0, [1000, 0])         # pede carga cheia na pilha A
        c.write_registers(3, [65000])          # contador novo
        for _ in range(50):
            r = c.read_input_registers(0, 4)
            if not getattr(r, "isError", lambda: False)() and r.registers[3] == 65000:
                break
            time.sleep(0.1)
        assert r.registers[2] == 0              # recusado
        assert r.registers[0] == 0              # a pilha não recebeu carga
    finally:
        c.close()


def test_falha_4_controlador_mudo_leva_o_clp_ao_modo_padrao():
    clp = Clp(ultimo_pedido_s=0.0)
    assert clp.verificar_watchdog(WATCHDOG_S - 1) is None
    r = clp.verificar_watchdog(WATCHDOG_S + 1)
    assert r is not None and r.carga_aplicada == {"A": 0.0, "BC": 0.0}


def test_falha_5_sem_previsao_o_controlador_ainda_decide(cliente):
    r = cliente.post("/decisao", json={"hora": 12, "potencia_disponivel_kw": 750, "preco_rs_mwh": 0})
    assert r.status_code == 200
    assert r.json()["clp_aceito"] is True
