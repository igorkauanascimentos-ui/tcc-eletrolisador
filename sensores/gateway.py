"""Endereço central dos sensores (porta 8100). Os sensores (ESP32 no Wokwi) consultam aqui.

GET /leituras   -> todas as grandezas da planta, como o valor REAL (fonte: planta, porta 5200)
GET /temperatura_pilha_A -> temperatura da pilha A (°C), estimativa do projeto
"""
from fastapi import FastAPI
from pymodbus.client import ModbusTcpClient

app = FastAPI(title="Gateway dos sensores")
PLANTA = ("127.0.0.1", 5200)
TEMP_AMBIENTE_C = 27.0   # estimativa: temperatura média do ar em Pecém


def _ler_planta():
    c = ModbusTcpClient(PLANTA[0], port=PLANTA[1])
    if not c.connect():
        return None
    try:
        r = c.read_holding_registers(4, 12)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            return None
        return list(r.registers)
    finally:
        c.close()


def temperatura_pilha_c(carga_a_milesimos: int) -> float:
    """Estimativa: a pilha esquenta com a carga (de 27 °C parada a cerca de 60 °C a plena carga)."""
    carga = carga_a_milesimos / 1000.0
    return round(TEMP_AMBIENTE_C + 33.0 * carga, 1)


@app.get("/leituras")
def leituras():
    v = _ler_planta()
    if v is None:
        return {"disponivel": False, "motivo": "planta fora do ar"}
    return {
        "disponivel": True,
        "sol_kw": v[0],
        "tensao_pilha_A_V": v[1] / 100, "corrente_pilha_A_A": v[2], "h2_pilha_A_kg_h": v[3] / 100,
        "tensao_pilha_BC_V": v[4] / 100, "corrente_pilha_BC_A": v[5], "h2_pilha_BC_kg_h": v[6] / 100,
        "consumo_kw": v[7], "h2_total_kg_h": v[8] / 100,
        "inversor_kw": v[9], "retificador_kw": v[10],
        "temperatura_pilha_A_C": temperatura_pilha_c(v[11]),
        "temperatura_ambiente_C": TEMP_AMBIENTE_C,
    }


@app.get("/temperatura_pilha_A")
def temperatura():
    v = _ler_planta()
    if v is None:
        return {"disponivel": False}
    return {"disponivel": True, "temperatura_pilha_A_C": temperatura_pilha_c(v[11]), "origem": "estimativa do projeto"}
