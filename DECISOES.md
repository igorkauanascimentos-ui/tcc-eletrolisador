# Decisões

## Resumo (atualizado em 11/12/2026)

- **Feito hoje:**
  - eventos de falha na malha (sensor de corrente A e CLP, cenários A e B);
  - gerenciador de processos com `derrubar` e `reerguer` por programa;
  - a malha espera o CLP marcar a falha de verdade, em vez de esperar um tempo fixo;
  - **correção de segurança:** a histerese do controlador mantinha uma pilha ligada mesmo com o limite de carga zerado (sensor com falha). Corrigido e testado;
  - hora com CLP fora passa a ser contada como parada na API.
- **Feito em seguida (11/12, mesmo dia):**
  - falhas com partida barata rodadas nos 8 casos, com 15 µV e com 50 µV (registro em `docs/registro_2026-12-11/`);
  - `test_m_firmware` corrigido (limpeza do diretório temporário no Windows): 6 de 6;
  - prompt para a unidade do Tegani pronto em `docs/prompt_tegani_unidade.md`.
- **Testes:** suíte com a pilha no ar, rodada de novo depois da última mudança: **237 passaram** (incluindo o firmware).
- **Pendente:** ver a seção PENDENTE no fim.

---

## Decisões

### 11/12/2026: histerese não pode furar o limite de segurança (correção)

- **Problema:** em `controlador/decisao.py`, a histerese (margem de R$ 20) mantinha a carga anterior mesmo quando o limite de segurança era zero. Com sensor de corrente com falha, a pilha A continuava em 20%.
- **Escolha:** a histerese só mantém a carga anterior se ela estiver dentro de `cargas_max`. Sem limite (`None`), o comportamento anterior fica igual.
- **Por quê:** é uma regra de segurança já acordada (sensor com falha para as pilhas). Não é uma mudança de regra de negócio.
- **Teste:** `testes/test_ao_limite_nao_e_furado_pela_histerese.py` (3 testes).
- **Efeito nos resultados:** as rodadas normais e a anual não mudam (sem falha, o limite é 1,0 e a histerese continua valendo). Só mudam as rodadas com falha.

### 11/12/2026: hora com CLP fora conta como parada

- **Problema:** quando o CLP ficava fora, a API continuava achando que as pilhas estavam ligadas. Na volta, a partida não era cobrada, e o resultado ficava otimista.
- **Escolha:** a malha chama `/hora_sem_decisao`. A API registra a hora como parada (desgaste de parada, contagem de espera e partida na volta). Isso segue o que o watchdog do CLP faz na prática: sem pedido, as pilhas desligam.
- **Efeito:** no cenário A, uma falha de três horas no meio do dia derruba o resto do dia (ver registro). O mecanismo é o custo de partida de R$ 1.015, não a falha em si.

### 11/12/2026: sensibilidade por variável de ambiente (sem mexer em premissas)

- **Escolha:** `api/main.py` lê `PEM_DESG_PARTIDA_UV` e troca o custo de partida só naquela execução. Sem a variável, vale o caso-base de 150 µV.
- **Por quê:** rodar a malha com outro valor sem editar `controlador/premissas.py`, como você pediu.

### 11/12/2026: subida dos programas com espera de 30 s e erro explícito

- **Problema:** a espera era de 5 s. A primeira rodada de 50 µV perdeu as falhas do B porque a API não abriu a porta a tempo, e o erro ficou escondido.
- **Escolha:** espera de 30 s por porta; `subir` sai com erro se algum programa não abrir; a rodada para e encerra tudo nesse caso.
- **Efeito:** as oito rodadas de 50 µV foram refeitas. As de 15 µV não tiveram erro (conferido).

### 11/12/2026: CLAUDE.md não foi criado

- **Escolha:** não sobrescrever `CLAUDE.md`. O arquivo já existe, com 65 linhas de regras do projeto (de 22/11). Ele tem as regras de trabalho (português, sem travessão, valores em `config`), e o texto novo apagaria isso.
- **Por quê:** o pedido diz "sem alterar nada", mas um arquivo com esse nome já existe e tem conteúdo que vale.

---

## DECIDIDO (11/12/2026, Igor)

- **Base do incremento de 1,5 × 10⁻⁴ V por partida e parada: por célula (caso-base mantido).** Motivo: as tensões de referência do artigo são de célula, e só essa leitura bate com os cerca de R$ 1.015 por partida do código. Não trocar para pilha sem confirmação no artigo. Na banca, apresentar a versão por pilha (cerca de R$ 8 por partida) como limite inferior, com o resultado correspondente.
- **Custo de hora parada (2,5 × 10⁻⁶ V/h, Tabela 5 do artigo): mantido no controlador como extensão nossa.** O artigo não aplica esse termo na Eq. (8) de um dia; a cobrança por hora parada é escolha do modelo, com justificativa física (a pilha também perde tensão parada). Efeito material: cerca de R$ 17 por hora parada, cerca de R$ 68 mil em 4.000 horas, sobre a margem de cerca de R$ 466 mil. Caso-base com o termo; **linha extra na sensibilidade sem ele** (a fazer). No texto, dizer que o artigo não aplica o termo na Eq. (8) e que a cobrança é escolha do modelo.

## PENDENTE

- (Resolvido em 11/12, ver DECIDIDO acima.) **Unidade do custo de partida no Tegani et al. (2026): por célula ou por pilha?** Muda o caso-base em cerca de cem vezes (R$ 1.015 contra cerca de R$ 8 por partida). Não consigo resolver sem o artigo. Prompt pronto em `docs/prompt_tegani_unidade.md`. Resposta do agente (11/12): o artigo que ele encontrou é Tegani et al., *Energies* 19(10), 2482 (2026), DOI 10.3390/en19102482, sobre agendamento de plantas com vários stacks. Esse artigo traz 1,5 × 10⁻⁴ V por partida e parada na Eq. 8 (Seção 2.3), mas não declara se o valor é por célula, por pilha ou por módulo. A tensão de referência do fim de vida também não tem base declarada. Leitura usada até agora: por célula. Não confirmada. Também não encontrei nesse artigo os outros números que o projeto atribui ao Tegani (6 µV/h em operação, 2,5 µV/h em parada, fator 3,5 em carga baixa, carga mínima de 15% na Tabela 1). **Pendente:** você confirma se o artigo que o projeto cita é esse DOI. Se for outro, me passe o DOI. Premissas não alteradas.
  - Segunda rodada do agente (11/12): não há outro Tegani de 2026 sobre desgaste PEM. O agente leu só até a Seção 2.4 (cerca de 100 mil de 530 mil caracteres). Achados não verificados no PDF: 6 × 10⁻⁶ V/h (Seção 2.3, taxa de deriva por carga, "baseline"), 2,5 × 10⁻⁶ V/h (Tabela 5, não lida), μ = 3,5 em p̃ = 0,15 (Eq. 6, mesmo conceito do "até 3,5 vezes", mas outra redação), P_min = 0,15 P_nom (Seção 2.2, sem dizer "por pilha"). A Tabela 1, citada no código como fonte da carga mínima, é imagem e não foi lida. Base do 1,5 × 10⁻⁴ V (Seção 2.3, termo de partida e parada): não declarada. **Terceira rodada (leitura do HTML completo, 11/12):** o agente leu o corpo inteiro (HTML MDPI, sem páginas; uma fórmula da Seção 2.3 não carregou, valores tirados da Eq. 8 e da Tabela 5).
  - Confirmado: P_min = 0,15 P_nom por pilha (Seção 2.2, Tabela 5: "Nominal power per stack", 10 MW). μ = 3,5 em p̃ = 0,15 (Eq. 6). d_load^ref = 6 × 10⁻⁶ V/h (Seção 2.3).
  - Tensão de fim de vida (V_nom 2,00 V, V_eol 2,20 V): declarada como célula (Tabela 5).
  - Não confirmado: a base do incremento de 1,5 × 10⁻⁴ V por partida e parada. Não há declaração de célula, pilha ou módulo. A Tabela 5 o dá em V/cycle.
  - Tabela 1 do artigo é comparação qualitativa, sem valores. A carga mínima está na Tabela 5. Corrigi os comentários do código que citavam a Tabela 1 (`api/parametros.py`, `planta_virtual/planta.py`, `controlador/premissas.py`). Valores não mudaram.
  - **Para você decidir (pergunta):** (a) manter 150 µV como por célula, leitura adotada, com a sensibilidade de 50 e 15 µV; ou (b) tratar como por pilha, o que reduz a partida para cerca de R$ 8 e muda o caso-base. Não mudei nada sem a sua resposta.
  - **Para você decidir (pergunta):** o artigo diz que d_idle (2,5 µV/h) não entra na Eq. (8) de um dia; só entra na atualização de SoH de vários dias. O controlador aplica esse valor às horas paradas (`controlador/decisao.py`, linha 62). Manter como está, ou tirar o custo de hora parada?
- **Qual caminho para o modo autônomo?** O texto que você mandou pode:
  - (a) substituir o `CLAUDE.md` atual (as regras antigas somem);
  - (b) ser acrescentado no fim do `CLAUDE.md` atual (uma seção nova);
  - (c) ficar num arquivo separado (ex.: `MODO_AUTONOMO.md`), sem efeito automático.
  - Resposta: _aguardando_.

## Registrado em 11/12 (após as decisões acima)

- **Sensibilidade sem o custo de hora parada feita** (`docs/registro_2026-12-11/codigo/sensibilidade_parada.py`). A: R$ 422 mil com a cobrança, R$ 652 mil sem (controlador). B: R$ 718 mil com, R$ 807 mil sem. Detalhes no diário de 11/12.
- **Pendente (nova):** o número "R$ 466 mil" de margem anual do A aparece em `docs/o_que_foi_feito_em_portugues.md` e não bate com o registro atual (R$ 422.245). Decidir qual número fica no texto e revisar o documento. Esperando confirmação do Igor antes de trocar.

## Pendente em 11/12 (IA de controle)

- **Motor de decisão da IA:** regras e estimador com fontes externas como evidência (recomendado, abordagem C) ou modelo de linguagem com busca na web decidindo (B). Desenho em `docs/superpowers/specs/2026-12-11-ia-controle-design.md`. Resposta: _aguardando_. Nada foi construído.
- **Fontes externas na simulação:** instantâneos gravados com data (reproduzível), e consulta ao vivo só na operação. Resposta: _aguardando_.
- **Exemplo do ônibus:** lido como sombra passageira. Resposta: _aguardando_.

## Decidido em 11/12 (Igor)

- **Exemplo do ônibus = sombra passageira** (queda curta de radiação que volta ao normal em minutos). Confirmado pelo Igor. A IA confirma com a previsão de céu limpo e mantém a operação com monitoramento de 5 minutos. Vira um cenário separado da nuvem na interface.
- **Motor de decisão = cálculo com evidências**, sem modelo de linguagem (Igor, 11/12).
- **Aprendizado nesta etapa** (Igor, 11/12). Correção de ripple pela IA fica para a próxima etapa (proposta minha, sem objeção do Igor).
- **"P100" era Pecém** (planta piloto da EDP). Pendência resolvida.

## Decidido em 11/12 (Igor): execução do plano da IA

- **Plano aprovado:** `docs/superpowers/plans/2026-12-11-ia-controle.md`.
- **Modo de execução: subagentes, uma tarefa por vez, com revisão separada a cada tarefa** (escolha do Igor, 11/12).

## Pendente em 12/12 (após a execução da IA)

- **Verificação visual da interface da banca:** abrir `painel/abrir_painel.bat` com a API no ar e conferir os passos do relatório `docs/superpowers/sdd-ia-controle/reports/task-6-report.md`. Resposta: _aguardando o Igor_.
- **Sombra passageira na interface:** precisa de simulação de 1 minuto (a malha é horária). Fazer agora ou deixar como indisponível na banca? Resposta: _aguardando_.
- **`PENALIDADE_RISCO_R` sem uso:** remover ou manter como reserva? Resposta: _aguardando_.

## Decidido em 12/12 (Igor)

- **Sombra passageira:** fica indisponível na interface, com o motivo (malha horária). Não criar simulação de 1 minuto por enquanto.
- **`PENALIDADE_RISCO_R`:** mantida como constante reservada. Não remover.

## Ideia nova do Igor (12/12): a IA aprende com as saídas

A curva de aprendizado pode ler saídas da planta (potência, hidrogênio produzido, valor gasto) e entender como elas mudam com o tempo. Com isso, a IA ajusta a resposta conforme percebe o desgaste. Ainda não entrou em plano nem em código. Próximo passo: estender a Tarefa 4 com essa leitura, em plano próprio.

## Decidido em 12/12 (Igor)

- **CLAUDE.md: acrescentar.** A seção "Modo autônomo" (texto exato da mensagem do Igor) foi acrescentada ao fim do `CLAUDE.md`. As regras anteriores continuam valendo. Cópia do arquivo anterior em `dados/CLAUDE_antes_do_modo_autonomo.md`.
- **GitHub: repositórios privados autorizados** (Igor, 12/12).
- **Interface:** `painel/abrir_painel.bat` passa a abrir `ia.html` (antes abria `index.html`, que não tinha link para a página da IA).

## Decidido em 12/12 (Igor): painel de operação

- **Tela nova `painel/operacao.html`** para a operação; `painel/ia.html` continua sendo a página da banca. Motivo: a tela de operação não pode ter cenários nem aprendizado (pedido do Igor, 12/12).
- **Limite de desgaste no endpoint `/saude`:** pendente. Sem isso, a tela mostra "% do limite: sem dado". Adicionar o campo exige mudar a API. Resposta: _aguardando o Igor_.
- **Trilha completa do registro de análise:** pendente. Exige ligar o registro de evidências ao `/decisao`, o que muda a API. Resposta: _aguardando o Igor_.
- **Detector de chama e preço da energia:** não existem no projeto; ficam como "sem dado".

## Revisão do painel de operação (12/12)

- **"% do limite" usa `fracao_vida_usada` de `/saude`** (campo real, calculado pelo servidor). Aceito: a tela não coloca nenhum limite no código.
- **"CLP aplicou" fica "sem dado":** `/ultima_decisao` não traz as cargas aplicadas pelo CLP; só o `POST /decisao` traz. Para mostrar o que o CLP aplicou, `_ultima` na API precisa guardar esses dois valores. Mudança de API. Resposta: _aguardando o Igor_.
- Unidades conferidas: pressão em bar (`planta_virtual/ambiente.py`, HR19), potência solar em kW.

## Contexto salvo em 12/12

- Contexto para retomar: `docs/contexto_2026-12-12.md`. Próximos passos: `docs/proximos_passos_2026-12-12.md`.

## Resolvido em 12/12 (tarde, modo autônomo: pedido "pode ir a gente para resolver tudo")

- **Trilha de análise e CLP aplicou (API):** `api/main.py` agora grava, em cada decisão, a carga que o CLP respondeu (`clp_carga_aplicada`, `clp_carga_aplicada_bc` em `/ultima_decisao`) e um registro de evidência (`Registro` com limite `K.TRILHA_LIMITE = 50`). Novo endpoint `GET /analise?n=20`. `hora_sem_decisao` e `reiniciar` também tratam a trilha. Painel `operacao.js` mostra a trilha (mais recente primeiro) e "CLP aplicou" com o valor real.
  - **Escolha minha (reversível):** a "situação" de cada registro é um rótulo dos fatos (`SEM_FALHA`, `RESTRICAO_CLP`, `FALHA_SENSOR`, `FALHA_CLP`), não a classificação completa de sombra/queda de `controlador/hipoteses.py`, porque o `/decisao` não tem histórico de irradiância. Custo se errado: a trilha não mostra sombra passageira; ligar `classificar` depende de decisão do Igor.
  - **Por quê:** Igor pediu a trilha completa e a mudança de API; a alteração é no código do projeto, não exige aprovação pelo modo autônomo.
- **Testes:** `testes/test_bg_analise.py` (5 testes). Suíte completa com a malha no ar: **273 passaram**. A malha tinha processos duplicados de execuções anteriores; foram encerrados (só processos da simulação) e a malha foi subida limpa.
- **R$ 466 mil:** a tabela antiga em `docs/o_que_foi_feito_em_portugues.md` está marcada como superada. A tabela vigente é a de R$ 422 mil (controlador, cenário A, 2025 refeito).

## Pendente em 12/12 (tarde)

- **Verificação visual** de `ia.html` e `operacao.html` no navegador: precisa de prints do Igor.
- **Commit local e remoção dos logs do controle de versão:** pendente de autorização. Não será feito push.
- **Sombra passageira:** mantida como indisponível (última decisão do Igor).
- **PENALIDADE_RISCO_R:** reserva, revisar no fim do plano.
