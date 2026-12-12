"""Dados do laboratório do site (app/).

O laboratório recalcula tudo no navegador (app/lab_modelo.js) com as mesmas equações do Python
(divisor de impedâncias com ESR, ESL e C, resolvido por harmônicas). Este módulo gera:

 - os parâmetros físicos que o site usa (lidos de config.py, nunca digitados no JavaScript);
 - uma grade de conferência calculada pelo Python (buck.py, atuadores/filme.py, filtro.py), com o mesmo
   passo dos controles do site, para a caixa "três caminhos".

A grade vai para a seção "laboratorio" do resultados.json e, copiada, para app/dados/laboratorio.js
(o navegador não lê arquivo local por fetch quando a página abre com duplo clique).
"""
import json
from pathlib import Path

import numpy as np

from . import config as C
from . import filtro as fl
from . import planta
from .atuadores import Filme
from .buck import com_atuador, pico_a_pico, rede_base

RAIZ = Path(__file__).resolve().parent.parent
SAIDA_APP = RAIZ / "app" / "dados"
CAMPOS = ("i_dc_a", "sem_pp", "antes_pp", "depois_pp", "s1_a", "s2_a", "razao", "c_est")


def parametros() -> dict:
    """Tudo que o JavaScript precisa, vindo de config.py (por módulo)."""
    mod = planta.modulo(C.M_MODULOS)
    return {
        "f_sw_hz": C.F_CHAVEAMENTO_HZ, "v_in_v": C.V_ENTRADA_V, "l_buck_h": C.L_BUCK_H, "r_l_ohm": C.R_L_BUCK_OHM,
        "r_stack_ohm": mod.r_stack_ohm, "l_cabo_h": C.L_CABO_H,
        "esr_unidade_ohm": C.ESR_UNIDADE_FILME_OHM, "esl_unidade_h": C.ESL_UNIDADE_FILME_H,
        "l_ligacao_h": C.L_LIGACAO_FILME_H, "c_unidade_f": C.C_UNIDADE_FILME_F, "unidades": C.UNIDADES_FILTRO,
        "n_celulas": mod.n_celulas, "area_cm2": C.AREA_CELULA_CM2, "v_ativacao_v": C.V_ATIVACAO_V,
        "r_area_ohm_cm2": C.R_AREA_OHM_CM2, "p_nom_w": mod.p_nom_w, "i_nom_a": mod.i_nom_a, "v_nom_v": mod.v_nom_v,
        "m_modulos": C.M_MODULOS, "p_planta_w": C.POTENCIA_PLANTA_W, "h2_kg_h": C.H2_KG_H,
        "p_min_pu": C.P_MIN_OPERACAO_PU, "limite_dano_pp": C.LIMITE_DANO_PP,
        "c_aviso": C.C_AVISO_FRACAO, "c_troca": C.C_TROCA_FRACAO,
        "n_harmonicas": C.LAB_N_HARMONICAS, "passo_p": C.LAB_P_PASSO_PU, "passo_c": C.LAB_C_PASSO_PU,
        "ruido_max": C.LAB_RUIDO_MAX_PU, "c_envelhecido": C.LAB_C_ENVELHECIDO_PADRAO, "semente_ruido": C.LAB_SEMENTE_RUIDO,
        "c_critica_p_min": float(fl.capacitancia_critica()), "sensor_ruido_janela": C.SENSOR_RUIDO_PU,
    }


def _caso(mod, c: float, p: float) -> dict:
    """Um ponto da grade: tudo calculado pelo modelo de harmônicas do Python."""
    pt = planta.ponto_operacao(p, mod)
    sem = rede_base(pt, mod)
    n = C.LAB_N_HARMONICAS
    pp_sem = pico_a_pico(sem.harmonicas(n)["i_stack"], sem.f_sw) / pt.i_dc_a
    if c <= 0.0:
        h = sem.harmonicas(n)
        r, c_est = 1.0, 0.0
    else:
        com = com_atuador(sem, Filme(mod, C.UNIDADES_FILTRO * c))
        h = com.harmonicas(n)
        r = float(fl.razao(c))
        c_est = float(fl.capacitancia_de_razao(r))
    return {
        "i_dc_a": pt.i_dc_a, "sem_pp": pp_sem,
        "antes_pp": pico_a_pico(h["i_l"], sem.f_sw) / pt.i_dc_a,
        "depois_pp": pico_a_pico(h["i_stack"], sem.f_sw) / pt.i_dc_a,
        "s1_a": 2.0 * abs(h["i_l"][0]), "s2_a": 2.0 * abs(h["i_stack"][0]),
        "razao": r, "c_est": c_est,
    }


def grade() -> dict:
    mod = planta.modulo(C.M_MODULOS)
    ps = [round(float(p), 6) for p in np.arange(C.P_MIN_OPERACAO_PU, 1.0 + 1e-9, C.LAB_P_PASSO_PU)]
    cs = [0.0] + [round(float(c), 6) for c in np.arange(C.LAB_C_PASSO_PU, 1.0 + 1e-9, C.LAB_C_PASSO_PU)]
    val = {k: [] for k in CAMPOS}
    for c in cs:
        linhas = [_caso(mod, c, p) for p in ps]
        for k in CAMPOS:
            val[k].append([x[k] for x in linhas])
    return {"p_pu": ps, "c_rel": cs, "campos": list(CAMPOS), "valores": val,
            "nota": "linhas = capacitância (c_rel), colunas = potência (p_pu); c_rel 0 = sem filtro; "
                    "razao e c_est sem ruído e sem erro de ganho entre sensores"}


def calcular() -> dict:
    return {"parametros": parametros(), "grade_python": grade()}


def salvar_js(dados: dict, destino: Path = None) -> Path:
    """Copia a seção para app/dados/laboratorio.js (o site lê daqui ao abrir com duplo clique)."""
    destino = destino or SAIDA_APP / "laboratorio.js"
    destino.parent.mkdir(parents=True, exist_ok=True)
    txt = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    destino.write_text("window.LAB_DADOS = " + txt + ";\n", encoding="utf-8")
    return destino


if __name__ == "__main__":
    d = calcular()
    print(salvar_js(d))
