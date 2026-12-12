"""Curva de tensão da célula e consumo específico, na base PCS (HHV) de Silva (2024).

Base escolhida (confirmada na dissertação, p. 55 e Tabela 6):
- eficiência = HHV / (V_célula × 2F/...), com tensão de Faraday de 1,48 V por célula.
- consumo do stack em kWh/kg = (1,48 / eficiência) × 26,59 kWh/kg por volt.

Os auxiliares (10,65%) e o retificador (94,61%) vêm da Tabela 1 do TCC.
"""
import numpy as np

from . import pecem as P

V_FARADAY = 1.48          # tensão termoneutra na base HHV (Silva 2024, Tabela 6)
AUXILIARES = 0.1065       # perda média nos auxiliares (Silva 2024, Tabela 7; TCC Tabela 1)
RETIFICADOR = 0.9461      # eficiência do retificador (TCC Tabela 1)

# Pontos medidos (carga da pilha → eficiência média), Silva 2024, p. 62, Figura 35.
CARGA_MEDIDA = np.array([1.00, 0.75, 0.62, 0.45])
EFICIENCIA_MEDIDA = np.array([0.70, 0.72, 0.75, 0.79])


def kwh_por_kg_por_volt() -> float:
    """Energia de 1 kg de H2 por volt de tensão de célula, em kWh."""
    mol = 1000.0 / P.MASSA_MOLAR_H2_G_MOL
    joules = 2.0 * P.FARADAY_C_MOL * mol * 1.0
    return joules / 3.6e6


def ajuste_tensao(carga: np.ndarray = CARGA_MEDIDA, eficiencia: np.ndarray = EFICIENCIA_MEDIDA):
    """Ajuste linear V_célula = a + b × carga, a partir das eficiências medidas. Devolve (a, b)."""
    v = V_FARADAY / eficiencia
    m = np.vstack([np.ones_like(carga), carga]).T
    (a, b), *_ = np.linalg.lstsq(m, v, rcond=None)
    return float(a), float(b)


def tensao_celula(carga: float) -> float:
    a, b = ajuste_tensao()
    return a + b * carga


def consumo_stack_kwh_kg(eficiencia: float) -> float:
    return V_FARADAY / eficiencia * kwh_por_kg_por_volt()


def consumo_planta_kwh_kg(eficiencia: float) -> float:
    return consumo_stack_kwh_kg(eficiencia) / RETIFICADOR * (1 + AUXILIARES)
