"""Teste de estresse do diagnóstico: o ano de 2025 com o desgaste de operação multiplicado.

Não altera config: só multiplica K.TAXA_OPERACAO_V_H dentro do processo e restaura no fim.
"""
from controlador import anual_continuo as AC
from controlador import premissas as K

TAXA_BASE = K.TAXA_OPERACAO_V_H
MULTIPLICADORES = [1, 3, 6, 10]

contextos, previsao, sol = AC.horas_do_ano()
linhas = []
try:
    for m in MULTIPLICADORES:
        K.TAXA_OPERACAO_V_H = TAXA_BASE * m
        sem = AC.rodar(contextos, previsao, sol, diagnostico=False)
        com = AC.rodar(contextos, previsao, sol, diagnostico=True)
        linhas.append((m, sem, com))
        print(m, sem["margem_r"], com["margem_r"], com.get("horas_com_corte"), com.get("vida_usada_maxima"), flush=True)
finally:
    K.TAXA_OPERACAO_V_H = TAXA_BASE

for m, sem, com in linhas:
    print(f"x{m}: sem diag R$ {sem['margem_r']:.0f} | com diag R$ {com['margem_r']:.0f} | "
          f"dif R$ {com['margem_r'] - sem['margem_r']:.0f} | horas com corte {com.get('horas_com_corte')} | "
          f"vida máxima {com.get('vida_usada_maxima')} | partidas {com.get('partidas')}")
