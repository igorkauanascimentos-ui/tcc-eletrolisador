"""Entrada de sinais reais: lê um CSV de corrente medida e roda o classificador.

Formato do CSV: cabeçalho com uma coluna "corrente" (em ampères ou pu) e, opcionalmente,
"tempo_s". Se não houver coluna de tempo, informe a taxa de amostragem em fs_hz.
A corrente é normalizada pela média de cada janela (como nos sinais simulados). Nada disto foi
testado com dados reais: ainda não existem medições de um eletrolisador.
"""
from pathlib import Path

import numpy as np
import pandas as pd

from . import classificador as clf
from . import config as C
from . import features as feat


def ler_csv(caminho, fs_hz: float = None):
    df = pd.read_csv(caminho)
    if "corrente" not in df.columns:
        raise ValueError("o CSV precisa de uma coluna 'corrente'")
    if "tempo_s" in df.columns and len(df) > 1:
        fs = 1.0 / float(np.median(np.diff(df["tempo_s"].to_numpy())))
    elif fs_hz is not None:
        fs = float(fs_hz)
    else:
        raise ValueError("informe fs_hz ou inclua a coluna 'tempo_s'")
    return df["corrente"].to_numpy(dtype=float), fs


def janelas(x: np.ndarray, fs: float, janela_s: float = C.JANELA_S):
    n = int(round(janela_s * fs))
    k = len(x) // n
    return [x[i * n:(i + 1) * n] for i in range(k)]


def classificar(caminho, modelo, fs_hz: float = None):
    """Retorna uma tabela com as características e a decisão de cada janela do arquivo."""
    x, fs = ler_csv(caminho, fs_hz)
    linhas = []
    for i, w in enumerate(janelas(x, fs)):
        media = w.mean()
        if media <= 0:
            continue
        f = feat.extrair(w / media, fs)
        linhas.append((i, *f))
    X = np.array([l[1:] for l in linhas])
    tipo = modelo.predict(X)
    nocivo = clf.prever_nocivo(modelo, X)
    saida = pd.DataFrame(X, columns=feat.NOMES)
    saida.insert(0, "janela", [l[0] for l in linhas])
    saida["tipo_previsto"] = tipo
    saida["nocivo"] = nocivo
    return saida
