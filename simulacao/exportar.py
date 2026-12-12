"""Reúne os resultados, gera tabelas, figuras e o resultados.json."""
import json
import math
from datetime import date
from pathlib import Path

import numpy as np

from . import config as C
from . import cenarios as cn
from . import comparacao as cmp
from . import economia as ec
from . import perfil_solar as ps
from . import planta
from . import validacao as va
from . import validacao_tempo as vt
from .atuadores import SupercapPassivo, Filme, Indutor, ATUADORES
from .buck import rede_base, Ramo

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "resultados"
FIG = SAIDA / "figuras"
TAB = SAIDA / "tabelas"
MODOS = ("sempre_ligado", "seletivo")


def _limpar(o):
    """Converte para tipos do JSON (inf vira texto)."""
    if isinstance(o, dict):
        return {str(k): _limpar(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_limpar(v) for v in o]
    if isinstance(o, (np.floating, float)):
        o = float(o)
        if math.isinf(o):
            return "inf" if o > 0 else "-inf"
        return None if math.isnan(o) else o
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def calcular_tudo(usar_cache: bool = True) -> dict:
    mod = planta.modulo(C.M_MODULOS)
    res = {"gerado_em": date.today().isoformat(), "semente": C.SEMENTE_GLOBAL}

    # ---- planta
    res["planta"] = {
        "referencia": "EDP Pecém (planta piloto)",
        "potencia_planta_mw": C.POTENCIA_PLANTA_W / 1e6, "h2_kg_h": C.H2_KG_H,
        "produto_celulas_corrente_ka": planta.produto_celulas_corrente_a() / 1e3,
        "tensao_media_por_celula_sistema_v": C.POTENCIA_PLANTA_W / planta.produto_celulas_corrente_a(),
        "modulos": mod.m, "celulas_por_modulo": mod.n_celulas, "celulas_total": mod.m * mod.n_celulas,
        "corrente_modulo_a": mod.i_nom_a, "tensao_stack_v": mod.v_nom_v, "potencia_modulo_kw": mod.p_nom_w / 1e3,
        "hfr_stack_mohm": mod.hfr_ohm * 1e3,
        "variacao_modulos": {m: {"celulas_por_modulo": planta.modulo(m).n_celulas,
                                 "tensao_stack_v": planta.modulo(m).v_nom_v} for m in C.M_VARREDURA},
        "tipo": {"tensao_stack_v": "estimativa", "celulas_por_modulo": "estimativa", "hfr_stack_mohm": "estimativa"},
    }
    res["parametros"] = {n: {"valor": getattr(C, n), "tipo": C.tipo(n)}
                         for n in sorted(C.ESTIMATIVA | C.PUBLICO)}

    # ---- perfil do dia
    dia = ps.ripple_do_dia()
    res["perfil_dia_resumo"] = ps.resumo_dia(dia)
    passo = 10
    res["perfil_dia"] = [{"hora": float(dia["hora"][k]), "potencia_pu": float(dia["p_pu"][k]),
                          "ripple_pp_pu": float(dia["ripple_pp_pu"][k]), "regime": str(dia["regime"][k]),
                          "nocivo": bool(dia["nocivo"][k])} for k in range(0, len(dia["hora"]), passo)]
    res["ripple_sensibilidade_limite"] = {
        str(lim): ps.resumo_dia(ps.ripple_do_dia(limite_dano=lim))["fracao_nociva_f_h"]
        for lim in (0.05, 0.08, 0.10, 0.15, 0.20)}

    # ---- classificador
    res["classificador"] = va.rodar_tudo(usar_cache=usar_cache)

    # ---- atuadores: tamanho base e dimensionados para a mesma remoção
    atu_base = [cls(mod) for cls in ATUADORES]
    res["atuadores_base"] = {a.nome: cmp.avaliar(a) for a in atu_base}
    dimensionados, res["atuadores_alvo"] = [], {}
    for a in atu_base:
        final, av = cmp.dimensionar_para_alvo(a, C.R_ALVO_REMOCAO)
        if final is None:
            res["atuadores_alvo"][a.nome] = None
            continue
        dimensionados.append(final)
        av = dict(av)
        av["custo_planta_brl"] = [c * mod.m for c in av["custo_brl"]]
        av["volume_planta_l"] = av["volume_l"] * mod.m
        res["atuadores_alvo"][a.nome] = av
    res["alvo_remocao"] = C.R_ALVO_REMOCAO

    # ---- sensibilidades da remoção do supercapacitor
    sup = SupercapPassivo(mod)
    res["sens_supercap"] = {
        "strings": {str(p): cmp.avaliar(SupercapPassivo(mod, strings=p))["remocao_pp"] for p in (1, 2, 4, 8, 16, 32)},
        "esr_mult_10khz": {str(k): cmp.avaliar(SupercapPassivo(mod, esr_mult=k))["remocao_pp"] for k in (1.0, 2.0, 3.0)},
        "l_buck_fator": {str(k): cmp.avaliar(sup, l_fator=k)["remocao_pp"] for k in (0.01, 0.1, 0.5, 1.0, 2.0, 10.0, 100.0)},
        "esl_celula_nh": {},
        "modulos_m": {str(m): cmp.avaliar(SupercapPassivo(planta.modulo(m)))["remocao_pp"] for m in C.M_VARREDURA},
    }
    esl0 = C.ESL_CELULA_SC_H
    for nh in (5, 10, 20):
        C.ESL_CELULA_SC_H = nh * 1e-9
        res["sens_supercap"]["esl_celula_nh"][str(nh)] = cmp.avaliar(SupercapPassivo(mod))["remocao_pp"]
    C.ESL_CELULA_SC_H = esl0
    l0 = C.L_CABO_H
    res["sens_supercap"]["l_cabo_uh"] = {}
    for uh in (0.05, 0.2, 1.0):
        C.L_CABO_H = uh * 1e-6
        res["sens_supercap"]["l_cabo_uh"][str(uh)] = cmp.avaliar(SupercapPassivo(mod))["remocao_pp"]
    C.L_CABO_H = l0

    # ---- curvas remoção × tamanho e custo
    curvas = {}
    faixas_t = {"supercap_passivo": np.unique(np.round(np.geomspace(1, 64, 14))),
                "filme": np.unique(np.round(np.geomspace(1, 64, 14))),
                "indutor": np.geomspace(1e-6, 300e-6, 14)}
    for a in atu_base:
        linhas = []
        for x, av in cmp.varredura_tamanho(a, faixas_t[a.nome]):
            linhas.append({"tamanho": float(x), "remocao_pp": av["remocao_pp"], "custo_brl": list(av["custo_brl"]),
                           "volume_l": av["volume_l"], "perda_w": av["perda_total_w"]})
        curvas[a.nome] = linhas
    res["curvas_tamanho"] = curvas

    # ---- verificação no tempo
    pontos = 4096
    pt = planta.ponto_operacao(1.0, mod)
    r = rede_base(pt, mod)
    r.d = round(pt.d * pontos) / pontos
    r.paralelos = list(sup.ramos_paralelo())
    t_h, _ = vt.harmonicas_tempo(r, pontos=pontos, nmax=7)
    f_h = vt.harmonicas_frequencia(r, nmax=7)
    res["validacao_tempo"] = {"harmonicas": list(range(1, 8)), "tempo_a": t_h.tolist(), "frequencia_a": f_h.tolist(),
                              "erro_relativo_max_fund_e_3a": float(
                                  np.max(np.abs(t_h[[0, 2]] - f_h[[0, 2]]) / f_h[[0, 2]])),
                              "caso": "supercapacitor passivo, 4 strings, P = 1 pu"}

    # ---- cenários do dia
    probs = res["classificador"]["probabilidades_decisao"]
    decisao = res["classificador"]["modelo_decisao"]
    res["cenarios"] = {"alvo": [], "detalhes": {}}
    for a in dimensionados:
        custo_planta = [c * mod.m for c in a.custo_brl()]
        for modo in MODOS:
            sim = cn.simular_dia(a, modo, decisao, C.SEMENTE_GLOBAL)
            sim_ideal = cn.simular_dia(a, modo, decisao, C.SEMENTE_GLOBAL, deteccao_ideal=True)
            sim["tamanho"] = a.tamanho()
            sim["custo_planta_brl"] = custo_planta
            sim["volume_planta_l"] = a.volume_l() * mod.m
            sim["cobertura_deteccao_ideal"] = sim_ideal["cobertura"]
            sim["economia"] = {
                str(k): ec.avaliar(sim, custo_planta, k=k) for k in C.EXPOENTES_DANO}
            sim["economia_capex_stack"] = ec.avaliar(sim, custo_planta, k=1.0, frac_capex=0.4)
            sim["economia_cenarios_fh"] = {
                str(f): ec.avaliar(sim, custo_planta, f_h=f) for f in C.FH_CENARIOS}
            res["cenarios"]["alvo"].append(sim)
    # sem módulo
    res["sem_modulo"] = {"f_h": res["perfil_dia_resumo"]["fracao_nociva_f_h"],
                         "d": ec.taxa_desgaste(res["perfil_dia_resumo"]["fracao_nociva_f_h"], 0.0),
                         "capex_brl": ec.capex_brl()}
    res["tabela3_tcc"] = ec.tabela3_do_tcc()

    # ---- cobertura × duração
    pr = probs[0]
    res["cobertura_duracao"] = {
        "ideal": cn.cobertura_vs_duracao(cn.DURACOES_S, 1.0, 0.0, C.SEMENTE_GLOBAL),
        "classificador_faixa_nao_vista": cn.cobertura_vs_duracao(
            cn.DURACOES_S, pr["p_deteccao"], pr["p_alarme_falso"], C.SEMENTE_GLOBAL + 1),
        "n_persistencia": C.N_PERSISTENCIA, "m_persistencia": C.M_PERSISTENCIA,
        "atraso_s": C.N_PERSISTENCIA * C.JANELA_S, "faixa_probabilidades": pr["faixa"],
    }
    # ---- a ligação seletiva compensa? (economia líquida do seletivo menos a do sempre ligado, k = 1)
    res["seletivo_compensa"] = {}
    for a in dimensionados:
        s_sel = [x for x in res["cenarios"]["alvo"] if x["atuador"] == a.nome and x["modo"] == "seletivo"][0]
        s_sem = [x for x in res["cenarios"]["alvo"] if x["atuador"] == a.nome and x["modo"] == "sempre_ligado"][0]
        delta = s_sel["economia"]["1.0"]["economia_liquida_ano_brl"] - s_sem["economia"]["1.0"]["economia_liquida_ano_brl"]
        dperd = s_sem["energia_perdas_kwh_dia"] - s_sel["energia_perdas_kwh_dia"]
        dcob = s_sel["cobertura"] - s_sem["cobertura"]
        res["seletivo_compensa"][a.nome] = {
            "delta_liquida_ano_brl": delta, "compensa": bool(delta > 0),
            "perdas_evitadas_kwh_dia": dperd, "variacao_cobertura": dcob,
            "motivo": ("evita perdas enquanto não há ripple nocivo, mas perde cobertura no atraso de detecção"
                       if delta > 0 else "o custo de ficar ligado é pequeno diante da cobertura perdida e do custo das manobras"),
        }
    res["persistencia_sensibilidade"] = {}
    for n in (1, 2, 3, 5):
        for hist in (True, False):
            s = cn.simular_dia(dimensionados[0], "seletivo", decisao, C.SEMENTE_GLOBAL, n_pers=n, histerese=hist)
            res["persistencia_sensibilidade"][f"N={n}, {'com' if hist else 'sem'} histerese de limiar"] = {
                "cobertura": s["cobertura"], "manobras_por_dia": s["manobras_por_dia"],
                "tempo_ligado_sem_necessidade_h": s["tempo_ligado_sem_necessidade_h"]}
    from . import exportar_projeto
    res["projeto"] = exportar_projeto.calcular()
    from . import exportar_laboratorio
    res["laboratorio"] = exportar_laboratorio.calcular()
    exportar_laboratorio.salvar_js(res["laboratorio"])
    return res


def salvar_json(res: dict, caminho: Path = SAIDA / "resultados.json") -> Path:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(_limpar(res), indent=1, ensure_ascii=False), encoding="utf-8")
    return caminho
