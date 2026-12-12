# Integrações: dia 1 (cadeia da usina, peça por peça)

Escrito para: o Igor, para acompanhar a integração. Cada linha diz quem é a peça, o que mede ou manda, e com qual programa ela aparece.

## A cadeia, na ordem em que a energia passa

| # | Peça | O que faz | Medições (sensores) | Comandos (o CLP manda) | Programa que aparece |
|---|---|---|---|---|---|
| 1 | Placas solares (usina de 2,98 MWp) | transformam sol em eletricidade DC | potência DC (kW), irradiação | nenhum (não recebem comando) | SAM (solar, gratuito) |
| 2 | Inversor (DC → AC) | converte a energia da usina | tensão e potência de saída | nenhum nesta versão | simulado na planta, mostrado no canal |
| 3 | Retificador (AC → DC da pilha) | ajusta a energia para a pilha, eficiência 94,61% | tensão e corrente DC | nenhum nesta versão | simulado na planta, mostrado no canal |
| 4 | Pilha A (120 células, 3.750 A) | produz hidrogênio | tensão, corrente, carga, H₂ (kg/h) | liga/desliga e carga (0,15 a 1,00) | simulado na planta, mostrado no canal |
| 5 | Pilha BC (142 células, 900 A) | produz hidrogênio | tensão, corrente, carga, H₂ (kg/h) | liga/desliga e carga (0,15 a 1,00) | simulado na planta, mostrado no canal |
| 6 | Tanque de hidrogênio | armazena o hidrogênio | nível, produção acumulada | nenhum | simulado na planta |
| 7 | CLP | recebe as medições, confere os limites, manda as decisões | recebe tudo | pedidos para as pilhas | Python (lógica) + ScadaBR (tela) |
| 8 | Controlador (IA) | decide a cada hora | lê o CLP e a internet | pede ao CLP | software da IA (próprio) |

## Os canais (o que passa de uma peça para outra)

- **Sol:** placas → planta (medição de irradiação e potência) → CLP (registrador HR2).
- **Medições das pilhas:** pilhas → CLP (registradores de entrada IR).
- **Pedido:** IA → CLP (registradores HR0 e HR1, pela API).
- **Aplicação:** CLP → pilhas (carga aplicada, ou recusa com o motivo).
- **Resultado:** pilhas → painel (consumo, hidrogênio).

## Decisões de software (dia 1)

| Parte | Escolha | Motivo |
|---|---|---|
| CLP (lógica) | Python, servidor Modbus TCP (porta 5020) | já testado; OpenPLC arquivado; CODESYS pago |
| Tela do CLP | ScadaBR 1.2 | já instalado e lendo o CLP; tela de supervisão |
| Canal visual (mensagens passando) | Node-RED, com o dashboard FlowFuse | já instalado; mostra os nós e as mensagens passando, no estilo do Wokwi |
| Solar | SAM (NREL) | gratuito, com tela; a banca conhece |
| Eletrolisador | modelo próprio (validado com Silva) | não há software gratuito visual com o nosso modelo de desgaste |
| Software da IA | próprio, separado | é a parte do TCC |

## O que ainda falta fazer no dia 1
1. Registradores de medição de cada pilha e do sol no CLP (tensão, corrente, H₂).
2. Simular inversor e retificador como nós da cadeia (eficiência e potência).
3. Software da IA separado, com logo, nome e tela própria.
4. Fluxo no Node-RED lendo o CLP e mostrando as mensagens.
5. SAM instalado e com a geração solar conectada.
6. Tela do ScadaBR com os novos pontos.
