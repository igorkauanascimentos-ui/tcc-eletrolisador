"""Aprimoramento da IA: o fator de correção da previsão é aprendido separadamente por faixa de sol."""
from estimacao.previsao_faixas import ErroPorFaixa, faixa


def test_faixas_de_sol():
    assert faixa(100) == "baixa" and faixa(450) == "media" and faixa(800) == "alta"


def test_aprende_um_fator_diferente_para_cada_faixa():
    e = ErroPorFaixa()
    for _ in range(300):
        e.atualizar(200.0, 120.0)     # sol fraco: a previsão superestima (fator 0,6)
        e.atualizar(800.0, 800.0)     # sol forte: a previsão acerta (fator 1,0)
    f = e.fatores()
    assert abs(f["baixa"] - 0.6) < 0.02
    assert abs(f["alta"] - 1.0) < 0.02
