# Relatório da Tarefa 3: escolha da ação por cálculo

Status: DONE

## Arquivos
- Criado `controlador/escolha.py` (Opcao, Escolha, escolher).
- Criado `testes/test_bc_escolha.py` (6 testes, com o teste substituto de menor custo).
- Alterado `controlador/premissas.py`: acrescentada ao fim `PENALIDADE_RISCO_R = 1.0e9`, sem mexer em valores existentes.

## Testes
- Antes da implementação: falha na coleta (módulo inexistente).
- `python -m pytest testes/test_bc_escolha.py`: 6 passed.
- Suíte completa com a malha no ar: 253 passed, 1 warning (httpx/starlette, não relacionado). Malha parada depois.

## Observações
- Como candidatas inválidas nunca entram na lista, a penalidade é zero para toda opção avaliada; `PENALIDADE_RISCO_R` fica na fórmula do custo (parâmetro `penalidade`), mas não é acionada. Está conforme o brief.
- Em falha de sensor ou CLP, a escolha entre opções zeradas passa pela mesma função de custo e desempate.
- Sem travessão nos arquivos novos. Sem commit.
