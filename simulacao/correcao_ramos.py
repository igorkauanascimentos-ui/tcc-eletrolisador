"""Correção de ripple por ramos multirressonantes (um ramo LC por frequência).

Pedido do Igor (12/12/2026): quando o ripple nocivo aparece numa frequência, o módulo manda ao CLP o sinal
para ligar o ramo daquela frequência, e desliga quando o ripple cai.

Escopo desta versão (decisão de 12/12, ver DECISOES.md):
- implementado: amplitude de cada frequência na janela de 50 ms, limite de dano, histerese e comando ao CLP;
- não modelado ainda: o efeito físico do ramo sobre o ripple e o transitório do chaveamento.
A janela de 50 ms a 200 kHz tem bins exatos de 20 Hz, então 120, 300, 1000 e 10000 Hz caem em bins inteiros.
"""
import numpy as np

from . import config as C
from . import goertzel as gz


def amplitude_em(x: np.ndarray, f_hz: float, fs: float = C.FS_HZ) -> float:
    """Amplitude senoidal de f_hz dentro da janela (bin da DFT, sem vazamento se f cair no bin)."""
    n = len(x)
    k = int(round(f_hz * n / fs))
    espectro = np.fft.rfft(x - np.mean(x))
    return float(2.0 * np.abs(espectro[k]) / n)


class CorrecaoRamos:
    """Um ramo por frequência de C.CORRECAO_RAMOS_HZ, com histerese em janelas."""

    def __init__(self):
        self.ligado = {f: False for f in C.CORRECAO_RAMOS_HZ}
        self._acima = {f: 0 for f in C.CORRECAO_RAMOS_HZ}
        self._abaixo = {f: 0 for f in C.CORRECAO_RAMOS_HZ}

    def passo(self, x: np.ndarray) -> dict:
        """Uma janela de corrente (pu, média 1,0). Devolve o pico a pico equivalente de cada ramo e o comando."""
        media = float(np.mean(x))
        amplitudes = {f: amplitude_em(x, f) for f in C.CORRECAO_RAMOS_HZ}
        return self.passo_amplitudes({f: float(gz.pp_equivalente(a, media)) for f, a in amplitudes.items()})

    def passo_amplitudes(self, pp: dict) -> dict:
        """Pico a pico equivalente por frequência (ex.: calculado no sensor). Mesma histerese do passo()."""
        comando = {}
        for f in C.CORRECAO_RAMOS_HZ:
            pp[f] = float(pp.get(f, 0.0))
            if pp[f] >= C.LIMITE_DANO_PP:
                self._acima[f] += 1
                self._abaixo[f] = 0
            else:
                self._abaixo[f] += 1
                self._acima[f] = 0
            antes = self.ligado[f]
            if not antes and self._acima[f] >= C.CORRECAO_JANELAS_LIGA:
                self.ligado[f] = True
            elif antes and self._abaixo[f] >= C.CORRECAO_JANELAS_DESLIGA:
                self.ligado[f] = False
            comando[f] = "ligar" if self.ligado[f] and not antes else "desligar" if antes and not self.ligado[f] else "manter"
        return {"pp": pp, "comando": comando, "ligado": dict(self.ligado)}


def mascara(ligados: dict) -> int:
    """Bits dos ramos ligados (bit i = i-ésima frequência de C.CORRECAO_RAMOS_HZ). É o que vai ao CLP."""
    return sum(1 << i for i, f in enumerate(C.CORRECAO_RAMOS_HZ) if ligados.get(f))


def atenuacao(f_hz: float, ligados: dict) -> float:
    """Fração do ripple em f_hz que continua indo ao eletrolisador, com os ramos ligados em paralelo com a carga.

    Cada ramo LC tem C escolhido para ressoar na sua frequência. Os ramos ligados formam um banco em paralelo;
    o divisor com a impedância do eletrolisador dá a fração que passa. Sem ramo ligado, a fração é 1.
    """
    w = 2 * np.pi * f_hz
    admit = 1.0 / C.CORRECAO_R_CARGA_OHM + 0j
    tem = False
    for f_r in C.CORRECAO_RAMOS_HZ:
        if not ligados.get(f_r):
            continue
        tem = True
        wr = 2 * np.pi * f_r
        c = 1.0 / (wr ** 2 * C.CORRECAO_L_H)
        z = C.CORRECAO_R_OHM + 1j * (w * C.CORRECAO_L_H - 1.0 / (w * c))
        admit = admit + 1.0 / z
    if not tem:
        return 1.0
    z_banco = 1.0 / (admit - 1.0 / C.CORRECAO_R_CARGA_OHM)
    return float(abs(z_banco / (z_banco + C.CORRECAO_R_CARGA_OHM)))


def ripple_depois(pp_antes: dict, ligados: dict) -> dict:
    """Pico a pico equivalente depois da correção, por frequência de ramo."""
    return {f: pp_antes[f] * atenuacao(f, ligados) for f in pp_antes}
