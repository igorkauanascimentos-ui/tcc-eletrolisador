# Plano de implementação (RASCUNHO, aguardando aprovação do Igor)

Written for: Igor Kauã, para aprovar antes de qualquer código. Nenhum código de simulação existe ainda. Nenhum número deste plano saiu de simulação: vêm de contas à mão em `docs/anotacoes_brainstorm.md` e são exemplos.

## 0. Escopo desta entrega (mínimo que fecha o TCC) e opcionais

**Aprovado pelo Igor em 20/11/2026.** Sem prazo definido, a meta é terminar o quanto antes e deixar tudo pronto para a orientadora. Onde falta dado real, usa-se estimativa da literatura, marcada como estimativa no `config.py`. Os itens do `docs/pesquisa_pendente.md` serão resolvidos depois, trocando só os valores.

**Entra agora:**
- classificador com validação honesta (3 classificadores, validação deixando de fora faixas de potência) e cadeia de medição;
- modelo do conversor (tensão chaveada, no domínio da frequência), com a fonte de corrente ideal como verificação e um caso validado no tempo;
- atuadores 1, 2 e 3: supercapacitor passivo, capacitor de filme e filtro com indutor, nos modos **sempre ligado** e **seletivo**;
- perfil solar de um dia, ripple pelo ponto de operação e eventos nocivos;
- máquina de estados, cobertura, manobras e duração de eventos;
- economia, figuras, tabelas e `resultados.json`;
- `docs/resultados_rascunho.md` e `docs/correcoes_tcc.md`.

**Ordem de execução (cada etapa só começa depois de os testes da anterior passarem):**
a) `config.py` e modelo do conversor, com os testes dos casos limites;
b) atuadores 1, 2 e 3 e a comparação de remoção de ripple, perdas e custo;
c) perfil solar de um dia, ripple pelo ponto de operação e eventos nocivos;
d) sinais pelo modelo do buck, cadeia de medição e os 3 classificadores, com validação por faixa de potência;
e) máquina de estados, modos sempre ligado e seletivo, cobertura e manobras;
f) economia;
g) figuras, tabelas e `resultados.json`.

**Opcionais (fora desta entrega, nada disto é implementado agora):**
1. Atuador 4 (híbrido: filme para 10 kHz mais supercapacitor atrás de conversor para eventos lentos).
2. Atuador 5 (filtro ativo, conversor bidirecional, com varredura de fbw).
3. Validação do mesmo caso em ngspice ou LTspice (a validação no tempo desta entrega é feita em Python, por um método independente do modelo em frequência).
4. Modo de corrente mínima (objetivo c) atuando sobre o stack. Nesta entrega só se registra o evento, sem alterar a corrente.
5. Perfil solar real de Pecém (hoje: perfil simplificado de céu limpo).
6. Teste com sinais reais (`dados_externos.py` existe como esqueleto e roda com um CSV sintético).
7. Filtro convencional com capacitor em derivação (nesta entrega: indutor em série, sem capacitor).
8. Varredura do limite de dano e da persistência N e M além dos valores base.
9. Páginas 3D (E13).

## 1. Objetivo e mudança de centro

O centro do trabalho passa a ser **o módulo que classifica o ripple com IA e decide quando agir**. O banco de supercapacitores deixa de ser o foco e vira um dos **atuadores possíveis**. Os atuadores são trocáveis no código e comparados com as mesmas métricas.

**Esta mudança precisa ser conversada com a orientadora antes de ser adotada no texto.** Ela pode mexer no título, no objetivo geral e no objetivo específico d. Até a conversa, o código segue o plano, e o texto do TCC não é alterado.

Planta de referência: piloto da EDP em Pecém (1,25 MW). Valores não públicos são estimativas no `config.py`, marcadas e varridas numa faixa.

## 2. Atuadores comparados (trocáveis no código)

| # | Atuador | Como age | Custo enquanto ligado |
|---|---|---|---|
| 1 | Banco de supercapacitores, modo passivo | Ramo de derivação R-L no nó, com banco em espera pré-carregado | Perda por ESR com ripple, fuga e balanceamento em espera |
| 2 | Banco de capacitores de filme, dimensionado para 10 kHz | Ramo de derivação com ESR e ESL baixos | Perdas baixas, desgaste da chave |
| 3 | Filtro convencional (indutor, com ou sem capacitor) | Indutor em série com o stack, ou indutor mais capacitor em derivação | Perda I² × R_dc e queda de tensão, se em série |
| 4 | Híbrido | Filme para o ripple de 10 kHz, mais supercapacitor atrás de conversor para eventos lentos | Filme: baixo. Conversor: perdas fixas |
| 5 | Filtro ativo (conversor bidirecional) | Fonte de corrente de compensação com banda fbw e ganho K | Perdas fixas do conversor ligado |

Cada atuador implementa a mesma interface: impedância em função da frequência (quando passivo), perdas, custo, volume, custo de manobra (surto, desgaste) e estado de espera.

Para cada atuador, a simulação mede: remoção do ripple, perdas, custo, volume e **se a ligação seletiva faz sentido**.

**Critério da ligação seletiva:** compensa quando
(custo por hora ligado × horas sem ripple nocivo) > (manobras × custo por manobra) + (cobertura perdida × custo do dano).

Hipóteses, a testar: o filme tende a funcionar melhor sempre ligado; o supercapacitor, o indutor em série com desvio e o ativo podem compensar com ligação seletiva. Nenhuma é resultado.

Matriz de cenários: cada atuador em dois modos (sempre ligado e seletivo), mais o cenário sem módulo. Combinações que não fazem sentido físico são removidas e justificadas.

## 3. Modelo do conversor e do circuito

- **Principal: domínio da frequência.** Onda quadrada da chave decomposta em harmônicas, e o circuito resolvido por impedâncias: fonte atrás de L_buck, e no nó o atuador em paralelo com o ramo do stack (L_cabo mais HFR). Detalhes e fórmulas em `docs/anotacoes_brainstorm.md`, seção 9.
- **Verificação:** a fonte de corrente ideal, como caso limite do modelo principal.
- **Validação no tempo, um caso:** o mesmo circuito num simulador de circuitos gratuito. Recomendação: **ngspice**, que roda em linha de comando e pode ser chamado pelo Python, o que torna a conferência reproduzível. **LTspice** (gratuito, com interface gráfica) como segunda conferência, para mostrar na banca. Compara-se a fundamental de 10 kHz e a 3ª harmônica com o modelo em frequência, dentro de uma tolerância definida no teste.
- Banco com L_banco e L_caminho separados. Reserva de energia nula no modo passivo.

## 4. Estrutura de pastas e arquivos (versão final)

```
tcc/
  CLAUDE.md
  README.md
  requirements.txt
  rodar.py                      roda tudo, com sementes fixas
  docs/
    tcc_projeto.md              texto do TCC (não alterar sem pedido)
    plano.md
    anotacoes_brainstorm.md
    pesquisa_pendente.md
  dados/
    perfil_solar_pecem.csv      com fonte citada
    corrente_medida_exemplo.csv modelo de arquivo para sinais reais (futuro)
  simulacao/
    config.py                   todos os valores, estimativas e sementes
    planta.py                   conta de Faraday, células, módulos, tensão do stack
    perfil_solar.py             perfil do dia e ponto de operação
    buck.py                     ripple e tensão chaveada em frequência
    sinais.py                   5 classes, formas de onda do buck, eventos
    medicao.py                  sensor (banda, ruído, ganho) e ADC (bits, taxa)
    features.py                 9 características
    classificador.py            SVM, floresta aleatória, regra por limiar
    validacao.py                faixas de potência não vistas e condições difíceis
    controle.py                 máquina de estados, persistência, histerese, modo mínimo opcional
    atuadores/
      base.py                   interface comum
      supercap_passivo.py
      filme.py
      indutor.py
      hibrido.py
      filtro_ativo.py
    cenarios.py                 matriz atuador × modo
    economia.py                 d, L, custo por hora, custo do atuador, payback
    dados_externos.py           lê CSV de corrente medida e roda o classificador
    exportar.py                 resultados.json e figuras
  validacao_spice/
    caso_base.cir               netlist do caso validado
    comparar.py                 compara com o modelo em frequência
  testes/
    test_*.py
  notebooks/
    01_planta_e_ripple.ipynb
    02_classificador.ipynb
    03_atuadores_e_cenarios.ipynb
    04_economia.ipynb
    05_figuras_do_tcc.ipynb
  resultados/
    resultados.json
    figuras/
  web/
    index.html                  página 3D (depois do JSON fechado)
```

## 5. Etapas, em ordem

Cada etapa entrega algo e tem um teste. Nenhuma começa sem a anterior passar.

**E0. Configuração e sementes.** Entrega: `config.py`, com estimativas marcadas e sementes. Teste: mesma semente dá o mesmo resultado duas vezes, e nenhum valor físico aparece fora do `config.py`.

**E1. Planta de referência.** Entrega: conta de Faraday da EDP, número de células, tensão do stack e corrente por célula, para m = 2, 4 e 8. Teste: reproduz 593 kA, cerca de 2,1 V por célula, 148 células e cerca de 70 V para m = 4.

**E2. Perfil solar e ripple.** Entrega: potência do dia (perfil de Pecém em céu limpo), ponto de operação do buck e ripple em pu a cada instante, com potência mínima do stack e detecção de modo descontínuo. Teste: a fórmula ΔI = V_saída × (1 − D) ÷ (L × f) confere com um buck simulado em passos de tempo. Em modo descontínuo, o código sinaliza em vez de usar a fórmula.

**E3. Gerador de sinais.** Entrega: 5 classes (estável, triangular 10 kHz, triangular 1 kHz, senoidal 300 Hz, misto 10 kHz + 120 Hz), com formas do buck, ruído, fase e frequência variados. Teste: a FFT mostra o pico em 10 kHz, a 3ª harmônica da triangular vale cerca de 1/9 da fundamental, e o fator de crista fica perto de 1,73.

**E4. Cadeia de medição.** Entrega: sensor (banda de 100 e 200 kHz, ruído, erro de ganho) e ADC externo (10, 12, 14 e 16 bits, taxa de amostragem). Teste: sensor e ADC ideais não alteram o sinal. Depois, cada efeito é aplicado isolado.

**E5. Características e classificadores.** Entrega: 9 características e os 3 classificadores. Teste: sinais ideais dão as características teóricas.

**E6. Validação honesta.** Entrega: treino e teste deixando de fora faixas inteiras de potência, com formas do buck, ruído e sinal misto. Placar principal: **vantagem sobre a regra por limiar nas condições difíceis**. O acerto absoluto é secundário. Teste: a faixa de teste nunca aparece no treino.

**E7. Modelo do circuito e do primeiro atuador.** Entrega: modelo em frequência e atuador 1 (supercapacitor passivo), com L_banco e L_caminho separados, espera pré-carregada, surto, perdas por ESR, fuga e balanceamento. Testes: os casos limites do modelo (L_buck muito grande e atuador sem efeito) e a **validação por ngspice de um caso**, dentro da tolerância definida.

**E8. Demais atuadores.** Entrega: atuadores 2, 3, 4 e 5, todos pela mesma interface. Teste: cada um, desligado, reproduz o cenário sem módulo. O filtro ativo com K = 0 não altera o sinal.

**E9. Máquina de estados e duração de eventos.** Entrega: persistência N e M, histerese e modo de corrente mínima opcional. Teste: sequências conhecidas produzem as transições esperadas, e a cobertura simulada confere com (D − atraso) ÷ D. Saída: cobertura em função da duração do evento, de 0,1 s a 3.600 s.

**E10. Cenários.** Entrega: matriz atuador × modo, com as mesmas métricas (remoção do ripple, perdas, custo, volume, cobertura, tempo ligado sem necessidade e manobras por dia). Teste: o cenário sem módulo tem remoção zero.

**E11. Economia.** Entrega: d, vida útil, custo por hora, custo do atuador e payback, em faixas, com sensibilidade (ripple proporcional, raiz ou quadrado). Teste: reproduz a Tabela 3 do TCC com os parâmetros antigos antes de usar os novos.

**E12. Exportação.** Entrega: `resultados.json` e figuras. Teste: o JSON valida contra o formato da seção 7.

**E13. Página 3D**, depois do JSON fechado, fora do Python.

**Em paralelo:** `dados_externos.py` lê um CSV de corrente medida e aplica o classificador. Teste: um CSV sintético pequeno passa por todo o caminho.

## 6. Figuras e tabelas do capítulo de Resultados

Todas dependem de simulação que ainda não rodou.

1. Figura 1: perfil de potência do dia e ripple relativo ao longo das horas, com a faixa nociva.
2. Figura 2: exemplo de janela de cada classe, no tempo e no espectro.
3. Figura 3: matriz de confusão dos 3 classificadores.
4. Figura 4: queda do desempenho por efeito da cadeia de medição.
5. Figura 5: vantagem sobre a regra simples em cada condição difícil.
6. Figura 6: remoção do ripple em função de L_caminho, L_banco e do número de strings.
7. Figura 7: modelo em frequência contra o caso do ngspice (fundamental e 3ª harmônica).
8. Figura 8: cobertura em função da duração do evento, com a curva analítica.
9. Figura 9: tempo ligado sem necessidade e manobras por dia, por atuador.
10. Figura 10: comparação dos 5 atuadores (remoção, perdas, custo, volume).
11. Figura 11: economia por atuador, em faixa, com sensibilidade.
12. Tabela 5: parâmetros estimados da planta e faixa varrida.
13. Tabela 6: métricas dos classificadores.
14. Tabela 7: por atuador, custo, volume, perdas e se a ligação seletiva compensa.
15. Tabela 8: vida útil e custo de capital por atuador.

## 7. Formato do resultados.json

```json
{
  "versao": "1",
  "gerado_em": "AAAA-MM-DD",
  "sementes": { "global": 0 },
  "aviso": "Valores marcados como estimativa não são medidos.",
  "planta": {
    "referencia": "EDP Pecém",
    "potencia_mw": 1.25,
    "modulos": 4,
    "celulas_por_modulo": 37,
    "tensao_stack_v": { "valor": 70.3, "tipo": "estimativa" }
  },
  "perfil_dia": [
    { "hora": 6.0, "potencia_pu": 0.0, "ripple_pu": 0.0, "regime": "desligado|continuo|descontinuo" }
  ],
  "classificador": {
    "metricas": { "svm": {}, "floresta": {}, "limiar": {} },
    "condicoes_dificeis": [ { "nome": "faixa_nao_vista", "vantagem_sobre_limiar": 0.0 } ],
    "cadeia_medicao": [ { "efeito": "adc_bits", "valor": 12, "desempenho": 0.0 } ]
  },
  "atuadores": [
    {
      "nome": "supercap_passivo",
      "modo": "seletivo|sempre_ligado",
      "remocao_ripple": 0.0,
      "perdas_w": 0.0,
      "custo_brl": { "min": 0.0, "max": 0.0 },
      "volume_m3": { "min": 0.0, "max": 0.0 },
      "surto_a": 0.0,
      "perda_espera_w": 0.0,
      "cobertura_por_duracao": [ { "duracao_s": 1.0, "cobertura": 0.0 } ],
      "tempo_ligado_sem_necessidade_h": 0.0,
      "manobras_por_dia": 0,
      "selecao_compensa": null
    }
  ],
  "validacao_spice": { "caso": "base", "erro_fundamental": 0.0, "erro_3a_harmonica": 0.0 },
  "economia": {
    "rho": 4.904,
    "faixas": [ { "atuador": "supercap_passivo", "vida_anos": { "min": 0.0, "max": 0.0 } } ]
  }
}
```

Todos os valores numéricos são esqueleto. Nenhum é resultado.

## 8. Conversa com a orientadora e seções do TCC afetadas

**Pontos para levar à orientadora:**
1. O foco passa do banco de supercapacitores para o módulo que classifica o ripple e decide quando agir, com vários atuadores.
2. Isso pode exigir trocar o título e o objetivo geral.
3. O objetivo específico c (corrente mínima) continua dependendo dela.
4. A decisão sobre manter ou retirar o híbrido e o filtro ativo, conforme o prazo.

**Seções do TCC afetadas pela mudança de centro:**
- Capa: título.
- 3.1 Objetivo geral: hoje fala em acionar um banco de supercapacitores.
- 3.2 Objetivos específicos b, c, d e e: o d cita só o banco.
- 4 Justificativa: o segundo parágrafo descreve o banco.
- 5.4 Supercapacitores: perde peso. Entram capacitores de filme, indutores e filtro ativo.
- 5.5.1, 5.5.2 e 5.5.3: a ideia do projeto, os dois jeitos e as perguntas abertas.
- 6.1: descrição dos cinco blocos.
- 6.4.1 a 6.4.3: lógica, modelo elétrico e dimensionamento.
- 6.5: custo do módulo passa a depender do atuador.
- 6.6 Limitações: acrescentar o modelo de conversor e a comparação.
- 7.3 Recursos de informação: fichas técnicas de filme, indutores e simulador de circuitos.
- Referências: acrescentar fontes de filme, indutores, ngspice ou LTspice e a EDP.

**Outras correções do TCC** (itens C1 a C19) estão em `docs/anotacoes_brainstorm.md`, seção 5. Itens acrescentados por este plano:
- **C20.** O banco não é filtro LC clássico em 10 kHz: a impedância é dominada por ESR e ESL.
- **C21.** Escrever o modelo do conversor (tensão chaveada atrás do indutor, com a fonte de corrente como caso limite).
- **C22.** Incluir banco em espera, pré-carga e surto.
- **C23.** Incluir a cadeia de medição e o placar de vantagem sobre a regra simples.
- **C24.** O ripple varia com o ponto de operação ao longo do dia.
- **C25.** Ligar o objetivo c ao ripple relativo em potência baixa e à potência mínima do stack.
- **C26.** Comparação com o indutor: o ripple varia com 1 ÷ (L × f), e a banca vai perguntar sobre o indutor sozinho.

## 9. Riscos e decisões abertas

1. **Escopo:** cinco atuadores, dois modos, classificador, medição e validação em simulador de circuitos formam muito trabalho. O prazo ainda não foi informado. Sem ele, não dá para decidir o que é obrigatório e o que é opcional.
2. Valores de N, M e dos limites ficam para a varredura da simulação.
3. Objetivo c depende da orientadora.
4. Unidade da HFR no Parache: o Igor vai conferir.
5. Fonte do perfil solar: NASA POWER, CRESESB ou SunData.
6. O banco de supercapacitores pode não ganhar nem do filme nem do indutor. Se isso acontecer, a conclusão é válida e será relatada. (Nas estimativas adotadas, foi o que aconteceu: ver `docs/resultados_rascunho.md`.)

## 10. Registro da implementação (20/11/2026)

**Situação:** as etapas a a g do escopo mínimo foram concluídas, e os testes de cada etapa passam (77 testes, `python -m pytest testes`). `python rodar.py` gera `resultados/resultados.json`, 10 tabelas e 11 figuras. Os rascunhos `docs/resultados_rascunho.md` e `docs/correcoes_tcc.md` estão escritos. O `motor_simulacao_v0.zip` não foi encontrado, então a versão 0 não foi lida nem executada.

**Escolhas feitas durante a implementação (registradas porque o Igor pediu para seguir sem perguntar):**
1. **Perfil solar:** modelo simplificado de céu limpo (seno elevado a 1,2, nascer 5h30, pôr 17h42, campo de 3 MWp com 85% de eficiência, limitado a 1,25 MW). O perfil real de Pecém não foi buscado, porque o Igor pediu para não parar para pesquisar. Se existir `dados/perfil_solar_pecem.csv` (colunas `hora,potencia_pu`), ele substitui o modelo.
2. **Planta:** 4 módulos de 37 células (cerca de 70,3 V e 281 kW cada), todos estimativas. Cada módulo tem seu conversor e seu atuador, e os custos são multiplicados por 4.
3. **Indutor do buck:** 22 µH (estimativa), escolhido para dar cerca de 4% de ripple pico a pico na potência nominal. Isso muda os números calculados à mão nas anotações (que usavam 8,75 µH), mas os resultados com o L do buck acima de 1 µH quase não mudam.
4. **Limite de dano:** 10% pico a pico (hipótese de trabalho), com histerese de limiar (desliga abaixo de 8%).
5. **Rótulo de dano:** classe 1 ou 4 e ripple de 10 kHz acima do limite. Por isso só a faixa de 0,2 a 0,4 pu tem janelas nocivas.
6. **Decisão do módulo:** tipo previsto nocivo e ripple de alta frequência estimado acima do limite (a estimativa vem do RMS e da fração de energia acima de 5 kHz, sem criar uma décima característica). A regra simples usa a amplitude total, como descreve o TCC.
7. **Validação cruzada do SVM:** 3 partes (o TCC diz 5), **agrupada por faixa de potência**, depois de a validação comum falhar em faixa não vista. O resultado da validação comum foi mantido e relatado.
8. **Sensor:** suposto na saída do conversor, antes do nó do atuador, para a amplitude medida não cair quando o atuador liga.
9. **Simulação do dia:** a decisão de cada janela é sorteada com o viés e o desvio medidos da amplitude estimada e a probabilidade de reconhecer o tipo nocivo em faixa não vista. Os erros são independentes entre janelas, o que pode superestimar a persistência.
10. **Dimensionamento justo:** cada atuador foi dimensionado para remover 80% do ripple pico a pico na potência nominal (supercapacitor com 13 strings, filme com 5 unidades de 1 mF, indutor de 88,8 µH). Os cenários do dia usam esses tamanhos.
11. **Filtro convencional:** nesta entrega é o indutor em série, sem capacitor (o capacitor em derivação é o atuador de filme).
12. **Verificação no tempo:** feita em Python por exponencial de matriz (método independente do modelo em frequência). ngspice e LTspice não foram usados.
13. **Espera pré-carregada:** diferença de tensão de 0,5 V. Custo por manobra de R$ 1 (estimativa). Tarifa de R$ 0,30 por kWh (estimativa). CAPEX de US$ 1.400 por kW, câmbio de 5,5 (estimativas sem fonte).
14. **Cadeia de medição de referência:** sensor de 200 kHz de banda, ruído de 0,2% da média, erro de ganho zero, ADC de 16 bits com faixa de 0 a 2 pu e 200 kHz de taxa.

**Correções feitas por erros encontrados no caminho:**
- A perda de espera do banco foi recalculada: a corrente de fuga atravessa o string inteiro, então a fuga é por string e não por célula (0,8 W por módulo, não 1,5 a 11 W). As anotações foram corrigidas.
- A decisão de "nocivo" usava a amplitude total e gerava alarmes falsos no sinal misto. Passou a usar a amplitude de alta frequência estimada.
- O modo seletivo fazia 688 manobras por dia por causa de alarmes falsos sorteados em toda a faixa e da falta da histerese de limiar. Com o modelo corrigido (amplitude estimada com viés e histerese), são 16 por dia.

**Fora desta entrega (opcionais, nada implementado):** atuadores 4 e 5, conferência em ngspice ou LTspice, modo de corrente mínima atuando sobre o stack, perfil real de Pecém, teste com sinais reais, filtro com capacitor em derivação, varredura do limite de dano e de N e M além dos valores base, página 3D.

## 11. Atualização de foco (22/11/2026): filtro de filme, módulo com dois sensores e aplicativo

Decisão do Igor depois de analisar os resultados. Esta seção registra o que mudou e as escolhas que fiz sem perguntar.

**Novo foco.** Filtro de capacitor de filme ligado o tempo todo mais um módulo (ESP32, ADC de 16 bits, dois sensores de corrente) que vigia o ripple, estima a saúde do filtro, avisa a manutenção e decide o que fazer no sol fraco (objetivo específico c). O supercapacitor virou uma das opções comparadas. O detector principal é o Goertzel; SVM, floresta e regra simples ficam como comparação.

**Feito (110 testes passando):**

| Etapa | Arquivos | Resultado em uma linha |
|---|---|---|
| 1. Detector clássico | `goertzel.py`, `validacao_goertzel.py`, `test_i_goertzel.py` | F1 de 0,95 em todos os níveis de ruído. Não perdeu para a IA. |
| 2. Dois sensores e envelhecimento | `filtro.py`, `test_j_filtro.py` | Estimativa de capacitância com erro de cerca de 0,5 p.p. perto dos limites de alerta. |
| 3. Decisão, envelhecimento, prejuízo | `cenario_filtro.py`, `test_k_cenario_filtro.py` | Espera vence com filtro degradado. Prejuízo evitado de R$ 69 mil a R$ 130 mil por ano. |
| 4. Firmware e equivalência | `logica_modulo.py`, `firmware/`, `verificar_firmware.py`, `test_m_firmware.py` | 1.010 janelas, 0 decisões diferentes. |
| 5. Ano simulado e app | `ano_simulado.py`, `app/`, `test_l_ano.py` | Dois anos de demonstração; app com 5 telas. |
| 6. Documentação | `docs/projeto_sistema.md`, `app.md`, `explicacao_codigo.md`, `explicacao_testes.md`, `demonstracao_banca.md`, `uso_do_claude_code.md` | Escritos. |

**Escolhas que fiz sem perguntar (rever):**

1. **Banco de frequências no Goertzel** (25 bins, ± 2%) em vez de um bin só, para usar as mesmas janelas da base (que varia a frequência em ± 2%). Um bin só dá F1 de 0,40 nesses dados.
2. **Envelhecimento** perda = 5% × (t ÷ T_EOL)², com T_EOL = 5 anos no caso base e 3, 5 e 10 na varredura. Estimativa sem fonte.
3. **Limites de alerta** em 97% (aviso) e 95% (troca), este pelo critério de 5% de perda.
4. **Estimativa da capacitância** com calibração na instalação (razão medida com o filtro novo).
5. **Modo mínimo** com a hipótese de que metade do dano permanece. Estimativa sem fonte.
6. **Horas em espera contam como horas de vida** (conservador).
7. **A dose de dano** passou a seguir o ripple que chega ao stack (inclui o caso de ressonância com filtro quase sem capacitância).
8. **Política padrão do módulo:** espera. Rearme depois de 10 minutos.
9. **Preço do módulo:** R$ 28.000 por stack, quase só dos dois sensores de 4 kA (estimativa sem cotação).
10. **Preço do hidrogênio:** R$ 22/kg (estimativa).
11. **Anos de demonstração:** um com T_EOL = 3 anos e idade inicial 2,2 anos (aviso e troca dentro do ano); outro com 9,3 anos e sem troca (ripple perigoso e espera).
12. **Ano simulado** em passo de 1 minuto (N = M = 1), com ruído reduzido pela média de 1.200 janelas por minuto, perfil sem nuvens e variação sazonal estimada de ± 0,25 h na duração do dia e ± 5% no pico.
13. **MQTT recomendado**, mas o app usa HTTP (`ultimo.json`) como fonte ao vivo, porque o navegador não fala MQTT puro. A ponte MQTT para WebSocket não foi feita.
14. **Compilador:** `ziglang` instalado por pip para compilar o firmware no computador (sem precisar instalar um compilador C++ à parte).

**Achados que precisam de conversa com a orientadora:**

- O detector clássico empatou ou ganhou da IA em tudo (a ressalva é a circularidade do rótulo). Isso pode mudar o título e o objetivo geral.
- Nas estimativas, a espera nas rampas do nascer e do pôr do sol captura quase todo o benefício do filtro (R$ 684 mil contra R$ 668 mil por ano). O filtro vale pela robustez e por não perder hidrogênio.
- Um filtro muito degradado pode ser pior que nenhum (ressonância com a indutância do cabo).

**Fora desta entrega:** teste do firmware em ESP32, ponte MQTT para WebSocket no app, app testado em celular, medição real, sensores de bobina flexível, conversores intercalados, filtro ativo.
