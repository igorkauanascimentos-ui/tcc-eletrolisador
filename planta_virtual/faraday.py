"""Produção de hidrogênio pela lei de Faraday.

Cada par de elétrons que passa numa célula forma uma molécula de H2:
  mol/s = (corrente total de cada célula × número de células) / (2 × F)
"""
from . import pecem as P


def producao_kg_h(celulas: int, corrente_a: float) -> float:
    """Produção de uma pilha, em kg de H2 por hora, na corrente dada."""
    mol_s = corrente_a * celulas / (2.0 * P.FARADAY_C_MOL)
    g_s = mol_s * P.MASSA_MOLAR_H2_G_MOL
    return g_s * 3600.0 / 1000.0


def producao_planta_kg_h(carga: dict[str, float] | None = None) -> float:
    """Produção total das pilhas. carga: fração da corrente nominal de cada pilha (padrão 1,0)."""
    carga = carga or {}
    total = 0.0
    for nome, pilha in P.PILHAS.items():
        fracao = carga.get(nome, 1.0)
        total += producao_kg_h(pilha["celulas"], pilha["corrente_a"] * fracao)
    return total
