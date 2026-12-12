"""Gerador de janelas de corrente (em pu, média 1,0) para as 5 classes.

As classes 1 e 4 usam a forma de onda do modelo do buck no ponto de operação (potência P);
as demais são formas ideais. A amplitude de todas cresce com 1/P, como o ripple relativo do buck.
"""
from dataclasses import dataclass

import numpy as np
from scipy.signal import sawtooth

from . import config as C
from . import planta
from .buck import rede_base, forma_onda, n_max, pico_a_pico

_MOD = planta.modulo(C.M_MODULOS)


@dataclass
class Meta:
    classe: int
    p_pu: float
    amp_pp: float          # ripple total pico a pico (pu), sem deriva nem degrau
    amp10k_pp: float       # parte de 10 kHz
    nocivo: bool


def _ripple_buck(p_pu, rng, t, fs):
    """Ripple de 10 kHz do modelo do buck, em pu, com variação de frequência, indutor e fase."""
    pt = planta.ponto_operacao(p_pu, _MOD)
    f_fator = 1.0 + rng.uniform(-C.JITTER_FREQ, C.JITTER_FREQ)
    l_fator = 1.0 + rng.uniform(-C.TOL_L_BUCK, C.TOL_L_BUCK)
    rede = rede_base(pt, _MOD, l_fator=l_fator, f_fator=f_fator)
    nmax = n_max(fs, rede.f_sw)
    coef = rede.harmonicas(nmax)["i_stack"] / pt.i_dc_a
    t0 = rng.uniform(0.0, 1.0 / rede.f_sw)
    x = forma_onda(coef, rede.f_sw, t + t0)
    return x, pico_a_pico(coef, rede.f_sw, pontos=800)


def _lf(classe, p_pu, rng, t):
    amp_pp = rng.uniform(*C.AMP_BASE_PP_LF) / p_pu
    f = (C.F_LF_TRI_HZ if classe == 2 else C.F_LF_SEN_HZ) * (1 + rng.uniform(-C.JITTER_FREQ, C.JITTER_FREQ))
    fase = rng.uniform(0, 2 * np.pi)
    if classe == 2:
        return 0.5 * amp_pp * sawtooth(2 * np.pi * f * t + fase, 0.5), amp_pp
    return 0.5 * amp_pp * np.sin(2 * np.pi * f * t + fase), amp_pp


def gerar_janela(classe: int, p_pu: float, rng: np.random.Generator, fs: float = C.FS_HZ):
    """Retorna (sinal ideal em pu, Meta). O sinal ainda não passou pela cadeia de medição."""
    n = int(round(C.JANELA_S * fs))
    t = np.arange(n) / fs
    ripple = np.zeros(n)
    amp_pp, amp10 = 0.0, 0.0
    if classe in (1, 4):
        x, amp10 = _ripple_buck(p_pu, rng, t, fs)
        ripple = ripple + x
        amp_pp = amp10
    if classe in (2, 3):
        x, amp_pp = _lf(classe, p_pu, rng, t)
        ripple = ripple + x
    if classe == 4:
        amp120 = rng.uniform(*C.AMP_BASE_PP_LF) / p_pu
        f = C.F_MISTO_HZ * (1 + rng.uniform(-C.JITTER_FREQ, C.JITTER_FREQ))
        ripple = ripple + 0.5 * amp120 * np.sin(2 * np.pi * f * t + rng.uniform(0, 2 * np.pi))
        amp_pp = float(ripple.max() - ripple.min())
    # média 1,0 com deriva lenta e, às vezes, um degrau
    media = 1.0 + rng.uniform(0, C.DERIVA_LENTA_PU) * np.sin(
        2 * np.pi * rng.uniform(5, 30) * t + rng.uniform(0, 2 * np.pi))
    if rng.random() < 0.5:
        media = media + rng.normal(0, C.DEGRAU_PU) * (t > rng.uniform(0.1, 0.9) * C.JANELA_S)
    nocivo = classe in C.CLASSES_NOCIVAS and amp10 >= C.LIMITE_DANO_PP
    return media + ripple, Meta(classe, p_pu, float(amp_pp), float(amp10), bool(nocivo))


def gerar_lote(n_por_classe: int, semente: int, faixa_p=(C.P_MIN_OPERACAO_PU, 1.0), fs: float = C.FS_HZ):
    """Gera n_por_classe janelas por classe. Retorna (sinais float32, lista de Meta)."""
    rng = np.random.default_rng(semente)
    n = int(round(C.JANELA_S * fs))
    sinais = np.empty((5 * n_por_classe, n), dtype=np.float32)
    metas = []
    k = 0
    for classe in range(5):
        for _ in range(n_por_classe):
            p = rng.uniform(*faixa_p)
            x, m = gerar_janela(classe, p, rng, fs)
            sinais[k] = x
            metas.append(m)
            k += 1
    return sinais, metas
