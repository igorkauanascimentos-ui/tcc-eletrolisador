"""Gera firmware/parametros.h a partir do config.py (assim o firmware e a simulação usam os mesmos valores).

Uso: python -m simulacao.gerar_firmware
"""
from pathlib import Path

from . import config as C
from . import logica_modulo as lm

RAIZ = Path(__file__).resolve().parent.parent
ARQ = RAIZ / "firmware" / "parametros.h"


def texto() -> str:
    r, c, r1 = lm.tabela_filtro()
    p = lm.Parametros()
    lin = [
        "// ARQUIVO GERADO por simulacao/gerar_firmware.py a partir do config.py. Não edite à mão.",
        "// Valores marcados como ESTIMATIVA no config.py continuam sendo estimativa aqui.",
        "#pragma once",
        "",
        f"#define FS_HZ {C.FS_HZ:.1f}f              // taxa de amostragem de cada ADC",
        f"#define JANELA_AMOSTRAS {int(round(C.JANELA_S * C.FS_HZ))}   // 50 ms",
        f"#define F_GOERTZEL_HZ {C.GOERTZEL_F_HZ:.1f}f",
        f"#define GOERTZEL_TOL {C.GOERTZEL_TOL_FREQ}f",
        f"#define GOERTZEL_MARGEM_BINS {C.GOERTZEL_MARGEM_BINS}",
        f"#define LIMITE_LIGA_PP {p.limite_liga_pp}f      // limite de dano (estimativa)",
        f"#define LIMITE_DESLIGA_PP {p.limite_desliga_pp}f",
        f"#define RIPPLE_MIN_ATENUACAO_PP {p.rip_min_aten_pp}f",
        f"#define TAU_ATENUACAO_S {p.tau_s}f",
        f"#define C_AVISO {p.c_aviso}f              // estimativa",
        f"#define C_TROCA {p.c_troca}f              // estimativa (critério de 5% de perda)",
        f"#define C_HISTERESE {p.c_hist}f",
        f"#define N_PERSISTENCIA {p.n_pers}",
        f"#define M_PERSISTENCIA {p.m_pers}",
        f"#define K_MEDIA {p.k_media}",
        f"#define CONFIRMACOES {p.confirmacoes}",
        f"#define REARME_S {p.rearme_s}f",
        f"#define POLITICA_PADRAO {p.politica}            // 0 manter, 1 modo mínimo, 2 espera",
        f"#define RAZAO_MODELO_FILTRO_NOVO {r1:.9f}f   // atenuação prevista com o filtro novo",
        f"#define N_TABELA {len(r)}",
        "static const float TABELA_RAZAO[N_TABELA] = {" + ", ".join(f"{v:.9f}f" for v in r) + "};",
        "static const float TABELA_CAPACITANCIA[N_TABELA] = {" + ", ".join(f"{v:.9f}f" for v in c) + "};",
        "",
    ]
    return "\n".join(lin)


def gerar() -> Path:
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    ARQ.write_text(texto(), encoding="utf-8")
    return ARQ


if __name__ == "__main__":
    print("gerado:", gerar())
