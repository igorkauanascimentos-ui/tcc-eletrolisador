"""Previsão de troca de cada pilha (item 3 do checklist, TCC seções 7.4 e 7.5).

Fim de vida = aumento de 10 % da tensão da célula nova. O desgaste acumulado é convertido em fração
da vida gasta, e o ritmo médio dá o tempo restante. A previsão é uma estimativa: com poucas horas
de histórico, o ritmo é instável.
"""
import math

from . import premissas as K


def previsao_troca(saude) -> dict:
    limite_v = K.FRACAO_FIM_VIDA * K.V0_CELULA
    fracao_usada = saude.desgaste_v / limite_v
    ritmo_v_por_hora = saude.desgaste_v / saude.horas_total if saude.horas_total > 0 else 0.0
    if ritmo_v_por_hora > 0:
        horas_restantes = max(0.0, (limite_v - saude.desgaste_v) / ritmo_v_por_hora)
    else:
        horas_restantes = math.inf
    return {
        "fracao_vida_usada": round(fracao_usada, 6),
        "custo_da_troca_consumido_r": round(fracao_usada * K.CUSTO_TROCA_R, 2),
        "dias_ate_troca": None if math.isinf(horas_restantes) else round(horas_restantes / 24, 1),
    }
