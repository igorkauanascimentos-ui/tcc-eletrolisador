"""Estimação recursiva da taxa de desgaste (mínimos quadrados recursivos, RLS).

Modelo: a tensão de referência sobe linearmente com as horas de operação:
    ΔV(t) = taxa × horas(t) + ruído
A taxa começa com o valor da literatura (Tegani et al., 2026: 6 µV/h). Cada medição de tensão
corrige a estimativa. Não é rede neural: é uma regressão que se atualiza a cada medida.

Limite: a correção pela temperatura da pilha (que o TCC prevê) não está implementada.
"""
from dataclasses import dataclass


@dataclass
class EstimadorRLS:
    taxa: float                 # V/h, estimativa atual
    P: float = 1.0e6            # covariância inicial (grande = pouca confiança na estimativa inicial)
    lam: float = 1.0            # fator de esquecimento (1 = sem esquecimento)

    def atualizar(self, horas: float, delta_v_medido: float) -> float:
        """Uma medição: horas acumuladas de operação e aumento de tensão medido desde o início (V)."""
        x = horas
        ganho = self.P * x / (self.lam + x * self.P * x)
        self.taxa = self.taxa + ganho * (delta_v_medido - x * self.taxa)
        self.P = (self.P - ganho * x * self.P) / self.lam
        return self.taxa
