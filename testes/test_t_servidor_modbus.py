"""Etapa 5 (parte 2): o CLP responde por Modbus TCP, como um processo separado da API."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from pymodbus.client import ModbusTcpClient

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


@pytest.fixture(scope="module")
def clp_rodando():
    processo = subprocess.Popen([sys.executable, "-m", "clp.servidor"], cwd=RAIZ,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        assert _porta_aberta(PORTA), "o servidor do CLP não abriu a porta"
        yield
    finally:
        processo.terminate()
        processo.wait(timeout=10)


def _cliente():
    c = ModbusTcpClient("127.0.0.1", port=PORTA)
    assert c.connect()
    return c


def _ler_situacao(c, esperado_contador, tempo_s=5):
    fim = time.time() + tempo_s
    while time.time() < fim:
        r = c.read_input_registers(0, 4)
        if r.registers[3] == esperado_contador:
            return r.registers
        time.sleep(0.2)
    raise AssertionError("o CLP não processou o pedido a tempo")


def test_pedido_valido_e_aceito_pelo_modbus(clp_rodando):
    c = _cliente()
    try:
        c.write_registers(2, [2000])          # sol: 2.000 kW
        c.write_registers(0, [600, 0])        # pedido A = 0,6; pedido BC = 0 (sem tocar no sol)
        c.write_registers(3, [1])             # contador 1 = novo pedido
        ir = _ler_situacao(c, 1)
        assert ir[0] == 600
        assert ir[1] == 0
        assert ir[2] == 1                     # aceito
    finally:
        c.close()


def test_pedido_abaixo_do_minimo_e_recusado_pelo_modbus(clp_rodando):
    c = _cliente()
    try:
        c.write_registers(2, [2000])
        c.write_registers(0, [50, 0])         # 0,05 da pilha A: abaixo de 15%
        c.write_registers(3, [2])
        ir = _ler_situacao(c, 2)
        assert ir[0] == 0
        assert ir[2] == 0                     # recusado
    finally:
        c.close()
