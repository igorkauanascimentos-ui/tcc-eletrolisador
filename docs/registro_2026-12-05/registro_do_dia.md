# Registro do dia 5 de dezembro de 2026

Escrito para: o Igor, para o TCC (registro diário com texto, prints e código).

## Tarefas de hoje

1. **Ótimo com a regra nova (espera de 2 h e tempo mínimo entre partidas): feito.**
   - Havia um erro de sinal na restrição "partida só se a pilha está ligada". Com ele, o ótimo perdia do controlador em 362 de 365 dias. Foi corrigido em `controlador/otimo.py`.
   - Agora o ótimo é igual ou melhor que o controlador. Teste: `test_aj_otimo_regra_nova.py`.
   - Cenário A (2025, H₂ a R$ 22/kg): controlador R$ 422 mil, ótimo R$ 431 mil.

2. **Restrições de segurança nos anos de 2025: feito. Não atuam.**
   - Com o clima de 2025, a maior temperatura da pilha é 65,6 °C (limite de 70 °C). Nenhum limite é atingido, então os anos não mudam com as restrições.
   - Elas atuam nas condições de estresse do catálogo (`controlador/condicoes.py`).
   - Teste: `test_ak_restricoes_nos_anos.py`.

3. **Conversor (retificador) e armazenamento (tanque) como programas próprios: feito, e já recebem dados da planta.**
   - `conversor/retificador.py`, porta 5300. Converte energia AC em DC com a eficiência da planta (94,61 %).
   - `armazenamento/tanque.py`, porta 5400. Guarda o hidrogênio produzido. Capacidade de 500 kg (estimativa).
   - Correção feita depois do registro inicial: o tanque perdia horas com produção igual à da hora anterior. Agora conta pelo contador de horas da planta (HR22, `planta_virtual/medicoes.py`).
   - Teste: `test_al_conversor_e_tanque.py`.
   - Ainda não há uma execução do dia inteiro com o painel lendo os dois.

4. **Aprimoramento da IA: módulo feito; resultado no ano não ajuda.**
   - Foi feito um aprendizado do erro da previsão por faixa de irradiância (baixa, média e alta), em `estimacao/previsao_faixas.py` e `controlador/aprendizado_faixas.py`.
   - Resultado no cenário A (2025): R$ 422.233 com a correção, R$ 422.236 sem. Fatores finais: 1,09 (baixa), 1,06 (média), 1,00 (alta).
   - Conclusão: a correção por faixa não melhora a decisão neste ano. Fica registrado como resultado negativo.
   - A interface própria de IA é do Igor. O painel de IA atual (`painel/ia.html`) continua disponível.

## Resultados do dia

Cenário A (sol, Pecém), 2025, H₂ a R$ 22/kg:

| Estratégia | Margem no ano | H₂ (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 118 mil | 65,8 | 730 |
| Escalonada | R$ 155 mil | 66,1 | 737 |
| Controlador | R$ 422 mil | 55,3 | 365 |
| Ótimo | R$ 431 mil | 54,7 | 363 |

Cenário B (corte do Cumaru e rede, tarifa Cosern), 2025, H₂ a R$ 22/kg:

| Estratégia | Margem no ano | H₂ (t) | Partidas | Energia comprada (MWh) |
|---|---|---|---|---|
| Ingênua | −R$ 789 mil | 179,6 | 730 | 3.966 |
| Escalonada | −R$ 962 mil | 180,8 | 730 | 4.121 |
| Controlador | R$ 718 mil | 142,2 | 542 | 2.210 |
| Ótimo | R$ 925 mil | 140,7 | 581 | 1.755 |

O controlador fica a 78% do ótimo, com o ótimo já na regra nova.

## Prints

Em `prints/` (copiados de `painel/capturas/`):
- `aba_tabela_hora_12.png`: tabela de sensores e decisão, hora 12.
- `aba_canal_hora_12.png`: gráfico por canal, hora 12.
- `aba_3d_hora_12.png` e `painel_3d.png`: aba 3D (ainda sem o modelo 3D definitivo).
- `painel_ia.png`: painel de IA.
- `aba_canal_hora_12_no_CLP.png`, `aba_canal_hora_12_no_ESP32.png`, `aba_canal_hora_12_no_API_validar_1.png`: testes de falha (CLP desligado, ESP32 desligado, API desligada).
- `aba_tabela_hora_12_dia_falha.png`: dia com falha de sensor.

## Código

Em `codigo/` (cópias dos arquivos de hoje; o original continua no projeto):
- `otimo.py`, `restricoes.py`, `desgaste_aprende.py`, `aprendizado_faixas.py`, `previsao_faixas.py`, `retificador.py`, `tanque.py`.
- Testes: `test_aj_otimo_regra_nova.py`, `test_ak_restricoes_nos_anos.py`, `test_al_conversor_e_tanque.py`, `test_am_previsao_por_faixa.py`.

## Limitações de hoje

Estão em `docs/limitacoes.md`. Principais:
- O ótimo é uma régua (conhece o dia inteiro), não um operador real.
- A correção de previsão por faixa não ajudou no ano de 2025.
- Conversor e tanque ainda não estão na malha.
- Wokwi (ESP32) sem conexão desde a instabilidade do serviço.
- Túneis da Cloudflare mudam quando reiniciam.

## Pendente

Nada pendente de execução. Os números do cenário B já estão atualizados nos documentos.

## Amanhã

Malha completa: planta, sensores, CLP, API, conversor, pilhas e tanque. Depois, o 3D (feito pelo Igor), a interface final, as simulações A e B com eventos (nuvem, corte, preço, falha), testes e melhorias.
