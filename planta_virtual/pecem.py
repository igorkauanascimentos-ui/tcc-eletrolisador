"""Parâmetros da planta do Pecém (Tabela 1 do TCC, origem: Silva 2024 e EDP 2023).

Estes são os únicos números da planta usados nesta etapa. A curva de tensão e a eficiência
dependem de uma definição da dissertação (base PCI ou PCS) que ainda não foi confirmada.
"""

FARADAY_C_MOL = 96485.0
MASSA_MOLAR_H2_G_MOL = 2.016

# Pilha A: 200 Nm³/h, 120 células, 3.750 A
PILHA_A = {"celulas": 120, "corrente_a": 3750.0}
# Pilha BC: 50 Nm³/h, 142 células, 900 A
PILHA_BC = {"celulas": 142, "corrente_a": 900.0}

PILHAS = {"A": PILHA_A, "BC": PILHA_BC}
