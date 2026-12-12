"""Figuras e tabelas do capítulo de Resultados.

Padrão: sem título dentro da imagem (o título vai na legenda do texto, no padrão ABNT, acima da figura),
rótulos em português, vírgula decimal, cores distinguíveis também em escala de cinza, 300 dpi.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

from . import config as C
from . import features as feat
from . import sinais as sg

RAIZ = Path(__file__).resolve().parent.parent
FIG = RAIZ / "resultados" / "figuras"
TAB = RAIZ / "resultados" / "tabelas"
PALETA = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9"]
MARCAS = ["o", "s", "^", "D", "v", "P"]
NOMES_ATU = {"supercap_passivo": "Supercapacitor", "filme": "Capacitor de filme", "indutor": "Indutor em série"}
NOMES_MODO = {"sempre_ligado": "Sempre ligado", "seletivo": "Seletivo"}
NOMES_CLF = {"svm": "SVM", "floresta": "Floresta aleatória", "limiar": "Regra por limiar"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9, "legend.fontsize": 8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.3,
    "figure.dpi": 100, "savefig.dpi": 300, "savefig.bbox": "tight",
})


def _v(x, _=None):
    return f"{x:g}".replace(".", ",")


def _virgula(ax, x=True, y=True):
    if x:
        ax.xaxis.set_major_formatter(FuncFormatter(_v))
    if y:
        ax.yaxis.set_major_formatter(FuncFormatter(_v))


def _salvar(fig, nome):
    from matplotlib.ticker import ScalarFormatter
    for a in fig.axes:                      # vírgula decimal em todos os eixos numéricos lineares
        for eixo in (a.xaxis, a.yaxis):
            if isinstance(eixo.get_major_formatter(), ScalarFormatter) and eixo.get_scale() == "linear":
                eixo.set_major_formatter(FuncFormatter(_v))
    FIG.mkdir(parents=True, exist_ok=True)
    caminho = FIG / f"{nome}.png"
    fig.savefig(caminho)
    plt.close(fig)
    return caminho


def fig01_perfil(res):
    p = res["perfil_dia"]
    h = np.array([x["hora"] for x in p])
    pot = np.array([x["potencia_pu"] for x in p])
    rip = np.array([x["ripple_pp_pu"] for x in p]) * 100
    noc = np.array([x["nocivo"] for x in p])
    fig, ax = plt.subplots(2, 1, figsize=(6.3, 4.2), sharex=True)
    ax[0].plot(h, pot, color=PALETA[0])
    ax[0].set_ylabel("Potência (pu)")
    ax[1].plot(h[rip > 0], rip[rip > 0], color=PALETA[1], label="Ripple pico a pico")
    ax[1].axhline(C.LIMITE_DANO_PP * 100, color="black", ls="--", lw=1, label="Limite de dano (estimativa)")
    ax[1].fill_between(h, 0, rip.max() * 1.05, where=noc, color=PALETA[1], alpha=0.2, label="Faixa nociva")
    ax[1].set_ylabel("Ripple (% da média)")
    ax[1].set_xlabel("Hora do dia")
    ax[1].set_xlim(5, 19)
    ax[1].set_ylim(0, 24)
    ax[1].legend(loc="upper center", ncol=1, frameon=False)
    for a in ax:
        _virgula(a)
    return _salvar(fig, "fig01_perfil_dia_ripple")


def fig02_janelas(res):
    rng = np.random.default_rng(C.SEMENTE_GLOBAL)
    fig, ax = plt.subplots(5, 2, figsize=(6.5, 7.4), constrained_layout=True)
    t_ms = np.arange(int(0.002 * C.FS_HZ)) / C.FS_HZ * 1e3
    for c in range(5):
        x, m = sg.gerar_janela(c, 0.3, rng)
        ax[c, 0].plot(t_ms, x[:len(t_ms)], color=PALETA[c], lw=1)
        ax[c, 0].set_ylabel(f"Classe {c}\n(pu)")
        w = np.hanning(len(x))
        esp = np.abs(np.fft.rfft((x - x.mean()) * w)) / len(x) * 4
        f = np.fft.rfftfreq(len(x), 1 / C.FS_HZ) / 1e3
        ax[c, 1].plot(f, esp, color=PALETA[c], lw=0.8)
        ax[c, 1].set_xlim(0, 60)
        ax[c, 1].set_ylabel("Amplitude (pu)")
        for a in ax[c]:
            _virgula(a)
    ax[-1, 0].set_xlabel("Tempo (ms)")
    ax[-1, 1].set_xlabel("Frequência (kHz)")
    return _salvar(fig, "fig02_janelas_das_classes")


def fig03_confusao(res):
    cm = res["classificador"]["padrao"]["matriz_confusao"]
    fig, ax = plt.subplots(1, 2, figsize=(6.3, 3.0))
    for a, k in zip(ax, ("svm", "floresta")):
        m = np.array(cm[k])
        a.imshow(m, cmap="Blues")
        a.grid(False)
        for i in range(5):
            for j in range(5):
                a.text(j, i, str(m[i, j]), ha="center", va="center", color="white" if m[i, j] > m.max() / 2 else "black")
        a.set_xticks(range(5)); a.set_yticks(range(5))
        a.set_xlabel("Classe prevista"); a.set_ylabel("Classe real")
        a.set_title(NOMES_CLF[k], fontsize=9)
    return _salvar(fig, "fig03_matriz_de_confusao")


def fig04_cadeia(res):
    cond = res["classificador"]["condicoes"]
    efeitos = [("ruido_pu", "Ruído (% de 1 pu)", 100), ("banda_hz", "Banda do sensor (kHz)", 1e-3),
               ("ganho_erro", "Erro de ganho (%)", 100), ("bits", "Bits do ADC", 1), ("fs_hz", "Taxa do ADC (kHz)", 1e-3)]
    fig, ax = plt.subplots(2, 3, figsize=(6.8, 4.6), constrained_layout=True)
    ax = ax.ravel()
    for a, (nome, rot, esc) in zip(ax, efeitos):
        pts = cond[nome]
        finitos = [p["valor"] for p in pts if np.isfinite(p["valor"])]
        xs = [(p["valor"] if np.isfinite(p["valor"]) else 2 * max(finitos)) * esc for p in pts]
        for i, k in enumerate(("svm", "floresta", "limiar")):
            # o SVM e a floresta coincidem em quase todos os pontos: o SVM é desenhado vazado, por cima
            kw = {"markerfacecolor": "none", "markersize": 8, "zorder": 3} if k == "svm" else {"markersize": 5}
            a.plot(xs, [p[k]["f1"] for p in pts], marker=MARCAS[i], color=PALETA[i], label=NOMES_CLF[k], lw=1, **kw)
        a.set_xlabel(rot)
        a.set_ylabel("F1 (nocivo)")
        a.set_ylim(0, 1.02)
        _virgula(a)
    ax[-1].axis("off")
    h, l = ax[0].get_legend_handles_labels()
    ax[-1].legend(h, l, loc="center", frameon=False)
    return _salvar(fig, "fig04_cadeia_de_medicao")


def fig05_vantagem(res):
    cl = res["classificador"]
    faixa = [f for f in cl["faixa_nao_vista"]["por_faixa"] if f["svm"]["n_nocivas"] > 0][0]
    conds = [("Teste\npadrão", cl["padrao"]["teste_metricas"]),
             ("Faixa de\npotência\nnão vista", faixa),
             ("Sensor com\nruído de 1%", cl["condicoes"]["ruido_alto"])]
    fig, ax = plt.subplots(1, 2, figsize=(6.8, 3.4), constrained_layout=True)
    larg = 0.26
    for j, (rot, r) in enumerate(conds):
        for i, k in enumerate(("svm", "floresta", "limiar")):
            ax[0].bar(j + (i - 1) * larg, r[k]["f1"], larg, color=PALETA[i], label=NOMES_CLF[k] if j == 0 else None)
    ax[0].set_xticks(range(3)); ax[0].set_xticklabels([c[0] for c in conds], fontsize=7)
    ax[0].set_ylabel("F1 (nocivo)"); ax[0].set_ylim(0, 1.05)
    fig.legend(*ax[0].get_legend_handles_labels(), loc="outside lower center", ncol=3, frameon=False, fontsize=8)
    mist = [("Teste\npadrão", cl["condicoes"]["referencia"]["misto_revocacao"]),
            ("Faixa de\npotência\nnão vista", cl["faixa_nao_vista"]["agregado"]["misto_revocacao"]),
            ("Sensor com\nruído de 1%", cl["condicoes"]["ruido_alto"]["misto_revocacao"])]
    for j, (rot, r) in enumerate(mist):
        for i, k in enumerate(("svm", "floresta", "limiar")):
            ax[1].bar(j + (i - 1) * larg, r[k], larg, color=PALETA[i])
    ax[1].set_xticks(range(3)); ax[1].set_xticklabels([m[0] for m in mist], fontsize=7)
    ax[1].set_ylabel("Revocação no sinal misto"); ax[1].set_ylim(0, 1.05)
    for a in ax:
        _virgula(a, x=False)
    return _salvar(fig, "fig05_vantagem_sobre_a_regra_simples")


def fig06_remocao_custo(res):
    fig, ax = plt.subplots(1, 2, figsize=(6.5, 3.2))
    for i, (nome, linhas) in enumerate(res["curvas_tamanho"].items()):
        custo = [np.sqrt(l["custo_brl"][0] * l["custo_brl"][1]) * res["planta"]["modulos"] / 1e3 for l in linhas]
        rem = [l["remocao_pp"] * 100 for l in linhas]
        vol = [l["volume_l"] * res["planta"]["modulos"] for l in linhas]
        ax[0].plot(custo, rem, marker=MARCAS[i], color=PALETA[i], label=NOMES_ATU[nome], lw=1)
        ax[1].plot(vol, rem, marker=MARCAS[i], color=PALETA[i], label=NOMES_ATU[nome], lw=1)
    for a in ax:
        a.axhline(C.R_ALVO_REMOCAO * 100, color="black", ls="--", lw=1)
        a.set_xscale("log"); a.set_ylabel("Ripple removido no stack (%)"); a.set_ylim(0, 100)
        _virgula(a, x=False)
    ax[0].set_xlabel("Custo na planta, ponto médio da faixa (R$ mil)")
    ax[1].set_xlabel("Volume na planta (L)")
    ax[0].legend(frameon=False, loc="lower right")
    return _salvar(fig, "fig06_remocao_de_ripple_por_custo_e_volume")


def fig07_validacao_tempo(res):
    v = res["validacao_tempo"]
    fig, ax = plt.subplots(figsize=(6.0, 2.8))
    n = np.array(v["harmonicas"])
    ax.bar(n - 0.18, np.array(v["frequencia_a"]), 0.36, color=PALETA[0], label="Modelo em frequência")
    ax.bar(n + 0.18, np.array(v["tempo_a"]), 0.36, color=PALETA[1], label="Equações no tempo")
    ax.set_yscale("log"); ax.set_xlabel("Harmônica (múltiplo de 10 kHz)"); ax.set_ylabel("Corrente no stack (A, pico)")
    ax.legend(frameon=False)
    return _salvar(fig, "fig07_verificacao_no_tempo")


def fig08_cobertura(res):
    cd = res["cobertura_duracao"]
    d = [x["duracao_s"] for x in cd["ideal"]]
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    ax.plot(d, [x["cobertura_analitica_ideal"] * 100 for x in cd["ideal"]], color="black", ls="--", label="Conta analítica (detecção perfeita)")
    ax.plot(d, [x["cobertura_simulada"] * 100 for x in cd["ideal"]], marker="o", color=PALETA[0], lw=1, label="Simulada, detecção perfeita")
    ax.plot(d, [x["cobertura_simulada"] * 100 for x in cd["classificador_faixa_nao_vista"]], marker="s", color=PALETA[1], lw=1,
            label="Simulada, com o erro do classificador")
    ax.set_xscale("log"); ax.set_xlabel("Duração do evento nocivo (s)"); ax.set_ylabel("Cobertura (%)")
    ax.set_ylim(0, 102); ax.legend(frameon=False, loc="lower right")
    _virgula(ax, x=False)
    return _salvar(fig, "fig08_cobertura_por_duracao_do_evento")


def fig09_manobras(res):
    sims = res["cenarios"]["alvo"]
    nomes = [s["atuador"] for s in sims if s["modo"] == "sempre_ligado"]
    fig, ax = plt.subplots(1, 3, figsize=(7.2, 3.2), constrained_layout=True)
    larg = 0.36
    for j, modo in enumerate(("sempre_ligado", "seletivo")):
        vals = [[s for s in sims if s["atuador"] == n and s["modo"] == modo][0] for n in nomes]
        ax[0].bar(np.arange(3) + (j - 0.5) * larg, [v["tempo_ligado_sem_necessidade_h"] for v in vals], larg, color=PALETA[j], label=NOMES_MODO[modo])
        ax[1].bar(np.arange(3) + (j - 0.5) * larg, [v["manobras_por_dia"] for v in vals], larg, color=PALETA[j])
        ax[2].bar(np.arange(3) + (j - 0.5) * larg, [max(v["energia_perdas_kwh_dia"], 1e-3) for v in vals], larg, color=PALETA[j])
    for a, rot in zip(ax, ("Ligado sem necessidade\n(h por dia, por módulo)", "Manobras por dia\n(planta)", "Perdas de energia\n(kWh por dia, planta)")):
        a.set_xticks(range(3)); a.set_xticklabels(["Super-\ncap.", "Filme", "Indutor"], fontsize=7); a.set_ylabel(rot, fontsize=8)
        _virgula(a, x=False)
    ax[2].set_yscale("log")
    ax[0].set_ylim(0, 13.5)
    ax[0].legend(frameon=False, fontsize=7, loc="upper right")
    return _salvar(fig, "fig09_tempo_ligado_manobras_e_cobertura")


def fig10_comparacao(res):
    a_alvo = res["atuadores_alvo"]
    nomes = [n for n in a_alvo if a_alvo[n]]
    fig, ax = plt.subplots(1, 3, figsize=(6.8, 2.9))
    m = res["planta"]["modulos"]
    custo = [np.sqrt(a_alvo[n]["custo_planta_brl"][0] * a_alvo[n]["custo_planta_brl"][1]) / 1e3 for n in nomes]
    vol = [a_alvo[n]["volume_planta_l"] for n in nomes]
    perda = [a_alvo[n]["perda_total_w"] * m / 1e3 for n in nomes]
    for a, v, rot in zip(ax, (custo, vol, perda), ("Custo (R$ mil, ponto médio)", "Volume (L)", "Perda em carga (kW)")):
        a.bar(range(len(nomes)), v, color=PALETA[:len(nomes)])
        a.set_yscale("log"); a.set_xticks(range(len(nomes)))
        a.set_xticklabels(["Super-\ncap.", "Filme", "Indutor"][:len(nomes)], fontsize=7)
        a.set_ylabel(rot, fontsize=8); _virgula(a, x=False)
    return _salvar(fig, "fig10_atuadores_para_a_mesma_remocao")


def fig11_economia(res):
    sims = res["cenarios"]["alvo"]
    fig, ax = plt.subplots(figsize=(6.3, 3.2))
    nomes = [s["atuador"] for s in sims if s["modo"] == "sempre_ligado"]
    larg = 0.36
    for j, modo in enumerate(("sempre_ligado", "seletivo")):
        for i, n in enumerate(nomes):
            s = [x for x in sims if x["atuador"] == n and x["modo"] == modo][0]
            central = s["economia"]["1.0"]["economia_liquida_ano_brl"] / 1e3
            raiz = s["economia"]["0.5"]["economia_liquida_ano_brl"] / 1e3
            quad = s["economia"]["2.0"]["economia_liquida_ano_brl"] / 1e3
            x = i + (j - 0.5) * larg
            ax.bar(x, central, larg, color=PALETA[j], label=NOMES_MODO[modo] if i == 0 else None)
            ax.errorbar(x, central, yerr=[[central - raiz], [quad - central]], color="black", capsize=3, lw=1)
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(range(len(nomes))); ax.set_xticklabels([NOMES_ATU[n] for n in nomes], fontsize=8)
    ax.set_ylabel("Economia líquida (R$ mil por ano)")
    ax.legend(frameon=False); _virgula(ax, x=False)
    return _salvar(fig, "fig11_economia_liquida_por_ano")


TODAS = (fig01_perfil, fig02_janelas, fig03_confusao, fig04_cadeia, fig05_vantagem, fig06_remocao_custo,
         fig07_validacao_tempo, fig08_cobertura, fig09_manobras, fig10_comparacao, fig11_economia)


def gerar_figuras(res):
    from .figuras_projeto import TODAS_PROJETO
    return [f(res) for f in TODAS] + [f(res) for f in TODAS_PROJETO]


# ------------------------------------------------------------------ tabelas
def n(x, casas=2):
    if x is None:
        return "-"
    if isinstance(x, str):
        return x
    if x == float("inf"):
        return "sem retorno"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def _md(cab, linhas):
    out = ["| " + " | ".join(cab) + " |", "|" + "|".join(["---"] * len(cab)) + "|"]
    out += ["| " + " | ".join(str(c) for c in l) + " |" for l in linhas]
    return "\n".join(out) + "\n"


def _csv(cab, linhas):
    return "\n".join(";".join(str(c) for c in l) for l in [cab] + linhas) + "\n"


def tabelas(res) -> dict:
    TAB.mkdir(parents=True, exist_ok=True)
    cl = res["classificador"]
    t = {}
    # T5 parâmetros estimados
    linhas = [[nome, f"{p['valor']}", p["tipo"]] for nome, p in res["parametros"].items() if p["tipo"] != "publico"]
    t["tab05_parametros_estimados"] = (["Parâmetro", "Valor", "Tipo"], linhas)
    # T6 classificadores
    def lin(rot, r):
        out = []
        for k in ("svm", "floresta", "limiar"):
            m = r[k]
            ac5 = r.get("acuracia_5_classes", {}).get(k)
            out.append([rot, NOMES_CLF[k], n(m["precisao"], 3), n(m["revocacao"], 3), n(m["f1"], 3),
                        n(ac5, 3) if ac5 is not None else "-"])
        return out
    faixa = [f for f in cl["faixa_nao_vista"]["por_faixa"] if f["svm"]["n_nocivas"] > 0][0]
    rot_faixa = f"Faixa não vista {n(faixa['faixa'][0], 1)} a {n(faixa['faixa'][1], 1)} pu"
    linhas = (lin("Teste padrão (70/15/15)", cl["padrao"]["teste_metricas"])
              + lin(rot_faixa, faixa)
              + lin("Sensor com ruído de 1%", cl["condicoes"]["ruido_alto"]))
    t["tab06_classificadores"] = (["Condição", "Classificador", "Precisão", "Revocação", "F1", "Acerto de tipo (5 classes)"], linhas)
    # T6b vantagem
    linhas = []
    for rot, r in (("Teste padrão", cl["padrao"]["teste_metricas"]), (rot_faixa, faixa),
                   ("Sensor com ruído de 1%", cl["condicoes"]["ruido_alto"])):
        for k in ("svm", "floresta"):
            linhas.append([rot, NOMES_CLF[k], n(r["vantagem_f1_sobre_limiar"][k], 3), n(r["vantagem_revocacao_sobre_limiar"][k], 3)])
    t["tab06b_vantagem_sobre_limiar"] = (["Condição", "Classificador", "Vantagem em F1", "Vantagem em revocação"], linhas)
    # T7 atuadores
    linhas = []
    for rot, grupo in (("Tamanho base", res["atuadores_base"]), (f"Dimensionado para remover {C.R_ALVO_REMOCAO*100:.0f}%", res["atuadores_alvo"])):
        for nome, a in grupo.items():
            if not a:
                continue
            m = res["planta"]["modulos"]
            custo = [c * m for c in a["custo_brl"]]
            tam = (f"{n(a['tamanho'] * 1e6, 1)} µH" if nome == "indutor"
                   else f"{n(a['tamanho'], 0)} " + ("strings" if nome == "supercap_passivo" else "unidades de 1 mF"))
            linhas.append([rot, NOMES_ATU[nome], tam, n(a["remocao_pp"] * 100, 1),
                           n(a["perda_total_w"] * m / 1e3, 2), f"{n(custo[0]/1e3,1)} a {n(custo[1]/1e3,1)}", n(a["volume_l"] * m, 1)])
    t["tab07_atuadores"] = (["Dimensionamento", "Atuador", "Tamanho por módulo", "Ripple removido (%)",
                             "Perda em carga (kW, planta)", "Custo (R$ mil, planta)", "Volume (L, planta)"], linhas)
    # T7b sensibilidades
    s = res["sens_supercap"]
    linhas = []
    for grupo, rot in (("strings", "Strings em paralelo"), ("esr_mult_10khz", "ESR em 10 kHz ÷ ESR em CC"),
                       ("esl_celula_nh", "ESL por célula (nH)"), ("l_cabo_uh", "L do cabo até o stack (µH)"),
                       ("l_buck_fator", "L do buck (× valor base)"), ("modulos_m", "Módulos em paralelo")):
        for k, v in s[grupo].items():
            linhas.append([rot, k.replace(".", ","), n(v * 100, 1)])
    t["tab07b_sensibilidade_supercapacitor"] = (["Parâmetro varrido", "Valor", "Ripple removido (%)"], linhas)
    # T8 cenários
    linhas = []
    for sm in res["cenarios"]["alvo"]:
        linhas.append([NOMES_ATU[sm["atuador"]], NOMES_MODO[sm["modo"]], n(sm["cobertura"] * 100, 2),
                       n(sm["tempo_ligado_h"], 2), n(sm["tempo_ligado_sem_necessidade_h"], 2), sm["manobras_por_dia"],
                       n(sm["energia_perdas_kwh_dia"], 2), n(sm["remocao_efetiva_na_exposicao"] * 100, 1)])
    t["tab08_cenarios"] = (["Atuador", "Modo", "Cobertura (%)", "Tempo ligado (h/dia)", "Ligado sem necessidade (h/dia)",
                            "Manobras/dia (planta)", "Perdas (kWh/dia)", "Remoção efetiva na exposição (%)"], linhas)
    # T9 economia
    linhas = []
    for sm in res["cenarios"]["alvo"]:
        e = sm["economia"]["1.0"]
        linhas.append([NOMES_ATU[sm["atuador"]], NOMES_MODO[sm["modo"]], n(e["vida_sem_modulo_anos"], 2), n(e["vida_com_modulo_anos"], 2),
                       n(e["economia_capital_ano_brl"] / 1e3, 1), n(e["economia_liquida_ano_brl"] / 1e3, 1),
                       f"{n(e['payback_anos']['melhor'], 2)} a {n(e['payback_anos']['pior'], 2)}"])
    t["tab09_economia"] = (["Atuador", "Modo", "Vida sem módulo (anos)", "Vida com módulo (anos)", "Economia de capital (R$ mil/ano)",
                            "Economia líquida (R$ mil/ano)", "Retorno (anos, melhor a pior preço)"], linhas)
    # T10 cenários de f_h e expoentes
    linhas = []
    for sm in res["cenarios"]["alvo"]:
        if sm["modo"] != "seletivo":
            continue
        for k, e in sm["economia"].items():
            linhas.append([NOMES_ATU[sm["atuador"]], f"k = {k}".replace(".", ","), n(e["f_h"] * 100, 1), n(e["vida_com_modulo_anos"], 2), n(e["economia_liquida_ano_brl"] / 1e3, 1)])
        for f, e in sm["economia_cenarios_fh"].items():
            linhas.append([NOMES_ATU[sm["atuador"]], f"f_h = {float(f)*100:.0f}%", n(float(f) * 100, 1), n(e["vida_com_modulo_anos"], 2),
                           n(e["economia_liquida_ano_brl"] / 1e3, 1)])
    t["tab10_sensibilidade_economia"] = (["Atuador (seletivo)", "Variação", "f_h (%)", "Vida com módulo (anos)", "Economia líquida (R$ mil/ano)"], linhas)
    # T11 seletivo compensa
    linhas = [[NOMES_ATU[k], n(v["delta_liquida_ano_brl"] / 1e3, 1), "sim" if v["compensa"] else "não", v["motivo"]]
              for k, v in res["seletivo_compensa"].items()]
    t["tab11_selecao_compensa"] = (["Atuador", "Seletivo menos sempre ligado (R$ mil/ano)", "Seletivo compensa?", "Motivo"], linhas)
    # T3 do TCC
    linhas = [[n(x["f_h"] * 100, 0) + "%", n(x["d"], 2), n(x["vida_anos"], 1), n(x["custo_rs_h"], 2)] for x in res["tabela3_tcc"]]
    t["tab03_reproducao_da_tabela_3_do_tcc"] = (["f_h", "d", "Vida (anos)", "Custo de capital (R$/h)"], linhas)
    for nome, (cab, lin_) in t.items():
        (TAB / f"{nome}.md").write_text(_md(cab, lin_), encoding="utf-8")
        (TAB / f"{nome}.csv").write_text(_csv(cab, lin_), encoding="utf-8-sig")
    from .figuras_projeto import tabelas_projeto
    t.update(tabelas_projeto(res))
    return t
