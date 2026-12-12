# Próximos passos (a partir de 12/12/2026)

Escrito para: o Igor. Ordem sugerida. Cada item diz quem precisa agir.

## Depende do Igor (respostas que destravam o trabalho)

1. **Mostrar o que o CLP aplicou no painel de operação:** autorizar a mudança na API (guardar as cargas aplicadas no `_ultima`).
2. **Trilha completa do registro de análise:** autorizar a ligação do registro de evidências ao `/decisao`.
3. **Verificação visual:** abrir `ia.html` e `operacao.html` no navegador e mandar prints. Passos em `docs/superpowers/sdd-ia-controle/reports/task-6-report.md` e `redesign-operacao-report.md`.
4. **Commit e untrack dos logs:** autorizar o commit do estado atual e a remoção dos `dados/log_*.txt` do controle de versão.
5. **Sombra passageira:** confirmar se fica indisponível na banca ou se vai para uma simulação de 1 minuto.

## Sem depender de ninguém (o assistente faz quando autorizado)

6. **Plano da IA que aprende com as saídas:** potência, H₂ produzido e valor gasto. Escrever o plano (`writing-plans`) e aprovar com o Igor antes de codar.
7. **Revisão final do plano da IA:** decidir sobre `PENALIDADE_RISCO_R` (manter como reserva por decisão do Igor; revisar no fim).
8. **Texto do TCC:** aplicar as escritas marcadas em `docs/diario_de_mudancas.md` (seções ESCRITA), sem alterar o texto sem pedido explícito (regra do `CLAUDE.md`).
9. **Tegani:** conferir no PDF as Tabelas 1 e 5 e as Seções 2.2 e 2.3 quando o Igor tiver o arquivo (o agente já leu a versão HTML).
10. **Pesquisa de ripple:** o agente do Igor confirma a cobertura nos anais (CBA, SBSE, COBEP/SPEC), que não foram acessados.

## Já feito (para não repetir)

- IA de controle em seis tarefas, revisadas, com 268 testes passando.
- Repositório privado no GitHub com o primeiro commit.
- Painel de operação criado (sem verificação visual ainda).
- Launcher `abrir_painel.bat` corrigido.
- Contexto completo em `docs/contexto_2026-12-12.md`.
