"""Prova que o firmware (C++) decide os ramos igual à lógica em Python (simulacao/correcao_ramos.py).

Gera janelas com triangular de 10 kHz e senoides de 120, 300 e 1000 Hz, em amplitudes que ligam e desligam
cada ramo, roda CorrecaoRamos em Python e o programa C++ (firmware/correcao_ramos.h) e compara janela a janela.

Uso: python -m simulacao.verificar_ramos
"""
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from scipy.signal import sawtooth

from . import config as C
from . import correcao_ramos as CR

RAIZ = Path(__file__).resolve().parent.parent
FONTE = RAIZ / "firmware" / "teste" / "teste_ramos.cpp"
N = int(round(C.JANELA_S * C.FS_HZ))
LSB_POR_PU = 32768.0


def _janela(rng, pp_por_freq: dict) -> np.ndarray:
    """Corrente em pu (média 1,0) com a componente de cada frequência e ruído, em contagens de 16 bits."""
    t = np.arange(N) / C.FS_HZ
    x = np.ones(N)
    for f, pp in pp_por_freq.items():
        if f == C.F_CHAVEAMENTO_HZ:
            x += 0.5 * pp * sawtooth(2 * np.pi * f * t + rng.uniform(0, 6.28), 0.5)
        else:
            x += 0.5 * pp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    x += rng.normal(0, 0.002, N)
    return np.clip(np.round(x * LSB_POR_PU), 0, 65535).astype(np.uint16)


def roteiro(rng):
    """Sequência de janelas: cada ramo liga com ripple alto e desliga quando o ripple cai."""
    f = C.CORRECAO_RAMOS_HZ
    jan = []
    jan += [{C.F_CHAVEAMENTO_HZ: 0.05}] * 4                      # tudo abaixo do limite
    jan += [{C.F_CHAVEAMENTO_HZ: 0.25}] * 5                      # 10 kHz liga
    jan += [{C.F_CHAVEAMENTO_HZ: 0.25, f[0]: 0.30}] * 5          # 120 Hz liga também
    jan += [{f[1]: 0.30}] * 4                                    # 300 Hz sozinho
    jan += [{f[2]: 0.02}] * 4                                    # 1000 Hz baixo
    jan += [{f[2]: 0.40, f[3]: 0.02}] * 6                        # 1000 Hz liga, 10 kHz cai
    return [_janela(rng, d) for d in jan]


def _compilar(destino: Path) -> Path:
    exe = destino / ("teste_ramos.exe" if sys.platform.startswith("win") else "teste_ramos")
    cmd = [sys.executable, "-m", "ziglang", "c++", "-O2", "-std=c++17", str(FONTE), "-o", str(exe)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    return exe


def executar(semente: int = C.SEMENTE_GLOBAL) -> dict:
    rng = np.random.default_rng(semente)
    janelas = roteiro(rng)
    ctrl = CR.CorrecaoRamos()
    py = []
    for w in janelas:
        r = ctrl.passo(w.astype(float))
        py.append([CR.mascara(r["ligado"])] + [r["pp"][f] for f in C.CORRECAO_RAMOS_HZ])
    py = np.array(py, dtype=float)
    corpo = b"".join(w.tobytes() for w in janelas)
    cab = struct.pack("<iif", len(janelas), N, C.FS_HZ)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = Path(tmp)
        exe = _compilar(tmp)
        (tmp / "entrada.bin").write_bytes(cab + corpo)
        r = subprocess.run([str(exe), str(tmp / "entrada.bin")], check=True, capture_output=True, text=True)
    cpp = np.array([[float(v) for v in l.split()] for l in r.stdout.strip().splitlines()])
    return {
        "janelas": len(janelas),
        "mascaras_iguais": bool(np.all(py[:, 0] == cpp[:, 0])),
        "janelas_diferentes": int(np.sum(py[:, 0] != cpp[:, 0])),
        "erro_max_pp": float(np.max(np.abs(py[:, 1:] - cpp[:, 1:]))),
        "mascaras": [int(m) for m in cpp[:, 0]],
    }


if __name__ == "__main__":
    r = executar()
    print(r)
    raise SystemExit(0 if r["mascaras_iguais"] and r["erro_max_pp"] < 1e-3 else 1)
