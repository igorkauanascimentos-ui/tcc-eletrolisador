"""Estimativa de vida útil e custo: d = 1 + f_h (ρ − 1) (1 − r)^k, L = L0 / d.

k = 1 (dano proporcional ao ripple que sobra), 0,5 (raiz) ou 2 (quadrado).
Todos os valores monetários dependem de estimativas (CAPEX, tarifa, preço dos atuadores).
"""
import numpy as np

from . import config as C


def capex_brl(frac: float = C.FRACAO_CAPEX_AFETADO) -> float:
    return C.CAPEX_USD_POR_KW * (C.POTENCIA_PLANTA_W / 1000.0) * C.CAMBIO_BRL_USD * frac


def taxa_desgaste(f_h: float, r: float, k: float = 1.0, rho: float = C.RHO) -> float:
    return 1.0 + f_h * (rho - 1.0) * (1.0 - r) ** k


def vida_h(d: float, l0: float = C.L0_H) -> float:
    return l0 / d


def custo_capital_por_hora(d: float, capex: float, l0: float = C.L0_H) -> float:
    return capex / vida_h(d, l0)


def tabela3_do_tcc(capex=500000.0, l0=60000.0, h_ano=4000.0, rho=C.RHO, fhs=(0.0, 0.1, 0.5, 1.0)):
    """Reproduz a Tabela 3 do TCC (sem módulo) com os parâmetros antigos: serve de teste."""
    linhas = []
    for f in fhs:
        d = taxa_desgaste(f, 0.0, 1.0, rho)
        linhas.append({"f_h": f, "d": d, "vida_anos": l0 / d / h_ano, "custo_rs_h": capex / (l0 / d)})
    return linhas


def avaliar(res_dia: dict, custo_atuador_brl, k: float = 1.0, frac_capex: float = C.FRACAO_CAPEX_AFETADO,
            f_h=None, r_ef=None) -> dict:
    """Economia de um cenário a partir da simulação do dia.

    f_h e r_ef podem ser trocados para os cenários do TCC (10%, 50% e 100%).
    custo_atuador_brl: (mínimo, máximo) para a planta toda.
    """
    f = res_dia["f_h"] if f_h is None else f_h
    r = res_dia["remocao_efetiva_na_exposicao"] if r_ef is None else r_ef
    horas_ano = res_dia["horas_operacao_dia"] * 365.0
    capex = capex_brl(frac_capex)
    d_sem = taxa_desgaste(f, 0.0, k)
    d_com = taxa_desgaste(f, r, k)
    c_sem = custo_capital_por_hora(d_sem, capex)
    c_com = custo_capital_por_hora(d_com, capex)
    economia_capital_ano = (c_sem - c_com) * horas_ano
    custo_energia_ano = res_dia["energia_perdas_kwh_dia"] * 365.0 * C.TARIFA_ENERGIA_BRL_KWH
    custo_manobras_ano = res_dia["manobras_por_dia"] * 365.0 * C.CUSTO_MANOBRA_BRL
    liquido_ano = economia_capital_ano - custo_energia_ano - custo_manobras_ano
    payback = [(c / liquido_ano if liquido_ano > 0 else float("inf")) for c in custo_atuador_brl]
    return {
        "f_h": f, "r_efetiva": r, "k": k, "frac_capex": frac_capex,
        "d_sem_modulo": d_sem, "d_com_modulo": d_com,
        "vida_sem_modulo_anos": vida_h(d_sem) / horas_ano, "vida_com_modulo_anos": vida_h(d_com) / horas_ano,
        "custo_capital_sem_rs_h": c_sem, "custo_capital_com_rs_h": c_com,
        "economia_capital_ano_brl": economia_capital_ano,
        "custo_energia_perdas_ano_brl": custo_energia_ano,
        "custo_manobras_ano_brl": custo_manobras_ano,
        "economia_liquida_ano_brl": liquido_ano,
        "custo_atuador_brl": list(custo_atuador_brl),
        "payback_anos": {"melhor": payback[0], "pior": payback[1]},
    }
