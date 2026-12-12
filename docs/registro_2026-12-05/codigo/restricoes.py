"""Limites de segurança e qualidade que restringem as cargas (mesma regra para a API e o catálogo)."""
from . import premissas as K


def restricoes(sensores: dict, falhas: list) -> tuple[dict, list]:
    """Limites de carga por pilha, a partir dos sensores de processo. Sensor com falha para a pilha."""
    cargas_max = {"A": 1.0, "BC": 1.0}
    motivos = []
    for nome in falhas:
        if nome != "potencia_solar":
            cargas_max = {"A": 0.0, "BC": 0.0}
            motivos.append(f"sensor de {nome} com falha: pilhas paradas por segurança")
    if sensores.get("temperatura_pilha") is not None and sensores["temperatura_pilha"] > K.LIMITE_TEMP_PILHA_C:
        cargas_max = {k: min(v, K.CARGA_MAX_COM_TEMP_ALTA) for k, v in cargas_max.items()}
        motivos.append(f"temperatura da pilha {sensores['temperatura_pilha']:.0f} °C acima de "
                       f"{K.LIMITE_TEMP_PILHA_C:.0f} °C: carga limitada a {K.CARGA_MAX_COM_TEMP_ALTA:.0%}")
    if sensores.get("pureza_h2_o2") is not None and sensores["pureza_h2_o2"] > K.LIMITE_PUREZA_H2_O2_PCT:
        cargas_max = {"A": 0.0, "BC": 0.0}
        motivos.append(f"pureza do H₂ no O₂ {sensores['pureza_h2_o2']:.2f} % acima de {K.LIMITE_PUREZA_H2_O2_PCT} %: parada")
    if sensores.get("pressao") is not None and sensores["pressao"] > K.LIMITE_PRESSAO_BAR:
        cargas_max = {"A": 0.0, "BC": 0.0}
        motivos.append(f"pressão {sensores['pressao']:.0f} bar acima de {K.LIMITE_PRESSAO_BAR:.0f} bar: parada")
    if sensores.get("condutividade") is not None and sensores["condutividade"] > K.LIMITE_CONDUTIVIDADE_US_CM:
        cargas_max = {"A": 0.0, "BC": 0.0}
        motivos.append(f"condutividade da água {sensores['condutividade']:.2f} µS/cm acima de "
                       f"{K.LIMITE_CONDUTIVIDADE_US_CM} µS/cm: parada")
    return cargas_max, motivos
