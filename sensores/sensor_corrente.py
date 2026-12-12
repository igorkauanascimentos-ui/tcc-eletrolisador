"""Sensor de corrente das pilhas (programa próprio, porta 5101).

Lê o valor real da planta (porta 5200, HR6 e HR9) e entrega o que um sensor de efeito Hall
entregaria: um erro pequeno e aleatório (ruído) e um atraso de uma leitura. Mostra em:
  IR0 corrente da pilha A (A)     IR1 corrente da pilha BC (A)
"""
import asyncio
import random

from pymodbus.client import ModbusTcpClient
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

PORTA_SENSOR = 5101
PORTA_PLANTA = 5200
RUIDO_RELATIVO = 0.01          # 1% de erro típico de sensor de corrente (estimativa)
INTERVALO_S = 0.5


def ler_planta():
    c = ModbusTcpClient("127.0.0.1", port=PORTA_PLANTA)
    if not c.connect():
        return None
    try:
        r = c.read_holding_registers(6, 4)          # HR6 corrente A, HR7, HR8, HR9 corrente BC
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return {"A": r.registers[0], "BC": r.registers[3]}
    finally:
        c.close()


def com_ruido(valor, rnd):
    return max(0, round(valor * (1 + rnd.gauss(0, RUIDO_RELATIVO))))


async def laco(dispositivo):
    rnd = random.Random(11)
    ultimo = {"A": 0, "BC": 0}              # atraso de uma leitura: mostra o valor anterior
    while True:
        real = await asyncio.to_thread(ler_planta)
        if real is not None:
            dispositivo.setValues(4, 0, [com_ruido(ultimo["A"], rnd), com_ruido(ultimo["BC"], rnd)])
            ultimo = real
        await asyncio.sleep(INTERVALO_S)


async def principal(porta=PORTA_SENSOR):
    hr = ModbusSequentialDataBlock(0, [0] * 16)
    ir = ModbusSequentialDataBlock(0, [0] * 16)
    dispositivo = ModbusSlaveContext(hr=hr, ir=ir)
    contexto = ModbusServerContext(slaves=dispositivo, single=True)
    asyncio.create_task(laco(dispositivo))
    await StartAsyncTcpServer(context=contexto, address=("127.0.0.1", porta))


if __name__ == "__main__":
    asyncio.run(principal())
