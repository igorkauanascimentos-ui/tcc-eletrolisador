# RESULTADOS E DISCUSSÃO (rascunho)

> Rascunho para o Igor revisar e passar para o Word. Todos os números saíram da simulação (`python rodar.py`, semente fixa 20261120), registrados em `resultados/resultados.json`, `resultados/tabelas/` e `resultados/figuras/`. Onde o valor depende de uma estimativa, o texto diz. Nada aqui foi validado em bancada: os resultados valem para o modelo e para os parâmetros adotados. Os trechos "PRECISA SER SIMULADO" do projeto são respondidos na seção 7.9.

> **Atualização de 22/11/2026 (novo foco).** As seções 7.11 a 7.17 respondem ao novo foco: filtro de capacitor de filme sempre ligado, módulo com dois sensores, detector de Goertzel, envelhecimento, decisão no sol fraco e prejuízo evitado. As seções 7.1 a 7.10 continuam valendo como comparação entre atuadores. O capítulo "Projeto do sistema" está em `docs/projeto_sistema.md`. O supercapacitor deixa de ser a solução principal e é uma das opções comparadas.

## 7.1 Planta de referência e parâmetros

A planta de referência é o piloto da EDP no Porto do Pecém (CE): eletrolisador PEM (membrana de troca protônica) de 1,25 MW, modular, com produção de 22,3 kg de H2 por hora (EDP, 2023). Esses são os únicos dados públicos usados. Os demais valores (número de células, tensão do stack, HFR, indutor do conversor, perfil de potência) são **estimativas** e estão marcados como tal no arquivo `config.py` (Tabela 5).

Da vazão de hidrogênio, a lei de Faraday (relação entre corrente e quantidade de gás produzido) dá um produto de 593 kA entre o número de células e a corrente de cada uma. Com a potência de 1,25 MW, isso corresponde a cerca de 2,1 V por célula, valor que inclui os equipamentos auxiliares e é coerente com uma célula de 1,8 a 2,0 V. Adotando como estimativa uma corrente de 4 kA por célula (2 A/cm² em 2.000 cm²), a planta teria 148 células. Dividindo em 4 módulos em paralelo, cada módulo teria 37 células em série, tensão nominal de cerca de 70,3 V e potência de cerca de 281 kW (estimativa). Variando o número de módulos, a tensão do stack passa a 140,6 V com 2 módulos e a 36,1 V com 8 módulos.

Tabela 5 – Parâmetros estimados da planta e do circuito (ver `resultados/tabelas/tab05_parametros_estimados.md`)

Fonte: elaborado pelo autor, com dados públicos de EDP (2023) e estimativas a confirmar.

## 7.2 Modelo do conversor e verificação no tempo

O conversor foi modelado como uma tensão chaveada (onda quadrada de 0 a V_in com razão cíclica D) atrás do indutor do buck, e o circuito foi resolvido no domínio da frequência, harmônica por harmônica, até 100 kHz (metade da taxa de amostragem). Como verificação independente, as mesmas equações foram resolvidas no tempo, sem usar impedâncias complexas, em regime periódico. Para o caso do supercapacitor no ponto nominal, a corrente do stack obtida nos dois métodos difere em menos de 0,0002% na fundamental de 10 kHz e na terceira harmônica (Figura 7). O modelo também reproduz a fórmula clássica do buck, ΔI = V_saída·(1 − D)/(L·f), com diferença de cerca de 1,5% em três pontos de potência (0,3, 0,6 e 1,0 pu).

Figura 7 – Verificação no tempo do modelo em frequência (`fig07_verificacao_no_tempo.png`)

Fonte: elaborado pelo autor.

## 7.3 Ripple ao longo do dia

Com o perfil simplificado de céu limpo (estimativa, sem dados reais de Pecém), o eletrolisador opera cerca de 11,1 h por dia, ou cerca de 4.045 h por ano. O ripple relativo no stack varia de 3,9% da média, na potência nominal, a 15,9%, na potência mínima de operação de 0,2 pu (estimativa). Isso acontece porque o ripple absoluto do buck quase não depende da potência, enquanto a corrente média cai. Com o limite de dano de 10% pico a pico (estimativa, hipótese de trabalho), os eventos nocivos aparecem sozinhos nas rampas do nascer e do pôr do sol: 0,63 h por dia no total, ou f_h = 5,7% do tempo de operação (Figura 1). O modo descontínuo do conversor não ocorre nessa faixa.

O f_h depende do limite de dano: 21,4% com limite de 5%; 9,3% com 8%; 5,7% com 10%; 0,6% com 15%; e zero com 20%. Ele também depende do perfil de potência, que é estimado.

Figura 1 – Potência de um dia e ripple relativo no stack (`fig01_perfil_dia_ripple.png`)

Fonte: elaborado pelo autor, com perfil de potência estimado.

## 7.4 Classificação do ripple

Foram geradas 10.000 janelas de 50 ms (2.000 por classe), amostradas a 200 kHz, com as cinco classes da Tabela 2: estável, triangular de 10 kHz, triangular de 1 kHz, senoidal de 300 Hz e misto (10 kHz mais 120 Hz). As classes de 10 kHz usam a forma de onda do modelo do buck no ponto de operação, e a amplitude de todas as classes cresce com 1/P. Foram extraídas 9 características (amplitude relativa, RMS da parte alternada, frequência dominante, centroide espectral, razão da terceira harmônica pela fundamental, fator de crista e a fração de energia em três faixas). Foram comparados o SVM com kernel RBF, a floresta aleatória e uma regra simples por limiar (frequência dominante perto de 10 kHz e amplitude acima de um limite ajustado no treino). A decisão "nocivo" exige tipo nocivo (classe 1 ou 4) e ripple de alta frequência estimado acima de 10%.

**Teste padrão (divisão 70/15/15, como na versão 0).** O SVM e a floresta acertam o tipo das janelas em 100%. Para a decisão "nocivo", os dois têm F1 de 0,921 (precisão de 0,854 e revocação de 1,000), contra 0,689 da regra simples (Tabela 6). A precisão de 0,854 vem de janelas com ripple muito perto do limite de 10%, em que a amplitude estimada passa do limite por um viés médio de +5,1%.

**Faixa de potência não vista.** Treinando sem uma faixa inteira de potência e testando nela (Tabela 6), apenas a faixa de 0,2 a 0,4 pu tem janelas nocivas, porque só nela o ripple passa de 10%. Nessa faixa, o SVM tem F1 de 0,842, a floresta tem 0,931 e a regra simples tem 0,700. O resultado do SVM depende de como C e gamma são escolhidos. Com a validação cruzada comum, que sorteia janelas de todas as faixas, o SVM escolheu gamma = 1 e teve F1 de 0,305 (acerto de tipo de 70%). Com validação cruzada agrupada por faixa de potência, que deixa faixas inteiras de fora na escolha, o F1 sobe para 0,842. A floresta não precisou dessa escolha e manteve 1,000 de revocação.

**Sinal misto.** A revocação nas janelas mistas (10 kHz mais 120 Hz) é de 1,000 para SVM e floresta no teste padrão, contra 0,618 da regra simples. Em faixa não vista, é de 0,802 (SVM), 1,000 (floresta) e 0,574 (regra simples). A regra simples falha porque, quando a componente de 120 Hz é maior, a frequência dominante deixa de ser 10 kHz.

**Sensor com ruído.** Com ruído de 1% da corrente média, o F1 é de 0,845 (SVM), 0,842 (floresta) e 0,324 (regra simples). O SVM acerta o tipo em apenas 29,8% das janelas nessa condição, contra 82,8% da floresta, mas o F1 de "nocivo" continua alto porque os erros ficam entre classes não nocivas.

Como a rotulagem de dano é definida por regra, o número que importa é a vantagem sobre a regra simples nas condições difíceis (Tabela 6b e Figura 5). A vantagem em F1 do SVM é de 0,233 no teste padrão, 0,142 em faixa não vista e 0,521 com ruído de 1%. A da floresta é de 0,233, 0,232 e 0,519. Esses números medem a concordância com o rótulo definido por hipótese, e não com o dano real do eletrolisador.

Tabela 6 – Desempenho dos classificadores (`tab06_classificadores.md`)

Tabela 6b – Vantagem sobre a regra por limiar (`tab06b_vantagem_sobre_limiar.md`)

Figura 2 – Janela de cada classe, no tempo e no espectro (`fig02_janelas_das_classes.png`)

Figura 3 – Matriz de confusão no teste padrão (`fig03_matriz_de_confusao.png`)

Figura 5 – Vantagem sobre a regra simples em cada condição (`fig05_vantagem_sobre_a_regra_simples.png`)

Fonte (Tabelas 6 e 6b e Figuras 2, 3 e 5): elaborado pelo autor.

## 7.5 Cadeia de medição

O sinal passou por um sensor de corrente (banda, ruído e erro de ganho) e por um ADC (bits e taxa), um efeito de cada vez, sobre o mesmo conjunto de teste de 2.000 janelas, com modelos treinados na cadeia de referência (banda de 200 kHz, ruído de 0,2%, 16 bits, 200 kHz). Resultados de F1 para "nocivo" (SVM, floresta e regra simples), da Figura 4:

- **Ruído do sensor:** com 0%, 0,93 para os dois classificadores e 0,69 para a regra simples. Com 0,5%, 0,89 e 0,58. Com 1%, 0,85 e 0,32. Com 2%, o SVM cai a 0,00, a floresta a 0,61 e a regra simples a 0,26. É o efeito de maior peso.
- **Resolução do ADC:** de 8 a 16 bits, o F1 fica entre 0,91 e 0,92 para SVM e floresta. A resolução quase não importa neste conjunto, porque o limite de dano de 10% deixa o ripple nocivo bem acima do degrau do ADC. Isso deve mudar se o limite de dano real for muito menor, o que não foi testado.
- **Taxa de amostragem:** de 50 a 200 kHz, o F1 fica entre 0,92 e 0,93.
- **Banda do sensor:** de 25 kHz até sem limite, o F1 fica entre 0,96 e 0,91, sem piora com banda menor. Não investiguei a causa dessa leve melhora com banda menor.
- **Erro de ganho:** com ganho −5%, o F1 sobe a 0,98. Com +5%, cai a 0,85. Erro de ganho positivo superestima a amplitude e gera alarmes falsos perto do limite. A regra simples não muda, porque usa amplitude relativa à média.

Figura 4 – Desempenho em função de cada efeito da cadeia de medição (`fig04_cadeia_de_medicao.png`)

Fonte: elaborado pelo autor. Os pontos do SVM e da floresta coincidem na maior parte dos painéis.

**Hardware.** Como a resolução do ADC quase não importa neste conjunto, a conclusão provisória de que o ADC interno do ESP32 não serviria precisa ser revista: o que pesa é o ruído do sensor. O tempo de cálculo da FFT no microcontrolador não foi medido, e a conclusão sobre o hardware fica em aberto até haver medição na placa.

## 7.6 Atuadores: remoção de ripple, perdas, custo e volume

Foram comparados três atuadores passivos no nó de ligação, um por módulo: banco de supercapacitores em paralelo, banco de capacitores de filme em paralelo e indutor em série com o stack. O banco de supercapacitores foi dimensionado com 37 células em série (para acompanhar a tensão do stack) e uma quantidade variável de strings em paralelo. Todos os valores de ESR, ESL, preço, volume e perda dos componentes são **estimativas**.

**Tamanho base** (4 strings, 4 unidades de filme de 1 mF e 10 µH), na potência nominal, ripple removido no stack: supercapacitor 62,9%, capacitor de filme 79,9%, indutor 31,1% (Tabela 7). O indutor de 10 µH perde 12,8 kW na planta em corrente contínua, pela resistência estimada.

**Dimensionados para remover 80%** (Tabela 7 e Figura 6):
- supercapacitor: 13 strings por módulo (80,1% de remoção), 529 mil a 3,17 milhões de reais e 770 L na planta;
- capacitor de filme: 5 unidades por módulo (86,7%, porque o dimensionamento é discreto), 11 a 55 mil reais e 2,6 L na planta;
- indutor: 88,8 µH (80,0%), 114 a 568 mil reais, 142 L e 63 kW de perda em carga na planta.

Nessas estimativas, o capacitor de filme remove mais ripple que o banco de supercapacitores com custo e volume muito menores. Em 10 kHz, a impedância do banco é dominada pelo ESR e pelo ESL, e não pela capacitância, de modo que a grande capacitância do supercapacitor não traz vantagem para o ripple. A vantagem do supercapacitor seria a reserva de energia, que o modo passivo não usa.

**Sensibilidade da remoção do supercapacitor** (Tabela 7b): com 1, 2, 8, 16 e 32 strings, a remoção é de 32,2%, 47,8%, 74,5%, 82,0% e 86,3%. Com ESL de 5, 10 e 20 nH por célula, é de 72,9%, 62,9% e 49,1%. Com indutância do cabo até o stack de 0,05, 0,2 e 1 µH, é de 33,3%, 62,9% e 89,3%. Com ESR em 10 kHz de 1, 2 e 3 vezes o valor em corrente contínua, é de 62,9%, 60,0% e 56,1%. Com 2, 4 e 8 módulos, é de 49,1%, 62,9% e 74,2%. A remoção quase não depende do indutor do buck enquanto ele for maior que a metade do valor base (62,7% a 63,1%), e cai a 46,5% se ele for cem vezes menor. A remoção depende mais da indutância da ligação (ESL e cabo) do que do ESR.

**Surto e espera pré-carregada.** Se o banco de 4 strings fosse conectado descarregado, a corrente de surto seria de cerca de 13,97 kA (3,5 vezes a corrente nominal de 4 kA), com 801 kJ dissipados. Com o banco mantido em espera com diferença de tensão de 0,5 V (premissa de projeto), a corrente na manobra cai a cerca de 99 A e a energia a cerca de 41 J. A perda contínua da espera (fuga e balanceamento, estimativas) é de cerca de 0,8 W por módulo.

Tabela 7 – Atuadores no tamanho base e dimensionados para a mesma remoção (`tab07_atuadores.md`)

Tabela 7b – Sensibilidade da remoção do supercapacitor (`tab07b_sensibilidade_supercapacitor.md`)

Figura 6 – Ripple removido em função do custo e do volume (`fig06_remocao_de_ripple_por_custo_e_volume.png`)

Figura 10 – Custo, volume e perda dos atuadores para a mesma remoção (`fig10_atuadores_para_a_mesma_remocao.png`)

Fonte: elaborado pelo autor, com custos, volumes e perdas estimados.

## 7.7 Ligação seletiva e ligação permanente

A simulação do dia considera, por módulo, a máquina de estados com persistência (entra com N = 3 janelas nocivas seguidas e sai com M = 10 janelas sem ripple nocivo) e histerese de limiar (liga com 10% e só desliga abaixo de 8%, valores de projeto). A decisão de cada janela usa a probabilidade de reconhecer o tipo nocivo em faixa não vista (91,5% para o SVM na faixa de 0,2 a 0,4 pu) e a amplitude estimada com o viés (+5,1%) e o desvio (0,9%) medidos. O sensor é suposto na saída do conversor, antes do nó do atuador, para que a amplitude medida não caia quando o atuador liga.

**Cobertura em função da duração do evento (Figura 8).** Com detecção perfeita, a cobertura é (D − 0,15 s) ÷ D: 0% para um evento de 0,1 s, 25% para 0,2 s, 70% para 0,5 s, 85% para 1 s, 98,5% para 10 s e cerca de 100% para 60 s ou mais. O atraso de 150 ms (3 janelas) só deixa de importar a partir de poucos segundos. Com o erro do classificador, a curva coincide com a ideal a partir de 0,5 s. Em eventos menores que 0,3 s ela fica acima (15,6% contra 0% em 0,1 s), porque alarmes falsos podem ligar o módulo antes de o evento começar. Os 58% da versão 0, que tinha eventos de 0,2 a 0,6 s, são coerentes com essa curva (25% a 75% nessa faixa), mas a versão 0 não foi executada nesta entrega.

**No dia simulado**, os eventos nocivos duram cerca de 19 minutos cada, então o atraso é desprezível: a cobertura é de 99,99% no modo seletivo (Tabela 8), com 0,15 s de exposição sem proteção por dia, por módulo. No modo permanente a cobertura é de 100%.

**Tempo ligado sem necessidade e manobras (Figura 9).** O modo permanente fica 10,45 h por dia ligado sem necessidade, por módulo. O seletivo fica 0,30 h. O seletivo faz 16 manobras por dia na planta (4 por módulo). **A histerese de limiar é decisiva**: com N = 3 e sem histerese de limiar, o número de manobras sobe para 120 por dia; com N = 1, para 296; com N = 5, para 32. Com a histerese de limiar, ficam 16 por dia para N = 1, 2, 3 e 5, e a cobertura se mantém em pelo menos 99,99%.

**Perdas de energia (Tabela 8).** Supercapacitor: 0,17 kWh por dia permanente e 0,12 seletivo. Capacitor de filme: 0,04 e 0,00. Indutor: 581,5 kWh por dia permanente e 7,7 seletivo, porque o indutor em série perde energia o tempo todo pela corrente contínua, e o modo seletivo o desvia fora dos eventos.

**A ligação seletiva compensa?** Pelo critério de economia líquida (Tabela 11), compensa para o indutor em série (cerca de R$ 57 mil por ano a mais), porque evita perdas grandes. Para o supercapacitor e o capacitor de filme, o seletivo fica cerca de R$ 5,8 mil por ano abaixo do permanente, e a diferença vem quase só do custo estimado de R$ 1 por manobra. Na prática, é indiferente para esses dois atuadores nas estimativas adotadas. A conclusão depende do custo por manobra e de as decisões em janelas vizinhas serem independentes, o que pode superestimar a eficácia da persistência.

Tabela 8 – Cenários do dia por atuador e modo (`tab08_cenarios.md`)

Tabela 11 – A ligação seletiva compensa? (`tab11_selecao_compensa.md`)

Figura 8 – Cobertura em função da duração do evento (`fig08_cobertura_por_duracao_do_evento.png`)

Figura 9 – Tempo ligado sem necessidade, manobras e perdas (`fig09_tempo_ligado_manobras_e_cobertura.png`)

Fonte: elaborado pelo autor.

## 7.8 Estimativa de vida útil e custo

Usando d = 1 + f_h·(ρ − 1)·(1 − r)^k, com ρ = 4,904 (96,6 ÷ 19,7, de Parache et al., 2022), f_h = 5,7% (da simulação do dia), L0 = 60.000 h, CAPEX de R$ 9,625 milhões (US$ 1.400 por kW, câmbio de 5,5, **estimativas sem fonte**) e r igual à remoção efetiva durante o ripple nocivo:

- Sem módulo, d = 1,22 e a vida é de 12,13 anos (49.057 h).
- Com os atuadores, a vida sobe para 14,20 anos (supercapacitor e indutor) e 14,41 anos (capacitor de filme), com k = 1.
- Economia líquida por ano (capital menos perdas de energia e manobras): supercapacitor R$ 116,0 mil permanente e R$ 110,1 mil seletivo; filme R$ 125,7 mil e R$ 119,9 mil; indutor R$ 52,1 mil permanente e R$ 109,1 mil seletivo (Tabela 9).
- Retorno do investimento (do melhor ao pior preço estimado): supercapacitor 4,6 a 27,4 anos; filme 0,09 a 0,44 ano; indutor 2,2 a 10,9 anos permanente, 1,0 a 5,2 seletivo.
- Com dano proporcional à raiz do ripple restante (k = 0,5), a economia líquida do supercapacitor seletivo cai a R$ 74,4 mil por ano; com dano quadrático (k = 2), sobe a R$ 133,2 mil.
- Com f_h de 10%, 50% e 100%, a vida com o supercapacitor seletivo é de 13,76, 10,69 e 8,35 anos, e a economia líquida é de R$ 197 mil, R$ 1,01 milhão e R$ 2,02 milhões por ano (Tabela 10).

Esses números dependem de duas hipóteses sem confirmação: que o desgaste medido em células pequenas por 3.000 h se estende a uma planta de MW e que é constante no tempo. Por isso devem ser lidos como faixas, e não como previsão.

Tabela 9 – Vida útil e economia (`tab09_economia.md`)

Tabela 10 – Sensibilidade da economia ao expoente k e ao f_h (`tab10_sensibilidade_economia.md`)

Figura 11 – Economia líquida por ano; as barras de erro mostram k = 0,5 e k = 2 (`fig11_economia_liquida_por_ano.png`)

Fonte: elaborado pelo autor, a partir de Parache et al. (2022) e de estimativas.

## 7.9 Respostas às perguntas do projeto

1. **Quanto do ripple de 10 kHz o banco de supercapacitores desvia?** Em tamanho base (4 strings por módulo), 62,9% do ripple pico a pico; com 13 strings, 80%. O valor depende mais do ESL e da indutância do cabo do que do ESR (Tabela 7b).
2. **O módulo seletivo é melhor que o filtro convencional maior?** Nas estimativas, o capacitor de filme remove mais ripple que o supercapacitor, com custo e volume muito menores. Um indutor de 88,8 µH iguala o banco de 13 strings (80%), com custo estimado menor (R$ 114 a 568 mil contra R$ 529 mil a 3,17 milhões na planta), mas com perda estimada de 63 kW em carga. A conclusão é provisória, porque depende de estimativas de ESL, preço e resistência do indutor.
3. **A ligação seletiva compensa em relação ao banco sempre ligado?** Para o indutor, sim. Para o supercapacitor e o filme, é indiferente nas estimativas, e a decisão fica com o custo real de manobra.
4. **Passivo ou filtro ativo?** Não respondida: o filtro ativo ficou fora do escopo desta entrega.
5. **As classes de 1 kHz e 300 Hz são toleráveis?** Não respondida: ficam como hipótese de trabalho. A varredura do limite de dano foi feita apenas no cálculo de f_h (seção 7.3).
6. **SVM e floresta superam a regra simples?** Sim, no teste padrão, em faixa não vista e com ruído de 1%. Há duas ressalvas. O SVM exigiu validação cruzada agrupada por faixa de potência: com a validação comum, ele ficou abaixo da regra simples em faixa não vista (F1 de 0,305 contra 0,618, no agregado de todas as faixas). E com ruído de 2% o SVM falha (F1 de 0,00, abaixo dos 0,26 da regra simples), enquanto a floresta ainda supera a regra (0,61 contra 0,26).
7. **Valores de N, M e limites.** N = 3, M = 10, limites de 10% (liga) e 8% (desliga) foram adotados como valores de projeto, sem otimização. A histerese de limiar mostrou-se decisiva para reduzir as manobras.
8. **Frequência de corte do filtro ativo (fbw).** Não respondida (fora do escopo).
9. **Custo do módulo e retorno.** Os custos dos atuadores e os retornos estão nas Tabelas 7 e 9, com todas as ressalvas das estimativas. Não há custo de conversor, balanceamento, instalação ou controlador.

## 7.10 Limitações específicas desta simulação

- A planta, o perfil de potência, o indutor do conversor, o limite de dano e todos os custos, volumes e perdas dos componentes são estimativas. O perfil de Pecém real não foi usado.
- A rotulagem de dano é uma hipótese de trabalho. O desempenho do classificador mede a concordância com ela.
- Na simulação do dia, os erros de classificação são sorteados de forma independente entre janelas. Isso pode superestimar a eficácia da persistência.
- O sensor é suposto na saída do conversor, antes do nó do atuador.
- O ESR do supercapacitor em 10 kHz foi tratado como igual ao valor em corrente contínua no caso base, com varredura de 1 a 3 vezes.
- O volume do capacitor de filme foi estimado por energia, sem considerar a corrente de ripple que ele precisa suportar, o que pode aumentar o volume real.
- Não foram simulados o filtro ativo, o atuador híbrido, o modo de corrente mínima, o filtro com capacitor em derivação nem sinais reais.
- A verificação no tempo foi feita em Python por um método independente. Não houve conferência em ngspice ou LTspice.

## 7.11 Detector clássico (Goertzel) contra a IA

O detector principal passou a ser o algoritmo de Goertzel (que mede a energia de uma única frequência, sem calcular a FFT inteira) em um banco de 25 frequências em torno de 10 kHz (± 2%), com o limite de dano como limiar. Nada é treinado. Foi testado nas mesmas janelas e na mesma cadeia de medição dos classificadores (2.000 janelas de teste, 123 delas nocivas; seção `projeto.goertzel` do `resultados.json`).

Tabela 16 (arquivo `tab16_detectores_ruido`): F1 da decisão "nocivo", por nível de ruído do sensor.

| Ruído do sensor | Goertzel | SVM | Floresta | Regra por limiar |
|---|---|---|---|---|
| 0,0% | 0,950 | 0,928 | 0,928 | 0,690 |
| 0,2% | 0,950 | 0,925 | 0,925 | 0,706 |
| 0,5% | 0,950 | 0,895 | 0,895 | 0,581 |
| 1,0% | 0,950 | 0,845 | 0,842 | 0,324 |
| 2,0% | 0,950 | 0,000 | 0,606 | 0,265 |

**O detector clássico não perdeu para a IA. Ele empatou ou ganhou em todas as condições testadas.** Pontos para a discussão:

- O Goertzel foi pouco afetado pelo ruído porque soma a energia só em uma faixa estreita. O ruído de 2% do sensor muda a amplitude estimada em menos de 0,5 ponto percentual pico a pico.
- Como não treina, ele não depende da faixa de potência vista no treino. Em cada faixa o método é o mesmo.
- Os 5% restantes (F1 de 0,95 e não 1,00) vêm de janelas muito próximas do limite: a estimativa pela fundamental de uma triangular tem viés de + 3,3% em relação ao pico a pico verdadeiro (desvio de 0,6%), então janelas com 9,7% a 10% pico a pico são marcadas como nocivas. A revocação é de 1,00 e a precisão de 0,90.
- Com um único bin em 10 kHz (sem banco), o F1 cai para 0,40, porque a base de dados varia a frequência em ± 2%. Num conversor real a frequência de chaveamento é fixa, e um único bin bastaria. O banco foi mantido para usar as mesmas janelas dos outros detectores.
- O sinal misto (10 kHz mais 120 Hz) é detectado em 100% dos casos nocivos.

**Ressalva importante (circularidade).** O rótulo de "nocivo" foi definido pela amplitude do componente de 10 kHz (hipótese de trabalho a partir de Parache et al., 2022). O Goertzel mede exatamente essa grandeza. Por isso ele tem vantagem estrutural nesta comparação. Se algum dia houver evidência de dano ligado a outros padrões (por exemplo, as classes de 1 kHz e de 300 Hz, hoje tratadas como toleráveis por hipótese), a IA pode voltar a ter utilidade. Com os dados e as hipóteses atuais, **não há evidência de que a IA seja necessária para esta função**. Esta conclusão afeta o título e o objetivo geral do TCC e deve ser conversada com a orientadora.

## 7.12 O filtro de filme e os dois sensores

- **Atenuação do filtro novo:** o ripple de 10 kHz depois do filtro é 15,8% do ripple antes (5 unidades de 1 mF por módulo, ESR e ESL estimadas).
- **Sensibilidade:** quando a capacitância cai 1%, a razão entre as amplitudes sobe cerca de 2%. Isso permite estimar a capacitância pela razão entre os dois sensores.
- **Erro da estimativa (Tabela 17, `tab17_estimativa_capacitancia`):** com erro de ± 20% na impedância do stack e na ESR do filtro (estimativa), ganhos diferentes entre os dois sensores (0,5%, calibrados na instalação) e deriva de 0,1% por ano:

| Capacitância real | Erro em 95% dos casos, instalação nova | Erro em 95% dos casos, 5 anos |
|---|---|---|
| 100% | 0,00 p.p. | 0,45 p.p. |
| 97% | 0,27 p.p. | 0,53 p.p. |
| 95% | 0,46 p.p. | 0,61 p.p. |
| 90% | 0,94 p.p. | 1,02 p.p. |
| 80% | 1,98 p.p. | 2,08 p.p. |
| 60% | 4,32 p.p. | 4,42 p.p. |

Perto dos limites de alerta (97% e 95%), o erro é de cerca de 0,5 ponto percentual. Abaixo de 80% o erro cresce, porque a incerteza das impedâncias pesa mais, mas nessa faixa o aviso já foi dado muito antes.

- **Ripple no stack com o filtro novo:** de 0,6% (potência nominal) a 2,1% (potência mínima) pico a pico, sempre abaixo da meta de 5% citada por Chen et al. (2022) (conferir a citação). Sem filtro, 16% na potência mínima.
- **O ripple volta a ser perigoso** (passa de 10% no stack na potência mínima) quando a capacitância cai a cerca de **44%** da original.
- **Ressonância:** com cerca de 20% da capacitância, o filtro amplifica o ripple (44% pico a pico, contra 16% sem filtro), por ressonância entre o filtro e a indutância do cabo (20 nH de ligação e 0,2 µH de cabo, estimativas). Um filtro muito degradado pode ser pior que nenhum filtro. O resultado depende da indutância do cabo e da ESL, que são estimativas.

Figura 13 (`fig13_filtro_atenuacao_estimativa`).

## 7.13 Envelhecimento do filtro

O envelhecimento é uma estimativa: perda de capacitância = 5% × (idade ÷ T_EOL)², com o critério de fim de vida de 5% de perda (fonte a conferir, ver `docs/projeto_sistema.md`, seção 8) e T_EOL = 3, 5 e 10 anos (varredura). Alertas: aviso em 97% e troca em 95%.

Tabela 19 (`tab19_cenarios_envelhecimento`), planta de Pecém, expoente de dano k = 1:

| 5% de perda em | Cenário | Vida do eletrolisador (anos) | Trocas do filtro | Prejuízo contra o módulo (R$ mil/ano) |
|---|---|---|---|---|
| 3 anos | Sem filtro | 12,11 | 0 | 125,8 |
| 3 anos | Filtro ideal | 14,41 | 0 | -0,6 |
| 3 anos | Envelhece, ninguém percebe | 12,07 | 0 | 128,8 |
| 3 anos | Módulo avisa e troca | 14,39 | 4 | 0 |
| 5 anos | Envelhece, ninguém percebe | 14,25 | 0 | 6,9 |
| 5 anos | Módulo avisa e troca | 14,39 | 2 | 0 |
| 10 anos | Envelhece, ninguém percebe | 14,38 | 0 | 0,9 |
| 10 anos | Módulo avisa e troca | 14,40 | 1 | 0 |

- Com envelhecimento lento (5 a 10 anos para perder 5%), o filtro que ninguém troca ainda protege durante a vida do eletrolisador, e o valor do aviso é pequeno (R$ 1 mil a 7 mil por ano).
- Com envelhecimento rápido (3 anos), o ripple volta a passar do limite no ano 10,0 e, sem aviso, a vida estimada do eletrolisador cai de 14,4 para 12,1 anos (prejuízo de cerca de R$ 129 mil por ano), igual ou pior que não ter filtro (12,11 anos).
- O módulo alerta a troca em 3,0 anos (para T_EOL = 3), cerca de sete anos antes de o ripple voltar a ser perigoso.

O valor do módulo de monitoramento depende, portanto, de quão rápido o filtro envelhece, que é uma estimativa sem fonte (ver `docs/pesquisa_pendente.md`). Figuras 14 e 15.

## 7.14 Decisão no sol fraco

Três políticas quando o ripple depois do filtro passa do limite de dano: **manter** o eletrolisador operando, **modo mínimo** (corrente mínima, com a hipótese de que metade do dano de ripple permanece) ou **espera** (desligado). Preço do hidrogênio: R$ 22/kg (estimativa). Horas em espera continuam contando como horas de vida (hipótese conservadora).

Tabela 18 (`tab18_decisao_sol_fraco`), resumida. Custo total por ano (capital do eletrolisador gasto mais hidrogênio perdido):

| Capacitância do filtro | Manter (R$ mil/ano) | Modo mínimo | Espera | H₂ perdido na espera (kg/dia) |
|---|---|---|---|---|
| 100% | 668 | 668 | 668 | 0 |
| 60% | 698 | 698 | 698 | 0 |
| 40% | 756 | 740 | 732 | 1,2 |
| 30% | 1.057 | 892 | 747 | 12,2 |
| 20% | 4.038 | 3.630 | 2.408 | 219 |
| 0% (sem filtro) | 795 | 730 | 684 | 4,4 |

- Com o filtro saudável, o módulo nunca precisa agir: as três políticas dão o mesmo resultado.
- Com o filtro degradado (40% ou menos), a **espera** tem o menor custo, mesmo perdendo hidrogênio. Com 30%, ela perde 12 kg por dia e ganha cerca de 5,7 anos de vida estimada (de 9,1 para 14,8 anos).
- O modo mínimo só compensa se reduzir bastante o dano: sem filtro, ele precisaria deixar menos de 94% do dano do ripple para valer o mesmo que manter. A hipótese de 50% é arbitrária (Parache et al. não testaram corrente baixa).
- **Achado a discutir:** sem nenhum filtro, mas com o módulo colocando o eletrolisador em espera nas rampas do nascer e do pôr do sol, o custo estimado é de R$ 684 mil por ano, contra R$ 668 mil com o filtro novo (diferença de cerca de 2%). Nas estimativas, **a decisão de esperar nas horas de sol fraco captura quase todo o benefício** (as horas nocivas são cerca de 0,63 h por dia, f_h = 5,7%), e o filtro agrega pouco além disso. Isso depende do limite de dano de 10%, do preço do hidrogênio e da hipótese de que horas em espera contam como horas de vida. O filtro tem a vantagem de não perder hidrogênio e de funcionar mesmo que o módulo falhe. Esta comparação deve ser discutida com a orientadora, pois pode mudar a ênfase do trabalho.

## 7.15 Prejuízo evitado por ano na planta do Pecém

Tabela 20 (`tab20_prejuizo_evitado`). Composição: capital do eletrolisador que deixa de ser gasto (filtro novo contra sem filtro), menos a energia perdida no filtro (menos de R$ 10 por ano), menos o módulo (R$ 28 mil por stack, 10 anos de vida) e o filtro e suas trocas, anualizados pela vida do eletrolisador:

| Expoente de dano k | Economia de capital (R$ mil/ano) | Líquido, pior preço | Líquido, melhor preço | Valor do aviso (R$ mil/ano) |
|---|---|---|---|---|
| 1,0 | 126,5 | 103,8 | 113,0 | 6,9 |
| 0,5 | 92,6 | 69,3 | 78,9 | 7,0 |
| 2,0 | 143,9 | 121,5 | 130,4 | 3,1 |

Prejuízo evitado líquido de cerca de **R$ 69 mil a R$ 130 mil por ano**, conforme o expoente de dano e os preços (envelhecimento com 5% de perda em 5 anos). Todos os valores em reais dependem de estimativas sem fonte: custo do equipamento (US$ 1.400/kW), vida de referência (60.000 h), preço do filtro, preço do módulo e preço do hidrogênio. Servem para comparar cenários, não para prever caixa.

## 7.16 Firmware e aplicativo

- A lógica do módulo (Goertzel, média, histerese, atenuação, estado do filtro e comando) existe em C++ (`firmware/logica_modulo.h`) e em Python (`simulacao/logica_modulo.py`). O firmware compilado no computador e a versão em Python deram **as mesmas decisões nas 1.010 janelas** do roteiro de teste (dia normal, sol fraco, falha repentina do filtro e envelhecimento lento). A diferença máxima do ripple medido foi de 0,010% e a da capacitância estimada foi de 0,00003.
- **Limite do teste:** não foi testado em um ESP32 real. A leitura dos ADCs, o Wi-Fi e o MQTT não têm teste.
- **Aplicativo web** com cinco telas (agora, filtro, alertas, histórico, prejuízo), que reproduz um ano simulado. No ano com troca: aviso no dia 23, troca recomendada no dia 284 (95,0% da capacitância) e troca feita 30 dias depois; o prejuízo evitado acumulado do ano foi de cerca de R$ 123 mil. No ano em que o aviso é ignorado: o filtro chega a 41% da capacitância, o ripple volta a passar do limite, o eletrolisador fica em espera em 211 dos 365 dias (cerca de 356 kg de hidrogênio não produzidos) e o prejuízo evitado acumulado do ano cai para cerca de R$ 77 mil.

## 7.17 Limitações adicionais do novo foco

- O envelhecimento do capacitor de filme (forma, velocidade e T_EOL) é uma estimativa sem fonte.
- O módulo mede a fundamental de 10 kHz e a converte em pico a pico de uma triangular. Depois do filtro a onda é mais parecida com uma senoide, então o valor convertido fica acima do pico a pico verdadeiro (cerca de 23%), o que é conservador.
- O modo mínimo depende de uma hipótese de dano sem dado experimental.
- Horas em espera contam como horas de vida (conservador). Se o eletrolisador parado envelhecer menos, a espera fica ainda mais vantajosa.
- O ano simulado usa passo de 1 minuto: as persistências de 0,15 s e 0,5 s ficam dentro de um passo (N = M = 1) e cada passo é a média de cerca de 1.200 janelas. É sem nuvens, com variação sazonal estimada.
- Não há medição real dos sensores: o erro de ganho entre eles, a deriva e a incerteza das impedâncias são estimativas.
- O comando de espera e de modo mínimo supõe que o controle da planta aceita um pedido por contato seco. Isso não foi verificado.
