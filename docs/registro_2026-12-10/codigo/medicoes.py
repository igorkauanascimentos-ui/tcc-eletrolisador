"""Medições da planta publicadas no CLP (cada hora).

A planta escreve nos registradores HR4 a HR15. Os sensores leem daqui (cada um com seu erro típico) e
o CLP guarda os valores medidos em IR4 a IR13, de onde o ScadaBR e o canal leem. Unidades (inteiros nos
registradores):
  HR4  sol (kW)                      HR5  tensão da pilha A (centésimos de V)
  HR6  corrente da pilha A (A)       HR7  H2 da pilha A (kg/h × 100)
  HR8  tensão da pilha BC (cV)       HR9  corrente da pilha BC (A)
  HR10 H2 da pilha BC (kg/h × 100)   HR11 consumo da planta (kW)
  HR12 H2 total (kg/h × 100)         HR13 potência do inversor (kW)
  HR14 potência do retificador (kW)  HR15 carga aplicada na pilha A (× 1000)
  HR22 contador de horas publicadas (muda a cada publicação; o tanque usa para não perder horas iguais)
"""
import time

from pymodbus.client import ModbusTcpClient

from . import curva as C
from . import pecem as P
from . import planta as PL

CLP_HOST = "127.0.0.1"
CLP_PORTA = 5020
PLANTA_PORTA = 5200   # a planta guarda o valor real; os sensores leem daqui
REG_CONTADOR = 22
_contador = int(time.time()) % 65536   # começa de um valor diferente a cada execução


def valores(sol_kw: float, cargas: dict, leitura) -> list[int]:
    a, bc = cargas["A"], cargas["BC"]
    pa, pbc = P.PILHAS["A"], P.PILHAS["BC"]
    v_a = pa["celulas"] * C.tensao_celula(a) if a > 0 else 0.0
    v_bc = pbc["celulas"] * C.tensao_celula(bc) if bc > 0 else 0.0
    i_a = pa["corrente_a"] * a
    i_bc = pbc["corrente_a"] * bc
    h2_a = PL.F.producao_kg_h(pa["celulas"], i_a) if a > 0 else 0.0
    h2_bc = PL.F.producao_kg_h(pbc["celulas"], i_bc) if bc > 0 else 0.0
    return [
        int(round(sol_kw)),
        int(round(v_a * 100)),
        int(round(i_a)),
        int(round(h2_a * 100)),
        int(round(v_bc * 100)),
        int(round(i_bc)),
        int(round(h2_bc * 100)),
        int(round(leitura.potencia_consumida_kw)),
        int(round((h2_a + h2_bc) * 100)),
        int(round(min(sol_kw, leitura.potencia_consumida_kw))),
        int(round(leitura.potencia_consumida_kw)),
        int(round(a * 1000)),
    ]


def publicar(sol_kw: float, cargas: dict, leitura, porta: int = PLANTA_PORTA) -> bool:
    """Escreve o valor real da planta no servidor da planta. Devolve False se ele não estiver no ar."""
    global _contador
    cliente = ModbusTcpClient(CLP_HOST, port=porta)
    if not cliente.connect():
        return False
    try:
        # registrador de 16 bits: valor acima de 65535 satura (no cenário B, o corte da usina inteira pode passar disso;
        # a decisão recebe o corte direto da API, não pelo registrador)
        cliente.write_registers(4, [min(max(v, 0), 65535) for v in valores(sol_kw, cargas, leitura)])
        _contador = (_contador + 1) % 65536
        cliente.write_registers(REG_CONTADOR, [_contador])
        return True
    finally:
        cliente.close()
