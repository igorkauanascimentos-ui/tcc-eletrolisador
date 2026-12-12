"""Detector clássico: algoritmo de Goertzel (mede a energia de uma frequência, sem FFT completa).

O módulo calcula a energia da corrente em um banco de frequências em volta de 10 kHz
(f0 mais ou menos 2%, mesma variação da base de dados). A soma da energia do banco dá a amplitude
do componente de 10 kHz, não importa em que ponto do banco ele caia. Nada é treinado: o limite é o
próprio limite de dano (LIMITE_DANO_PP).

Amplitude da fundamental de uma triangular de pico a pico A: a1 = 4 A / pi².
"""
import numpy as np

from . import config as C

FATOR_TRI = 4.0 / np.pi ** 2          # a1 = FATOR_TRI * pp


def bins_do_banco(n: int, fs: float, f0: float = C.GOERTZEL_F_HZ, tol: float = C.GOERTZEL_TOL_FREQ,
                  margem: int = C.GOERTZEL_MARGEM_BINS) -> np.ndarray:
    """Índices k (frequência = k fs / n) do banco centrado em f0."""
    df = fs / n
    meia = int(np.ceil(tol * f0 / df)) + margem
    k0 = int(round(f0 / df))
    return np.arange(k0 - meia, k0 + meia + 1)


def potencias(x: np.ndarray, ks, n: int = None) -> np.ndarray:
    """Recursão de Goertzel. x: (janelas, n) ou (n,). Retorna |X_k|² com a forma (janelas, bins).

    s[i] = x[i] + 2 cos(2 pi k/N) s[i-1] - s[i-2];  |X_k|² = s1² + s2² - 2cos(2 pi k/N) s1 s2.
    """
    x = np.atleast_2d(np.asarray(x, dtype=np.float64))
    n = x.shape[1] if n is None else n
    ks = np.asarray(ks)
    coef = 2.0 * np.cos(2.0 * np.pi * ks / n)
    s1 = np.zeros((x.shape[0], len(ks)))
    s2 = np.zeros_like(s1)
    for i in range(n):
        s0 = x[:, i:i + 1] + coef * s1 - s2
        s2, s1 = s1, s0
    return s1 ** 2 + s2 ** 2 - coef * s1 * s2


_TWIDDLE = {}


def potencias_dft(x: np.ndarray, ks, n: int = None) -> np.ndarray:
    """Mesmo resultado da recursão, por produto de matrizes (muito mais rápido em Python).

    O Goertzel calcula exatamente o bin k da DFT; o firmware usa a recursão (sem guardar a matriz).
    """
    x = np.atleast_2d(np.asarray(x, dtype=np.float64))
    n = x.shape[1] if n is None else n
    chave = (n, tuple(int(k) for k in ks))
    if chave not in _TWIDDLE:
        _TWIDDLE[chave] = np.exp(-2j * np.pi * np.outer(np.arange(n), np.asarray(ks)) / n)
    return np.abs(x @ _TWIDDLE[chave]) ** 2


def amplitude_10k(x: np.ndarray, fs: float = C.FS_HZ, f0: float = C.GOERTZEL_F_HZ,
                  tol: float = C.GOERTZEL_TOL_FREQ, recursao: bool = False):
    """Amplitude (mesma unidade de x) do componente de f0 e média da janela. Retorna dois vetores.

    recursao=True usa a recursão de Goertzel (igual ao firmware); False usa a DFT por matriz (rápida).
    """
    x = np.atleast_2d(np.asarray(x, dtype=np.float64))
    media = x.mean(axis=1)
    ca = x - media[:, None]
    n = x.shape[1]
    f = potencias if recursao else potencias_dft
    p = f(ca, bins_do_banco(n, fs, f0, tol), n).sum(axis=1)
    return 2.0 * np.sqrt(p) / n, media


def pp_equivalente(a, media):
    """Ripple pico a pico (relativo à média) de uma triangular com a mesma fundamental."""
    return np.asarray(a) / FATOR_TRI / np.asarray(media)


def decidir_nocivo(x: np.ndarray, fs: float = C.FS_HZ, limite_pp: float = C.LIMITE_DANO_PP,
                   banco: bool = True):
    """Decisão por janela: pp equivalente de 10 kHz >= limite. banco=False usa só o bin de f0."""
    tol = C.GOERTZEL_TOL_FREQ if banco else 0.0
    a, m = amplitude_10k(x, fs, tol=tol)
    pp = pp_equivalente(a, m)
    return pp >= limite_pp, pp
