"""Curva de aprendizado para a interface: o RLS converge para a taxa verdadeira que a IA não conhece."""
import random

from estimacao.rls import EstimadorRLS

from . import premissas as K


def curva_aprendizado(dias: int, semente: int) -> dict:
    """Estimativa de desgaste (µV/h) ao fim de cada dia; o ponto do dia 0 é a taxa da literatura."""
    rnd = random.Random(semente)
    est = EstimadorRLS(taxa=K.DESG_OPERACAO_V_H)
    lista_dia = [0]
    estimada = [K.DESG_OPERACAO_V_H * 1e6]
    horas_total = 0.0
    for d in range(1, dias + 1):
        horas_total += 24.0
        delta_v = K.TAXA_VERDADEIRA_V_H * horas_total + rnd.gauss(0.0, K.RUIDO_MEDICAO_V)
        est.atualizar(horas_total, delta_v)
        lista_dia.append(d)
        estimada.append(max(0.0, est.taxa) * 1e6)
    return {
        "dia": lista_dia,
        "estimada_uv_h": estimada,
        "verdadeira_uv_h": K.TAXA_VERDADEIRA_V_H * 1e6,
        "literatura_uv_h": K.DESG_OPERACAO_V_H * 1e6,
    }
