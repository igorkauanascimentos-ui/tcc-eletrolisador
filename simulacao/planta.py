"""Planta de referência (EDP, Pecém): conta de Faraday, módulos, stack e ponto de operação."""
from dataclasses import dataclass

import numpy as np

from . import config as C


def produto_celulas_corrente_a() -> float:
    """Soma, sobre todas as células, da corrente de cada uma (N × I), pela lei de Faraday."""
    mol_s = C.H2_KG_H * 1000.0 / C.MASSA_MOLAR_H2_G_MOL / 3600.0
    return 2.0 * C.FARADAY_C_MOL * mol_s


def tensao_celula_v(j_a_cm2: float) -> float:
    return C.V_ATIVACAO_V + C.R_AREA_OHM_CM2 * j_a_cm2


@dataclass(frozen=True)
class Modulo:
    m: int                 # módulos em paralelo
    n_celulas: int         # células em série por módulo
    i_nom_a: float         # corrente de cada módulo (igual à de cada célula)
    v_nom_v: float         # tensão nominal do stack
    p_nom_w: float         # potência elétrica nominal de um módulo
    hfr_ohm: float         # HFR do stack (em série com o cabo)
    r_stack_ohm: float     # HFR mais resistência do cabo


def modulo(m: int = C.M_MODULOS) -> Modulo:
    i = C.J_A_CM2 * C.AREA_CELULA_CM2
    n_total = produto_celulas_corrente_a() / i
    n = int(round(n_total / m))
    v = n * tensao_celula_v(C.J_A_CM2)
    hfr = C.HFR_AREA_OHM_CM2 / C.AREA_CELULA_CM2 * n
    return Modulo(m=m, n_celulas=n, i_nom_a=i, v_nom_v=v, p_nom_w=v * i,
                  hfr_ohm=hfr, r_stack_ohm=hfr + C.R_CABO_OHM)


@dataclass(frozen=True)
class Ponto:
    p_pu: float
    i_dc_a: float
    v_saida_v: float
    d: float


def ponto_operacao(p_pu: float, mod: Modulo) -> Ponto:
    """Ponto de operação de um módulo para potência p_pu (fração da nominal do módulo)."""
    a = C.AREA_CELULA_CM2
    # P = N*A*(V0*J + R*J²) = p_pu * P_nom  ->  R*J² + V0*J - p_pu*P_nom/(N*A) = 0
    c = -p_pu * mod.p_nom_w / (mod.n_celulas * a)
    r, v0 = C.R_AREA_OHM_CM2, C.V_ATIVACAO_V
    j = (-v0 + np.sqrt(v0 * v0 - 4.0 * r * c)) / (2.0 * r)
    v = mod.n_celulas * tensao_celula_v(j)
    return Ponto(p_pu=p_pu, i_dc_a=j * a, v_saida_v=v, d=v / C.V_ENTRADA_V)
