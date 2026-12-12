"""Planta virtual (cenário A, Pecém): usina solar dedicada + eletrolisador com duas pilhas.

A planta recebe o pedido de carga de cada pilha (fração da nominal) e devolve o que os
sensores mediriam. Ela não decide nada: se a energia do sol não bastar, ela reduz a carga.
"""
import csv
from dataclasses import dataclass
from pathlib import Path

from . import curva as C
from . import faraday as F
from . import pecem as P

# Usina solar (TCC, Tabela 1): 5.568 módulos de 535 Wp = 2,98 MWp.
POTENCIA_PV_KWP = 5568 * 535 / 1000.0
# Desempenho do sistema solar (PR), validado com o SAM (PVWatts, NREL) no Pecém:
#   perdas do sistema 14% × inversor 96% × temperatura das placas ~0,92  ->  0,76
# Com esse valor, o nosso modelo dá 5.064 MWh/ano, contra 4.999 MWh do SAM (diferença de 1,3%).
DESEMPENHO_PV = 0.76

# Carga mínima de cada pilha: 15% da nominal por pilha (Tegani et al., 2026, Seção 2.2 e Tabela 5).
CARGA_MINIMA = 0.15


@dataclass(frozen=True)
class Hora:
    hora: int
    irradiacao_w_m2: float
    nuvens_pct: float
    vento_km_h: float
    pld_r_mwh: float


def ler_dia(caminho: Path) -> list[Hora]:
    with open(caminho, encoding="utf-8", newline="") as f:
        linhas = csv.DictReader(f, delimiter=";")
        return [Hora(int(r["hora"]), float(r["irradiacao_w_m2"]), float(r["nuvens_pct"]),
                     float(r["vento_km_h"]), float(r["pld_r_mwh"])) for r in linhas]


def potencia_solar_kw(irradiacao_w_m2: float) -> float:
    return irradiacao_w_m2 / 1000.0 * POTENCIA_PV_KWP * DESEMPENHO_PV


def potencia_eletrica_kw(carga: dict[str, float]) -> float:
    """Potência elétrica da planta (kW) para as cargas pedidas, com retificador e auxiliares."""
    p_dc = 0.0
    for nome, pilha in P.PILHAS.items():
        c = carga.get(nome, 0.0)
        if c <= 0:
            continue
        v_stack = pilha["celulas"] * C.tensao_celula(c)
        p_dc += v_stack * pilha["corrente_a"] * c / 1000.0
    return p_dc * (1 + C.AUXILIARES) / C.RETIFICADOR


def h2_kg_h(carga: dict[str, float]) -> float:
    return F.producao_planta_kg_h(carga)


@dataclass(frozen=True)
class Leitura:
    hora: int
    potencia_disponivel_kw: float
    carga_pedida: dict
    carga_entregue: dict
    potencia_consumida_kw: float
    h2_kg_h: float


def passo(hora: Hora, carga_pedida: dict[str, float], disponivel_kw: float | None = None) -> Leitura:
    """Uma hora da planta. Se o pedido passar da energia disponível, a carga é reduzida.

    disponivel_kw: energia que a planta pode usar nesta hora. Se não for dada, é a do sol (cenário A).
    No cenário B é o corte do ONS mais a compra máxima da rede.
    """
    disponivel = potencia_solar_kw(hora.irradiacao_w_m2) if disponivel_kw is None else disponivel_kw
    pedida = {k: max(0.0, min(1.0, v)) for k, v in carga_pedida.items()}
    entregue = dict(pedida)
    consumida = potencia_eletrica_kw(entregue)
    if consumida > disponivel:
        # reduz todas as cargas na mesma proporção até caber na potência disponível
        lo, hi = 0.0, 1.0
        for _ in range(60):
            meio = (lo + hi) / 2
            teste = {k: v * meio for k, v in pedida.items()}
            if potencia_eletrica_kw(teste) <= disponivel:
                lo = meio
            else:
                hi = meio
        entregue = {k: v * lo for k, v in pedida.items()}
        # abaixo da carga mínima a pilha não opera: a carga vai a zero (TCC, Tabela 1: 15%)
        entregue = {k: (v if v >= CARGA_MINIMA else 0.0) for k, v in entregue.items()}
        consumida = potencia_eletrica_kw(entregue)
    return Leitura(hora=hora.hora, potencia_disponivel_kw=round(disponivel, 2),
                   carga_pedida=pedida, carga_entregue={k: round(v, 4) for k, v in entregue.items()},
                   potencia_consumida_kw=round(consumida, 2), h2_kg_h=round(h2_kg_h(entregue), 3))
