"""Itens 1 e 2: a planta publica o ambiente e o sistema; cada sensor (programa próprio) mostra o
valor real com o erro típico do sensor."""
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest
from pymodbus.client import ModbusTcpClient

from planta_virtual import ambiente as AM
from planta_virtual import medicoes as MD
from planta_virtual import planta as PL
from sensores.sensor_generico import SENSORES

RAIZ = Path(__file__).resolve().parent.parent
TESTADOS = ["potencia_solar", "temperatura_ar", "umidade_ar", "temperatura_pilha", "pressao", "condutividade"]


def _aberta(porta, tentativas=40):
    for _ in range(tentativas):
        try:
            with socket.create_connection(("127.0.0.1", porta), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.1)
    return False


@pytest.fixture(scope="module")
def ambiente_no_ar():
    procs = []
    if not _aberta(5200, 1):
        procs.append(subprocess.Popen([sys.executable, "-m", "planta_virtual.servidor"], cwd=RAIZ,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        assert _aberta(5200)
    for nome in TESTADOS:
        procs.append(subprocess.Popen([sys.executable, "-m", "sensores.sensor_generico", nome], cwd=RAIZ,
                                      stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    for nome in TESTADOS:
        assert _aberta(SENSORES[nome]["porta"]), nome
    # publica uma hora de sol de 12h com 60% de carga na pilha A
    cargas = {"A": 0.6, "BC": 0.0}
    leitura = PL.passo(PL.Hora(12, 1000.0, 0, 5, 200), cargas)
    MD.publicar(900.0, cargas, leitura)
    AM.publicar_ambiente(12, 0.6)
    time.sleep(2.0)
    yield
    for p in procs:
        p.terminate()
        p.wait(timeout=10)


def _ler(porta):
    c = ModbusTcpClient("127.0.0.1", port=porta)
    assert c.connect()
    try:
        return c.read_input_registers(0, 1).registers[0]
    finally:
        c.close()


def _verdade(reg):
    c = ModbusTcpClient("127.0.0.1", port=5200)
    assert c.connect()
    try:
        return c.read_holding_registers(reg, 1).registers[0]
    finally:
        c.close()


@pytest.mark.parametrize("nome", TESTADOS)
def test_sensor_mostra_o_valor_real_com_o_erro_do_sensor(ambiente_no_ar, nome):
    cfg = SENSORES[nome]
    real = _verdade(cfg["reg"])
    medido = _ler(cfg["porta"])
    limite = max(3 * cfg["erro"] * real, 2)     # 3 desvios-padrão do erro típico (ou 2 unidades)
    assert abs(medido - real) <= limite, (nome, real, medido, limite)


def test_temperatura_do_ar_e_real_do_open_meteo_para_as_12h(ambiente_no_ar):
    real = _verdade(16) / 10
    assert abs(real - 25.0) < 0.05        # 25 °C às 12h, do arquivo de clima real
