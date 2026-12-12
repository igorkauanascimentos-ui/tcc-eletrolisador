# Pesquisa pendente

Written for: uso do Igor, para fechar o TCC. Versão parcial. Será completada no fim do brainstorm.

## Pendências já marcadas pelo Igor

1. **Unidade da HFR no Parache et al. (2022).** Valor citado: 10,8 µΩ por hora contra 5 µΩ por hora. Confirmar se é mΩ·cm² ou outra unidade. Por que importa: se a unidade estiver errada, a taxa de desgaste e ρ mudam, e todo o cálculo econômico muda. Onde: artigo em Membranes 12(2):109, tabelas e figuras de HFR. Igor vai conferir e informar.

## Dados da planta de referência (EDP, Pecém)

2. **Configuração real do stack da EDP:** número de células, número de módulos, tensão do stack e área ativa. Por que importa: define N e m, que mudam a tensão do banco. Onde: apresentação completa da EDP, relatórios do projeto de Pecém, pedido à EDP ou à Hytron (fornecedora do eletrolisador).
3. **Conferir os dados da apresentação da EDP** (1,25 MW, 22,3 kg/h, 250 Nm³/h, 40 barg, 3 MWp). Por que importa: é a base do texto. Onde: https://gesel.ie.ufrj.br/wp-content/uploads/2023/09/cayo_edp.pdf. Citar no formato ABNT.

## Parâmetros de estimativa (config.py)

4. **HFR por área de um stack PEM.** Por que importa: define Zel em 10 kHz, que decide a fração de ripple removida. Onde: Carmo et al. (2013); Shiva Kumar e Himabindu (2019); Wallnöfer-Ogris et al. (2024). Observação: a HFR normalmente é medida em 1 kHz, não em 10 kHz.
5. **Densidade de corrente típica de PEM industrial.** Por que importa: define a corrente por célula e, com ela, o número de células. Onde: Carmo et al. (2013), Shiva Kumar e Himabindu (2019).
6. **Tensão por célula em operação.** Por que importa: define a tensão do stack. Onde: Carmo et al. (2013), que já traz faixa de 1,8 a 2,0 V. Confirmar a faixa no texto.
7. **Indutância de cabos e barramentos.** Por que importa: a indutância da ligação domina Zel em 10 kHz. Onde: normas ou manuais de cabos e barramentos de CC. Pesquisar valor típico por metro.

## Supercapacitores (banco)

8. **Ficha técnica de uma célula de 3.000 F, 2,7 V:** capacitância, ESR, ESL, tensão máxima, corrente de pico e massa. Por que importa: todo o dimensionamento depende disso. Onde: datasheets de Maxwell, Skeleton, Nichicon, Panasonic ou Eaton, e lojas como Digi-Key, Mouser ou Newark.
9. **ESR e ESL em função da frequência.** Por que importa: o ESR usado é de 1 kHz ou de 10 kHz? Onde: curvas de impedância nos datasheets; Santhosh e Cvelbar (2024), após conferir o texto.
10. **Preço de uma célula de 3.000 F e de um banco completo.** Por que importa: o custo do banco hoje é estimativa de US$ 50 a 300 por célula, sem fonte. Onde: distribuidores e cotação de fabricante. Pedir também a cotação no Brasil.
11. **Câmbio de referência.** Por que importa: converte o custo para reais. Onde: Banco Central do Brasil, cotação de data fixa, citada no texto.

## Custos e vida útil

12. **Custo de capital (CAPEX) de um eletrolisador PEM de MW em US$/kW.** Por que importa: o exemplo antigo de R$ 500 mil para 10 kW não serve mais. Onde: IRENA (2020); relatórios da IEA sobre hidrogênio; relatórios do NREL ou do DOE.
13. **Vida nominal do stack (L0 = 60.000 h).** Por que importa: entra na fórmula L = L0/d. Onde: fabricantes de stack e IRENA (2020). Se não houver fonte, marcar como hipótese.
14. **Horas de operação por ano (4.000 h).** Por que importa: converte horas em anos e custo por hora. Onde: fator de capacidade solar de Pecém, em CRESESB ou no Atlas Brasileiro de Energia Solar. Observação: a variação de nuvens continua fora do escopo.
15. **Porcentagem do custo do hidrogênio que é eletricidade (60% a 80%).** Por que importa: o texto usa esse número na seção 2 sem citação. Onde: IRENA (2020), Carmo et al. (2013).

## Degradação e ripple

16. **Buitendach et al. (2021).** Citado por Parache et al. (2022) como trabalho que liga ripple a aumento de consumo. Por que importa: a literatura não está consolidada, e o TCC precisa dizer isso. Onde: ler o artigo original, não só a citação.
17. **Amplitude típica de ripple de conversores buck para eletrolisador.** Por que importa: o texto usa de 2% a 20% sem fonte. Onde: artigos de eletrônica de potência para eletrolisadores; Parache et al. (2022) na introdução.
18. **Amplitude do ripple usada no ensaio de Parache.** Por que importa: ρ depende dela. Se o ensaio usou outra amplitude, o ρ não vale para o caso geral. Onde: seção experimental do artigo.
19. **Referência sem ripple no ensaio de Parache.** Confirmar se os 19,7 µV/h vêm de corrente contínua pura ou de ripple pequeno.

## Classificação e métodos

20. **Dois artigos de classificação de qualidade de energia com SVM** para comparar com Singh (2020). Por que importa: Singh é um preprint do arXiv, então o TCC precisa de mais uma base. Onde: IEEE Xplore, Portal de Periódicos CAPES.
21. **Registro da busca do "equivalente brasileiro".** Por que importa: a frase "não foi identificado equivalente" precisa de método. Onde: registrar bases, termos e data no próprio TCC.

## Fontes do texto

22. **Lei 14.948/2024, limite de 7 kg de CO2 equivalente por kg de H2.** Confirmar o artigo no texto oficial do Planalto antes da defesa.
23. **Unigel.** A referência atual aponta para um portal regional (coficpolo.com.br). Trocar por comunicado ou fonte primária da empresa.
24. **Petrobras, Alto do Rodrigues (2 MW, 2,5 MWp).** Confirmar os dados na fonte oficial. Usado só como contexto.

## Decisões com a orientadora

25. **Objetivo c (modo de corrente mínima).** Depende de confirmação da orientadora. No código, fica como opção.

## Perfil de potência e ripple (item 12 das anotações)

26. **Perfil horário de irradiância de Pecém (céu limpo, um dia típico por mês).** Por que importa: o formato da curva decide quando o ripple relativo passa do limite. Onde: NASA POWER (dados horários globais, gratuitos), Atlas Brasileiro de Energia Solar (CRESESB) e SunData/INPE. Verificar qual tem resolução horária para o Ceará e citar a fonte.
27. **Conversão de irradiância em potência do campo solar de 3 MWp.** Por que importa: o perfil de potência é o que entra no ripple. Onde: relatórios de dimensionamento de usinas, ou modelo simples de PV com eficiência de inversor. Definir a eficiência usada e citar a fonte.
28. **Frequência de chaveamento do conversor da planta.** Por que importa: entra na fórmula do ripple. O TCC usa 10 kHz, mas isso veio do ensaio de Parache, não da planta. Onde: documentação do conversor, ou estimativa com citação de conversores buck para eletrolisador.
29. **Indutância L do conversor.** Por que importa: define a amplitude do ripple. Não é pública. Onde: estimativa a partir de conversores comparáveis de potência e tensão semelhantes. Marcar como estimativa no config.py.
30. **Potência mínima de operação do stack PEM** (abaixo da qual ele desliga). Por que importa: define a faixa em que o ripple relativo é alto e o stack deixa de operar. Onde: fabricantes de stack e revisões de Carmo et al. (2013) sobre operação com carga variável.
31. **Modo descontínuo do buck em potência baixa.** Por que importa: a fórmula de ΔI deixa de valer nesse caso. Onde: livros de eletrônica de potência, como Erickson e Maksimović, ou artigos de conversores buck com carga leve.
32. **Pré-carga e surto em contatores de CC de MW.** Por que importa: define a energia dissipada por manobra. Onde: manuais de inversores e de contatores de CC de grande porte.

## Cadeia de medição e banco em espera (anotações, seção 7)

33. **Sensor de corrente efeito Hall de 100 a 200 kHz:** banda, ruído RMS e erro de ganho. Por que importa: o ruído do sensor é da mesma ordem do ripple de 2%. Onde: datasheets de sensores Hall de alta banda (LEM, Allegro, Tamura), com a folha de dados do modelo escolhido.
34. **ADC externo de 16 bits e 200 kSPS para o protótipo.** Por que importa: a razão H3/H1 precisa de 14 a 16 bits. Onde: datasheets de AD7606 e ADS8688, e outras famílias similares. Conferir ENOB, não só o número de bits.
35. **ADC e processamento do ESP32.** Por que importa: confirma o veredito provisório (só com ADC externo). Onde: datasheet do ESP32 (taxa de amostragem e ENOB do ADC interno) e a biblioteca ESP-DSP para o tempo da FFT. Medir no hardware quando houver placa.
36. **Corrente de fuga por célula de 3.000 F.** Por que importa: define a perda contínua do banco em espera. Onde: datasheets de supercapacitores, na seção de corrente de fuga ou de autodescarga.
37. **Indutância do cabo de potência de 4 kA.** Por que importa: define L_caminho, que faz o banco desviar o ripple. Onde: catálogos de cabos de potência e de barramentos de CC, com indutância por metro.
38. **Capacitor de filme de 1 mF em 70 V e indutor de 2,5 a 100 µH para 4 kA.** Por que importa: são o filtro convencional da comparação (seção 7.3). Onde: catálogos de capacitores de filme de potência (ESR e ESL em 10 kHz) e de indutores de potência. Pesquisar custo, volume e perda.
39. **Modelo do conversor.** Decidido: tensão chaveada atrás do indutor, com fonte de corrente ideal como verificação. Onde: livros de eletrônica de potência (Erickson e Maksimović) para o modelo do buck.

## Atuadores, validação e conversa com a orientadora

40. **Instalar e conferir o ngspice** (e, se quiser, o LTspice). Por que importa: valida um caso no tempo. Onde: site oficial do ngspice e da Analog Devices (LTspice). Conferir a versão e a licença.
41. **Capacitores de filme de potência:** ESR, ESL, capacitância por volume e preço, em 70 a 100 V. Por que importa: é o atuador 2 e entra no híbrido. Onde: catálogos de fabricantes de capacitores de filme de potência para CC.
42. **Indutor de potência de 4 kA:** indutância, resistência CC, tamanho e preço. Por que importa: é o atuador 3, e a banca vai perguntar sobre o indutor sozinho. Onde: catálogos de indutores de potência e artigos sobre filtros de saída de conversores de MW.
43. **Conversor bidirecional de potência para o filtro ativo:** perdas em vazio, rendimento, largura de banda e preço. Por que importa: é o atuador 5 e parte do 4. Onde: datasheets de conversores CC-CC bidirecionais de média potência.
44. **Desgaste de contatores e chaves de CC por número de manobras.** Por que importa: define o custo por manobra do critério de seleção. Onde: datasheets de contatores de CC e normas de endurança elétrica.
45. **Valor do indutor do buck da planta (L_buck).** Por que importa: define Z_L no modelo. Não é público. Onde: estimativa a partir de conversores comparáveis, marcada como estimativa.
46. **Prazo de entrega e defesa do TCC.** Por que importa: define o que é obrigatório e o que é opcional no plano. Onde: calendário do curso ou orientadora.
47. **Conversa com a orientadora:** mudança de centro (módulo de classificação e decisão com atuadores trocáveis), título e objetivo geral.

## Itens surgidos na implementação (20/11/2026)

48. **Limite de dano real (ripple pico a pico a partir do qual há dano).** Por que importa: o f_h da simulação vai de 21,4% (limite de 5%) a 0,6% (limite de 15%) e a 0% (limite de 20%), e todo o ganho econômico depende dele. Também decide se a resolução do ADC importa (com limite de 10% ela quase não importa). Onde: seção experimental de Parache et al. (2022), que diz qual amplitude de ripple foi usada no ensaio; Buitendach et al. (2021).
49. **Perfil real de irradiância de Pecém**, para substituir o perfil simplificado. Por que importa: o formato das rampas do nascer e do pôr do sol define f_h. Como usar: salvar em `dados/perfil_solar_pecem.csv` (colunas `hora,potencia_pu`), e o código passa a usá-lo.
50. **Custo e desgaste por manobra de contatores de CC** (a simulação usa R$ 1 por manobra, estimativa). Por que importa: decide se a ligação seletiva compensa para o supercapacitor e o filme (hoje a diferença vem só desse custo). Onde: datasheets de contatores de CC (endurança elétrica) e preço.
51. **Corrente de ripple suportada por capacitores de filme de potência.** Por que importa: o volume do filme foi estimado por energia, e a corrente de ripple (cerca de 300 A eficaz no pior caso) pode exigir bem mais volume. Onde: datasheets (corrente eficaz máxima por capacitor em 10 kHz).
52. **Correlação temporal dos erros de classificação.** Por que importa: a simulação do dia sorteia os erros de forma independente entre janelas, o que pode superestimar a persistência. Onde: só com sinais reais medidos ou com um modelo de ruído mais fiel do sensor; usar `simulacao/dados_externos.py` quando houver CSV.
53. **Mudança de frequência de chaveamento.** Por que importa: como o ripple varia com 1/(L·f), mudar f reduziria o ripple, mas muda a frequência da classe nociva, e só há dado experimental em 10 kHz. Onde: Parache et al. (2022) e literatura de ripple em frequências diferentes.
54. **Versão 0 (`motor_simulacao_v0.zip`).** Não foi encontrada. Por que importa: o Igor quer explicar cada arquivo na banca, e o rascunho cita os 58% da versão 0 sem tê-la executado. Colocar o zip na pasta do projeto.

## Itens surgidos no novo foco (22/11/2026)

55. **Critério de fim de vida do capacitor de filme (5% de perda de capacitância).** Por que importa: define os limites de aviso (97%) e de troca (95%). Onde: Wang e Blaabjerg (IEEE Transactions on Industry Applications, 2014), artigo ESREL SRA-E 2025 P7728 e o datasheet do capacitor escolhido. Não encontrei uma norma que fixe o número. Conferir o trecho exato.
56. **Velocidade e forma do envelhecimento do capacitor de filme em 10 kHz, com a temperatura de Pecém.** Por que importa: T_EOL_ANOS = 5, expoente 2 e a varredura de 3 a 10 anos são estimativas sem fonte, e o valor do aviso (R$ 1 mil a 129 mil por ano) depende disso. Onde: datasheets (vida em horas por temperatura e tensão), artigos de confiabilidade de capacitores de filme.
57. **Chen et al. (2022), Applied Sciences 12(4), 1906.** Por que importa: o texto cita a meta de ripple abaixo de 5% para eletrolisadores. Onde: o artigo (acesso aberto, MDPI). Conferir a página e o trecho. A busca que fiz confirmou o título, os autores e o DOI (10.3390/app12041906), mas não trouxe o trecho sobre a meta.
58. **Preço, banda e saída dos sensores de corrente de 4 kA** (a lista de materiais usa R$ 12.000 cada, estimativa, classe do LEM IT 4000-S). Por que importa: são cerca de 90% do custo do módulo (PRECO_MODULO_BRL = 28.000). Onde: cotação com distribuidores e o datasheet (banda de pelo menos 50 kHz, ruído, deriva). Avaliar a alternativa de medir só o ripple com bobina flexível.
59. **Preço do hidrogênio verde no Brasil (R$ 22/kg, estimativa).** Por que importa: define o custo de esperar no sol fraco (Resultados 7.14). Onde: relatórios de preço de H2 verde (EPE, GESEL/UFRJ).
60. **Dano de ripple com corrente baixa (modo mínimo).** Por que importa: DANO_NO_MODO_MINIMO = 0,5 é hipótese sem dado. Parache et al. (2022) não testaram. Onde: literatura de degradação de PEM em carga parcial com ripple.
61. **Impedância do stack e do cabo em 10 kHz, ESR e ESL do filtro.** Por que importa: definem a razão de atenuação, a ressonância (filtro quase sem capacitância amplifica o ripple) e o erro de estimativa (± 20% assumido). Onde: medição de impedância (EIS) do stack e datasheets do capacitor.
62. **Horas em espera envelhecem o stack?** Por que importa: a simulação conta as horas em espera como horas de vida (conservador). Se o stack parado envelhecer menos, a espera vale ainda mais. Onde: literatura de degradação em partidas, paradas e espera de PEM.
63. **Interface do controle da planta para o comando de espera e de modo mínimo.** Por que importa: o módulo só pede, quem decide é o controle da planta. Onde: documentação do fornecedor do eletrolisador ou da EDP.
64. **Circularidade do rótulo de dano.** Por que importa: o Goertzel mede a mesma grandeza que define o rótulo "nocivo" (amplitude de 10 kHz). Para testar se a IA tem alguma utilidade é preciso um rótulo de dano independente (por exemplo, outros padrões de ripple com dano medido). Onde: Parache et al. (2022) e novos ensaios.
65. **Teste do firmware em um ESP32 real.** Por que importa: leitura dos dois ADCs a 200 kHz em interrupção, tempo do Goertzel (banco de 25 frequências por amostra, cerca de 5 milhões de multiplicações por segundo por canal) e o Wi-Fi não foram testados. Onde: bancada, com a placa e os ADS8860.
66. **Teste do aplicativo em celular real** e do caminho MQTT para WebSocket. Por que importa: só foi visto em navegador de computador. Onde: bancada.
