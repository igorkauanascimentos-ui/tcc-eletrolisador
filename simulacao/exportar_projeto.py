"""Resultados do novo foco: filtro de filme, módulo de monitoramento, envelhecimento, decisão e prejuízo.

Tudo vem de simulação; os valores em reais dependem de estimativas marcadas em config.py.
"""
import json

import numpy as np

from . import ano_simulado as an
from . import cenario_filtro as cf
from . import config as C
from . import filtro as fl
from . import validacao_goertzel as vg
from . import verificar_firmware as vf


def _sem_serie(r):
    return {k: v for k, v in r.items() if k != "serie"}


def calcular() -> dict:
    res = {}
    g = vg.rodar()
    res["goertzel"] = {"comparacao_ruido": vg.comparar(), "por_faixa": g["por_faixa"], "um_bin": g["um_bin"],
                       "misto_revocacao": g["misto_revocacao"], "erro_relativo_pp": g["erro_relativo_pp"],
                       "ruido": g["ruido"], "n": g["n"], "n_nocivas": g["n_nocivas"]}
    c_grade = [1.0, 0.97, 0.95, 0.9, 0.8, 0.6, 0.5]
    res["filtro"] = {
        "razao_filtro_novo": float(fl.razao(1.0)),
        "sensibilidade_razao_pct_por_pct": fl.sensibilidade_razao(),
        "capacitancia_critica_p_min": fl.capacitancia_critica(),
        "ripple_stack_p_min": {str(c): float(fl.ripple_stack_pp(c, C.P_MIN_OPERACAO_PU)) for c in (1.0, 0.5, 0.3, 0.2, 0.0)},
        "erro_estimativa_instalacao_nova": fl.erro_da_estimativa(c_grade, 0.0),
        "erro_estimativa_5_anos": fl.erro_da_estimativa(c_grade, 5.0),
        "idade_aviso_troca_anos": {str(t): {
            "aviso": fl.idade_para_capacitancia(C.C_AVISO_FRACAO, t_eol=t),
            "troca": fl.idade_para_capacitancia(C.C_TROCA_FRACAO, t_eol=t),
            "ripple_perigoso": fl.idade_para_capacitancia(fl.capacitancia_critica(), t_eol=t)}
            for t in C.T_EOL_VARREDURA_ANOS},
        "curva_capacitancia": {str(t): [float(fl.capacitancia_rel(a, t_eol=t)) for a in np.linspace(0, 20, 81)]
                               for t in C.T_EOL_VARREDURA_ANOS},
    }
    res["decisao_sol_fraco"] = {
        "linhas": cf.comparar_politicas(c_lista=(1.0, 0.6, 0.4, 0.3, 0.2, 0.0)),
        "equilibrio_modo_minimo_sem_filtro": cf.equilibrio_modo_minimo(0.0),
        "equilibrio_modo_minimo_c40": cf.equilibrio_modo_minimo(0.4),
        "dano_no_modo_minimo": C.DANO_NO_MODO_MINIMO, "preco_h2_brl_kg": C.PRECO_H2_BRL_KG,
    }
    res["envelhecimento"] = {str(t): {c: (_sem_serie(r) if t != C.ANO_DEMO_T_EOL_ANOS else r)
                                      for c, r in cf.comparar_cenarios(t).items()}
                             for t in C.T_EOL_VARREDURA_ANOS}
    res["prejuizo_evitado"] = {str(k): cf.prejuizo_evitado(C.T_EOL_ANOS, k) for k in C.EXPOENTES_DANO}
    f = vf.executar()
    res["firmware"] = {k: v for k, v in f.items() if k not in ("py", "cpp")}
    arq = an.SAIDA / "ano_simulado.json"
    if arq.exists():
        pac = json.loads(arq.read_text(encoding="utf-8"))
        res["ano_app"] = {k: {"dias": len(a["dias"]), "amostras": len(a["amostras"]["dia"]),
                              "alertas": [x for x in a["alertas"] if x["tipo"] != "ripple"][:6],
                              "dias_com_espera": sum(1 for d in a["dias"] if d["horas_espera"] > 0),
                              "prejuizo_evitado_ano_brl": a["dias"][-1]["prejuizo_evitado_acum_brl"],
                              "h2_perdido_ano_kg": sum(d["h2_perdido_kg"] for d in a["dias"])}
                          for k, a in pac["anos"].items()}
    return res
