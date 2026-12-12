"""Etapa 1: detector clássico de Goertzel."""
import numpy as np
from scipy.signal import sawtooth

from simulacao import goertzel as gz


def _tri(n, fs, f, pp, fase=0.3):
    t = np.arange(n) / fs
    return 1.0 + 0.5 * pp * sawtooth(2 * np.pi * f * t + fase, 0.5)


def test_goertzel_igual_a_fft():
    rng = np.random.default_rng(1)
    x = rng.normal(size=2000)
    ks = np.array([3, 17, 120])
    esperado = np.abs(np.fft.fft(x)[ks]) ** 2
    assert np.allclose(gz.potencias(x, ks)[0], esperado, rtol=1e-9)


def test_amplitude_de_um_tom_fora_do_bin():
    n, fs = 10000, 200e3
    t = np.arange(n) / fs
    for f in (9900.0, 10000.0, 10137.0):
        x = 1.0 + 0.02 * np.sin(2 * np.pi * f * t + 0.7)
        a, m = gz.amplitude_10k(x, fs)
        assert abs(a[0] - 0.02) / 0.02 < 0.02
        assert abs(m[0] - 1.0) < 1e-5


def test_triangular_de_10pp_fica_no_limite():
    a, m = gz.amplitude_10k(_tri(10000, 200e3, 10e3, 0.10))
    assert abs(gz.pp_equivalente(a, m)[0] - 0.10) / 0.10 < 0.01


def test_rejeita_1k_300hz_e_aceita_misto():
    n, fs = 10000, 200e3
    t = np.arange(n) / fs
    assert not gz.decidir_nocivo(_tri(n, fs, 1000.0, 0.30))[0][0]
    assert not gz.decidir_nocivo(1.0 + 0.15 * np.sin(2 * np.pi * 300 * t))[0][0]
    misto = _tri(n, fs, 10e3, 0.12) + 0.1 * np.sin(2 * np.pi * 120 * t)
    assert gz.decidir_nocivo(misto)[0][0]


def test_um_bin_perde_o_tom_deslocado():
    x = _tri(10000, 200e3, 10.18e3, 0.12)
    assert gz.decidir_nocivo(x, banco=True)[0][0]
    assert not gz.decidir_nocivo(x, banco=False)[0][0]


def test_banco_robusto_ao_ruido_de_2_por_cento():
    rng = np.random.default_rng(2)
    n = 10000
    quase = _tri(n, 200e3, 10e3, 0.09) + rng.normal(0, 0.02, n)
    nocivo = _tri(n, 200e3, 10e3, 0.12) + rng.normal(0, 0.02, n)
    assert not gz.decidir_nocivo(quase)[0][0]
    assert gz.decidir_nocivo(nocivo)[0][0]


def test_dft_por_matriz_igual_a_recursao():
    rng = np.random.default_rng(3)
    x = _tri(10000, 200e3, 10.07e3, 0.12) + rng.normal(0, 0.01, 10000)
    a1, m1 = gz.amplitude_10k(x, recursao=True)
    a2, m2 = gz.amplitude_10k(x, recursao=False)
    assert abs(a1[0] - a2[0]) / a1[0] < 1e-9
