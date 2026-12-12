"""Atuador 1: banco de supercapacitores passivo, em paralelo com o stack, em espera pré-carregada."""
import numpy as np

from .. import config as C
from ..buck import Ramo
from .base import Atuador


class SupercapPassivo(Atuador):
    nome = "supercap_passivo"
    rotulo = "Supercapacitor passivo"

    def __init__(self, mod, strings: float = C.STRINGS_BASE, esr_mult: float = C.ESR_MULT_10KHZ):
        super().__init__(mod)
        self.p = float(strings)
        self.esr_mult = esr_mult

    @property
    def n_celulas(self) -> float:
        return self.p * self.mod.n_celulas

    def _esr_dc(self) -> float:
        return C.ESR_CELULA_SC_OHM * self.mod.n_celulas / self.p

    def ramos_paralelo(self):
        esr_dc, mult = self._esr_dc(), self.esr_mult

        def R(f):
            f = np.asarray(f, float)
            return esr_dc * (1 + (mult - 1) * np.clip(np.log10(np.maximum(f, 1.0) / 1e3), 0.0, 1.0))

        l = C.ESL_CELULA_SC_H * self.mod.n_celulas / self.p + C.L_LIGACAO_BANCO_H
        cap = self.p * C.C_CELULA_SC_F / self.mod.n_celulas
        return [Ramo(R, l, cap, "banco")]

    def r_ramo_cc_ohm(self):
        return self._esr_dc()

    def tamanho(self):
        return self.p

    def com_tamanho(self, x):
        return SupercapPassivo(self.mod, strings=x, esr_mult=self.esr_mult)

    def custo_brl(self):
        n = self.n_celulas
        return (n * C.PRECO_CELULA_SC_BRL[0], n * C.PRECO_CELULA_SC_BRL[1])

    def volume_l(self):
        return self.n_celulas * C.VOLUME_CELULA_SC_L

    def perda_espera_w(self):
        # fuga: a corrente de fuga de um string em série atravessa todas as células
        fuga = self.mod.v_nom_v * C.FUGA_CELULA_SC_A * self.p
        v_cel = self.mod.v_nom_v / self.mod.n_celulas
        balanc = self.n_celulas * v_cel ** 2 / C.BALANCEAMENTO_R_OHM
        return fuga + balanc

    def capacitancia_f(self):
        return self.p * C.C_CELULA_SC_F / self.mod.n_celulas

    def energia_nominal_j(self):
        return 0.5 * self.capacitancia_f() * self.mod.v_nom_v ** 2

    def energia_manobra_j(self, delta_v):
        return 0.5 * self.capacitancia_f() * delta_v ** 2
