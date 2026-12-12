"""Cenários: cada atuador em dois modos (sempre ligado e seletivo), mais o cenário sem módulo.

A decisão de cada janela do dia é sorteada com as probabilidades medidas do classificador em
faixa de potência não vista (P(prever nocivo | nocivo) e P(prever nocivo | tipo 1 não nocivo)).
Limitação: os erros do sorteio são independentes entre janelas; na realidade eles tendem a se
repetir enquanto o ponto de operação quase não muda, o que torna a persistência menos eficaz.
"""
import numpy as np

from . import config as C
from . import comparacao as cmp
from . import controle
from . import perfil_solar as ps

JANELAS_POR_MIN = int(round(C.PASSO_PERFIL_S / C.JANELA_S))
DT_H = C.JANELA_S / 3600.0


_CACHE_TABELA = {}


def tabela_atuador(atuador, pontos: int = 41):
    """Remoção e perdas do atuador em função da potência (interpolados depois)."""
    chave = (atuador.nome, round(float(atuador.tamanho()), 12), getattr(atuador, "esr_mult", None),
             atuador.mod.m, pontos)
    if chave in _CACHE_TABELA:
        return _CACHE_TABELA[chave]
    grade = np.linspace(C.P_MIN_OPERACAO_PU, 1.0, pontos)
    r, pr, pc = np.empty(pontos), np.empty(pontos), np.empty(pontos)
    for k, p in enumerate(grade):
        av = cmp.avaliar(atuador, p)
        r[k], pr[k], pc[k] = av["remocao_pp"], av["perda_ripple_w"], av["perda_cc_w"]
    _CACHE_TABELA[chave] = (grade, r, pr, pc)
    return _CACHE_TABELA[chave]


def _probs(probs_faixas, p_janela, ideal: bool):
    n = len(p_janela)
    if ideal:
        return np.ones(n), np.zeros(n)
    faixas = np.array(C.FAIXAS_POTENCIA)
    b = np.clip(np.digitize(p_janela, faixas[1:-1]), 0, len(probs_faixas) - 1)
    pd = np.array([q["p_deteccao"] for q in probs_faixas])[b]
    pf = np.array([q["p_alarme_falso"] for q in probs_faixas])[b]
    return pd, pf


def simular_dia(atuador, modo: str, decisao, semente: int, m: int = C.M_MODULOS,
                deteccao_ideal: bool = False, n_pers: int = C.N_PERSISTENCIA,
                m_pers: int = C.M_PERSISTENCIA, limite_dano: float = C.LIMITE_DANO_PP,
                histerese: bool = True):
    """Simula as janelas de operação de um dia. modo: 'sempre_ligado' ou 'seletivo'.

    decisao: dict do classificador com 'vies_rel', 'dp_rel' (erro da amplitude estimada) e
    'tipo_ok_por_faixa' (probabilidade de reconhecer o tipo nocivo em faixa não vista).
    O sensor mede na saída do conversor, então a amplitude medida não depende do atuador.
    """
    d = ps.ripple_do_dia(m, limite_dano)
    ok = d["opera"]
    p_min = d["p_pu"][ok]
    noc_min = d["nocivo"][ok]
    rip_min = d["ripple_pp_pu"][ok]
    p_w = np.repeat(p_min, JANELAS_POR_MIN)
    noc_w = np.repeat(noc_min, JANELAS_POR_MIN)
    grade, r_tab, pr_tab, pc_tab = tabela_atuador(atuador)
    r_w = np.interp(p_w, grade, r_tab)
    perda_rip_w = np.interp(p_w, grade, pr_tab)
    perda_cc_w = np.interp(p_w, grade, pc_tab)
    rng = np.random.default_rng(semente)
    rip_w = np.repeat(rip_min, JANELAS_POR_MIN)
    if deteccao_ideal:
        tipo_ok = np.ones(len(p_w), bool)
        amp_est = rip_w
    else:
        faixas = np.array(C.FAIXAS_POTENCIA)
        b = np.clip(np.digitize(p_w, faixas[1:-1]), 0, len(decisao["tipo_ok_por_faixa"]) - 1)
        tipo_ok = rng.random(len(p_w)) < np.array(decisao["tipo_ok_por_faixa"])[b]
        amp_est = rip_w * (1.0 + decisao["vies_rel"] + decisao["dp_rel"] * rng.standard_normal(len(p_w)))
    if modo == "sempre_ligado":
        con, manobras = np.ones(len(p_w), bool), 0
    elif modo == "seletivo":
        lim_off = C.LIMITE_DESLIGAR_PP if histerese else limite_dano
        con, manobras = controle.maquina_histerese(tipo_ok, amp_est, n_pers, m_pers, limite_dano, lim_off)
        if len(con) and con[-1]:
            manobras += 1                 # o contator abre quando o stack desliga ao fim do dia
    else:
        raise ValueError(modo)
    n_noc = int(noc_w.sum())
    cobertura = float((con & noc_w).sum() / n_noc) if n_noc else float("nan")
    r_efetiva = float((r_w * (con & noc_w)).sum() / n_noc) if n_noc else 0.0
    # perdas: ripple e CC só com o atuador no circuito; perda de espera do banco sempre (corrente de fuga)
    perda_w = con * (perda_rip_w + perda_cc_w) + atuador.perda_espera_w() * np.ones(len(p_w))
    energia_kwh = float(perda_w.sum() * DT_H / 1000.0 * m)
    horas_op = len(p_w) * DT_H
    return {
        "atuador": atuador.nome, "modo": modo,
        "janelas": int(len(p_w)), "janelas_nocivas": n_noc,
        "f_h": n_noc / len(p_w) if len(p_w) else 0.0,
        "cobertura": cobertura,
        "remocao_efetiva_na_exposicao": r_efetiva,
        "remocao_media_conectado": float(r_w[con].mean()) if con.any() else 0.0,
        "tempo_ligado_h": float(con.sum() * DT_H),
        "tempo_ligado_sem_necessidade_h": float((con & ~noc_w).sum() * DT_H),
        "tempo_nocivo_sem_protecao_s": float(((~con) & noc_w).sum() * C.JANELA_S),
        "manobras_por_dia": int(manobras) * m,
        "manobras_por_dia_por_modulo": int(manobras),
        "energia_perdas_kwh_dia": energia_kwh,
        "horas_operacao_dia": horas_op,
        "eventos_criticos": controle.eventos_criticos(rip_min),
    }


def cobertura_vs_duracao(duracoes_s, p_det: float, p_fa: float, semente: int,
                         n_pers: int = C.N_PERSISTENCIA, m_pers: int = C.M_PERSISTENCIA):
    """Cobertura de um evento nocivo isolado em função da duração, por simulação."""
    rng = np.random.default_rng(semente)
    pad = 4 * m_pers
    out = []
    for dur in duracoes_s:
        n_ev = max(1, int(round(dur / C.JANELA_S)))
        reps = int(min(2000, max(10, 3e5 / n_ev)))
        cobs = []
        for _ in range(reps):
            flags = np.concatenate([rng.random(pad) < p_fa,
                                    rng.random(n_ev) < p_det,
                                    rng.random(pad) < p_fa])
            con, _ = controle.maquina(flags, n_pers, m_pers)
            cobs.append(con[pad:pad + n_ev].mean())
        analitica = max(0.0, (n_ev - n_pers) / n_ev)
        out.append({"duracao_s": float(dur), "cobertura_simulada": float(np.mean(cobs)),
                    "cobertura_analitica_ideal": analitica, "repeticoes": reps})
    return out


DURACOES_S = (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0, 300.0, 900.0, 3600.0)
