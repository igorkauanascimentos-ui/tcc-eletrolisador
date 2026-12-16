# IA de controle do eletrolisador: desenho (11/12/2026)

Escrito para: o Igor (autor) e a banca. Status: **aprovado no essencial pelo Igor em 11/12 (decisão do motor: cálculo com evidências, sem modelo de linguagem; aprendizado entra nesta etapa). Pendências na seção 9.** Nada foi construído ainda; o plano de execução vem antes.

## 1. Intenção (o que o Igor descreveu)

- A IA não é um chat (como o ChatGPT). Não tem caixa de conversa. É uma **IA de controle**: recebe os sensores, entende o que está acontecendo no local, escolhe uma ação e a executa no controlador (CLP).
- Ela **confirma o que lê**. Quando um sensor mostra algo fora do normal, ela consulta fontes externas (radiação, temperatura da cidade, preço de energia) antes de agir. Exemplo do Igor: a queda de radiação no sensor pode ser uma sombra passageira (ele deu o exemplo de um ônibus passando). Se a previsão e a medição de outras fontes confirmam a sombra, a ação é "manter e monitorar". Se não confirmam, a ação muda.
- Ela **se adapta a cada pilha**. Nem todas as pilhas sofrem dano igual. A IA lê os resultados das próprias decisões (a tensão medida, a produção de H₂ e o consumo) para saber se a escolha dela está funcionando, e ajusta.
- Ela **melhora com o tempo** e com a situação em curso.
- Ela mostra uma **interface** com o que está acontecendo e o que foi decidido (ver seção 5).

## 2. O que já existe no projeto (não duplicar)

| Parte da intenção | Já existe em | Situação |
|---|---|---|
| Ler sensores | `api/main.py` (`/sensores`), CLP `clp/servidor.py` | Pronto |
| Decidir a carga de cada pilha | `controlador/decisao.py`, `controlador/otimo.py` | Pronto (regras e otimização) |
| Limites de segurança | `controlador/restricoes.py` (`cargas_max`) | Pronto. A IA não ultrapassa esses limites. |
| Adaptar ao desgaste da pilha | `estimacao/rls.py`, `controlador/desgaste_aprende.py` | Pronto para a taxa de desgaste (regressão recursiva, não rede neural nem aprendizado por reforço) |
| Aprender o erro da previsão de sol | `controlador/aprendizado.py` | Pronto, no cenário A de 2025 |
| Log de eventos | `api/main.py` (`/ultima_decisao`) | Parcial: guarda só a última decisão |
| Painel | `painel/ia.html` | Existe, mas não tem a linha do tempo da imagem |

O que falta: (a) o **motor de hipóteses** que liga sensores, fontes externas e decisão; (b) o **registro de evidências** (cada passo com hora e fonte); (c) a **interface** da imagem; (d) a **parte de fontes externas**.

## 3. Abordagens (escolha pendente)

**A. Só regras e estimador, sem busca na internet.** O motor de hipóteses usa regras fixas (ex.: "queda de radiação de mais de X% em Y minutos, com previsão de céu limpo, é sombra passageira"). Tudo reproduzível e testável. Trade-off: não há busca em tempo real. Fica mais fraco na parte que o Igor descreveu como "pesquisar para confirmar".

**B. Agente com modelo de linguagem e busca na web decide.** Segue a descrição do Igor ao pé da letra. Trade-off: não é reproduzível (a mesma situação pode gerar outra decisão), difícil de testar, difícil de defender na banca, e um erro de interpretação pode levar a uma ação física errada. Não recomendo para a parte que escolhe a ação.

**C. Híbrido (recomendado).** Quem decide e age é o motor de regras da abordagem A, dentro dos limites de segurança. As fontes externas entram como **evidência**: na simulação do TCC, cada fonte é gravada uma vez com data (instantâneo), e o resultado é reproduzível; na operação real, a IA consulta a fonte ao vivo e, se a consulta falhar, usa o último instantâneo e avisa no log. Um modelo de linguagem, se o Igor quiser, só escreve o texto do log em português; nunca escolhe ação.

Recomendo **C**. Ele dá a aparência e o comportamento descritos pelo Igor, mantém o TCC reproduzível e deixa claro para a banca onde a IA decide (regras e estimador, não um chat).

## 4. Ciclo da IA (cada hora, ou a cada 5 minutos na janela de monitoramento)

1. **Perceber:** ler sensores (radiação, temperatura, pressão, tensão das pilhas, produção, consumo).
2. **Verificar:** comparar a leitura com a previsão e com as fontes externas (radiação e temperatura da cidade, preço). Cada verificação vira uma linha do log com fonte e hora.
3. **Concluir:** escolher a hipótese mais provável (normal, sombra passageira, queda real de sol, pilha com desgaste acima do esperado, falha de sensor, falha do CLP). Cada hipótese tem uma regra escrita e testável.
4. **Decidir:** escolher a carga de cada pilha com o controlador atual, dentro de `cargas_max`.
5. **Agir:** enviar o comando ao CLP e confirmar a aplicação.
6. **Observar:** medir o efeito (tensão, produção) na hora seguinte.
7. **Aprender:** atualizar a taxa de desgaste de cada pilha (RLS, já existe) e o erro da previsão (já existe). Anotar no log o que mudou.

Regra de segurança: a IA não pode pedir carga acima de `cargas_max`, mesmo que a hipótese dela diga o contrário. Uma hipótese sem confirmação em fonte externa leva a uma ação conservadora (manter ou monitorar), nunca a uma ação mais agressiva.

## 5. Interface (a partir da imagem enviada)

- **Cabeçalho:** estado "Online" e um sinal de atividade.
- **Linha do tempo** (uma linha por passo do ciclo): "Dados recebidos" (com os valores lidos), "Pesquisa em fontes confiáveis" (com a fonte), "Informações confirmadas", "Decisão tomada" (com a justificativa), "Ação executada" (com o comando enviado ao CLP). Cada linha tem a hora.
- **Barra inferior:** estado geral ("Sistema operando normalmente") com um indicador.
- **Menu lateral:** início (linha do tempo), gráficos, configurações e informações.
- **Painel de resultados** (duas abas, conforme o Igor): quanto hidrogênio foi produzido, quanto de energia foi consumida, quanto dinheiro foi economizado com a IA (comparado com a estratégia ingênua), e a vida útil restante estimada de cada pilha.
- **Identidade visual:** a da imagem (fundo escuro, verde de destaque, logotipo de gota azul com folha verde). Os valores da imagem (420 W/m², 33,1 °C, 12,8 bar) são **exemplo**, não resultado; a marcação "exemplo" fica no painel de testes. Uso o `painel/ia.html` como base.

## 6. Fora do escopo desta etapa

- Aprendizado por reforço: não entra (decisão já registrada no `CLAUDE.md`).
- Conversa em linguagem natural com o operador: não entra.
- Mudança nos limites de segurança do CLP: não entra.

## 7. Escolhas minhas (corrija se não concordar)

- Hipóteses com regras fixas e uma tabela de regras por hipótese, para a banca poder ler.
- O log guarda, para cada passo: hora, dado, fonte, hipótese, decisão e resultado observado.
- Na simulação, fontes externas são instantâneos gravados com data (`dados_externos.py` já existe no projeto para isso).
- Os números da imagem são exemplo, marcados como tal.

## 8. Perguntas pendentes para o Igor

1. **Quem decide e age: regras e estimador (recomendo, abordagem C) ou um modelo de linguagem com busca na web (abordagem B)?** Precisa de resposta antes de construir, porque muda o que é testável e o que a banca vai avaliar.
2. **Você concorda que, na simulação do TCC, as fontes externas sejam gravadas uma vez (instantâneos com data), e que na operação real a IA consulte ao vivo?**
3. **A leitura do exemplo do ônibus está certa?** Entendi como sombra passageira. Se for outra coisa (por exemplo, uma falha de sensor por vibração), a regra muda.

## 9. Atualização de 11/12 (segunda mensagem do Igor)

### Decisões do Igor
- **Quem escolhe a ação: cálculo com evidências.** A IA junta o que o CLP envia, as fontes externas e o que ela já aprendeu (a memória). Calcula, para cada opção (manter, reduzir, monitorar, parar), um custo esperado (hidrogênio, desgaste, energia comprada, risco) e escolhe a melhor. Não é modelo de linguagem. Isso é o caminho C, com a parte de cálculo explícita.
- **O aprendizado entra nesta etapa,** para a banca ver a IA se adaptando.
- **A interface vai ser usada na banca.** Precisa de botões de cenário e de uma área que mostre a IA se adaptando e os canais se ligando.

### Memória da IA (três fontes, cada uma com rótulo na interface)
1. **Premissas com fonte** (`controlador/premissas.py`): valores do TCC e da literatura, com a origem escrita.
2. **Aprendizado** (estimador RLS da taxa de desgaste e correção da previsão de sol): mostra a curva da estimativa convergindo ao valor verdadeiro da simulação, que fica escondido da IA (como em `controlador/desgaste_aprende.py`).
3. **Evidências do momento** (fontes externas e leituras do CLP): instantâneos com data na simulação; consulta ao vivo na operação.

### Botões de cenário para a banca
- Simular nuvem passando (já existe: cenário A_nuvem).
- Simular falha de sensor (já existe).
- Simular falha do CLP (já existe).
- Simular corte de energia e preço alto (cenário B, já existe).
- Mostrar a IA se adaptando (curva de aprendizado da seção 2).
- Mostrar os canais se ligando (diagrama de fluxo: sensores, fontes, IA, CLP, interface), acendendo na ordem do ciclo.

Cada botão roda a simulação já pronta e mostra o resultado na linha do tempo. Nenhum botão mostra um número que não saiu da simulação (regra do `CLAUDE.md`).

### Correção de ripple pela IA (proposta, não entra nesta etapa)
O Igor quer que, quando a IA detectar ripple prejudicial, ela envie sinal ao CLP para ativar uma correção, e que isso seja mais uma função do controlador. Minha proposta: deixar para a próxima etapa, depois de a IA de controle estar pronta, porque hoje o TCC trata o filtro de capacitor de filme como fixo, sem chaveamento.

Sobre a ideia de vários indutores e capacitores, cada um numa frequência (filtro multirressonante, em português): a literatura brasileira já tem estudos sobre isso, então não é contribuição nossa. Na banca, cabe citar e apontar a lacuna que o controlador preenche (decidir quando ativar), e não reivindicar a técnica. A pesquisa dessas referências deve ser feita pelo agente do Igor (ver `docs/prompt_pesquisa_ripple_p100.md`).

### Pendências
1. **O que é o "P100"?** Não encontrei esse termo em nenhum documento do projeto. Preciso saber a que ele se refere antes de citar no texto.
2. **A correção de ripple entra nesta etapa ou na próxima?** Minha escolha: próxima (seção anterior).
3. **O exemplo do ônibus** continua lido como sombra passageira.

**Correção (11/12/2026):** o "P100" da pendência 1 era "Pecém" (planta piloto da EDP). Pendência resolvida. Prompt corrigido em `docs/prompt_pesquisa_ripple_p100.md`.

## Escopo que faltava (pedido do Igor, 12/12/2026)

A versão de 11/12 deixou de fora três pontos que o Igor pediu. Correção minha: eu tinha adiado o ripple por proposta própria, e isso não foi decidido pelo Igor. Os três entram como requisitos. A ordem de implementação fica para o plano (`writing-plans`), que precisa de aprovação antes de qualquer código.

### A. Mais tipos de decisão e aprendizado com entradas, saídas e sensores
- A IA não decide só "operar ou esperar". Os tipos de decisão incluem reduzir carga, parar, manter, monitorar e pedir verificação de sensor ou de manutenção.
- Ela analisa as entradas (sensores, previsão, preço), as saídas (potência, hidrogênio produzido, valor gasto) e a relação entre eles, para entender o que precisa ler.
- Com isso, identifica problemas que podem estar acontecendo (por exemplo, produção abaixo do esperado para a corrente aplicada) e registra a hipótese no log.
- Adapta a resposta ao desgaste de cada pilha, lendo como as saídas mudam com o tempo. Base já existente: `controlador/desgaste_aprende.py` (RLS) e o módulo de adaptação de 12/12 (`controlador/investigacao.py`, perda por hora e hipóteses com regras fixas).
- Limite: a leitura de saídas e a investigação usam regras fixas e dados da própria planta. Não há aprendizado por reforço.

### B. Correção de ripple pela IA (função do controlador)
- Quando a IA detecta ripple prejudicial (análise das variações de corrente, já prevista na seção "Ideia central" do TCC), ela envia sinal ao CLP para ativar a correção.
- A correção é feita por capacitores e indutores, cada um atuando em certas frequências (filtro multirressonante). A técnica já tem estudos na literatura brasileira. A contribuição do trabalho é decidir quando ativar, e não a técnica em si. Citar e apontar a lacuna, sem reivindicar a técnica.
- Dependências: a pesquisa de ripple (`docs/pesquisa_ripple_resultado_2026-12-11.md`) e o modelo de chaveamento do filtro, que hoje é tratado como fixo no TCC.
- Pergunta para o Igor (no plano): o chaveamento entra no modelo da simulação (com tensão e frequência de chave) ou só como sinal de decisão? Ver a pendência 2 acima, que fica reaberta.

### C. Valor em um ano (hipotético, para a escrita)
Ver `docs/valor_em_um_ano_rascunho.md`. Não altera o texto do TCC.
