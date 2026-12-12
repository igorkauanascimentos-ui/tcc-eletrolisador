# CLAUDE.md

## Projeto

TCC de Igor Kauã (Técnico Integrado em Eletrotécnica, IFRN Campus João Câmara).
Módulo de proteção para eletrolisador PEM (eletrolisador de membrana de troca protônica, equipamento que separa água em hidrogênio e oxigênio com eletricidade). Feito 100% por simulação em Python. Não existe protótipo físico.

Ideia central: um módulo fica entre o conversor de potência e o eletrolisador. Um classificador com inteligência artificial (SVM, máquina de vetores de suporte) identifica ripple nocivo na corrente (ripple é a oscilação em volta do valor médio). Só nesse caso o módulo conecta um banco de supercapacitores para reduzir o ripple que chega ao eletrolisador.

Objetivo: proteger o equipamento e aumentar a vida útil. Não é economizar energia.

Base científica: Parache et al. (2022), Membranes 12(2):109. Ripple triangular de 10 kHz aumentou a degradação de forma mais rápida: 96,6 µV/h contra 19,7 µV/h na referência. Os ensaios foram em células pequenas (16 cm²) por 3.000 h, então a extrapolação para equipamento industrial é incerta.

## Decisões já tomadas (não reabrir sem pedir ao Igor)

- Classificador mais lógica de regras fixas. Nada de aprendizado por reforço.
- Amostragem de 200 kHz, janelas de 50 ms, corrente em pu (por unidade, média = 1,0).
- 5 classes de corrente:
  - estável (tolerável);
  - triangular 10 kHz (nociva, única com base experimental);
  - triangular 1 kHz (tolerável, hipótese de trabalho);
  - senoidal 300 Hz (tolerável, hipótese de trabalho);
  - misto 10 kHz + 120 Hz (nociva).
- Comparar 3 classificadores: SVM, floresta aleatória e regra simples por limiar.
- Banco de supercapacitores modelado como divisor de corrente: Zc = ESR + jωESL + 1/(jωC).
- Stack em módulos paralelos (caminho 2), com m varrido em {2, 4, 8}, base 4.
- Caminho principal do TCC: banco passivo. Filtro ativo como comparação. O passivo exige layout de baixa indutância, pré-carga e varredura de L_cabo e ESL.
- Centro do trabalho: o módulo que classifica o ripple com IA e decide quando agir. O elemento de proteção (atuador) é trocável no código e comparado com as mesmas métricas. Atuadores: (1) banco de supercapacitores passivo, (2) banco de capacitores de filme para 10 kHz, (3) filtro convencional (indutor, com ou sem capacitor), (4) híbrido (filme para 10 kHz mais supercapacitor atrás de conversor para eventos lentos), (5) filtro ativo (conversor bidirecional). Cada um em dois modos: sempre ligado e seletivo. Mais o cenário sem módulo.
- Essa mudança de centro precisa ser conversada com a orientadora (pode mexer no título e no objetivo geral). Até lá, o texto do TCC não é alterado. Seções afetadas: ver docs/plano.md, seção 8.
- Modelo do conversor: tensão chaveada atrás do indutor do buck, resolvida no domínio da frequência (onda da chave decomposta em harmônicas). A fonte de corrente ideal fica como verificação. Um caso é validado no tempo em ngspice (gratuito), com LTspice como segunda conferência opcional.
- Medição antes do classificador: sensor de corrente (banda, ruído, erro de ganho) e ADC externo de 16 bits. O ADC interno do ESP32 não serve.
- Placar do classificador: vantagem sobre a regra por limiar nas condições difíceis (faixa de potência não vista, sensor com ruído, sinal misto).
- Economia: d = 1 + f_h·(ρ−1)·(1−r) e L = L0/d.
- Fora do escopo: variação de radiação solar por nuvens e mercado de energia.
- Resultados finais saem em resultados.json, que vai alimentar uma página 3D interativa em HTML.
- Planta de referência: piloto da EDP no Porto do Pecém (CE). Dados públicos da apresentação da EDP no GESEL/UFRJ (2023): eletrolisador PEM de 1,25 MW, modular; 22,3 kg/h de H2 (250 Nm³/h); pureza 99,999%; saída a 40 barg; usina solar dedicada de 3 MWp. A planta da Petrobras em Alto do Rodrigues (RN) entra só como contexto.
- Dados não públicos (número de células, tensão do stack, HFR, topologia, frequência do conversor) são estimativas. Ficam no config.py marcadas como "estimativa" e são varridos numa faixa.
- Detalhes do dimensionamento e pendências: [docs/anotacoes_brainstorm.md](docs/anotacoes_brainstorm.md) e [docs/pesquisa_pendente.md](docs/pesquisa_pendente.md).

## Regras de trabalho

1. Responder sempre em português do Brasil.
2. Não usar travessão (—) em nenhum texto, nem em respostas nem em arquivos do projeto.
3. Explicar entre parênteses todo termo técnico na primeira vez que ele aparecer.
4. Todo valor físico fica em `config.py`. As sementes aleatórias também são fixas e ficam registradas nesse arquivo.
5. Nunca afirmar resultado que não saiu da simulação. Valores de exemplo devem ser marcados explicitamente como exemplo.
6. O texto do TCC deve ser a referência para o código. O código precisa seguir o que está escrito nele. O arquivo está em `docs/tcc_projeto.md`.
   - Não alterar o texto do TCC sem pedido explícito. Correções previstas estão listadas em `docs/anotacoes_brainstorm.md`.
7. Não escrever código da simulação antes de o Igor aprovar o plano (`docs/plano.md`).

## Novo foco (22/11/2026, decisão do Igor)

- A solução passa a ser um **filtro de capacitor de filme ligado o tempo todo** mais um **módulo microcontrolado** (ESP32, ADC externo de 16 bits e dois sensores de corrente, antes e depois do filtro). O módulo vigia o ripple, estima a capacitância do filtro pela atenuação de 10 kHz, avisa a manutenção (aviso em 97%, troca em 95%, estimativas) e decide o que fazer no sol fraco (manter, modo mínimo ou espera; objetivo específico c).
- O supercapacitor virou uma das opções comparadas. O detector principal é o **Goertzel** em 10 kHz (banco de 25 frequências, média, histerese); SVM, floresta e regra simples ficam como comparação. Se o clássico perder feio para a IA, avisar o Igor e não mudar a conclusão sozinho (não perdeu; ver Resultados 7.11).
- Incluídos: envelhecimento do filtro, decisão no sol fraco, prejuízo evitado por ano em Pecém, projeto físico (lista de materiais, esquema, firmware C++ com equivalência provada contra o Python), aplicativo web em `app/` (ano simulado reproduzido como dados ao vivo) e documentação em `docs/`.
- Chen, Chou, Blaabjerg e Davari (2022), Applied Sciences 12(4), 1906, é fonte para conversores intercalados e a meta de ripple abaixo de 5% (trecho exato a conferir).
- Registro: `docs/plano.md` seção 11. Achados a conversar com a orientadora: o detector clássico empata ou ganha da IA (ressalva: circularidade do rótulo), e a espera nas rampas captura quase todo o benefício do filtro.

## Status atual

Fase: escopo mínimo e novo foco implementados, **118 testes passando** (`python -m pytest testes -q`). `python rodar.py` gera `resultados/resultados.json`, 15 tabelas e 16 figuras. `python -m simulacao.ano_simulado` gera os dados do app. O site tem três partes (Planta, Laboratório, Monitoramento); o laboratório (`app/lab_modelo.js`) usa as mesmas equações do Python e `testes/test_n_laboratorio.py` confere. `python -m simulacao.verificar_firmware` compara firmware e Python. Rascunhos prontos em `docs/`: `resultados_rascunho.md`, `correcoes_tcc.md` (Parte D é o novo foco), `projeto_sistema.md`, `app.md`, `explicacao_codigo.md`, `explicacao_testes.md`, `demonstracao_banca.md` e `uso_do_claude_code.md`. O texto do TCC (`docs/tcc_projeto.md`) não foi alterado.
Pendente: conversa com a orientadora (novo foco, título, objetivo geral, objetivo c), pesquisa dos itens de `docs/pesquisa_pendente.md` (55 a 66 são do novo foco), teste do firmware em ESP32 e do app em celular, e os opcionais do plano.
Arquivo `motor_simulacao_v0.zip`: nunca foi encontrado; a versão 0 não foi lida nem executada.

Registro das escolhas feitas na implementação: `docs/plano.md`, seções 10 e 11.

# Modo autônomo

- Quando eu não estiver respondendo, continue o trabalho sem perguntar. Escolha a opção mais razoável e registre cada escolha em DECISOES.md, com o que foi decidido e por quê.
- Pode fazer sem perguntar: editar arquivos do projeto, rodar python, pytest e simulações, instalar pacotes listados em requirements.txt.
- Pare e espere só nestes casos:
  - apagar arquivos ou dados, inclusive CSV dentro de dados_demo/;
  - enviar algo para fora do computador (git push, mensagem, download de fonte desconhecida);
  - um valor técnico que não dá pra tirar do código ou da documentação e que muda o resultado do TCC;
  - mudar uma regra já acordada (ex.: horários de corte, PLD).
- Ao parar, escreva a pergunta no fim de DECISOES.md com a marcação PENDENTE e siga com o que não depende dela.
- Ao terminar, deixe um resumo curto no topo de DECISOES.md: o que foi feito, o que ficou pendente e quais testes passaram.
