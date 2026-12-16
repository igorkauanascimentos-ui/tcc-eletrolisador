# Itens de comprovação: o que é, o que foi feito e o que falta (13/12/2026)

Written for: Igor, para decidir o que entra no TCC antes de 18/12. Explica cada item em linguagem simples.

## O que é "comprovação"
São verificações para mostrar que o modelo e as contas estão certos, feitas por caminhos diferentes. O texto já diz quais estão feitas e quais não. Há seis itens. Para terminar, basta decidir os que ficam de fora.

## Situação de cada item

| # | Item | O que é | Situação |
|---|---|---|---|
| 1 | Planilha de um dia | Refazer um dia inteiro em planilha (LibreOffice Calc ou Excel), com as mesmas fórmulas, para ver se a conta do Python bate | **Não feito.** Não há LibreOffice nem biblioteca de planilha instalados. Precisa de decisão (ver abaixo) |
| 2 | Reprodução de Pontes et al. (2024) | Refazer o cálculo de um trabalho publicado, com dados horários, para comparar | **Não feito.** O artigo não está no projeto. Recomendo tirar do texto |
| 3 | Comparação com Silva (2024) | Comparar a geração solar do modelo com a que Silva publica para a mesma usina | **Feito hoje.** Ver abaixo |
| 4 | Rodada anual contínua com diagnóstico | Rodar 2025 sem zerar as pilhas a cada dia, com o diagnóstico ligado | **Feito hoje.** Ver `docs/registro_2026-12-13/anual_continuo.md` |
| 5 | Efeito do ripple no desgaste | Comparar um dia com e sem os ramos de filtro, medindo o desgaste | **Não feito.** Exige supor um fator de ripple sobre o desgaste. Recomendo deixar como limitação, como já está no texto |
| 6 | Teste de integração no Wokwi | Sensor, CLP e ESP32 trocando dados no simulador | **Feito, segundo você.** O texto ainda diz que falhou. Precisa de correção (ver abaixo) |

## Item 3: Silva (2024)
- Silva publica uma geração média mensal de **424 MWh** para a usina de 3 MWp do Pecém. Isso dá **5.088 MWh por ano**.
- O modelo dá **5.065 MWh** em 2025. A diferença é de **0,5 %**.
- Ressalva: Silva não informa o período das médias, e a irradiação média de 2025 nos dados usados (6,13 kWh/m²/dia) é 3,5 % maior que a citada por ele (5,92 kWh/m²/dia). A comparação mostra a ordem de grandeza, não uma igualdade.

## Erro encontrado no texto v9 (corrigir)
O texto da v9, perto da linha 470, troca os valores do SAM e do modelo:
- Texto atual: "o SAM calculou 5.065 MWh e a conta própria usada no trabalho, 4.999 MWh".
- Correto: **SAM = 4.999 MWh** e **modelo próprio = 5.065 MWh**, diferença de 1,3 %. Conferido pelo cálculo a partir de `dados_demo/ano_2025_sol.csv`.

## Item 4: rodada anual contínua
- Margem de R$ 422.236, contra R$ 422.245 da rodada diária. A diferença de R$ 9 é desprezível.
- O diagnóstico não atuou em nenhuma hora. A vida usada máxima foi 44,7 %, abaixo do limite de 50 %.
- Isso muda a forma de apresentar o diagnóstico (ver decisão 2).

## Item 6: Wokwi
Você disse que a integração funciona, e que o simulador gratuito teve quedas de conexão e travamentos, mas atendeu ao projeto. O texto deve dizer exatamente isso, e não que o teste falhou. Isso fica no prompt da v10.

## Decisões que faltam (até 18/12)
1. **Planilha (item 1).** Opções: (a) você abre a planilha no Excel com as fórmulas que eu gerar e confere um dia; (b) tiramos a frase e deixamos como limitação. Recomendo (b), porque o texto já aceita isso.
2. **Pontes (item 2).** Recomendo tirar a seção 9.5 e a menção na metodologia. Não há artigo no projeto para reproduzir.
3. **Diagnóstico (decisão 2 da revisão anterior).** Pelos resultados, o diagnóstico não atua em 2025. Recomendo apresentá-lo como proteção de segurança, testada com dados sintéticos, e não como ganho no ano.
4. **Efeito do ripple no desgaste (item 5).** Recomendo deixar como limitação e trabalho futuro.

Se você aceitar as recomendações 1 a 4, o que falta para o texto é só o que está no prompt da v10 e no prompt de preços.
