"""Opções de cada pilha por hora: consumo, hidrogênio e custo de desgaste de cada carga.

As funções de planta_virtual dão consumo e hidrogênio. Como o consumo e o hidrogênio são somas
das pilhas, cada opção pode ser avaliada sozinha e somada depois.
"""
from dataclasses import dataclass

from planta_virtual import faraday as F
from planta_virtual import pecem as P
from planta_virtual import planta as PL

from . import premissas as K

PILHAS_NOMES = ["A", "BC"]


@dataclass(frozen=True)
class Opcao:
    pilha: str
    carga: float            # 0 = parada
    consumo_kw: float
    h2_kg_h: float
    fator: float            # multiplicador do desgaste desta carga (1 = carga média)
    liga: bool              # True se a carga é maior que zero


def opcoes_da_pilha(pilha: str) -> list[Opcao]:
    lista = []
    for carga in K.CARGAS_GRADE:
        consumo = PL.potencia_eletrica_kw({pilha: carga})
        celulas = P.PILHAS[pilha]["celulas"]
        corrente = P.PILHAS[pilha]["corrente_a"]
        h2 = F.producao_kg_h(celulas, corrente * carga) if carga > 0 else 0.0
        fator = K.fator_carga(carga) if carga > 0 else 0.0
        lista.append(Opcao(pilha, carga, consumo, h2, fator, carga > 0))
    return lista


def desgaste_v(opcao: Opcao) -> float:
    """Aumento de tensão nesta hora (V). Usa a taxa atual (literatura ou estimada)."""
    if opcao.liga:
        return K.TAXA_OPERACAO_V_H * opcao.fator
    return K.DESG_PARADA_V_H


def margem_hora(opcao: Opcao, partida: bool) -> float:
    """Margem de uma opção numa hora, em reais (energia de custo zero no cenário A)."""
    valor = opcao.h2_kg_h * K.PRECO_H2_R_KG
    custo_energia = opcao.consumo_kw * K.CUSTO_ENERGIA_CENARIO_A
    custo_desgaste = K.custo_desgaste_r(desgaste_v(opcao))
    custo_partida = K.custo_desgaste_r(K.DESG_PARTIDA_V) if partida else 0.0
    return valor - custo_energia - custo_desgaste - custo_partida


TABELA = {p: opcoes_da_pilha(p) for p in PILHAS_NOMES}
