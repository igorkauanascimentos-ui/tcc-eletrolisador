import numpy as np
import pandas as pd
import pytest

from simulacao import config as C
from simulacao import dados_externos as de
from simulacao import validacao as va
from simulacao.medicao import Cadeia
from simulacao import classificador as clf


def test_csv_sintetico_passa_por_todo_o_caminho(tmp_path):
    d = va.gerar_conjunto(40, 9, Cadeia())
    modelo = clf.treinar_floresta(d["X"], d["classe"], 1)
    fs = C.FS_HZ
    t = np.arange(int(0.2 * fs)) / fs
    # 4 janelas: 2 sem ripple e 2 com triangular de 10 kHz de 15% pp, em ampères (média de 3 kA)
    from scipy.signal import sawtooth
    i = 3000.0 * (1 + 0.075 * sawtooth(2 * np.pi * 10e3 * t, 0.5) * (t >= 0.1))
    df = pd.DataFrame({"tempo_s": t, "corrente": i})
    caminho = tmp_path / "medida.csv"
    df.to_csv(caminho, index=False)
    saida = de.classificar(caminho, modelo)
    assert len(saida) == 4
    assert saida["nocivo"].tolist() == [False, False, True, True]


def test_csv_sem_tempo_exige_fs(tmp_path):
    p = tmp_path / "x.csv"
    pd.DataFrame({"corrente": np.ones(100)}).to_csv(p, index=False)
    with pytest.raises(ValueError):
        de.ler_csv(p)
    x, fs = de.ler_csv(p, fs_hz=1000.0)
    assert fs == 1000.0 and len(x) == 100
