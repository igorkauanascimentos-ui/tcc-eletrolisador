"""Todos os valores físicos e parâmetros da simulação.

Regras:
- Todo valor físico fica aqui. Nenhum outro arquivo define constante física.
- Nomes listados em ESTIMATIVA não são dados medidos nem públicos: são estimativas
  de ordem de grandeza, a trocar quando os itens de docs/pesquisa_pendente.md forem resolvidos.
- Nomes listados em PUBLICO vêm de fonte pública citada ao lado.
- As sementes aleatórias são fixas.
"""

# ---------------------------------------------------------------- sementes
SEMENTE_GLOBAL = 20261120

# ---------------------------------------------------------------- planta (PUBLICO)
# Fonte: apresentação da EDP no GESEL/UFRJ (2023), planta piloto de Pecém.
POTENCIA_PLANTA_W = 1.25e6
H2_KG_H = 22.3
FARADAY_C_MOL = 96485.0            # constante física
MASSA_MOLAR_H2_G_MOL = 2.016       # constante física

# ---------------------------------------------------------------- planta (ESTIMATIVA)
J_A_CM2 = 2.0                      # densidade de corrente nominal (Carmo et al., 2013: a conferir)
AREA_CELULA_CM2 = 2000.0           # área ativa por célula
V_ATIVACAO_V = 1.5                 # tensão de célula extrapolada a corrente zero
R_AREA_OHM_CM2 = 0.2               # resistência de área (V_cel = V_ATIVACAO + R_AREA * J; dá 1,9 V em 2 A/cm²)
HFR_AREA_OHM_CM2 = 0.1             # HFR por área
M_MODULOS = 4                      # módulos (stacks) em paralelo; cada um tem seu conversor e seu atuador
M_VARREDURA = (2, 4, 8)

# ---------------------------------------------------------------- conversor (ESTIMATIVA)
F_CHAVEAMENTO_HZ = 10e3            # igual ao ensaio de Parache et al. (2022); da planta não é público
V_ENTRADA_V = 140.0                # barramento CC na entrada do buck (D ≈ 0,5 na potência nominal)
L_BUCK_H = 22e-6                   # indutor do buck: ripple de cerca de 4% pico a pico na potência nominal
R_L_BUCK_OHM = 0.2e-3
R_CABO_OHM = 0.5e-3                # cabo do nó de ligação até o stack
L_CABO_H = 0.2e-6                  # indutância do cabo até o stack (L_caminho)
P_MIN_OPERACAO_PU = 0.2            # potência mínima do stack (abaixo disso desliga)
TOL_L_BUCK = 0.10                  # variação aleatória do indutor entre janelas (saturação, tolerância)

# ---------------------------------------------------------------- supercapacitor (ESTIMATIVA)
C_CELULA_SC_F = 3000.0
ESR_CELULA_SC_OHM = 0.29e-3        # exemplo do TCC, sem fonte
ESL_CELULA_SC_H = 10e-9
ESR_MULT_10KHZ = 1.0               # ESR em 10 kHz dividido pelo ESR em CC (1,0 = neutro)
V_TRAB_CELULA_V = 2.5
FUGA_CELULA_SC_A = 1e-3
BALANCEAMENTO_R_OHM = 1000.0
L_LIGACAO_BANCO_H = 20e-9          # L_banco: barramento do banco até o nó
STRINGS_BASE = 4
PRECO_CELULA_SC_BRL = (275.0, 1650.0)   # US$ 50 a 300 por célula, câmbio 5,5
VOLUME_CELULA_SC_L = 0.4

# ---------------------------------------------------------------- capacitor de filme (ESTIMATIVA)
C_UNIDADE_FILME_F = 1e-3
ESR_UNIDADE_FILME_OHM = 1.5e-3
ESL_UNIDADE_FILME_H = 15e-9
L_LIGACAO_FILME_H = 20e-9
UNIDADES_FILME_BASE = 4
PRECO_FILME_BRL_POR_UF = (0.55, 2.75)   # R$ por microfarad
DENSIDADE_ENERGIA_FILME_J_L = 30.0
MARGEM_TENSAO_FILME = 1.25

# ---------------------------------------------------------------- indutor em série (ESTIMATIVA)
L_INDUTOR_BASE_H = 10e-6
R_DC_BASE_OHM = 0.1e-3
R_DC_POR_UH_OHM = 0.01e-3
DENSIDADE_ENERGIA_INDUTOR_J_L = 20.0
PRECO_INDUTOR_BRL_POR_J = (40.0, 200.0)

# ---------------------------------------------------------------- comparação justa
R_ALVO_REMOCAO = 0.80              # remoção de ripple (pico a pico) usada para dimensionar os 3 atuadores

# ---------------------------------------------------------------- manobra (ESTIMATIVA)
CUSTO_MANOBRA_BRL = 1.0            # desgaste da chave por manobra
DELTA_V_ESPERA_V = 0.5             # diferença de tensão tolerada entre banco e stack na espera

# ---------------------------------------------------------------- medição
FS_HZ = 200e3
JANELA_S = 0.05
SENSOR_BANDA_HZ = 200e3
SENSOR_RUIDO_PU = 0.002
SENSOR_ERRO_GANHO = 0.0
ADC_BITS = 16
ADC_FAIXA_PU = 2.0                 # faixa de 0 a 2 pu

# ---------------------------------------------------------------- conjunto de dados
N_POR_CLASSE = 2000
CLASSES = ("estavel", "tri_10k", "tri_1k", "sen_300", "misto_10k_120")
CLASSES_NOCIVAS = (1, 4)
FAIXAS_POTENCIA = (0.2, 0.4, 0.6, 0.8, 1.0)
LIMITE_DANO_PP = 0.10              # ripple pico a pico (relativo) a partir do qual é nocivo (hipótese de trabalho)
JITTER_FREQ = 0.02
AMP_BASE_PP_LF = (0.01, 0.04)      # amplitude pp das classes de baixa frequência em P = 1 (cresce com 1/P)
F_LF_TRI_HZ = 1000.0
F_LF_SEN_HZ = 300.0
F_MISTO_HZ = 120.0
DERIVA_LENTA_PU = 0.003
DEGRAU_PU = 0.004

# ---------------------------------------------------------------- classificador
FRACAO_TREINO = 0.70
FRACAO_VALIDACAO = 0.15
GRADE_SVM_C = (1.0, 10.0, 100.0)
GRADE_SVM_GAMMA = (0.01, 0.1, 1.0)
CV_FOLDS = 3
RF_ARVORES = 200
FREQ_TOL_REGRA = 0.15
N_TESTE_MEDICAO_POR_CLASSE = 400
RUIDO_DIFICIL_PU = 0.01

# ---------------------------------------------------------------- controle
N_PERSISTENCIA = 3
M_PERSISTENCIA = 10
LIMITE_DESLIGAR_PP = 0.08          # histerese de limiar: liga com 10%, só desliga abaixo de 8%
LIMITE_CRITICO_PP = 0.30           # registra evento crítico (modo de corrente mínima é opcional)

# ---------------------------------------------------------------- perfil solar (ESTIMATIVA)
NASCER_SOL_H = 5.5
POR_SOL_H = 17.7
EXPOENTE_PERFIL = 1.2
PV_POTENCIA_PICO_W = 3.0e6
PV_EFICIENCIA = 0.85
PASSO_PERFIL_S = 60.0

# ---------------------------------------------------------------- laboratório do site (app/)
# Parâmetros só da apresentação; o cálculo usa as mesmas constantes físicas deste arquivo.
LAB_C_ENVELHECIDO_PADRAO = 0.92    # capacitância inicial do exemplo "filtro envelhecido" (92% da original)
LAB_P_PASSO_PU = 0.05              # passo do controle de potência (a grade de conferência usa o mesmo passo)
LAB_C_PASSO_PU = 0.01              # passo do controle de capacitância
LAB_RUIDO_MAX_PU = 0.03            # ruído máximo do sensor no controle (3%)
LAB_SEMENTE_RUIDO = 7              # semente do ruído mostrado no laboratório (o botão sorteia outra)
LAB_N_HARMONICAS = 80              # harmônicas do conversor, as mesmas de comparacao.avaliar

# ---------------------------------------------------------------- economia
RHO = 96.6 / 19.7                  # Parache et al. (2022), sem arredondar (4,904)
L0_H = 60000.0                     # vida de referência (ESTIMATIVA, sem fonte)
CAPEX_USD_POR_KW = 1400.0          # ESTIMATIVA, sem fonte
CAMBIO_BRL_USD = 5.5               # ESTIMATIVA
FRACAO_CAPEX_AFETADO = 1.0         # 1,0 = equipamento inteiro (como no TCC); 0,4 = só o stack
TARIFA_ENERGIA_BRL_KWH = 0.30      # ESTIMATIVA
EXPOENTES_DANO = (1.0, 0.5, 2.0)   # dano proporcional, raiz e quadrado do ripple que sobra
FH_CENARIOS = (0.10, 0.50, 1.00)   # cenários de exposição do TCC


# ---------------------------------------------------------------- filtro de filme e módulo de monitoramento
# O filtro (capacitor de filme, sempre ligado) e o módulo (ESP32 + ADC + dois sensores) são a solução final.
UNIDADES_FILTRO = 5                # unidades de 1 mF por módulo: dimensionado para remover 80% (etapa b)
PRECO_MODULO_BRL = 28000.0         # ESTIMATIVA: módulo por stack, dominado por 2 sensores de 4 kA (docs/projeto_sistema.md)
VIDA_MODULO_ANOS = 10.0            # ESTIMATIVA: vida da eletrônica do módulo

# Detector clássico (Goertzel, algoritmo que mede a energia de uma frequência só)
GOERTZEL_F_HZ = F_CHAVEAMENTO_HZ
GOERTZEL_TOL_FREQ = 0.02           # o banco de frequências cobre f0 ± 2% (mesma variação da base de dados)
GOERTZEL_MARGEM_BINS = 2           # bins extras além da tolerância
GOERTZEL_JANELAS_MEDIA = 4         # média de 4 janelas (200 ms)

# Dois sensores: um antes e um depois do filtro
SENSOR_ERRO_GANHO_ENTRE = 0.005    # ESTIMATIVA: diferença de ganho entre os dois sensores (desvio padrão)
SENSOR_DERIVA_GANHO_ANO = 0.001    # ESTIMATIVA: deriva relativa do ganho entre os sensores por ano
INCERTEZA_Z_STACK = 0.20           # ESTIMATIVA: erro (desvio padrão) da impedância do stack usada na inversão
INCERTEZA_ESR_FILTRO = 0.20        # ESTIMATIVA: erro da ESR do filtro usada na inversão
RIPPLE_MIN_ATENUACAO_PP = 0.02     # só estima a atenuação com ripple antes do filtro acima disto (relação sinal-ruído)
TAU_ATENUACAO_S = 3600.0           # constante de tempo da média móvel da atenuação (1 h)

# Alertas do filtro (ESTIMATIVA). Critério de fim de vida: perda de 5% da capacitância
# (ESREL 2025 P7728; Wang e Blaabjerg, IEEE TIA 2014: a conferir, ver pesquisa_pendente.md)
C_AVISO_FRACAO = 0.97
C_TROCA_FRACAO = 0.95
C_HISTERESE_FRACAO = 0.005         # o alerta só some se a capacitância voltar acima do limite + 0,5%
ALERTA_CONFIRMACOES = 6            # estimativas seguidas abaixo do limite (cada uma é de TAU_ATENUACAO_S/6)
T_REARME_S = 600.0                 # tempo em modo mínimo ou espera antes de tentar voltar à operação normal
K_TABELA_FIRMWARE = 65             # pontos da tabela atenuação x capacitância que vai para o firmware

# Envelhecimento do capacitor de filme (ESTIMATIVA): perda(t) = PERDA_NO_EOL (t / T_EOL)^EXPOENTE
PERDA_C_NO_EOL = 0.05
T_EOL_ANOS = 5.0                   # idade em que a perda chega ao critério de fim de vida (estresse térmico alto)
T_EOL_VARREDURA_ANOS = (3.0, 5.0, 10.0)
EXPOENTE_ENVELHECIMENTO = 2.0      # perda acelerada com o tempo
ATRASO_TROCA_DIAS = 30.0           # tempo entre o alerta de troca e a troca do filtro

# Decisão no sol fraco (ESTIMATIVA)
POLITICA_SOL_FRACO = "espera"      # "manter", "minimo" ou "espera"
DANO_NO_MODO_MINIMO = 0.5          # fração do dano de ripple que permanece no modo de corrente mínima (hipótese)
PRECO_H2_BRL_KG = 22.0             # ESTIMATIVA: US$ 4/kg a câmbio 5,5
HORIZONTE_ANOS = 15.0              # horizonte da comparação de cenários de envelhecimento
ANO_DEMO_IDADE_INICIAL_ANOS = 2.2  # o ano de demonstração do app começa nesta idade do filtro
ANO_DEMO_T_EOL_ANOS = 3.0          # e usa o envelhecimento mais rápido da varredura, para mostrar aviso e troca

# ---------------------------------------------------------------- estimativas e públicos (para o JSON e os testes)
PUBLICO = {"POTENCIA_PLANTA_W", "H2_KG_H", "FARADAY_C_MOL", "MASSA_MOLAR_H2_G_MOL", "RHO"}
ESTIMATIVA = {
    "J_A_CM2", "AREA_CELULA_CM2", "V_ATIVACAO_V", "R_AREA_OHM_CM2", "HFR_AREA_OHM_CM2", "M_MODULOS",
    "F_CHAVEAMENTO_HZ", "V_ENTRADA_V", "L_BUCK_H", "R_L_BUCK_OHM", "R_CABO_OHM", "L_CABO_H",
    "P_MIN_OPERACAO_PU", "TOL_L_BUCK",
    "C_CELULA_SC_F", "ESR_CELULA_SC_OHM", "ESL_CELULA_SC_H", "ESR_MULT_10KHZ", "V_TRAB_CELULA_V",
    "FUGA_CELULA_SC_A", "BALANCEAMENTO_R_OHM", "L_LIGACAO_BANCO_H", "STRINGS_BASE",
    "PRECO_CELULA_SC_BRL", "VOLUME_CELULA_SC_L",
    "C_UNIDADE_FILME_F", "ESR_UNIDADE_FILME_OHM", "ESL_UNIDADE_FILME_H", "L_LIGACAO_FILME_H",
    "UNIDADES_FILME_BASE", "PRECO_FILME_BRL_POR_UF", "DENSIDADE_ENERGIA_FILME_J_L", "MARGEM_TENSAO_FILME",
    "L_INDUTOR_BASE_H", "R_DC_BASE_OHM", "R_DC_POR_UH_OHM", "DENSIDADE_ENERGIA_INDUTOR_J_L",
    "PRECO_INDUTOR_BRL_POR_J",
    "CUSTO_MANOBRA_BRL", "DELTA_V_ESPERA_V",
    "SENSOR_BANDA_HZ", "SENSOR_RUIDO_PU", "SENSOR_ERRO_GANHO", "ADC_BITS", "ADC_FAIXA_PU",
    "LIMITE_DANO_PP", "LIMITE_CRITICO_PP", "AMP_BASE_PP_LF", "DERIVA_LENTA_PU", "DEGRAU_PU",
    "NASCER_SOL_H", "POR_SOL_H", "EXPOENTE_PERFIL", "PV_POTENCIA_PICO_W", "PV_EFICIENCIA",
    "UNIDADES_FILTRO", "PRECO_MODULO_BRL", "VIDA_MODULO_ANOS", "SENSOR_ERRO_GANHO_ENTRE", "SENSOR_DERIVA_GANHO_ANO",
    "INCERTEZA_Z_STACK", "INCERTEZA_ESR_FILTRO", "C_AVISO_FRACAO", "C_TROCA_FRACAO", "PERDA_C_NO_EOL",
    "T_EOL_ANOS", "EXPOENTE_ENVELHECIMENTO", "ATRASO_TROCA_DIAS", "DANO_NO_MODO_MINIMO", "PRECO_H2_BRL_KG",
    "ANO_DEMO_IDADE_INICIAL_ANOS", "ANO_DEMO_T_EOL_ANOS", "T_REARME_S",
    "L0_H", "CAPEX_USD_POR_KW", "CAMBIO_BRL_USD", "FRACAO_CAPEX_AFETADO", "TARIFA_ENERGIA_BRL_KWH",
}


def tipo(nome: str) -> str:
    """'publico', 'estimativa' ou 'parametro' (escolha de projeto da simulação)."""
    if nome in PUBLICO:
        return "publico"
    if nome in ESTIMATIVA:
        return "estimativa"
    return "parametro"

# Ramos de correção multirressonante (pedido do Igor, 12/12/2026; ver docs/superpowers/specs/2026-12-11-ia-controle-design.md)
CORRECAO_RAMOS_HZ = (120.0, 300.0, 1000.0, 10000.0)  # frequências das classes de corrente (exemplo de projeto)
CORRECAO_L_H = 1e-3                 # indutância de cada ramo (exemplo, não calibrado); C sai da ressonância
CORRECAO_JANELAS_LIGA = 3           # janelas seguidas acima do limite para ligar o ramo (exemplo)
CORRECAO_JANELAS_DESLIGA = 3        # janelas seguidas abaixo do limite para desligar o ramo (exemplo)
CORRECAO_R_OHM = 0.01               # resistência série de cada ramo (exemplo, não calibrado)
CORRECAO_R_CARGA_OHM = 1.0          # impedância do eletrolisador para o ripple, em paralelo com os ramos (exemplo)
