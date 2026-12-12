# O que foi feito, em português simples

Escrito para: o Igor, para estudar antes da banca. Explica cada peça e o que ela prova.

## A ideia em uma frase

Um controlador decide, a cada hora, quantas pilhas do eletrolisador ligar e com que carga. A decisão passa por um programa separado, que faz o papel de CLP, e depois a planta mostra o que aconteceu. Cada peça é um programa diferente, e elas só se falam por mensagens.

## Onde fica cada coisa

| Pasta | O que tem | Quem fez |
|---|---|---|
| `planta_virtual/` | a planta: sol, pilhas, consumo, hidrogênio | nós (o Claude), com os números de Silva (2024) |
| `clp/` | o CLP de demonstração: confere os pedidos e recusa os ruins | nós; roda como programa Modbus |
| `api/` | a API: recebe a situação da hora, decide e envia ao CLP | nós |
| `controlador/` | a regra de custo, as regras fixas e o ótimo | nós |
| `estimacao/` | a estimação da taxa de desgaste (RLS) | nós |
| `testes/` | os testes automáticos de cada etapa | nós |
| `dados_demo/` | os dados de entrada e os resultados (sol, PLD, corte, previsão) | baixados de ONS, CCEE e Open-Meteo |
| `firmware/teste_wokwi_api/` | o programa do ESP32 que roda no Wokwi | nós; roda no site do Wokwi |
| ScadaBR (instalado) | a tela de supervisão que lê o CLP | software externo, gratuito |
| Node-RED (instalado) | ferramenta visual, não está em uso | software externo; pode ser removido depois |

## As peças, uma por uma

**1. Planta virtual.** É a conta de como o eletrolisador funciona. Ela recebe a carga pedida de cada pilha e calcula o consumo de energia e o hidrogênio. A curva de tensão foi ajustada aos quatro pontos medidos por Silva (2024). O consumo fica perto de 63,04 kWh por quilo, que é o valor medido na planta real.

**2. CLP.** Um programa que fica esperando pedidos pela rede (protocolo Modbus). Ele confere cada pedido: carga acima de 100% é recusada, carga abaixo de 15% também, e pedido maior que a energia disponível do sol também. Se o controlador ficar mudo por mais de 60 segundos, o CLP desliga tudo sozinho (watchdog).

**3. API.** Um programa que recebe a situação de cada hora, decide a carga com a regra de custo e envia o pedido ao CLP. Ela não aplica nada sozinha: a decisão só vale se o CLP aceitar.

**4. Controlador de custo.** Para cada hora, testa as combinações de carga que cabem na energia e escolhe a que dá a maior margem. A margem é o valor do hidrogênio menos o desgaste da pilha, menos o custo de cada partida (religar), menos a energia comprada (só no cenário B). Olha também as próximas 12 horas da previsão do tempo, e só troca de decisão se a melhora for maior que a histerese (R$ 20).

**5. Regras fixas.** Três jeitos simples de operar, para comparar: a ingênua (liga as duas pilhas com a mesma carga sempre que pode), a escalonada (enche a pilha A primeiro) e a sempre ligada (só no cenário B).

**6. Ótimo.** A melhor operação possível, sabendo o dia inteiro de antemão. Nenhum operador real consegue isso. Ele serve de régua: quanto mais perto do ótimo, melhor. Foi calculado com o HiGHS, um programa gratuito de otimização.

**7. Estimação da taxa (RLS).** Uma conta que se corrige a cada medição de tensão. A taxa verdadeira da planta virtual fica escondida, e o estimador só vê as medições com ruído. Nos testes, ele chega a menos de 3% de erro em 60 dias.

## Os dois cenários

**Cenário A (Pecém).** Só o sol. Não há rede, então a energia é grátis mas limitada ao que o sol dá. Dados: sol real do Open-Meteo (2025) e previsão do dia anterior, também do Open-Meteo.

**Cenário B (João Câmara III).** Um conjunto eólico (Conj. Cumaru) que perde energia por corte do ONS. A energia cortada é grátis. O resto é comprado da rede pelo PLD horário da CCEE. Dados: corte real do ONS (2025) e PLD de 2025. A previsão do corte é a do mesmo horário do dia anterior (uma premissa simples).

## Resultados do ano de 2025

Hidrogênio a R$ 22/kg (estimativa do projeto), tarifa zero no cenário B.

**Cenário A (sol), versão antiga (superada pela tabela refeita mais abaixo, com R$ 422 mil):**

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 191 mil | 68,4 | 730 |
| Escalonada | R$ 106 mil | 68,7 | 855 |
| **Controlador** | **R$ 466 mil** | 57,0 | 365 |
| Ótimo | R$ 474 mil | 56,7 | 364 |

O controlador ganha cerca de R$ 275 mil por ano da ingênua e fica a 2% do ótimo. Ele faz uma partida por dia, em vez de centenas.

**Sensibilidade ao preço do hidrogênio (cenário A, ano todo):**

| Preço do H2 | Ingênua | Escalonada | Controlador | Ótimo |
|---|---|---|---|---|
| R$ 20/kg | R$ 55 mil | −R$ 290 mil | R$ 352 mil | R$ 361 mil |
| R$ 30/kg | R$ 739 mil | R$ 400 mil | R$ 892 mil | R$ 930 mil |
| R$ 40/kg | R$ 1,42 mi | R$ 1,09 mi | R$ 1,51 mi | R$ 1,56 mi |

O controlador ganha das duas regras em todos os preços.

**Cenário B (corte e rede), tarifa zero:**

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 1,92 mi | 179,6 | 730 |
| Escalonada | R$ 1,83 mi | 180,8 | 730 |
| **Controlador** | **R$ 1,95 mi** | 160,4 | 546 |
| Ótimo | R$ 2,02 mi | 167,5 | 619 |

Aqui o controlador ganha pouco da ingênua (cerca de 1%). A tarifa zero é uma premissa que favorece a compra de energia, então o resultado precisa de uma sensibilidade com tarifa.

**Cenário B com tarifa de R$ 100/MWh (além do PLD):**

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 1,53 mi | 179,6 | 730 |
| Escalonada | R$ 1,42 mi | 180,8 | 730 |
| **Controlador** | **R$ 1,63 mi** | 153,0 | 544 |
| Ótimo | R$ 1,73 mi | 155,2 | 591 |

Com tarifa, o controlador ganha R$ 104 mil por ano da ingênua (cerca de 7%) e fica a 94% do ótimo.

## Premissas que precisam ser ditas na banca

Estas são escolhas do projeto, não vieram do TCC. Cada uma precisa aparecer no texto como premissa, com o motivo:

- **Preço do hidrogênio: R$ 22/kg.** Não existe preço público no Brasil. Usamos uma faixa de R$ 20 a R$ 40.
- **Custo de troca da pilha: R$ 1,44 milhão.** Vem de 15% de um capital de US$ 1.400/kW, com câmbio de R$ 5,5. O capital é uma estimativa antiga, sem fonte forte.
- **Curva de desgaste por carga.** Vai de 3,5 vezes em carga baixa até 1 vez a partir de 50%. O TCC diz 3,5 vezes, mas a curva exata da Figura 6 não foi lida.
- **Tarifa de energia no cenário B: zero, por enquanto.** Precisa ser fechada com a conta de tarifas e encargos.
- **Previsão do corte no cenário B: a do mesmo horário do dia anterior.** É uma previsão simples.
- **Horizonte de 12 horas da previsão.** Escolha do projeto.

## O que ainda falta

1. **Tarifa do cenário B.** Rodar com tarifa de R$ 100/MWh (já em andamento) e fechar o valor.
2. **Tela do ScadaBR.** Ligar os pontos de carga da pilha BC e o contador, e montar a tela com os números que a banca vai ver.
3. **Wokwi com a decisão nova.** O ESP32 precisa mandar a previsão e mostrar a decisão do controlador. Isso exige rodar no navegador (pelo seu agente).
4. **Conferência do clima de Pecém com Silva (2024).** Comparar a geração estimada com a medida.
5. **Texto do TCC.** Atualizar os capítulos 8 e 9 com os resultados, as premissas e as limitações.
6. **Limitações que devem ser ditas:** o CLP é um programa de demonstração, não um CLP industrial; o desgaste vem da literatura, não de medição de longo prazo; a estimação de taxa não usa a temperatura, como o TCC prevê; o controlador usa previsão real do Open-Meteo, com erro de verdade.

## Cenário B com a tarifa fechada (Cosern, Verde A4, 2025)

Inclui a tarifa de energia fora da ponta (R$ 157,3/MWh) e na ponta (R$ 2.662/MWh), mais o custo fixo de demanda contratada (R$ 607 mil por ano, igual para todas as estratégias). H2 a R$ 22/kg.

| Estratégia | Margem no ano | H2 (t) | Partidas | Energia comprada (MWh) |
|---|---|---|---|---|
| Ingênua | −R$ 789 mil | 179,6 | 730 | 3.966 |
| Escalonada | −R$ 962 mil | 180,8 | 730 | 4.121 |
| Controlador | R$ 694 mil | 140,7 | 542 | 2.181 |
| Ótimo | R$ 867 mil | 139,9 | 581 | 1.781 |

O controlador ganha cerca de R$ 1,48 milhão por ano da regra ingênua e fica a 80% do ótimo. A diferença vem de evitar a ponta e de comprar menos energia da rede.

Premissas dessa tarifa: ESS, EER e CCEE estimados em R$ 20/MWh (premissa); fator de tributos 1,41 (caso conservador); ponta de 3 horas (18h a 20h, a confirmar com a Cosern).

## Aprendizado do erro da previsão (cenário A)

O fator de correção da previsão ficou perto de 1 (0,998 no fim do ano), e a margem não mudou (R$ 465.931 com e sem aprendizado). A previsão não erra de forma proporcional: superestima dias nublados e acerta dias limpos. Um fator único não captura isso.

Testamos então um fator por faixa de irradiância (baixa, média e alta). Os fatores finais ficaram em 1,09 (baixa), 1,06 (média) e 1,00 (alta). A margem do cenário A ficou igual: R$ 422.233 com a correção por faixa e R$ 422.236 sem. Ou seja, nesse ano a correção não melhora a decisão. Fica registrado como resultado, não como ganho.

## Atualização: modelo solar validado com o SAM

O modelo solar passou a usar um desempenho de 76% (perdas do sistema de 14%, inversor de 96% e perda por temperatura das placas, de cerca de 8%). A referência é o SAM (PVWatts, NREL) com o clima do Pecém em 2025: 4.999 MWh por ano, contra 5.065 MWh do nosso modelo (diferença de 1,3%).

Com isso, os números do cenário A mudam (hidrogênio a R$ 22/kg, ano de 2025):

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 118 mil | 65,8 | 730 |
| Escalonada | −R$ 19 mil | 66,1 | 908 |
| Controlador | R$ 422 mil | 55,3 | 365 |
| Ótimo | R$ 431 mil | 54,7 | 363 |

Os números do cenário A antes desta atualização (R$ 466 mil e outros) não valem mais. O cenário B não usa o sol, então continua igual.

## Anos de 2025 refeitos (depois dos itens 1 a 6 do checklist)

Com histórico de saúde, estado de espera, tempo mínimo entre partidas, desempate pela pilha menos gasta e restrições de segurança.

**Cenário A (sol, Pecém), H₂ a R$ 22/kg:**

| Estratégia | Margem no ano | H₂ (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 118 mil | 65,8 | 730 |
| Escalonada | R$ 155 mil | 66,1 | 737 |
| Controlador | R$ 422 mil | 55,3 | 365 |
| Ótimo | R$ 431 mil | 54,7 | 363 |

**Cenário B (corte do Cumaru e rede, tarifa Cosern), H₂ a R$ 22/kg:**

| Estratégia | Margem no ano | H₂ (t) | Partidas | Energia comprada (MWh) |
|---|---|---|---|---|
| Ingênua | −R$ 789 mil | 179,6 | 730 | 3.966 |
| Escalonada | −R$ 962 mil | 180,8 | 730 | 4.121 |
| Controlador | R$ 718 mil | 142,2 | 542 | 2.210 |
| Ótimo | R$ 925 mil | 140,7 | 581 | 1.755 |

O ótimo já usa a regra nova de partida (espera de 2 h e tempo mínimo entre partidas). Com ela, o controlador fica a 78% do ótimo (distância de 22%) e ganha cerca de R$ 1,51 milhão por ano da regra ingênua.
