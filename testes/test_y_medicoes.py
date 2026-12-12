"""Etapa 1 (integração): a planta publica as medições e elas chegam ao CLP (IR4 a IR15)."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from pymodbus.client import ModbusTcpClient

from planta_virtual import medicoes as MD
from planta_virtual import planta as PL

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


def test_medicoes_chegam_ao_clp_e_batem_com_a_planta():
    sol = 900.0
    cargas = {"A": 0.6, "BC": 0.0}
    leitura = PL.passo(PL.Hora(12, 1000.0, 0, 5, 200), cargas)
    esperado = MD.valores(sol, cargas, leitura)
    assert MD.publicar(sol, cargas, leitura)
    c = ModbusTcpClient("127.0.0.1", port=PORTA)
    assert c.connect()
    try:
        # Espera o CLP refletir a publicação (sob carga, 1 s fixo não basta). Limite de 8 s.
        limite = time.time() + 8.0
        pares_espera = [(0, 0), (1, 2), (2, 5), (3, 8)]   # (IR-4, esperado), mesmos índices do teste abaixo
        while True:
            ir = list(c.read_input_registers(4, 12).registers)
            pronto = all(abs(ir[i] - esperado[j]) <= 0.05 * max(abs(esperado[j]), 1) + 2 for i, j in pares_espera)
            if pronto or time.time() > limite:
                break
            time.sleep(0.2)
        # O CLP lê os sensores (cada um com seu erro típico), não a planta direto. Por isso a conferência
        # é por tolerância: IR (CLP) contra o valor real da planta (esperado), no mesmo índice do sensor.
        pares = [(0, 0, 0.05), (1, 2, 0.05), (2, 5, 0.05), (3, 8, 0.05)]   # (IR-4, esperado, tolerância)
        for i_ir, i_esp, tol in pares:
            real = esperado[i_esp]
            assert abs(ir[i_ir] - real) <= tol * max(abs(real), 1) + 2, (i_ir, ir[i_ir], real)
        assert ir[0] > 0                        # sol chegou
        assert ir[1] > 0                        # corrente da pilha A (carga 0,6 > 0)
        assert ir[10] == 0                      # IR14: bit de estado; 0 = todos os sensores responderam
    finally:
        c.close()
