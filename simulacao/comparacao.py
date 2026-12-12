"""Comparação dos atuadores: remoção de ripple, perdas, custo e volume (por módulo)."""
import math

import numpy as np

from . import config as C
from . import planta
from .buck import (com_atuador, rede_base, perda_w, remocao_pp, pico_a_pico)


def avaliar(atuador, p_pu: float = 1.0, nmax: int = 80, l_fator: float = 1.0) -> dict:
    mod = atuador.mod
    pt = planta.ponto_operacao(p_pu, mod)
    sem = rede_base(pt, mod, l_fator=l_fator)
    com = com_atuador(sem, atuador)
    h0, h = sem.harmonicas(nmax), com.harmonicas(nmax)
    pp0 = pico_a_pico(h0["i_stack"], sem.f_sw)
    pp1 = pico_a_pico(h["i_stack"], com.f_sw)
    perda_ripple = 0.0
    if atuador.ramos_paralelo():
        perda_ripple = perda_w(h["i_ramos"][0], h["zb"][0])
    elif atuador.serie() is not None:
        perda_ripple = perda_w(h["i_stack"], atuador.serie().Z(h["f"]))
    perda_cc = atuador.perda_cc_w(pt.i_dc_a)
    return {
        "p_pu": p_pu,
        "ripple_pp_sem_pu": pp0 / pt.i_dc_a,
        "ripple_pp_com_pu": pp1 / pt.i_dc_a,
        "remocao_pp": 1.0 - pp1 / pp0,
        "remocao_fundamental": 1.0 - abs(h["i_stack"][0]) / abs(h0["i_stack"][0]),
        "perda_ripple_w": perda_ripple,
        "perda_cc_w": perda_cc,
        "perda_total_w": perda_ripple + perda_cc,
        "surto_sem_espera_a": atuador.surto_a(pt.v_saida_v) if atuador.ramos_paralelo() else 0.0,
        "surto_com_espera_a": atuador.surto_a(C.DELTA_V_ESPERA_V) if atuador.ramos_paralelo() else 0.0,
        "energia_manobra_sem_espera_j": atuador.energia_manobra_j(pt.v_saida_v),
        "energia_manobra_com_espera_j": atuador.energia_manobra_j(C.DELTA_V_ESPERA_V),
        "perda_espera_w": atuador.perda_espera_w(),
        "custo_brl": atuador.custo_brl(),
        "volume_l": atuador.volume_l(),
        "tamanho": atuador.tamanho(),
    }


def dimensionar_para_alvo(atuador, alvo: float = C.R_ALVO_REMOCAO, p_pu: float = 1.0, limites=None):
    """Menor tamanho (arredondado para cima nos atuadores discretos) que atinge a remoção-alvo.

    Retorna (atuador_dimensionado, avaliacao) ou (None, None) se o alvo for inalcançável.
    """
    base = atuador
    lo, hi = limites or {"supercap_passivo": (0.05, 2000.0), "filme": (0.05, 5000.0),
                         "indutor": (0.05e-6, 5e-3)}[atuador.nome]

    def r(x):
        return avaliar(base.com_tamanho(x), p_pu)["remocao_pp"]

    if r(hi) < alvo:
        return None, None
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if r(mid) >= alvo:
            hi = mid
        else:
            lo = mid
    x = hi
    if atuador.nome in ("supercap_passivo", "filme"):
        x = float(math.ceil(x * 0.999999))
        x = max(x, 1.0)
    final = base.com_tamanho(x)
    return final, avaliar(final, p_pu)


def varredura_tamanho(atuador, tamanhos, p_pu: float = 1.0):
    out = []
    for x in tamanhos:
        a = atuador.com_tamanho(x)
        av = avaliar(a, p_pu)
        out.append((x, av))
    return out
