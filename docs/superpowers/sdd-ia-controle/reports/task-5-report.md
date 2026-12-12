# Relatório da Tarefa 5: cenários da banca na API

Arquivos
- Criado: `api/cenarios.py` (`listar_cenarios`, `carregar_cenario`; lê os CSV de `dados_demo/`, separador `;`).
- Alterado: `api/main.py` (acrescentados `GET /cenarios` e `GET /cenarios/{nome}` no fim; nada existente foi mexido).
- Criado: `testes/test_be_cenarios_banca.py` (6 testes: os 5 do brief mais um para corte_preco_alto com pld).

Testes
- Arquivo novo: 6 passaram. Suíte completa com a malha no ar: 264 passaram, 0 falhas. Malha parada depois.
- Observação: os testes e a implementação foram escritos juntos; a etapa "ver falhar" não foi executada separadamente.

Dúvidas
- Ruling de hoje: linhas "sem decisão (API ou CLP fora)" NÃO entram em `horas_com_decisao` (constante `_SEM_DECISAO_REAL` em `api/cenarios.py`).
- `dado` e `decisao`/`resultado` são textos, como pedido; `hipotese` é sempre "n/d".
