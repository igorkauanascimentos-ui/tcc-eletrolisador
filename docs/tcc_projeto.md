> Texto do projeto de pesquisa do TCC (Igor Kauã, IFRN João Câmara), convertido do Word para o Claude Code ler. Versão de 9 de outubro de 2026, escrita até a seção 7 (Recursos). Os trechos marcados "PRECISA SER SIMULADO" são o que a simulação ainda tem que responder.

**INSTITUTO FEDERAL DE EDUCAÇÃO, CIÊNCIA E TECNOLOGIA**

**DO RIO GRANDE DO NORTE**

**CAMPUS JOÃO CÂMARA**

**\[NOME COMPLETO DO ALUNO\]**

**\[TÍTULO DO TRABALHO: SUBTÍTULO SE HOUVER\]**

JOÃO CÂMARA - RN

2026

**\[NOME COMPLETO DO ALUNO\]**

**\[TÍTULO DO TRABALHO: SUBTÍTULO SE HOUVER\]**

> Projeto de pesquisa apresentado ao Curso Técnico Integrado em Eletrotécnica do Instituto Federal de Educação, Ciência e Tecnologia do Rio Grande do Norte, Campus João Câmara, como requisito parcial para o desenvolvimento do Trabalho de Conclusão de Curso (TCC).
>
> Orientadora: \[NOME DA ORIENTADORA\]

JOÃO CÂMARA - RN

2026

**SUMÁRIO**

**1 INTRODUÇÃO**

**2 PROBLEMA**

**3 OBJETIVOS**

> 3.1 Objetivo geral
>
> 3.2 Objetivos específicos

**4 JUSTIFICATIVA**

**5 REFERENCIAL TEÓRICO**

> 5.1 Hidrogênio verde e onde a eletrólise entra
>
> 5.2 Eletrólise da água e o eletrolisador PEM
>
> 5.3 Como o eletrolisador PEM se desgasta
>
> 5.4 Supercapacitores
>
> 5.5 A ideia do projeto e as perguntas que a simulação vai responder
>
> 5.6 Classificação de padrões elétricos com inteligência artificial

**6 METODOLOGIA**

> 6.1 Visão geral e organização da simulação
>
> 6.2 Geração dos sinais de corrente
>
> 6.3 Classificação do padrão de ripple
>
> 6.4 Lógica de controle e modelo do banco de supercapacitores
>
> 6.5 Estimativa do impacto econômico
>
> 6.6 Limitações assumidas

**7 RECURSOS**

**REFERÊNCIAS**

**1 INTRODUÇÃO**

O Brasil, assim como boa parte do mundo, vem buscando formas de gerar e consumir energia sem depender da queima de combustíveis fósseis, como o petróleo, o carvão e o gás natural. Esses combustíveis são responsáveis por grande parte das emissões de carbono lançadas na atmosfera, o que tem intensificado o aquecimento global e suas consequências, como eventos climáticos extremos, secas prolongadas e o derretimento de geleiras. Diante disso, cresce a pressão por fontes de energia renováveis e por combustíveis que não agridam o meio ambiente.

Nesse cenário, surge o hidrogênio verde como uma das alternativas mais promissoras. Diferente dos combustíveis fósseis, ele não libera carbono durante sua queima ou uso, e por isso é considerado um combustível limpo. Ele é produzido por um processo chamado eletrólise, no qual a eletricidade é usada para separar as moléculas de água em hidrogênio e oxigênio. Quando essa eletricidade vem de fontes renováveis, como energia solar ou eólica, o hidrogênio resultante é chamado de verde, justamente por não gerar nenhuma emissão de carbono em todo o processo. Isso o torna especialmente interessante para setores em que trocar diretamente o combustível fóssil por eletricidade ainda não é viável, como o transporte de longa distância e a indústria pesada.

No Brasil, esse interesse já se traduz em projetos concretos. A EDP, em parceria com a fornecedora de eletrolisadores Hytron, produziu a primeira molécula de hidrogênio verde em escala industrial do país na planta piloto do Porto de Pecém, no Ceará (EDP, 2022). A Petrobras avança na construção de sua primeira planta piloto de hidrogênio renovável em Alto do Rodrigues, no Rio Grande do Norte, próximo à região deste trabalho, com operação prevista para 2026 (PETROBRAS, 2024). Já a Unigel, em Camaçari, na Bahia, investe na implantação de uma planta de hidrogênio e amônia verdes em escala industrial (UNIGEL, 2022). Esses exemplos mostram que o tema deixou de ser apenas uma pauta de pesquisa acadêmica e passou a fazer parte da estratégia energética e industrial brasileira.

**2 PROBLEMA**

Apesar desse avanço, o custo ainda é o principal obstáculo para que o hidrogênio verde se torne competitivo em larga escala. Estudando esse problema, percebe-se que a eletricidade consumida no processo de eletrólise responde pela maior parte do custo final do produto, entre 60% e 80%, dependendo do preço da energia e do quanto a planta consegue operar. O eletrolisador, por sua vez, representa uma parcela relevante do investimento inicial, e sua manutenção é cara: qualquer falha ou substituição de componente pode custar valores próximos ao de um equipamento novo.

Ao investigar o que causa esse desgaste, verificou-se que o eletrolisador do tipo PEM (membrana de troca protônica), apesar de ser o mais indicado para acoplamento com fontes renováveis por sua resposta rápida, é também o mais sensível a variações elétricas de curto prazo. Um estudo de resistência de 3.000 horas, conduzido por pesquisadores da Université de Toulouse em parceria com a Air Liquide, testou quatro eletrolisadores PEM equivalentes sob diferentes formas de onda de corrente e mostrou que oscilações rápidas, principalmente no formato triangular em 10 kHz, aceleram a perda de desempenho da célula, com indícios de corrosão da malha de titânio do eletrodo (PARACHE et al., 2022). Esse tipo de degradação é cumulativo e, na maior parte dos casos, irreversível, o que reduz a vida útil do eletrolisador e aumenta a frequência de manutenções corretivas.

Diante disso, o problema que orienta este trabalho pode ser formulado da seguinte forma: como identificar, em tempo real, os padrões de oscilação elétrica prejudiciais ao eletrolisador PEM e mitigar sua exposição a esses padrões, sem alterar a infraestrutura física da planta em que o equipamento está inserido?

**3 OBJETIVOS**

3.1 OBJETIVO GERAL

Desenvolver e avaliar, por meio de simulação computacional, um módulo controlador autônomo capaz de identificar padrões prejudiciais de oscilação elétrica em eletrolisadores PEM e acionar seletivamente um banco de supercapacitores para reduzir a exposição do eletrolisador a esses padrões.

3.2 OBJETIVOS ESPECÍFICOS

> a\) Levantar, com base na literatura técnica e científica, os principais mecanismos de degradação do eletrolisador PEM associados a variações elétricas de curto prazo;
>
> b\) Desenvolver um algoritmo capaz de classificar, em tempo real, os tipos de oscilação presentes na corrente do eletrolisador, distinguindo padrões prejudiciais de padrões toleráveis;
>
> c\) Definir a lógica de gestão do estado operacional do sistema, alternando entre operação plena, modo de corrente mínima e desligamento (objetivo pendente de confirmação com a orientadora);
>
> d\) Simular, em ambiente computacional, a geração de corrente com ripple característico e a atuação do módulo controlador, comparando a corrente do eletrolisador antes e depois da intervenção;
>
> e\) Relacionar os resultados obtidos nas simulações com dados de degradação já publicados na literatura, evidenciando o impacto esperado sobre a vida útil do eletrolisador.

**4 JUSTIFICATIVA**

É importante deixar claro que este trabalho não propõe reduzir o consumo de eletricidade da eletrólise, que é o que domina os 60% a 80% do custo mencionados na seção anterior. A contribuição proposta aqui atua sobre a outra ponta do problema: a proteção do equipamento mais caro da planta contra um mecanismo de degradação específico e já documentado na literatura. Ao reduzir a exposição do eletrolisador a esse tipo de oscilação, é possível estender sua vida útil e reduzir os custos de manutenção, o que impacta o custo do hidrogênio de forma indireta, pela via do investimento amortizado ao longo do tempo, e não pela redução da energia gasta.

Sistemas genéricos de suavização de corrente já existem na literatura e no mercado, mas costumam agir de forma indiscriminada, entregando energia armazenada mesmo quando isso não é necessário. A proposta deste trabalho é diferente: um módulo controlador autônomo, inserido entre componentes já existentes de uma planta de eletrólise sem alterar sua infraestrutura física, que utiliza inteligência artificial para identificar o tipo de oscilação presente na corrente e aciona um banco de supercapacitores apenas quando o padrão detectado é reconhecidamente prejudicial ao eletrolisador. Não foi identificado, até o momento, equivalente brasileiro atuando nesse nicho específico de proteção seletiva por classificação de forma de onda.

**5 REFERENCIAL TEÓRICO**

Este capítulo foi organizado para ser lido do começo ao fim, como uma história. Primeiro vemos o que é o hidrogênio verde e onde a eletrólise entra no processo. Depois abrimos o eletrolisador PEM para entender como ele funciona por dentro e por que ele se desgasta. Em seguida conhecemos os supercapacitores e a ideia do projeto, e no fim falamos da inteligência artificial que vai decidir quando agir.

5.1 HIDROGÊNIO VERDE E ONDE A ELETRÓLISE ENTRA

**5.1.1 O que a lei brasileira chama de hidrogênio verde**

O hidrogênio ganha uma cor de acordo com a forma como é produzido. O cinza vem do gás natural. O azul é o cinza com captura do carbono que foi emitido. O verde vem da eletrólise da água usando eletricidade de fonte renovável. No Brasil, essa divisão virou lei. O marco legal do hidrogênio de baixa emissão de carbono define o hidrogênio verde como aquele produzido por eletrólise da água a partir de fontes renováveis e fixa um limite de 7 kg de CO2 equivalente (a medida que junta todos os gases de efeito estufa numa só) para cada kg de hidrogênio produzido (BRASIL, 2024).

Isso importa para o nosso trabalho por um motivo simples. Se o hidrogênio só é verde quando a energia é renovável, a planta vai funcionar com energia solar ou eólica, e essa energia chega ao eletrolisador passando por conversores eletrônicos de potência (circuitos que ajustam a tensão e a corrente da fonte para o que o equipamento precisa). É nesses conversores que nasce o problema que estudamos aqui.

**5.1.2 Onde está o dinheiro**

A Agência Internacional de Energia Renovável (IRENA) mostra que o custo do hidrogênio verde depende, principalmente, de dois itens: a eletricidade que alimenta o processo e o investimento no eletrolisador. O peso de cada um muda conforme o preço da energia e as horas que a planta trabalha por ano (IRENA, 2020). Por isso este trabalho escolheu um alvo bem definido. Ele não tenta reduzir a conta de energia. Ele tenta proteger o equipamento caro. Quanto mais tempo o eletrolisador dura, mais horas de produção dividem o valor pago por ele, e menor fica o investimento embutido em cada quilo de hidrogênio.

**5.1.3 O que existe numa planta além do eletrolisador**

Uma planta de hidrogênio verde tem várias etapas. A energia sai da fonte renovável e passa pelos conversores de potência, como os retificadores (que transformam corrente alternada em contínua) e os conversores CC-CC (que mudam o valor de uma tensão contínua, como o buck, que abaixa a tensão). Depois ela chega ao eletrolisador, que precisa de água deionizada, ou seja, água sem sais minerais, porque as impurezas aceleram o desgaste. O hidrogênio que sai passa por uma separação e secagem (para tirar vapor de água), é comprimido e guardado em tanques. Sensores de gás e de chama, válvulas de segurança e um sistema de supervisão cuidam da segurança de tudo. O módulo que propomos entra entre os conversores e o eletrolisador, e por isso vale olhar com calma para dentro do eletrolisador.

5.2 ELETRÓLISE DA ÁGUA E O ELETROLISADOR PEM

**5.2.1 A energia mínima e o que sobra como perda**

A reação da eletrólise quebra duas moléculas de água em duas de hidrogênio e uma de oxigênio (2 H2O → 2 H2 + O2). Em condições normais, a 25 °C e 1 atm de pressão, a tensão mínima para isso acontecer é de cerca de 1,23 V por célula. É a chamada tensão reversível. Só que um eletrolisador de verdade nunca trabalha nesse valor. Uma célula PEM funciona normalmente entre 1,8 V e 2,0 V (CARMO et al., 2013).

A diferença entre o valor teórico e o real se chama sobrepotencial, que é uma tensão extra que o sistema precisa pagar para vencer três dificuldades. A primeira é a ativação: as reações nos eletrodos precisam de um empurrão de energia para começar, principalmente a do oxigênio, que é a mais lenta. A segunda é a resistência elétrica comum da membrana, dos contatos e das placas, que chamamos de ôhmica porque segue a Lei de Ohm, e que aumenta quando a célula envelhece. A terceira é o transporte de massa: quando a corrente é alta, a água pode não chegar aos pontos onde a reação acontece, e as bolhas de gás podem demorar a sair, o que faz a tensão subir.

Toda essa tensão extra vira calor. Existe também a tensão termoneutra, de cerca de 1,48 V, que é o ponto em que a célula não precisa mais receber calor de fora. Acima dela, a energia elétrica que não virou hidrogênio vira calor dentro da própria célula, o que ajuda a manter a temperatura, mas é eficiência perdida (CARMO et al., 2013). Vale guardar essa ideia: tudo que faz o sobrepotencial crescer com o tempo é, na prática, perda de eficiência e sinal de desgaste.

**5.2.2 Como o eletrolisador PEM é construído**

PEM vem de Proton Exchange Membrane, que quer dizer membrana de troca de prótons (prótons são os íons de hidrogênio, H⁺). O coração da célula é uma membrana de plástico especial, parecida com o Nafion, que é um polímero (um plástico formado por moléculas longas) que conduz prótons quando está úmido, não deixa passar elétrons e quase não deixa passar gases.

A melhor forma de entender o conjunto é seguir o caminho da água (CARMO et al., 2013; SHIVA KUMAR; HIMABINDU, 2019). Ela entra pelo lado do ânodo (o eletrodo onde acontece a oxidação, que é a perda de elétrons), passando por uma placa bipolar de titânio. Essa placa espalha a água e ainda leva a corrente de uma célula para a vizinha dentro do empilhamento, que chamamos de stack. Em seguida a água atravessa uma camada porosa, também de titânio, chamada PTL (porous transport layer), que deixa a água chegar e o gás sair. Depois chega à camada de catalisador do ânodo (o material que acelera a reação sem se gastar), feita de óxido de irídio, um metal nobre raro e caro. É ali que a água se quebra. Os prótons atravessam a membrana e encontram, do outro lado, o catalisador do cátodo (o eletrodo onde acontece a redução, que é o ganho de elétrons), normalmente platina sobre carbono, e lá se formam as moléculas de hidrogênio.

As duas reações, em meio ácido como o da membrana, são estas:

*Ânodo: 2 H2O → O2 + 4 H⁺ + 4 e⁻*

*Cátodo: 4 H⁺ + 4 e⁻ → 2 H2*

Os elétrons liberados no ânodo seguem pelo circuito externo, que é onde a fonte elétrica faz o trabalho, e se encontram de novo com os prótons no cátodo. Resumindo, a corrente que o conversor injeta é o ritmo de produção: cada elétron que passa corresponde a uma parte de uma molécula de hidrogênio formada. Por isso a forma da corrente, e não só o valor médio, interessa ao eletrodo.

**5.2.3 Por que o PEM combina com fonte renovável, e quanto isso custa**

O eletrolisador alcalino é a tecnologia mais antiga e madura, e usa um líquido (uma solução de hidróxido) como eletrólito, que é o meio por onde os íons andam. Comparado a ele, o PEM tem duas vantagens para fontes que variam. Ele responde rápido, porque a produção acompanha a corrente em frações de segundo, e aguenta densidades de corrente altas (muita corrente por centímetro quadrado de célula), o que permite equipamentos menores e hidrogênio bem puro (CARMO et al., 2013; SHIVA KUMAR; HIMABINDU, 2019). O preço dessas vantagens está nos materiais: irídio, platina, titânio e uma membrana especial, todos caros. Isso muda a conta deste trabalho, porque num PEM cada hora de vida perdida custa mais, e por isso faz sentido investir em proteção.

Tabela 1 – Comparação qualitativa entre eletrolisadores alcalino e PEM

| **Aspecto**                      | **Alcalino**                                    | **PEM**                                                     |
|----------------------------------|-------------------------------------------------|-------------------------------------------------------------|
| Eletrólito                       | Solução líquida de hidróxido (por exemplo, KOH) | Membrana de plástico especial, sólida                       |
| Resposta a variações de carga    | Mais lenta                                      | Rápida                                                      |
| Corrente por área da célula      | Mais baixa                                      | Mais alta, equipamento mais compacto                        |
| Materiais caros                  | Níquel e aço, mais baratos                      | Irídio, platina e titânio, mais caros                       |
| Efeito de oscilações na corrente | Menos documentado para este tema                | Documentado em estudo de resistência (PARACHE et al., 2022) |

Fonte: elaborado pelo autor, com base em Carmo et al. (2013) e Shiva Kumar e Himabindu (2019).

**5.2.4 Como medir a saúde de uma célula**

Para falar de desgaste é preciso ter como medir, e três ferramentas aparecem o tempo todo nos artigos. A primeira é a curva de polarização, um gráfico da tensão da célula em função da corrente. Ela mostra o desempenho: se, para a mesma corrente, a tensão sobe com o passar das horas, a célula está gastando mais energia para produzir o mesmo hidrogênio. A segunda é a HFR (high-frequency resistance, resistência de alta frequência). Ela é medida com sinais de frequência alta, em que os efeitos químicos praticamente somem e sobra só a resistência elétrica comum da membrana, dos contatos e das placas. Se a HFR cresce, alguma coisa está piorando fisicamente, como uma camada isolante se formando sobre o titânio. A terceira é a EIS (electrochemical impedance spectroscopy, espectroscopia de impedância eletroquímica), que aplica um sinal alternado pequeno em várias frequências e observa como a célula responde. Com isso dá para separar as perdas de ativação, as ôhmicas e as de transporte de massa.

Essas medidas fazem a ponte entre a nossa simulação e os dados publicados. O que a literatura mede em laboratório, que é o aumento da tensão e da HFR por hora, é o que vamos usar de referência.

5.3 COMO O ELETROLISADOR PEM SE DESGASTA

**5.3.1 Desgaste em geral**

Desgaste, ou degradação, é a perda de desempenho com o tempo, e pode vir por vários caminhos ao mesmo tempo. As revisões recentes organizam esses caminhos por componente da célula (WALLNÖFER-OGRIS et al., 2024). A membrana pode ficar mais fina e sofrer danos químicos, e com isso deixa passar mais gás de um lado para o outro, o que reduz a segurança e a eficiência. Os catalisadores podem se dissolver, se juntar em bolinhas ou se soltar, e sobram menos pontos para a reação acontecer. O titânio, que está na malha, na camada porosa e nas placas, pode ganhar por fora uma camada de óxido que não conduz eletricidade e aumenta a resistência do contato. E impurezas da água ou de peças metálicas do sistema podem ficar presas na membrana e atrapalhar a passagem dos prótons.

Há uma diferença importante para o nosso trabalho: perda reversível e perda irreversível. A reversível desaparece quando a operação volta ao normal. Um exemplo são as bolhas de gás presas na estrutura, que diminuem por um tempo a área útil e depois saem. A irreversível é aquela em que o material mudou de verdade, como o óxido que cresce no titânio e não sai mais. Só a segunda faz o equipamento durar menos, e por isso a estimativa econômica do trabalho dá mais atenção ao que o estudo de Parache et al. (2022) observou de forma permanente.

**5.3.2 De onde vem o ripple**

Um conversor chaveado, como o buck, não entrega uma corrente perfeitamente lisa. Chaveado quer dizer que ele liga e desliga transistores (as chaves eletrônicas) milhares de vezes por segundo. O indutor e o capacitor da saída suavizam o resultado, mas sempre sobra uma pequena oscilação em volta do valor médio. Essa oscilação é o ripple. Num buck comum ela tem formato de triângulo e a frequência é igual à do chaveamento, porque a corrente no indutor sobe em linha reta enquanto a chave está ligada e desce em linha reta quando ela desliga. Então um ripple triangular de 10 kHz (dez mil vezes por segundo) significa um conversor chaveando a 10 kHz.

Para o eletrolisador, o valor médio da corrente decide quanto hidrogênio é produzido. Mas o eletrodo não enxerga só a média. Ele sente cada subida e cada descida. A cada oscilação, o campo elétrico na região onde catalisador, água e titânio se encontram muda, as bolhas se formam e soltam num ritmo irregular, e o material passa por ciclos repetidos de esforço. A pergunta de pesquisa é se esses ciclos rápidos aceleram o desgaste, e foi isso que o estudo de Parache et al. (2022) testou.

**5.3.3 O experimento de Parache et al. (2022)**

Parache et al. (2022), da Université de Toulouse em parceria com a Air Liquide, fizeram um ensaio de 3.000 horas com quatro células PEM iguais, de área pequena (16 cm²). Cada célula recebeu uma forma de onda de corrente diferente, e uma delas ficou como referência, sem oscilação relevante. Os autores acompanharam a tensão e a HFR ao longo do tempo e viram que a onda triangular de 10 kHz foi a que mais desgastou. A tensão extra necessária cresceu a cerca de 96,6 µV por hora, contra cerca de 19,7 µV por hora na referência, ou seja, uns cinco vezes mais rápido. A HFR cresceu a cerca de 10,8 µΩ por hora, contra cerca de 5 µΩ por hora, um aumento de resistência compatível com uma camada isolante se formando.

Os autores apontam como hipótese principal a corrosão do titânio do lado do ânodo, com formação de óxido (que chamam de passivação), mas deixam claro que é uma exploração inicial. Parte das perdas foi reversível e ligada às bolhas. Eles também citam trabalhos anteriores (Buitendach et al., 2021, citados por Parache et al., 2022) segundo os quais o ripple pode aumentar o consumo de energia, o que mostra que a literatura ainda não chegou a um consenso.

Esses números pedem cuidado. O ensaio foi feito em células pequenas de laboratório, por 3.000 horas, que é cerca de 5% de uma vida útil de 60.000 horas. Para levar essa taxa a dezenas de milhares de horas num equipamento industrial, seria preciso supor que o desgaste continua no mesmo ritmo e que o efeito cresce junto com o tamanho do equipamento. Nenhuma das duas coisas está comprovada. Por isso usamos os números de Parache et al. (2022) como ponto de partida para uma estimativa ilustrativa, e não como previsão firme de vida útil.

5.4 SUPERCAPACITORES

**5.4.1 O que é e como guarda energia**

Um capacitor comum guarda energia no campo elétrico entre duas placas de metal separadas por um isolante. Quanto maior a área das placas e mais perto elas estão, maior a capacitância (a capacidade de guardar carga, medida em farads). O supercapacitor leva essa ideia ao extremo. Em vez de placas lisas, usa eletrodos de carvão ativado, um material cheio de furinhos microscópicos que tem uma área enorme, e em vez de isolante sólido usa um líquido com íons (o eletrólito). Quando se aplica uma tensão, os íons se alinham na superfície do eletrodo e formam uma camada dupla com separação de escala de nanômetros (um bilionésimo de metro). Muita área e uma distância minúscula resultam em capacitâncias de centenas a milhares de farads numa única célula (ŞAHIN; BLAABJERG; SANGWONGWANICH, 2022).

A literatura divide os supercapacitores em três famílias (ŞAHIN; BLAABJERG; SANGWONGWANICH, 2022). O EDLC (electric double-layer capacitor, capacitor de dupla camada) guarda carga só pelo acúmulo físico de íons, sem reação química. É o mais comum e o que melhor aguenta muitos ciclos de carga e descarga. O pseudocapacitor acrescenta reações químicas rápidas e reversíveis na superfície do eletrodo, o que guarda mais energia, mas costuma durar menos ciclos. O híbrido junta um eletrodo de supercapacitor com um de bateria, buscando um meio-termo entre potência e energia.

**5.4.2 Os números que importam no projeto**

A célula de supercapacitor trabalha em geral com 2,7 V. Para tensões maiores é preciso ligar células em série, e a capacitância total diminui (n células iguais em série dão C dividido por n). Para ter mais capacitância ou mais corrente, ligam-se ramos em paralelo. Como as células nunca são exatamente iguais, a tensão não se divide por igual na série, e uma delas pode passar do limite. Por isso os bancos usam circuitos de balanceamento, que ajudam a manter a tensão parecida em todas.

Outro número importante é o ESR (equivalent series resistance, resistência série equivalente), que é a resistência interna do componente. Ela limita a corrente que o supercapacitor consegue entregar e transforma parte dela em calor. A energia guardada é E = ½ · C · V², e a potência máxima teórica é P_máx = V² / (4 · ESR). Um modelo simples, e suficiente para este trabalho, representa o supercapacitor como um ESR em série com a capacitância C, mais uma resistência em paralelo que representa a descarga lenta que acontece sozinha, chamada autodescarga (ŞAHIN; BLAABJERG; SANGWONGWANICH, 2022).

Para ter uma ideia de tamanho, imagine um banco de 10 células de 2,7 V e 3.000 F ligadas em série, para um barramento (a linha de alimentação) de 24 V, que dá 2,4 V por célula, com folga. A capacitância do banco é 3.000 / 10 = 300 F. A energia guardada é ½ · 300 · 24² = 86.400 J, ou 24 Wh. Se cada célula tem um ESR em torno de 0,29 mΩ (um valor típico de ficha técnica, a confirmar no componente escolhido), o banco tem cerca de 2,9 mΩ, e a potência máxima teórica é 24² / (4 · 0,0029), cerca de 49,7 kW. O banco entrega muita potência, mas pouca energia: 24 Wh alimentam um eletrolisador de 10 kW por apenas uns 9 segundos. Por isso o supercapacitor serve para eventos curtos e não substitui a bateria quando a energia falta por muito tempo.

**5.4.3 Onde supercapacitores já são usados em energia renovável**

Em sistemas de energia renovável, os supercapacitores já são usados para suavizar variações rápidas em usinas solares e eólicas, para absorver picos de potência em sistemas com bateria (o que faz a bateria durar mais) e em aplicações de qualidade de energia (ŞAHIN; BLAABJERG; SANGWONGWANICH, 2022). A lógica é sempre a mesma: o componente rápido e resistente absorve o que muda depressa, e o componente lento e volumoso cuida do que muda devagar.

**5.4.4 A limitação de frequência**

Aqui vem uma parte que exige atenção. A palavra capacitor dá a ideia de que o componente guarda e devolve energia em qualquer velocidade, mas isso não vale para supercapacitores comerciais. O motivo está nos eletrodos cheios de furinhos: os íons precisam andar por canais estreitos e longos para chegar aos poros mais fundos, e esse caminho atrasa a resposta. No modelo simples, a constante de tempo (o tempo que o componente leva para responder) é da ordem de ESR × C. Para o banco do exemplo, 0,0029 Ω × 300 F dá cerca de 0,9 s, o que corresponde a uma frequência de corte (a frequência a partir da qual ele deixa de agir como capacitor) de uns 0,18 Hz no modelo ideal. Na prática, os supercapacitores comuns passam a se comportar como um simples resistor em frequências acima de poucas centenas de hertz (SANTHOSH; CVELBAR, 2024).

Isso importa porque um filtro para a rede elétrica, a 120 Hz, precisa responder em ciclos de uns 8,3 ms, e os supercapacitores comuns não conseguem. Miller, Outlaw e Holloway (2010) foram um marco nesse assunto ao mostrar um capacitor de dupla camada de grafeno (uma folha de carbono com um átomo de espessura) com bom desempenho de filtragem em 120 Hz. Santhosh e Cvelbar (2024) resumem os esforços recentes para fazer supercapacitores de nanoestruturas de carbono para filtrar frequências altas. Para o nosso trabalho, isso quer dizer duas coisas: os supercapacitores comuns não devem ser tratados como capacitores em 10 kHz, e os dispositivos especiais que existem ainda são tema de pesquisa e ficam fora do escopo.

Isso não significa, porém, que o componente seja inútil em 10 kHz. Nessa frequência ele se comporta como uma resistência pequena (o ESR) ligada em paralelo com o eletrolisador, e uma resistência pequena também pode desviar corrente. Quanto ela realmente desvia é uma pergunta que só a simulação responde, e por isso não afirmamos nenhum valor neste texto.

> **PRECISA SER SIMULADO:** Quanto do ripple de 10 kHz o banco de supercapacitores realmente desvia do eletrolisador. Depende do ESR e da indutância parasita em alta frequência e da impedância da pilha, e só a simulação com parâmetros de fichas técnicas responde.

5.5 A IDEIA DO PROJETO E AS PERGUNTAS QUE A SIMULAÇÃO VAI RESPONDER

**5.5.1 A proposta em poucas palavras**

A proposta é um módulo colocado entre o conversor de potência e o eletrolisador. Ele observa a corrente, descobre com inteligência artificial se existe um tipo de oscilação prejudicial e, só nesse caso, liga um banco de supercapacitores para diminuir a oscilação que chega ao eletrolisador. O objetivo é proteger o equipamento, e não economizar energia.

**5.5.2 Dois jeitos de usar o supercapacitor**

Existem pelo menos dois jeitos de usar o banco para reduzir o ripple, e o trabalho vai simular os dois. No primeiro, o banco é ligado direto em paralelo com o eletrolisador, por meio de uma chave. A corrente de ripple que vem do conversor se divide entre os dois caminhos, o do supercapacitor, com impedância Zc, e o do eletrolisador, com impedância Zel (impedância é a resistência ao fluxo de corrente alternada, que depende da frequência). Esse tipo de divisão é chamado de divisor de corrente, e a parte que chega ao eletrolisador é:

*i_el = i_conv · Zc / (Zc + Zel)*

Aqui, Zc = ESR + jωESL + 1/(jωC), onde ESL é a indutância parasita, uma indutância pequena e indesejada que existe no componente e nos fios de ligação. Zel é basicamente a HFR da pilha somada à indutância dos cabos. Esse primeiro jeito é simples porque é passivo, ou seja, não usa eletrônica de potência extra.

No segundo jeito, o supercapacitor não fica ligado direto ao eletrolisador. Entre os dois entra um conversor CC-CC bidirecional (que tanto manda quanto recebe corrente), controlado para produzir uma corrente contrária ao ripple. É o princípio do filtro ativo: em vez de absorver a oscilação, o circuito mede e cancela. Nesse caso o supercapacitor vira só um reservatório de energia, e a capacidade de cancelar depende da largura de banda do conversor (a faixa de frequências que ele consegue acompanhar), e não da constante de tempo do supercapacitor.

**5.5.3 Perguntas que ficam em aberto**

Antes de terminar este capítulo, é honesto deixar claro o que ainda não sabemos e que a simulação vai tentar responder. A primeira é a que a banca provavelmente vai fazer: por que não simplesmente usar um filtro maior no próprio conversor, com indutor maior e capacitores de filme ou eletrolíticos? Essa é a solução comum da engenharia, e Parache et al. (2022) comentam, na introdução do artigo, que filtros muito grandes aumentam o custo e o tamanho do conversor. Para responder, a simulação vai incluir um filtro convencional de capacitor como comparação. Se o módulo não trouxer ganho, essa também é uma conclusão válida e será relatada.

> **PRECISA SER SIMULADO:** As três perguntas acima: (1) se o módulo seletivo é melhor ou pior que um filtro convencional maior; (2) se a ligação seletiva compensa em relação ao banco sempre ligado; (3) qual dos dois jeitos de usar o supercapacitor, o passivo ou o filtro ativo, funciona melhor e a que custo. Nenhum resultado é afirmado neste texto.

A segunda pergunta é se vale a pena ligar o banco só quando necessário, em vez de deixá-lo sempre conectado. Para isso, vamos comparar três situações: sem módulo, com o banco sempre ligado e com ligação seletiva. A terceira é qual dos dois jeitos de usar o supercapacitor, o passivo ou o filtro ativo, funciona melhor e a que custo. Cada uma dessas respostas só será escrita depois de a simulação rodar.

5.6 CLASSIFICAÇÃO DE PADRÕES ELÉTRICOS COM INTELIGÊNCIA ARTIFICIAL

**5.6.1 O que a literatura de qualidade de energia já faz**

Reconhecer o tipo de problema num sinal elétrico é um assunto clássico da área de qualidade de energia (power quality, que estuda defeitos como variações de tensão e distorções na onda). A revisão de Singh (2020) mostra que o caminho comum tem duas etapas. Primeiro se extraem características do sinal, por exemplo com a transformada de Fourier, que explicamos a seguir. Depois um algoritmo de aprendizado de máquina (um programa que aprende padrões a partir de exemplos) faz a classificação, como as redes neurais artificiais e as máquinas de vetores de suporte, conhecidas como SVM (support vector machine). O mesmo trabalho aponta o SVM como uma técnica consolidada, que generaliza bem (acerta em dados novos, e não só nos que viu no treino), mesmo com poucos exemplos de treinamento.

**5.6.2 Por que olhar o espectro e não só a onda no tempo**

A transformada rápida de Fourier, a FFT, decompõe um sinal em senoides de várias frequências e diz quanto existe de cada uma. O resultado é o espectro do sinal. Isso ajuda por dois motivos. O primeiro é que a frequência principal do ripple, como os 10 kHz, aparece como um pico claro no espectro, mesmo com ruído por cima. O segundo é que o formato da onda deixa uma assinatura nas harmônicas, que são os múltiplos da frequência principal. Uma onda triangular só tem harmônicas ímpares, e a terceira tem cerca de 1/9 da amplitude da principal. Uma senoide pura não tem harmônicas. Com isso, o espectro permite separar um ripple triangular de um senoidal com a mesma frequência e o mesmo tamanho, o que um simples medidor de amplitude não faz.

**5.6.3 O SVM em linguagem simples**

O SVM procura a linha que separa dois grupos de pontos, por exemplo ripple nocivo e ripple tolerável, deixando a maior folga possível entre eles. Quando os grupos não se separam por uma reta, ele usa um truque chamado kernel, que é uma função que leva os pontos para um espaço onde a separação fica mais fácil. Um kernel muito usado é o RBF (radial basis function, função de base radial). Dois ajustes controlam o resultado: o C, que define quanto erro no treinamento o modelo aceita, e o gamma, que define até onde vai a influência de cada ponto. Os dois são escolhidos por validação cruzada, que consiste em testar várias combinações em partes diferentes dos dados.

**5.6.4 Por que classificador mais regras fixas, e não aprendizado por reforço**

Outra opção seria um agente de aprendizado por reforço, que aprende por tentativa e erro quando ligar o banco. Esse caminho exige muito mais simulação, é difícil de validar e de explicar, e pode ter comportamentos inesperados num equipamento caro. Por isso o trabalho adota o que chamamos de Caminho A. O classificador só diz de que tipo é o padrão que está vendo, e uma lógica simples, com regras fixas e fáceis de conferir, decide o que fazer. É menos ambicioso, mas é mais seguro, mais fácil de auditar e combina com o prazo. Também ajuda na defesa perante a banca, porque cada decisão do módulo pode ser ligada a uma regra.

**6 METODOLOGIA**

6.1 VISÃO GERAL E ORGANIZAÇÃO DA SIMULAÇÃO

Esta pesquisa é aplicada (busca resolver um problema prático) e quantitativa (trabalha com números). Ela é feita inteiramente por simulação no computador, sem protótipo físico e sem ensaios em bancada. Todos os sinais elétricos, ou seja, a corrente estável, a corrente com ripple e a resposta do banco de supercapacitores, serão gerados e processados em Python, uma linguagem de programação. Escolhemos simular por causa do prazo e porque não há um eletrolisador PEM disponível para testes. Isso não impede que os resultados sejam comparados com dados experimentais já publicados, como os de Parache et al. (2022).

A simulação será dividida em cinco blocos que rodam em sequência, cada um com entrada e saída bem definidas, o que permite testar e corrigir uma parte de cada vez. O primeiro bloco cria trechos de corrente com o tipo de sinal já conhecido. O segundo transforma cada trecho em poucos números que descrevem o espectro e o formato da onda. O terceiro é o classificador, que aprende com parte dos dados e é testado com dados que nunca viu. O quarto usa a resposta do classificador para decidir o que fazer e calcula a corrente que chega ao eletrolisador com e sem o módulo. O quinto mede quanto o ripple diminuiu e transforma esse resultado numa estimativa de vida útil e de custo.

Todo o processo usa sementes aleatórias fixas (um número que faz o computador sortear sempre os mesmos valores), para que qualquer pessoa consiga repetir exatamente os mesmos resultados. O código ficará organizado em arquivos e notebooks com controle de versão, que guarda o histórico de cada mudança.

6.2 GERAÇÃO DOS SINAIS DE CORRENTE

**6.2.1 O que será gerado e por quê**

A corrente do eletrolisador será montada como a soma de três partes: um valor médio (a parte contínua), uma oscilação (o ripple, com formato, frequência e tamanho conhecidos) e um ruído de medição, que é a pequena sujeira aleatória de qualquer medida. Em forma de equação:

*i(t) = I_médio + i_ripple(t) + ruído(t)*

Criar os sinais no computador tem uma vantagem: sabemos exatamente qual padrão existe em cada trecho, então a resposta certa é confiável e dá para treinar e avaliar o classificador sem depender de medições reais. A desvantagem é que o classificador só aprende o que o gerador ensina, e a qualidade dele fica limitada pelo realismo dos sinais. Para reduzir esse risco, vamos usar variações e ruído, descritos mais abaixo.

**6.2.2 Parâmetros do gerador**

Os sinais serão gerados com a biblioteca NumPy (de cálculo com números), usando a onda triangular da biblioteca SciPy (de funções científicas). A corrente será escrita em por unidade (pu), que é uma escala em que o valor médio vale 1,0. Assim o resultado serve para qualquer eletrolisador, bastando multiplicar pela corrente nominal dele. A frequência de amostragem (quantas medidas por segundo) será de 200 kHz, o que dá 20 medidas por período da onda de 10 kHz, o suficiente para desenhar o triângulo e as principais harmônicas. Cada trecho, que chamamos de janela, terá 50 ms (10.000 medidas) e conterá 500 ciclos de 10 kHz, além de mostrar componentes mais lentas. A Tabela 2 resume as classes de sinal propostas.

Tabela 2 – Classes de sinal propostas para a geração do conjunto de dados

| **Classe** | **Descrição**                                                     | **O que será variado**                                                                      | **Rótulo de dano**               |
|------------|-------------------------------------------------------------------|---------------------------------------------------------------------------------------------|----------------------------------|
| 0          | Corrente estável (sem ripple relevante), apenas ruído             | Ruído de 20 a 40 dB de relação sinal-ruído                                                  | Tolerável                        |
| 1          | Ripple triangular em 10 kHz                                       | Tamanho de 2% a 20% do valor médio; ponto de início da onda; frequência com variação de ±2% | Prejudicial                      |
| 2          | Ripple triangular em 1 kHz                                        | Mesmo da classe 1                                                                           | Tolerável (hipótese de trabalho) |
| 3          | Ripple senoidal em 300 Hz                                         | Mesmo da classe 1                                                                           | Tolerável (hipótese de trabalho) |
| 4          | Sinal misto: triangular de 10 kHz com senoide de baixa frequência | Dois tamanhos e dois pontos de início independentes                                         | Prejudicial                      |

Fonte: elaborado pelo autor, com a forma de onda de maior dano baseada em Parache et al. (2022).

Vale esclarecer o rótulo de dano. O estudo de Parache et al. (2022) mostra que a onda triangular de 10 kHz foi a que mais desgastou entre as condições testadas. Já tratar as outras classes como toleráveis é uma hipótese de trabalho, usada para dar ao classificador um problema bem definido, e não uma conclusão do estudo. O limite de dano, que é a frequência e o tamanho a partir dos quais o ripple é considerado prejudicial, será um parâmetro que podemos mudar, para repetir a simulação com outros valores.

> **PRECISA SER SIMULADO:** Confirmar se as classes de 1 kHz e de 300 Hz podem mesmo ser tratadas como toleráveis. Hoje isso é hipótese de trabalho. Vamos conferir no artigo de Parache et al. (2022) e testar na simulação como o resultado muda se o limite de dano for alterado.

**6.2.3 Variações para dar realismo**

Para o classificador não decorar um único caso, cada janela receberá variações. O tamanho do ripple será sorteado, e o ponto em que a onda começa também, já que na prática a janela de observação pode começar em qualquer ponto da onda. A frequência terá uma pequena variação de ±2%, para imitar a imprecisão do oscilador do conversor, e será somado um ruído gaussiano (o tipo de ruído mais comum, que segue uma curva em forma de sino) em níveis diferentes. O valor médio terá pequenas variações lentas e alguns degraus, imitando mudanças de carga, para o classificador aprender a ignorar a média e olhar para a oscilação. Uma parte dos dados de teste usará níveis de ruído e tamanhos de ripple fora da faixa do treino, para ver se o classificador aguenta situações novas.

A variação da radiação solar causada por nuvens não será simulada, porque é um fenômeno de outra escala de tempo e outra natureza, fora do escopo deste trabalho. O conjunto terá cerca de 2.000 janelas por classe, num total de 10.000. Elas serão divididas em 70% para treino, 15% para validação (ajustes) e 15% para teste final, mantendo a mesma proporção de cada classe em todas as partes, o que se chama divisão estratificada.

6.3 CLASSIFICAÇÃO DO PADRÃO DE RIPPLE

**6.3.1 Extração de características**

Em vez de entregar as 10.000 medidas de cada janela ao classificador, cada janela será resumida em poucos números que carregam o que importa. Antes de calcular a FFT, a janela passa por um janelamento de Hann, que é uma suavização das bordas do trecho para evitar que a energia do sinal se espalhe pelo espectro. Depois são calculadas sete características.

Duas medem o tamanho da oscilação: a amplitude relativa do ripple (a diferença entre o ponto mais alto e o mais baixo da parte alternada, dividida pelo valor médio) e o valor RMS da parte alternada (o valor eficaz, que representa o tamanho médio da oscilação). Duas mostram onde está a energia: a frequência dominante, que é o maior pico do espectro sem contar a parte contínua, e o centroide espectral, que é a frequência média ponderada pela energia e diz se ela está mais nos graves ou nos agudos. Duas descrevem o formato da onda: a razão entre a terceira harmônica e a principal (cerca de 1/9, ou 0,11, para a triangular e perto de zero para a senoide) e o fator de crista, que é o pico dividido pelo valor eficaz (cerca de 1,73 para a triangular e 1,41 para a senoidal). A sétima é a fração da energia em faixas de frequência, por exemplo abaixo de 500 Hz, entre 500 Hz e 5 kHz, e acima de 5 kHz.

**6.3.2 Treinamento e escolha do modelo**

As características serão padronizadas, isto é, colocadas na mesma escala (média zero e desvio-padrão um), porque o SVM é sensível a diferenças de escala. O classificador principal será um SVM com kernel RBF, e os ajustes C e gamma serão escolhidos por busca em grade (testar uma tabela de combinações) com validação cruzada de 5 partes no conjunto de treino. Serão comparados pelo menos dois modelos. O SVM tem boa generalização com poucos dados (SINGH, 2020), mas é mais difícil de explicar, porque a decisão não vem de uma regra legível. A floresta aleatória (random forest, um conjunto de árvores de decisão que votam juntas) permite ver quais características mais pesam na decisão, o que ajuda a explicar o resultado.

Como comparação, também será feito um detector simples por limite: se a frequência principal estiver perto de 10 kHz e a amplitude passar de um valor, o sinal é marcado como prejudicial. Isso é importante porque, se o detector simples acertar tanto quanto o SVM, a inteligência artificial não se justifica para este problema, e isso será dito no trabalho.

> **PRECISA SER SIMULADO:** Se o SVM e a floresta aleatória realmente acertam mais que o detector simples, principalmente com ruído e sinais mistos. Esse resultado ainda não existe.

**6.3.3 Como será avaliado**

A avaliação usará a matriz de confusão, uma tabela que mostra, para cada classe real, quantas janelas foram classificadas em cada classe. Também serão calculadas a acurácia (porcentagem de acertos), a precisão (dos sinais marcados como prejudiciais, quantos realmente eram), a revocação, ou recall (dos sinais realmente prejudiciais, quantos foram encontrados) e o F1 (uma nota que combina precisão e revocação). A revocação da classe prejudicial recebe destaque, porque deixar passar um ripple nocivo (falso negativo) custa mais do que um alarme falso. Haverá ainda um teste de robustez, com ruído e tamanhos de ripple fora da faixa do treino. Como cada janela tem 50 ms, a decisão leva pelo menos esse tempo, e o efeito desse atraso será discutido, assim como o uso de janelas deslizantes mais curtas (que andam aos poucos pelo sinal). Por fim, será medido o tempo de cálculo de cada decisão, para discutir se o classificador poderia rodar num microcontrolador no futuro.

6.4 LÓGICA DE CONTROLE E MODELO DO BANCO DE SUPERCAPACITORES

**6.4.1 Lógica de decisão**

A resposta do classificador alimenta uma máquina de estados simples, que é um conjunto de situações possíveis do módulo com regras para passar de uma para outra. Para o módulo não ficar ligando e desligando a cada janela por causa de uma classificação instável, a lógica terá histerese (limites diferentes para ligar e para desligar, como num termostato) e persistência (exigir N janelas seguidas com o mesmo resultado antes de mudar de situação).

O módulo começa em monitoramento, com o banco desconectado e o classificador só observando a corrente. Se detectar N janelas seguidas de padrão prejudicial, passa para o estado ativo, em que o banco é conectado (ou o conversor bidirecional é habilitado, no segundo jeito). Para voltar ao monitoramento, exige M janelas seguidas sem padrão prejudicial, com M maior que N, para não ficar alternando entre os estados. Por fim, se o ripple passar de um limite crítico, o módulo entra em proteção, registra o evento e sinaliza que é preciso reduzir a corrente do eletrolisador (modo de corrente mínima, sujeito à confirmação do objetivo específico c com a orientadora). Os valores de N, M e dos limites serão definidos durante a simulação.

> **PRECISA SER SIMULADO:** Os valores de N, M e dos limites de histerese, de forma que o módulo atue rápido sem ficar ligando e desligando. Também precisa ser medido o atraso de resposta total (janela de 50 ms mais a decisão).

**6.4.2 Modelo elétrico e os dois jeitos de reduzir o ripple**

O circuito será modelado com uma fonte de corrente (o conversor), o ramo do eletrolisador (uma resistência equivalente ligada à HFR, em série com a indutância dos cabos) e o ramo do banco de supercapacitores (ESR em série com C e com a indutância parasita ESL). Como o circuito é linear (a resposta é proporcional à entrada), o efeito de um ripple que se repete pode ser calculado no domínio da frequência. Isso quer dizer que se calcula a FFT da corrente do conversor, multiplica-se cada componente pela função de transferência do circuito (a fórmula que diz quanto de cada frequência passa) e volta-se para o tempo com a FFT inversa. Para eventos mais lentos, como degraus de corrente, será usada integração numérica, que é calcular o circuito passo a passo, em intervalos de tempo muito pequenos.

No primeiro jeito, o do banco passivo em paralelo, a função de transferência é H1(f) = Zc(f) / (Zc(f) + Zel(f)), com Zc(f) = ESR + j2πf·ESL + 1 / (j2πf·C). Os parâmetros virão de fichas técnicas de bancos comerciais, e os valores de ESR e ESL serão variados numa faixa, para mostrar o quanto o resultado depende deles. Como o ESR dos supercapacitores aumenta com a frequência (SANTHOSH; CVELBAR, 2024), as simulações em 10 kHz também usarão ESR maior que o valor em corrente contínua.

> **PRECISA SER SIMULADO:** O quanto o resultado depende dos valores de ESR e de ESL (varredura dos parâmetros) e como o ESR cresce com a frequência.

No segundo jeito, o do filtro ativo, o conversor bidirecional será modelado como uma fonte de corrente de compensação com largura de banda limitada (um filtro passa-baixa de primeira ordem, com frequência de corte fbw) e ganho K. A função de transferência do ripple que sobra é H2(f) = 1 − K / (1 + j f / fbw). A simulação vai variar a fbw (por exemplo, de 10 kHz a 200 kHz) para ver a partir de qual largura de banda o cancelamento passa a ser eficaz, e qual é o custo disso.

> **PRECISA SER SIMULADO:** A partir de qual largura de banda (fbw) o cancelamento se torna eficaz, e se o custo e as perdas do conversor bidirecional compensam o ganho.

Nos dois casos, haverá dois cenários de comparação: sem módulo, em que a corrente do conversor chega direto ao eletrolisador, e com um filtro convencional de capacitor equivalente (ver Seção 5.5.3). O cenário do banco sempre ligado também será simulado, para avaliar o que a ligação seletiva realmente traz.

**6.4.3 Dimensionamento e medidas de desempenho**

O banco será dimensionado a partir da tensão do barramento, calculando o número de células em série com 2,5 V por célula como tensão de trabalho, para dar folga sobre os 2,7 V nominais, e a partir da capacitância necessária. Para um barramento de 24 V, por exemplo, são necessárias 10 células em série. A energia do banco será conferida contra a duração dos eventos que ele precisa cobrir.

Em cada cenário serão medidos o ripple pico a pico no eletrolisador, em porcentagem do valor médio, antes e depois do módulo, a atenuação na frequência principal, em decibéis (dB, uma escala que compara dois níveis), e o valor RMS da parte alternada que chega ao eletrolisador. Serão medidos também as perdas no ESR do banco, a carga do banco ao longo da simulação, o tempo entre o começo do ripple nocivo e a atuação do módulo, e a fração do tempo em que o banco ficou conectado no cenário seletivo, comparada com o cenário sempre ligado.

6.5 ESTIMATIVA DO IMPACTO ECONÔMICO

**6.5.1 Ideia central**

O módulo não reduz o consumo de eletricidade. O ganho econômico que queremos estimar é o de vida útil: se o módulo diminui a parte do desgaste causada pelo ripple, o eletrolisador dura mais horas, e o investimento nele (o CAPEX, do inglês capital expenditure, que é o gasto para comprar e instalar o equipamento) se divide por mais produção. A estimativa foi montada em passos, para cada hipótese ficar visível e poder ser discutida.

**6.5.2 Passo a passo**

O ponto de partida é a vida útil de referência, L0, que é a vida nominal do equipamento em condições limpas, sem ripple nocivo. No nosso exemplo, L0 = 60.000 horas. Em seguida vem o fator de agravamento, ρ, que é quantas vezes o desgaste é mais rápido com ripple nocivo do que na referência. A base é o estudo de Parache et al. (2022): 96,6 µV por hora contra 19,7 µV por hora, ou seja, ρ ≈ 4,9. O terceiro dado é a fração do tempo em que o equipamento fica exposto ao ripple nocivo, f_h. É a incerteza mais forte do cálculo, e por isso será usada em cenários de 10%, 50% e 100%.

O quarto dado é a fração do ripple que o módulo elimina, r. Esse número vai vir da simulação, e por isso ainda não tem valor. Com esses quatro números, a taxa de desgaste relativa é:

> **PRECISA SER SIMULADO:** O valor de r (fração do ripple eliminada pelo módulo) e a análise de sensibilidade sobre como o desgaste depende do tamanho do ripple (proporcional, raiz ou quadrado). Sem a simulação, o ganho econômico do módulo não pode ser calculado.

*d = 1 + f_h · (ρ − 1) · (1 − r)*

Quando d vale 1, o equipamento desgasta no ritmo de referência. Supondo que o desgaste é constante no tempo, isto é, que o fim da vida acontece quando se chega a um limite fixo de perda, a vida útil efetiva é:

*L = L0 / d*

Por fim, o custo de capital por hora de operação é o CAPEX dividido por L, e a economia por hora é a diferença entre o custo sem o módulo e o custo com o módulo.

*custo por hora = CAPEX / L economia por hora = custo sem módulo − custo com módulo*

Uma hipótese que ainda vamos testar é a de que o desgaste causado pelo ripple é proporcional ao tamanho do ripple que sobra. Para isso, o cálculo também será refeito considerando que o efeito cresce com a raiz do tamanho ou com o quadrado dele, numa análise de sensibilidade (ver o quanto o resultado muda quando mudamos as hipóteses).

**6.5.3 Exemplo numérico sem o módulo**

Para mostrar como o cálculo funciona, vamos usar um eletrolisador PEM de 10 kW com CAPEX de R\$ 500.000,00, L0 = 60.000 h, funcionamento de 4.000 h por ano e ρ = 4,9. Esses valores são só um exemplo. Sem ripple nenhum (d = 1), o custo de capital é 500.000 / 60.000, cerca de R\$ 8,33 por hora, e a vida dura 15 anos. Se o equipamento ficar exposto a ripple nocivo durante 10% do tempo e não houver módulo, d = 1 + 0,1 · 3,9, ou cerca de 1,39. A vida cai para cerca de 43.150 h (10,8 anos) e o custo sobe para R\$ 11,59 por hora. A Tabela 3 mostra o que acontece com outras frações de tempo. O ganho que o módulo traria depende do r, e só será calculado depois da simulação.

Tabela 3 – Exemplo de vida útil e custo de capital sem módulo, para diferentes frações de tempo com ripple nocivo

| **Fração do tempo com ripple nocivo (f_h)** | **Taxa de desgaste (d)** | **Vida útil (anos)** | **Custo de capital (R\$/h)** |
|---------------------------------------------|--------------------------|----------------------|------------------------------|
| 0% (referência)                             | 1,00                     | 15,0                 | 8,33                         |
| 10%                                         | 1,39                     | 10,8                 | 11,59                        |
| 50%                                         | 2,95                     | 5,1                  | 24,60                        |
| 100%                                        | 4,90                     | 3,1                  | 40,86                        |

Fonte: elaborado pelo autor. Valores ilustrativos, calculados com CAPEX de R\$ 500.000,00, L0 de 60.000 h, 4.000 h de operação por ano e ρ = 4,9 (a partir de Parache et al., 2022).

**6.5.4 Como ler esses números sem se enganar**

Todos os valores acima são exemplos. O f_h será tratado como cenário e não como dado, e o r virá da simulação. Se o conversor da planta já tem pouco ripple, o f_h fica perto de zero e o módulo não tem o que melhorar (na fórmula, d já é 1), ou seja, ele só faz sentido onde há exposição real ao ripple nocivo.

O valor da economia também serve como limite para o custo do módulo: se o banco, as chaves, o conversor e o controlador custarem mais do que a economia somada ao longo da vida do equipamento, o módulo não se paga. Esse tempo para o investimento se pagar (payback, em inglês) também será calculado depois.

> **PRECISA SER SIMULADO:** O custo do módulo (banco, chaves, conversor e controlador) e o tempo de retorno do investimento. Só podem ser calculados depois de definir o dimensionamento na simulação.

Outro cuidado é a extrapolação. As taxas de Parache et al. (2022) vêm de células pequenas e de 3.000 horas, e usá-las num equipamento industrial de 60.000 horas é incerto (ver Seção 5.3.3). A hipótese de desgaste constante também não está comprovada. Por isso a economia será apresentada em faixas, com análise de sensibilidade, e nunca como um número único. Por fim, o CAPEX do exemplo é o do equipamento inteiro, por simplicidade. Na prática, o que se troca no fim da vida é o stack (o conjunto de células empilhadas), que é só uma parte do custo total, e a análise será refinada se houver dado confiável.

6.6 LIMITAÇÕES ASSUMIDAS

O trabalho tem limites que precisam ficar claros. Não há validação experimental, então os resultados valem para o modelo e para os parâmetros adotados. O rótulo de dano das classes diferentes da triangular de 10 kHz é uma hipótese de trabalho. O modelo elétrico é linear e simplificado, com ESR, capacitância e indutância parasita, sem considerar temperatura nem o quanto o supercapacitor está carregado. O desgaste do eletrolisador não é simulado fisicamente, e sim estimado por uma relação simples, calibrada com os números publicados por Parache et al. (2022). Por fim, a variação da radiação solar e o mercado de energia ficam fora do escopo.

**7 RECURSOS**

Esta seção lista o que será necessário para executar o trabalho. Como a pesquisa é toda feita no computador, os custos diretos são baixos, e o principal investimento é o tempo de estudo e de orientação.

7.1 RECURSOS DE SOFTWARE

Toda a simulação será escrita em Python 3, com ferramentas gratuitas e de código aberto (qualquer pessoa pode usar e ver o código), o que elimina custo de licença. A biblioteca NumPy faz os cálculos com números, gera os sinais e organiza os dados em vetores. A SciPy fornece a onda triangular, o janelamento e as funções de processamento de sinais. O scikit-learn tem o SVM, a floresta aleatória, a padronização, a busca em grade e as medidas de avaliação. O Matplotlib desenha os gráficos de sinais, espectros, matrizes de confusão e comparações antes e depois, e o Pandas organiza os dados e os resultados em tabelas.

O código e as explicações ficam juntos em notebooks Jupyter, que são documentos onde se escreve código, vê os resultados e escreve comentários no mesmo lugar. O Git, com o GitHub, guarda as versões do código, permite voltar atrás e mostrar a evolução do trabalho à orientadora. Para o texto será usado o Word ou equivalente, com formatação ABNT, e um gerenciador de referências gratuito, como o Zotero, para organizar os artigos lidos e montar a lista de referências.

7.2 RECURSOS DE HARDWARE E INFRAESTRUTURA

O trabalho usa um computador pessoal que o autor já tem. Ele é suficiente porque a simulação é leve: 10.000 janelas de 10.000 medidas e o treinamento de um SVM rodam em minutos num computador comum. Também será preciso acesso à internet, para ler artigos e a documentação das bibliotecas, e um armazenamento gratuito na nuvem para cópias de segurança do código e do texto. Como apoio, o autor conta com a biblioteca e o laboratório de informática do IFRN Campus João Câmara, caso precise de outro equipamento.

7.3 RECURSOS DE INFORMAÇÃO

A fonte principal de artigos complementares será o Portal de Periódicos da CAPES, que pode ser acessado pela rede do IFRN. Os trabalhos centrais já estão escolhidos: Parache et al. (2022) sobre o desgaste causado pelo ripple, Şahin, Blaabjerg e Sangwongwanich (2022) e Santhosh e Cvelbar (2024) sobre supercapacitores, Singh (2020) sobre classificação, e Wallnöfer-Ogris et al. (2024), Carmo et al. (2013) e Shiva Kumar e Himabindu (2019) sobre eletrólise PEM.

Entram também a Lei nº 14.948/2024 e o relatório da IRENA (2020), para o contexto do hidrogênio verde, e as informações públicas sobre as plantas piloto da EDP, da Petrobras e da Unigel. Para os parâmetros do modelo, serão usadas fichas técnicas (datasheets) de fabricantes de supercapacitores, que trazem valores reais de capacitância, ESR, ESL e limites de tensão e corrente. A formatação seguirá o guia de normalização do IFRN e as normas da ABNT (NBR 15287 e NBR 6023).

7.4 RECURSOS HUMANOS

O autor é responsável pelo estudo, pela programação, pela simulação e pela escrita. A professora orientadora acompanha o trabalho de tempos em tempos, valida as escolhas de método e revisa o texto. Os professores da área de Eletrotécnica do campus ajudam em dúvidas pontuais de circuitos, eletrônica de potência e controle. Se a orientadora achar útil, pode haver também uma coorientação, ou uma consulta a um professor de computação ou matemática, para a parte de aprendizado de máquina e estatística.

7.5 RECURSOS FINANCEIROS

O trabalho foi planejado para ter custo direto praticamente zero, o que o torna viável sem financiamento. A Tabela 4 resume os recursos e os custos estimados.

Tabela 4 – Resumo dos recursos e custos estimados

| **Recurso**              | **Descrição**                                                        | **Origem**           | **Custo (R\$)** |
|--------------------------|----------------------------------------------------------------------|----------------------|-----------------|
| Software                 | Python, NumPy, SciPy, scikit-learn, Matplotlib, Pandas, Jupyter, Git | Código aberto        | 0,00            |
| Equipamento              | Computador pessoal                                                   | Já disponível        | 0,00            |
| Acesso à literatura      | Portal de Periódicos CAPES e artigos de acesso aberto                | IFRN                 | 0,00            |
| Fichas técnicas          | Datasheets de supercapacitores e conversores                         | Sites de fabricantes | 0,00            |
| Orientação               | Reuniões com a orientadora e professores                             | IFRN                 | 0,00            |
| Impressão e encadernação | Cópias do trabalho para a banca, se exigidas                         | Do autor             | A definir       |
| Total estimado (direto)  |                                                                      |                      | 0,00            |

Fonte: elaborado pelo autor.

7.6 ORGANIZAÇÃO DO TRABALHO E REPRODUTIBILIDADE

Reprodutibilidade quer dizer que outra pessoa consegue repetir o trabalho e chegar aos mesmos resultados. Para isso, o código será organizado em pastas separadas para dados, geradores de sinal, classificador, modelo elétrico, economia e notebooks de resultados, com um arquivo de instruções explicando como instalar as bibliotecas e rodar tudo. As sementes aleatórias serão registradas e os parâmetros da simulação ficarão num único arquivo de configuração. Assim, qualquer mudança de hipótese, como o valor do ESR, é feita num só lugar, e todos os resultados são recalculados.

**REFERÊNCIAS**

BRASIL. Lei nº 14.948, de 2 de agosto de 2024. Institui o marco legal do hidrogênio de baixa emissão de carbono. Diário Oficial da União, Brasília, DF, 2 ago. 2024. Disponível em: \<https://www.planalto.gov.br/ccivil_03/\_ato2023-2026/2024/lei/l14948.htm\>. Acesso em: 08 out. 2026.

CARMO, Marcelo et al. A comprehensive review on PEM water electrolysis. International Journal of Hydrogen Energy, v. 38, n. 12, p. 4901-4934, 2013. Disponível em: \<https://doi.org/10.1016/j.ijhydene.2013.01.151\>. Acesso em: 01 out. 2026.

EDP. EDP produz a primeira molécula de hidrogénio verde no Brasil. 2022. Disponível em: \<https://www.edp.com/pt-pt/noticias/edp-produz-a-primeira-molecula-de-hidrogenio-verde-no-brasil\>. Acesso em: 09 set. 2026.

IRENA. Green hydrogen cost reduction: scaling up electrolysers to meet the 1.5°C climate goal. Abu Dhabi: International Renewable Energy Agency, 2020. Disponível em: \<https://www.irena.org/publications/2020/Dec/Green-hydrogen-cost-reduction\>. Acesso em: 08 out. 2026.

MILLER, John R.; OUTLAW, R. A.; HOLLOWAY, B. C. Graphene double-layer capacitor with ac line-filtering performance. Science, v. 329, n. 5999, p. 1637-1639, 2010. Disponível em: \<https://doi.org/10.1126/science.1194372\>. Acesso em: 08 out. 2026.

PARACHE, François et al. Impact of power converter current ripple on the degradation of PEM electrolyzer performances. Membranes, v. 12, n. 2, art. 109, 2022. Disponível em: \<https://doi.org/10.3390/membranes12020109\>. Acesso em: 09 set. 2026.

PETROBRAS. Petrobras vai construir sua primeira planta para produção de hidrogênio renovável. 2024. Disponível em: \<https://agencia.petrobras.com.br/w/inovacao/petrobras-vai-construir-sua-primeira-planta-para-producao-de-hidrogenio-renovavel\>. Acesso em: 09 set. 2026.

ŞAHIN, Mustafa Ergin; BLAABJERG, Frede; SANGWONGWANICH, Ariya. A comprehensive review on supercapacitor applications and developments. Energies, v. 15, n. 3, art. 674, 2022. Disponível em: \<https://doi.org/10.3390/en15030674\>. Acesso em: 01 out. 2026.

SANTHOSH, Neelakandan M.; CVELBAR, Uros. Carbon nanostructures for high-frequency line-filtering supercapacitors. Frontiers in Nanotechnology, v. 6, art. 1463972, 2024. Disponível em: \<https://doi.org/10.3389/fnano.2024.1463972\>. Acesso em: 08 out. 2026.

SHIVA KUMAR, S.; HIMABINDU, V. Hydrogen production by PEM water electrolysis: a review. Materials Science for Energy Technologies, v. 2, n. 3, p. 442-454, 2019. Disponível em: \<https://doi.org/10.1016/j.mset.2019.03.002\>. Acesso em: 08 out. 2026.

SINGH, Utkarsh. A research review on detection and classification of power quality disturbances caused by integration of renewable energy sources. arXiv, 2020. Disponível em: \<https://arxiv.org/abs/2009.11426\>. Acesso em: 01 out. 2026.

UNIGEL. Unigel anuncia novos investimentos em seu projeto de hidrogênio verde em Camaçari. 2022. Disponível em: \<https://coficpolo.com.br/noticia.php?n=442\>. Acesso em: 09 set. 2026.

WALLNÖFER-OGRIS, Eva et al. A review on understanding and identifying degradation mechanisms in PEM water electrolysis cells: insights for stack application, development, and research. International Journal of Hydrogen Energy, v. 65, p. 381-397, 2024. Disponível em: \<https://doi.org/10.1016/j.ijhydene.2024.04.017\>. Acesso em: 08 out. 2026.
