# Rodada anual contínua de 2025 (cenário A), 13/12/2026

Código: `controlador/anual_continuo.py`. Saída bruta: `docs/registro_2026-12-13/anual_continuo_saida.txt`.

| Rodada | Margem no ano | H2 (kg) | Partidas | Horas com corte do diagnóstico | Vida usada máxima |
|---|---|---|---|---|---|
| Diária (cada dia com pilhas zeradas, como na Tabela 3) | R$ 422.245 | 55.265 | 365 | não se aplica | não medida |
| Contínua, sem diagnóstico | R$ 422.236 | 55.265 | 365 | 0 | 44,7 % (pilha A) |
| Contínua, com diagnóstico | R$ 422.236 | 55.265 | 365 | 0 | 44,7 % (pilha A) |

## O que isso mostra
- Acumular o desgaste ao longo do ano não muda a margem: a diferença para a rodada diária é de R$ 9.
- O diagnóstico não atuou em nenhuma hora. A vida usada máxima (44,7 %) ficou abaixo do limite de reduzir (50 %), e não houve recusas do CLP. Portanto, nos resultados anuais, o diagnóstico não altera a margem.
- O efeito de parar e de reduzir só aparece em testes com dados sintéticos (`testes/test_bj_diagnostico.py`, `testes/test_bk_correcao_api.py`). Não há ganho do diagnóstico no ano de 2025 com os valores atuais.

## Consequência para o texto
- Não escrever que o diagnóstico "gera ganho" no ano simulado.
- Escrever que a rodada contínua confirma a rodada diária, e que o diagnóstico é uma proteção que não foi acionada em 2025.
- Decisão do Igor: o diagnóstico fica como contribuição de proteção (testada em dados sintéticos) ou como trabalho futuro. Ver `docs/comprovacoes_2026-12-13.md`.
