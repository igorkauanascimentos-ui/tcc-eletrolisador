"""Modelo do conversor: tensão chaveada atrás do indutor do buck, resolvida em frequência.

A chave gera uma onda quadrada de 0 a V_in com razão cíclica D. Cada harmônica n da onda
passa por: fonte -> (R_L + jωL_buck) -> nó -> ramos em paralelo (stack e atuador).
Só as componentes alternadas (n >= 1) são calculadas. A média vem do ponto de operação.
"""
from dataclasses import dataclass, field, replace
from typing import Callable, List, Optional, Union

import numpy as np

from . import config as C
from . import planta

Num = Union[float, Callable[[np.ndarray], np.ndarray]]


class Ramo:
    """Ramo série R + jωL + 1/(jωC). R pode depender da frequência."""

    def __init__(self, R: Num, L: float, Cap: Optional[float] = None, nome: str = ""):
        self.R, self.L, self.C, self.nome = R, L, Cap, nome

    def r(self, f):
        f = np.asarray(f, float)
        return self.R(f) if callable(self.R) else self.R * np.ones_like(f)

    def Z(self, f):
        f = np.asarray(f, float)
        w = 2 * np.pi * f
        z = self.r(f) + 1j * w * self.L
        if self.C is not None:
            z = z + 1.0 / (1j * w * self.C)
        return z


@dataclass
class Rede:
    v_in: float
    d: float
    f_sw: float
    l_buck: float
    r_l: float
    i_dc: float                       # corrente média no stack (A)
    stack: Ramo
    paralelos: List[Ramo] = field(default_factory=list)

    def harmonicas(self, nmax: int):
        n = np.arange(1, nmax + 1)
        f = n * self.f_sw
        c = self.v_in * (1 - np.exp(-2j * np.pi * n * self.d)) / (2j * np.pi * n)
        zl = self.r_l + 2j * np.pi * f * self.l_buck
        zs = self.stack.Z(f)
        zb = [r.Z(f) for r in self.paralelos]
        y = 1.0 / zs
        for z in zb:
            y = y + 1.0 / z
        zpar = 1.0 / y
        il = c / (zl + zpar)
        vn = il * zpar
        return {
            "n": n, "f": f, "c": c, "zs": zs, "zb": zb,
            "i_stack": vn / zs, "i_ramos": [vn / z for z in zb], "i_l": il,
        }


def rede_base(pt: planta.Ponto, mod: planta.Modulo, l_fator: float = 1.0, f_fator: float = 1.0) -> Rede:
    """Rede sem atuador, no ponto de operação pt."""
    return Rede(v_in=C.V_ENTRADA_V, d=pt.d, f_sw=C.F_CHAVEAMENTO_HZ * f_fator,
                l_buck=C.L_BUCK_H * l_fator, r_l=C.R_L_BUCK_OHM, i_dc=pt.i_dc_a,
                stack=Ramo(mod.r_stack_ohm, C.L_CABO_H, None, "stack"))


def com_atuador(rede: Rede, atuador) -> Rede:
    """Acrescenta o atuador: ramos em paralelo e/ou impedância em série com o stack."""
    stack = rede.stack
    serie = atuador.serie()
    if serie is not None:
        stack = Ramo(stack.R + serie.R, stack.L + serie.L, None, "stack+serie")
    return replace(rede, stack=stack, paralelos=list(atuador.ramos_paralelo()))


def n_max(fs: float, f_sw: float) -> int:
    return max(1, int(np.floor(fs / 2 / f_sw)))


def forma_onda(coef, f_sw: float, t) -> np.ndarray:
    """x(t) = 2 Re Σ c_n exp(j 2π n f t), com c_n = coef[n-1]."""
    n = np.arange(1, len(coef) + 1)[:, None]
    fase = np.exp(2j * np.pi * n * f_sw * np.asarray(t)[None, :])
    return 2.0 * np.real((np.asarray(coef)[:, None] * fase).sum(axis=0))


def rms(coef) -> float:
    return float(np.sqrt(2.0 * np.sum(np.abs(coef) ** 2)))


def perda_w(corrente, z) -> float:
    """Potência média dissipada na parte resistiva do ramo, por harmônica."""
    return float(2.0 * np.sum(np.abs(corrente) ** 2 * np.real(z)))


def pico_a_pico(coef, f_sw: float, pontos: int = 4000) -> float:
    t = np.arange(pontos) / pontos / f_sw
    x = forma_onda(coef, f_sw, t)
    return float(x.max() - x.min())


def ripple_pp_pu(rede: Rede, nmax: int = 80) -> float:
    """Ripple pico a pico no stack, em pu da corrente média."""
    h = rede.harmonicas(nmax)
    return pico_a_pico(h["i_stack"], rede.f_sw) / rede.i_dc


def ripple_formula_pp_pu(pt: planta.Ponto) -> float:
    """ΔI = V_saída (1 - D) / (L f), dividido pela corrente média (buck em modo contínuo)."""
    di = pt.v_saida_v * (1 - pt.d) / (C.L_BUCK_H * C.F_CHAVEAMENTO_HZ)
    return di / pt.i_dc_a


def remocao_pp(rede_sem: Rede, rede_com: Rede, nmax: int = 80) -> float:
    """Fração do ripple pico a pico removida no stack pelo atuador."""
    a = pico_a_pico(rede_sem.harmonicas(nmax)["i_stack"], rede_sem.f_sw)
    b = pico_a_pico(rede_com.harmonicas(nmax)["i_stack"], rede_com.f_sw)
    return 1.0 - b / a
