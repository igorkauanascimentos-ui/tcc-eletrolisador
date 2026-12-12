# Correções do texto do TCC (para revisar e passar para o Word)

> Texto corrigido das seções que mudaram: escala da planta de Pecém, 9 características, 3 classificadores, o novo foco nos atuadores e as demais correções acumuladas durante o brainstorm. O arquivo `docs/tcc_projeto.md` **não foi alterado**. Cada bloco diz a seção, o que muda e o texto novo.
>
> **Antes de adotar o novo foco (itens 1 a 5), é preciso conversar com a orientadora**, porque ele pode mudar o título e o objetivo geral. Os itens 6 em diante valem em qualquer caso. Todos os números do texto novo são **estimativas** ou **resultados da simulação**, e estão marcados como tal; eles devem ser conferidos de novo quando os itens de `docs/pesquisa_pendente.md` forem resolvidos.

## Parte A. Novo foco (depende da orientadora)

### 1. Título (proposta)

Hoje o título está em branco (`[TÍTULO DO TRABALHO]`). Proposta, para discutir:

> Módulo de classificação e proteção contra ripple de corrente em eletrolisadores PEM: avaliação por simulação de atuadores passivos

### 2. Seção 3.1: Objetivo geral

**Muda:** o texto atual trata de um banco de supercapacitores. O novo trata de um módulo que classifica e decide, com atuadores que podem ser trocados.

> Desenvolver e avaliar, por meio de simulação computacional, um módulo controlador autônomo capaz de identificar padrões prejudiciais de oscilação elétrica (ripple, a oscilação da corrente em torno do valor médio) em eletrolisadores PEM e de acionar seletivamente um atuador passivo de mitigação, comparando diferentes atuadores quanto à redução do ripple, às perdas, ao custo, ao volume e ao efeito estimado sobre a vida útil do eletrolisador.

### 3. Seção 3.2: Objetivos específicos

**Muda:** o item d cita só o banco de supercapacitores; o item e ganha a comparação entre atuadores; o item c continua pendente.

> a) Levantar, com base na literatura técnica e científica, os principais mecanismos de degradação do eletrolisador PEM associados a variações elétricas de curto prazo;
>
> b) Desenvolver e avaliar um algoritmo capaz de classificar os tipos de oscilação presentes na corrente do eletrolisador, distinguindo padrões prejudiciais de padrões toleráveis, e medir sua vantagem sobre uma regra simples por limiar em condições difíceis (faixa de potência não vista, sensor com ruído e sinal misto);
>
> c) Definir a lógica de gestão do estado operacional do sistema, alternando entre operação plena, modo de corrente mínima e desligamento (objetivo pendente de confirmação com a orientadora; na simulação, o modo de corrente mínima é opcional);
>
> d) Simular, em ambiente computacional, a corrente do eletrolisador ao longo de um dia de operação e a atuação do módulo controlador com diferentes atuadores (banco de supercapacitores, banco de capacitores de filme e indutor em série), nos modos de ligação permanente e seletiva, comparando a corrente antes e depois da intervenção;
>
> e) Relacionar os resultados obtidos nas simulações com dados de degradação já publicados na literatura, evidenciando, em faixas e com análise de sensibilidade, o impacto esperado sobre a vida útil do eletrolisador.

### 4. Seção 4: Justificativa (segundo parágrafo)

**Muda:** o segundo parágrafo descreve o banco de supercapacitores como a solução. O novo descreve o módulo de decisão e a comparação de atuadores.

> Sistemas genéricos de suavização de corrente já existem na literatura e no mercado, mas costumam agir de forma indiscriminada. A proposta deste trabalho é diferente: um módulo controlador autônomo, inserido entre componentes já existentes de uma planta de eletrólise sem alterar sua infraestrutura física, que utiliza inteligência artificial para identificar o tipo de oscilação presente na corrente e aciona um atuador apenas quando o padrão detectado é reconhecidamente prejudicial ao eletrolisador. Como o atuador pode ser de tipos diferentes, o trabalho compara alternativas e avalia em que condições a ligação seletiva compensa em relação à ligação permanente. Não foi identificado, até o momento, equivalente brasileiro atuando nesse nicho específico de proteção seletiva por classificação de forma de onda [registrar aqui as bases, os termos e a data da busca].

### 5. Seção 5.5: A ideia do projeto e as perguntas que a simulação vai responder

**Muda:** a seção 5.5.1 passa a falar em atuadores no plural; a seção 5.5.2 troca "dois jeitos de usar o supercapacitor" por três atuadores passivos e remete o filtro ativo para trabalhos futuros; a seção 5.5.3 troca as perguntas.

**5.5.1 A proposta em poucas palavras.** A proposta é um módulo colocado entre o conversor de potência e o eletrolisador. Ele observa a corrente, descobre com inteligência artificial se existe um tipo de oscilação prejudicial e, só nesse caso, liga um atuador que diminui a oscilação que chega ao eletrolisador. O objetivo é proteger o equipamento, e não economizar energia. O centro do trabalho é o módulo que classifica e decide. O atuador é uma peça trocável, e o trabalho compara três.

**5.5.2 Os atuadores comparados.** O módulo é ligado a um nó do circuito, entre o conversor e o eletrolisador (o stack, o empilhamento de células). Três atuadores passivos foram comparados:

1. **Banco de supercapacitores em paralelo**, ligado ao nó por uma chave. A corrente de ripple se divide entre o banco, com impedância Zc (a resistência ao fluxo de corrente alternada, que depende da frequência), e o eletrolisador, com impedância Zel. Esse tipo de divisão é um divisor de corrente, e a parte que chega ao eletrolisador é i_el = i_conv · Zc / (Zc + Zel), com Zc = ESR + jωESL + 1/(jωC), onde ESR é a resistência série equivalente, ESL é a indutância parasita (uma indutância pequena e indesejada do componente e das ligações) e C é a capacitância. Em 10 kHz, o termo 1/(jωC) é desprezível, e a impedância do banco é dominada por ESR e ESL.
2. **Banco de capacitores de filme em paralelo**, com a mesma forma de divisão, mas com ESR e ESL menores por unidade de impedância.
3. **Indutor em série com o eletrolisador**, que aumenta a impedância do caminho do eletrolisador. Para ser seletivo, o indutor é desviado por um contator (chave de potência) fora dos eventos nocivos.

O filtro ativo (um conversor bidirecional que gera uma corrente contrária ao ripple) e o atuador híbrido (capacitor de filme para 10 kHz mais supercapacitor atrás de conversor para eventos lentos) ficam como trabalhos futuros.

**5.5.3 Perguntas que ficam em aberto.** A primeira pergunta é a que a banca provavelmente vai fazer: por que não simplesmente usar um filtro maior no próprio conversor, com indutor maior? Para responder, a simulação inclui o indutor em série e o capacitor de filme como comparação. Como o ripple de um conversor do tipo buck varia com 1/(L·f), aumentar o indutor reduz o ripple, e a pergunta é a que custo, tamanho e perda. Se o banco de supercapacitores não trouxer ganho sobre essas alternativas, essa também é uma conclusão válida e será relatada.

> **PRECISA SER SIMULADO:** (1) qual atuador reduz mais o ripple por custo, volume e perda; (2) se a ligação seletiva compensa em relação à ligação permanente, para cada atuador; (3) quanto a vida útil estimada muda em cada caso. Nenhum resultado é afirmado neste texto.

### 6. Seção 6.1: Visão geral e organização da simulação

**Muda:** os cinco blocos passam a incluir o perfil de potência do dia, a cadeia de medição e os atuadores.

> A simulação será dividida em blocos que rodam em sequência, cada um com entrada e saída bem definidas, o que permite testar e corrigir uma parte de cada vez. O primeiro bloco descreve a planta de referência e o ponto de operação ao longo de um dia. O segundo calcula o ripple do conversor em cada ponto e gera trechos de corrente de tipo já conhecido. O terceiro representa a cadeia de medição (sensor de corrente e conversor analógico-digital). O quarto extrai as características e treina e testa os classificadores. O quinto aplica a lógica de decisão e calcula a corrente que chega ao eletrolisador com e sem atuador. O sexto mede a redução do ripple, as perdas, o custo e o volume, e transforma o resultado numa estimativa de vida útil.

## Parte B. Correções que valem em qualquer caso

### 7. Seção 5.4.2: Os números que importam no projeto (exemplo)

**Muda:** o exemplo de 10 células, 24 V e 10 kW é trocado por um exemplo na escala da planta de referência. Também corrige a inconsistência entre 2,4 V (com folga) e 2,5 V (tensão de trabalho de 6.4.3). Todos os valores abaixo são **estimativas**.

> Para ter uma ideia de tamanho, considere um dos módulos da planta de referência, estimado em 37 células de eletrólise em série, com tensão nominal de cerca de 70,3 V. Como o banco de supercapacitores é ligado em paralelo com o eletrolisador, ele trabalha na mesma tensão. Com a tensão de trabalho de 2,5 V por célula do banco (para dar folga sobre os 2,7 V nominais), bastam 37 células em série, que ficam com cerca de 1,9 V cada. Com 4 fileiras (strings) em paralelo de células de 3.000 F, o banco tem 148 células. A capacitância é 4 × 3.000 ÷ 37 ≈ 324 F. A energia guardada é ½ · 324 · 70,3² ≈ 801 kJ, ou cerca de 223 Wh. Se cada célula tem um ESR de 0,29 mΩ (valor de exemplo, a confirmar no componente escolhido), o banco tem 0,29 · 37 ÷ 4 ≈ 2,7 mΩ, e a potência máxima teórica é 70,3² ÷ (4 · 0,00268) ≈ 461 kW. Esses 223 Wh alimentam um módulo de cerca de 281 kW por apenas uns 3 segundos. Por isso o supercapacitor serve para eventos curtos e não substitui a bateria quando a energia falta por muito tempo.

**Acrescentar, no final da seção:**

> Há uma limitação importante: no modo passivo, a tensão do banco é a tensão do eletrolisador. Então o banco não tem reserva de energia para eventos lentos, porque não há como retirar energia dele sem um conversor. O seu papel, nessa configuração, é o de um ramo de baixa impedância para o ripple.

### 8. Seção 5.4.4 e 6.4.2: ESR e frequência

**Muda:** a frase de que o ESR "cresce com a frequência" (atribuída a Santhosh e Cvelbar, 2024) precisa ser conferida no artigo.

> [Conferir no artigo antes de manter] Em 10 kHz, o ESR pode ser diferente do valor em corrente contínua. Na simulação, o caso base usa o mesmo valor e a sensibilidade foi feita com ESR de 1, 2 e 3 vezes o valor em corrente contínua.

**Acrescentar:**

> Em 10 kHz, a impedância de um banco de supercapacitores é dominada por ESR e ESL, e não pela capacitância. Por isso ele não funciona como um filtro LC clássico: é um ramo de derivação resistivo e indutivo. A capacitância grande só importa em frequências bem menores.

### 9. Seção 5.4.4: Cálculos de constante de tempo

> A constante de tempo ESR × C do banco do exemplo é 0,00268 Ω × 324 F ≈ 0,87 s, que corresponde a uma frequência de corte de cerca de 0,18 Hz no modelo ideal.

### 10. Seção 6.2: Geração dos sinais (classe 4 e amplitude)

**Muda:** a classe 4 passa a ter frequência definida (120 Hz); a amplitude do ripple de 10 kHz deixa de ser sorteada de 2% a 20% e passa a depender do ponto de operação; entra o perfil de potência de um dia.

> **Tabela 2 – Classes de sinal para a geração do conjunto de dados**
>
> | Classe | Descrição | O que é variado | Rótulo de dano |
> |---|---|---|---|
> | 0 | Corrente estável, apenas ruído | Ruído do sensor | Tolerável |
> | 1 | Ripple triangular em 10 kHz, vindo do modelo do conversor | Ponto de operação (potência de 0,2 a 1,0 pu), frequência ±2%, indutor ±10%, fase inicial | Prejudicial quando o ripple passa do limite de dano |
> | 2 | Ripple triangular em 1 kHz | Amplitude (1% a 4% ÷ potência), frequência ±2%, fase | Tolerável (hipótese de trabalho) |
> | 3 | Ripple senoidal em 300 Hz | Mesmo da classe 2 | Tolerável (hipótese de trabalho) |
> | 4 | Misto: triangular de 10 kHz com senoide de 120 Hz | Dois tamanhos e duas fases independentes | Prejudicial quando a parte de 10 kHz passa do limite de dano |
>
> Fonte: elaborado pelo autor, com a forma de onda de maior dano baseada em Parache et al. (2022).

**Substituir o parágrafo sobre variações (6.2.3), a parte sobre a amplitude:**

> Em um conversor do tipo buck, o ripple absoluto da corrente é dado por ΔI = V_saída · (1 − D) ÷ (L · f), onde D é a razão cíclica (a fração do tempo em que a chave fica ligada), L é a indutância e f é a frequência de chaveamento. Esse valor quase não depende da potência, enquanto a corrente média cai quando a potência cai. Logo, o ripple relativo (em relação à média) é maior em baixa potência. Por isso, em vez de sortear episódios, a amplitude do ripple de 10 kHz é calculada pelo ponto de operação, e os eventos prejudiciais aparecem sozinhos nas faixas de potência em que o ripple passa do limite de dano (hipótese de trabalho de 10% pico a pico). Com o perfil simplificado de um dia de céu limpo, isso acontece no começo e no fim do dia. A amplitude das classes de baixa frequência também cresce com 1/potência.

### 11. Seção 6.3.1: Extração de características (nove, não sete)

**Muda:** o texto diz "sete características", mas a sétima é a fração de energia em três faixas, o que dá nove valores.

> Antes de calcular a FFT, a janela passa por um janelamento de Hann, que é uma suavização das bordas do trecho para evitar que a energia do sinal se espalhe pelo espectro. Depois são calculadas **nove características**. Duas medem o tamanho da oscilação: a amplitude relativa do ripple (a diferença entre o ponto mais alto e o mais baixo, dividida pelo valor médio) e o valor RMS da parte alternada. Duas mostram onde está a energia: a frequência dominante e o centroide espectral. Duas descrevem o formato da onda: a razão entre a terceira harmônica e a principal (cerca de 1/9, ou 0,11, para a triangular e perto de zero para a senoide) e o fator de crista (cerca de 1,73 para a triangular e 1,41 para a senoidal). As três últimas são a fração da energia em faixas de frequência: abaixo de 500 Hz, entre 500 Hz e 5 kHz, e acima de 5 kHz.

### 12. Seção 6.3.2: Três classificadores

**Muda:** "pelo menos dois modelos" vira três; entra a validação cruzada agrupada por faixa de potência.

> As características serão padronizadas, isto é, colocadas na mesma escala, porque o SVM é sensível a diferenças de escala. Serão comparados **três classificadores**: o SVM com kernel RBF, a floresta aleatória e uma regra simples por limiar. Os ajustes C e gamma do SVM serão escolhidos por busca em grade com validação cruzada de 3 partes **agrupada por faixa de potência**, isto é, deixando faixas inteiras de fora a cada rodada. Isso importa porque a validação cruzada comum, que sorteia janelas de todas as faixas, pode escolher ajustes que funcionam bem dentro do que foi visto e mal em faixas novas. A floresta aleatória permite ver quais características mais pesam na decisão. A regra por limiar marca como prejudicial o sinal cuja frequência dominante está perto de 10 kHz e cuja amplitude passa de um valor, ajustado no treino para maximizar o F1. A decisão final do módulo, nos dois classificadores de tipo, é "prejudicial" quando o tipo previsto é a classe 1 ou a 4 e o ripple de alta frequência estimado passa do limite de dano.

### 13. Seção 6.3.3: Avaliação e cadeia de medição

**Muda:** a avaliação passa a destacar a vantagem sobre a regra simples nas condições difíceis, e entra a cadeia de medição.

> Como o rótulo de dano é definido por regra, o acerto absoluto é um resultado secundário. O resultado principal é a **vantagem do classificador sobre a regra simples** nas condições difíceis: faixa de potência não vista no treino, sensor com ruído e sinal misto. Serão calculadas a matriz de confusão, a acurácia, a precisão, a revocação (destacada para a classe prejudicial) e o F1.
>
> **Cadeia de medição.** Antes do classificador, o sinal passa por um modelo do sensor de corrente (banda finita, ruído e erro de ganho) e do conversor analógico-digital (resolução em bits e taxa de amostragem). Cada efeito é variado isoladamente, sobre o mesmo conjunto de teste, para medir quanto o desempenho cai, o que também indica o hardware necessário caso o projeto saia do papel. O sensor é suposto na saída do conversor, antes do nó do atuador, para que a amplitude medida não mude quando o atuador liga.

### 14. Seção 6.4.1: Lógica de decisão

**Muda:** entra a histerese de limiar; o valor de N, M e dos limites deixa de ser "a definir".

> A lógica terá persistência (exigir N janelas seguidas com o mesmo resultado antes de mudar de situação) e histerese de limiar (limites diferentes para ligar e para desligar, como num termostato). O módulo começa em monitoramento, com o atuador desconectado. Se detectar N = 3 janelas seguidas com padrão prejudicial e ripple estimado acima de 10%, passa para o estado ativo, em que o atuador é conectado. Para voltar ao monitoramento, exige M = 10 janelas seguidas com ripple estimado abaixo de 8% ou sem padrão prejudicial. Esses valores são de projeto e não foram otimizados. O modo de proteção (reduzir a corrente do eletrolisador, sujeito à confirmação do objetivo específico c) é opcional: na simulação apenas se registra o evento crítico.

### 15. Seção 6.4.2: Modelo elétrico

**Muda:** a fonte de corrente ideal passa a ser um caso limite; o modelo principal é uma tensão chaveada atrás do indutor do buck, resolvida em frequência, com verificação no tempo.

> O circuito será modelado com uma fonte de tensão chaveada (onda quadrada de 0 a V_in, com razão cíclica D) atrás do indutor do conversor. No nó de ligação ficam, em paralelo, o ramo do atuador e o ramo do eletrolisador (a HFR do stack, a resistência de alta frequência, em série com a indutância e a resistência do cabo). Como o circuito é linear, o efeito de um ripple que se repete pode ser calculado no domínio da frequência: a onda da chave é decomposta em harmônicas (a harmônica n tem amplitude 2·V_in·sen(n·π·D) ÷ (n·π)), cada uma é multiplicada pela função de transferência do circuito, e o resultado volta ao tempo pela transformada inversa. Esse modelo se reduz à fonte de corrente ideal quando o indutor do conversor é muito grande. A verificação é feita resolvendo as mesmas equações no tempo, sem impedâncias complexas, e comparando as harmônicas. Para atuadores em derivação, a fração do ripple que chega ao eletrolisador é Zc · (Z_L + Zel) ÷ (Z_L · Zc + Z_L · Zel + Zc · Zel), onde Z_L é a impedância do indutor do conversor. Os parâmetros virão de fichas técnicas de componentes comerciais, e os valores de ESR, ESL e das indutâncias do cabo e do conversor serão variados numa faixa.

### 16. Seção 6.4.3: Dimensionamento e medidas de desempenho

**Muda:** o dimensionamento para barramento de 24 V (10 células) é trocado pelo dimensionamento para a tensão do stack; entram a pré-carga e a corrente de surto.

> O banco será dimensionado a partir da tensão do eletrolisador, porque ele fica em paralelo com o stack. O número de células em série é igual ao número de células do stack (cada célula do banco fica com cerca de 1,9 V, dentro dos 2,5 V de trabalho), e o número de fileiras em paralelo é o que define a capacitância e o ESR do banco. Se o banco fosse conectado descarregado, a corrente de surto seria da ordem de 14 kA para um módulo estimado de 4 kA, com cerca de 801 kJ dissipados na conexão. Por isso o banco fica em espera pré-carregado, com diferença de tensão tolerada de 0,5 V em relação ao stack. Nessa condição, a corrente na manobra cai para cerca de 99 A, e a energia para cerca de 41 J. A espera tem uma perda contínua pequena, da ordem de 0,8 W por módulo (fuga e balanceamento, valores estimados). Em cada cenário serão medidos o ripple pico a pico no eletrolisador, a atenuação, a perda, o custo, o volume, o tempo ligado sem necessidade e o número de manobras por dia.

### 17. Seção 6.5.3: Exemplo numérico e Tabela 3

**Muda:** o exemplo de 10 kW e R$ 500 mil é trocado pela escala de 1,25 MW. Os valores de CAPEX e L0 são estimativas sem fonte. As horas por ano vêm do perfil simplificado (4.045 h). Também corrige o "43.150 h": com ρ = 96,6 ÷ 19,7 = 4,904 sem arredondar, a vida com f_h de 10% é de cerca de 43.150 h.

> Para mostrar como o cálculo funciona, vamos usar a planta de referência de 1,25 MW, com CAPEX (custo de capital) de R$ 9.625.000,00, L0 = 60.000 h, funcionamento de 4.045 h por ano e ρ = 4,904. **Esses valores são só um exemplo** (estimativas sem fonte). Sem ripple nenhum (d = 1), o custo de capital é 9.625.000 ÷ 60.000, cerca de R$ 160,42 por hora, e a vida dura cerca de 14,8 anos. Se o equipamento ficar exposto a ripple nocivo durante 10% do tempo e não houver módulo, d = 1 + 0,1 · 3,904, ou cerca de 1,39. A vida cai para cerca de 43.150 h (10,7 anos) e o custo sobe para R$ 223,04 por hora.
>
> **Tabela 3 – Exemplo de vida útil e custo de capital sem módulo, para diferentes frações de tempo com ripple nocivo**
>
> | Fração do tempo com ripple nocivo (f_h) | Taxa de desgaste (d) | Vida útil (anos) | Custo de capital (R$/h) |
> |---|---|---|---|
> | 0% (referência) | 1,00 | 14,8 | 160,42 |
> | 10% | 1,39 | 10,7 | 223,04 |
> | 50% | 2,95 | 5,0 | 473,51 |
> | 100% | 4,90 | 3,0 | 786,61 |
>
> Fonte: elaborado pelo autor. Valores ilustrativos, calculados com CAPEX de R$ 9.625.000,00 (estimativa de US$ 1.400 por kW e câmbio de 5,5), L0 de 60.000 h, 4.045 h de operação por ano (do perfil simplificado do dia) e ρ = 4,904 (a partir de Parache et al., 2022).

**Acrescentar, em 6.5.2:**

> A fórmula é generalizada para d = 1 + f_h · (ρ − 1) · (1 − r)^k, onde k = 1 supõe que o desgaste é proporcional ao ripple que sobra, k = 0,5 supõe que cresce com a raiz do ripple e k = 2 supõe que cresce com o quadrado. Os três casos serão calculados como análise de sensibilidade.

### 18. Seção 6.6: Limitações assumidas

**Acrescentar:**

> A planta de referência é parcialmente estimada: número de células, tensão do stack, HFR, indutor do conversor e perfil de potência não são públicos. O ripple do conversor depende do ponto de operação, e o limite de dano é uma hipótese de trabalho. O modelo do circuito é linear e não considera temperatura nem o estado de carga do supercapacitor. Os custos, volumes e perdas dos componentes são estimativas de ordem de grandeza. Na simulação do dia, os erros de classificação são sorteados de forma independente entre janelas, o que pode superestimar a eficácia da persistência. O filtro ativo, o atuador híbrido, o modo de corrente mínima e os sinais reais ficam como trabalhos futuros.

### 19. Seção 2: Problema e outros ajustes de citação

- **Seção 2, "entre 60% e 80%"**: acrescentar a citação (IRENA, 2020 ou Carmo et al., 2013), depois de conferir o número.
- **Seção 5.3.3 (HFR)**: conferir a unidade da HFR de Parache et al. (2022). O texto usa "10,8 µΩ por hora contra 5 µΩ por hora"; confirmar se a unidade é essa ou se é mΩ·cm² por hora.
- **Seção 5.1.3 ou 6.1**: acrescentar os dados da planta de referência, com a citação da EDP: eletrolisador PEM de 1,25 MW, modular, 22,3 kg de H2 por hora, 250 Nm³ por hora, pureza de 99,999%, saída a 40 barg e usina solar dedicada de 3 MWp. A planta da Petrobras em Alto do Rodrigues continua só como contexto.
- **Singh (2020)**: dizer no texto que é um preprint (arXiv), não revisado por pares.
- **Seção 6.3 (contagem de classes)**: o total de 10.000 janelas continua correto, 2.000 por classe.

### 20. Referências a acrescentar ou trocar

- **Acrescentar (EDP, apresentação):** o arquivo está em https://gesel.ie.ufrj.br/wp-content/uploads/2023/09/cayo_edp.pdf. Formato sugerido: EDP. **[título da apresentação a conferir no arquivo]**. Rio de Janeiro: GESEL/UFRJ, 2023. Disponível em: <https://gesel.ie.ufrj.br/wp-content/uploads/2023/09/cayo_edp.pdf>. Acesso em: [data]. O título e o autor reais precisam ser confirmados abrindo o PDF.
- **Trocar (Unigel):** a referência atual aponta para um portal regional (coficpolo.com.br). Trocar por comunicado ou fonte primária da empresa.
- **Conferir:** o texto oficial da Lei nº 14.948/2024 (limite de 7 kg de CO2 equivalente por kg de H2).
- **Acrescentar quando forem usadas:** fichas técnicas de supercapacitores, capacitores de filme e indutores de potência (seção 7.3), e o simulador de circuitos se a conferência em ngspice ou LTspice for feita.

### 21. Seção 7.3: Recursos de informação

> **Acrescentar:** fichas técnicas de supercapacitores, de capacitores de filme de potência e de indutores de potência de corrente alta; dados públicos da planta de referência (EDP); e, se for feita, a conferência de um caso em um simulador de circuitos gratuito (ngspice ou LTspice). **Retirar** a menção a notebooks Jupyter como lugar do código, se o código ficar em arquivos Python (`simulacao/`), como está.

## Parte C. Resumo do que foi decidido sobre números do texto

| Número do texto atual | Situação | Ação |
|---|---|---|
| 10 kW, 24 V, 10 células (5.4.2, 6.4.3) | Substituído | Escala de 1,25 MW, 37 células, cerca de 70,3 V (estimativas) |
| R$ 500.000, L0 = 60.000 h, 4.000 h por ano (6.5.3) | Substituído | R$ 9.625.000 (estimativa), 60.000 h (estimativa), 4.045 h (do perfil) |
| "43.150 h" (6.5.3) | Confirmado | Cerca de 43.150 h com ρ = 4,904 |
| 2,4 V por célula "com folga" (5.4.2) | Inconsistente | Padronizado em 2,5 V de trabalho |
| "sete características" (6.3.1) | Corrigido | Nove |
| "pelo menos dois modelos" (6.3.2) | Corrigido | Três |
| Classe 4 "baixa frequência" (Tabela 2) | Corrigido | 120 Hz |
| Amplitude de 2% a 20% sorteada (6.2.3) | Substituído | Calculada pelo ponto de operação |
| 60% a 80% (seção 2) | Sem fonte | Citar e conferir |
| ESR cresce com a frequência (5.4.4, 6.4.2) | A conferir | Verificar em Santhosh e Cvelbar (2024) |
| Unidade da HFR (5.3.3) | A conferir | Igor vai conferir no artigo de Parache et al. (2022) |

## Parte D. Novo foco de 22/11/2026: filtro de filme, módulo com dois sensores e aplicativo

> **Esta parte substitui os itens 1, 2 e 3 da Parte A, se a orientadora aprovar.** Depois de ver os resultados, o foco passou a ser um filtro de capacitor de filme ligado o tempo todo mais um módulo com microcontrolador que vigia o ripple, estima a saúde do filtro com dois sensores, avisa a manutenção e decide o que fazer no sol fraco. O supercapacitor virou uma das opções comparadas. O detector principal é o algoritmo de Goertzel, e a IA (SVM e floresta) ficou como comparação. Dois resultados precisam ser conversados com a orientadora **antes** de adotar o texto: (a) o detector clássico não perdeu para a IA em nenhuma condição testada (Resultados 7.11), o que pode mudar o título e o objetivo geral; (b) nas estimativas, esperar nas horas de sol fraco captura quase todo o benefício do filtro (Resultados 7.14).

### 22. Título (proposta revisada)

> Filtro de capacitor de filme e módulo de monitoramento para proteção de eletrolisadores PEM contra ripple de corrente: projeto e avaliação por simulação

### 23. Seção 3.1: Objetivo geral (revisado)

> Projetar e avaliar, por meio de simulação computacional, um filtro de capacitor de filme e um módulo de monitoramento microcontrolado capazes de reduzir o ripple (a oscilação da corrente em torno do valor médio) de 10 kHz que chega ao eletrolisador PEM, de detectar o envelhecimento do filtro, de avisar a manutenção à distância e de decidir a operação do eletrolisador nos períodos de baixa irradiância, estimando o efeito sobre a vida útil e o prejuízo evitado em uma planta de 1,25 MW.

### 24. Seção 3.2: Objetivos específicos (revisados, com o aplicativo)

> a) Levantar, com base na literatura, os mecanismos de degradação do eletrolisador PEM associados a variações elétricas de curto prazo e a meta de ripple para eletrolisadores;
>
> b) Dimensionar e comparar, por simulação, atuadores passivos (capacitor de filme, banco de supercapacitores e indutor em série) quanto à redução do ripple, às perdas, ao custo e ao volume;
>
> c) Desenvolver um detector de ripple nocivo baseado no algoritmo de Goertzel e compará-lo com classificadores de inteligência artificial (SVM e floresta aleatória) e com uma regra simples por limiar, em condições difíceis (faixa de potência não vista e ruído do sensor);
>
> d) Estimar a capacitância remanescente do filtro a partir de dois sensores de corrente, antes e depois do filtro, e simular o envelhecimento do filtro, definindo limites de aviso e de troca;
>
> e) Definir a lógica de gestão do estado operacional do eletrolisador no sol fraco (manter, modo de corrente mínima ou espera) e comparar as políticas em hidrogênio perdido, vida útil ganha e custo;
>
> f) Estimar o prejuízo evitado por ano em uma planta de referência (piloto da EDP em Pecém, 1,25 MW), com estimativas marcadas e análise de sensibilidade;
>
> g) Projetar, sem construir, o módulo de monitoramento (lista de materiais, esquema, firmware) e um aplicativo web que apresenta a saúde do filtro, os alertas e o prejuízo evitado, comunicando-se com o módulo por MQTT, e verificar por simulação que o firmware decide igual à lógica simulada.

**Observação:** o item c do texto original ("modo de corrente mínima") passa a ser o item e acima, e deixa de ser opcional. Isso depende da orientadora.

### 25. Novo capítulo: Projeto do sistema (resumo do texto)

O texto completo, com diagrama, tabelas de ligações, listas de materiais e firmware, está em `docs/projeto_sistema.md`. Para o Word, usar a ordem:

1. A ideia em poucas linhas e por que o filtro de filme (não o supercapacitor).
2. Diagrama de blocos (Mermaid no arquivo; redesenhar no Word ou em uma ferramenta de desenho).
3. Esquema elétrico e ligações do módulo.
4. Lista de materiais do módulo, com a ressalva de que os preços são estimativas sem cotação.
5. Lista de materiais do filtro na escala da planta.
6. Firmware do ESP32 e a prova de equivalência com a simulação.
7. Comunicação do ESP32 ao aplicativo (MQTT recomendado, JSON) e aplicativo web (cinco telas).
8. Critério de fim de vida do capacitor de filme.
9. Por que o sistema não foi construído e como montar em escala reduzida.

Parágrafo sugerido para abrir o capítulo:

> Este capítulo descreve o sistema que seria construído: um filtro de capacitor de filme, ligado o tempo todo, e um módulo de monitoramento com microcontrolador ESP32. O módulo mede a corrente antes e depois do filtro com dois sensores, calcula a energia do ripple de 10 kHz pelo algoritmo de Goertzel e, a partir da razão entre as duas medidas, estima a capacitância que restou ao filtro. Quando a capacitância cai abaixo dos limites de aviso e de troca, o módulo avisa a manutenção por rede sem fio. Quando, mesmo com o filtro, o ripple relativo passa do limite de dano nos períodos de baixa irradiância, o módulo pede ao controle da planta que o eletrolisador entre em modo de corrente mínima ou em espera. O sistema não foi construído, pelos motivos expostos na seção 9. Todos os preços são estimativas, e os resultados de desempenho vêm da simulação.

### 26. Seção 5.x (revisão bibliográfica): meta de ripple e conversores

Acrescentar:

> Chen et al. (2022) revisam as topologias de conversores de eletrônica de potência para a produção de hidrogênio em grande escala, entre elas os conversores intercalados, que reduzem o ripple pela defasagem entre fases, e discutem a meta de ripple de corrente abaixo de 5% para eletrolisadores. Na simulação deste trabalho, o filtro de filme novo mantém o ripple pico a pico no stack entre 0,6% e 2,1% da corrente média, abaixo dessa meta.

**Conferir antes de citar:** a página e o trecho exatos da meta de 5% (ver `docs/pesquisa_pendente.md`, item 57).

### 27. Seção 6 (metodologia): detector, filtro, envelhecimento, decisão e prejuízo

Resumo do que escrever (os números estão em `docs/resultados_rascunho.md`, 7.11 a 7.17):

- **Detector (6.3):** Goertzel em banco de 25 frequências em torno de 10 kHz (± 2%), média de 4 janelas, limiar de 10% pico a pico (hipótese de trabalho) com histerese (liga em 10%, desliga em 8%) e persistência (N = 3, M = 10). Compara com SVM, floresta e regra por limiar nas mesmas janelas.
- **Dois sensores (6.4):** a razão entre as amplitudes de 10 kHz depois e antes do filtro é |Zc ÷ (Zc + Zs)|. A tabela dessa razão em função da capacitância é invertida para estimar a capacitância remanescente. A calibração na instalação cancela o erro fixo de ganho.
- **Envelhecimento (6.5):** perda de capacitância = 5% × (idade ÷ T_EOL)^2, com T_EOL de 3, 5 e 10 anos (estimativas). Limites de aviso (97%) e de troca (95%) como estimativas, com o critério de 5% de perda de capacitância como fim de vida.
- **Decisão no sol fraco (6.6):** três políticas (manter, modo mínimo, espera) comparadas em hidrogênio perdido por dia, vida do eletrolisador e custo por ano.
- **Prejuízo evitado (6.7):** capital do eletrolisador que deixa de ser gasto, menos a energia perdida, o módulo e o filtro (com trocas), tudo com estimativas marcadas e expoente de dano k variando de 0,5 a 2.

### 28. Seção 6.x e Apêndice: uso de assistência de IA

Texto para a metodologia e para um apêndice está em `docs/uso_do_claude_code.md` (o que foi decidido pelo autor, o que a IA sugeriu e o que foi corrigido no caminho). O autor deve revisar e confirmar cada item.

### 29. Referências a acrescentar

> CHEN, Y.; CHOU, S.-F.; BLAABJERG, F.; DAVARI, P. Overview of power electronic converter topologies enabling large-scale hydrogen production via water electrolysis. **Applied Sciences**, v. 12, n. 4, art. 1906, 2022. DOI: 10.3390/app12041906.
>
> WANG, H.; BLAABJERG, F. Reliability of capacitors for DC-link applications in power electronic converters: an overview. **IEEE Transactions on Industry Applications**, v. 50, n. 5, 2014. (Conferir volume, páginas e o trecho sobre o critério de fim de vida de capacitores de filme antes de citar.)
>
> ESREL SRA-E 2025. Artigo P7728, sobre ensaio acelerado e falha de capacitores de filme metalizado definida por 5% de perda de capacitância. (Conferir autores e título completos.)

### 30. Limitações a acrescentar na Seção 6.6

> O envelhecimento do capacitor de filme, o limite de dano de 10%, o modo de corrente mínima, o preço do hidrogênio e todos os custos são estimativas sem fonte. O firmware foi verificado contra a lógica em Python por compilação no computador, mas não foi testado em um ESP32, e o aplicativo foi conferido apenas em tela de computador. O detector de Goertzel mede a mesma grandeza usada para rotular o dano, o que lhe dá vantagem estrutural na comparação com a IA.
