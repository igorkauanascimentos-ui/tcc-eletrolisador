"""Construção dos dados e experimentos de validação honesta do classificador.

Experimentos:
- padrao: divisão estratificada 70/15/15 (o teste fácil, como na versão 0);
- faixa_nao_vista: treina deixando de fora uma faixa inteira de potência e testa nela;
- ruido_alto: modelos do experimento padrão testados com sensor de 1% de ruído;
- misto: revocação só nas janelas da classe mista, em cada condição.
O placar principal é a vantagem sobre a regra por limiar em cada condição.
"""
import json
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

from . import config as C
from . import classificador as clf
from . import features as feat
from .medicao import Cadeia, medir, variar
from .sinais import gerar_janela

RAIZ = Path(__file__).resolve().parent.parent
CACHE = RAIZ / "resultados" / "cache"


def gerar_conjunto(n_por_classe: int, semente: int, cadeia: Cadeia, guardar_sinais: bool = False):
    """Gera janelas, aplica a cadeia de medição e extrai as 9 características."""
    rng = np.random.default_rng(semente)
    rng_med = np.random.default_rng(semente + 1)
    n_tot = 5 * n_por_classe
    X = np.empty((n_tot, len(feat.NOMES)))
    cls = np.empty(n_tot, int)
    p = np.empty(n_tot)
    amp10 = np.empty(n_tot)
    amp = np.empty(n_tot)
    noc = np.empty(n_tot, bool)
    sinais = np.empty((n_tot, int(round(C.JANELA_S * C.FS_HZ))), np.float32) if guardar_sinais else None
    k = 0
    for classe in range(5):
        for _ in range(n_por_classe):
            pk = rng.uniform(C.P_MIN_OPERACAO_PU, 1.0)
            x, m = gerar_janela(classe, pk, rng)
            if guardar_sinais:
                sinais[k] = x
            y, fs = medir(x, C.FS_HZ, cadeia, rng_med)
            X[k] = feat.extrair(y, fs)
            cls[k], p[k], amp10[k], amp[k], noc[k] = classe, pk, m.amp10k_pp, m.amp_pp, m.nocivo
            k += 1
    return {"X": X, "classe": cls, "p": p, "amp10k": amp10, "amp": amp, "nocivo": noc, "sinais": sinais}


def features_de_sinais(sinais, cadeia: Cadeia, semente: int):
    rng = np.random.default_rng(semente)
    out = []
    for s in sinais:
        y, fs = medir(s, C.FS_HZ, cadeia, rng)
        out.append(feat.extrair(y, fs))
    return np.vstack(out)


def _avaliar_tres(modelos, regra, X, classe, nocivo, mascara=None):
    """Métricas binárias dos 3 classificadores em um conjunto (opcionalmente restrito por máscara)."""
    if mascara is not None:
        X, classe, nocivo = X[mascara], classe[mascara], nocivo[mascara]
    pred = {
        "svm": clf.prever_nocivo(modelos["svm"], X),
        "floresta": clf.prever_nocivo(modelos["floresta"], X),
        "limiar": regra.predict_nocivo(X),
    }
    out = {k: clf.metricas_binarias(nocivo, v) for k, v in pred.items()}
    out["acuracia_5_classes"] = {
        "svm": float(np.mean(modelos["svm"].predict(X) == classe)),
        "floresta": float(np.mean(modelos["floresta"].predict(X) == classe)),
    }
    mist = classe == 4
    if mist.any():
        out["misto_revocacao"] = {k: float(np.mean(v[mist & nocivo]) if (mist & nocivo).any() else float("nan"))
                                  for k, v in pred.items()}
    out["vantagem_f1_sobre_limiar"] = {k: out[k]["f1"] - out["limiar"]["f1"] for k in ("svm", "floresta")}
    out["vantagem_revocacao_sobre_limiar"] = {k: out[k]["revocacao"] - out["limiar"]["revocacao"]
                                              for k in ("svm", "floresta")}
    return out


def treinar_todos(X, classe, nocivo, semente, grupos=None):
    return ({"svm": clf.treinar_svm(X, classe, semente, grupos),
             "floresta": clf.treinar_floresta(X, classe, semente)},
            clf.Regra().fit(X, nocivo))


def _grupos_de_faixa(p):
    """Índice da faixa de potência de cada janela (para a validação cruzada agrupada)."""
    return np.digitize(p, np.array(C.FAIXAS_POTENCIA)[1:-1])


def _hiperparametros(modelo):
    s = modelo.named_steps["svc"]
    return {"C": float(s.C), "gamma": float(s.gamma)}


def experimento_padrao(d, semente):
    idx = np.arange(len(d["classe"]))
    tr, resto = train_test_split(idx, train_size=C.FRACAO_TREINO, stratify=d["classe"], random_state=semente)
    va, te = train_test_split(resto, test_size=0.5, stratify=d["classe"][resto], random_state=semente)
    modelos, regra = treinar_todos(d["X"][tr], d["classe"][tr], d["nocivo"][tr], semente)
    res = {"treino": int(len(tr)), "validacao": int(len(va)), "teste": int(len(te)),
           "limite_regra": regra.limite,
           "validacao_metricas": _avaliar_tres(modelos, regra, d["X"][va], d["classe"][va], d["nocivo"][va]),
           "teste_metricas": _avaliar_tres(modelos, regra, d["X"][te], d["classe"][te], d["nocivo"][te])}
    from sklearn.metrics import confusion_matrix
    res["matriz_confusao"] = {
        "svm": confusion_matrix(d["classe"][te], modelos["svm"].predict(d["X"][te]), labels=range(5)).tolist(),
        "floresta": confusion_matrix(d["classe"][te], modelos["floresta"].predict(d["X"][te]),
                                     labels=range(5)).tolist(),
    }
    return res, modelos, regra, te


def experimento_faixas(d, semente, cv_agrupado: bool = True):
    """Deixa de fora cada faixa de potência. cv_agrupado: escolhe C e gamma por validação cruzada
    agrupada por faixa (método adotado); False usa a validação cruzada comum (para comparação)."""
    faixas = C.FAIXAS_POTENCIA
    n = len(d["classe"])
    prev = {k: np.zeros(n, bool) for k in ("svm", "floresta", "limiar")}
    tipo_ok = {k: np.zeros(n, bool) for k in ("svm", "floresta")}
    por_faixa = []
    for b in range(len(faixas) - 1):
        lo, hi = faixas[b], faixas[b + 1]
        teste = (d["p"] >= lo) & ((d["p"] < hi) if b < len(faixas) - 2 else (d["p"] <= hi))
        treino = ~teste
        grupos = _grupos_de_faixa(d["p"][treino]) if cv_agrupado else None
        modelos, regra = treinar_todos(d["X"][treino], d["classe"][treino], d["nocivo"][treino], semente + b, grupos)
        r = _avaliar_tres(modelos, regra, d["X"][teste], d["classe"][teste], d["nocivo"][teste])
        r["faixa"] = [lo, hi]
        r["hiperparametros_svm"] = _hiperparametros(modelos["svm"])
        por_faixa.append(r)
        Xt = d["X"][teste]
        prev["svm"][teste] = clf.prever_nocivo(modelos["svm"], Xt)
        prev["floresta"][teste] = clf.prever_nocivo(modelos["floresta"], Xt)
        prev["limiar"][teste] = regra.predict_nocivo(Xt)
        for k in ("svm", "floresta"):
            tipo_ok[k][teste] = np.isin(modelos[k].predict(Xt), clf.NOCIVAS)
    # agregado: previsões de cada janela feitas por um modelo que não viu a faixa dela
    agregado = {k: clf.metricas_binarias(d["nocivo"], v) for k, v in prev.items()}
    agregado["vantagem_f1_sobre_limiar"] = {k: agregado[k]["f1"] - agregado["limiar"]["f1"]
                                            for k in ("svm", "floresta")}
    agregado["vantagem_revocacao_sobre_limiar"] = {k: agregado[k]["revocacao"] - agregado["limiar"]["revocacao"]
                                                   for k in ("svm", "floresta")}
    mist = (d["classe"] == 4) & d["nocivo"]
    agregado["misto_revocacao"] = {k: float(np.mean(v[mist])) for k, v in prev.items()}
    # probabilidade de o tipo nocivo (classe 1) ser reconhecido, por faixa, em faixa não vista
    g = _grupos_de_faixa(d["p"])
    tipo_por_faixa = {k: [float(np.mean(tipo_ok[k][(g == b) & (d["classe"] == 1)])) for b in range(len(faixas) - 1)]
                      for k in tipo_ok}
    return {"por_faixa": por_faixa, "agregado": agregado, "tipo_ok_por_faixa": tipo_por_faixa}, prev


def probabilidades_de_decisao(d, prev_svm):
    """P(prevê nocivo | nocivo) e P(prevê nocivo | tipo 1 não nocivo), por faixa, com previsões de faixa não vista."""
    faixas = C.FAIXAS_POTENCIA
    out = []
    for b in range(len(faixas) - 1):
        lo, hi = faixas[b], faixas[b + 1]
        f = (d["p"] >= lo) & ((d["p"] < hi) if b < len(faixas) - 2 else (d["p"] <= hi))
        pos = f & d["nocivo"] & (d["classe"] == 1)
        neg = f & ~d["nocivo"] & (d["classe"] == 1)
        out.append({"faixa": [lo, hi],
                    "p_deteccao": float(np.mean(prev_svm[pos])) if pos.any() else 1.0,
                    "p_alarme_falso": float(np.mean(prev_svm[neg])) if neg.any() else 0.0})
    return out


def experimento_condicoes(modelos, regra, d_teste, cadeia_base: Cadeia, semente):
    """Condições difíceis sobre o conjunto bruto de teste: ruído alto e cada efeito da cadeia de medição."""
    sinais, cls, noc = d_teste["sinais"], d_teste["classe"], d_teste["nocivo"]
    def rodar(cadeia, rot):
        X = features_de_sinais(sinais, cadeia, semente)
        r = _avaliar_tres(modelos, regra, X, cls, noc)
        r["rotulo"] = rot
        return r
    saida = {"referencia": rodar(cadeia_base, "referência")}
    saida["ruido_alto"] = rodar(variar(cadeia_base, ruido_pu=C.RUIDO_DIFICIL_PU), "ruído de 1%")
    efeitos = {
        "ruido_pu": [0.0, 0.001, 0.002, 0.005, 0.01, 0.02],
        "banda_hz": [25e3, 50e3, 100e3, 200e3, float("inf")],
        "ganho_erro": [-0.05, -0.02, 0.0, 0.02, 0.05],
        "bits": [8, 10, 12, 14, 16],
        "fs_hz": [50e3, 100e3, 200e3],
    }
    for nome, valores in efeitos.items():
        saida[nome] = [dict(rodar(variar(cadeia_base, **{nome: v}), f"{nome}={v}"), valor=v) for v in valores]
    return saida


def rodar_tudo(semente: int = C.SEMENTE_GLOBAL, n_por_classe: int = C.N_POR_CLASSE,
               n_teste: int = C.N_TESTE_MEDICAO_POR_CLASSE, usar_cache: bool = True):
    CACHE.mkdir(parents=True, exist_ok=True)
    arq = CACHE / f"classificador_{semente}_{n_por_classe}_{n_teste}.json"
    if usar_cache and arq.exists():
        return json.loads(arq.read_text(encoding="utf-8"))
    cadeia = Cadeia()
    d = gerar_conjunto(n_por_classe, semente, cadeia)
    padrao, modelos, regra, _ = experimento_padrao(d, semente)
    faixas, prev = experimento_faixas(d, semente, cv_agrupado=True)
    faixas_cv_comum, _ = experimento_faixas(d, semente, cv_agrupado=False)
    probs = probabilidades_de_decisao(d, prev["svm"])
    # erro da amplitude estimada (parte de alta frequência) em relação à amplitude verdadeira de 10 kHz
    sel = (d["classe"] == 1) & (d["amp10k"] > 0.04)
    razao = clf.amp_alta_freq_estimada(d["X"][sel]) / d["amp10k"][sel]
    decisao = {"vies_rel": float(np.mean(razao) - 1.0), "dp_rel": float(np.std(razao)), "n": int(sel.sum()),
               "tipo_ok_por_faixa": faixas["tipo_ok_por_faixa"]["svm"],
               "tipo_ok_por_faixa_floresta": faixas["tipo_ok_por_faixa"]["floresta"]}
    d_teste = gerar_conjunto(n_teste, semente + 1000, cadeia, guardar_sinais=True)
    cond = experimento_condicoes(modelos, regra, d_teste, cadeia, semente + 2000)
    saida = {"semente": semente, "n_por_classe": n_por_classe, "n_teste_por_classe": n_teste,
             "padrao": padrao, "faixa_nao_vista": faixas, "faixa_nao_vista_cv_comum": faixas_cv_comum,
             "probabilidades_decisao": probs, "modelo_decisao": decisao,
             "condicoes": cond, "limite_regra_amp_pp": regra.limite}
    arq.write_text(json.dumps(saida, indent=1, ensure_ascii=False), encoding="utf-8")
    return saida
