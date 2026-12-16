"""Dose de desgaste do ripple no ano de 2025, com e sem o ramo de 10 kHz ligado durante a exposição.

Modelo (simulacao/cenario_filtro.py): a dose por minuto é (RHO - 1) * (ripple no eletrolisador / ripple sem filtro)^k,
contada quando o ripple sem filtro passa do limite de dano. Com o ramo de 10 kHz ligado, o ripple no eletrolisador
cai pela atenuação do ramo (simulacao/correcao_ramos.py). Parâmetros de exemplo: ramo, indutância e expoente k.
O atraso de 3 janelas (150 ms) para ligar o ramo não entra no cálculo.

Uso: PYTHONPATH=. python docs/registro_2026-12-15/dose_ripple_com_ramos.py
"""
import numpy as np

from simulacao import config as C
from simulacao import ano_simulado as A
from simulacao import correcao_ramos as CR
from simulacao import filtro as fl

minutos = np.arange(0.0, 24.0 * 60.0, A.PASSO_S / 60.0)
horas = minutos / 60.0
ligado = {f: False for f in C.CORRECAO_RAMOS_HZ}
ligado[10000.0] = True
a = CR.atenuacao(C.F_CHAVEAMENTO_HZ, ligado)

n_exp = n_opera = 0
for dia in range(365):
    p = A.potencia_do_dia(dia, horas)
    idx = np.where(p >= C.P_MIN_OPERACAO_PU)[0]
    if len(idx) == 0:
        continue
    rip = np.atleast_1d(fl.ripple_sem_filtro_pp(p[idx], C.M_MODULOS))
    n_opera += len(idx)
    n_exp += int(np.sum(rip >= C.LIMITE_DANO_PP))

print(f"Janelas (minutos) em operação: {n_opera}")
print(f"Minutos expostos (ripple >= limite): {n_exp} ({100 * n_exp / n_opera:.2f}% da operação)")
print(f"Atenuação do 10 kHz com o ramo ligado: {a:.5f}")
for k in (1.0, 2.0):
    sem = (C.RHO - 1.0) * n_exp
    com = (C.RHO - 1.0) * (a ** k) * n_exp
    print(f"k={k:g}: dose sem ramos={sem:.1f} | com ramo 10 kHz={com:.2f} | redução={100 * (1 - com / sem):.1f}%")
