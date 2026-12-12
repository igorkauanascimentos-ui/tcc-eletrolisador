"""Aprendizado do erro da previsão do sol (TCC, seção 8.3).

Modelo: o sol real é aproximadamente um fator vezes a previsão do dia anterior:
    real ≈ k × previsão
O fator k começa em 1 (a previsão está certa) e é corrigido a cada hora, por mínimos quadrados
recursivos, só com o que já aconteceu. Não é rede neural: é uma regressão de um parâmetro.
"""
from dataclasses import dataclass


@dataclass
class ErroPrevisao:
    k: float = 1.0
    P: float = 1.0
    lam: float = 0.999          # pequeno esquecimento: o erro muda com a estação

    def atualizar(self, previsao_kw: float, real_kw: float) -> float:
        if previsao_kw <= 1e-6:
            return self.k
        x = previsao_kw
        ganho = self.P * x / (self.lam + x * self.P * x)
        self.k = self.k + ganho * (real_kw - x * self.k)
        self.P = (self.P - ganho * x * self.P) / self.lam
        return self.k

    def corrigir(self, previsao_kw: float) -> float:
        return self.k * previsao_kw
