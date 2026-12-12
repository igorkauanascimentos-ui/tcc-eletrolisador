"""Roda toda a simulação, com sementes fixas, e gera resultados, tabelas e figuras.

Uso:
    python rodar.py              usa o cache do classificador, se existir
    python rodar.py --sem-cache  refaz tudo (o classificador leva alguns minutos)
"""
import argparse
import time

from simulacao import exportar, figuras


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sem-cache", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    res = exportar.calcular_tudo(usar_cache=not args.sem_cache)
    print(f"cálculos prontos em {time.time() - t0:.0f} s")
    print("resultados.json:", exportar.salvar_json(res))
    print("tabelas:", len(figuras.tabelas(res)))
    print("figuras:", len(figuras.gerar_figuras(res)))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
