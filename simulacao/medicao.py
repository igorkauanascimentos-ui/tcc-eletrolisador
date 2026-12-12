"""Cadeia de medição: sensor de corrente (banda, ruído, erro de ganho) e ADC (bits, taxa)."""
from dataclasses import dataclass, replace

import numpy as np

from . import config as C


@dataclass(frozen=True)
class Cadeia:
    banda_hz: float = C.SENSOR_BANDA_HZ
    ruido_pu: float = C.SENSOR_RUIDO_PU
    ganho_erro: float = C.SENSOR_ERRO_GANHO
    bits: int = C.ADC_BITS
    faixa_pu: float = C.ADC_FAIXA_PU
    fs_hz: float = C.FS_HZ            # taxa de amostragem do ADC
    ideal: bool = False


IDEAL = Cadeia(banda_hz=float("inf"), ruido_pu=0.0, ganho_erro=0.0, bits=0, ideal=True)


def medir(x: np.ndarray, fs_in: float, cadeia: Cadeia, rng: np.random.Generator):
    """Aplica a cadeia a um sinal gerado em fs_in. Retorna (sinal medido, fs de saída)."""
    x = np.asarray(x, dtype=np.float64)
    if np.isfinite(cadeia.banda_hz):
        espectro = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1.0 / fs_in)
        x = np.fft.irfft(espectro / (1 + 1j * f / cadeia.banda_hz), n=len(x))
    x = x * (1.0 + cadeia.ganho_erro)
    if cadeia.ruido_pu > 0:
        x = x + rng.normal(0.0, cadeia.ruido_pu, size=x.shape)
    fs_out = fs_in
    if cadeia.fs_hz < fs_in:
        passo = int(round(fs_in / cadeia.fs_hz))
        x = x[::passo]
        fs_out = fs_in / passo
    if not cadeia.ideal and cadeia.bits > 0:
        lsb = cadeia.faixa_pu / (2 ** cadeia.bits)
        x = np.round(np.clip(x, 0.0, cadeia.faixa_pu - lsb) / lsb) * lsb
    return x, fs_out


def variar(cadeia: Cadeia, **kw) -> Cadeia:
    return replace(cadeia, **kw)
