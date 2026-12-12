# Redesenho: painel de operação (interface, sem mudar API nem CLP)

**Escopo:** criar uma tela nova de operação, sem alterar `painel/ia.html` (que é a página da banca, com cenários e aprendizado), `api/`, `clp/`, `controlador/`.

**Arquivos a criar:** `painel/operacao.html`, `painel/operacao.css`, `painel/operacao.js`. Nenhum outro arquivo deve mudar, exceto o acréscimo de um link no fim de `painel/LEIA-ME.md` (opcional).

**Endpoints usados (somente leitura):**
- `GET /sensores` → `{"valores": {nome: número}, "falhas": [nome]}`. Nomes reais: corrente_A, temperatura_pilha, temperatura_ar, umidade, pressao, condutividade, pureza_h2_o2, potencia_solar, vazao, corrente_BC (conferir os nomes exatos em `clp/servidor.py`, `SENSORES_LIDOS`).
- `GET /ultima_decisao` → última decisão: campos `acao`, `motivo`, `restricoes`, e as cargas (conferir em `api/main.py`, classe `Decisao` e `_responder`).
- `GET /saude` → por pilha: `horas`, `partidas`, `desgaste_v`, e os campos de `previsao_troca`.
- `GET /oi` → presença da API (chip "Online" / "sem conexão").

**Mapeamento decidido (rulings):**
- Irradiância = sensor `potencia_solar`.
- Detector de hidrogênio = sensor `pureza_h2_o2`.
- Detector de chama: não existe no projeto → mostrar "sem dado" com a tag FD-1 e a nota "sem sensor no projeto".
- Preço da energia: não há sensor → "sem dado".
- Tensão atual e de referência das pilhas: não existem nos endpoints → "sem dado".
- Limite de desgaste (10%): o endpoint `/saude` não traz o limite em volts → mostrar o desgaste em mV e "% do limite: sem dado". Não colocar o limite no código do painel.
- Watchdog do CLP: não há endpoint → "sem dado".

**Seções (nesta ordem, em uma página):**
1. **Sensores:** tabela com tag (ex.: IRR-101 para potencia_solar, TIT-201 para temperatura_pilha, PIT-301 para pressão, AIT-401 para condutividade, AIT-402 para pureza_h2_o2, FIT-501 para vazão, FD-1 para chama), valor com unidade em fonte monoespaçada, qualidade (OK se o nome não está em `falhas`; FALHA se está), hora da última leitura (hora local da chegada da resposta). Umidade e temperatura do ar também.
2. **Situação atual:** uma frase montada só a partir dos dados. Regras: se `falhas` não estiver vazio → "Falha de sensor: <nomes>"; se `potencia_solar` for menor que 1 kW → "Sem sol disponível"; senão → "Operação normal". Nunca dizer percentual de referência (não existe no endpoint).
3. **Registro de análise:** linha do tempo com os passos REAIS que o endpoint devolve (hora, fonte, texto). Hoje isso é só a última decisão e suas restrições. Nada pode ser inventado. Se não houver registro, mostrar "sem registro de análise nesta sessão".
4. **Decisão:** duas colunas (pilha A, pilha BC): carga escolhida, estado (ligada se carga > 0; espera se acao indicar espera; parada se 0), justificativa (`motivo`), e "CLP aplicou": a carga aplicada, vinda de `clp_carga_aplicada` e `clp_carga_aplicada_bc`. Se a carga aplicada for diferente da escolhida, mostrar em destaque (cor de alerta e texto "CLP ajustou ou recusou").
5. **Saúde das pilhas:** por pilha: desgaste acumulado em mV, horas em operação, número de partidas, e "% do limite: sem dado".
6. **Painel do CLP:** valores dos sensores (mesmo dado da seção 1 em forma compacta), hora da última atualização, estado do watchdog "sem dado".

**Visual:** tema escuro sóbrio (fundo #0f1417, texto #e6edf3, verde de estado #3fb950, alerta #d29922, erro #f85149). Sem gradientes, sem brilho, sem sombras fortes, sem ícones de robô, sem emojis. Valores em fonte monoespaçada com a unidade ao lado. Indicadores de estado em forma de LED (bolinha). Tags de instrumento nos sinais. Largura mínima 1366 px; contraste alto para projetor. Textos em português do Brasil, sem travessão.

**Comportamento:** atualiza a cada 2 segundos sem recarregar a página (fetch com `cache: "no-store"`). Se a API cai: todas as áreas com número mostram "sem dado", e o chip mostra "sem conexão". Não mostrar valor antigo.

**Proibido:** rótulos "cenário", "banca", "demonstração", "teste", "A" ou "B" como cenário; qualquer painel de aprendizado, RLS ou estimação; formato de conversa; dados inventados; alterar `painel/ia.html`.

**Verificação:** `node --check` no JavaScript extraído; rodar a malha (`python -m malha.subir_tudo subir`), abrir a tela pelo `painel/abrir_painel.bat` (que serve a pasta `painel` na porta 8090, mas hoje abre `ia.html`; para a tela nova, abrir http://localhost:8090/operacao.html). Não há ferramenta de captura de tela: descrever no relatório o que foi conferido e pedir ao Igor os prints.
