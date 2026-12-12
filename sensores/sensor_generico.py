"""Programa de sensor genérico (um processo por sensor), configurado pela tabela SENSORES.

Cada sensor lê UM registrador da planta (porta 5200), acrescenta o erro típico do sensor e
mostra o valor no próprio endereço (IR0). O CLP lê esses endereços pela rede.

Uso:  python -m sensores.sensor_generico temperatura_ar
"""
import asyncio
import random
import sys
import zlib

from pymodbus.client import ModbusTcpClient
from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

PORTA_PLANTA = 5200
INTERVALO_S = 0.5

# nome: porta do sensor, registrador da planta, erro relativo típico, origem do valor
SENSORES = {
    "potencia_solar":  {"porta": 5108, "reg": 4,  "erro": 0.02, "origem": "modelo calibrado (SAM e clima real)"},
    "corrente_A":      {"porta": 5101, "reg": 6,  "erro": 0.01, "origem": "modelo calibrado (Silva 2024)"},
    "corrente_BC":     {"porta": 5110, "reg": 9,  "erro": 0.01, "origem": "modelo calibrado (Silva 2024)"},
    "vazao_h2":        {"porta": 5109, "reg": 12, "erro": 0.01, "origem": "modelo calibrado (Silva 2024)"},
    "temperatura_ar":  {"porta": 5103, "reg": 16, "erro": 0.02, "origem": "REAL: Open-Meteo, Pecém 2025"},
    "umidade_ar":      {"porta": 5104, "reg": 17, "erro": 0.03, "origem": "REAL: Open-Meteo, Pecém 2025"},
    "temperatura_pilha": {"porta": 5102, "reg": 18, "erro": 0.01, "origem": "ESTIMATIVA do projeto"},
    "pressao":         {"porta": 5105, "reg": 19, "erro": 0.02, "origem": "ESTIMATIVA do projeto"},
    "condutividade":   {"porta": 5106, "reg": 20, "erro": 0.05, "origem": "ESTIMATIVA do projeto"},
    "pureza_h2_o2":    {"porta": 5107, "reg": 21, "erro": 0.05, "origem": "ESTIMATIVA do projeto"},
}


def ler_registrador(reg: int):
    c = ModbusTcpClient("127.0.0.1", port=PORTA_PLANTA)
    if not c.connect():
        return None
    try:
        r = c.read_holding_registers(reg, 1)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return r.registers[0]
    finally:
        c.close()


async def laco(dispositivo, cfg, rnd):
    while True:
        real = await asyncio.to_thread(ler_registrador, cfg["reg"])
        if real is not None:
            medido = max(0, round(real * (1 + rnd.gauss(0, cfg["erro"]))))
            dispositivo.setValues(4, 0, [medido])
        await asyncio.sleep(INTERVALO_S)


async def principal(nome: str):
    cfg = SENSORES[nome]
    hr = ModbusSequentialDataBlock(0, [0] * 16)
    ir = ModbusSequentialDataBlock(0, [0] * 16)
    dispositivo = ModbusSlaveContext(hr=hr, ir=ir)
    contexto = ModbusServerContext(slaves=dispositivo, single=True)
    asyncio.create_task(laco(dispositivo, cfg, random.Random(zlib.crc32(nome.encode()))))
    await StartAsyncTcpServer(context=contexto, address=("127.0.0.1", cfg["porta"]))


if __name__ == "__main__":
    asyncio.run(principal(sys.argv[1]))
