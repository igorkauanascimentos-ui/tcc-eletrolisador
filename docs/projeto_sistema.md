# Projeto do sistema (rascunho do capítulo)

Este capítulo descreve o que seria construído: um filtro de capacitor de filme ligado o tempo todo e um módulo de monitoramento com microcontrolador. Nada disso foi construído (ver a seção 9). Os números de desempenho vêm da simulação e os preços são estimativas sem cotação. O que é estimativa está marcado.

## 1. A ideia em poucas linhas

1. O ripple de 10 kHz que o conversor deixa na corrente do eletrolisador é filtrado por um banco de capacitores de filme, ligado o tempo todo.
2. Dois sensores de corrente, um antes e outro depois do filtro, alimentam um módulo com ESP32. Ele mede o ripple de 10 kHz nos dois pontos e calcula quanto o filtro atenua. Se a atenuação piora, é porque o filtro perdeu capacitância.
3. O módulo avisa a manutenção à distância (alerta de aviso e de troca) e, se mesmo assim o ripple depois do filtro passar do limite no sol fraco, manda o eletrolisador para espera ou modo mínimo (objetivo específico c).
4. Um aplicativo web (pasta `app/`) mostra tudo isso no celular.

Por que o filtro e não o supercapacitor: nas estimativas do `config.py`, em 10 kHz o supercapacitor se comporta como um ramo de resistência e indutância (a ESR e a ESL dominam, não a capacitância) e remove menos ripple que o filtro de filme, com custo e volume muito maiores (ver Resultados). O supercapacitor continua como uma das opções comparadas.

Referência para a meta de ripple: Chen, Chou, Blaabjerg e Davari (2022), *Overview of Power Electronic Converter Topologies Enabling Large-Scale Hydrogen Production via Water Electrolysis*, Applied Sciences 12(4), 1906, que trata de topologias de conversores (incluindo os intercalados) e da meta de ripple abaixo de 5% para eletrolisadores. **O Igor precisa conferir a página e o trecho exatos antes de citar o número** (ver `docs/pesquisa_pendente.md`). Na simulação, com o filtro novo, o ripple pico a pico no stack fica em 0,6% a 2,1% da corrente média, abaixo de 5% em todo o dia. Sem filtro, chega a 16% na potência mínima.

## 2. Diagrama de blocos

```mermaid
flowchart LR
  PV[Campo solar] --> CONV[Conversor buck do módulo\n10 kHz]
  CONV --> S1[Sensor de corrente 1\nANTES do filtro]
  S1 --> NO((Nó))
  NO --> FILTRO[Filtro de capacitor de filme\n5 x 1 mF por módulo\nsempre ligado]
  NO --> S2[Sensor de corrente 2\nDEPOIS do filtro]
  S2 --> STACK[Stack PEM\n37 células]
  S1 -. sinal .-> ADCA[ADC 16 bits A]
  S2 -. sinal .-> ADCB[ADC 16 bits B]
  ADCA --> ESP[ESP32-S3\nGoertzel em 10 kHz\nmédia, histerese, estimativa de C]
  ADCB --> ESP
  ESP -->|saída digital isolada| CMD[Comando: modo mínimo ou espera\npara o controle da planta]
  ESP -->|Wi-Fi, MQTT, JSON| BROKER[Broker MQTT]
  BROKER --> APP[Aplicativo web no celular]
  BROKER --> MANUT[Aviso à manutenção]
```

Pontos de atenção:

- O sensor 1 mede a corrente que sai do conversor (antes do nó). O sensor 2 mede a corrente que entra no stack (depois do nó). A diferença entre os dois é a corrente que o filtro desvia.
- Os dois sensores medem a corrente contínua e o ripple. O módulo trabalha com o ripple relativo (amplitude de 10 kHz dividida pela média da janela).
- O comando de espera ou de modo mínimo é um **pedido ao controle da planta** por contato seco isolado. O módulo não corta a corrente do stack sozinho. Sem energia nos relés, a planta segue normal (saída segura).

## 3. Esquema elétrico e ligações do módulo

Uma tabela das ligações explica cada fio (os pinos são exemplos; conferir com o código):

| De | Para | O que é |
|---|---|---|
| Sensor de corrente 1 (saída de tensão ou corrente de medição) | Entrada do amplificador/filtro antialiasing 1 | Sinal proporcional à corrente antes do filtro. O filtro corta acima de cerca de 80 kHz (metade da taxa de amostragem de 200 kHz é 100 kHz). |
| Sensor de corrente 2 | Entrada do amplificador/filtro antialiasing 2 | Sinal proporcional à corrente depois do filtro. |
| Amplificadores 1 e 2 | ADC A e ADC B (ADS8860, 16 bits) | Cada ADC converte um sensor. A referência de 4,096 V (ADR4540) é a mesma para os dois, para que os ganhos sejam parecidos. |
| ADC A e ADC B | ESP32-S3 por SPI (pinos SCK, MISO A, MISO B, CS A, CS B) | Os dois ADCs dividem o relógio SPI. O ESP32 amostra os dois a 200 mil amostras por segundo em interrupção de timer (a cada 5 µs). |
| ESP32-S3, saídas GPIO 4 e 5 | Placa de 2 relés com optoacoplador | Comando de modo mínimo e de espera. Os contatos secos vão ao controle do eletrolisador. |
| ESP32-S3, GPIO 2 | LED de alerta | Aceso quando o filtro está em aviso ou troca. |
| Fonte isolada 24 V CC | Placa (3,3 V e 5 V) | Alimentação isolada, para que o terra do módulo não crie laço com o terra da potência. |
| ESP32-S3, Wi-Fi | Broker MQTT da rede da planta | Envio dos JSON de dados (1 por segundo) e de alertas. |

Cuidados de projeto (a conferir em bancada, se algum dia for montado):

- O ESP32 não pode medir o ripple com o ADC interno (poucos bits e ruidoso), por isso os ADCs externos de 16 bits.
- Cabos blindados curtos entre sensor e amplificador; o ripple relativo no stack é de 1% a 4% da corrente média, então o ruído de captação pesa.
- Os dois canais precisam ter ganho parecido, mas isso não precisa ser perfeito: a **calibração na instalação** (medir a atenuação com o filtro novo) cancela a diferença fixa de ganho. Só a deriva do ganho ao longo dos anos não é cancelada (estimada em 0,1% por ano, config `SENSOR_DERIVA_GANHO_ANO`).

## 4. Lista de materiais do módulo (por stack)

**Todos os preços são estimativas do autor, sem cotação, para ordem de grandeza.** Trocar por cotação antes de usar. Os modelos são referências de classe de componente; conferir datasheet e disponibilidade.

| Item | Modelo de referência | Qtd. | Preço unit. estimado (R$) | Total (R$) | Fonte do preço |
|---|---|---|---|---|---|
| Microcontrolador com Wi-Fi | ESP32-S3-DevKitC-1 | 1 | 90 | 90 | Estimativa |
| ADC de 16 bits, SPI | ADS8860 (Texas Instruments) | 2 | 70 | 140 | Estimativa |
| Referência de tensão 4,096 V | ADR4540 (Analog Devices) | 2 | 60 | 120 | Estimativa |
| Sensor de corrente de 4 kA, fluxo nulo (fluxgate), banda de pelo menos 50 kHz | Classe do LEM IT 4000-S (conferir banda e saída no datasheet) | 2 | 12.000 | 24.000 | Estimativa, sem cotação |
| Amplificador e filtro antialiasing (amp. op. de baixo ruído, RC) | A definir | 2 | 40 | 80 | Estimativa |
| Fonte isolada de 24 V CC para 5 V e 3,3 V | A definir | 1 | 120 | 120 | Estimativa |
| Placa de 2 relés com optoacoplador | A definir | 1 | 60 | 60 | Estimativa |
| Placa de circuito, conectores, cabos blindados | Sob medida | 1 | 600 | 600 | Estimativa |
| Caixa metálica IP65 com aterramento | A definir | 1 | 450 | 450 | Estimativa |
| Montagem, calibração e testes (horas) | - | 1 | 2.000 | 2.000 | Estimativa |
| **Total por stack** | | | | **cerca de 27.700** | Config: `PRECO_MODULO_BRL = 28.000` |

Para os 4 módulos da planta, cerca de R$ 112 mil. Os dois sensores de 4 kA são quase 90% do custo. Uma redução possível, não simulada: medir só o ripple com bobinas flexíveis (que não medem corrente contínua) e usar a medição de corrente contínua que a planta já tem. Isso baixaria o custo, mas é uma mudança de projeto a avaliar.

## 5. Lista de materiais do filtro (escala da planta)

O filtro é por módulo: 5 unidades de 1 mF em paralelo (5 mF), dimensionado na simulação para remover 80% do ripple de 10 kHz. Tensão nominal do stack de cerca de 70 V (estimativa), então capacitores de pelo menos 100 V CC.

| Item | Especificação | Qtd. (planta, 4 módulos) | Preço estimado (R$) | Fonte do preço |
|---|---|---|---|---|
| Capacitor de filme de polipropileno metalizado | 1 mF, 100 V CC ou mais, classe de barramento CC, ESR de cerca de 1,5 mΩ | 20 | R$ 550 a R$ 2.750 cada (11.000 a 55.000 no total) | Faixa de R$ 0,55 a R$ 2,75 por µF, estimativa (`PRECO_FILME_BRL_POR_UF`) |
| Barramento laminado de baixa indutância | Cobre, indutância de ligação de cerca de 20 nH | 4 | 3.000 cada (12.000) | Estimativa |
| Fusível rápido por ramo | Para a corrente de ripple do ramo | 20 | 150 cada (3.000) | Estimativa |
| **Total do filtro da planta** | | | **cerca de R$ 26.000 a R$ 70.000** | Estimativa |

Volume estimado na planta: cerca de 2,6 L (estimativa por energia armazenada; a corrente de ripple pode exigir mais volume). Perda de energia no filtro: desprezível na simulação (menos de R$ 10 por ano de energia).

## 6. Firmware do ESP32

Arquivos em `firmware/`:

- `logica_modulo.h`: a lógica de decisão, em C++, sem nada específico do ESP32. É o mesmo arquivo para o computador (teste) e para a placa.
- `parametros.h`: constantes geradas do `config.py` (`python -m simulacao.gerar_firmware`). Assim o firmware e a simulação usam os mesmos valores. Há um teste que falha se o arquivo estiver desatualizado.
- `modulo_esp32/modulo_esp32.ino`: o programa da placa (Arduino): lê os dois ADCs a 200 kHz, chama a lógica a cada janela de 50 ms, aciona as saídas e publica o JSON por MQTT. **Não foi testado em hardware.**
- `teste/teste_equivalencia.cpp`: programa que roda a lógica no computador, usado na prova de equivalência.

O que a lógica faz a cada janela de 50 ms (10.000 amostras de cada sensor):

1. **Goertzel** (algoritmo que mede a energia de uma única frequência, sem calcular a FFT inteira) em um banco de 25 frequências em torno de 10 kHz (±2%), nos dois sensores. A soma da energia do banco dá a amplitude do ripple de 10 kHz, mesmo que a frequência varie um pouco.
2. **Média móvel** de 4 janelas (200 ms) do ripple relativo.
3. **Ripple nocivo** depois do filtro: liga com 3 janelas seguidas acima de 10% pico a pico e desliga com 10 janelas seguidas abaixo de 8% (histerese: o limite de desligar é menor que o de ligar, para não alternar).
4. **Atenuação do filtro** = amplitude depois ÷ amplitude antes, em média móvel exponencial de 1 hora, só quando o ripple antes do filtro passa de 2% (para ter sinal acima do ruído). Uma tabela de 65 pontos, gerada pela simulação, converte a atenuação em capacitância estimada, em fração da original (por exemplo, 0,92).
5. **Estado do filtro**: aviso abaixo de 97% e troca abaixo de 95% da capacitância (estimativas; critério de 5% de perda como fim de vida, ver seção 8), com 6 confirmações seguidas e histerese de 0,5 ponto percentual.
6. **Comando**: se o ripple nocivo persistir, aplica a política (manter, modo mínimo ou espera), segura o comando por 10 minutos e tenta voltar. Política padrão: espera.

**Prova de que o firmware decide igual à simulação.** A mesma lógica existe em Python (`simulacao/logica_modulo.py`). O comando `python -m simulacao.verificar_firmware` compila o `logica_modulo.h`, gera 1.010 janelas (dia normal, sol fraco, filtro que falha de repente e filtro envelhecendo) e roda as duas versões. Resultado da simulação: as decisões são iguais nas 1.010 janelas, a diferença máxima do ripple medido é de 0,010% e a da capacitância estimada é de 0,00003 (por ser cálculo de 32 bits contra 64 bits). Os tempos foram encurtados no teste (horas viram segundos) para caber em poucos segundos. Esse teste não prova o ADC, o Wi-Fi nem o MQTT.

## 7. Comunicação do ESP32 ao aplicativo

- **Formato:** JSON, uma mensagem por segundo: `{"t":..., "antes_pp":..., "depois_pp":..., "c_est":..., "filtro":"ok|aviso|troca", "cmd":"normal|minimo|espera"}`; e uma mensagem de alerta quando o estado muda.
- **Protocolo recomendado: MQTT** (publicar e assinar). O ESP32 só publica; app e manutenção assinam. HTTP obrigaria o ESP32 a ser servidor e o app a perguntar o tempo todo, e não avisaria sozinho de um alerta.
- **No app:** como o navegador não fala MQTT puro, o caminho real seria MQTT sobre WebSocket ou uma ponte que serve o último JSON. No projeto, o app tem a fonte "Ao vivo (HTTP)", testada com um servidor de demonstração, e a reprodução do ano simulado. Detalhes em `docs/app.md`.
- **Aplicativo:** cinco telas (agora, filtro, alertas, histórico, prejuízo), em página web que abre no celular, sem loja de aplicativos.

## 8. Critério de fim de vida do capacitor de filme

Os limites de alerta são parâmetros do `config.py`, marcados como estimativa: `C_AVISO_FRACAO = 0,97` e `C_TROCA_FRACAO = 0,95`.

Fonte para o critério: a perda de 5% da capacitância é usada como definição de falha em ensaio acelerado de capacitores de filme metalizado (ESREL SRA-E 2025, artigo P7728) e é o critério geralmente citado nas revisões de confiabilidade de capacitores de barramento CC de Wang e Blaabjerg (IEEE Transactions on Industry Applications, 2014, "Reliability of capacitors for DC-link applications in power electronic converters: an overview"). **Não encontrei uma norma que fixe esse número para a aplicação, e o trecho exato do Wang e Blaabjerg deve ser conferido pelo Igor.** O datasheet do fabricante do capacitor escolhido deve ter a palavra final.

## 9. Por que o sistema não foi construído, e como poderia ser em escala reduzida

**Por que não foi construído:**

- **Escala.** A planta de referência tem 1,25 MW. Cada módulo teria cerca de 4 kA em cerca de 70 V (estimativas). Sensores, barramentos e capacitores dessa classe não são de bancada.
- **Custo.** Só o eletrolisador custaria milhões de reais (cerca de R$ 9,6 milhões de CAPEX estimado para a planta, estimativa sem fonte), e o módulo de monitoramento, cerca de R$ 28 mil por stack.
- **Segurança.** Hidrogênio sob pressão e correntes de milhares de ampères exigem instalação industrial, áreas classificadas e equipe habilitada. Um técnico em formação não deve montar isso.
- **Acesso.** Os dados de ripple real da planta não são públicos. Por isso o trabalho foi feito por simulação, com estimativas marcadas.

**Como montar em escala reduzida no futuro (ideia, não testada):**

1. Um eletrolisador PEM pequeno de bancada (algumas dezenas de watts a poucas centenas), alimentado por um conversor buck em 10 kHz com indutor escolhido para dar cerca de 4% de ripple pico a pico na potência nominal.
2. Capacitor de filme dimensionado pela mesma conta do `config.py` trocando a corrente e a tensão da planta pelas do experimento. A capacitância necessária cai na proporção da corrente dividida pela tensão. O código serve para recalcular, mudando os parâmetros de planta.
3. Sensores de corrente de bancada (efeito Hall) antes e depois do filtro, ADS8860 e ESP32 como na lista de materiais.
4. Envelhecimento do filtro simulado trocando, em passos, o capacitor por outro de menor capacitância (por exemplo, 100%, 90%, 80% e 60%), para conferir se a estimativa do módulo acompanha.
5. Comparar a estimativa com um medidor de capacitância (LCR) e o ripple com um osciloscópio.

## 10. Resultados que sustentam este projeto

Resumo (detalhes e tabelas em `docs/resultados_rascunho.md`). Valores da simulação, com estimativas marcadas:

- Atenuação do filtro novo: ripple depois / antes = 15,8%. Uma perda de 1% da capacitância aumenta essa razão em cerca de 2%, o que dá resolução para estimar a capacitância.
- O ripple volta a passar do limite de dano no stack quando a capacitância cai a cerca de 44% da original (na potência mínima). O alerta de troca, a 95%, vem muito antes.
- Um filtro quase sem capacitância (20% da original) **amplifica** o ripple por ressonância com a indutância do cabo (44% pico a pico, contra 16% sem filtro). Um filtro defeituoso pode ser pior que nenhum.
- Prejuízo evitado pelo filtro mais o módulo: cerca de R$ 104 mil a R$ 113 mil por ano na planta do Pecém (modelo de dano proporcional), com estimativas de custo do equipamento, vida de referência, preço do filtro e do módulo. Com envelhecimento rápido (5% de perda em 3 anos) e ninguém percebendo, a vida estimada do eletrolisador cai de 14,4 para 12,1 anos (prejuízo de cerca de R$ 129 mil por ano).
