"""Números usados pelo controlador de custo (etapa 6).

Cada valor tem a origem escrita ao lado:
- TCC: vem do TCC v3 (Tabela 1 ou seção citada).
- SILVA: vem da dissertação de Silva (2024), base PCS.
- TEGANI: vem de Tegani et al. (2026), citado no TCC.
- ESTIMATIVA: escolha do projeto, sem fonte forte. Precisa ser dita como premissa na banca.
"""
from planta_virtual import curva as C

# --- valor do hidrogênio e custo da energia ---
PRECO_H2_R_KG = 22.0            # ESTIMATIVA: config.py antigo (US$ 4/kg a câmbio 5,5). Faixa de sensibilidade: 20 a 40.
CUSTO_ENERGIA_CENARIO_A = 0.0   # TCC, seção 7.3: no cenário A a energia tem custo praticamente nulo.

# --- custo de troca da pilha ---
CAPEX_USD_POR_KW = 1400.0       # ESTIMATIVA: config.py antigo, sem fonte.
POTENCIA_KW = 1250.0            # TCC, Tabela 1: 1,25 MW.
CAMBIO_BRL_USD = 5.5            # ESTIMATIVA: config.py antigo.
FRACAO_TROCA = 0.15             # TCC, seção 7.4: caso-base 15% do capital (DOE, Record 19009).
CUSTO_TROCA_R = FRACAO_TROCA * CAPEX_USD_POR_KW * POTENCIA_KW * CAMBIO_BRL_USD

# --- desgaste (TEGANI) ---
V0_CELULA = C.tensao_celula(1.0)   # tensão de célula nova em carga nominal (curva de Silva, base PCS)
FRACAO_FIM_VIDA = 0.10             # TCC, seção 7.4: fim de vida com 10% de aumento de tensão
DESG_OPERACAO_V_H = 6e-6           # Tegani: 6 µV/h em carga média (fator 1)
TAXA_OPERACAO_V_H = DESG_OPERACAO_V_H   # taxa usada pelo controlador; o estimador (RLS) corrige esta variável
DESG_PARTIDA_V = 150e-6            # Tegani Eq. (8): 1,5e-4 V por partida (base por célula ou pilha NÃO declarada no artigo; caso-base por célula, ver DECISOES.md)
DESG_PARADA_V_H = 2.5e-6           # Tegani Tabela 5 (d_idle): 2,5e-6 V/h. O artigo diz que este termo não entra na Eq. (8) de um dia; o controlador usa em horas paradas (ver DECISOES.md)

FATOR_CARGA_BAIXA = 3.5            # Tegani Eq. (6): μ = 3,5 em p̃ = 0,15 (carga adimensional p/P_nom)
CARGA_BAIXA = 0.15                 # carga mínima (TCC)
CARGA_MEDIA = 0.50                 # ESTIMATIVA: a partir daqui o fator é 1. (curva exata da Figura 6 não foi lida)


def fator_carga(carga: float) -> float:
    """Multiplicador do desgaste conforme a carga. Linear entre a carga baixa (3,5) e a média (1)."""
    if carga <= CARGA_BAIXA:
        return FATOR_CARGA_BAIXA
    if carga >= CARGA_MEDIA:
        return 1.0
    frac = (carga - CARGA_BAIXA) / (CARGA_MEDIA - CARGA_BAIXA)
    return FATOR_CARGA_BAIXA + (1.0 - FATOR_CARGA_BAIXA) * frac


def custo_desgaste_r(delta_v: float) -> float:
    """Converte um aumento de tensão (V) em reais: ΔV / (0,10 × V0) × custo de troca (TCC, seção 7.4)."""
    return delta_v / (FRACAO_FIM_VIDA * V0_CELULA) * CUSTO_TROCA_R


# --- grade de decisão ---
CARGAS_GRADE = [0.0] + [round(0.15 + 0.05 * i, 2) for i in range(18)]   # 0 (parada) e 0,15 a 1,00
HISTERESE_R = 20.0                 # ESTIMATIVA: o controlador só troca de decisão se a melhora passar disso (TCC: histerese)
HORIZONTE_PREVISAO_H = 12          # ESTIMATIVA: quantas horas à frente o controlador olha na previsão do tempo

# --- cenário B (rede e corte) ---
GRID_MAX_KW = 1250.0               # ESTIMATIVA: o eletrolisador pode comprar até a potência nominal (1,25 MW)
# Tarifa fechada (ver docs/resumo_completo_para_explicar.md, seção 5.2): modalidade Verde, subgrupo A4, Cosern 2025.
TUSD_FORA_PONTA_R_MWH = 91.56      # ANEEL, REH 3.442/2025 (já inclui CDE e PROINFA)
TUSD_PONTA_R_MWH = 1867.81         # ANEEL, REH 3.442/2025
ENCARGOS_ESS_EER_CCEE_R_MWH = 20.0 # ESTIMATIVA: totais oficiais de 2025 divididos pelo consumo do país (~570 TWh, premissa)
FATOR_TRIBUTOS = 1.41              # ICMS 20% por dentro + PIS/COFINS 9,25% (caso conservador)
DEMANDA_R_KW_MES = 28.73           # ANEEL, Verde, demanda contratada
DEMANDA_CONTRATADA_KW = 1250.0
HORAS_PONTA = (18, 19, 20)         # ESTIMATIVA: ponta de 3 horas por dia (confirmar horário da Cosern)
TARIFA_FORA_PONTA_R_MWH = (TUSD_FORA_PONTA_R_MWH + ENCARGOS_ESS_EER_CCEE_R_MWH) * FATOR_TRIBUTOS
TARIFA_PONTA_R_MWH = (TUSD_PONTA_R_MWH + ENCARGOS_ESS_EER_CCEE_R_MWH) * FATOR_TRIBUTOS
CUSTO_DEMANDA_ANUAL_R = DEMANDA_R_KW_MES * DEMANDA_CONTRATADA_KW * 12 * FATOR_TRIBUTOS

# --- limites que o controlador respeita (todos ESTIMATIVA: não há norma pública fechada para este caso) ---
LIMITE_TEMP_PILHA_C = 70.0          # acima disso, a carga da pilha é reduzida (faixa típica de PEM: 50 a 80 °C)
CARGA_MAX_COM_TEMP_ALTA = 0.5       # carga máxima permitida enquanto a temperatura estiver acima do limite
LIMITE_PUREZA_H2_O2_PCT = 2.0       # acima disso, a pilha para (alarme de qualidade do gás)
LIMITE_PRESSAO_BAR = 35.0           # acima disso, a pilha para
LIMITE_CONDUTIVIDADE_US_CM = 1.0    # acima disso (água fora de especificação), a pilha para

# --- item 2: estados da pilha (ESTIMATIVA: o TCC cita os estados, mas não dá o tempo) ---
JANELA_ESPERA_H = 2                 # parada até 2 h = em espera (aquecida): religar não tem custo de partida
MIN_HORAS_ENTRE_PARTIDAS = 2        # mesma pilha só pode ser religada 2 h depois da última partida

# Motor de hipóteses da IA (exemplos, não calibrados; ver docs/superpowers/specs/2026-12-11-ia-controle-design.md)
SOMBRA_MAX_MIN = 5              # exemplo, não calibrado: queda de até 5 minutos é sombra passageira
SOMBRA_QUEDA_MIN_PCT = 30.0     # exemplo, não calibrado: queda de pelo menos 30% da radiação
RAD_CEU_LIMPO = 600.0           # exemplo, não calibrado: previsão de radiação (W/m²) acima da qual o céu é considerado limpo
RAD_MIN_VALIDA = 0.0            # radiação negativa é falha de sensor
DESG_ALTO_UV_H = 9.0            # exemplo, não calibrado: taxa estimada acima de 9 µV/h é desgaste alto

PENALIDADE_RISCO_R = 1.0e9      # bloqueio: escolha com penalidade alta, usada só se nenhuma opção for segura

# Curva de aprendizado da interface (espelha controlador/desgaste_aprende.py)
TAXA_VERDADEIRA_V_H = 9e-6      # escondida da IA; valor da simulação (exemplo, igual a desgaste_aprende.py)
RUIDO_MEDICAO_V = 2e-4          # ruído da medição de tensão (exemplo, igual a desgaste_aprende.py)

SEMENTE_APRENDIZADO = 7         # semente fixa da curva da interface; registrada

# Trilha de análise da API (registro de evidências das últimas decisões, mostrado no painel de operação)
TRILHA_LIMITE = 50              # número de registros guardados em memória (exemplo, não calibrado)

# Módulo de adaptação (perda de produção e investigação; ver docs/fontes_adaptacao.md)
CONSUMO_EFICIENCIA_REF = 0.70   # eficiência de referência para o consumo da planta (Silva 2024; planta_virtual/curva.py, carga nominal)
LIMITE_PERDA_FRAC = 0.02        # perda acima de 2 % da produção teórica conta como perda a explicar (exemplo, não calibrado)
CARGA_BAIXA_PERDA = 0.30        # carga média abaixo disso é "baixa" para testar cruzamento de H2 (exemplo, não calibrado)
MIN_HORAS_CONFIRMAR = 3         # horas mínimas para o dado confirmar uma hipótese (exemplo, não calibrado)
HORAS_TENDENCIA = 12            # horas mínimas para ver tendência de degradação (exemplo, não calibrado)
DIAS_MES = 30                   # convenção para estimar a perda por mês a partir de um dia medido

# Diagnóstico e aprendizado com as saídas (módulo de adaptação, 12/12; só recomenda, não altera setpoint)
ALFA_PRODUCAO = 0.2             # peso de cada hora no fator de produção aprendido (média móvel exponencial; exemplo)
FRACAO_VIDA_REDUZIR = 0.50      # fração da vida da pilha usada a partir da qual recomenda reduzir carga (exemplo)
FRACAO_VIDA_MANUTENCAO = 0.80   # fração da vida usada a partir da qual recomenda manutenção (exemplo)
RECUSAS_PARAR = 3               # recusas do CLP nas últimas 24 h que levam a recomendar parar (exemplo)
HORAS_SOL_BAIXO = 3             # horas seguidas com sol baixo e pilhas paradas para recomendar monitorar (exemplo)
SOL_BAIXO_KW = 1.0              # sol abaixo disso conta como baixo (exemplo)
RECORTE_REDUZIR_CARGA = 0.5   # não usado desde 15/12/2026: "reduzir" virou alerta (ver controlador/diagnostico.py)
