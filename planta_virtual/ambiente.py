"""Parâmetros do ambiente e do sistema, cada um com a origem.

REAL (medido, publicado): temperatura do ar e umidade (Open-Meteo, Pecém 2025, arquivo do SAM).
ESTIMATIVA (sem medição pública para este caso, marcado como tal):
  temperatura da pilha, pressão de operação, condutividade da água, pureza do H₂ no O₂.
"""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ARQUIVO_CLIMA = RAIZ / "dados_demo" / "sam" / "clima_pecem_2025.csv"

PRESSAO_OPERACAO_BAR = 30.0          # ESTIMATIVA: pressão de operação típica de PEM (não medida em Silva 2024)
CONDUTIVIDADE_AGUA_US_CM = 0.5       # ESTIMATIVA: água de alimentação de alta pureza (faixa típica, não medida)
PUREZA_H2_NO_O2_PCT = 0.3            # ESTIMATIVA: fração de H₂ no O₂ (cruzamento de gás, faixa típica)
TEMP_PILHA_BASE_C = 27.0             # ESTIMATIVA: pilha parada, igual ao ambiente
TEMP_PILHA_DELTA_C = 33.0            # ESTIMATIVA: aquecimento a plena carga (≈ 60 °C)


def clima_por_hora() -> dict:
    """Temperatura e umidade reais do ar, por hora do dia 28/04/2025 (Open-Meteo)."""
    with open(ARQUIVO_CLIMA, encoding="utf-8", newline="") as f:
        linhas = list(csv.reader(f))[2:]
    saida = {}
    for r in linhas:
        if r[0] == "2025" and r[1] == "4" and r[2] == "28":
            saida[int(r[3])] = {"temp_ar_c": float(r[8]), "umidade_pct": float(r[10])}
    return saida


def temperatura_pilha_c(carga_a: float, temp_ar_c: float) -> float:
    return round(temp_ar_c + TEMP_PILHA_DELTA_C * carga_a, 1)


# Registradores da planta para o ambiente e o sistema (HR16 a HR21), com a escala de cada um.
#   HR16 temperatura do ar (×10 °C)  HR17 umidade (×10 %)  HR18 temperatura da pilha A (×10 °C)
#   HR19 pressão (bar)  HR20 condutividade (×100 µS/cm)  HR21 pureza H₂ no O₂ (×100 %)
def valores_ambiente(hora: int, carga_a: float) -> list[int]:
    ar = clima_por_hora().get(hora, {"temp_ar_c": 25.0, "umidade_pct": 80.0})
    return [
        int(round(ar["temp_ar_c"] * 10)),
        int(round(ar["umidade_pct"] * 10)),
        int(round(temperatura_pilha_c(carga_a, ar["temp_ar_c"]) * 10)),
        int(round(PRESSAO_OPERACAO_BAR)),
        int(round(CONDUTIVIDADE_AGUA_US_CM * 100)),
        int(round(PUREZA_H2_NO_O2_PCT * 100)),
    ]


def publicar_ambiente(hora: int, carga_a: float, porta: int = 5200) -> bool:
    from pymodbus.client import ModbusTcpClient
    c = ModbusTcpClient("127.0.0.1", port=porta)
    if not c.connect():
        return False
    try:
        c.write_registers(16, valores_ambiente(hora, carga_a))
        return True
    finally:
        c.close()
