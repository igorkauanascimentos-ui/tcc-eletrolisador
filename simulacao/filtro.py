"""Filtro de capacitor de filme: envelhecimento, atenuação de 10 kHz e estimativa da capacitância.

Dois sensores (antes e depois do filtro) medem a amplitude de 10 kHz. A razão entre as duas
amplitudes é a atenuação do filtro: |Zc / (Zc + Zs)|, com Zc a impedância do filtro e Zs a do stack
(com o cabo). Quando a capacitância cai, a razão sobe. O módulo inverte essa relação por uma tabela
e informa a capacitância que sobrou em relação à original (por exemplo, 0,92 = 92%).

Tudo aqui é por módulo (stack). Todos os valores vêm de config.py (a maioria é estimativa).
"""
from functools import lru_cache

import numpy as np

from . import config as C
from . import comparacao as cmp
from . import planta
from .atuadores import Filme
from .buck import Ramo


# ---------------------------------------------------------------- envelhecimento
def capacitancia_rel(idade_anos, t_eol: float = C.T_EOL_ANOS, expoente: float = C.EXPOENTE_ENVELHECIMENTO,
                     perda_eol: float = C.PERDA_C_NO_EOL):
    """C(t)/C0 = 1 - perda_eol (t / t_eol)^expoente. Chega a 1 - perda_eol na idade t_eol."""
    t = np.maximum(np.asarray(idade_anos, float), 0.0)
    return np.clip(1.0 - perda_eol * (t / t_eol) ** expoente, 0.0, 1.0)


def idade_para_capacitancia(c_rel: float, t_eol: float = C.T_EOL_ANOS, expoente: float = C.EXPOENTE_ENVELHECIMENTO,
                            perda_eol: float = C.PERDA_C_NO_EOL) -> float:
    """Idade (anos) em que a capacitância relativa chega a c_rel (inversa de capacitancia_rel)."""
    return float(t_eol * ((1.0 - c_rel) / perda_eol) ** (1.0 / expoente))


# ---------------------------------------------------------------- atenuação medida pelos dois sensores
def _zs(mod, esc: float = 1.0):
    return esc * Ramo(mod.r_stack_ohm, C.L_CABO_H).Z(C.F_CHAVEAMENTO_HZ)


def razao(c_rel, m: int = C.M_MODULOS, zs_esc: float = 1.0, esr_esc: float = 1.0):
    """Atenuação de 10 kHz: |i_stack / i_antes| = |Zc / (Zc + Zs)|. Aceita vetor em c_rel."""
    mod = planta.modulo(m)
    c = np.atleast_1d(np.asarray(c_rel, float))
    u = np.maximum(C.UNIDADES_FILTRO * c, 1e-9)
    f = C.F_CHAVEAMENTO_HZ
    w = 2 * np.pi * f
    zc = (esr_esc * C.ESR_UNIDADE_FILME_OHM / u + 1j * w * (C.ESL_UNIDADE_FILME_H / u + C.L_LIGACAO_FILME_H)
          + 1.0 / (1j * w * u * C.C_UNIDADE_FILME_F))
    zs = _zs(mod, zs_esc)
    r = np.abs(zc / (zc + zs))
    return r if np.ndim(c_rel) else float(r[0])


@lru_cache(maxsize=None)
def _tabela_inversa(m: int):
    c = np.linspace(0.02, 1.3, 600)
    r = razao(c, m)
    ordem = np.argsort(r)
    return r[ordem], c[ordem]


def capacitancia_de_razao(r, razao_cal: float = None, m: int = C.M_MODULOS):
    """Capacitância relativa estimada a partir da razão medida.

    razao_cal: razão medida na instalação (filtro novo). Ela fixa a escala, o que cancela o erro de
    ganho entre os dois sensores. Sem ela, usa-se a razão do modelo.
    """
    r = np.asarray(r, float)
    if razao_cal is not None:
        r = r * razao(1.0, m) / razao_cal
    tr, tc = _tabela_inversa(m)
    return np.interp(r, tr, tc)


def estimar(c_real, idade_anos, rng: np.random.Generator, m: int = C.M_MODULOS):
    """Capacitância relativa estimada, com os erros de uma instalação sorteada.

    A planta real tem impedâncias diferentes do modelo (INCERTEZA_*), os sensores têm ganhos
    diferentes (calibrados na instalação) e uma deriva relativa por ano (não calibrada).
    Cada chamada sorteia uma instalação. Para vários pontos da mesma instalação use `Instalacao`.
    """
    return Instalacao(rng, m).estimar(c_real, idade_anos)


class Instalacao:
    """Uma instalação com erros fixos sorteados (impedâncias, ganho entre os sensores, deriva)."""

    def __init__(self, rng: np.random.Generator, m: int = C.M_MODULOS):
        self.m = m
        self.zs_esc = 1.0 + C.INCERTEZA_Z_STACK * rng.standard_normal()
        self.esr_esc = 1.0 + C.INCERTEZA_ESR_FILTRO * rng.standard_normal()
        self.ganho0 = 1.0 + C.SENSOR_ERRO_GANHO_ENTRE * rng.standard_normal()
        self.deriva_ano = C.SENSOR_DERIVA_GANHO_ANO * rng.standard_normal()
        self.razao_cal = razao(1.0, m, self.zs_esc, self.esr_esc) * self.ganho0

    def razao_medida(self, c_real, idade_anos):
        g = self.ganho0 * (1.0 + self.deriva_ano * np.asarray(idade_anos, float))
        return razao(c_real, self.m, self.zs_esc, self.esr_esc) * g

    def estimar(self, c_real, idade_anos):
        return capacitancia_de_razao(self.razao_medida(c_real, idade_anos), self.razao_cal, self.m)


def erro_da_estimativa(c_grade, idade_anos: float = 0.0, n: int = 400, semente: int = C.SEMENTE_GLOBAL,
                       m: int = C.M_MODULOS):
    """Monte Carlo do erro (C estimada menos C real) em cada capacitância real."""
    rng = np.random.default_rng(semente)
    inst = [Instalacao(rng, m) for _ in range(n)]
    c_grade = np.asarray(c_grade, float)
    est = np.array([i.estimar(c_grade, idade_anos) for i in inst])
    err = est - c_grade[None, :]
    return {"c_real": c_grade.tolist(), "erro_medio": err.mean(axis=0).tolist(),
            "erro_p95_abs": np.quantile(np.abs(err), 0.95, axis=0).tolist()}


def sensibilidade_razao(c_rel: float = 1.0, m: int = C.M_MODULOS) -> float:
    """Variação relativa da razão por 1% de perda de capacitância (em %): mostra a resolução."""
    return float((razao(c_rel * 0.99, m) / razao(c_rel, m) - 1.0) * 100.0)


# ---------------------------------------------------------------- ripple no stack com o filtro envelhecido
@lru_cache(maxsize=None)
def _tabela_ripple(m: int):
    mod = planta.modulo(m)
    cs = np.array([0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0])
    ps = np.linspace(C.P_MIN_OPERACAO_PU, 1.0, 17)
    tab = np.empty((len(cs), len(ps)))
    sem = np.empty(len(ps))
    for j, p in enumerate(ps):
        sem[j] = cmp.avaliar(Filme(mod, 1.0), p)["ripple_pp_sem_pu"]
        for i, c in enumerate(cs):
            if c == 0.0:
                tab[i, j] = sem[j]
            else:
                tab[i, j] = cmp.avaliar(Filme(mod, C.UNIDADES_FILTRO * c), p)["ripple_pp_com_pu"]
    return cs, ps, tab, sem


def ripple_stack_pp(c_rel, p_pu, m: int = C.M_MODULOS):
    """Ripple pico a pico (pu) na corrente do stack, com o filtro na capacitância relativa c_rel."""
    cs, ps, tab, _ = _tabela_ripple(m)
    c = np.clip(np.atleast_1d(np.asarray(c_rel, float)), 0.0, 1.0)
    p = np.clip(np.atleast_1d(np.asarray(p_pu, float)), ps[0], ps[-1])
    c, p = np.broadcast_arrays(c, p)
    ic = np.clip(np.searchsorted(cs, c) - 1, 0, len(cs) - 2)
    tc = (c - cs[ic]) / (cs[ic + 1] - cs[ic])
    # interpola em p em cada linha vizinha
    lin_a = np.array([np.interp(pp, ps, tab[i]) for pp, i in zip(p.ravel(), ic.ravel())])
    lin_b = np.array([np.interp(pp, ps, tab[i + 1]) for pp, i in zip(p.ravel(), ic.ravel())])
    out = (lin_a + (lin_b - lin_a) * tc.ravel()).reshape(c.shape)
    return out if np.ndim(c_rel) or np.ndim(p_pu) else float(out[0])


def ripple_sem_filtro_pp(p_pu, m: int = C.M_MODULOS):
    _, ps, _, sem = _tabela_ripple(m)
    return np.interp(p_pu, ps, sem)


def capacitancia_critica(p_pu: float = C.P_MIN_OPERACAO_PU, limite_pp: float = C.LIMITE_DANO_PP,
                         m: int = C.M_MODULOS) -> float:
    """Maior capacitância relativa em que o ripple no stack já passa do limite de dano em p_pu.

    Retorna 0 se o ripple nunca passa do limite com o filtro (mesmo sem filtro) ou 1 se já passa novo.
    """
    if ripple_stack_pp(0.0, p_pu, m) < limite_pp:
        return 0.0
    if ripple_stack_pp(1.0, p_pu, m) >= limite_pp:
        return 1.0
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if ripple_stack_pp(mid, p_pu, m) >= limite_pp:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------- amplitudes de 10 kHz vistas pelos dois sensores
@lru_cache(maxsize=None)
def _tabela_fundamentais(m: int):
    from .buck import rede_base, com_atuador
    mod = planta.modulo(m)
    cs = np.array([0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0])
    ps = np.linspace(C.P_MIN_OPERACAO_PU, 1.0, 17)
    a_antes = np.empty((len(cs), len(ps)))
    a_depois = np.empty_like(a_antes)
    for j, p in enumerate(ps):
        pt = planta.ponto_operacao(float(p), mod)
        sem = rede_base(pt, mod)
        for i, c in enumerate(cs):
            rede = sem if c == 0.0 else com_atuador(sem, Filme(mod, C.UNIDADES_FILTRO * c))
            h = rede.harmonicas(1)
            a_antes[i, j] = 2.0 * abs(h["i_l"][0]) / pt.i_dc_a
            a_depois[i, j] = 2.0 * abs(h["i_stack"][0]) / pt.i_dc_a
    from scipy.interpolate import RegularGridInterpolator
    return (RegularGridInterpolator((cs, ps), a_antes), RegularGridInterpolator((cs, ps), a_depois))


def fundamentais(c_rel, p_pu, m: int = C.M_MODULOS):
    """Amplitude da fundamental de 10 kHz (relativa à corrente média) antes e depois do filtro."""
    fa, fd = _tabela_fundamentais(m)
    c = np.clip(np.asarray(c_rel, float), 0.0, 1.0)
    p = np.clip(np.asarray(p_pu, float), C.P_MIN_OPERACAO_PU, 1.0)
    c, p = np.broadcast_arrays(c, p)
    pts = np.stack([c.ravel(), p.ravel()], axis=1)
    return fa(pts).reshape(c.shape), fd(pts).reshape(c.shape)
