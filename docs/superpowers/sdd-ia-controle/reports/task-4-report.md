# Relatório da Tarefa 4: curva de aprendizado visível

Status: DONE

## Arquivos
- Criado `controlador/aprendizado_painel.py` (função `curva_aprendizado(dias, semente)`, usa `EstimadorRLS`).
- Criado `testes/test_bd_aprendizado_painel.py` (5 testes do brief).
- Alterado `controlador/premissas.py`: acrescentadas no fim `TAXA_VERDADEIRA_V_H = 9e-6` e `RUIDO_MEDICAO_V = 2e-4` (iguais a `desgaste_aprende.py`).

## Testes
- Antes da implementação: falhou na coleta (módulo inexistente).
- Depois: 5 passed.
- Suíte completa com a malha no ar: 258 passed, 1 warning (deprecação do httpx), 164 s. Malha parada em seguida.

## Dúvidas
Nenhuma.
