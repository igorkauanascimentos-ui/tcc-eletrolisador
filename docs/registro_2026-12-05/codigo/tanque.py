"""Armazenamento de hidrogênio (tanque), programa próprio, porta 5400.

Lê a produção de H₂ da planta (HR12, kg/h × 100). Cada nova hora publicada pela planta é uma hora de
produção, que entra no tanque. Mostra:
  IR0 nível do tanque (kg)   IR1 nível (%)   IR2 produção da última hora (kg/h × 100)   IR3 tanque cheio (1/0)

Capacidade do tanque: ESTIMATIVA do projeto (o TCC não dá o volume do armazenamento).
"""
import asyncio

from pymodbus.client import ModbusTcpClient
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

PORTA_TANQUE = 5400
PORTA_PLANTA = 5200
CAPACIDADE_KG = 500.0        # ESTIMATIVA: capacidade de armazenamento do projeto
INTERVALO_S = 0.5


def ler_producao():
    c = ModbusTcpClient("127.0.0.1", port=PORTA_PLANTA)
    if not c.connect():
        return None
    try:
        r = c.read_holding_registers(12, 1)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return r.registers[0]
    finally:
        c.close()


class Tanque:
    def __init__(self):
        self.nivel_kg = 0.0
        self.ultimo = None
        self.producao_ultima = 0

    def receber(self, valor_x100: int) -> None:
        """Uma leitura nova da planta: se for diferente da anterior, conta como uma hora de produção."""
        if valor_x100 == self.ultimo:
            return
        self.ultimo = valor_x100
        self.producao_ultima = valor_x100
        self.nivel_kg = min(CAPACIDADE_KG, self.nivel_kg + valor_x100 / 100.0)

    def registradores(self):
        return [round(self.nivel_kg), round(100 * self.nivel_kg / CAPACIDADE_KG), self.producao_ultima,
                1 if self.nivel_kg >= CAPACIDADE_KG else 0]


async def laco(dispositivo, tanque):
    while True:
        valor = await asyncio.to_thread(ler_producao)
        if valor is not None:
            tanque.receber(valor)
            dispositivo.setValues(4, 0, tanque.registradores())
        await asyncio.sleep(INTERVALO_S)


async def principal(porta=PORTA_TANQUE):
    hr = ModbusSequentialDataBlock(0, [0] * 16)
    ir = ModbusSequentialDataBlock(0, [0] * 16)
    dispositivo = ModbusSlaveContext(hr=hr, ir=ir)
    contexto = ModbusServerContext(slaves=dispositivo, single=True)
    asyncio.create_task(laco(dispositivo, Tanque()))
    await StartAsyncTcpServer(context=contexto, address=("127.0.0.1", porta))


if __name__ == "__main__":
    asyncio.run(principal())
