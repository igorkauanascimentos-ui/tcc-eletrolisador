"""Prova que o firmware (C++) decide igual à lógica em Python.

Gera uma sequência de janelas de corrente (filtro saudável, sol fraco, filtro envelhecendo), roda a
lógica em Python e o firmware compilado (logica_modulo.h) e compara janela a janela.
Os tempos são encurtados (horas viram segundos) só para o teste caber em poucos segundos.

Uso: python -m simulacao.verificar_firmware
"""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.signal import sawtooth

from . import config as C
from . import filtro as fl
from . import goertzel as gz
from . import logica_modulo as lm

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "firmware" / "teste" / "teste_equivalencia.cpp"
N = int(round(C.JANELA_S * C.FS_HZ))
LSB_POR_PU = 32768.0                     # 1 pu = 32768 contagens (ADC de 16 bits, faixa de 0 a 2 pu)

PARAMETROS_TESTE = dict(dt_s=C.JANELA_S, tau_s=3.0, rearme_s=2.0, confirmacoes=3, politica=lm.ESPERA)


def _tri(pp, rng, f=C.F_CHAVEAMENTO_HZ, ruido=0.002):
    t = np.arange(N) / C.FS_HZ
    x = 1.0 + 0.5 * pp * sawtooth(2 * np.pi * f * (1 + rng.uniform(-0.01, 0.01)) * t + rng.uniform(0, 6.28), 0.5)
    return x + rng.normal(0, ruido, N)


def _contagens(x):
    return np.clip(np.round(x * LSB_POR_PU), 0, 65535).astype(np.uint16)


def roteiro():
    """Lista de (ripple antes do filtro em pp, capacitância relativa real) por janela.

    A: dia normal; B: sol fraco com filtro novo; C: o filtro falha (c = 0,3); D: envelhecimento lento.
    """
    r = [(0.06, 1.0)] * 150 + [(0.30, 1.0)] * 60 + [(0.25, 0.3)] * 300
    r += [(0.06, float(c)) for c in np.linspace(1.0, 0.85, 500)]
    return r


def _tri_ou_zero(pp, ligado, rng):
    if not ligado:
        return np.zeros(N, np.uint16)
    return _contagens(_tri(pp, rng))


def montar_entrada(jan, par: dict) -> bytes:
    """Arquivo binário lido pelo programa C++. Janelas em modo espera (stack desligado) já vêm zeradas."""
    cab = struct.pack("<iif", len(jan), N, C.FS_HZ)
    cab += struct.pack("<12f", par["dt_s"], par["tau_s"], par["rearme_s"], C.LIMITE_DANO_PP, C.LIMITE_DESLIGAR_PP,
                       C.RIPPLE_MIN_ATENUACAO_PP, C.C_AVISO_FRACAO, C.C_TROCA_FRACAO, C.C_HISTERESE_FRACAO,
                       par["razao_cal"], float(par["politica"]), float(par["confirmacoes"]))
    corpo = b"".join(a.tobytes() + d.tobytes() for a, d in jan)
    return cab + corpo


def _compilar(destino: Path) -> Path:
    exe = destino / ("teste_firmware.exe" if sys.platform.startswith("win") else "teste_firmware")
    cmd = [sys.executable, "-m", "ziglang", "c++", "-O2", "-std=c++17", str(FONTE), "-o", str(exe)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return exe


def executar(semente: int = C.SEMENTE_GLOBAL, verboso: bool = False) -> dict:
    ganho = 1.01                                         # os dois sensores não têm o mesmo ganho
    razao_cal = float(fl.razao(1.0)) * ganho
    par = dict(PARAMETROS_TESTE, razao_cal=razao_cal)
    lp = lm.Parametros(dt_s=par["dt_s"], tau_s=par["tau_s"], rearme_s=par["rearme_s"], confirmacoes=par["confirmacoes"],
                       politica=par["politica"], razao_cal=razao_cal)
    rng = np.random.default_rng(semente)
    # 1) monta as janelas com realimentação: se o comando é espera, o stack está desligado e os sensores leem zero
    logica = lm.LogicaModulo(lp)
    janelas = []
    for pp, c in roteiro():
        ligado = logica.cmd != lm.ESPERA
        if ligado:
            a = _contagens(_tri(pp, rng))
            d = _contagens(_tri(pp * float(fl.razao(c)) * ganho, rng))
        else:
            a = d = np.zeros(N, np.uint16)
        janelas.append((a, d))
        am, mm = gz.amplitude_10k(a.astype(float))
        ad, md = gz.amplitude_10k(d.astype(float))
        logica.processar_medidas(float(am[0]), float(mm[0]), float(ad[0]), float(md[0]))
    # 2) Python de novo, em lote, com as janelas finais
    logica = lm.LogicaModulo(lp)
    A = np.vstack([a.astype(float) for a, _ in janelas])
    D = np.vstack([d.astype(float) for _, d in janelas])
    aa, ma = gz.amplitude_10k(A)
    ad_, md_ = gz.amplitude_10k(D)
    saidas_py = [logica.processar_medidas(float(aa[k]), float(ma[k]), float(ad_[k]), float(md_[k]))
                 for k in range(len(janelas))]
    # 3) firmware C++
    # ignore_cleanup_errors: no Windows o executável pode continuar aberto por um instante ao apagar a pasta
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        exe = _compilar(tmp)
        (tmp / "entrada.bin").write_bytes(montar_entrada(janelas, par))
        r = subprocess.run([str(exe), str(tmp / "entrada.bin")], check=True, capture_output=True, text=True)
    linhas = [l.split() for l in r.stdout.strip().splitlines()]
    cpp = np.array([[float(v) for v in l] for l in linhas])
    py = np.array([[float(s["ripple_nocivo"]), s["cmd"], s["filtro"], s["pp_antes"], s["pp_depois"], s["c_est"],
                    s["razao"]] for s in saidas_py])
    estados_iguais = bool(np.all(py[:, :3] == cpp[:, :3]))
    return {
        "janelas": int(len(janelas)),
        "estados_iguais": estados_iguais,
        "janelas_diferentes": int(np.sum(np.any(py[:, :3] != cpp[:, :3], axis=1))),
        "erro_rel_max_pp": float(np.max(np.abs(py[:, 3:5] - cpp[:, 3:5]) / np.maximum(np.abs(py[:, 3:5]), 1e-6))),
        "erro_max_capacitancia": float(np.max(np.abs(py[:, 5] - cpp[:, 5]))),
        "comandos_vistos": sorted({int(v) for v in py[:, 1]}),
        "estados_filtro_vistos": sorted({int(v) for v in py[:, 2]}),
        "py": py, "cpp": cpp,
    }


if __name__ == "__main__":
    res = executar()
    print(f"janelas: {res['janelas']}")
    print(f"decisões iguais em todas as janelas: {res['estados_iguais']} (diferentes: {res['janelas_diferentes']})")
    print(f"maior diferença do ripple medido: {res['erro_rel_max_pp'] * 100:.4f}%")
    print(f"maior diferença da capacitância estimada: {res['erro_max_capacitancia']:.6f}")
    print("comandos vistos (0 normal, 1 mínimo, 2 espera):", res["comandos_vistos"])
    print("estados do filtro vistos (0 ok, 1 aviso, 2 troca):", res["estados_filtro_vistos"])
