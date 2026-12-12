# Limitações do projeto (aba para ir preenchendo)

Escrito para: o Igor. Cada limitação diz o que é, por que existe e o que fazer para resolver. Atualizado a cada item.

## Premissas que são estimativas (não têm medição pública)
- **Temperatura da pilha:** 27 °C parada, +33 °C a plena carga. Sem medição pública para Pecém. Dizer na banca.
- **Pressão de operação (30 bar), condutividade da água (0,5 µS/cm) e pureza do H₂ no O₂ (0,3 %):** faixas típicas, sem medição do caso. Dizer na banca.
- **Limites de segurança e qualidade** (70 °C, 35 bar, 1 µS/cm, 2 % de H₂ no O₂): estimativas. Não há norma fechada para este caso.
- **Erro típico de cada sensor** (1 % a 5 %): estimativa de sensor industrial comum.
- **Tempo em espera (2 h) e tempo mínimo entre partidas (2 h):** o TCC cita os estados, mas não dá o tempo.
- **Custo de troca (R$ 1,44 mi), capital (US$ 1.400/kW), preço do H₂ (R$ 22/kg):** estimativas antigas, sem fonte forte.
- **Curva de desgaste por carga** (3,5× em carga baixa até 1× a partir de 50 %): a Figura 6 do TCC não foi lida com precisão.
- **Tarifa ESS, EER e CCEE (R$ 20/MWh), fator de tributos (1,41) e ponta de 3 h (18h a 20h):** estimativas a confirmar com a Cosern.
- **Previsão do corte no cenário B:** mesmo horário do dia anterior (simples).

## Modelo e comparação
- **O ótimo usa a regra nova** (espera de 2 h e tempo mínimo entre partidas), mas as regras fixas (ingênua e escalonada) não usam. Isso é de propósito: são referências simples. Ainda é uma régua, não o melhor possível de qualquer operador real, porque conhece o dia inteiro.
- **Os limites de temperatura, pureza, pressão e condutividade não mudam os números de 2025**, porque nenhum é atingido no clima normal (pior caso de temperatura da pilha: 65,6 °C, contra o limite de 70 °C). Eles atuam nas condições de estresse do catálogo. Verificado no teste `test_ak_restricoes_nos_anos`.
- **Pressão, condutividade e pureza não afetam a produção** no modelo físico (são só sensores de segurança e de qualidade).
- **O aprendizado do erro da previsão não mudou a decisão.** Um fator único (R$ 465.931 com e sem) não captura o erro, que muda com a nuvem. Com um fator por faixa de irradiância (baixa, média, alta), a margem do cenário A ficou igual: R$ 422.233 com a correção e R$ 422.236 sem. Os fatores finais foram 1,09 (baixa), 1,06 (média) e 1,00 (alta), ou seja, a correção é pequena no ano de 2025. Não melhora a decisão nesse caso.
- **Os anos de 2025 foram refeitos** com histórico, espera e desempate. As restrições de segurança foram conferidas nos anos: não atuam em 2025 (temperatura máxima da pilha de 65,6 °C, contra 70 °C). Em condições de estresse, elas atuam no catálogo.

## Software e integração
- **O CLP é um programa Python de demonstração**, não um CLP industrial. A lógica de limites é a mesma, mas o hardware é simulado.
- **O histórico de saúde fica na memória da API.** Se a API reiniciar, zera. Numa usina real, precisaria ser gravado.
- **O conversor (retificador, porta 5300) e o armazenamento (tanque, porta 5400) são programas próprios,** com testes (test_al). Já recebem os dados da planta. O tanque conta uma hora de produção a cada publicação da planta (contador no HR22), mesmo que a produção seja igual à da hora anterior. Antes, horas iguais seguidas eram perdidas. O tanque usa capacidade estimada de 500 kg.
- **A malha completa sobe com um comando** (`python -m malha.subir_tudo subir`; `parar` para tudo). Ainda não há uma execução do dia inteiro com todos os programas e o painel lendo o tanque e o retificador.
- **O ESP32 no Wokwi não conecta** desde a instabilidade do Wokwi; os arquivos estão prontos, mas o teste de integração ainda não rodou de novo.
- **Os endereços públicos (túneis da Cloudflare) são temporários.** Mudam se o túnel reiniciar. Para a banca, precisa de hospedagem fixa.
- **O 3D da planta ainda não existe**; vai ser feito como artefato e conectado depois.

## Previsão de troca (item 3)
- **O ritmo de desgaste vem do histórico da própria simulação.** Com poucos dias, o ritmo é instável e a previsão de dias até a troca varia muito. Numa usina real, precisaria de meses de dados.
- **O custo da troca consumido** usa o capital estimado (R$ 1,44 mi). Mudando o capital, muda a previsão.

## Aprendizado
- **A correção pela temperatura usa um coeficiente térmico escondido na planta de teste** (5 µV/(°C·h)). Não existe medição pública desse coeficiente. A correção só é testada numa planta virtual.
- **A temperatura da pilha usada no aprendizado é a do modelo** (ar + aquecimento pela carga), não medida.
- **O aprendizado chega à taxa verdadeira (9,01 µV/h contra 9,0), mas a margem fica 5 % abaixo da referência** que já conhece a taxa (310 mil contra 327 mil no ano). O custo vem das primeiras semanas, quando a estimativa ainda oscila. Um início com incerteza moderada evita isso, mas não converge no ano; por isso ficou sem prior. Precisa de mais estudo.
- **A estimação da taxa de desgaste funciona numa planta de teste**, não numa planta real.

## Painel da IA (item 6)
- **O painel lê a API a cada 2 segundos**, mas a API precisa estar no ar. Se ela cair, o painel mostra "API fora do ar".
- **O painel não tem teste automático de tela**; foi conferido por captura.
- **O histórico de saúde mostrado no painel zera se a API reiniciar** (ver limitação de histórico).

## Malha completa (dia 10/12)
- **O custo de partida (R$ 1.015, de 150 µV) domina a decisão.** Depois de uma nuvem, a pilha fica parada até o fim do dia mesmo com sol voltando (28/04: parada das 11h às 16h). A fonte dos 150 µV precisa ser confirmada; testar um valor menor como sensibilidade.
- **O tanque não entra na decisão.** O H₂ tem destino de consumo interno (resfriamento do turbogerador, no lugar do cinza); os R$ 22/kg são valor de referência (custo evitado), não receita. Como no cenário A o preço é fixo, guardar não rende, e o tanque fica fora da decisão. O volume do tanque de Pecém não foi encontrado (500 kg é estimativa). No cenário B, sem saída modelada, enche em cerca de um dia e meio.
- **No cenário B, a previsão do corte é "mesmo horário do dia anterior".** Num dia em que o corte não vem, o controlador compra energia cara e perde dinheiro (28/04: R$ 5.708 de compra para R$ 4.073 de H₂).
- **O corte da usina inteira (até 109 MW) passa do registrador de 16 bits.** O registrador satura em 65.535 kW. A decisão recebe o valor real pela API.
- **Falhas de sensor (corrente A) e de CLP rodaram na malha** (11/12, nos cenários A e B), com perda de H₂ de 42 kg no A (sem religar) e 51 kg no B (religa às 13h). A perda no A é consequência do custo de partida, não da falha em si.
- **Antes de 11/12, a histerese podia manter uma pilha ligada com sensor de segurança em falha.** Corrigido (teste `test_ao_limite_nao_e_furado_pela_histerese`). Não muda as rodadas sem falha.
- **O corte e o PLD do B usados na malha são do arquivo anual de 2025** (corte real do ONS, PLD da CCEE). A tarifa é a estimativa da Cosern.

## Testes
- **Os testes da interface do painel e do Wokwi não são automáticos.** Foram conferidos por captura de tela.
- **Alguns testes de integração precisam da pilha no ar** (planta, sensores, CLP e API). Rodar com `python -m malha.subir_tudo subir` antes da suíte.
