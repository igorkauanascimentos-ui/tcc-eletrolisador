# Uso de assistência de IA na construção da simulação

Texto para a metodologia e para um apêndice do TCC. Foi escrito de forma honesta, com o que foi decidido pelo autor, o que a IA sugeriu e o que precisou ser corrigido. O autor deve revisar, ajustar o tom e confirmar cada item antes de entregar.

## 1. Como o trabalho foi feito

O código da simulação, os testes, o firmware, o aplicativo e os rascunhos de texto foram escritos com a ajuda do Claude Code, um assistente de programação com inteligência artificial da Anthropic, que roda no editor (VS Code) e lê e escreve arquivos do projeto sob supervisão do autor. A conversa inteira fica registrada em uma transcrição da sessão. A IA não tem acesso à planta, não mediu nada e não pesquisou valores de fabricantes: os números sem fonte foram marcados como estimativa.

Regras de trabalho fixadas desde o começo (arquivo `CLAUDE.md`):

1. Nada de afirmar resultado que não saiu da simulação. Exemplos devem ser marcados como exemplo.
2. Todo valor físico mora em `config.py`, com sementes aleatórias fixas.
3. O código segue o texto do TCC. O texto do TCC só muda por pedido do autor.
4. O código da simulação só começou depois de o autor aprovar um plano escrito.

## 2. O que o autor decidiu

- O tema, o objetivo (proteger e aumentar a vida útil do eletrolisador, não economizar energia) e a base científica (Parache et al., 2022).
- Fazer tudo por simulação, sem protótipo.
- Usar como referência a planta piloto da EDP em Pecém, com dados públicos, e tratar o que não é público como estimativa varrida.
- As cinco classes de corrente, os três classificadores, a janela de 50 ms e a amostragem de 200 kHz.
- Que a conta de dano usa ρ = 96,6 ÷ 19,7 sem arredondar.
- Aceitar a cobertura por tempo e por janela e pedir que a duração dos eventos fosse um parâmetro varrido.
- Escolher a tensão chaveada em frequência como modelo principal do conversor.
- Pedir o elemento de proteção trocável, a comparação com filtro convencional, a cadeia de medição com ADC externo e a placar "vantagem sobre a regra simples".
- Em 22/11/2026, depois de ver os resultados: **mudar o foco**. O supercapacitor passa a ser uma opção comparada. A solução passa a ser um filtro de capacitor de filme sempre ligado mais um módulo com ESP32 que vigia o ripple, estima a saúde do filtro com dois sensores, avisa a manutenção e decide o que fazer no sol fraco. O detector principal passa a ser o Goertzel, e a IA fica como comparação. O autor também pediu o aplicativo, a lista de materiais, o esquema, o firmware e esta documentação.
- Como regra para os resultados do detector: se o clássico perdesse feio para a IA, avisar e não mudar a conclusão sozinho.

## 3. O que a IA sugeriu ou propôs

- A estrutura do código (módulos, testes por etapa) e a ordem das etapas.
- O modelo do conversor por harmônicas, com verificação independente no tempo.
- A validação "honesta" do classificador: faixa de potência não vista, validação cruzada agrupada por faixa, e a vantagem sobre a regra simples como placar.
- A máquina de estados com histerese de limiar para reduzir manobras.
- A decisão "nocivo" pela amplitude de alta frequência estimada, para não gerar falso positivo no sinal misto.
- A ideia de dimensionar os três atuadores para a mesma remoção (80%) e comparar de forma justa.
- No novo foco: o banco de Goertzel somando energia em volta de 10 kHz, a estimativa da capacitância pela razão entre os dois sensores com calibração na instalação, os quatro cenários de envelhecimento, as três políticas de sol fraco, a prova de equivalência entre o firmware e o Python, e o desenho do aplicativo.
- A recomendação de MQTT como protocolo.
- O desenho do site em três partes e o laboratório (controles, circuito, conta passo a passo, aviso de ressonância e caixa de conferência), a escolha de testar o JavaScript executando-o no Node.js e a escolha da fórmula do livro (buck ideal, divisor de impedâncias em números reais, aproximação da fundamental).
- As estimativas de preço, de vida de referência e de envelhecimento (todas marcadas como estimativa, sem fonte).

## 4. O que foi corrigido no caminho (erros da IA ou do projeto)

Registrar isso é parte da honestidade do método.

1. **Layout do banco:** a primeira versão da análise supôs o banco perto do stack. Foi corrigida.
2. **Corrente de fuga do banco:** foi calculada por célula e deveria ser por string (o banco tem 37 células em série). A perda de espera passou de 1,5 a 11 W para 0,8 W por módulo.
3. **Validação do SVM:** com validação cruzada comum, o SVM caiu a F1 de 0,30 em faixa de potência não vista. A validação cruzada agrupada por faixa elevou o resultado a 0,84. Os dois resultados foram mantidos e relatados.
4. **Falsos positivos no sinal misto:** a decisão com a amplitude total gerava erro. Passou a usar a amplitude da parte de alta frequência.
5. **688 manobras por dia:** a primeira simulação do modo seletivo, com erros independentes e sem histerese, dava esse número. Era um erro de modelagem. Com a decisão corrigida e a histerese de limiar, caiu para 16 por dia.
6. **Rascunho de resultados:** cinco afirmações imprecisas foram corrigidas (por exemplo, que o SVM superava a regra em tudo).
7. **Ruído por minuto no ano simulado:** o primeiro ano para o aplicativo usou o ruído de uma janela de 50 ms em cada passo de 1 minuto, quando cada minuto é a média de cerca de 1.200 janelas. Isso fazia o alerta do filtro oscilar. Foi corrigido.
8. **Dose de dano com filtro velho:** o modelo só contava o dano nas janelas expostas sem filtro. Mas um filtro com pouca capacitância amplifica o ripple por ressonância, e o dano passa a aparecer fora dessas janelas. O modelo foi corrigido para seguir o ripple que realmente chega ao stack.
9. **Horas em espera:** a primeira versão não contava as horas em espera como horas de vida, o que favorecia a espera por um artefato do modelo. Passou a contá-las (hipótese conservadora).
10. **Compilação do firmware:** a primeira compilação falhou por uma constante não definida (`M_PI`). Corrigido.
11. **Média do filtro no começo do dia:** a média exponencial começava com uma amostra ruidosa. Passou a valer a média simples até a média exponencial se estabilizar, nos dois lados (Python e C++), e a equivalência foi conferida de novo.
12. **Fórmula do livro no laboratório:** a primeira "fórmula do livro" para a atenuação usava um capacitor ideal (sem ESR e sem ESL) e dava o dobro do valor do modelo, o que não é um segundo caminho de cálculo e sim uma aproximação ruim. Foi trocada pelo divisor de impedâncias escrito em números reais; a versão ideal fica só como lição (mostra o peso da ESR e da ESL). Também o teste do JavaScript no Node falhou na primeira rodada por usar o índice errado dos argumentos de linha de comando, e o atalho de URL do laboratório ignorava os valores por causa de uma barra perdida na expressão regular.
13. **Versão 0 do motor:** o arquivo `motor_simulacao_v0.zip` nunca foi encontrado, então a versão 0 não foi lida nem executada. As comparações com ela no rascunho dependem disso.

## 5. O que a IA não fez, e os limites

- Não validou nenhum número contra dado real. A simulação é coerente com o texto e com os testes, mas não foi comparada com medição.
- Não testou o firmware em hardware nem o aplicativo em um celular.
- Não pesquisou datasheets, preços de fornecedores nem as páginas exatas das referências. Esses itens estão em `docs/pesquisa_pendente.md` para o autor conferir.
- Algumas referências foram citadas por busca na internet (por exemplo, a de Chen et al. 2022 e o critério de 5% de perda de capacitância). O autor deve conferir o trecho exato antes de citar.

## 6. Como o autor pode defender o uso da IA

O que torna o uso defensável: as decisões de projeto e as hipóteses são do autor e estão escritas; cada valor sem fonte está marcado; há 118 testes que o autor pode rodar; os erros acima foram achados e corrigidos de forma documentada; e o autor consegue rodar e explicar cada arquivo (ver `docs/explicacao_codigo.md` e `docs/demonstracao_banca.md`). A responsabilidade pelo conteúdo é do autor. Sugestão de frase para a metodologia: "A implementação em Python, os testes e os rascunhos foram desenvolvidos com assistência do Claude Code (Anthropic). As decisões de projeto, as hipóteses e a revisão dos resultados são do autor. Todo valor sem fonte pública está identificado como estimativa."

## 7. Etapas de 11/12/2026 (para o registro de uso, a atualizar a cada dia)

Acrescentado para o texto final. Cada etapa diz quem fez o quê.

1. **Pesquisa sobre o artigo do Tegani (custo de partida):** feita por um agente de pesquisa do Igor, fora deste computador, com o prompt escrito pelo Claude Code (`docs/prompt_tegani_unidade.md`, versões 1 a 3). O agente leu o artigo em três rodadas. Limitações relatadas por ele: na primeira rodada leu só 100 mil de cerca de 530 mil caracteres; na terceira leu o HTML completo, sem páginas, e uma fórmula da Seção 2.3 não carregou. As citações foram conferidas uma a uma e o Claude Code corrigiu duas afirmações suas antes de gravá-las (a Eq. 8 e a Tabela 1).
2. **Correção de comentários no código:** feita pelo Claude Code (`api/parametros.py`, `planta_virtual/planta.py`, `controlador/premissas.py`). Só comentários; os valores não mudaram. Verificado só a sintaxe, não a suíte inteira.
3. **Decisões sobre o custo de partida e o custo de parada:** tomadas pelo Igor (`DECISOES.md`, seção DECIDIDO). O Claude Code registrou as decisões e propôs a forma de apresentar na banca.
4. **Sensibilidade do custo de parada:** script escrito e rodado pelo Claude Code (`docs/registro_2026-12-11/codigo/sensibilidade_parada.py`). Reproduz o caso-base de R$ 422 mil (A) e R$ 718 mil (B) antes de comparar.
5. **Conferência de texto:** cada afirmação sobre o artigo foi confirmada, ou marcada como não confirmada, antes de entrar no diário.
6. **Tarefa 1 da IA de controle (registro de evidências):** implementada por um subagente do Claude Code (modelo Sonnet), revisada por outro subagente (revisão de conformidade com o brief e de qualidade). Aprovada nas duas revisões. Ver `docs/superpowers/sdd-ia-controle/progress.md`.
7. **Tarefa 2 da IA de controle (motor de hipóteses):** implementada por subagente (Sonnet) e revisada por outro subagente, com aprovação de conformidade e de qualidade. Limiares são exemplos não calibrados.
8. **Tarefa 3 (escolha por cálculo) e Tarefa 4 (curva de aprendizado) da IA de controle:** implementadas por subagentes (Sonnet) e revisadas por outros subagentes. Ambas aprovadas em conformidade e qualidade.
9. **Tarefa 6 da IA de controle (interface da banca e endpoint /aprendizado):** implementada por subagente (Sonnet), reprovada em spec na primeira revisão (número fixo no texto e dados antigos quando a API cai), corrigida pelo mesmo subagente e aprovada na rerevisão. Ver `docs/superpowers/sdd-ia-controle/progress.md`.
10. **Fechamento:** suíte completa com a malha no ar: 268 testes passando. Um teste de integração tinha corrida (espera fixa); o Claude Code trocou por espera com limite, sem mudar a tolerância.
