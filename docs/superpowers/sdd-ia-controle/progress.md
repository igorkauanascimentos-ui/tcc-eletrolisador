# SDD ledger — plan: docs/superpowers/plans/2026-12-11-ia-controle.md

Spec: docs/superpowers/specs/2026-12-11-ia-controle-design.md

Ruling (11/12): projeto sem git. Não iniciei repositório na pasta do Igor. Pacote de revisão = diferença entre snapshot tirado antes da tarefa e o estado atual dos arquivos tocados. Snapshots em scratchpad da sessão. Motivo: git init muda a pasta do Igor e não foi pedido. Custo se errado: revisão sem histórico de commits; reversível (basta criar git depois).

Ruling (11/12): passo de commit vira "rodar a suíte" (Global Constraints do plano).

Ruling (11/12): modelos: implementador sonnet, revisor sonnet (tarefas mecânicas e de módulo isolado), Tarefa 6 é verificação manual.

Tarefas:
Tarefa 1: iniciada (manifesto antes em manifest-antes-task1.txt)
Tarefa 1: implementada (subagente DONE, 238 passes com a malha no ar). Arquivos: controlador/evidencias.py, testes/test_ba_evidencias.py. Revisão de spec e qualidade em andamento.
Task 1: complete (sem git; arquivos controlador/evidencias.py e testes/test_ba_evidencias.py; revisão spec e qualidade aprovadas; suíte completa 238 passes relatada pelo implementador)
Tarefa 2: brief escrito; manifesto antes em manifest-antes-task2.txt
Tarefa 2: implementada (subagente DONE_WITH_CONCERNS: brief dizia 10 testes e listava 9; implementados os 9. Ruling: os 9 listados bastam, o brief tem a lista como fonte). Suíte completa relatada: 247 passes. Arquivos: controlador/hipoteses.py, testes/test_bb_hipoteses.py, constantes acrescentadas no fim de controlador/premissas.py (valores existentes intactos, conferido por grep). Revisão em andamento.
Task 2: complete (review spec e qualidade aprovadas; 247 passes relatados)
Tarefa 3: brief escrito; manifesto antes em manifest-antes-task3.txt
Tarefa 3: implementada (DONE; 253 passes com a malha no ar). Revisão: spec e qualidade aprovadas.
Ruling (12/12): PENALIDADE_RISCO_R fica como constante reservada, porque o brief pede a fórmula com penalidade. Custo: uma constante sem uso. Revisar ao fim do plano e remover se nenhuma tarefa a usar.
Task 3: complete (spec e qualidade aprovadas)
Tarefa 4: brief escrito; manifesto antes em manifest-antes-task4.txt
Task 4: complete (spec e qualidade aprovadas; 258 passes)
Ruling (12/12): sombra_passageira não é representável na malha horária (passo de 1 hora). Tarefa 5 entrega o cenário como "indisponível" com aviso, e a simulação de 1 minuto fica para decisão do Igor. Custo se errado: a banca não vê a sombra na interface até essa decisão.
Ruling (12/12): cenários reais vêm dos CSV de dados_demo (base 150 µV, sem sufixo): nuvem=A_nuvem, falha_sensor=A_falha_sensor, falha_clp=A_falha_clp, corte_preco_alto=B_eventos.
Tarefa 5: brief escrito; manifesto antes em manifest-antes-task5.txt
Tarefa 5: implementada (DONE_WITH_CONCERNS). Ruling (12/12): "sem decisão (API ou CLP fora)" não é ação, então sai da contagem horas_com_decisao. Aplicado em api/cenarios.py linha 17. Custo se errado: contagem de horas de ação subestimada em dias de falha. Observação de processo: o implementador escreveu teste e código juntos, sem ver a falha inicial; o revisor deve conferir pelo menos um teste contra a implementação.
Tarefa 5: revisão aprovada em spec e qualidade. Ressalvas: (1) falta teste de horas_com_decisao e horas_clp_recusado; (2) report linha 13 desatualizado. Pedido ao implementador (resumido) para acrescentar teste e atualizar o relatório. Aguardando.
Task 5: complete (revisão aprovada; ressalvas resolvidas: teste de horas_com_decisao acrescentado (8 passam), relatório atualizado)
Tarefa 6: brief escrito; manifesto antes em manifest-antes-task6.txt
Task 6: implementada (DONE_WITH_CONCERNS: não vista em navegador; página exige porta 8090 por CORS; logo-ia.svg criado; sombra com texto indisponível). Revisão em andamento. Verificação manual com o Igor pendente.
Task 6: complete (rerevisão aprovada; spec e qualidade).
Fechamento (12/12): suíte completa com a malha no ar: 268 passed, 0 failed (relatório em reports/suite-final.txt).
Ajuste de teste: testes/test_y_medicoes.py tinha corrida (espera fixa de 1 s; o CLP podia ler a publicação anterior). Trocada por espera de até 8 s que confere os quatro sensores. Tolerância e valores esperados não mudaram.
Pendências abertas: (1) verificação visual da interface pelo Igor no navegador (passos em reports/task-6-report.md); (2) sombra passageira precisa de simulação de 1 minuto; (3) PENALIDADE_RISCO_R sem uso: remover ou manter como reserva; (4) escolha do CLAUDE.md (a, b ou c) ainda pendente em DECISOES.md.
Repositório: commit local 5548a9f criado (431 arquivos). Pendente: login gh (Igor) e criação do repositório privado com push.
Repositório privado criado e código enviado: https://github.com/igorkauanascimentos-ui/tcc-eletrolisador (branch main)
Redesenho do painel de operação: brief em briefs/redesign-operacao-brief.md (criar painel/operacao.*, não tocar ia.html nem API)
