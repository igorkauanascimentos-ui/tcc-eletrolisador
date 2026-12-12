# Roteiro da demonstração para a banca

Tempo total sugerido: 8 a 10 minutos. Antes de entrar na sala, rode tudo uma vez e deixe os resultados prontos (o cache do classificador existe depois da primeira execução).

## 0. Preparação (antes da defesa)

Na pasta do projeto, abra um terminal e confira:

```
python --version
python -m pytest testes -q
python rodar.py
python -m simulacao.ano_simulado
```

- Os testes levam cerca de 3 a 4 minutos e terminam com `118 passed`.
- `python rodar.py` leva cerca de 1,5 minuto (usa o cache do classificador) e gera `resultados/resultados.json`, 15 tabelas e 16 figuras.
- `python -m simulacao.ano_simulado` leva cerca de 1 minuto e gera os dados do app.
- A primeira vez que o firmware for compilado, o `ziglang` monta suas bibliotecas e demora alguns minutos. Rode `python -m simulacao.verificar_firmware` antes da defesa para esquentar o cache.

## Roteiro de 5 minutos usando o laboratório do site

Abra `app/index.html` com duplo clique (ou `python app/servidor_demo.py` e `http://localhost:8000/`). O site tem três partes no topo: **Planta**, **Laboratório** e **Monitoramento**. Antes de entrar, confira que a página abre e que a caixa de conferência do laboratório diz "O site e o Python concordam".

| Tempo | O que fazer | O que dizer |
|---|---|---|
| 0:00 a 0:45 | Parte **Planta**. Aponte o desenho: campo solar, conversor, filtro, os dois sensores, módulo vigia, eletrolisador, celular. | "O conversor deixa uma ondulação na corrente. O filtro de capacitores a desvia. O módulo mede antes e depois do filtro para saber se o filtro ainda funciona." |
| 0:45 a 1:30 | Clique em **Laboratório**. Mostre o circuito. Escolha **Filtro novo** e potência 100%. | "Este é o circuito equivalente de um módulo. Com o filtro novo, o ripple cai de cerca de 4% para 0,5%. O sensor 2 mede cerca de 16% do que o sensor 1 mede." |
| 1:30 a 2:30 | Passo a passo (caixa "O que os dois sensores medem"). Escolha **Filtro envelhecido**, 92%. Leia a frase: "sensor 1 mediu X A, sensor 2 mediu Y A, razão = Z, então a capacitância é 92%". | "Esta é a conta que o ESP32 faz. A razão sobe quando o filtro perde capacitância, e a tabela do modelo devolve a capacitância que sobrou. Ela serve para avisar a manutenção." |
| 2:30 a 3:15 | Suba o **ruído do sensor** para 1% a 2% e clique em "Sortear outro". | "O ruído mexe na estimativa em alguns décimos de ponto. Por isso o módulo faz média de leituras e usa dois limites (aviso em 97%, troca em 95%)." |
| 3:15 a 4:00 | Clique em **Ressonância (22%, sol fraco)**. Aponte a faixa vermelha e o morro do gráfico "ripple para cada capacitância". | "Se o filtro envelhecesse demais, ele ressoaria com o cabo e deixaria o ripple maior do que sem filtro. Por isso a troca é avisada com 95%, muito antes." |
| 4:00 a 4:45 | Role até a caixa **Conferência**. Aponte a coluna "Site − Python" (zero) e a coluna "Livro − site". | "O mesmo resultado por três caminhos: o cálculo do site, o resultado do Python lido do resultados.json e a fórmula do livro. Site e Python são iguais; o livro é uma aproximação e a diferença é de 1% a 24%, conforme a grandeza." |
| 4:45 a 5:00 | (Opcional) Clique em **Monitoramento**, tela **Os dois anos**. | "O mesmo filtro durante um ano, com o aviso atendido e com o aviso ignorado." |

Se a banca perguntar "como sei que o site calcula certo?": rode `python -m pytest testes/test_n_laboratorio.py -q` (cerca de 30 segundos, `8 passed`). Esse teste roda o JavaScript do site no Node.js e compara com o Python em 12 combinações de capacitância e potência, com tolerância de 1 parte em um bilhão.

Atalhos de URL para abrir já num ponto: `index.html#lab&sit=velho&c=22&p=20&r=1` (filtro envelhecido, 22% da capacitância, 20% de potência, ruído de 1%), `index.html#monitor&dia=283&tela=comparar`.

## 1. Mostrar que o código segue o texto (1 min)

Abra `simulacao/config.py`. Mostre que todo valor físico está ali, com a marca `ESTIMATIVA` ou `PUBLICO`. Frase útil: "o que veio de fonte pública está marcado; o resto é estimativa e está listado em docs/pesquisa_pendente.md".

## 2. Rodar os testes (opcional ao vivo, 4 min)

```
python -m pytest testes -q
```

Na tela aparecem pontinhos (cada ponto é um teste que passou) e no fim `118 passed in ... s`. Se faltar tempo, mostre a saída já pronta e rode só um grupo: `python -m pytest testes/test_i_goertzel.py -q` (cerca de 5 segundos, `7 passed`).

## 3. Provar que o firmware decide igual à simulação (1 min)

```
python -m simulacao.verificar_firmware
```

Aparece (cerca de 15 segundos):

```
janelas: 1010
decisões iguais em todas as janelas: True (diferentes: 0)
maior diferença do ripple medido: 0.0104%
maior diferença da capacitância estimada: 0.000031
comandos vistos (0 normal, 1 mínimo, 2 espera): [0, 2]
estados do filtro vistos (0 ok, 1 aviso, 2 troca): [0, 2]
```

Explique: o mesmo arquivo `firmware/logica_modulo.h` que iria para o ESP32 foi compilado no computador e rodou junto com a lógica em Python. Honestidade: isso prova a lógica, não o ADC, o Wi-Fi nem o MQTT.

## 4. Mostrar o monitoramento (3 min)

Na parte **Monitoramento** do site (`app/index.html`):

1. Clique em **Reproduzir**. A velocidade padrão é "1 dia por segundo". O ano começa. Aponte o aviso **DADOS SIMULADOS** no canto.
2. Tela **Agora**: ripple antes (cerca de 4% na potência cheia) e depois do filtro (menos de 1%). A curva do dia sobe no nascer e no pôr do sol.
3. Tela **Filtro**: a capacitância estimada cai devagar. Mostre a previsão de troca e as duas linhas pontilhadas (aviso e troca).
4. Tela **Alertas**: aparecem o aviso, a troca recomendada e a manutenção feita 30 dias depois.
5. Tela **Prejuízo**: o acumulado em reais cresce.
6. Tela **Os dois anos**: o ano com troca e o ano com aviso ignorado, lado a lado. No segundo, o filtro chega a cerca de 40%, o ripple volta a passar de 10% e o eletrolisador entra em espera no sol fraco.
7. Para pular: use a barra de posição, ou abra `index.html#monitor&dia=283&tela=filtro`.
8. (Opcional) Fonte "Ao vivo (HTTP)", com o `servidor_demo.py` rodando: o app passa a buscar `/ultimo.json` a cada 2 segundos, que é o caminho que o ESP32 usaria.

## 5. Mudar um valor ao vivo no config.py (2 min)

Sugestão: **o limite de dano**, que é uma hipótese de trabalho.

1. Abra `simulacao/config.py`, ache `LIMITE_DANO_PP = 0.10` e troque por `0.15`.
2. Rode `python -c "from simulacao import perfil_solar as p; print(p.resumo_dia(p.ripple_do_dia()))"`.
3. O que a banca vê mudar: `horas_nocivas_dia` cai de cerca de 0,63 h para cerca de 0,07 h, e `fracao_nociva_f_h` (a fração do tempo com ripple nocivo) cai junto. Com limite maior, menos horas do dia passam a ser consideradas nocivas.
4. Volte para `0.10` ao terminar.

Outra opção, mais visual: **o tempo em que o filtro perde 5%** (`T_EOL_ANOS = 5.0`). Troque por `3.0` e rode `python -c "from simulacao import cenario_filtro as c; r=c.comparar_cenarios(3.0); print({k:round(v['vida_stack_anos'],1) for k,v in r.items()})"`. O cenário "ninguém percebe" cai para cerca de 12,1 anos de vida do eletrolisador, contra cerca de 14,4 com o módulo avisando.

Depois de mexer no config, apague a pasta `resultados/cache` se for refazer o classificador. Para o resto, não precisa.

## 6. Perguntas que a banca provavelmente vai fazer

- **"Isso funciona de verdade?"** Foi tudo simulado. O modelo do conversor foi conferido contra uma simulação independente (erro de cerca de 0,0002%), mas nada foi medido na planta.
- **"Por que não construiu?"** Escala de 1,25 MW, custo e segurança. Ver a seção "Por que não foi construído" em `docs/projeto_sistema.md`.
- **"A IA é necessária?"** Nos testes, o detector clássico (Goertzel) teve F1 de 0,95 em todos os níveis de ruído, contra 0,93 do SVM sem ruído e 0,00 com 2% de ruído. Mas o rótulo de "nocivo" foi definido pela amplitude de 10 kHz, que é exatamente o que o Goertzel mede. Se existir dano que dependa de outros padrões, a IA pode valer; hoje não há dado experimental que mostre isso.
- **"De onde vêm os valores em reais?"** De estimativas marcadas no `config.py` (custo do eletrolisador, vida de referência, preço do hidrogênio). Servem para comparar cenários, não para prever caixa.
