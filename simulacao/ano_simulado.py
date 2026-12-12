"""Um ano de dados simulados para o aplicativo (app/).

O app reproduz este ano como se fossem dados ao vivo. Cada minuto de operação passa pela mesma lógica
do firmware (logica_modulo.py) com os erros de uma instalação sorteada (impedâncias, ganho dos sensores).

Dois anos de demonstração (ambos estimativas):
 - "troca": o módulo avisa e o filtro é trocado ATRASO_TROCA_DIAS depois do alerta de troca;
 - "ignorado": o aviso é ignorado por anos e o filtro continua envelhecendo (mostra o ripple perigoso
   e a decisão no sol fraco).
Passo de cálculo de 1 minuto. Com esse passo, a persistência de 0,15 s e a de 0,5 s cabem dentro de um
passo, então N = M = 1 e a média móvel é de 1 janela.
"""
import json
from pathlib import Path

import numpy as np

from . import config as C
from . import economia as ec
from . import filtro as fl
from . import logica_modulo as lm
from . import perfil_solar as ps
from . import planta

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "app" / "dados"
PASSO_S = 60.0
AMOSTRA_APP_MIN = 10
SAZONAL_DURACAO_H = 0.25           # ESTIMATIVA: variação sazonal da duração do dia em Pecém (baixa latitude)
SAZONAL_PICO = 0.05                # ESTIMATIVA: variação sazonal do pico de potência do campo solar
JANELAS_POR_PASSO = int(PASSO_S / C.JANELA_S)   # 1200 janelas de 50 ms por minuto, todas na média
RUIDO_JANELA_REL = 2.0e-4          # ruído do Goertzel em uma janela (sensor de 0,2%, banco de 25 bins, N = 10.000)
RUIDO_AMPLITUDE_REL = RUIDO_JANELA_REL / JANELAS_POR_PASSO ** 0.5   # cada passo é a média das janelas do minuto

ANOS = {
    "troca": {"rotulo": "Módulo avisa e o filtro é trocado", "idade_inicial": C.ANO_DEMO_IDADE_INICIAL_ANOS,
              "t_eol": C.ANO_DEMO_T_EOL_ANOS, "trocar": True},
    "ignorado": {"rotulo": "Aviso ignorado por anos", "idade_inicial": 9.3,
                 "t_eol": C.ANO_DEMO_T_EOL_ANOS, "trocar": False},
}


def potencia_do_dia(dia: int, horas: np.ndarray) -> np.ndarray:
    # Hemisfério sul: dia mais longo perto de 21 de dezembro (dia 355)
    sazon = np.cos(2 * np.pi * (dia - 355) / 365.0)
    nascer = C.NASCER_SOL_H - 0.5 * SAZONAL_DURACAO_H * sazon
    por = C.POR_SOL_H + 0.5 * SAZONAL_DURACAO_H * sazon
    pico = C.PV_POTENCIA_PICO_W * (1.0 + SAZONAL_PICO * sazon)
    x = (horas - nascer) / (por - nascer)
    g = np.where((x > 0) & (x < 1), np.sin(np.pi * np.clip(x, 0, 1)) ** C.EXPOENTE_PERFIL, 0.0)
    return np.minimum(1.0, pico * C.PV_EFICIENCIA * g / C.POTENCIA_PLANTA_W)


def _dose(c, p, k=1.0, m=C.M_MODULOS):
    rip = fl.ripple_sem_filtro_pp(p, m)
    rst = np.atleast_1d(fl.ripple_stack_pp(c, p, m))
    exposta = (rip >= C.LIMITE_DANO_PP) | (rst >= C.LIMITE_DANO_PP)
    return np.where(exposta, (C.RHO - 1.0) * (rst / np.maximum(rip, C.LIMITE_DANO_PP)) ** k, 0.0), rst, rip


def simular_ano(chave: str = "troca", semente: int = C.SEMENTE_GLOBAL, m: int = C.M_MODULOS) -> dict:
    cfg = ANOS[chave]
    rng = np.random.default_rng(semente + (0 if chave == "troca" else 1))
    inst = fl.Instalacao(rng, m)
    mod = planta.modulo(m)
    capex = ec.capex_brl()
    par = lm.Parametros(dt_s=PASSO_S, n_pers=1, m_pers=1, k_media=1, politica=lm.POLITICAS[C.POLITICA_SOL_FRACO],
                        razao_cal=inst.razao_cal)
    logica = lm.LogicaModulo(par, m)
    idade0 = cfg["idade_inicial"]
    t_idade_filtro0 = idade0                            # idade do filtro no dia 0
    troca_agendada = None
    dias, amostras, alertas = [], {k: [] for k in ("dia", "min", "p", "antes", "depois", "c_est", "filtro", "cmd", "h2")}, []
    acum_evitado = acum_aviso = 0.0
    c_ninguem_idade = idade0
    estado_prev = lm.OK
    cmd_prev = lm.NORMAL
    minutos_dia = np.arange(0.0, 24.0 * 60.0, PASSO_S / 60.0)
    horas = minutos_dia / 60.0
    for dia in range(365):
        idade_filtro = t_idade_filtro0 + dia / 365.0
        c_real = float(fl.capacitancia_rel(idade_filtro, cfg["t_eol"]))
        c_ninguem = float(fl.capacitancia_rel(c_ninguem_idade + dia / 365.0, cfg["t_eol"]))
        if troca_agendada is not None and dia >= troca_agendada:
            t_idade_filtro0, troca_agendada = -dia / 365.0, None   # filtro novo: idade zero a partir de hoje
            idade_filtro, c_real = 0.0, 1.0
            inst.razao_cal = fl.razao(1.0, m, inst.zs_esc, inst.esr_esc) * inst.ganho0 * (1 + inst.deriva_ano * 0.0)
            par = lm.Parametros(dt_s=PASSO_S, n_pers=1, m_pers=1, k_media=1,
                                politica=lm.POLITICAS[C.POLITICA_SOL_FRACO], razao_cal=inst.razao_cal)
            logica = lm.LogicaModulo(par, m)
            estado_prev = lm.OK
            alertas.append({"dia": dia, "minuto": 8 * 60, "tipo": "manutencao",
                            "mensagem": "Filtro de filme trocado e módulo recalibrado."})
        p_dia = potencia_do_dia(dia, horas)
        opera = p_dia >= C.P_MIN_OPERACAO_PU
        idx = np.where(opera)[0]
        if len(idx) == 0:
            continue
        p = p_dia[idx]
        a_ant, a_dep = fl.fundamentais(c_real, p, m)
        fator_inst = fl.razao(c_real, m, inst.zs_esc, inst.esr_esc) / fl.razao(c_real, m)
        g = inst.ganho0 * (1.0 + inst.deriva_ano * (idade_filtro))
        cmd_v = np.zeros(len(p), int)
        c_est_v = np.zeros(len(p))
        filt_v = np.zeros(len(p), int)
        for j in range(len(p)):
            ligado = logica.cmd != lm.ESPERA
            if ligado:
                a1 = a_ant[j] + RUIDO_AMPLITUDE_REL * rng.standard_normal()
                a2 = a_dep[j] * fator_inst * g + RUIDO_AMPLITUDE_REL * rng.standard_normal()
                s = logica.processar_medidas(a1, 1.0, a2, 1.0)
            else:
                s = logica.processar_medidas(0.0, 0.0, 0.0, 0.0)
            cmd_v[j], c_est_v[j], filt_v[j] = logica.cmd, s["c_est"], s["filtro"]
            # o comando vale a partir da próxima janela; registrar o estado de quando o stack estava desligado
            cmd_v[j] = lm.ESPERA if not ligado else cmd_v[j]
        # eventos de mudança de estado
        for j in range(len(p)):
            if filt_v[j] != estado_prev:
                minuto = int(minutos_dia[idx[j]])
                if filt_v[j] == lm.AVISO and estado_prev == lm.OK:
                    alertas.append({"dia": dia, "minuto": minuto, "tipo": "aviso",
                                    "mensagem": f"Capacitância do filtro caiu para {c_est_v[j] * 100:.1f}% da original.".replace(".", ",")})
                elif filt_v[j] == lm.TROCA:
                    alertas.append({"dia": dia, "minuto": minuto, "tipo": "troca",
                                    "mensagem": f"Troca do filtro recomendada: {c_est_v[j] * 100:.1f}% da capacitância original.".replace(".", ",")})
                    if cfg["trocar"] and troca_agendada is None:
                        troca_agendada = dia + int(round(C.ATRASO_TROCA_DIAS))
                elif filt_v[j] == lm.OK:
                    alertas.append({"dia": dia, "minuto": minuto, "tipo": "info", "mensagem": "Filtro voltou ao estado normal."})
                estado_prev = int(filt_v[j])
            if cmd_v[j] != cmd_prev:
                minuto = int(minutos_dia[idx[j]])
                if cmd_v[j] != lm.NORMAL and not any(a["dia"] == dia and a["tipo"] == "ripple" for a in alertas[-3:]):
                    alertas.append({"dia": dia, "minuto": minuto, "tipo": "ripple",
                                    "mensagem": "Ripple nocivo depois do filtro no sol fraco: eletrolisador em espera."})
                cmd_prev = int(cmd_v[j])
        # contabilidade do dia
        dose_real, rst, rip = _dose(c_real, p, 1.0, m)
        dose_sem, _, _ = _dose(0.0, p, 1.0, m)
        dose_nin, _, _ = _dose(c_ninguem, p, 1.0, m)
        em_espera = cmd_v == lm.ESPERA
        dt_h = PASSO_S / 3600.0
        heq = float((1.0 + np.where(em_espera, 0.0, dose_real)).sum() * dt_h)
        heq_sem = float((1.0 + dose_sem).sum() * dt_h)
        heq_nin = float((1.0 + dose_nin).sum() * dt_h)
        i_rel = np.array([planta.ponto_operacao(float(x), mod).i_dc_a / mod.i_nom_a for x in p])
        h2_pot = float((C.H2_KG_H * i_rel).sum() * dt_h)
        h2 = float((C.H2_KG_H * i_rel * (~em_espera)).sum() * dt_h)
        prej = capex * (heq_sem - heq) / C.L0_H - (h2_pot - h2) * C.PRECO_H2_BRL_KG
        evit_aviso = capex * (heq_nin - heq) / C.L0_H
        acum_evitado += prej
        acum_aviso += evit_aviso
        dias.append({"dia": dia, "c_real": c_real, "c_est": float(c_est_v[-1]), "filtro": int(filt_v[-1]),
                     "horas_op": float(len(p) * dt_h), "h2_kg": h2, "h2_perdido_kg": h2_pot - h2,
                     "horas_espera": float(em_espera.sum() * dt_h), "ripple_antes_max": float(rip.max()),
                     "ripple_depois_max": float(rst.max()), "prejuizo_evitado_brl": prej,
                     "prejuizo_evitado_acum_brl": acum_evitado, "evitado_pelo_aviso_acum_brl": acum_aviso,
                     "idade_filtro_anos": float(idade_filtro)})
        for j in range(0, len(p), AMOSTRA_APP_MIN):
            a = amostras
            a["dia"].append(dia)
            a["min"].append(int(minutos_dia[idx[j]]))
            a["p"].append(round(float(p[j]), 4))
            a["antes"].append(round(float(rip[j]), 5))
            a["depois"].append(round(float(rst[j]), 5))
            a["c_est"].append(round(float(c_est_v[j]), 4))
            a["filtro"].append(int(filt_v[j]))
            a["cmd"].append(int(cmd_v[j]))
            a["h2"].append(round(float(C.H2_KG_H * i_rel[j] * (0 if em_espera[j] else 1)), 3))
    return {"chave": chave, "rotulo": cfg["rotulo"], "idade_inicial_filtro_anos": cfg["idade_inicial"],
            "t_eol_anos": cfg["t_eol"], "troca_automatica": cfg["trocar"], "amostra_min": AMOSTRA_APP_MIN,
            "dias": dias, "amostras": amostras, "alertas": alertas}


def meta() -> dict:
    return {
        "aviso": "DADOS SIMULADOS. Valores marcados como estimativa em config.py; nada aqui foi medido na planta.",
        "planta": "EDP Pecém (piloto de 1,25 MW), 4 módulos de 37 células (estimativa)",
        "limites": {"aviso": C.C_AVISO_FRACAO, "troca": C.C_TROCA_FRACAO, "dano_pp": C.LIMITE_DANO_PP,
                    "desliga_pp": C.LIMITE_DESLIGAR_PP},
        "politica": C.POLITICA_SOL_FRACO, "preco_h2_brl_kg": C.PRECO_H2_BRL_KG,
        "estados_filtro": list(lm.NOMES_FILTRO), "comandos": list(lm.NOMES_CMD),
        "potencia_planta_kw": C.POTENCIA_PLANTA_W / 1e3, "h2_nominal_kg_h": C.H2_KG_H,
        "semente": C.SEMENTE_GLOBAL,
    }


def gerar(chaves=("troca", "ignorado")) -> dict:
    SAIDA.mkdir(parents=True, exist_ok=True)
    pacote = {"meta": meta(), "anos": {c: simular_ano(c) for c in chaves}}
    txt = json.dumps(pacote, ensure_ascii=False, separators=(",", ":"))
    (SAIDA / "ano_simulado.json").write_text(txt, encoding="utf-8")
    # versão em .js para abrir o app com duplo clique (sem servidor)
    (SAIDA / "ano_simulado.js").write_text("window.ANO_SIMULADO = " + txt + ";\n", encoding="utf-8")
    return pacote


if __name__ == "__main__":
    pc = gerar()
    for k, a in pc["anos"].items():
        print(k, len(a["dias"]), "dias,", len(a["amostras"]["dia"]), "amostras,", len(a["alertas"]), "alertas")
        for al in a["alertas"][:8]:
            print("  ", al["dia"], al["tipo"], al["mensagem"])
        print("   prejuízo evitado acumulado:", round(a["dias"][-1]["prejuizo_evitado_acum_brl"]))
