"""Item 5 do checklist: o aprendizado separa o efeito da temperatura do desgaste pelo uso."""
import random

from estimacao.rls import EstimadorRLS
from estimacao.rls2 import EstimadorRLS2

TAXA_VERDADEIRA = 9e-6          # V/h pelo uso (escondida)
COEF_TEMP_VERDADEIRO = 5e-6     # V/(°C·h) pelo aquecimento (escondido; ESTIMATIVA)
T_REF = 27.0


def _simular(dias=60, semente=3):
    rnd = random.Random(semente)
    S = 0.0      # horas de uso
    TT = 0.0     # soma de (T − T_ref) em °C·h
    medidas = []
    for _ in range(dias):
        for _ in range(24):
            carga = rnd.uniform(0.0, 1.0)          # o controlador muda a carga todo dia
            t_ar = rnd.uniform(22.0, 32.0)         # a temperatura do ar muda ao longo do dia (dado real)
            if carga > 0.15:
                S += carga
            TT += (t_ar + 33.0 * carga) - T_REF    # temperatura da pilha = ar + aquecimento pela carga
        dv = TAXA_VERDADEIRA * S + COEF_TEMP_VERDADEIRO * TT + rnd.gauss(0.0, 2e-5)
        medidas.append((S, TT, dv))
    return medidas


def test_com_a_correcao_pela_temperatura_a_taxa_de_uso_fica_certa():
    est = EstimadorRLS2(taxa=6e-6, coef_temp=0.0)
    for s, tt, dv in _simular():
        est.atualizar(s, tt, dv)
    erro = abs(est.taxa - TAXA_VERDADEIRA) / TAXA_VERDADEIRA
    assert erro < 0.05, (est.taxa, erro)


def test_sem_a_correcao_a_taxa_erra_por_causa_do_calor():
    est = EstimadorRLS(taxa=6e-6)
    for s, _tt, dv in _simular():
        est.atualizar(s, dv)
    erro = abs(est.taxa - TAXA_VERDADEIRA) / TAXA_VERDADEIRA
    assert erro > 0.10, (est.taxa, erro)
