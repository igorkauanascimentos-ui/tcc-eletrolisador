"""Estimação recursiva com DUAS grandezas (item 5 do checklist).

Modelo: ΔV medido = taxa_uso × horas_de_uso + coef_temperatura × Σ(T_pilha − T_ref)
A tensão sobe com o uso e também com a temperatura. Estimando as duas ao mesmo tempo, a taxa
de uso fica livre do efeito térmico (o TCC, seção 5.8, fala nessa correção).
"""
from dataclasses import dataclass, field


def _matvec(m, v):
    return [m[0][0] * v[0] + m[0][1] * v[1], m[1][0] * v[0] + m[1][1] * v[1]]


@dataclass
class EstimadorRLS2:
    taxa: float = 6e-6                 # V/h, chute inicial da taxa de uso (literatura)
    coef_temp: float = 0.0             # V/(°C·h), chute inicial do efeito térmico
    P: list = field(default_factory=lambda: [[1e12, 0.0], [0.0, 1e12]])   # sem prior: o estimador aprende tudo com as medições

    def atualizar(self, x_uso: float, x_temp: float, delta_v: float) -> tuple:
        x = [x_uso, x_temp]
        px = _matvec(self.P, x)
        denom = 1.0 + x[0] * px[0] + x[1] * px[1]
        ganho = [px[0] / denom, px[1] / denom]
        erro = delta_v - (x[0] * self.taxa + x[1] * self.coef_temp)
        self.taxa += ganho[0] * erro
        self.coef_temp += ganho[1] * erro
        # P = (I - K x^T) P
        a = [[1 - ganho[0] * x[0], -ganho[0] * x[1]], [-ganho[1] * x[0], 1 - ganho[1] * x[1]]]
        self.P = [[a[0][0] * self.P[0][0] + a[0][1] * self.P[1][0], a[0][0] * self.P[0][1] + a[0][1] * self.P[1][1]],
                  [a[1][0] * self.P[0][0] + a[1][1] * self.P[1][0], a[1][0] * self.P[0][1] + a[1][1] * self.P[1][1]]]
        return self.taxa, self.coef_temp
