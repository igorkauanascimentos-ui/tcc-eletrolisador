# Decisões

## Correções da apresentação (16/12/2026, pedido do Igor)

- Feito: dia reproduzido a cada 9 s (antes 4,2 s); tabela mostra só os valores que o cenário tem; gráficos crescem até a hora atual.
- Visual da apresentação (painel/apresentacao.html) refeito no estilo do dashboard enviado: barra lateral, cartões claros, roxo e laranja, busca e rosca da energia solar. Mesmas informações. A aba 4 (prova.html) mantém o estilo próprio.
- Emojis retirados da apresentação; a escolha da situação virou um quadro em quatro colunas, com cada coluna marcada como Simulado ou Exemplo.
- Pendente (precisa de Python na máquina): a escolha de um problema ainda mostra valores de `dados/dia_A.json`, gerados antes. O cálculo na hora (IA rodando a cada escolha), a API como classificador de verdade e os cenários de variação de sensor e de taxa do ONS dependem de rodar a API e a simulação. PENDENTE: autorizar a instalação do Python.

## Tela "Funciona?" e correção dos cenários (16/12/2026)

- **Feito:** `painel/prova.html`, aba 4 da tela da banca. Os 365 dias de 2025 coloridos por quem terminou com mais dinheiro (controlador ou regra ingênua), nos cenários A e B, e o dia escolhido hora a hora: potência, corte do ONS, PLD, margem acumulada e tabela do fim do dia. Inclui o pior dia do controlador (30/07) e os dias com nuvem, sensor fora e CLP fora. Abre com duplo clique, sem internet.
- **Dados:** `python painel/gerar_comparacao.py` gera `painel/dados/comparacao.js` chamando `controlador/comparar.py`, sem conta nova de controle. O script não salva se os totais do ano não baterem com a Tabela 3. Bateram nos dois cenários.
- **Escolha minha:** nos dias com falha, a regra ingênua fica parada nas mesmas horas em que a falha parou o controlador, para a comparação ser justa.
- **Cenários da aba 1 alinhados com o código:** temperatura (teto de 50% acima de 70 °C), pressão (para acima de 35 bar), CLP fora (pilhas paradas) e sensor sem resposta (pilhas paradas; sensor travado não é detectado). O cenário de falha da API passou a dizer que é roteirizado.
- **Não alterado:** controlador, premissas, CSVs de `dados_demo/`, texto do TCC. Nada foi publicado no GitHub.
- **Verificado:** no Chrome, cliques nos cenários, num dia do calendário, no pior dia, no ótimo, num dia com falha e o mouse no gráfico; sem erro no console.

## Apresentação da banca (painel/apresentacao.html, 15/12/2026)

- **Feito:** interface com 3 abas. (1) Maquete 3D do próprio Igor (`painel/planta_pecem.html`, cópia da "Pecém H2V em 3D.html" com ponte de mensagens) dentro de um iframe, com painel de IA (sinais, análise em 3 passos, espectro de ripple, ação ao CLP, "por que essa decisão" com fontes). (2) Tabelas de valores calculados e medidos com gráficos e eixos. (3) Malha com 9 nós clicáveis e tabela de fontes técnicas.
- **13 cenários.** Dados reais da simulação: normal, pico de geração, pouco sol, queda de geração (nuvem), falha da API. Exemplos ilustrativos (marcados EXEMPLO): ripple 10 kHz, ripple misto, ripple tolerável de 1 kHz, superaquecimento, envelhecimento do filtro, sensor travado, CLP sem resposta, pressão alta.
- **Correção de um erro meu:** o "achado" anterior (H₂ cerca de 15% maior que consumo ÷ 63,04) era fórmula errada minha. A simulação calcula o H₂ por Faraday sobre a corrente das pilhas (diferença máxima de 0,0004 kg/h). A interface agora confere o H₂ por Faraday (tolerância 1%) e mostra o consumo específico (cerca de 58 kWh/kg) contra 63,04 como linha informativa (tolerância de 15%, âmbar). Não há inconsistência a corrigir no back-end por causa disso.
- **Pesquisa (15/12/2026):** fontes em `REFS` de `painel/apresentacao.js` (Parache 2022, Gallay 2015, Endrődi 2025, Bonanno 2024, ISO 22734-1:2025, Modbus, Jombo 2024 e outras). Li só resumos e páginas de registro, não os textos completos: a coluna "Conferência" da aba 3 diz isso. Autoria da revisão de Bonanno e título do artigo da RSC a conferir.
- **Sem fonte pública (listado na aba 3):** limite de alarme de temperatura, valores de ajuste de pressão da ISO, tempo limite do CLP, parâmetros do ramo, expoente k, classes de 1 kHz e 300 Hz, limites de 97% e 95% do filtro. São valores adotados pelo projeto.
- **Princípio de segurança declarado:** a IA não substitui os intertravamentos independentes (ISO 22734-1); o filtro é passivo e fica sempre ligado.
- **Módulo e filtro na maquete** são propostos pelo TCC e aparecem rotulados como "proposto" (não existem na planta real).
- **Escopo das ferramentas (decisão do Igor):** SAM, Proteus e Node-RED entram mesmo sem prova no projeto ("em revisão" e "a comprovar"). TCC e back-end serão corrigidos depois.
- **Pendente:** link do Wokwi (`LINK_WOKWI`, vazio); mídias de SAM, Proteus e Node-RED; ScadaBR só abre no PC do Igor; a maquete precisa de internet (three.js r128 por CDN).
- **Verificação:** `node --check` ok; páginas abertas no Chrome headless com renderização 3D por software (cenários ripple, falha da API, abas 2 e 3 conferidas). Reprodução automática e cliques na maquete não testados.

## Resumo (atualizado em 15/12/2026)

- **Feito em 15/12 (pedido do Igor: "eu permito tudo"):**
  - **Repositório público:** https://github.com/igorkauanascimentos-ui/tcc-eletrolisador. O Igor aceitou que o e-mail pessoal do Git (igorkauanascimentos@gmail.com) fique visível nos dois commits. Verificado antes de publicar: sem senhas nem chaves nos arquivos e no histórico.
  - **Lista de preços:** `docs/precos_lista_materiais_2026-12-15.md`, pelo Mercado Livre. Total estimado de R$ 283,82 (sem o RS-485 opcional e sem o lote de bornes). Limitações: só o Mercado Livre foi consultado; os centavos foram cortados em vários itens; a Filipe Flop redirecionou para a MakerHero, a Eletrogate e a Robocore não deram resultado.
  - **Planilha:** aberta no Excel. A célula de diferença dá zero (total −R$ 1.457,56 igual à simulação).
  - **Wokwi:** já tinha rodado em rodada limpa. A aba anônima do Wokwi ficou aberta com edições não salvas; o código está no repositório.
  - **Prints (painel e banca): NÃO feitos.** A ação de subir o servidor local para as páginas foi bloqueada pelo classificador de segurança do Claude Code. Não tentei de outro jeito. Para fazer, é preciso autorizar o servidor local (`python -m http.server 8090`) e subir a malha (`python -m malha.subir_tudo subir`).
  - **Pontes et al. (2024):** mantida como limitação (decisão do Igor).
  - **Nome do professor:** deixado para o Igor (placeholder).

- **Funcionalidades resolvidas em 15/12:**
  - **Ramos no firmware:** `firmware/correcao_ramos.h` faz a detecção por Goertzel em 120, 300, 1000 e 10000 Hz, a histerese de 3 e 3 janelas e a máscara do CLP. `firmware/teste/teste_ramos.cpp` e `simulacao/verificar_ramos.py` comparam com o Python: máscaras iguais em todas as 28 janelas do roteiro. Erro máximo no pico a pico: 0,0023 (limite de dano: 0,10). Teste: `testes/test_bm_firmware_ramos.py`.
  - **Efeito do ramo no desgaste:** `docs/registro_2026-12-15/dose_ripple_com_ramos.py`. Em 2025, 5,64% da operação fica exposta ao ripple nocivo. Com o ramo de 10 kHz ligado, a dose cai para 1% (k = 1) ou para praticamente zero (k = 2). **Atenção:** a atenuação (0,0099) vem de parâmetros de exemplo (indutância, resistências), e o expoente k é hipótese do modelo de dose. O atraso de 150 ms para ligar o ramo não entra no cálculo.
- **Wokwi com a API: feito em 15/12 (rodada limpa).** ESP32 anônimo no Wokwi conectou ao Wi-Fi do simulador, `GET /oi` deu 200 e `POST /decisao` deu 200 com operar, carga 0,7 na pilha A (igual ao teste local). Registro: `docs/registro_2026-12-15/wokwi_log_rodada_limpa.txt` e `wokwi_print_rodada_limpa.jpg`. Na primeira tentativa, `GET /oi` deu -1; não investigado. O túnel foi encerrado depois do teste. A aba do Wokwi ficou aberta com edições não salvas (projeto anônimo, sem login). A versão do sketch no repositório é a mesma que rodou.
- **Antes (historico):**
  - **Wokwi com a API:** o sketch `firmware/teste_wokwi_api/sketch.ino` usa um endereço de túnel público que muda, e o simulador roda no navegador. Daqui não consigo rodar. Expor a API à internet com um túnel é uma ação externa, então preciso da sua autorização. Caminho: você roda o Wokwi com um túnel seu e me manda o endereço, ou você autoriza eu subir um túnel.
- **Decidido pelo Igor (15/12): teto de carga do diagnóstico.** Só "parar" corta carga (zera). "Reduzir" virou alerta, porque o fator de carga é 1,0 de 50% a 100%, e cortar pela metade só perdia produção. Código em `controlador/diagnostico.py`, teste em `testes/test_bk_correcao_api.py`. Estresse refeito (`docs/registro_2026-12-13/teste_estresse_diagnostico.md`): nenhum corte disparado, margem igual com e sem diagnóstico.
- **Túnel para o Wokwi (15/12, autorizado pelo Igor):** `cloudflared tunnel --url http://localhost:8000`, endereço `https://dip-staffing-transit-planner.trycloudflare.com` (respondeu 200 em `/oi`). Já está no `firmware/teste_wokwi_api/sketch.ino`. O túnel é temporário: ele muda quando reinicia e precisa ficar aberto enquanto o Wokwi roda. Para encerrar, parar o processo do cloudflared.

## Resumo (atualizado em 13/12/2026)

- **Verificação do back-end (13/12):** suíte com 300 testes passando (`python -m pytest testes -q`, com a malha no ar). Endpoints da API respondem (`/oi`, `/sensores`, `/ultima_decisao`, `/saude`, `/aprendizado`, `/cenarios`, `/adaptacao`, `/ramos`, `/analise`, `/decisao`). `POST /ramos` ligou o ramo de 10 kHz e o eco do CLP foi 8.
- **Planilha de conferência (decisão minha):** um dia (28/04/2025) em `docs/registro_2026-12-13/planilha_conferencia_2025-04-28.xlsx`, com as fórmulas abertas (hidrogênio pela lei de Faraday, valor, desgaste, partidas, energia e margem). A célula de diferença deve dar zero. Gerada por `controlador/planilha_dia.py`. Diferença com a simulação: R$ 0,00. Testada em `testes/test_bl_planilha.py`.
  - **Por que não é limitação:** o Igor pediu que não fosse. A conferência passa a ser a planilha mais o teste automatizado.
  - Ao gerar, a comparação inicial mostrou R$ 0,44 de diferença. Causa: `comparar.resumo` arredonda a margem para inteiro. A conferência usa `comparar.avaliar`, sem arredondar.
- **Teste de estresse do diagnóstico (13/12):** resultado em `docs/registro_2026-12-13/teste_estresse_diagnostico.md`.
  - Com o desgaste de operação normal, o diagnóstico nunca age em 2025 (zero horas com corte). Não existe ganho anual.
  - Com desgaste 3x, o diagnóstico piora a margem em R$ 151 mil (corte de carga derruba mais produção do que poupa de pilha).
  - **PENDENTE (Igor):** o que fazer com o teto de carga: (1) manter só como alerta; (2) trocar o corte por uma regra que compare perda de hidrogênio com economia de troca; (3) manter e apresentar o resultado negativo. Código não foi alterado.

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

## Módulo de adaptação (12/12, tarde; decisões minhas, modo autônomo)

- **Perda a explicar = produção teórica (Faraday, na corrente que o CLP aplicou) menos a vazão medida.** Sol não aproveitado não conta como perda, porque é escolha do controlador. Ele aparece separado como "potencial" por hora.
- **Investigação com regras fixas, não agente com busca ao vivo.** As fontes foram buscadas em 12/12 e ficaram em `controlador/fontes_adaptacao.py` e `docs/fontes_adaptacao.md`. Baixar fonte nova exige aprovação (regra do CLAUDE.md).
- **Hipóteses:** cruzamento de H2 (testa carga baixa versus alta), degradação (tendência), medidor de H2 (nunca confirmada sem padrão de calibração) e falta de medidor de O2 (perfil diz `vazao_o2` não instalado).
- **Limites da classificação são exemplos não calibrados:** 2 % de perda, carga baixa abaixo de 0,30, 3 h para confirmar, 12 h para tendência, 30 dias por mês. Estão em `controlador/premissas.py`.
- **Custo de equipamento:** nenhum custo foi inventado. Aparece como "a levantar (sem fonte)".
- **Perfil `perfis/pecem.json`:** faixas sem fonte aparecem como "a confirmar". Retificador "não informado".
- **Pendente:** o controlador ainda não lê o perfil (modo reduzido quando um sensor falta). Hoje só o painel mostra "sensor não instalado".
- **Efeito na simulação normal:** a malha não tem perda de produção, então a investigação dá "dados insuficientes" ou "descartada". Os alertas aparecem só com perda, e isso foi testado com dados sintéticos (`testes/test_bh_adaptacao.py`, 7 testes).
- **Testes:** suíte com a malha no ar: 280 passaram.

## Escopo que faltava (12/12, pedido do Igor): registrado no design

- **Correção minha:** adiei a correção de ripple por proposta própria. O Igor pediu essa função. Agora ela é requisito (seção "Escopo que faltava" do design de 11/12).
- **Três pontos incluídos no design:** (A) mais tipos de decisão e aprendizado com entradas, saídas e sensores, com adaptação ao desgaste; (B) correção de ripple pela IA, com sinal ao CLP para capacitores e indutores por frequência; (C) valor em um ano, em `docs/valor_em_um_ano_rascunho.md`.
- **Não feito ainda:** plano de implementação dos itens A e B (`writing-plans`) e código. Sem aprovação do plano, nenhum código.
- **Pergunta para o Igor (abre o plano):** o chaveamento do filtro entra no modelo da simulação ou só como sinal de decisão?

## Feito em 12/12 (Igor pediu A e B): decisões minhas, modo autônomo

- **B, correção de ripple (`simulacao/correcao_ramos.py`):** um ramo LC por frequência (120, 300, 1000 e 10000 Hz, as frequências das classes de corrente). Liga com 3 janelas seguidas acima do limite de dano e desliga com 3 abaixo (histerese). O comando "ligar"/"desligar" é o sinal para o CLP.
  - **Decisão sobre o chaveamento (pergunta pendente de 12/12):** escolhi só o sinal de decisão. O efeito físico do ramo e o transitório do chaveamento **não** estão modelados. Custo se errado: o ganho do ramo na simulação ainda não existe; é o próximo passo se você quiser o efeito.
  - **Não ligado ao CLP ainda:** falta um registro no CLP e a integração na API. É uma mudança de API; não fiz sem pedir.
  - **Teste:** `testes/test_bi_correcao_ramos.py` (5 testes).
- **A, tipos de decisão e aprendizado (`controlador/diagnostico.py`):** tipos parar, pedir_manutenção, verificar_sensor, reduzir, monitorar e manter. Cada um vem de um problema identificado na trilha ou na saúde da pilha. O fator de produção (medido / teórico) é aprendido com média móvel exponencial.
  - **Só recomenda:** não altera setpoint nem envia nada ao CLP, para manter o limite da seção de adaptação. Se você quiser que a recomendação mude a decisão, precisa aprovar.
  - **Limite:** a análise de relação entre sensores é só a produção contra a corrente (Faraday). Não há análise de correlação geral entre todos os sensores.
  - **Limites são exemplos não calibrados** (em `controlador/premissas.py`).
  - **Teste:** `testes/test_bj_diagnostico.py` (7 testes).
- **Painel:** a seção "Adaptação" mostra a decisão recomendada, o fator aprendido e cada recomendação.
- **Suíte com a malha no ar: 292 passaram.**
- **Pendente:** plano formal dos itens A e B (`writing-plans`), a ligação do sinal de ramo ao CLP, o efeito físico do ramo e a integração do diagnóstico ao controle, se você aprovar.

## Resolvido em 13/12 (Igor: "faça A e B logo")

Eu tinha deixado A e B pela metade e marcado partes como pendentes sem concluir. Agora estão concluídos:

- **B, ramos de correção de ripple, completo:**
  - efeito físico: cada ramo LC ressoa na sua frequência (120, 300, 1000 e 10000 Hz). Os ramos ligados formam um banco em paralelo com a carga do eletrolisador (`simulacao/correcao_ramos.py`, `atenuacao` e `ripple_depois`). Com o ramo de 10 kHz ligado, o ripple nessa frequência cai para cerca de 1%.
  - sinal ao CLP: HR16 é a máscara dos ramos (bit i = ramo i), escrita pela API; o CLP copia para IR16 e a API confirma o eco (`clp/servidor.py`, `api/clp_cliente.py:enviar_ramos`).
  - endpoints: `POST /ramos` recebe o pico a pico por frequência e `GET /ramos` mostra o estado. Teste ao vivo: após 3 janelas, máscara 8, eco 8, ripple 0,2 para 0,002.
  - valores de L, R e limiares são exemplos não calibrados (em `simulacao/config.py`).
  - **Ainda não feito:** firmware do ESP32 (`firmware/`) não recebeu o cálculo dos ramos. O teste de equivalência de firmware não cobre isso ainda.
- **A, diagnóstico que controla a carga:**
  - tipos de decisão: parar, pedir manutenção, verificar sensor, reduzir, monitorar e manter (`controlador/diagnostico.py`).
  - **decisão mudou em relação ao que eu tinha dito:** parar zera o teto de carga, e reduzir corta a carga pela metade (`RECORTE_REDUZIR_CARGA = 0.5`). Verificar sensor e pedir manutenção só sinalizam, sem cortar produção. O motivo aparece na decisão.
  - aprendizado: o fator de produção (medido sobre teórico) é média móvel exponencial das saídas.
  - **Limite que permanece:** a relação entre sensores é só entre produção e corrente. Não há correlação geral entre todos os sensores.
- **Testes:** 298 passaram com a malha no ar. Novos: `test_bi_correcao_ramos.py` (9 no total), `test_bj_diagnostico.py` (7) e `test_bk_correcao_api.py` (3).
- **Não é mais pendente:** plano formal de A e B (o Igor pediu a execução direta, então não há plano separado nesta etapa).
