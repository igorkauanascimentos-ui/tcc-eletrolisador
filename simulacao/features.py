"""As 9 características de cada janela."""
import numpy as np

NOMES = ("amp_rel_pp", "rms_ca_pu", "f_dominante_hz", "centroide_hz", "h3_h1",
         "fator_crista", "energia_abaixo_500", "energia_500_a_5k", "energia_acima_5k")

_BIN_MIN = 2   # ignora a parte contínua e a deriva lenta (bins abaixo de 2/T)


def extrair(x: np.ndarray, fs: float) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    media = x.mean()
    ca = x - media
    rms = float(np.sqrt(np.mean(ca ** 2)))
    amp = float((x.max() - x.min()) / media) if media > 0 else 0.0
    crista = float(np.max(np.abs(ca)) / rms) if rms > 0 else 0.0
    w = np.hanning(len(x))
    esp = np.abs(np.fft.rfft(ca * w))
    f = np.fft.rfftfreq(len(x), 1.0 / fs)
    pot = esp ** 2
    pot[:_BIN_MIN] = 0.0
    soma = pot.sum()
    if soma <= 0:
        return np.array([amp, rms, 0.0, 0.0, 0.0, crista, 1.0, 0.0, 0.0])
    k = int(np.argmax(pot))
    f_dom = float(f[k])
    centroide = float((f * pot).sum() / soma)
    k3 = 3 * k
    if k3 + 2 < len(esp):
        a3 = esp[max(k3 - 2, 0):k3 + 3].max()
        h3 = float(a3 / esp[k]) if esp[k] > 0 else 0.0
    else:
        h3 = 0.0
    b1 = pot[f < 500].sum() / soma
    b2 = pot[(f >= 500) & (f < 5000)].sum() / soma
    b3 = pot[f >= 5000].sum() / soma
    return np.array([amp, rms, f_dom, centroide, h3, crista, b1, b2, b3])


def matriz(sinais, fs: float) -> np.ndarray:
    return np.vstack([extrair(s, fs) for s in sinais])
