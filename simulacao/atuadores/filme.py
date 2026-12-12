"""Atuador 2: banco de capacitores de filme, em paralelo com o stack, dimensionado para 10 kHz."""
from .. import config as C
from ..buck import Ramo
from .base import Atuador


class Filme(Atuador):
    nome = "filme"
    rotulo = "Capacitor de filme"

    def __init__(self, mod, unidades: float = C.UNIDADES_FILME_BASE):
        super().__init__(mod)
        self.u = float(unidades)

    def ramos_paralelo(self):
        r = C.ESR_UNIDADE_FILME_OHM / self.u
        l = C.ESL_UNIDADE_FILME_H / self.u + C.L_LIGACAO_FILME_H
        return [Ramo(r, l, self.u * C.C_UNIDADE_FILME_F, "filme")]

    def r_ramo_cc_ohm(self):
        return C.ESR_UNIDADE_FILME_OHM / self.u

    def tamanho(self):
        return self.u

    def com_tamanho(self, x):
        return Filme(self.mod, unidades=x)

    def capacitancia_f(self):
        return self.u * C.C_UNIDADE_FILME_F

    def custo_brl(self):
        uf = self.capacitancia_f() * 1e6
        return (uf * C.PRECO_FILME_BRL_POR_UF[0], uf * C.PRECO_FILME_BRL_POR_UF[1])

    def energia_nominal_j(self):
        v = C.MARGEM_TENSAO_FILME * self.mod.v_nom_v
        return 0.5 * self.capacitancia_f() * v ** 2

    def volume_l(self):
        # estimativa por energia; a corrente de ripple pode exigir mais volume (não considerado)
        return self.energia_nominal_j() / C.DENSIDADE_ENERGIA_FILME_J_L

    def energia_manobra_j(self, delta_v):
        return 0.5 * self.capacitancia_f() * delta_v ** 2
