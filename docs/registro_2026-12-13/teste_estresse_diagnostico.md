# Teste de estresse do diagnóstico (ano de 2025)

Gerado por `docs/registro_2026-12-13/teste_estresse_diagnostico.py` (13/12/2026).
Cada linha roda o ano inteiro (8.760 horas), com e sem o teto de carga do diagnóstico.
O multiplicador aumenta só o desgaste de operação (TAXA_OPERACAO_V_H), dentro do processo de teste.

| Desgaste de operação | Margem sem diagnóstico (R$) | Margem com diagnóstico (R$) | Diferença (R$) | Horas com corte | Partidas |
|---|---|---|---|---|---|
| x1 (valor base) | 422.236 | 422.236 | 0 | 0 | 365 |
| x3 | 58.674 | -92.570 | -151.244 | 2.368 | 364 |
| x6 | -444.574 | -604.385 | -159.811 | 2.591 | 363 |
| x10 | -1.072.665 | -1.171.597 | -98.932 | 1.868 | 361 |

## Leitura

- No valor base, o diagnóstico nunca age (zero horas com corte). Não existe ganho anual do diagnóstico em 2025.
- Com desgaste maior, o diagnóstico age e piora a margem. O corte de carga (parar ou reduzir pela metade) reduz a produção de hidrogênio mais do que a economia de desgaste.
- Conclusão: o teto de carga atual, com as regras de `controlador/premissas.py`, não se sustenta como ganho. Não deve ser apresentado como ganho no ano.

## Decisão pendente (Igor)

Escolher uma das opções:
1. Manter o diagnóstico só como alerta (sem cortar carga) e descrever o corte como cenário que não compensa.
2. Trocar o corte por uma regra que compare a perda de hidrogênio com a economia de troca antes de cortar.
3. Manter como está e apresentar o resultado negativo como achado.

Nenhuma opção foi aplicada no código ainda.

## Rodada de 15/12/2026: regra nova (só "parar" corta carga)

Decisão do Igor (15/12): "reduzir" vira alerta, e só "parar" zera a carga. A hipótese foi conferida no código:
o fator de carga vale 1,0 de 50% a 100% de carga (`controlador/premissas.py`), então reduzir pela metade não
poupa desgaste por hora e só perde produção.

| Desgaste de operação | Sem diagnóstico (R$) | Com diagnóstico (R$) | Diferença (R$) | Horas com corte |
|---|---|---|---|---|
| x1 (base) | 422.236 | 422.236 | 0 | 0 |
| x3 | 58.674 | 58.674 | 0 | 0 |
| x6 | -444.574 | -444.574 | 0 | 0 |
| x10 | -1.072.665 | -1.072.665 | 0 | 0 |

Nenhum "parar" foi disparado na simulação anual, então o diagnóstico não altera a margem em nenhum dos níveis.
O resultado 3x de 13/12 (perda de R$ 151 mil) era do corte por "reduzir" e não vale mais para o código atual.
