"""Figuras e tabelas do capítulo "Projeto do sistema" e dos resultados do filtro."""
import matplotlib.pyplot as plt
import numpy as np

from . import config as C
from .figuras import PALETA, MARCAS, _salvar, _virgula, n, TAB, _md, _csv

ROT_CEN = {"sem_filtro": "Sem filtro", "saudavel": "Filtro ideal", "ninguem_percebe": "Envelhece, ninguém percebe",
           "modulo_avisa": "Módulo avisa e troca"}
ROT_POL = {"manter": "Manter", "minimo": "Modo mínimo", "espera": "Espera"}


def fig12_detectores(res):
    linhas = res["projeto"]["goertzel"]["comparacao_ruido"]
    x = [l["ruido_pu"] * 100 for l in linhas]
    fig, ax = plt.subplots(figsize=(6.3, 3.2))
    for i, (k, rot) in enumerate((("goertzel", "Goertzel em 10 kHz"), ("svm", "SVM"), ("floresta", "Floresta aleatória"),
                                  ("limiar", "Regra por limiar"))):
        ax.plot(x, [l["f1"][k] for l in linhas], marker=MARCAS[i], color=PALETA[i], label=rot)
    ax.set_xlabel("Ruído do sensor (% da corrente média)"); ax.set_ylabel("F1 da decisão \"nocivo\"")
    ax.set_ylim(-0.02, 1.02); ax.legend(frameon=False); _virgula(ax)
    return _salvar(fig, "fig12_detectores_ruido")


def fig13_filtro(res):
    from . import filtro as fl
    f = res["projeto"]["filtro"]
    c = np.linspace(0.3, 1.0, 50)
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.6, 3.0))
    a.plot(c * 100, fl.razao(c) * 100, color=PALETA[0])
    a.set_xlabel("Capacitância do filtro (% da original)"); a.set_ylabel("Ripple depois / antes (%)")
    for k, nome, cor in (("erro_estimativa_instalacao_nova", "instalação nova", PALETA[0]),
                         ("erro_estimativa_5_anos", "5 anos de deriva", PALETA[1])):
        e = f[k]
        b.plot(np.array(e["c_real"]) * 100, np.array(e["erro_p95_abs"]) * 100, marker="o", color=cor, label=nome)
    b.set_xlim(45, 102); b.set_ylim(0, 3)
    b.set_xlabel("Capacitância real (% da original)"); b.set_ylabel("Erro da estimativa, 95% dos casos (p.p.)")
    b.legend(frameon=False); _virgula(a); _virgula(b)
    return _salvar(fig, "fig13_filtro_atenuacao_estimativa")


def fig14_envelhecimento(res):
    f = res["projeto"]["filtro"]
    anos = np.linspace(0, 20, 81)
    fig, ax = plt.subplots(figsize=(6.3, 3.2))
    for i, t in enumerate(C.T_EOL_VARREDURA_ANOS):
        ax.plot(anos, np.array(f["curva_capacitancia"][str(t)]) * 100, color=PALETA[i], label=f"5% de perda em {t:g} anos")
    ax.axhline(C.C_AVISO_FRACAO * 100, color="gray", ls="--", lw=1); ax.text(19.9, C.C_AVISO_FRACAO * 100 + 1, "aviso", ha="right", fontsize=8)
    ax.axhline(C.C_TROCA_FRACAO * 100, color="gray", ls="--", lw=1); ax.text(19.9, C.C_TROCA_FRACAO * 100 - 4, "troca", ha="right", fontsize=8)
    ax.axhline(f["capacitancia_critica_p_min"] * 100, color="#B00020", ls=":", lw=1.4)
    ax.text(19.9, f["capacitancia_critica_p_min"] * 100 + 1, "ripple volta a passar do limite", ha="right", fontsize=8, color="#B00020")
    ax.set_xlabel("Idade do filtro (anos)"); ax.set_ylabel("Capacitância (% da original)")
    ax.set_ylim(0, 105); ax.legend(frameon=False, loc="lower left"); _virgula(ax)
    return _salvar(fig, "fig14_envelhecimento_filtro")


def fig15_cenarios(res):
    env = res["projeto"]["envelhecimento"]
    fig, ax = plt.subplots(figsize=(6.3, 3.2))
    larg = 0.2
    for j, c in enumerate(("sem_filtro", "saudavel", "ninguem_percebe", "modulo_avisa")):
        v = [env[str(t)][c]["vida_stack_anos"] for t in C.T_EOL_VARREDURA_ANOS]
        ax.bar(np.arange(3) + (j - 1.5) * larg, v, larg, color=PALETA[j], label=ROT_CEN[c])
    ax.set_xticks(range(3)); ax.set_xticklabels([f"5% de perda em {t:g} anos" for t in C.T_EOL_VARREDURA_ANOS], fontsize=8)
    ax.set_ylim(10, 15); ax.set_ylabel("Vida estimada do eletrolisador (anos)")
    ax.legend(frameon=False, fontsize=7, loc="lower right"); _virgula(ax, x=False)
    return _salvar(fig, "fig15_vida_por_cenario")


def fig16_decisao(res):
    linhas = res["projeto"]["decisao_sol_fraco"]["linhas"]
    cs = sorted({l["c_rel"] for l in linhas}, reverse=True)
    fig, ax = plt.subplots(figsize=(6.3, 3.2))
    larg = 0.27
    for j, pol in enumerate(("manter", "minimo", "espera")):
        v = [min(next(l for l in linhas if l["c_rel"] == c and l["politica"] == pol)["custo_total_ano_brl"] / 1e6, 4.5) for c in cs]
        ax.bar(np.arange(len(cs)) + (j - 1) * larg, v, larg, color=PALETA[j], label=ROT_POL[pol])
    ax.set_xticks(range(len(cs))); ax.set_xticklabels([f"{c * 100:.0f}%".replace(".", ",") for c in cs])
    ax.set_xlabel("Capacitância do filtro (% da original; 0% = sem filtro)")
    ax.set_ylabel("Custo por ano (R$ milhões)"); ax.legend(frameon=False); _virgula(ax, x=False)
    return _salvar(fig, "fig16_decisao_sol_fraco")


TODAS_PROJETO = (fig12_detectores, fig13_filtro, fig14_envelhecimento, fig15_cenarios, fig16_decisao)


def tabelas_projeto(res) -> dict:
    p = res["projeto"]
    t = {}
    linhas = []
    for l in p["goertzel"]["comparacao_ruido"]:
        linhas.append([f"{n(l['ruido_pu'] * 100, 1)}%"] + [n(l["f1"][k], 3) for k in ("goertzel", "svm", "floresta", "limiar")])
    t["tab16_detectores_ruido"] = (["Ruído do sensor", "Goertzel", "SVM", "Floresta", "Regra por limiar"], linhas)
    e0, e5 = p["filtro"]["erro_estimativa_instalacao_nova"], p["filtro"]["erro_estimativa_5_anos"]
    t["tab17_estimativa_capacitancia"] = (
        ["Capacitância real (%)", "Erro em 95% dos casos, instalação nova (p.p.)", "Erro em 95% dos casos, 5 anos (p.p.)"],
        [[n(c * 100, 0), n(a * 100, 2), n(b * 100, 2)] for c, a, b in zip(e0["c_real"], e0["erro_p95_abs"], e5["erro_p95_abs"])])
    linhas = []
    for l in p["decisao_sol_fraco"]["linhas"]:
        linhas.append([n(l["c_rel"] * 100, 0), ROT_POL[l["politica"]], n(l["h2_perdido_kg_dia"], 1), n(l["vida_stack_anos"], 1),
                       n(l["custo_total_ano_brl"] / 1e3, 0), "sim" if l["melhor"] else ""])
    t["tab18_decisao_sol_fraco"] = (["Capacitância (%)", "Política", "H₂ perdido (kg/dia)", "Vida do eletrolisador (anos)",
                                     "Custo (R$ mil/ano)", "Menor custo"], linhas)
    linhas = []
    for tt, d in p["envelhecimento"].items():
        for c, r in d.items():
            linhas.append([n(float(tt), 0), ROT_CEN[c], n(r["vida_stack_anos"], 2), str(r["trocas_filtro"]),
                           n(r["t_aviso_anos"], 1), n(r["t_ripple_perigoso_anos"], 1), n(r["prejuizo_ano_vs_modulo_brl"] / 1e3, 1)])
    t["tab19_cenarios_envelhecimento"] = (["5% de perda em (anos)", "Cenário", "Vida (anos)", "Trocas do filtro", "Aviso (anos)",
                                           "Ripple perigoso (anos)", "Prejuízo contra o módulo (R$ mil/ano)"], linhas)
    linhas = []
    for k, d in p["prejuizo_evitado"].items():
        linhas.append([n(float(k), 1), n(d["economia_capital_ano_brl"] / 1e3, 1), n(d["liquido_ano_brl"][0] / 1e3, 1), n(d["liquido_ano_brl"][1] / 1e3, 1),
                       n(d["valor_do_aviso_ano_brl"] / 1e3, 1)])
    t["tab20_prejuizo_evitado"] = (["Expoente k", "Economia de capital (R$ mil/ano)", "Líquido, pior preço (R$ mil/ano)",
                                    "Líquido, melhor preço (R$ mil/ano)", "Valor do aviso (R$ mil/ano)"], linhas)
    TAB.mkdir(parents=True, exist_ok=True)
    for nome, (cab, lin_) in t.items():
        (TAB / f"{nome}.md").write_text(_md(cab, lin_), encoding="utf-8")
        (TAB / f"{nome}.csv").write_text(_csv(cab, lin_), encoding="utf-8-sig")
    return t
