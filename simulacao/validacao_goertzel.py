"""Teste do detector de Goertzel nas mesmas condições difíceis dos classificadores.

Mesmo conjunto de teste (janelas brutas), mesmo rótulo de nocivo e mesma cadeia de medição.
Como o Goertzel não treina, "faixa de potência não vista" vale para todas as faixas: ele é avaliado
em cada faixa e no agregado.
"""
import json

import numpy as np

from . import config as C
from . import classificador as clf
from . import goertzel as gz
from . import validacao as va
from .medicao import Cadeia, medir, variar


def _decidir_lote(sinais, cadeia, semente, banco=True, bloco=500):
    rng = np.random.default_rng(semente)
    pred, pps = [], []
    for i in range(0, len(sinais), bloco):
        ys = []
        for s in sinais[i:i + bloco]:
            y, fs = medir(s, C.FS_HZ, cadeia, rng)
            ys.append(y)
        d, pp = gz.decidir_nocivo(np.vstack(ys), fs, banco=banco)
        pred.append(d)
        pps.append(pp)
    return np.concatenate(pred), np.concatenate(pps)


def rodar(semente: int = C.SEMENTE_GLOBAL, n_teste: int = C.N_TESTE_MEDICAO_POR_CLASSE, usar_cache=True):
    va.CACHE.mkdir(parents=True, exist_ok=True)
    arq = va.CACHE / f"goertzel_{semente}_{n_teste}.json"
    if usar_cache and arq.exists():
        return json.loads(arq.read_text(encoding="utf-8"))
    base = Cadeia()
    d = va.gerar_conjunto(n_teste, semente + 1000, base, guardar_sinais=True)
    sinais, noc, cls, p = d["sinais"], d["nocivo"], d["classe"], d["p"]
    out = {"n": int(len(noc)), "n_nocivas": int(noc.sum()), "ruido": [], "por_faixa": {}}
    for r in (0.0, 0.002, 0.005, 0.01, 0.02):
        pred, _ = _decidir_lote(sinais, variar(base, ruido_pu=r), semente + 3000)
        out["ruido"].append(dict(clf.metricas_binarias(noc, pred), ruido_pu=r))
    pred, pp = _decidir_lote(sinais, base, semente + 3000)
    faixas = np.array(C.FAIXAS_POTENCIA)
    for b in range(len(faixas) - 1):
        f = (p >= faixas[b]) & ((p < faixas[b + 1]) if b < len(faixas) - 2 else (p <= faixas[b + 1]))
        out["por_faixa"][f"{faixas[b]:.1f}-{faixas[b + 1]:.1f}"] = clf.metricas_binarias(noc[f], pred[f])
    out["misto_revocacao"] = float(np.mean(pred[(cls == 4) & noc]))
    pred1, _ = _decidir_lote(sinais, base, semente + 3000, banco=False)
    out["um_bin"] = clf.metricas_binarias(noc, pred1)
    sel = (cls == 1) & (d["amp10k"] > 0.04)
    razao = pp[sel] / d["amp10k"][sel]
    out["erro_relativo_pp"] = {"media": float(np.mean(razao) - 1.0), "desvio": float(np.std(razao))}
    arq.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


def comparar(semente: int = C.SEMENTE_GLOBAL):
    """Linhas com F1 e revocação de SVM, floresta, regra e Goertzel por nível de ruído."""
    ia = va.rodar_tudo(semente)
    g = {round(x["ruido_pu"], 6): x for x in rodar(semente)["ruido"]}
    linhas = []
    for item in ia["condicoes"]["ruido_pu"]:
        gg = g.get(round(item["valor"], 6))
        if gg is None:
            continue
        linhas.append({
            "ruido_pu": item["valor"],
            "f1": {"svm": item["svm"]["f1"], "floresta": item["floresta"]["f1"],
                   "limiar": item["limiar"]["f1"], "goertzel": gg["f1"]},
            "revocacao": {"svm": item["svm"]["revocacao"], "floresta": item["floresta"]["revocacao"],
                          "limiar": item["limiar"]["revocacao"], "goertzel": gg["revocacao"]},
        })
    return linhas
