"""Retificador (conversor AC → DC das pilhas), programa próprio, porta 5300.

Lê da planta a potência que entra (consumo, HR11) e mostra:
  IR0 entrada AC (kW)   IR1 saída DC para as pilhas (kW)   IR2 perdas (kW)   IR3 eficiência (×100)
A eficiência é a do TCC (Tabela 1): 94,61 %.
"""
import asyncio

from pymodbus.client import ModbusTcpClient
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

PORTA_RETIFICADOR = 5300
PORTA_PLANTA = 5200
EFICIENCIA = 0.9461          # TCC, Tabela 1 (medido por Silva 2024)
INTERVALO_S = 0.5


def saida_dc(entrada_ac_kw: float) -> tuple[int, int, int, int]:
    dc = round(entrada_ac_kw * EFICIENCIA)
    perdas = round(entrada_ac_kw) - dc
    return round(entrada_ac_kw), dc, perdas, round(EFICIENCIA * 100)


def ler_consumo():
    c = ModbusTcpClient("127.0.0.1", port=PORTA_PLANTA)
    if not c.connect():
        return None
    try:
        r = c.read_holding_registers(11, 1)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return r.registers[0]
    finally:
        c.close()


async def laco(dispositivo):
    while True:
        consumo = await asyncio.to_thread(ler_consumo)
        if consumo is not None:
            dispositivo.setValues(4, 0, list(saida_dc(consumo)))
        await asyncio.sleep(INTERVALO_S)


async def principal(porta=PORTA_RETIFICADOR):
    hr = ModbusSequentialDataBlock(0, [0] * 16)
    ir = ModbusSequentialDataBlock(0, [0] * 16)
    dispositivo = ModbusSlaveContext(hr=hr, ir=ir)
    contexto = ModbusServerContext(slaves=dispositivo, single=True)
    asyncio.create_task(laco(dispositivo))
    await StartAsyncTcpServer(context=contexto, address=("127.0.0.1", porta))


if __name__ == "__main__":
    asyncio.run(principal())
