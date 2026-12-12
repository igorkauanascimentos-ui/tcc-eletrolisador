"""Contexto de uma hora: quanto de energia é grátis, quanto custa a energia comprada e o limite da rede.

Cenário A (planta solar dedicada, Pecém): só o sol. Não há rede. O grátis é o sol da hora.
Cenário B (eletrolisador ligado a uma usina com corte do ONS): o grátis é o corte (energia que
seria desperdiçada). O resto é comprado da rede pelo PLD horário, mais uma tarifa (parâmetro).
"""
from dataclasses import dataclass

from . import premissas as K


@dataclass(frozen=True)
class Ctx:
    gratis_kw: float        # energia sem custo nesta hora (sol no A, corte no B)
    preco_kwh: float        # R$ por kWh comprado da rede (0 no A)
    grid_max_kw: float      # quanto pode ser comprado da rede (0 no A)

    def limite_kw(self) -> float:
        return self.gratis_kw + self.grid_max_kw


def ctx_a(sol_kw: float) -> Ctx:
    return Ctx(gratis_kw=sol_kw, preco_kwh=0.0, grid_max_kw=0.0)


def ctx_b(corte_kw: float, pld_r_mwh: float, hora: int = 12) -> Ctx:
    """Cenário B: energia comprada = PLD + tarifa da hora (ponta ou fora de ponta)."""
    tarifa = K.TARIFA_PONTA_R_MWH if hora in K.HORAS_PONTA else K.TARIFA_FORA_PONTA_R_MWH
    return Ctx(gratis_kw=corte_kw, preco_kwh=(pld_r_mwh + tarifa) / 1000.0, grid_max_kw=K.GRID_MAX_KW)


def energia_custo_r(consumo_kw: float, ctx: Ctx) -> float:
    """Custo, em reais, da energia comprada numa hora (1 hora de operação)."""
    comprada = max(0.0, consumo_kw - ctx.gratis_kw)
    return comprada * ctx.preco_kwh


def viavel(consumo_kw: float, ctx: Ctx) -> bool:
    return consumo_kw <= ctx.limite_kw() + 1e-6
