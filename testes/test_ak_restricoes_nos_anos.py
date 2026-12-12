"""Item 2 de hoje: as restrições de segurança são verificadas nos anos de 2025.

Resultado: com o clima real de Pecém em 2025, a temperatura máxima da pilha (ar máximo + 33 °C a
plena carga) fica abaixo do limite. Logo, as restrições não mudam os números anuais; elas atuam
nas condições de estresse do catálogo (item 4).
"""
import csv
from pathlib import Path

from controlador import premissas as K

RAIZ = Path(__file__).resolve().parent.parent


def test_limite_de_temperatura_nao_e_atingido_no_clima_de_2025():
    rows = list(csv.reader(open(RAIZ / "dados_demo" / "sam" / "clima_pecem_2025.csv", encoding="utf-8")))[3:]
    tar_max = max(float(r[8]) for r in rows)
    assert tar_max + 33.0 < K.LIMITE_TEMP_PILHA_C


def test_pureza_pressao_e_condutividade_normais_ficam_abaixo_dos_limites():
    from planta_virtual import ambiente as AM
    assert AM.PUREZA_H2_NO_O2_PCT < K.LIMITE_PUREZA_H2_O2_PCT
    assert AM.PRESSAO_OPERACAO_BAR < K.LIMITE_PRESSAO_BAR
    assert AM.CONDUTIVIDADE_AGUA_US_CM < K.LIMITE_CONDUTIVIDADE_US_CM
