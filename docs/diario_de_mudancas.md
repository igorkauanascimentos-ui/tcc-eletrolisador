# Diário de mudanças

Escrito para: o Igor, para o TCC. Cada dia, o que mudou no projeto, o que ficou bom, o que ficou ruim e o que precisa ser ajustado na escrita do texto. Nada aqui é resultado novo sem rodada registrada em `docs/registro_<data>/`.

Legenda:
- **BOM**: avanço que pode entrar no texto como está.
- **RUIM**: problema ou limite que precisa ser dito na banca.
- **ESCRITA**: frase do texto (ou de documento) que precisa mudar por causa da mudança.

---

## 10/12/2026

### O que mudou
- Malha completa roda o cenário A e o cenário B, com os eventos de nuvem (A) e de corte zerado mais PLD triplicado (B). Comando: `python -m malha.simular`.
- Tanque corrigido: contava uma hora só quando a produção mudava. Agora conta pelo contador de horas da planta (HR22).
- API aceita o cenário B (corte, PLD e previsão do corte). Endpoint `/reiniciar` para cada rodada começar zerada.
- Registradores de 16 bits saturam em 65.535 kW (o corte da usina inteira chega a 109 MW).
- Decisão sobre o H₂ (Igor): valor de referência de R$ 22/kg, com destino de consumo interno (resfriamento do turbogerador, no lugar do hidrogênio cinza). O tanque fica fora da decisão.
- Decisão sobre a partida (Igor): 150 µV por evento, de Tegani et al. (2026). Caso-base mantido.

### BOM
- A malha completa funciona de ponta a ponta com os dois cenários, com eventos, e grava retificador e tanque hora a hora.
- Teste novo do cenário B (4 testes) e teste do tanque corrigido. Suíte com a pilha no ar: 230 testes antes dos 4 novos.
- Sensibilidade do custo de partida pode ser rodada sem mexer no arquivo principal de premissas (ver registro do dia).

### RUIM
- **O custo de partida (R$ 1.015 por partida) decide o dia.** Depois de uma nuvem, a pilha fica parada até o fim do dia mesmo com sol voltando. Precisa ser dito na banca, com a sensibilidade.
- **Ambiguidade de unidade no Tegani:** o artigo não diz se os 150 µV são por célula, por pilha ou por módulo. Se fossem por pilha, cada partida custaria cerca de R$ 8, e o resultado mudaria muito. Leitura adotada: por célula (consistente com o código). Precisa ser confirmada no artigo ou com os autores.
- **No cenário B, a previsão "mesmo horário do dia anterior" pode dar prejuízo** (28/04: compra de R$ 5.708 para R$ 4.073 de H₂).
- **O corte de 109 MW não é o do eletrolisador.** O eletrolisador tem 1,25 MW. O corte é da usina inteira, e a parte que o eletrolisador pode usar é limitada pela potência dele. Precisa de uma frase explicando isso.
- **Sem falha de sensor e de CLP na malha ainda.** Só nuvem e corte/PLD foram simulados.

### ESCRITA (o que precisa mudar no texto)
- **Valor do H₂ (R$ 22/kg):** dizer que é **valor de referência**, um **custo evitado** (o hidrogênio substitui o cinza no resfriamento do turbogerador), e não uma receita de venda. A banca vai perguntar.
- **Tegani (150 µV):** dizer que o valor é por partida e por célula (leitura adotada), e citar a fonte exata. Incluir a sensibilidade (50 e 15 µV) e dizer que o resultado depende desse número.
- **Tanque:** dizer que o volume de Pecém não foi encontrado (500 kg é estimativa) e que o tanque fica fora da decisão, porque no cenário A o preço é fixo e guardar não rende.
- **Corte e eletrolisador:** explicar que o corte é da usina e que o eletrolisador usa no máximo 1,25 MW.
- **Previsão do B:** dizer que a previsão "mesmo horário do dia anterior" é a premissa mais simples, e que ela falha em dias sem corte.
- **Registro do dia 10/12 (seção 4 "Pergunta para o Igor"):** as duas perguntas foram respondidas hoje. Atualizar o registro.
- **`docs/limitacoes.md`:** a linha "O tanque ... falta definir o destino do H₂" está desatualizada. O destino é consumo interno (valor de referência).
- **`docs/o_que_foi_feito_em_portugues.md`:** os números antigos do cenário A (R$ 422 mil e R$ 466 mil) precisam de nota sobre a sensibilidade da partida.

---

## 11/12/2026

### O que mudou
- Sensibilidade do custo de partida rodada para 50 µV e 15 µV, nos cenários A e B, sem alterar `premissas.py` (script em `docs/registro_2026-12-10/codigo/sensibilidade_partida.py`, saídas em `dados/sens_*.txt`).
- Registro do dia 10/12 atualizado com as decisões do Igor (H₂ como custo evitado; 150 µV por célula) e com a seção 7 (sensibilidade).

### BOM
- A ordem entre as estratégias não muda em nenhum valor de partida testado: ótimo ≥ controlador > escalonada > ingênua. O resultado é robusto na comparação, mesmo que o valor absoluto mude.
- O ganho do controlador sobre a ingênua fica em torno de R$ 1,5 milhão por ano no cenário B, nos dois extremos (150 µV e 15 µV).

### RUIM
- **O valor absoluto depende muito do custo de partida.** A margem anual do controlador no A vai de R$ 422 mil (150 µV) a R$ 857 mil (15 µV). A banca vai perguntar qual é o certo.
- **Com partida barata, o controlador liga e desliga quase todo dia** (727 partidas no A, contra 365 no caso-base). Na prática ele se aproxima da regra ingênua em número de partidas.
- **A distância do controlador ao ótimo sobe para 6 a 8% com partida barata.** A previsão de 12 horas não capta tudo o que o ótimo capta.
- **A unidade da partida (por célula) ainda não está confirmada no artigo de Tegani.** Se for por pilha, o custo cai para cerca de R$ 8 e o caso-base muda muito.

### ESCRITA (o que precisa mudar no texto)
- **Resultados do controlador:** apresentar as três linhas de sensibilidade (150, 50 e 15 µV), não só o caso-base. Dizer que o caso-base é a leitura por célula do Tegani, e que a ordem entre estratégias não muda.
- **Ganho sobre a ingênua:** dizer que o ganho do controlador é de cerca de R$ 1,5 milhão por ano no cenário B, robusto ao custo da partida.
- **Distância ao ótimo:** no texto, dar 2% (caso-base A) e 6 a 8% (partida barata A). Não dizer que o controlador "chega perto do ótimo" sem essa ressalva.
- **Tegani (unidade):** a seção de premissas precisa dizer por célula e citar a página do artigo quando for confirmada. Hoje está pendente.
- **`docs/o_que_foi_feito_em_portugues.md`:** os números antigos (R$ 422 mil e R$ 466 mil) precisam de nota com a sensibilidade.

---

## 11/12/2026 (parte 2: falhas na malha e correção de segurança)

### O que mudou
- Eventos de falha na malha: sensor de corrente A e CLP, nos cenários A e B, entre 10h e 13h. Registro em `docs/registro_2026-12-11/`.
- **Correção de segurança:** a histerese do controlador mantinha uma pilha ligada mesmo com o limite de carga zerado. Corrigida, com teste.
- Hora com CLP fora passa a ser contada como parada na API (`/hora_sem_decisao`), para que a volta seja cobrada como partida.
- Decisões registradas em `DECISOES.md`.

### BOM
- A malha agora responde a falhas reais de processo (um sensor ou o CLP param de verdade), não só a falhas simuladas dentro do código.
- O teste de segurança pegou um erro real, que só aparecia na malha completa. Isso mostra que a malha tem valor além dos testes de unidade.
- A ordem entre falha de sensor e falha de CLP é a mesma nos dois cenários: a pilha para e a volta é uma partida.

### RUIM
- **Uma falha de três horas no A derruba o resto do dia** (perda de 42 kg de H₂, cerca de R$ 930). A causa é o custo da partida (R$ 1.015). Isso precisa ser dito na banca, junto com a sensibilidade de 15 µV.
- **Estava errado até hoje:** a histerese deixava uma pilha operar com sensor de segurança em falha. Não afetou os resultados anteriores (só mexe quando há limite), mas precisa ser dito como correção feita na simulação, e não como resultado.
- **Erro de ambiente:** `test_m_firmware` falha em rodada conjunta por permissão no diretório temporário. Passa sozinho.

### ESCRITA (o que precisa mudar no texto)
- **Segurança:** dizer que o controlador respeita o limite de segurança mesmo com uma pilha já ligada, e que o teste (`test_ao_limite_nao_e_furado_pela_histerese`) cobre esse caso.
- **Falhas:** dizer que a falha de três horas tem perda grande no A por causa da partida, e não pela falha em si. Dar as duas linhas: A (42 kg perdidos, sem religar) e B (51 kg perdidos, religa às 13h).
- **Falha do CLP:** dizer que a hora sem decisão conta como parada. Antes desta correção, a partida na volta não era cobrada.
- **Registro do dia 10/12, seção 6 (próximos passos):** falhas de sensor e de CLP já foram feitas.

---

## 11/12/2026 (parte 3: falhas com partida barata)

### O que mudou
- Falhas de sensor e de CLP rodadas com 15 µV (e com 50 µV, em andamento) nos cenários A e B. Registro na seção 7 do `registro_2026-12-11`.
- Erro de ambiente do `test_m_firmware` corrigido (limpeza de diretório temporário no Windows). Suíte: 237 testes passam.

### BOM
- Com partida barata, a pilha religa depois da falha no A. A perda cai para 16 kg, que é só a produção das três horas paradas. Isso mostra que o mecanismo de 42 kg é o custo de partida, e não um problema da malha.

### RUIM
- **A perda de falha no A depende do custo da partida.** Com 150 µV: 42 kg perdidos e sem religar. Com 15 µV: 16 kg e religa às 13h. A banca vai pedir os dois.
- **No B, a falha de três horas custa mais com partida barata** (65 kg, contra 51 kg), porque o controlador religa várias vezes por dia para aproveitar o corte.
- **A unidade do Tegani continua pendente.** Sem o artigo, o caso-base pode estar cem vezes acima ou abaixo.

### ESCRITA (o que precisa mudar no texto)
- **Falhas:** apresentar a tabela com 150 µV e 15 µV (e 50 µV). Dizer que a perda no A é consequência do custo de partida, e que com partida barata a pilha religa.
- **Sensibilidade:** registrar que o resultado do B aumenta com partida barata (de R$ 718 mil para R$ 1,4 milhão de margem anual) e que a ordem entre estratégias não muda.
- **Ferramenta:** dizer que o custo da partida foi trocado por variável de ambiente, só na simulação; o arquivo de premissas continua com o caso-base.

### Atualização da parte 3 (mesmo dia)
- **50 µV feito** (oito rodadas, limpas). Tabela completa na seção 7b do registro.
- **BOM:** o B dá o mesmo resultado com 15 e 50 µV (decisões idênticas hora a hora). Isso dá um intervalo estável para o texto.
- **RUIM:** a subida dos programas esperava só 5 s; a primeira rodada de 50 µV perdeu as falhas do B. Corrigido (30 s e erro explícito). Qualquer tabela anterior que tenha rodado nessas condições precisa ser conferida. As de 15 µV não tiveram erro.
- **ESCRITA:** na tabela de sensibilidade, usar as três colunas (150, 50 e 15 µV) e dizer que o B é estável entre 15 e 50 µV.

---

## Como usar este diário

Todo dia, antes de fechar: acrescentar uma seção com a data, e as três listas (BOM, RUIM, ESCRITA). Quando uma pendência de escrita for resolvida, marcar com "(feito)" e a data, em vez de apagar.

---

## 11/12/2026 (Tegani: resposta do agente de pesquisa)

### BOM
- O agente achou o artigo e informou o que não consegue confirmar. Isso evita colocar um número na tese sem base.

### RUIM
- **O artigo encontrado (Energies 19(10), 2482, 2026, DOI 10.3390/en19102482) não declara a unidade do custo de partida.** O valor 1,5 × 10⁻⁴ V aparece na Eq. 8, mas sem base (célula, pilha ou módulo). A tensão de referência do fim de vida também não tem base declarada.
- **Os outros números atribuídos ao Tegani no projeto não foram encontrados nesse artigo:** 6 µV/h em operação, 2,5 µV/h em parada, fator 3,5 em carga baixa e carga mínima de 15% na Tabela 1. Podem vir de outra fonte. Precisa conferir antes do texto final.
- **O agente leu só 100 mil de cerca de 530 mil caracteres.** As citações de página são de resumo, não verificadas.

### ESCRITA (o que precisa mudar no texto)
- **Não citar página nem equação do Tegani até o PDF ser conferido.**
- **Premissas:** o caso-base de 150 µV fica como está, marcado como "unidade não confirmada". A sensibilidade de 50 e 15 µV continua sendo a forma de mostrar a dependência.
- **Fonte dos demais números de desgaste:** identificar antes de escrever a seção de premissas.

### Segunda rodada do agente de pesquisa (11/12/2026, mesmo dia)

#### BOM
- Os números de desgaste do projeto (6 µV/h e 2,5 µV/h) aparecem no artigo de Energies como V/h, o que bate com o código. O agente também não inventou outro artigo: disse que não achou nenhum Tegani de 2026 sobre desgaste PEM.

#### RUIM
- **A leitura do agente está incompleta.** Ele leu só até a Seção 2.4. A Tabela 1 é imagem, e a Tabela 5 não foi lida. Os achados são de resumo, não verificados no PDF.
- **A redação não bate com a citação do projeto.** O artigo traz μ = 3,5 em p̃ = 0,15 (Eq. 6), e não "até 3,5 vezes". A carga mínima de 15% aparece como P_min = 0,15 P_nom, sem a frase "por pilha".
- **Na primeira rodada eu disse que o 1,5 × 10⁻⁴ V estava na Eq. 8.** Pela segunda leitura, a Eq. 8 é a de deriva por carga, e o termo de partida não tem número de equação identificado. Corrijo aqui para não levar o erro ao texto.
- **O código atribui a carga mínima de 15% à Tabela 1** (`api/parametros.py`, linha 7). Essa tabela não foi lida, então a referência ainda não está confirmada.

#### ESCRITA (o que precisa mudar no texto)
- **Não citar página, tabela ou equação do Tegani** até alguém abrir o PDF e conferir as Seções 2.2 e 2.3, as Eqs. (6) e (8), e as Tabelas 1 e 5.
- **Quando a conferência for feita:** trocar a frase "até 3,5 vezes" pela redação exata do artigo (μ = 3,5 em p̃ = 0,15), se ela for confirmada.
- **Premissas:** 6 µV/h e 2,5 µV/h são candidatos a manter, mas só com a citação conferida. O 1,5 × 10⁻⁴ V continua sem base declarada: caso-base por célula, marcado como não confirmado.

### Terceira rodada do agente (11/12/2026): leitura do HTML completo do artigo

#### BOM
- Agora temos o texto do artigo lido até o fim, com as tabelas 1 e 5. Três números estão confirmados: P_min = 0,15 P_nom por pilha, μ = 3,5 em p̃ = 0,15 e d_load = 6 × 10⁻⁶ V/h.
- A V_eol está declarada por célula. Ficou claro o que o artigo diz e o que não diz.

#### RUIM
- **A base do 1,5 × 10⁻⁴ V por partida e parada não está no artigo.** Continua aberta. É a pergunta que decide o caso-base.
- **O 2,5 µV/h de parada não entra na Eq. (8) de um dia.** O controlador usa esse valor nas horas paradas, o que o artigo não faz. Precisa de decisão.
- **Os comentários do código citavam a Tabela 1 do artigo para a carga mínima.** A Tabela 1 é comparação qualitativa. Corrigido nos três arquivos ativos (`api/parametros.py`, `planta_virtual/planta.py`, `controlador/premissas.py`). Os registros antigos em `docs/registro_*` não foram mexidos.
- **Uma fórmula da Seção 2.3 não carregou na leitura.** Os valores daquele trecho vieram da Eq. (8) e da Tabela 5. Conferir no PDF se houver dúvida.

#### ESCRITA (o que precisa mudar no texto)
- **Citar a Tabela 5 do Tegani para a carga mínima e para os valores de desgaste**, não a Tabela 1. Isso vale para o TCC, que hoje cita a Tabela 1 nesse ponto. Não alterei o texto do TCC: a correção vai para `docs/anotacoes_brainstorm.md`.
- **Carga mínima:** "15% da nominal por pilha, Tegani et al. (2026), Seção 2.2 e Tabela 5".
- **Multiplicador de carga baixa:** "μ = 3,5 em carga de 15% da nominal, Eq. (6)". Não usar "até 3,5 vezes".
- **Base do incremento de partida:** não afirmar célula ou pilha no texto até a decisão do Igor. Dizer que o artigo não declara a base, e apresentar a sensibilidade.

---

## 11/12/2026 (decisões do Igor e sensibilidade da parada)

### Decisões tomadas pelo Igor (registradas em DECISOES.md, seção DECIDIDO)
- **Base do 1,5 × 10⁻⁴ V:** por célula, caso-base mantido. Na banca, mostrar a versão por pilha (cerca de R$ 8 por partida) como limite inferior.
- **Custo de hora parada (2,5 µV/h):** mantido no controlador como extensão do modelo, com linha extra de sensibilidade sem ele.

### Teste feito hoje: sensibilidade sem o custo de hora parada
Script: `docs/registro_2026-12-11/codigo/sensibilidade_parada.py`. Saídas em `docs/registro_2026-12-11/dados/parada_*.txt`. Premissas não alteradas (o script troca a constante só na execução). A linha de 2,5 µV/h reproduz os números anteriores (A: R$ 422 mil; B: R$ 718 mil), então a comparação é válida.

| Cenário | Estratégia | Com parada (2,5 µV/h) | Sem parada (0) | Diferença |
|---|---|---|---|---|
| A | controlador | R$ 422.245 | R$ 651.510 | + R$ 229 mil |
| A | ótimo | R$ 431.032 | R$ 663.619 | + R$ 233 mil |
| B | controlador | R$ 718.276 | R$ 807.120 | + R$ 89 mil |
| B | ótimo | R$ 924.512 | R$ 1.027.290 | + R$ 103 mil |

H₂ e número de partidas quase não mudam no A (55,27 t nos dois casos). A diferença é quase toda o custo de parada.

### BOM
- A ordem entre as estratégias não muda com o custo de parada: nos dois cenários, o ótimo fica à frente do controlador, e os dois ficam à frente das estratégias ingênua e escalonada.
- A linha sem o custo de parada dá um intervalo para a banca: o caso-base é o piso conservador.

### RUIM
- **O efeito é maior do que a conta de 4.000 horas sugeria.** A conta que circulou (cerca de R$ 68 mil) considerava uma pilha. O código cobra por pilha e por hora parada, e são duas pilhas. A diferença medida no A é de R$ 229 mil, o que equivale a cerca de 13.400 horas-pilha paradas por ano (R$ 17 por hora-pilha). Isso precisa ser dito na banca com este número, não com a estimativa.
- **O número de margem que circula como "R$ 466 mil" não bate com o registro atual.** O controlador no A dá R$ 422.245 (caso-base, mesmo número de `docs/contexto_completo_2026-12-11.md`). O R$ 466 mil aparece em `docs/o_que_foi_feito_em_portugues.md` e precisa ser revisado. Não usar R$ 466 mil no texto.
- **O custo de parada muda o B mais que o A em termos relativos** (B: +12%; A: +54%). No A, a parada passa a pesar mais do que o H₂ na margem, o que faz o custo da parada ser parte grande da conclusão.

### ESCRITA (o que precisa mudar no texto)
- **Premissa de desgaste em hora parada:** dizer que o artigo de Tegani não aplica esse termo na Eq. (8) de um dia, que a cobrança por hora parada é escolha do modelo (com justificativa física), e apresentar a linha sem a cobrança.
- **Resultados do controlador:** trazer a tabela com as duas linhas (com e sem parada) e as duas condições de partida (150, 50 e 15 µV, já registradas). Cuidado: o resultado absoluto depende de duas premissas, e a banca vai perguntar as duas.
- **Números antigos:** substituir R$ 466 mil por R$ 422 mil (caso-base) em `docs/o_que_foi_feito_em_portugues.md` e nos rascunhos, depois de conferir cada uso.

### IA de controle: descrição do Igor e desenho (11/12/2026, mesmo dia)

Imagem da interface guardada em `docs/registro_2026-12-11/imagens/interface_ia_identidade.png`. Desenho em `docs/superpowers/specs/2026-12-11-ia-controle-design.md`.

#### BOM
- A IA descrita é de controle, não um chat. Isso separa bem o trabalho do ChatGPT e pode ser dito na banca.
- Metade do que o Igor pediu já existe no código: leitura de sensores, decisão com limites de segurança, estimador que aprende o desgaste (RLS) e aprendizado da previsão de sol (`controlador/aprendizado.py`).
- A regra "sem confirmação, nunca ação mais agressiva" protege a planta e pode ser testada.

#### RUIM
- **Confirmar com busca na web em tempo real não é reproduzível.** Se a decisão depender da busca no momento, duas rodadas do mesmo dia podem dar resultados diferentes. Por isso proponho instantâneos com data na simulação.
- **Um modelo de linguagem que escolhe ação não é testável nem defensável na banca.** Proponho que ele, se usado, só escreva o texto do log.
- **A linha do tempo da imagem ainda não existe.** O log atual guarda só a última decisão (`/ultima_decisao`).
- **Os números da imagem (420 W/m², 33,1 °C, 12,8 bar) não são resultado.** Precisam ser marcados como exemplo no painel.
- **O exemplo do ônibus foi lido como sombra passageira.** Ainda não confirmado pelo Igor.

#### ESCRITA (o que precisa mudar no texto)
- **Descrever a IA como controle com hipóteses e fontes externas, não como chat.** Usar "motor de hipóteses" e "registro de evidências".
- **Declarar o que é reproduzível:** a simulação usa instantâneos gravados com data. A operação real consulta ao vivo.
- **Citar a adaptação:** a taxa de desgaste é estimada por regressão recursiva (RLS), não por aprendizado por reforço.
- **Incluir a interface e o painel de resultados (produção, energia, dinheiro economizado, vida útil)** como parte da contribuição.

#### Decisões pendentes (perguntas ao Igor, ver seção 8 do desenho)
1. Motor de decisão: regras e estimador (recomendado) ou modelo de linguagem com busca (B).
2. Instantâneos na simulação e consulta ao vivo na operação: concorda?
3. Leitura do exemplo do ônibus: sombra passageira?

### Brainstorming da IA (11/12/2026, segunda mensagem do Igor)

#### Decisões do Igor
- **O motor de decisão é cálculo com evidências**, sem modelo de linguagem. Para cada opção (manter, reduzir, monitorar, parar), a IA calcula um custo esperado com hidrogênio, desgaste, energia comprada e risco, e escolhe a melhor.
- **O aprendizado entra nesta etapa**, para a banca ver a IA se adaptando. A curva de aprendizado e os botões de cenário (nuvem, falha de sensor, falha do CLP, corte com preço alto) ficam na interface.

#### BOM
- A interface da banca ganha uma área que mostra o aprendizado, usando o que já existe no código (`controlador/desgaste_aprende.py` e `controlador/aprendizado.py`).
- A decisão por cálculo com evidências é testável e explicável, o que facilita a defesa.

#### RUIM
- **A ideia de filtro multirressonante (vários ramos LC, cada um numa frequência) não é contribuição nossa.** O Igor lembrou que já há estudos brasileiros. Na banca, citar a literatura e apontar a lacuna (decidir quando ativar a correção), sem reivindicar a técnica. A pesquisa está no `docs/prompt_pesquisa_ripple_p100.md`.
- **O termo "P100" não aparece em nenhum documento do projeto.** Não pode ser citado no texto até o Igor dizer o que é.
- **Correção de ripple pela IA** (sinal ao CLP para ativar o filtro) fica para a próxima etapa, porque o filtro atual do TCC é fixo.

#### ESCRITA (o que precisa mudar no texto)
- **Capítulo de ripple:** registrar que filtros multirressonantes já foram estudados no Brasil, com as referências encontradas, e que o trabalho não reivindica essa técnica.
- **Contribuição do controlador:** a decisão de quando ativar a correção, por cálculo com evidências, é a parte nova. Só escrever isso depois de a pesquisa confirmar a lacuna.
- **Sobre o P100:** só entra no texto com a definição do Igor e a fonte.

#### Correção (11/12/2026): "P100" era "Pecém"
- O Igor esclareceu que o termo era Pecém (a planta piloto da EDP), e não "P100". O prompt de pesquisa foi corrigido (`docs/prompt_pesquisa_ripple_p100.md`, item 3). Nenhum texto usou o termo errado.
- Pendência de "P100" dada como resolvida. O que falta: o agente trazer o que existe publicamente sobre ripple ou fonte de alimentação na planta do Pecém. Se não houver nada, dizer isso no texto.

#### Confirmação do Igor (11/12/2026)
- **Exemplo do ônibus confirmado como sombra passageira.** Vira um cenário "sombra passageira" na interface, separado da nuvem. Próximo passo: escrever o plano de execução da IA.

#### Plano de execução da IA (11/12/2026)
- Escrito em `docs/superpowers/plans/2026-12-11-ia-controle.md`: seis tarefas (registro de evidências, motor de hipóteses, escolha por cálculo, curva de aprendizado, cenários da banca na API, interface da banca). Aguarda aprovação do Igor. Nenhum código foi escrito ainda.
- **BOM:** cada tarefa tem teste antes da implementação, e a tarefa 6 (interface) tem verificação manual descrita.
- **RUIM:** o projeto não é repositório git, então o passo de commit virou "rodar a suíte". A tarefa 6 não tem teste automatizado de interface.
- **ESCRITA:** na metodologia, descrever a IA como motor de hipóteses com cálculo de custo esperado, e não como chat ou modelo de linguagem.

#### Resultado da pesquisa sobre ripple e filtros multirressonantes (11/12/2026)
Registro completo em `docs/pesquisa_ripple_resultado_2026-12-11.md`.

- **BOM:**
  - Não foi encontrado trabalho brasileiro que aplique filtro LC multissintonizado ao ripple CC de eletrolisador. Isso sustenta a afirmação "não encontramos na busca", com data e alcance declarados.
  - A planta do Pecém já tem DC choke de saída (dissertação de Edenizio, UFC 2024, parcial). Isso pode ser citado como contexto real da planta, depois de conferido.
  - Há uma lista de referências sobre o efeito do ripple em eletrolisadores (Parache 2022, Buitendach 2021, Puranen 2024), úteis para a introdução.
- **RUIM:**
  - **A cobertura é limitada.** A busca não acessou SciELO, IEEE Xplore nem Scopus. Anais de congresso (CBA, SBSE, COBEP/SPEC) podem ter trabalho que não apareceu. Precisa ser dito na banca.
  - **A maior parte das referências foi lida só por resumo.** Os números (eficiências, frequências, 96,6 e 19,7 µV/h de Parache) precisam ser conferidos no original antes de entrar no texto.
  - **Falso cognato:** Queiroz (IEEE TCAS-I, 2006) fala de "multiple resonance networks", mas não é sobre ripple. Não citar.
  - **A EDP não aparece como operadora no artigo acadêmico de Pecém**, só nas apresentações (não revisadas por pares).
- **ESCRITA:**
  - Na introdução ou no capítulo de ripple: o filtro multissintonizado existe no lado CA e no HVDC; o Brasil resolve o ripple CC por entrelaçamento de conversores. O trabalho não reivindica a técnica.
  - A contribuição do controlador é decidir quando ativar a correção, por cálculo com evidências. Escrever como "não encontramos na busca", com a data.
  - Citar a planta do Pecém com o DC choke, depois de conferido.

#### Aprovação do plano da IA (11/12/2026)
- O Igor aprovou o plano e escolheu execução com subagentes, uma tarefa por vez, com revisão separada. Registrado em `DECISOES.md`.
- Início da execução: a partir da tarefa 1 (registro de evidências).
- **Uso de ferramenta para o registro do TCC:** a execução usa subagentes do Claude Code. Registrar isso em `docs/uso_do_claude_code.md` ao fim de cada tarefa.

#### Tarefa 1 da IA concluída (11/12/2026)
- **BOM:** registro de evidências pronto, com teste, aprovado na revisão de conformidade e de qualidade.
- **RUIM:** o projeto não é git, então a revisão usou comparação de checksums (`manifest-antes-task1.txt` e `manifest-depois-task1.txt`), e não diff de commits. O revisor não rodou a suíte completa; o número 238 vem do relatório do implementador.
- **ESCRITA:** na metodologia, dizer que a IA foi construída em tarefas revisadas por subagentes, e que o histórico de mudanças está em checksums, não em commits.

#### Tarefa 2 da IA implementada (12/12/2026)
- **BOM:** motor de hipóteses com ordem de regras fixa. Falha de sensor e falha do CLP vencem qualquer outra hipótese. Limiares de sombra, queda e desgaste estão em premissas, marcados como exemplo não calibrado.
- **RUIM:** o brief listava 9 testes e falava em 10. O implementador fez 9 e registrou isso. Os limiares (5 min, 30%, 600 W/m², 9 µV/h) são exemplos sem calibração: não podem ir ao texto como valores do sistema.
- **ESCRITA:** na seção do motor de hipóteses, dizer que os limiares são exemplos e que a calibração depende de dados ou de decisão do Igor.

#### Tarefas 3 e 4 da IA concluídas (12/12/2026)
- **BOM:** a escolha da ação é por custo esperado, com as viáveis filtradas por cargas_max. A curva de aprendizado reusa o RLS existente e começa na literatura (6 µV/h), com a verdadeira (9 µV/h) escondida da IA.
- **RUIM:** `PENALIDADE_RISCO_R` ficou sem uso (constante reservada). Revisar ao fim do plano. A curva usa os mesmos valores de exemplo de `desgaste_aprende.py` (9 µV/h e ruído de 2e-4 V).
- **ESCRITA:** na seção de aprendizado, dizer que o estimador é regressão recursiva, que a taxa verdadeira só existe na simulação, e que a curva é de exemplo com ruído de medição.

#### Tarefa 5 da IA: cenários da banca na API (12/12/2026)
- **BOM:** a API lista os cinco cenários e devolve linha do tempo e resumo tirados dos CSV de `dados_demo/`. O resumo é recalculado do CSV, e um teste confere a soma de H₂ com leitura independente.
- **RUIM:** a sombra passageira aparece como indisponível. A malha é horária e a sombra dura minutos. Para mostrá-la na banca, falta simulação de 1 minuto (decisão do Igor). O implementador escreveu teste e código juntos, sem ver a falha inicial: registrado como desvio de processo. A contagem de horas com decisão exclui "sem decisão (API ou CLP fora)", por ruling do dia.
- **ESCRITA:** na seção da interface da banca, dizer que a sombra passageira é mostrada como indisponível, com o motivo (malha horária), até a simulação de 1 minuto existir.

#### Tarefa 6 da IA: interface da banca (12/12/2026)
- **BOM:** a página tem linha do tempo, diagrama de canais, botões de cenário, curva de aprendizado e painel de resultado. Os números vêm da API, e a página mostra "sem dados" quando a API cai.
- **RUIM:** a interface não foi vista num navegador. Só a sintaxe do JavaScript e a resposta dos endpoints foram conferidas. A página só funciona pela porta 8090 (`painel/abrir_painel.bat`), por causa do CORS. O logo `logo.svg` foi mantido no `index.html`, e a versão nova (`logo-ia.svg`) só vale para a página da IA.
- **ESCRITA:** na descrição da interface, dizer que a sombra passageira aparece desabilitada com o motivo, e que a página exige a API no ar.

#### Fechamento da execução da IA de controle (12/12/2026)
- **Estado:** seis tarefas implementadas e revisadas (registro de evidências, motor de hipóteses, escolha por cálculo, curva de aprendizado, cenários na API, interface da banca). Suíte completa: 268 testes passando, com a malha no ar.
- **BOM:** cada tarefa teve teste antes da implementação (exceto a Tarefa 5, registrada como desvio), e duas revisões independentes por tarefa. Três revisões reprovaram e foram corrigidas antes de fechar.
- **RUIM:** (1) a interface não foi vista num navegador: a verificação visual é sua. (2) A sombra passageira não tem dado: falta simulação de 1 minuto. (3) `PENALIDADE_RISCO_R` ficou sem uso. (4) Um teste de integração (`test_y_medicoes.py`) tinha corrida; corrigido com espera de até 8 s, sem mudar a tolerância. (5) O projeto não é git: o histórico de mudanças são os checksums em `docs/superpowers/sdd-ia-controle/`.
- **ESCRITA:** na metodologia, descrever o processo: subagentes por tarefa, revisão de conformidade e de qualidade, e os desvios registrados. Declarar que a IA foi construída com o Claude Code. Na seção de interface, dizer que a sombra passageira aparece como indisponível até a simulação de 1 minuto existir.

#### Repositório e interface (12/12/2026)
- **Interface:** `painel/abrir_painel.bat` agora abre `ia.html` (antes abria `index.html`, que não tinha link para a IA). Verificado: `ia.html` responde 200 no servidor da porta 8090, e a API responde `/oi` e `/cenarios`.
- **CLAUDE.md:** seção "Modo autônomo" acrescentada no fim (texto exato da mensagem do Igor). Cópia anterior em `dados/CLAUDE_antes_do_modo_autonomo.md`.
- **Git:** repositório local criado com `.gitignore` (caches, logs e pids de execução ficam fora). Primeiro commit local: 431 arquivos, `5548a9f`, com o nome e o e-mail já configurados no Git do Igor. O aviso de fim de linha (CRLF) é normal no Windows.
- **Pendente:** login no GitHub (`gh auth login`, feito pelo Igor) e criação do repositório privado com o envio do código.
- **Interface (12/12, segunda correção):** a tela do Igor mostrou "conexão recusada" em localhost:8090/ia.html. O `.bat` abria o navegador antes de o servidor começar a escutar. Corrigido: o servidor sobe primeiro (em janela própria), espera 2 segundos e então abre `ia.html`. Testado como clique duplo: a página respondeu 200.
- **Git (12/12):** o comando de login foi digitado no PowerShell com sintaxe do Git Bash (`"/c/Program Files/..."`), que não funciona nele. Forma correta no PowerShell: `& "C:\Program Files\GitHub CLI\gh.exe" auth login`.
- **GitHub (12/12):** repositório privado `tcc-eletrolisador` criado na conta `igorkauanascimentos-ui` e código enviado (branch `main`, commit `5548a9f`). Autorizado pelo Igor. Ainda não há commits de ajustes posteriores.

#### Painel de operação (12/12/2026)
- **BOM:** a tela de operação foi separada da página da banca, como o Igor pediu. Os dados vêm só dos endpoints existentes.
- **RUIM:** várias informações pedidas não existem no projeto (chama, preço, tensão de referência, watchdog, limite de desgaste). Aparecem como "sem dado". O registro de análise só mostra a última decisão, porque a trilha completa não está ligada à API.
- **ESCRITA:** na descrição da interface de operação, dizer quais sinais são medidos e quais não existem no projeto; não citar detector de chama nem preço como sensores.
- **Painel de operação, revisão (12/12):** conferido: sem termos de cenário, banca ou aprendizado; sem travessão; `ia.html` e API sem alteração. O "% do limite" vem de `fracao_vida_usada`, campo real do servidor. Pendência: o "CLP aplicou" depende de guardar as cargas aplicadas em `/ultima_decisao` (mudança de API). Não houve captura de tela.

## 12/12/2026 (tarde): módulo de adaptação e painel de operação

- **BOM:** perda de produção por hora (Faraday na corrente aplicada menos vazão medida); investigação com hipóteses, regras de classificação e log; perfil de instalação em `perfis/pecem.json`; seção "Adaptação" no painel; 7 testes novos; suíte com a malha no ar: 280 passaram.
- **RUIM:** a malha não tem perda de produção, então a investigação não gera alerta na simulação normal. Os limites de classificação são exemplos não calibrados. Nenhuma faixa de sensor sem fonte foi inventada (aparecem como "a confirmar").
- **ESCRITA (para o TCC, só quando o Igor pedir):** descrever a perda como diferença entre produção teórica e medida; citar as fontes de `docs/fontes_adaptacao.md` com a data de acesso; dizer que a investigação é de regras fixas, sem IA de busca ao vivo; dizer que o controlador ainda não usa o perfil.

## 12/12/2026 (noite): itens A e B pedidos pelo Igor

- **BOM:** correção de ripple por ramos multirressonantes com histerese e sinal ao CLP (só na simulação); diagnóstico que escolhe o tipo de decisão e aprende o fator de produção com as saídas; 292 testes passando com a malha no ar.
- **RUIM:** o efeito físico do ramo não está modelado, então o ganho da correção ainda não aparece nos números. O diagnóstico só recomenda; não há integração ao controle. Limites são exemplos.
- **ESCRITA (só quando o Igor pedir):** o ramo de correção é uma contribuição de decisão (quando ativar), não da técnica multirressonante, que já tem literatura brasileira. O diagnóstico é explicado como recomendação, não como controle autônomo.

## 13/12/2026: A e B concluídos

- **BOM:** ramos de correção com efeito físico, máscara ao CLP (HR16 e eco em IR16) e teste ao vivo; diagnóstico que limita a carga quando recomenda parar ou reduzir; 298 testes passando com a malha no ar.
- **RUIM:** eu tinha deixado A e B pela metade e marquei partes como pendentes sem concluir. Os valores dos ramos e dos limiares são exemplos. O firmware do ESP32 ainda não tem o cálculo dos ramos.
- **ESCRITA (só quando o Igor pedir):** ver `docs/para_agente_de_escrita_2026-12-13.md`.
