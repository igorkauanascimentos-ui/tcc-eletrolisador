"""Motor de hipóteses: classifica a situação do momento em uma hipótese.

Regras em ordem fixa (a primeira que se aplicar vence). Sem modelo de linguagem,
sem aprendizado por reforço. Limiares em controlador/premissas.py (exemplos, não calibrados).
"""
from enum import Enum

from controlador import premissas as K


class Hipotese(str, Enum):
    NORMAL = "normal"
    SOMBRA_PASSAGEIRA = "sombra_passageira"
    QUEDA_REAL = "queda_real"
    DESGASTE_ALTO = "desgaste_alto"
    FALHA_SENSOR = "falha_sensor"
    FALHA_CLP = "falha_clp"


def classificar(leitura, previsao_rad, minutos_queda, historico):
    """Devolve a hipótese. `historico` é aceito por compatibilidade e não entra nas regras."""
    if leitura is None:
        return Hipotese.FALHA_CLP
    if leitura["rad"] < K.RAD_MIN_VALIDA or leitura.get("temp") is None:
        return Hipotese.FALHA_SENSOR
    if leitura["queda_pct"] >= K.SOMBRA_QUEDA_MIN_PCT:
        if minutos_queda <= K.SOMBRA_MAX_MIN and previsao_rad >= K.RAD_CEU_LIMPO:
            return Hipotese.SOMBRA_PASSAGEIRA
        return Hipotese.QUEDA_REAL
    desgaste = leitura.get("desgaste_uv_h")
    if desgaste is not None and desgaste > K.DESG_ALTO_UV_H:
        return Hipotese.DESGASTE_ALTO
    return Hipotese.NORMAL
