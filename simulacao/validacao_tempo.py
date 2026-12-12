"""Verificação no tempo, independente do modelo em frequência.

Resolve as equações diferenciais do mesmo circuito (estado periódico exato por exponencial
de matriz) e compara as harmônicas da corrente do stack com as do modelo em frequência.
Não usa nenhuma impedância complexa: só R, L, C e a onda quadrada da chave.
"""
import numpy as np
from scipy.linalg import expm

from .buck import Rede


def _ramos(rede: Rede):
    return [rede.stack] + list(rede.paralelos)


def _sistema(rede: Rede):
    """Matrizes A, B de dx/dt = A x + B u, com x = [i_k..., v_ck...] e u = tensão da chave (só a parte CA)."""
    ramos = _ramos(rede)
    k = len(ramos)
    com_c = [j for j, r in enumerate(ramos) if r.C is not None]
    # no tempo a resistência é constante: usa-se o valor na frequência de chaveamento
    R = [float(r.r(np.array([rede.f_sw]))[0]) for r in ramos]
    nx = k + len(com_c)
    a_l = 1.0 / rede.l_buck
    soma_inv_l = sum(1.0 / max(r.L, 1e-12) for r in ramos)
    den = a_l + soma_inv_l
    # v_n = [a (u - R_L i_L) + Σ (R_k i_k + v_ck)/L_k] / den, com i_L = Σ i_k
    vn_x = np.zeros(nx)
    for j, r in enumerate(ramos):
        lj = max(r.L, 1e-12)
        vn_x[j] += (-a_l * rede.r_l + R[j] / lj) / den
    for idx, j in enumerate(com_c):
        vn_x[k + idx] += (1.0 / max(ramos[j].L, 1e-12)) / den
    vn_u = a_l / den
    A = np.zeros((nx, nx))
    B = np.zeros(nx)
    for j, r in enumerate(ramos):
        lj = max(r.L, 1e-12)
        A[j, :] = vn_x / lj
        B[j] = vn_u / lj
        A[j, j] -= R[j] / lj
        if r.C is not None:
            A[j, k + com_c.index(j)] -= 1.0 / lj
    for idx, j in enumerate(com_c):
        A[k + idx, j] = 1.0 / ramos[j].C
    return A, B, nx


def corrente_stack_periodica(rede: Rede, pontos: int = 4096):
    """Retorna (t, i_stack) em um período, em regime periódico, componente alternada pura."""
    A, B, nx = _sistema(rede)
    T = 1.0 / rede.f_sw
    n1 = int(round(rede.d * pontos))
    d_eff = n1 / pontos
    dt = T / pontos
    u1 = rede.v_in * (1 - d_eff)
    u2 = -rede.v_in * d_eff
    M = np.zeros((nx + 1, nx + 1))
    M[:nx, :nx] = A
    M[:nx, nx] = B
    E = expm(M * dt)
    Phi, Gam = E[:nx, :nx], E[:nx, nx]
    # um período: n1 passos com u1 e (pontos - n1) passos com u2
    P1 = np.linalg.matrix_power(Phi, n1)
    P2 = np.linalg.matrix_power(Phi, pontos - n1)

    def _resposta_degrau(passos):
        x = np.zeros(nx)
        for _ in range(passos):
            x = Phi @ x + Gam
        return x

    S1 = _resposta_degrau(n1)
    S2 = _resposta_degrau(pontos - n1)
    Phi_T = P2 @ P1
    g_T = P2 @ (S1 * u1) + S2 * u2
    x0 = np.linalg.solve(np.eye(nx) - Phi_T, g_T)
    xs = np.empty((pontos, nx))
    x = x0.copy()
    for p in range(pontos):
        xs[p] = x
        x = Phi @ x + Gam * (u1 if p < n1 else u2)
    return np.arange(pontos) * dt, xs[:, 0], d_eff


def harmonicas_tempo(rede: Rede, pontos: int = 4096, nmax: int = 7):
    """Amplitude (A, pico) das harmônicas 1..nmax da corrente do stack, obtida no tempo."""
    t, i, d_eff = corrente_stack_periodica(rede, pontos)
    espectro = np.fft.rfft(i) / pontos
    return 2.0 * np.abs(espectro[1:nmax + 1]), d_eff


def harmonicas_frequencia(rede: Rede, nmax: int = 7):
    h = rede.harmonicas(nmax)
    return 2.0 * np.abs(h["i_stack"])
