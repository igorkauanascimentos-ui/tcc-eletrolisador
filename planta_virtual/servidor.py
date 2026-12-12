"""Planta virtual como programa próprio (porta 5200): guarda o valor REAL de cada grandeza.

Ninguém lê daqui diretamente, exceto os sensores. O CLP só recebe o que os sensores informam.
Mapa (holding registers, mesmas unidades de planta_virtual/medicoes.py):
  HR4 sol kW | HR5 tensão A (cV) | HR6 corrente A (A) | HR7 H2 A (x100) | HR8 tensão BC (cV)
  HR9 corrente BC (A) | HR10 H2 BC (x100) | HR11 consumo (kW) | HR12 H2 total (x100)
  HR13 inversor (kW) | HR14 retificador (kW) | HR15 carga A (x1000)
"""
import asyncio

from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

PORTA_PLANTA = 5200
TAMANHO = 32


def criar_contexto():
    hr = ModbusSequentialDataBlock(0, [0] * TAMANHO)
    ir = ModbusSequentialDataBlock(0, [0] * TAMANHO)
    dispositivo = ModbusSlaveContext(hr=hr, ir=ir)
    return ModbusServerContext(slaves=dispositivo, single=True), dispositivo


async def principal(porta=PORTA_PLANTA):
    contexto, _ = criar_contexto()
    await StartAsyncTcpServer(context=contexto, address=("127.0.0.1", porta))


if __name__ == "__main__":
    asyncio.run(principal())
