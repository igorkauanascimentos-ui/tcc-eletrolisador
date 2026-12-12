"""Sobe e para todos os programas da malha com um comando.

  python -m malha.subir_tudo subir    sobe planta, 10 sensores, CLP, retificador, tanque e API
  python -m malha.subir_tudo parar    para tudo que este comando subiu

Os processos são guardados em dados/pids_malha.txt, para o "parar" achar os certos (não mata
outros programas Python).
"""
import socket
import subprocess
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PIDS = RAIZ / "dados" / "pids_malha.txt"
SENSORES = ["potencia_solar", "corrente_A", "corrente_BC", "vazao_h2", "temperatura_ar",
            "umidade_ar", "temperatura_pilha", "pressao", "condutividade", "pureza_h2_o2"]

# (nome, comando, porta que deve abrir)
PROGRAMAS = [
    ("planta", [sys.executable, "-m", "planta_virtual.servidor"], 5200),
    *[(f"sensor_{s}", [sys.executable, "-m", "sensores.sensor_generico", s], None) for s in SENSORES],
    ("clp", [sys.executable, "-m", "clp.servidor"], 5020),
    ("retificador", [sys.executable, "-m", "conversor.retificador"], 5300),
    ("tanque", [sys.executable, "-m", "armazenamento.tanque"], 5400),
    ("api", [sys.executable, "-m", "uvicorn", "api.main:app", "--port", "8000"], 8000),
]


def porta_aberta(porta: int, tentativas: int = 50) -> bool:
    for _ in range(tentativas):
        try:
            with socket.create_connection(("127.0.0.1", porta), timeout=0.2):
                return True
        except OSError:
            time.sleep(0.1)
    return False


def subir() -> None:
    PIDS.parent.mkdir(exist_ok=True)
    registro = []
    for nome, comando, porta in PROGRAMAS:
        log = open(RAIZ / "dados" / f"log_{nome}.txt", "w", encoding="utf-8")
        processo = subprocess.Popen(comando, cwd=RAIZ, stdout=log, stderr=subprocess.STDOUT)
        registro.append(f"{nome} {processo.pid}")
        if porta is not None:
            ok = porta_aberta(porta)
            print(f"{nome:14s} porta {porta}: {'no ar' if ok else 'NÃO ABRIU (ver dados/log_' + nome + '.txt)'}")
        else:
            print(f"{nome:14s} iniciado (pid {processo.pid})")
    PIDS.write_text("\n".join(registro) + "\n", encoding="utf-8")
    print(f"\nprocessos guardados em {PIDS}")


def parar() -> None:
    if not PIDS.exists():
        print("nada para parar (arquivo de processos não existe)")
        return
    for linha in PIDS.read_text(encoding="utf-8").splitlines():
        nome, pid = linha.split()
        resultado = subprocess.run(["taskkill", "/PID", pid, "/F"], stdout=subprocess.DEVNULL,
                                   stderr=subprocess.DEVNULL)
        print(f"{nome:14s} pid {pid}: {'parado' if resultado.returncode == 0 else 'já tinha parado'}")
    PIDS.unlink()


if __name__ == "__main__":
    acao = sys.argv[1] if len(sys.argv) > 1 else ""
    if acao == "subir":
        subir()
    elif acao == "parar":
        parar()
    else:
        print(__doc__)
