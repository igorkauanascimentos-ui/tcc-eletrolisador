"""Produção teórica (lei de Faraday) e perda a explicar, por hora. Tudo em kg de H2 por hora."""
from planta_virtual import curva as C
from planta_virtual import faraday as F
from controlador import premissas as K


def teorica_kg_h(carga_aplicada: dict[str, float]) -> float:
    """Produção que a corrente aplicada pelo CLP deveria dar (Faraday). carga: fração da corrente nominal."""
    return F.producao_planta_kg_h(carga_aplicada)


def potencial_kg_h(disponivel_kw: float) -> float:
    """Produção máxima com a potência disponível: menor entre Faraday nominal e energia / consumo específico."""
    if disponivel_kw <= 0:
        return 0.0
    consumo = C.consumo_planta_kwh_kg(K.CONSUMO_EFICIENCIA_REF)
    return min(F.producao_planta_kg_h(), disponivel_kw / consumo)


def perda_kg_h(teorica: float, medido: float | None) -> float | None:
    """Perda a explicar = teórica - medida. None quando o sensor de vazão não está disponível."""
    if medido is None:
        return None
    return teorica - medido
