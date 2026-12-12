"""Cenários do filtro de filme: envelhecimento, decisão no sol fraco e prejuízo evitado por ano.

Modelo de dano (o mesmo de economia.py): cada hora de operação gasta 1 hora de vida de referência
mais, nas janelas em que o ripple do conversor passa do limite de dano (exposição), uma dose
(ρ − 1)(1 − r)^k, com r a remoção do filtro naquele ponto de operação. Horas em espera continuam contando como horas de
vida (hipótese conservadora: só a dose de ripple deixa de ser gasta). Tudo por módulo; o hidrogênio é da planta inteira.
"""
from functools import lru_cache

import numpy as np

from . import config as C
from . import economia as ec
from . import filtro as fl
from . import perfil_solar as ps
from . import planta
from . import cenarios as cn
from .atuadores import Filme

POLITICAS = ("manter", "minimo", "espera")
CENARIOS = ("sem_filtro", "saudavel", "ninguem_percebe", "modulo_avisa")
ROTULO_CENARIO = {"sem_filtro": "Sem filtro", "saudavel": "Filtro que não envelhece (ideal)",
                  "ninguem_percebe": "Filtro envelhece e ninguém percebe", "modulo_avisa": "Módulo avisa e o filtro é trocado"}
PASSO_H = C.PASSO_PERFIL_S / 3600.0


def _dia(m):
    d = ps.ripple_do_dia(m)
    ok = d["opera"]
    mod = d["mod"]
    return {"p": d["p_pu"][ok], "rip": d["ripple_pp_pu"][ok], "i_rel": d["i_dc_a"][ok] / mod.i_nom_a,
            "hora": d["hora"][ok], "mod": mod}


def i_relativa(p_pu, m: int = C.M_MODULOS):
    """Corrente em pu da nominal para cada potência (a produção de H2 é proporcional a ela)."""
    mod = planta.modulo(m)
    return np.array([planta.ponto_operacao(float(p), mod).i_dc_a / mod.i_nom_a for p in np.atleast_1d(p_pu)])


def dia_com_politica(c_rel: float, politica: str = "manter", k: float = 1.0, m: int = C.M_MODULOS,
                     dano_minimo: float = C.DANO_NO_MODO_MINIMO) -> dict:
    """Um dia de operação com o filtro na capacitância relativa c_rel e a política do módulo no sol fraco."""
    d = _dia(m)
    p, rip, i_rel = d["p"], d["rip"], d["i_rel"]
    rst = fl.ripple_stack_pp(c_rel, p, m)
    rst = np.atleast_1d(rst)
    # exposta: o ripple passa do limite antes ou depois do filtro (o filtro quase sem capacitância pode
    # amplificar o ripple por ressonância com a indutância do cabo). A dose cresce com o ripple que sobra.
    exposta = (rip >= C.LIMITE_DANO_PP) | (rst >= C.LIMITE_DANO_PP)
    dose = np.where(exposta, (C.RHO - 1.0) * (rst / np.maximum(rip, C.LIMITE_DANO_PP)) ** k, 0.0)
    gatilho = rst >= C.LIMITE_DANO_PP                  # ripple depois do filtro passou do limite
    fator_dose = np.ones_like(p)
    producao = np.ones_like(p)                         # fração da corrente em relação ao que o sol permite
    ligado = np.ones_like(p)                           # horas de espera contam como horas de vida (hipótese conservadora)
    if politica == "espera":
        fator_dose = np.where(gatilho, 0.0, 1.0)
        producao = np.where(gatilho, 0.0, 1.0)
    elif politica == "minimo":
        i_min = i_relativa(C.P_MIN_OPERACAO_PU, m)[0]
        fator_dose = np.where(gatilho, dano_minimo, 1.0)
        producao = np.where(gatilho, np.minimum(i_min / i_rel, 1.0), 1.0)
    elif politica != "manter":
        raise ValueError(politica)
    horas_eq = float((ligado * (1.0 + dose * fator_dose)).sum() * PASSO_H)
    h2_kg = float((C.H2_KG_H * i_rel * producao).sum() * PASSO_H)
    h2_max = float((C.H2_KG_H * i_rel).sum() * PASSO_H)
    return {"c_rel": c_rel, "politica": politica, "horas_eq_dia": horas_eq, "h2_kg_dia": h2_kg,
            "h2_perdido_kg_dia": h2_max - h2_kg, "horas_gatilho_dia": float(gatilho.sum() * PASSO_H),
            "horas_exposicao_dia": float(exposta.sum() * PASSO_H),
            "ripple_stack_max_pp": float(rst.max()), "horas_operacao_dia": float(len(p) * PASSO_H)}


def vida_anos(horas_eq_dia: float) -> float:
    return float("inf") if horas_eq_dia <= 0 else C.L0_H / (horas_eq_dia * 365.0)


@lru_cache(maxsize=None)
def _grade_c():
    return np.linspace(0.0, 1.0, 21)


@lru_cache(maxsize=None)
def _tabela_horas_eq(politica: str, k: float, m: int, dano_minimo: float):
    return np.array([dia_com_politica(c, politica, k, m, dano_minimo)["horas_eq_dia"] for c in _grade_c()])


def horas_eq_dia(c_rel, politica: str = "manter", k: float = 1.0, m: int = C.M_MODULOS,
                 dano_minimo: float = C.DANO_NO_MODO_MINIMO):
    return np.interp(c_rel, _grade_c(), _tabela_horas_eq(politica, k, m, dano_minimo))


# ---------------------------------------------------------------- decisão no sol fraco
def comparar_politicas(c_lista=(1.0, 0.8, 0.6, 0.4, 0.2, 0.0), k: float = 1.0, m: int = C.M_MODULOS,
                       dano_minimo: float = C.DANO_NO_MODO_MINIMO) -> list:
    """Para cada estado do filtro e cada política: hidrogênio perdido, vida do stack e saldo em R$/ano."""
    capex = ec.capex_brl()
    linhas = []
    for c in c_lista:
        base = dia_com_politica(c, "manter", k, m, dano_minimo)
        v_base = vida_anos(base["horas_eq_dia"])
        for pol in POLITICAS:
            r = dia_com_politica(c, pol, k, m, dano_minimo)
            v = vida_anos(r["horas_eq_dia"])
            ganho = v - v_base if np.isfinite(v) else float("inf")
            # custo anual: capital gasto na vida do stack (capex por hora equivalente) mais o H2 perdido
            custo_capital = capex * r["horas_eq_dia"] * 365.0 / C.L0_H
            h2_perdido_ano = r["h2_perdido_kg_dia"] * 365.0
            linhas.append({"c_rel": c, "politica": pol, "h2_perdido_kg_dia": r["h2_perdido_kg_dia"],
                           "h2_perdido_t_ano": h2_perdido_ano / 1000.0,
                           "vida_stack_anos": v, "vida_ganha_anos": ganho,
                           "custo_capital_ano_brl": custo_capital,
                           "custo_h2_perdido_ano_brl": h2_perdido_ano * C.PRECO_H2_BRL_KG,
                           "custo_total_ano_brl": custo_capital + h2_perdido_ano * C.PRECO_H2_BRL_KG,
                           "horas_gatilho_dia": r["horas_gatilho_dia"]})
        # melhor política por custo
        sub = [x for x in linhas if x["c_rel"] == c]
        melhor = min(sub, key=lambda x: x["custo_total_ano_brl"])["politica"]
        for x in sub:
            x["melhor"] = x["politica"] == melhor
    return linhas


def equilibrio_modo_minimo(c_rel: float = 0.0, k: float = 1.0, m: int = C.M_MODULOS) -> float:
    """Fração do dano que o modo mínimo precisa deixar para valer tanto quanto continuar (custo igual)."""
    def custo(dano):
        r = dia_com_politica(c_rel, "minimo", k, m, dano)
        return (ec.capex_brl() * r["horas_eq_dia"] * 365.0 / C.L0_H
                + r["h2_perdido_kg_dia"] * 365.0 * C.PRECO_H2_BRL_KG)
    manter = dia_com_politica(c_rel, "manter", k, m)
    c_manter = ec.capex_brl() * manter["horas_eq_dia"] * 365.0 / C.L0_H
    if custo(0.0) >= c_manter:
        return float("nan")              # nem com dano zero compensa
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        if custo(mid) < c_manter:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------- envelhecimento ao longo dos anos
def simular_envelhecimento(cenario: str, t_eol: float = C.T_EOL_ANOS, politica: str = "manter", k: float = 1.0,
                           semente: int = C.SEMENTE_GLOBAL, m: int = C.M_MODULOS,
                           expoente: float = C.EXPOENTE_ENVELHECIMENTO, passo_anos: float = 1.0 / 24.0,
                           horizonte: float = 60.0) -> dict:
    """Vida do stack até gastar L0_H de horas equivalentes, mês a mês (passo de meio mês).

    ninguem_percebe: o filtro envelhece e nunca é trocado.
    modulo_avisa: o módulo estima a capacitância; no alerta de troca o filtro é trocado ATRASO_TROCA_DIAS depois.
    politica: o que o módulo faz no sol fraco quando o ripple depois do filtro passa do limite.
    """
    rng = np.random.default_rng(semente)
    inst = fl.Instalacao(rng, m)
    pol = politica if cenario == "modulo_avisa" else "manter"
    t, idade_filtro, gasto, trocas = 0.0, 0.0, 0.0, 0
    t_aviso = t_troca_alerta = t_perigo = None
    pendente_troca = None
    seq_aviso = seq_troca = 0
    crit = fl.capacitancia_critica(C.P_MIN_OPERACAO_PU, m=m)
    serie = []
    while t < horizonte:
        c_real = 1.0 if cenario == "saudavel" else (0.0 if cenario == "sem_filtro"
                                                    else float(fl.capacitancia_rel(idade_filtro, t_eol, expoente)))
        c_est = float(inst.estimar(c_real, idade_filtro)) if cenario == "modulo_avisa" else c_real
        if cenario in ("ninguem_percebe", "modulo_avisa") and t_perigo is None and c_real <= crit:
            t_perigo = t
        if cenario == "modulo_avisa":
            # persistência: 6 estimativas seguidas (aqui, 6 passos seguidos de meio mês, uma por passo)
            seq_aviso = seq_aviso + 1 if c_est <= C.C_AVISO_FRACAO else 0
            seq_troca = seq_troca + 1 if c_est <= C.C_TROCA_FRACAO else 0
            if t_aviso is None and seq_aviso >= 2:
                t_aviso = t
            if pendente_troca is None and seq_troca >= 2:
                if t_troca_alerta is None:
                    t_troca_alerta = t
                pendente_troca = t + C.ATRASO_TROCA_DIAS / 365.0
            if pendente_troca is not None and t >= pendente_troca:
                idade_filtro, trocas, pendente_troca, seq_aviso, seq_troca = 0.0, trocas + 1, None, 0, 0
                c_real = 1.0
        h_dia = float(horas_eq_dia(c_real, pol, k, m))
        gasto_passo = h_dia * 365.0 * passo_anos / C.L0_H
        serie.append((t, c_real, c_est, gasto))
        if gasto + gasto_passo >= 1.0:
            t += passo_anos * (1.0 - gasto) / gasto_passo
            gasto = 1.0
            break
        gasto += gasto_passo
        t += passo_anos
        idade_filtro += passo_anos
    return {"cenario": cenario, "t_eol_anos": t_eol, "vida_stack_anos": t, "trocas_filtro": trocas,
            "t_aviso_anos": t_aviso, "t_alerta_troca_anos": t_troca_alerta, "t_ripple_perigoso_anos": t_perigo,
            "capacitancia_critica": crit, "politica": pol, "k": k,
            "serie": [(float(a), float(b), float(c)) for a, b, c, _ in serie[::12]]}


def _custo_filtro_planta(m: int = C.M_MODULOS):
    mod = planta.modulo(m)
    lo, hi = Filme(mod, C.UNIDADES_FILTRO).custo_brl()
    return lo * m, hi * m


def custo_modulo_monitoramento_planta(m: int = C.M_MODULOS) -> float:
    return C.PRECO_MODULO_BRL * m


def comparar_cenarios(t_eol: float = C.T_EOL_ANOS, k: float = 1.0, politica: str = "manter",
                      m: int = C.M_MODULOS) -> dict:
    """Os quatro cenários, com vida, trocas e prejuízo em reais por ano em relação ao cenário com módulo."""
    capex = ec.capex_brl()
    res = {c: simular_envelhecimento(c, t_eol, politica, k, m=m) for c in CENARIOS}
    ref = res["modulo_avisa"]["vida_stack_anos"]
    f_lo, f_hi = _custo_filtro_planta(m)
    mod_custo = custo_modulo_monitoramento_planta(m)
    for c, r in res.items():
        r["rotulo"] = ROTULO_CENARIO[c]
        r["custo_capital_ano_brl"] = capex / r["vida_stack_anos"]
        r["prejuizo_ano_vs_modulo_brl"] = capex / r["vida_stack_anos"] - capex / ref
        r["perda_vida_vs_modulo_anos"] = ref - r["vida_stack_anos"]
        r["custo_trocas_filtro_brl"] = [r["trocas_filtro"] * f_lo, r["trocas_filtro"] * f_hi]
        r["custo_modulo_brl"] = mod_custo if c == "modulo_avisa" else 0.0
    return res


# ---------------------------------------------------------------- prejuízo evitado por ano
def prejuizo_evitado(t_eol: float = C.T_EOL_ANOS, k: float = 1.0, m: int = C.M_MODULOS) -> dict:
    """Prejuízo evitado por ano na planta (R$), com faixa de preços, pelo filtro mais o módulo.

    Composição: capital do eletrolisador que deixa de ser gasto (filtro novo contra sem filtro), menos a
    energia perdida no filtro, menos o filtro e o módulo anualizados.
    """
    mod = planta.modulo(m)
    flt = Filme(mod, C.UNIDADES_FILTRO)
    d_sem = float(horas_eq_dia(0.0, "manter", k, m))
    d_com = float(horas_eq_dia(1.0, "manter", k, m))
    capex = ec.capex_brl()
    economia_capital = capex * (d_sem - d_com) * 365.0 / C.L0_H
    av = cn.simular_dia(flt, "sempre_ligado", None, C.SEMENTE_GLOBAL, m, deteccao_ideal=True)
    custo_energia = av["energia_perdas_kwh_dia"] * 365.0 * C.TARIFA_ENERGIA_BRL_KWH
    f_lo, f_hi = _custo_filtro_planta(m)
    mod_ano = custo_modulo_monitoramento_planta(m) / C.VIDA_MODULO_ANOS
    cen = comparar_cenarios(t_eol, k, "manter", m)
    valor_modulo = cen["ninguem_percebe"]["prejuizo_ano_vs_modulo_brl"]
    troca_lo = cen["modulo_avisa"]["custo_trocas_filtro_brl"][0] / cen["modulo_avisa"]["vida_stack_anos"]
    troca_hi = cen["modulo_avisa"]["custo_trocas_filtro_brl"][1] / cen["modulo_avisa"]["vida_stack_anos"]
    # filtro inicial anualizado pela vida do stack; trocas já entram em troca_*
    ini_lo, ini_hi = f_lo / cen["modulo_avisa"]["vida_stack_anos"], f_hi / cen["modulo_avisa"]["vida_stack_anos"]
    liquido_lo = economia_capital - custo_energia - mod_ano - ini_hi - troca_hi
    liquido_hi = economia_capital - custo_energia - mod_ano - ini_lo - troca_lo
    return {"k": k, "t_eol_anos": t_eol,
            "economia_capital_ano_brl": economia_capital, "custo_energia_perdas_ano_brl": custo_energia,
            "modulo_anualizado_brl": mod_ano, "filtro_inicial_anualizado_brl": [ini_lo, ini_hi],
            "trocas_filtro_anualizado_brl": [troca_lo, troca_hi],
            "liquido_ano_brl": [liquido_lo, liquido_hi],
            "valor_do_aviso_ano_brl": valor_modulo,
            "vida_sem_filtro_anos": vida_anos(d_sem), "vida_com_filtro_anos": vida_anos(d_com)}
