"""Ótimo do dia (régua): programação linear inteira com o HiGHS (via scipy.optimize.milp).

Conhece o dia inteiro de antemão, por isso nenhum operador real consegue alcançá-lo. Serve para
medir a distância do controlador até o melhor resultado possível (TCC, seção 7.6).

Regras (iguais às do controlador e da avaliação, itens 1 e 2 do checklist):
  - cada hora e pilha: exatamente uma opção da grade (inclusive a parada);
  - a energia comprada g_h cobre o que passa do grátis;
  - partida custa só se a pilha ficou parada por mais de JANELA_ESPERA_H horas (senão está em espera);
  - a mesma pilha não pode partir de novo antes de MIN_HORAS_ENTRE_PARTIDAS horas.
"""
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

from . import contexto as X  # noqa: F401  (usado por quem chama)
from . import modelo as M
from . import premissas as K


def resolver(contextos) -> dict:
    """contextos: lista de Ctx, uma por hora. Devolve as cargas ótimas e a margem total."""
    n_h = len(contextos)
    pilhas = M.PILHAS_NOMES
    opc = {s: M.TABELA[s] for s in pilhas}
    n_k = len(opc["A"])
    n_s = len(pilhas)
    J = K.JANELA_ESPERA_H
    MIN = K.MIN_HORAS_ENTRE_PARTIDAS

    # --- índices das variáveis ---
    def ix(h, s, k):                      # x: opção k da pilha s na hora h (binária)
        return (h * n_s + pilhas.index(s)) * n_k + k

    n_x = n_h * n_s * n_k

    def ip(h, s):                         # p: custo de partida (contínua 0..1, na faixa do custo)
        return n_x + h * n_s + pilhas.index(s)

    base_g = n_x + n_h * n_s

    def ig(h):                            # g: energia comprada da rede (contínua)
        return base_g + h

    base_st = base_g + n_h

    def ist(h, s):                        # st: houve partida nesta hora (binária)
        return base_st + h * n_s + pilhas.index(s)

    base_lo = base_st + n_h * n_s

    def ilo(h, s):                        # lo: pilha parada por mais de J horas (binária)
        return base_lo + h * n_s + pilhas.index(s)

    n_var = base_lo + n_h * n_s

    c = np.zeros(n_var)
    for h in range(n_h):
        for s in pilhas:
            for k, o in enumerate(opc[s]):
                c[ix(h, s, k)] = -M.margem_hora(o, partida=False)
            c[ip(h, s)] = 1.0 * K.custo_desgaste_r(K.DESG_PARTIDA_V)
        c[ig(h)] = contextos[h].preco_kwh

    integrality = np.zeros(n_var)
    integrality[:n_x] = 1
    integrality[base_st:base_st + n_h * n_s] = 1
    integrality[base_lo:base_lo + n_h * n_s] = 1
    lo = np.zeros(n_var)
    hi = np.ones(n_var)
    for h in range(n_h):
        hi[ig(h)] = contextos[h].grid_max_kw
    bounds = Bounds(lo, hi)

    linhas, lim_inf, lim_sup = [], [], []

    def nova():
        return np.zeros(n_var)

    for h in range(n_h):                  # uma opção por pilha por hora
        for s in pilhas:
            a = nova()
            for k in range(n_k):
                a[ix(h, s, k)] = 1
            linhas.append(a); lim_inf.append(1); lim_sup.append(1)

    for h in range(n_h):                  # consumo − grátis − compra ≤ 0
        a = nova()
        for s in pilhas:
            for k, o in enumerate(opc[s]):
                a[ix(h, s, k)] = o.consumo_kw
        a[ig(h)] = -1
        linhas.append(a); lim_inf.append(-np.inf); lim_sup.append(contextos[h].gratis_kw)

    def ligada(h, s):                     # expressão: 1 se a pilha está ligada na hora h
        return {ix(h, s, k): 1.0 for k, o in enumerate(opc[s]) if o.liga}

    for h in range(n_h):
        for s in pilhas:
            # st ≥ ligada(h) − ligada(h−1); st ≤ ligada(h)
            a = nova()
            a[ist(h, s)] = 1
            for idx, v in ligada(h, s).items():
                a[idx] -= v
            if h > 0:
                for idx, v in ligada(h - 1, s).items():
                    a[idx] += v
            linhas.append(a); lim_inf.append(0); lim_sup.append(np.inf)
            a = nova()
            a[ist(h, s)] = -1
            for idx, v in ligada(h, s).items():
                a[idx] += v
            linhas.append(a); lim_inf.append(0); lim_sup.append(np.inf)   # st ≤ ligada(h)

            # lo = 1 se ficou desligada nas últimas J+1 horas (antes do dia: desligada)
            a = nova()
            a[ilo(h, s)] = 1
            somas = 0
            for k in range(1, J + 2):
                if h - k >= 0:
                    for idx, v in ligada(h - k, s).items():
                        a[idx] += v
            # lo ≥ 1 − Σ ligada(h−k)  (quando não há histórico, conta como desligada)
            linhas.append(a); lim_inf.append(1 - 0); lim_sup.append(np.inf)

            # p ≥ st + lo − 1 (paga partida só se a pilha partiu e estava parada há muito tempo)
            a = nova()
            a[ip(h, s)] = -1
            a[ist(h, s)] = 1
            a[ilo(h, s)] = 1
            linhas.append(a); lim_inf.append(-np.inf); lim_sup.append(1)

            # tempo mínimo: não partir de novo nas MIN−1 horas seguintes a uma partida
            for k in range(1, MIN):
                if h + k < n_h:
                    a = nova()
                    a[ist(h, s)] = 1
                    a[ist(h + k, s)] = 1
                    linhas.append(a); lim_inf.append(-np.inf); lim_sup.append(1)

    A = np.vstack(linhas)
    # lo ≥ 1 − Σ ligada: reescreve os limites com o termo constante (1) já incluído
    lim_inf_arr = np.array(lim_inf, dtype=float)
    lim_sup_arr = np.array(lim_sup, dtype=float)
    resultado = milp(c=c, integrality=integrality, bounds=bounds,
                     constraints=LinearConstraint(A, lim_inf_arr, lim_sup_arr),
                     options={"time_limit": 300})
    if not resultado.success:
        raise RuntimeError(f"ótimo não encontrado: {resultado.message}")

    x = np.round(resultado.x).astype(int)
    cargas = []
    for h in range(n_h):
        escolha = {}
        for s in pilhas:
            for k, o in enumerate(opc[s]):
                if x[ix(h, s, k)] == 1:
                    escolha[s] = o.carga
        cargas.append(escolha)
    return {"cargas": cargas, "margem_total_r": -resultado.fun}
