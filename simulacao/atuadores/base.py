"""Interface comum dos atuadores (valores por módulo; multiplicar por m para a planta)."""
from typing import List, Optional, Tuple

from .. import config as C
from .. import planta
from ..buck import Ramo


class Atuador:
    nome = "base"
    rotulo = "base"
    seletivo_por_desvio = False        # True se desligar significa desviar o elemento em série

    def __init__(self, mod: planta.Modulo):
        self.mod = mod

    # --- elétrico
    def ramos_paralelo(self) -> List[Ramo]:
        return []

    def serie(self) -> Optional[Ramo]:
        return None

    def r_ramo_cc_ohm(self) -> float:
        """Resistência CC do ramo (para a corrente de surto ao conectar)."""
        return 0.0

    # --- tamanho, custo, volume
    def tamanho(self) -> float:
        raise NotImplementedError

    def com_tamanho(self, x: float) -> "Atuador":
        raise NotImplementedError

    def custo_brl(self) -> Tuple[float, float]:
        raise NotImplementedError

    def volume_l(self) -> float:
        raise NotImplementedError

    # --- espera e manobra
    def perda_espera_w(self) -> float:
        return 0.0

    def energia_nominal_j(self) -> float:
        """Energia que o elemento armazena na tensão nominal do stack (surto sem pré-carga)."""
        return 0.0

    def surto_a(self, delta_v: float) -> float:
        r = self.r_ramo_cc_ohm() + self.mod.r_stack_ohm
        return delta_v / r if r > 0 else float("inf")

    def energia_manobra_j(self, delta_v: float) -> float:
        return 0.0

    def perda_cc_w(self, i_dc_a: float) -> float:
        """Perda em CC enquanto o elemento está no circuito (indutor em série)."""
        return 0.0
