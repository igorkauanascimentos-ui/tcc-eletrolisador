"""Armazenamento de hidrogênio (tanque), programa próprio, porta 5400.

Lê a produção de H₂ da planta (HR12, kg/h × 100) e o contador de horas publicadas (HR22). Cada mudança
do contador é uma hora nova de produção, que entra no tanque, mesmo que a produção seja igual à da hora
anterior. Mostra:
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


REG_PRODUCAO = 12
REG_CONTADOR = 22


def ler_producao():
    """Devolve (produção H₂ total em kg/h × 100, contador de horas publicadas) ou None."""
    c = ModbusTcpClient("127.0.0.1", port=PORTA_PLANTA)
    if not c.connect():
        return None
    try:
        r = c.read_holding_registers(REG_PRODUCAO, REG_CONTADOR - REG_PRODUCAO + 1)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return r.registers[0], r.registers[-1]
    finally:
        c.close()


class Tanque:
    def __init__(self):
        self.nivel_kg = 0.0
        self.ultimo_contador = None
        self.producao_ultima = 0

    def receber(self, valor_x100: int, contador: int) -> None:
        """Uma leitura da planta. Cada mudança do contador é uma hora nova de produção."""
        if contador == self.ultimo_contador:
            return
        self.ultimo_contador = contador
        self.producao_ultima = valor_x100
        self.nivel_kg = min(CAPACIDADE_KG, self.nivel_kg + valor_x100 / 100.0)

    def registradores(self):
        return [round(self.nivel_kg), round(100 * self.nivel_kg / CAPACIDADE_KG), self.producao_ultima,
                1 if self.nivel_kg >= CAPACIDADE_KG else 0]


async def laco(dispositivo, tanque):
    while True:
        lido = await asyncio.to_thread(ler_producao)
        if lido is not None:
            tanque.receber(*lido)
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
