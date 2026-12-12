"""Aprendizado do erro da previsão por faixa de sol (aprimoramento da IA, item 4 de hoje).

Um fator único não capturava o erro (a previsão superestima dias nublados e acerta dias limpos).
Aqui a IA aprende um fator para cada faixa de sol previsto: baixa, média e alta. Cada faixa usa o
mesmo estimador recursivo de um parâmetro (ErroPrevisao), e só aprende com o que já aconteceu.
"""
from estimacao.previsao import ErroPrevisao

LIMITE_BAIXO_W_M2 = 300.0    # abaixo: sol fraco (nuvem)
LIMITE_ALTO_W_M2 = 600.0     # acima: sol forte


def faixa(irradiacao_prevista_w_m2: float) -> str:
    if irradiacao_prevista_w_m2 < LIMITE_BAIXO_W_M2:
        return "baixa"
    if irradiacao_prevista_w_m2 < LIMITE_ALTO_W_M2:
        return "media"
    return "alta"


class ErroPorFaixa:
    def __init__(self):
        self.faixas = {f: ErroPrevisao() for f in ("baixa", "media", "alta")}

    def corrigir(self, previsao_w_m2: float) -> float:
        return self.faixas[faixa(previsao_w_m2)].k * previsao_w_m2

    def atualizar(self, previsao_w_m2: float, real_w_m2: float) -> None:
        self.faixas[faixa(previsao_w_m2)].atualizar(previsao_w_m2, real_w_m2)

    def fatores(self) -> dict:
        return {f: round(e.k, 3) for f, e in self.faixas.items()}
