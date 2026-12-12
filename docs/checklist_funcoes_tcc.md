# Checklist: o que o supercontrolador deve fazer, segundo o TCC (v5)

Fonte: seções 5.3, 5.8, 7.4 a 7.7, 8.2 a 8.5 e 9 do TCC. Estado = o que o código faz hoje.

## Lê (sensores e dados de entrada) — seção 8.3 e 8.2
| Item | Origem (TCC) | Estado |
|---|---|---|
| Potência disponível do sol | 8.3 | pronto (sensor de potência solar → CLP → API) |
| Sinal de corte do ONS | 8.3 | parcial (corte entra no cenário B, ainda não pelo CLP) |
| Tensão de cada pilha | 8.3 | pronto como sensor de tensão (ainda falta o sensor separado por pilha) |
| Corrente de cada pilha | 8.3 | pronto (sensor de corrente A e BC) |
| Produção de H₂ | 8.3 | pronto (sensor de vazão) |
| Temperatura da pilha | 8.2 e 8.3 | pronto (sensor, estimativa do projeto) |
| Temperatura e umidade do ambiente | seção de ambiente (do Igor) | pronto (sensores, dado real) |
| Pressão | 8.2 | pronto (sensor, estimativa) — com limite na decisão |
| Condutividade da água | 8.2 | pronto (sensor, estimativa) — com limite na decisão |
| Teor de H₂ no O₂ | 8.2 | pronto (sensor, estimativa) — com limite na decisão |
| Potência da usina | 8.2 | pronto (é o sensor de potência solar) |
| Preço horário da energia (PLD) | 8.3 | pronto no cenário B (dado real, CCEE) |
| Previsão do tempo | 8.3 | pronto (Open-Meteo, previsão do dia anterior) |
| Estado de cada pilha (tensão, corrente, temperatura, horas, partidas, desgaste acumulado) | 8.3 | pronto: histórico por pilha (horas, partidas, desgaste) e endpoint /saude |
| Detectores de H₂ e de chama | 8.3 | **não entram na decisão** (é segurança da planta, como o Igor pediu) |

## Decide e pede (ao CLP) — seções 7.5 e 8.3
| Item | Origem (TCC) | Estado |
|---|---|---|
| Margem = valor do H₂ − energia − desgaste − partida | 7.5 | pronto (cenários A e B) |
| Escolher quantas pilhas e em que carga | 7.5 | pronto (combinações de A × BC) |
| Carga mínima de 15% | 7.5 | pronto (CLP recusa abaixo de 15%) |
| Histerese (não liga e desliga por pouca variação) | 7.5 | pronto (R$ 20, estimativa) |
| Desempate: prefere a pilha de menor desgaste acumulado | 7.5 e 8.4 | pronto (opções com margem até R$ 1 da melhor) |
| Estado "em espera" (além de ligada e desligada) | 7.5 e 8.3 | pronto: parada até 2 h = em espera (religar sem partida); depois, desligada (estimativa) |
| Não ligar sem cumprir a partida (tempo mínimo) | 8.4, passo 4 | pronto: mesma pilha só religa 2 h após a última partida (estimativa) |
| Limites de segurança e qualidade (temperatura, pureza, pressão, condutividade) | 8.2 e 8.3 | pronto (estimativas, com a origem marcada) |
| Previsão de troca da pilha | 7.4 e 7.5 (c2) | pronto: fração da vida usada, custo da troca consumido e dias até a troca (/saude) |
| Ordem de ativação entre pilhas | 5.4 e 7.5 | parcial (o ganho decide a ordem; falta a regra explícita de revezamento) |
| Conferência com regras fixas (ingênua, escalonada, sempre ligada) | 7.5 | pronto |
| Ótimo (HiGHS) como régua | 7.6 | pronto |

## Aprende — seções 5.8 e 7.7
| Item | Estado |
|---|---|
| Taxa de desgaste corrigida pelas medições de tensão (RLS) | pronto (planta de teste; ligado à decisão no cenário B e A) |
| Erro da previsão do tempo aprendido | pronto como módulo; **não mudou a decisão** (fator único não captura o erro) |
| Correção pela temperatura da pilha | pronto: estimador de duas grandezas, testado e ligado ao aprendizado do ano (taxa 9,01 contra 9,0; margem 5 % abaixo da referência, ver limitações) |

## Registra e mostra — seções 8.4 e 8.5
| Item | Estado |
|---|---|
| Registro das mensagens entre as peças (com código encadeado) | pronto |
| Histórico de saúde de cada pilha (horas, partidas, desgaste, previsão de troca) | pronto (/saude) |
| Painel com situação, decisão, motivo e saúde das pilhas | pronto: painel da IA (painel/ia.html) com sensores, saúde, decisão e restrições |
| Ganho em relação à regra fixa | pronto (tabelas e sensibilidade) |

## Condições que a simulação deve gerar (problemas que o TCC resolve)
| Condição | Estado |
|---|---|
| Nuvem passando (sol cai) | pronto (dia 28/04/2025) |
| Corte do ONS (cenário B) | pronto (dado real) |
| Preço alto na ponta (cenário B) | pronto (tarifa da ponta) |
| Temperatura da pilha alta | parcial (limite na decisão; falta cenário próprio) |
| Qualidade da água fora da faixa | parcial (limite; falta cenário próprio) |
| Falha de sensor | pronto (CLP detecta; API para as pilhas) |
| Falha da API | pronto (CLP leva ao modo padrão) |
| Noite e sol fraco | pronto (dia e cenário A) |

## Resumo do que falta, em ordem
1. (feito) Histórico de saúde por pilha e desempate pela menor saúde gasta.
2. (feito) Estado "em espera" e tempo mínimo entre partidas. Limitação: o ótimo e as regras fixas ainda não usam essas regras; a avaliação já usa.
3. (feito) Previsão de troca da pilha, com o custo de troca.
4. Condições com cenário próprio: temperatura alta, água fora da faixa.
5. (feito) Correção do aprendizado pela temperatura.
6. (feito) Painel da IA com o histórico de saúde (painel/ia.html).
