# Anotações do brainstorm

Written for: uso do Igor, para decidir antes de escrever o plano final. Este arquivo vira `docs/plano.md` no fim do brainstorm.

Todos os valores marcados como **estimativa** vão para `config.py` com varredura. Nenhum deles é resultado de simulação.

## 1. Decisões tomadas até aqui

1. Planta de referência: piloto da EDP no Porto do Pecém (CE). Dados públicos: eletrolisador PEM de 1,25 MW, modular; 22,3 kg/h de H2 (250 Nm³/h); pureza 99,999%; saída a 40 barg; usina solar dedicada de 3 MWp. Fonte: apresentação da EDP no GESEL/UFRJ (2023).
2. A planta da Petrobras em Alto do Rodrigues (RN, 2 MW, 2,5 MWp) é só contexto no texto. Não informa a tecnologia do eletrolisador.
3. Tensão do stack e número de células: estimativas, com dois caminhos (ver seção 3). Recomendação: caminho 2.
4. O banco é redimensionado para a tensão do stack, não mais para 24 V.
5. Classe mista: 10 kHz + 120 Hz.
6. Três classificadores: SVM, floresta aleatória e regra por limiar.
7. Nove características (não sete).
8. Modo de corrente mínima (objetivo c): opcional no código, até a orientadora confirmar.
9. **Caminho 2 adotado** para o stack: módulos em paralelo, m = 4 como base, varrido em {2, 4, 8}.
10. **Passivo é o caminho principal** do TCC. O filtro ativo fica como comparação. Exigências do modo passivo que entram no modelo:
    - layout de baixa indutância (banco eletricamente perto do stack), com L_cabo varrido;
    - pré-carga para limitar o surto a cerca de 4 kA (resistor ou conversor limitador);
    - ESL por célula varrido de 5 a 20 nH;
    - reserva de energia para eventos lentos declarada como nula no modo passivo.

## 2. Conferência dos dados da planta

- Vazão molar: 22.300 g/h ÷ 2,016 g/mol = 11.062 mol/h = **3,07 mol/s**.
- Corrente total "por célula" (soma de N × I): 2 × F × n = 2 × 96.485 × 3,07 ≈ **593 kA** (produto de número de células pela corrente de cada célula).
- Tensão média implícita por célula: 1.250 kW ÷ 593 kA ≈ **2,1 V**. Esse valor inclui auxiliares (bombas, compressor, retificador). A célula em si fica perto de 1,8 a 2,0 V. Os números são coerentes.
- Relação que fixa a escala: **N × m × I = 593 kA**, onde N é o número de células em série por stack, m é o número de stacks em paralelo e I é a corrente por célula. A densidade de corrente J e a área ativa A definem I = J × A.

## 3. Estimativas da escala (config.py)

| Parâmetro | Base | Varredura | Onde buscar |
|---|---|---|---|
| Densidade de corrente J | 2,0 A/cm² | 1,0 a 2,5 | Carmo et al. (2013) |
| Área ativa por célula | 2.000 cm² | 1.000 a 2.000 | Fabricantes |
| Corrente por célula I = J × A | 4.000 A | derivado | derivado |
| Tensão por célula V_c | 1,9 V | 1,8 a 2,1 | Carmo et al. (2013) |
| HFR por área | 0,1 Ω·cm² | 0,05 a 0,2 | Shiva Kumar e Himabindu (2019); Wallnöfer-Ogris et al. (2024) |
| Número de stacks em paralelo m | 4 | 2, 4, 8 | Apresentação da EDP; contato com a empresa |

Número total de células: 593.000 ÷ 4.000 = **148 células**.

### Caminhos para a tensão do stack

**Caminho 1: stack único.** m = 1, N = 148, V_stack ≈ 281 V, I = 4 kA, cerca de 1,1 MW num stack só.
- Prós: um número só, simples de explicar.
- Contras: um stack de cerca de 150 células com 4 kA é pouco comum e não combina com "modular".

**Caminho 2: módulos em paralelo.** m = 4, N = 37, V_stack ≈ 70 V (faixa de 67 a 78 V com V_c de 1,8 a 2,1 V), cerca de 280 kW por módulo.
- Prós: combina com "modular"; tensão de dezenas de volts, que facilita o banco e a pré-carga; cada célula do banco fica perto de 2 V.
- Contras: depende de m, que não é público; mais parâmetros para varrer.

**Recomendação: caminho 2, com m varrido em {2, 4, 8}.** Valores derivados: m = 2 dá N = 74 e V ≈ 141 V; m = 8 dá N = 19 e V ≈ 36 V (152 células, aproximação por arredondamento).

Motivo principal: a apresentação da EDP fala em planta modular, e um stack único de 4 kA com cerca de 150 células é pouco provável. Se a EDP informar a configuração real, o valor de m é trocado no config.py sem mudar o código.

## 4. Banco de supercapacitores na escala (caminho 2, m = 4, base)

No modo passivo, o banco fica em paralelo com o stack. Então a tensão do banco é a do stack.

- **Células em série:** n_b = N = 37. Cada célula do banco vê 1,8 a 2,1 V, dentro dos 2,5 V de trabalho.
- **Capacitância por string:** 3.000 F ÷ 37 = 81 F. Com p strings em paralelo, C_total = 81 × p F.
- **ESR por string:** 37 × 0,29 mΩ = 10,7 mΩ. O valor de 0,29 mΩ por célula é exemplo do TCC, sem fonte. ESR total do banco = 10,7 ÷ p.
- **ESL por string:** 37 × ESL_célula. O TCC não dá ESL. Varredura de 5 a 20 nH por célula, o que dá 0,19 a 0,74 µH por string. Esse é o parâmetro de maior incerteza no modo passivo.
- **Energia por string (V = 70,3 V):** ½ × 81 × 70,3² ≈ 200 kJ ≈ **56 Wh**.
- **Energia útil para reserva:**
  - Passivo: **quase zero** para eventos lentos. A tensão do banco é fixada pelo stack, então não há como retirar energia sem conversor.
  - Ativo (com conversor): entre 66,6 V e 92,5 V (2,5 V por célula), ½ × 81 × (92,5² − 66,6²) ≈ 167 kJ ≈ **46 Wh por string**.

### Divisor de corrente em 10 kHz

Zc = ESR_banco + jωL_banco, com X ≈ ωL.

Zel = R_HFR + jωL_cabo, com:
- R_HFR do stack = 0,1 Ω·cm² ÷ 2.000 cm² × 37 = **1,85 mΩ** (estimativa);
- L_cabo: 0,05 µH (X = 3,1 mΩ), 0,2 µH (X = 12,6 mΩ) ou 1 µH (X = 62,8 mΩ). Valor base: 0,2 µH.

Zc de uma string em 10 kHz (ESL base = 10 nH por célula): 10,7 + j23,2 mΩ.

Fração que chega ao eletrolisador: |Zc_total / (Zc_total + Zel)|. Remoção do ripple: r = 1 − essa fração. Valores abaixo são **de exemplo, calculados à mão**, para mostrar a sensibilidade. Não são resultado de simulação.

| Strings em paralelo p | Fração que chega ao eletrolisador | r (ripple removido) |
|---|---|---|
| 1 | 0,67 | ≈ 33% |
| 4 | 0,34 | ≈ 66% |
| 8 | 0,20 | ≈ 80% |
| 16 | 0,11 | ≈ 89% |

Sensibilidade com p = 4: L_cabo de 0,05 µH dá r ≈ 36%; L_cabo de 1 µH dá r ≈ 91%.

**Conclusão de engenharia:** o resultado depende mais da indutância da ligação (cabo, barramento e ESL) do que do valor do ESR. Isso vira uma exigência de layout: o banco precisa ficar eletricamente perto do stack. Essa conclusão não está no TCC e deve entrar na seção de modelo.

### Custo estimado do banco (p = 4, 148 células de 3.000 F)

- Preço por célula: estimativa de US$ 50 a 300. **Não pesquisado.**
- Subtotal das células: US$ 7,4 mil a 44 mil.
- Conversão com câmbio estimado de R$ 5,5 por US$ (a confirmar): **R$ 41 mil a 245 mil** só nas células.
- Não estimados ainda: balanceamento, pré-carga, chave, cabos, sensores e instalação. Esses itens vão aumentar o total.

### Surto ao conectar (modo passivo, banco descarregado)

- Resistência do circuito: R_banco (10,7 ÷ 4 = 2,7 mΩ) + R_stack CC (limite inferior: 1,85 mΩ) + cabo CC (estimativa: 0,5 mΩ) ≈ 5,0 mΩ.
- Corrente de surto: 70,3 V ÷ 5,0 mΩ ≈ **14 kA**. É limite inferior, porque a resistência CC do stack é maior que a HFR. Isso é cerca de 3,5 vezes a corrente nominal do stack (4 kA).
- Para limitar a 4 kA é preciso um resistor de pré-carga de cerca de 12,6 mΩ. Energia dissipada na pré-carga: ½ × 324 F × 70,3² ≈ 800 kJ. Constante de tempo: 0,0176 × 324 ≈ 5,7 s. Potência de pico: 70,3 V ÷ 0,0176 Ω ≈ 281 kW.
- Alternativa ativa: pré-carga por conversor com limite de corrente. Entra na comparação de ativo versus passivo.

### Perda por ESR na operação

- Pico do ripple: 20% de 4 kA = 800 A. Parte que vai para o banco (r = 66%): 530 A de pico.
- Valor eficaz do triângulo: 530 ÷ √3 ≈ 306 A.
- Perda no ESR total (2,7 mΩ): 306² × 0,0027 ≈ **250 W**, com ripple de 20%. Valor de exemplo, sensível ao ESR e ao ripple real.

## 5. Correções que o TCC vai precisar

| # | Seção | Problema atual | Correção |
|---|---|---|---|
| C1 | 5.4.2 | Exemplo de 10 células, 24 V, 10 kW | Trocar pelo caminho 2 da planta de referência, ou marcar como exemplo fora de escala |
| C2 | 5.4.2 | "2,4 V por célula, com folga" contradiz o limite de 2,5 V de 6.4.3 | Padronizar em 2,5 V de trabalho |
| C3 | 5.4.2 e 6.4.3 | Banco dimensionado para barramento de 24 V | Dimensionar para a tensão do stack (cerca de 70 V no caminho 2) |
| C4 | 5.5.2 e 6.4.2 | Zel descrito só como HFR mais cabos | Incluir a indutância de cabos e o ESL como fatores dominantes em 10 kHz |
| C5 | 5.5.2 e 6.4.2 | Não diz que o modo passivo não tem reserva de energia para eventos lentos | Acrescentar essa limitação |
| C6 | 6.4.3 | Sem pré-carga nem corrente de surto | Acrescentar o cálculo de surto e a pré-carga |
| C7 | 6.5.2 e 6.5.3 | CAPEX de R$ 500 mil, L0 de 60.000 h e 4.000 h por ano para 10 kW | Trocar pela escala de 1,25 MW, com CAPEX como estimativa e faixa de sensibilidade |
| C8 | 6.5.3 | "43.150 h" | Corrigir para cerca de 43.153 h (ρ = 96,6 ÷ 19,7 = 4,904, sem arredondar). Tabela 3 se mantém até o CAPEX mudar |
| C9 | Tabela 2 e 6.2.1 | Classe 4 com "senoide de baixa frequência" | Trocar por "10 kHz + 120 Hz" |
| C10 | 6.3.1 | "Sete características", mas a sétima tem três faixas | Dizer "nove características" e listar as nove |
| C11 | 6.3.2 | "Pelo menos dois modelos" | Três modelos: SVM, floresta aleatória e regra por limiar |
| C12 | 6.4.1 | Modo de corrente mínima sem decisão | Marcar como opcional, até a orientadora confirmar |
| C13 | 5.1 ou 6.1 | Dados da planta de referência não aparecem | Acrescentar os dados da EDP com citação. Manter Petrobras como contexto |
| C14 | 2 (Problema) | "60% a 80%" sem citação | Citar IRENA (2020) ou Carmo et al. (2013), após conferir |
| C15 | 5.4.2 | ESR de 0,29 mΩ sem fonte | Citar datasheet ou marcar como exemplo |
| C16 | 5.4.4 e 6.4.2 | ESR cresce com a frequência, atribuído a Santhosh e Cvelbar (2024) | Conferir no artigo antes de manter |
| C17 | Referências | EDP sem entrada para a apresentação; Unigel com fonte fraca | Incluir a apresentação da EDP; trocar a fonte da Unigel |
| C18 | 5.3.3 | Unidade da HFR no Parache | Igor vai conferir no artigo (ver pesquisa_pendente) |
| C19 | 6.3.3 | "Não foi identificado equivalente brasileiro" sem registro de busca | Registrar bases, termos e data da busca |

Observação: a Tabela 3 foi conferida. Os valores de d, vida útil e custo batem com CAPEX de R$ 500 mil, L0 de 60.000 h e 4.000 h por ano. Ela deixa de valer quando a escala mudar (C7).

## 6. Decisões sobre o modo seletivo e o ripple real

Cobertura por janela e por tempo dão o mesmo número, porque todas as janelas têm 50 ms. A medida principal é a cobertura por tempo, e a duração dos eventos é o parâmetro que decide o resultado. Na versão 0, os eventos duravam de 4 a 12 janelas (0,2 a 0,6 s). Com atraso de 150 ms (3 janelas), a cobertura seria (D − 0,15) ÷ D: cerca de 25% em 0,2 s e cerca de 75% em 0,6 s. Essa conta explica o 58% sem recorrer a nenhum efeito novo.

11. **Duração dos eventos como parâmetro.** Varredura em config.py, de 0,1 s a 3.600 s, em escala logarítmica. Gráfico principal: cobertura em função da duração, com a curva analítica de (D − atraso) ÷ D sobreposta à simulação. Ponto de corte: a duração a partir da qual o atraso deixa de importar (cobertura acima de 95%, valor a confirmar).

12. **Ripple que muda com o ponto de operação (caminho recomendado: perfil solar real de Pecém, céu limpo).**
    - Fórmula do buck em modo contínuo: ΔI = V_saída × (1 − D) ÷ (L × f), com D = V_saída ÷ V_entrada.
    - Ripple relativo (em pu, ou seja, dividido pela corrente média I = P ÷ V_saída): ΔI ÷ I = V_saída² × (1 − D) ÷ (L × f × P).
    - Consequência física: com o MPPT mantendo a tensão do painel perto de constante, o ΔI absoluto quase não muda, mas o relativo cresce quando a potência cai. Os momentos de maior ripple relativo são o começo e o fim do dia, justamente quando a corrente do eletrolisador é baixa.
    - Os eventos nocivos aparecem sozinhos nas faixas de potência em que o ripple relativo passa do limite. Isso substitui os episódios sorteados.
    - Riscos: em potência baixa o conversor pode entrar em modo descontínuo, e a fórmula deixa de valer. O modelo precisa tratar isso. O stack também tem potência mínima de operação, abaixo da qual ele desliga. Esse ponto liga o objetivo c (modo de corrente mínima) à simulação.

    Caminhos comparados:
    - **A. Perfil solar real de Pecém, céu limpo.** Um dia típico por mês, a partir de dados públicos de irradiância, convertido em potência do campo solar de 3 MWp. Prós: defensável na banca e reproduzível. Contras: exige buscar e citar a fonte, e a conversão de irradiância em potência precisa de um modelo simples.
    - **B. Curva senoidal simplificada.** P(t) = P_máx × sen(π × (t − 6) ÷ 12) entre 6 h e 18 h, com amplitude e forma como parâmetros. Prós: simples, sem dependência externa, fácil de varrer. Contras: não é dado real e deixa de fora a assimetria da manhã e da tarde, que é justamente onde o ripple relativo é maior.
    - **Recomendação: A.** A forma do perfil de potência é o que decide quando o ripple passa do limite. Uma senoide esconde essa assimetria. O perfil real entra como arquivo CSV em `data/`, com fonte citada. A senoide fica como teste de sensibilidade, não como caso principal.

13. **Comparação seletivo × sempre ligado, com custo de manobra.** Além da cobertura, a simulação registra:
    - tempo ligado sem necessidade (horas por dia com o banco conectado sem ripple nocivo);
    - número de manobras por dia (ligar e desligar);
    - energia dissipada na pré-carga por manobra, da ordem de 800 kJ por manobra no caso de 4 strings sem tensão residual. Se o banco ficar com tensão perto da do stack entre as manobras, esse valor cai. Essa relação entra no modelo.

## 7. Cadeia de medição, banco em espera, comparação com LC e layout

Nenhum dos números desta seção é resultado de simulação. São contas analíticas para orientar os experimentos.

### 7.1 Cadeia de medição antes do classificador

Efeitos a medir, um de cada vez, sobre a mesma base de sinais:
- banda do sensor de efeito Hall: 100 kHz e 200 kHz (valor exato a confirmar no datasheet);
- ruído do sensor: de 0,1% a 1% do valor médio (1 pu), RMS;
- erro de ganho: de 0,5% a 2%;
- resolução do ADC: 10, 12, 14 e 16 bits, com faixa de ±2 pu;
- taxa de amostragem: 200 kHz (base) e 100 kHz (teste de aliasing).

Contas de ordem de grandeza:
- **SNR de quantização de um ripple de 2% pico a pico** (pico de 0,01 pu, triângulo, faixa de ±2 pu): 10 bits ≈ 14 dB; 12 bits ≈ 26 dB; 16 bits ≈ 50 dB.
- **Harmônica de 3ª ordem do triângulo** (1/9 da fundamental) com ripple de 2%: pico de 0,0011 pu. Com 12 bits, o LSB é de 0,00098 pu, ou seja, a 3ª harmônica fica no nível do ruído de quantização. Com 16 bits, ela vale cerca de 18 LSB. **Conclusão: a razão H3/H1 precisa de pelo menos 14 a 16 bits para o ripple de 2%.** A amplitude sozinha aguenta 12 bits.
- **Ruído do sensor:** ruído de 0,5% pu RMS é da mesma ordem do ripple de 2% pp (0,58% RMS). Nesse caso a classe de 2% fica no limite do que se separa. O ruído do sensor provavelmente pesa mais que o ADC.
- **Erro de ganho:** desloca a amplitude relativa em exatamente o mesmo percentual, e não mexe nas razões de forma (H3/H1, fator de crista). Hipótese a testar: a regra por limiar de amplitude sofre mais com erro de ganho que o SVM com características em razão.

**ESP32, avaliação:** o ADC interno do ESP32 tem resolução nominal de 12 bits, mas a resolução efetiva é menor, e a linearidade é fraca. Pela conta acima, ele não sustenta a razão H3/H1 para ripple de 2%. Um protótipo com ADC externo de 16 bits e pelo menos 200 mil amostras por segundo (verificar famílias como AD7606 ou ADS8688 no datasheet) pode ser lido pelo ESP32. A FFT de 10.000 amostras a cada 50 ms precisa ser medida no hardware, porque o cálculo pode não caber no intervalo. **Veredito provisório:** ESP32 só como processador, com ADC dedicado de 16 bits. Não serve com o ADC interno.

### 7.2 Banco em espera pré-carregado

Configuração: o banco fica mantido em ΔV ≤ 0,5 V com relação ao stack, por um resistor de pré-carga de 12,6 mΩ. A chave principal, em paralelo com esse resistor, fecha só na hora da ligação. Resistência do laço: R_loop ≈ 5,0 mΩ (banco 2,7 mΩ + stack 1,85 mΩ + cabo 0,5 mΩ).

- **Corrente na manobra:** I = ΔV ÷ R_loop. Com ΔV = 0,5 V, dá 100 A. Com ΔV = 0,1 V, dá 20 A. Sem espera, o surto seria de 14 kA. Isso equivale a 2,5% ou 0,5% da corrente nominal do stack (4 kA).
- **Energia por manobra:** ½ × 324 × 0,5² ≈ 40 J, contra 800 kJ sem espera.
- **Perda contínua:**
  - corrente de fuga: 1 mA por célula (faixa de 0,1 a 1 mA, a verificar no datasheet). **Correção (20/11/2026):** em um string em série a mesma corrente atravessa todas as células, então a fuga é de 1 mA por string, e não por célula. Com 4 strings e 70,3 V, a potência é 70,3 V × 4 mA ≈ **0,28 W** (0,03 W com 0,1 mA). A primeira versão desta seção multiplicava por 148 células e dava 10 W, o que estava errado;
  - balanceamento, com resistor de 1 kΩ por célula (exemplo): 1,9² ÷ 1.000 = 3,6 mW por célula, ou **0,5 W** no total;
  - resistor de pré-carga: só a corrente de fuga passa por ele, e a perda é desprezível (cerca de 0,3 mW).
- **Recarga periódica:** a fuga faz o banco perder tensão em relação ao stack. Cada célula perde tensão a 1 mA ÷ 3.000 F ≈ 0,33 µV/s, e o string de 37 células perde cerca de 12 µV/s (correção: a conta anterior usava 37 mA por string, errada por um fator de 37). Com o balanceamento a deriva sobe para cerca de 35 µV/s, e o banco isolado levaria cerca de 4 horas para se afastar 0,5 V do stack. A recarga é rara. **A recarga precisa acontecer com a chave principal aberta e o banco isolado**, para que o ripple nunca passe pelo resistor de pré-carga.
- **Perda total contínua:** da ordem de 0,8 W (fuga mais balanceamento; o código dá 0,82 W por módulo). Para comparação, a perda por ESR com ripple de 20% é de cerca de 250 W, quando o banco está conectado.
- **Exigência extra:** é preciso medir a tensão do stack e a do banco. Sem isso, a espera não sabe quando recarregar.

### 7.3 Comparação com o filtro convencional (resposta à banca: "por que não só um indutor?")

- **O modelo atual não responde a essa pergunta.** Com o conversor como fonte de corrente ideal, um indutor em série com o stack não reduz o ripple de corrente, porque não há derivação para desviar a corrente. Nesse modelo, a resposta seria "o indutor não faz nada", o que é pouco convincente.
- **O conversor real é uma tensão chaveada atrás do indutor do buck.** Nesse caso, um indutor em série funciona como passa-baixa. Essa diferença decide a resposta à banca, e fica como decisão para a próxima pergunta.
- **Filtro convencional equivalente:** indutor e capacitor de filme em derivação, dimensionados para a mesma atenuação. Exemplo para atenuação de 10× em 10 kHz: frequência de corte f0 = 10 kHz ÷ √10 ≈ 3,16 kHz, e LC = 1 ÷ (2πf0)² ≈ 2,5 × 10⁻⁹ s². Pares equivalentes:
  - 2,5 µH com 1 mF;
  - 10 µH com 253 µF;
  - 100 µH com 25 µF.
  - O indutor precisa conduzir 4 kA em corrente contínua sem saturar, o que pesa no custo e no volume. Custo e volume ainda não estão pesquisados.
- **Comparação justa:** mesma redução de ripple (r) no mesmo ponto de operação, medindo custo, volume, perda e tempo de atuação.
- **Ponto importante para a banca:** a capacitância do banco (324 F) é enorme, mas em 10 kHz a impedância é dominada por ESR e ESL, não pela capacitância. Então o banco não é um filtro LC clássico. Ele é um ramo de derivação R-L. Um capacitor de filme também tem ESR e ESL baixos. A vantagem do banco em 10 kHz depende desses dois parâmetros, e precisa ser testada. A vantagem sobre o filme pode não existir.

### 7.4 Separação das indutâncias e exigências de layout (correção)

**Correção:** eu tinha escrito que o banco deve ficar perto do stack. Isso está errado. O modelo é: conversor → nó de ligação (onde o banco se conecta) → cabo com indutância L_cabo → stack. Então:

- **L_banco** (indutância do banco e da ligação até o nó) deve ser **pequena**. Conta de base: ESL de 10 nH por célula × 37 células ÷ 4 strings = 92 nH. Em 10 kHz, isso dá ωL ≈ 5,8 mΩ, maior que o ESR de 2,7 mΩ. Ou seja, o ESL do banco pesa mais que o ESR. Meta: 20 a 30 nH no total. Exigência: banco em barramento curto e largo, com as strings em paralelo próximas ao nó.
- **L_caminho** (cabo do nó até o stack) é o que faz o banco desviar o ripple. Não se reduz esse valor sem dimensionar. Ele é varrido no modelo. Exigência: o cabo é parte do projeto, com indutância conhecida e medida, e não um detalhe de instalação.

Consequência: as duas exigências são opostas. Uma pede indutância pequena perto do banco, e a outra pede indutância suficiente no caminho até o stack. O layout real precisa resolver essa tensão.

## 8. Decisões que entram no plano (confirmadas pelo Igor)

- Cadeia de medição: efeitos medidos um de cada vez, com ESP32 só com ADC externo.
- Classificador: validação deixando de fora faixas de potência, com formas de onda do buck.
- Placar principal: vantagem sobre a regra simples nas condições difíceis (faixa de potência não vista, sensor com ruído, sinal misto).
- Espaço no código para ler CSV de corrente medida (sem dados agora).
- Banco em espera pré-carregado, com perdas e surto calculados (seção 7.2).
- Comparação com filtro convencional obrigatória (seção 7.3).
- Modo de corrente mínima ligado ao objetivo c, via potência mínima do stack.

## 9. Modelo do conversor, números refeitos e atuadores trocáveis

Contas à mão, só como exemplo. Nada disto é resultado de simulação.

### 9.1 Modelo adotado

- **Principal: domínio da frequência.** A chave gera uma onda quadrada de 0 a V_in com razão cíclica D. A harmônica n tem amplitude V_n = (2 × V_in ÷ (n × π)) × sen(n × π × D). A fonte está atrás de Z_L = R_L + jω × L_buck. No nó ficam, em paralelo, o ramo do atuador (Zc) e o ramo do stack (Zel = cabo + HFR). A corrente no stack em cada harmônica é I_n = V_n ÷ (Z_L + Z_par) × Zc ÷ (Zc + Zel), com Z_par = Zc em paralelo com Zel. Soma-se por FFT inversa até 100 kHz (metade da taxa de 200 kHz).
- **Fração que chega ao stack, comparada com o caso sem atuador:** Zc × (Z_L + Zel) ÷ (Z_L × Zc + Z_L × Zel + Zc × Zel).
- **Casos limites que servem de teste:** L_buck muito grande recupera a fonte de corrente ideal (Zc ÷ (Zc + Zel)). Zc muito grande recupera "sem atuador".
- **Validação no tempo, um caso só:** simulação do mesmo circuito num simulador de circuitos gratuito. Recomendação: **ngspice**, que é livre, roda em linha de comando e pode ser chamado pelo Python, o que torna a conferência reproduzível. **LTspice** é gratuito e tem interface gráfica, útil para mostrar o circuito e a forma de onda na banca. Os dois podem rodar a mesma netlist. Compara-se a amplitude da fundamental (10 kHz) e da 3ª harmônica com o modelo em frequência. A tolerância será definida no teste (sugestão: 2%, a confirmar).

### 9.2 Números refeitos

Base: p = 4 strings, ESL de 10 nH por célula, L_cabo de 0,2 µH, HFR de 1,85 mΩ, ESR de 10,7 mΩ por string. L_buck base de 8,75 µH, estimativa que vem de um ripple de 10% pico a pico de 4 kA, com D = 0,5 e 10 kHz.

| Modelo da fonte | Fração que chega ao stack | Ripple removido |
|---|---|---|
| Corrente ideal | 0,337 | ≈ 66,3% |
| L_buck = 8,75 µH | 0,342 | ≈ 65,8% |
| L_buck = 4,4 µH | 0,347 | ≈ 65,2% |
| L_buck = 1 µH | 0,380 | ≈ 62,0% |
| L_buck = 0,1 µH | 0,613 | ≈ 38,7% |

Variando o número de strings (L_buck = 8,75 µH): p = 1 dá ≈ 32%; p = 4 dá ≈ 66%; p = 8 dá ≈ 79%.

**Conclusão:** com L_buck acima de cerca de 1 µH, o modelo de tensão chaveada fica a menos de 5 pontos percentuais do modelo de fonte de corrente ideal. Isso acontece porque a impedância do indutor em 10 kHz (cerca de 0,55 Ω) é muito maior que a da rede de miliohms. Os números da seção 4 se mantêm. A diferença só aparece com L_buck muito pequeno.

### 9.3 Só um indutor (a pergunta da banca)

No modelo de tensão chaveada, um indutor L_f em série com o stack reduz o ripple. A razão é |Z_L + Zel| ÷ |Z_L + Z_f + Zel|.
- L_f = 1 µH: remove ≈ 10%.
- L_f = 10 µH: remove ≈ 53%.
- L_f ≈ 17,6 µH: remove ≈ 66%, igual ao banco de 4 strings.

Como L_buck é 8,75 µH, remover 66% equivale a **triplicar o indutor do buck**, já que o ripple varia com 1 ÷ (L × f). A energia guardada seria ½ × L × I² ≈ 140 J a 4 kA. Perda em CC (I² × R_dc), tamanho e custo precisam ser pesquisados. A resposta honesta à banca é que a vantagem do banco sobre o indutor precisa aparecer na simulação, e pode não aparecer. Mudar a frequência de chaveamento também reduziria o ripple, mas mudaria a frequência da classe nociva, e só há dado experimental em 10 kHz.

### 9.4 Capacitor de filme

O ramo de filme em 10 kHz tem Z = ESR_f + j × (ω × ESL_f − 1 ÷ (ω × C_f)). Para uma reatância capacitiva de 2 a 8 mΩ, C_f vale de 2 a 8 mF. Preço e volume ainda não foram pesquisados.

### 9.5 Atuadores trocáveis e quando a ligação seletiva faz sentido

Os cinco atuadores a comparar: (1) banco de supercapacitores passivo; (2) banco de capacitores de filme; (3) filtro convencional (indutor, com ou sem capacitor); (4) híbrido, com filme para 10 kHz e supercapacitor atrás de conversor para eventos lentos; (5) filtro ativo.

Critério para a ligação seletiva: **compensa quando** custo por hora ligado × horas sem ripple nocivo **>** manobras × custo por manobra + cobertura perdida × custo do dano. O custo por hora ligado inclui perdas e desgaste.

Hipóteses por atuador, ainda sem teste:
1. **Supercapacitor passivo:** perda por ESR enquanto há ripple, e manobra barata com o banco em espera. O seletivo pode compensar.
2. **Filme:** perdas baixas e sem desgaste relevante. É provável que sempre ligado vença.
3. **Indutor em série:** perde por I² × R_dc o tempo todo e causa queda de tensão. Para ser seletivo, precisa de um desvio por contator. Pode compensar.
4. **Híbrido:** filme sempre ligado. O supercapacitor atrás do conversor liga só nos eventos lentos.
5. **Filtro ativo:** o conversor tem perdas fixas enquanto está ligado. Compensa se houver perdas em vazio.
