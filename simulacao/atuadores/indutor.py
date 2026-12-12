"""Atuador 3: indutor em série com o stack (sem capacitor). Desligar = desviar o indutor por contator."""
from .. import config as C
from ..buck import Ramo
from .base import Atuador


class Indutor(Atuador):
    nome = "indutor"
    rotulo = "Indutor em série"
    seletivo_por_desvio = True

    def __init__(self, mod, l_h: float = C.L_INDUTOR_BASE_H):
        super().__init__(mod)
        self.l = float(l_h)

    def r_dc_ohm(self):
        return C.R_DC_BASE_OHM + C.R_DC_POR_UH_OHM * self.l * 1e6

    def serie(self):
        return Ramo(self.r_dc_ohm(), self.l, None, "indutor")

    def tamanho(self):
        return self.l

    def com_tamanho(self, x):
        return Indutor(self.mod, l_h=x)

    def energia_nominal_j(self):
        return 0.5 * self.l * self.mod.i_nom_a ** 2

    def custo_brl(self):
        e = self.energia_nominal_j()
        return (e * C.PRECO_INDUTOR_BRL_POR_J[0], e * C.PRECO_INDUTOR_BRL_POR_J[1])

    def volume_l(self):
        return self.energia_nominal_j() / C.DENSIDADE_ENERGIA_INDUTOR_J_L

    def perda_cc_w(self, i_dc_a):
        return i_dc_a ** 2 * self.r_dc_ohm()
