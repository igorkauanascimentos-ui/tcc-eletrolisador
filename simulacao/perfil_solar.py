"""Perfil de potência de um dia (céu limpo, sem nuvens) e ripple pelo ponto de operação.

Perfil simplificado (ESTIMATIVA): irradiância relativa sen(π x)^p entre o nascer e o pôr do sol,
convertida em potência do campo solar e limitada à potência nominal do eletrolisador.
Se existir dados/perfil_solar_pecem.csv (colunas: hora, potencia_pu), ele substitui o modelo.
"""
from functools import lru_cache
from pathlib import Path

import numpy as np

from . import config as C
from . import planta
from .buck import rede_base, ripple_pp_pu

CSV = Path(__file__).resolve().parent.parent / "dados" / "perfil_solar_pecem.csv"


def potencia_pu(horas) -> np.ndarray:
    """Potência do eletrolisador em pu da nominal (1,25 MW), ao longo do dia."""
    horas = np.asarray(horas, float)
    if CSV.exists():
        dados = np.loadtxt(CSV, delimiter=",", skiprows=1)
        return np.interp(horas, dados[:, 0], dados[:, 1], left=0.0, right=0.0)
    x = (horas - C.NASCER_SOL_H) / (C.POR_SOL_H - C.NASCER_SOL_H)
    g = np.where((x > 0) & (x < 1), np.sin(np.pi * np.clip(x, 0, 1)) ** C.EXPOENTE_PERFIL, 0.0)
    p_pv = C.PV_POTENCIA_PICO_W * C.PV_EFICIENCIA * g
    return np.minimum(1.0, p_pv / C.POTENCIA_PLANTA_W)


def grade_horas() -> np.ndarray:
    return np.arange(0.0, 24.0, C.PASSO_PERFIL_S / 3600.0)


@lru_cache(maxsize=None)
def tabela_ripple(m: int, pontos: int = 161):
    """Ripple pp (pu) e corrente média por potência, calculados no modelo e depois interpolados."""
    mod = planta.modulo(m)
    grade = np.linspace(C.P_MIN_OPERACAO_PU, 1.0, pontos)
    rip, idc = np.empty(pontos), np.empty(pontos)
    for k, pk in enumerate(grade):
        pt = planta.ponto_operacao(pk, mod)
        rip[k] = ripple_pp_pu(rede_base(pt, mod))
        idc[k] = pt.i_dc_a
    return grade, rip, idc


def ripple_do_dia(m: int = C.M_MODULOS, limite_dano: float = C.LIMITE_DANO_PP):
    """Ripple relativo (pp) no stack a cada instante, com regime e rótulo de nocivo."""
    mod = planta.modulo(m)
    h = grade_horas()
    p = potencia_pu(h)
    grade, rip, idc = tabela_ripple(m)
    opera_antes = p >= C.P_MIN_OPERACAO_PU
    ripple = np.where(opera_antes, np.interp(p, grade, rip), 0.0)
    i_dc = np.where(opera_antes, np.interp(p, grade, idc), 0.0)
    regime = np.full(p.shape, "desligado", dtype=object)
    # modo contínuo exige corrente mínima do indutor > 0: i_dc > ΔI/2, ou seja, ripple_pp < 2
    regime[opera_antes] = np.where(ripple[opera_antes] < 2.0, "continuo", "descontinuo")
    opera = p >= C.P_MIN_OPERACAO_PU
    nocivo = opera & (ripple >= limite_dano)
    return {"hora": h, "p_pu": p, "ripple_pp_pu": ripple, "i_dc_a": i_dc,
            "regime": regime, "opera": opera, "nocivo": nocivo, "mod": mod}


def resumo_dia(d: dict) -> dict:
    passo_h = C.PASSO_PERFIL_S / 3600.0
    h_op = float(d["opera"].sum() * passo_h)
    h_noc = float(d["nocivo"].sum() * passo_h)
    return {
        "horas_operacao_dia": h_op,
        "horas_nocivas_dia": h_noc,
        "fracao_nociva_f_h": h_noc / h_op if h_op else 0.0,
        "horas_operacao_ano": h_op * 365.0,
        "ripple_max_pp_pu": float(d["ripple_pp_pu"].max()),
        "ripple_min_pp_pu": float(d["ripple_pp_pu"][d["opera"]].min()),
        "regimes_descontinuos": int((d["regime"] == "descontinuo").sum()),
    }
