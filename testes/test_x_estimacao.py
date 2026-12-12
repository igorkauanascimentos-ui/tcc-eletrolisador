"""Etapa 11: a estimação recursiva encontra a taxa escondida da planta virtual, a partir só de medições com ruído."""
import random

from estimacao.rls import EstimadorRLS

TAXA_LITERATURA = 6e-6        # V/h, Tegani et al. (2026)
TAXA_ESCONDIDA = 9e-6         # V/h, valor verdadeiro da planta virtual (o controlador não vê)
RUIDO_V = 2e-4                # ruído da medição de tensão (0,2 mV)


def _simular(dias, semente=7):
    """Medições diárias de ΔV com ruído, como um sensor da planta faria."""
    rnd = random.Random(semente)
    medidas = []
    horas = 0.0
    for _ in range(dias):
        horas += 24.0
        ruido = rnd.gauss(0.0, RUIDO_V)
        medidas.append((horas, TAXA_ESCONDIDA * horas + ruido))
    return medidas


def test_a_estimativa_se_aproxima_da_taxa_escondida():
    est = EstimadorRLS(taxa=TAXA_LITERATURA)
    for horas, dv in _simular(60):
        est.atualizar(horas, dv)
    erro_final = abs(est.taxa - TAXA_ESCONDIDA) / TAXA_ESCONDIDA
    assert erro_final < 0.03, (est.taxa, erro_final)


def test_a_literatura_sozinha_erra_bastante():
    erro = abs(TAXA_LITERATURA - TAXA_ESCONDIDA) / TAXA_ESCONDIDA
    assert erro > 0.3           # por isso a estimação importa


def test_a_estimativa_melhora_com_o_tempo():
    est = EstimadorRLS(taxa=TAXA_LITERATURA)
    erros = []
    for horas, dv in _simular(60):
        est.atualizar(horas, dv)
        erros.append(abs(est.taxa - TAXA_ESCONDIDA))
    assert erros[-1] < erros[4]
