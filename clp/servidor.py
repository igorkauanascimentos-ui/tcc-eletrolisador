"""Servidor Modbus TCP do CLP de demonstração.

Processo separado. Conversa com a API e com a planta só por Modbus TCP.

Mapa de registradores (holding registers, valores inteiros):
  HR0  pedido da pilha A, em milésimos (0 a 1000)            ← escrito pela API
  HR1  pedido da pilha BC, em milésimos (0 a 1000)           ← escrito pela API
  HR2  potência disponível do sol, em kW                     ← escrito pela planta
  HR3  contador de pedidos (a API soma 1 a cada pedido)      ← escrito pela API (batimento)
  HR16 máscara dos ramos de correção de ripple (bit i = ramo i)  ← escrito pela API; eco em IR16

  IR0  carga aplicada da pilha A, em milésimos               → lido pela API e pela planta
  IR1  carga aplicada da pilha BC, em milésimos              → lido pela API e pela planta
  IR2  situação: 1 = aceito, 0 = recusado, 2 = watchdog      → lido pela API
  IR3  contador do último pedido processado                  → lido pela API
"""
import asyncio
import time

from pymodbus.datastore import ModbusSequentialDataBlock, ModbusServerContext, ModbusSlaveContext
from pymodbus.server import StartAsyncTcpServer

from clp.clp import Clp, WATCHDOG_S

ENDERECO_PADRAO = ("127.0.0.1", 5020)
TAMANHO = 32
# Medições publicadas pela planta em HR4..HR15 (copiadas para IR4..IR15):
#   HR4 sol kW | HR5 tensão A | HR6 corrente A | HR7 H2 A x100 | HR8 tensão BC | HR9 corrente BC
#   HR10 H2 BC x100 | HR11 consumo kW | HR12 H2 total x100 | HR13 inversor kW | HR14 retificador kW | HR15 carga A x1000
INTERVALO_S = 0.2


def criar_contexto():
    hr = ModbusSequentialDataBlock(0, [0] * TAMANHO)
    ir = ModbusSequentialDataBlock(0, [0] * TAMANHO)
    dispositivo = ModbusSlaveContext(hr=hr, ir=ir)
    return ModbusServerContext(slaves=dispositivo, single=True), dispositivo


MEDICOES_INICIO = 4      # HR4 a HR15: a planta escreve as medições aqui
MEDICOES_FIM = 16
MEDICOES = [
    "sol kW", "tensão pilha A (V)", "corrente pilha A (A)", "H2 pilha A (kg/h x100)",
    "tensão pilha BC (V)", "corrente pilha BC (A)", "H2 pilha BC (kg/h x100)",
    "consumo total (kW)", "H2 total (kg/h x100)", "potência do inversor (kW)",
    "potência do retificador (kW)", "carga aplicada A (milésimos)",
]


async def laco_clp(dispositivo, clp: Clp):
    ultimo_contador = None
    ultimo_mudanca = time.monotonic()
    while True:
        agora = time.monotonic()
        pedido_a = dispositivo.getValues(3, 0, 1)[0] / 1000.0
        pedido_bc = dispositivo.getValues(3, 1, 1)[0] / 1000.0
        sol_kw = dispositivo.getValues(3, 2, 1)[0]
        contador = dispositivo.getValues(3, 3, 1)[0]
        # ramos de correção ripple (bits): HR16 é o comando da API, IR16 devolve o que o CLP recebeu
        dispositivo.setValues(4, REG_RAMOS, [dispositivo.getValues(3, REG_RAMOS, 1)[0]])

        if contador != ultimo_contador:
            ultimo_contador = contador
            ultimo_mudanca = agora
            resposta = clp.receber(agora, {"A": pedido_a, "BC": pedido_bc}, float(sol_kw))
            situacao = 1 if resposta.aceito else 0
            aplicada = resposta.carga_aplicada
        elif agora - ultimo_mudanca > WATCHDOG_S:
            aplicada = {"A": 0.0, "BC": 0.0}
            situacao = 2
            clp.verificar_watchdog(agora)
        else:
            await asyncio.sleep(INTERVALO_S)
            continue

        dispositivo.setValues(4, 0, [int(round(aplicada["A"] * 1000)), int(round(aplicada["BC"] * 1000)), situacao, contador or 0])
        await asyncio.sleep(INTERVALO_S)

    # (o laço de cima já grava IR0 a IR3; a cópia das medições da planta está abaixo)


# Sensores que o CLP lê pela rede (cada um é um programa próprio, sensores/sensor_generico.py).
#   nome do sensor: (porta do sensor, registrador de destino no CLP em IR)
SENSORES_LIDOS = {
    "potencia_solar": (5108, 4),
    "corrente_A": (5101, 5),
    "corrente_BC": (5110, 6),
    "vazao_h2": (5109, 7),
    "temperatura_ar": (5103, 8),
    "umidade_ar": (5104, 9),
    "temperatura_pilha": (5102, 10),
    "pressao": (5105, 11),
    "condutividade": (5106, 12),
    "pureza_h2_o2": (5107, 13),
}
REG_RAMOS = 16               # HR16: máscara dos ramos de correção (bit i = ramo i); eco em IR16
REG_ESTADO_SENSORES = 14     # bit i = 1 quando o sensor i não respondeu


def _ler_sensor(porta):
    """Lê o valor (IR0) de um sensor pela rede. Devolve None se o sensor não responder."""
    from pymodbus.client import ModbusTcpClient
    c = ModbusTcpClient("127.0.0.1", port=porta)
    if not c.connect():
        return None
    try:
        r = c.read_input_registers(0, 1)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return r.registers[0]
    finally:
        c.close()


async def leitura_sensores(dispositivo):
    """A cada ciclo, o CLP lê cada sensor pela rede e guarda o valor. Sensor que não responde fica marcado."""
    while True:
        estado = 0
        for i, (nome, (porta, destino)) in enumerate(SENSORES_LIDOS.items()):
            valor = await asyncio.to_thread(_ler_sensor, porta)
            if valor is None:
                estado |= 1 << i
            else:
                dispositivo.setValues(4, destino, [valor])
        dispositivo.setValues(4, REG_ESTADO_SENSORES, [estado])
        await asyncio.sleep(INTERVALO_S)


async def principal(endereco=ENDERECO_PADRAO):
    contexto, dispositivo = criar_contexto()
    clp = Clp(ultimo_pedido_s=time.monotonic())
    asyncio.create_task(laco_clp(dispositivo, clp))
    asyncio.create_task(leitura_sensores(dispositivo))
    await StartAsyncTcpServer(context=contexto, address=endereco)


if __name__ == "__main__":
    asyncio.run(principal())
