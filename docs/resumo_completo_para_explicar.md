# Resumo completo do projeto: o que foi decidido, construído, baixado e instalado

Escrito para: o Igor, para colar num Claude normal e pedir uma explicação passo a passo.
Data de referência: 5 de dezembro de 2026. Pasta do projeto: `Desktop\tcc`.

Este documento é auto-suficiente. Ele não depende da conversa anterior.

---

## 1. Em uma frase

O projeto é um controlador supervisório para um eletrolisador PEM (que produz hidrogênio a partir da água com eletricidade). Ele decide, a cada hora, quantas pilhas ligar e com que carga, comparando o valor do hidrogênio com o custo da energia e o custo do desgaste da pilha. Não há planta física: a prova é uma malha fechada em simulação, com programas separados que só se falam por protocolos (HTTP e Modbus TCP), mais dados públicos reais.

---

## 2. O que mudou no projeto (a trajetória)

- **Fase 1:** proteger o eletrolisador contra o ripple com supercapacitores e inteligência artificial. Abandonada: a indústria já resolve o ripple, e o supercapacitor não filtra 10 kHz.
- **Fase 2:** filtro de filme com ESP32, detector Goertzel e site de monitoramento. Abandonada como tese, mas parte do código ficou (site, firmware, Goertzel).
- **Fase 3 (atual):** controlador supervisório de operação, com custo de desgaste. Está no TCC v3.

O código antigo da fase 2 continua na pasta `simulacao/`, `app/` e `firmware/`. Não foi apagado. Você pediu para não apagar nada sem perguntar.

---

## 3. As decisões tomadas (e por quê)

| # | Decisão | Motivo |
|---|---|---|
| D1 | ESP32 conversa com a API por HTTP; ele pede a decisão e grava o histórico. Não lê a planta. | O Wokwi não tem Modbus TCP confirmado. Coerente com a seção 8.1 e 8.4 do TCC. |
| D2 | A API conversa com o CLP por Modbus TCP (porta 5020). | Protocolo industrial comum. |
| D3 | CLP de demonstração: programa Python com as regras de limite, em vez do OpenPLC. | O repositório do OpenPLC está arquivado e sem versão para Windows. O TCC já prevê essa alternativa. |
| D4 | Tela de supervisão: ScadaBR 1.2. | Tem leitor Modbus IP (cliente) e valor numérico confirmados no manual. Node-RED foi testado e descartado por não ter medidor nem luz prontos. |
| D5 | API em endereço público por túnel Cloudflare (para teste). Para a banca, hospedagem fixa. | Gratuito, sem conta. O Wokwi só faz conexão de saída, então a API precisa de endereço público. |
| D6 | Cenário A (Pecém, sol) e cenário B (corte do ONS em João Câmara III, com compra pela rede) ambos. | Pedido do Igor. |
| D7 | Dia de demonstração A: 28/04/2025 (nuvens 100% ao meio-dia, sol caiu para 21% da média dos vizinhos). | Regra escolhida antes de ver o resultado. |
| D8 | Dia de demonstração B: 02/10/2025 (maior corte anual do Conj. Cumaru). | Regra escolhida antes de ver o resultado. |
| D9 | Usina do cenário B: Conj. Cumaru (não Monte do Ronca). | O total anual de 2025 mostrou o Cumaru como o maior. O Monte do Ronca só liderou em janeiro. |
| D10 | Base da eficiência: PCS (HHV), tensão de 1,48 V. | Confirmada na dissertação de Silva (2024), p. 55 e 58 (numeração impressa). |
| D11 | Não usar a palavra "inteligência artificial" na banca. Dizer "controlador supervisório" e "estimação recursiva". | O TCC diz que a parte que aprende é estimação de parâmetros, não rede neural. |
| D12 | Preferir software externo gratuito para tudo que é visual ou já pronto. O Claude constrói: API, planta virtual, regras de limite do CLP, controlador, estimação e testes. | Pedido do Igor. |
| D13 | Pesquisa e download: o Claude escreve um prompt e o Igor manda para o agente dele (Claude in Chrome). | Pedido do Igor. O agente usa a conta logada. |
| D14 | Controlador com previsão: olha 12 horas à frente (previsão), e a hora atual medida. | O TCC fala em previsão do tempo. Sem previsão, o controlador não liga nunca. |

---

## 4. A ordem de construção (as etapas do plano)

O plano está em `docs/superpowers/specs/2026-12-05-controlador-supervisorio-design.md`. Cada etapa tem um critério de pronto e testes automáticos.

| Etapa | O que é | Estado |
|---|---|---|
| 1 | Dados: 12 meses do ONS, PLD horário da CCEE, clima horário | Feito. Ver seção 6 (downloads). |
| 2 | Escolha dos dias de demonstração por regra fixa | Feito (A: 28/04/2025; B: 02/10/2025). |
| 3 | Modelo da planta com os números de Silva (Faraday, curva de tensão, consumo) | Feito. Testes passam. |
| 4 | Planta virtual (processo separado, malha com o CLP e a API) | Feito. Falta a taxa escondida dentro da planta (ver etapa 11). |
| 5 | CLP com limites (programa Modbus) | Feito, como programa Python (ver D3). |
| 6 | Controlador de custo (margem: valor H2 − desgaste − partida − energia comprada) | Feito. |
| 7 | Regras fixas (ingênua, escalonada, sempre ligada) e ótimo exato (HiGHS) | Feito. |
| 8 | ESP32 no Wokwi chamando a API pela internet | Teste de conexão feito (GET /oi e POST /decisao com código 200). Falta rodar com a decisão nova do controlador. |
| 9 | Falhas injetadas (API fora, CLP recusa, sensor fora de faixa, controlador mudo, sem previsão) | Feito. Testes passam. |
| 10 | Painel: ScadaBR lendo o CLP | Instalado e conectado (fonte "CLP demonstração", 4 pontos). Falta mostrar a malha rodando na tela. |
| 11 | Estimação recursiva (RLS) da taxa de desgaste | Feito, como estimador separado com planta de teste. Falta ligar à planta e à decisão. |
| 12 | Ganho em R$ por ano nos dois cenários, com sensibilidade | Feito para A (preço do H2) e B (tarifa). Falta fechar a tarifa real. |
| 13 | 3D | Não feito. Opcional, só se sobrar tempo. |

---

## 5. Os resultados (com as premissas)

### 5.1 Cenário A (Pecém, sol), ano de 2025, hidrogênio a R$ 22/kg

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 191 mil | 68,4 | 730 |
| Escalonada | R$ 106 mil | 68,7 | 855 |
| Controlador | R$ 466 mil | 57,0 | 365 |
| Ótimo (régua) | R$ 474 mil | 56,7 | 364 |

O controlador ganha cerca de R$ 275 mil por ano da ingênua e fica a 2% do ótimo.

Sensibilidade ao preço do hidrogênio (ano inteiro):

| H2 (R$/kg) | Ingênua | Escalonada | Controlador | Ótimo |
|---|---|---|---|---|
| 20 | R$ 55 mil | −R$ 290 mil | R$ 352 mil | R$ 361 mil |
| 30 | R$ 739 mil | R$ 400 mil | R$ 892 mil | R$ 930 mil |
| 40 | R$ 1,42 mi | R$ 1,09 mi | R$ 1,51 mi | R$ 1,56 mi |

O controlador ganha das duas regras em todos os preços testados.

Dia de demonstração (28/04/2025, nublado): o controlador perde dinheiro no dia com H2 a R$ 22 (margem −R$ 1.259), mas ganha das regras (ingênua −R$ 3.233). O ótimo, sabendo o dia, prefere não operar nesse dia com esse preço (−R$ 812). Isso é um resultado honesto e precisa ser dito.

### 5.2 Cenário B (corte do Cumaru e compra pela rede), ano de 2025, H2 a R$ 22/kg

Tarifa zero (premissa):

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 1,92 mi | 179,6 | 730 |
| Escalonada | R$ 1,83 mi | 180,8 | 730 |
| Controlador | R$ 1,95 mi | 160,4 | 546 |
| Ótimo | R$ 2,02 mi | 167,5 | 619 |

Tarifa de R$ 100/MWh somada ao PLD:

| Estratégia | Margem no ano | H2 (t) | Partidas |
|---|---|---|---|
| Ingênua | R$ 1,53 mi | 179,6 | 730 |
| Escalonada | R$ 1,42 mi | 180,8 | 730 |
| Controlador | R$ 1,63 mi | 153,0 | 544 |
| Ótimo | R$ 1,73 mi | 155,2 | 591 |

Com tarifa, o controlador ganha cerca de R$ 104 mil por ano da ingênua (7%) e fica a 94% do ótimo. A tarifa real ainda não está fechada. Esse é o número mais frágil do projeto.

### 5.3 Estimação da taxa de desgaste

Em planta de teste, com taxa escondida de 9 µV/h e literatura de 6 µV/h, o estimador chega a menos de 3% de erro em 60 dias. A literatura sozinha erra 33%.

---

## 6. O que foi baixado (e de onde)

| Arquivo ou dado | Onde está | De onde veio | Quem baixou |
|---|---|---|---|
| TCC v3, v4, v5 (.docx) | `Desktop\tcc\` | Igor (v3); v4 e v5 editados pelo agente do Igor | Igor e agente |
| Dissertação de Silva (2024), 82 páginas | `Desktop\tcc\docs\referencias\silva_2024_dissertacao.pdf` | Repositório da UFC (riufc) | Igor, pelo navegador |
| ONS restrição eólica por usina, janeiro de 2025 | `Downloads\RESTRICAO_COFF_EOLICA_2025_01.csv` | ONS, dados abertos | Igor |
| ONS restrição eólica por usina, fevereiro a dezembro de 2025 | `Downloads\ons_eolica_2025\` (11 arquivos, cerca de 35 a 53 MB cada) | `https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/restricao_coff_eolica_tm/RESTRICAO_COFF_EOLICA_2025_MM.csv` | Claude (curl) |
| ONS "detalhamento por usina" (dataset errado, parcial) | `Downloads\ons_eolica_detail_2025\_nao_usar_detail\` | Erro meu: baixei o dataset errado. Mantido para não apagar. | Claude |
| PLD horário da CCEE, 2025 (submercado Nordeste) | `Downloads\pld_ccee_2025\pld_horario_2025.csv` (35.040 linhas; 8.760 do Nordeste) | `https://dadosabertos.ccee.org.br/dataset/pld_horario` (download manual; o link direto dava erro 403) | Igor |
| Irradiação e previsão do sol, 2025 (Pecém) | `dados_demo\ano_2025_sol.csv` | Open-Meteo, API de execuções anteriores (previous-runs) | Claude (curl) |
| Previsão do dia anterior, 28/04/2025 | `dados_demo\previsao_A_2025-04-28.csv` | Open-Meteo (previous_day1) | Claude |
| Corte horário do Cumaru e PLD, 2025 (cenário B) | `dados_demo\cenario_B_2025_cumaru.csv` | Montado a partir dos arquivos ONS e da CCEE | Claude |
| Manual do ScadaBR (inglês, na wiki do SourceForge) | só lido, não guardado | SourceForge | agente do Igor (leitura) |
| Instalador do ScadaBR 1.2 (81,6 MB) | `Downloads\scadabr\ScadaBR_Setup_Windows.exe` | GitHub, release v1.2 | agente do Igor |

Dados que o Claude tentou e não conseguiu: INMET (estação de Pecém não tinha dados completos), NASA POWER (não verificado), dicionário do ONS (não encontrado em Downloads), OpenPLC (repositório arquivado).

---

## 7. O que foi instalado no computador

| Programa | Versão | Como | Para que serve |
|---|---|---|---|
| Node.js | v26.14.0 (LTS) | winget | Base do Node-RED |
| Node-RED | v5.0.10 | `npm install -g node-red` | Testado e descartado (ver D4). Pode ser removido. |
| Complementos do Node-RED | dashboard FlowFuse e node-red-contrib-modbus | npm, na pasta `C:\Users\AdminUser\.node-red` | Idem |
| cloudflared | 2026.12.0 | winget | Túnel para a API ficar acessível pela internet (Wokwi) |
| Java 8 (Temurin JRE) | 8.0.514 | winget, em `C:\Program Files\Eclipse Adoptium` | Pré-requisito do ScadaBR |
| ScadaBR | 1.2 | instalador, feito pelo Igor (Tomcat na porta 8080) | Tela de supervisão. Login padrão admin/admin (trocar depois). |
| Python (bibliotecas) | — | pip | fastapi 0.165, uvicorn 0.55, httpx 0.29, pymodbus 3.6.9 (fixada), pytest, pypdf. scipy já estava instalada. |

Processos rodando agora (podem ser fechados ao terminar):
- API do controlador: porta 8000 (`python -m uvicorn api.main:app`).
- CLP de demonstração: porta 5020 (`python -m clp.servidor`).
- Túnel Cloudflare para a API: endereço `https://identifier-foo-conclusion-relative.trycloudflare.com` (muda se reiniciar).
- Node-RED: porta 1880 (não está em uso).
- ScadaBR: porta 8080, em `http://localhost:8080/ScadaBR/`.

---

## 8. O que foi escrito (código e documentos)

### 8.1 Pastas e arquivos principais

**`planta_virtual/`** (a planta, cenário A):
- `pecem.py`: números da planta (Tabela 1 do TCC): 120 células e 3.750 A (pilha A), 142 células e 900 A (pilha BC).
- `faraday.py`: produção de hidrogênio pela lei de Faraday (kg por hora).
- `curva.py`: curva de tensão da célula ajustada aos quatro pontos de Silva (base PCS, 1,48 V); consumo do stack e da planta (com auxiliares de 10,65% e retificador de 94,61%).
- `planta.py`: uma hora da planta: potência solar do dia (2.979 kWp × 0,85), carga mínima de 15% por pilha, redução se o pedido passar do sol, cálculo do consumo e do hidrogênio.
- `malha.py`: roda o dia inteiro pela API e pelo CLP (malha fechada). Gera `dados_demo\malha_A_2025-04-28.csv`.

**`clp/`** (CLP de demonstração):
- `clp.py`: regras do CLP (aceita ou recusa cada pedido; carga entre 0 e 1; carga mínima de 15%; pedido dentro do sol; watchdog de 60 s).
- `servidor.py`: servidor Modbus TCP na porta 5020. Mapa de registradores:
  - HR0 e HR1: pedido de carga das pilhas A e BC (milésimos), escritos pela API;
  - HR2: energia disponível do sol (kW), escrita pela planta;
  - HR3: contador de pedidos (a API soma 1 a cada pedido);
  - IR0 e IR1: carga aplicada de A e BC; IR2: situação (1 aceito, 0 recusado, 2 watchdog); IR3: contador processado.

**`api/`** (a API):
- `main.py`: endpoints `GET /oi` e `POST /decisao`. A decisão usa o controlador de custo; a resposta traz a decisão e o que o CLP aplicou.
- `clp_cliente.py`: cliente Modbus que escreve o pedido e lê a resposta, com contador novo a cada pedido.
- `parametros.py`: potência do eletrolisador (1.250 kW) e carga mínima (15%).

**`controlador/`** (a decisão de custo):
- `premissas.py`: todos os números usados, com a origem de cada um (TCC, Silva, Tegani ou estimativa). Leia este arquivo primeiro.
- `contexto.py`: o que é grátis em cada hora (sol no A; corte no B), preço da energia comprada, limite da rede.
- `modelo.py`: opções de cada pilha (cada carga da grade de 0 a 100%, em passos de 5%): consumo, hidrogênio, desgaste, margem.
- `decisao.py`: o controlador online. Testa combinações que cabem, soma a margem de agora com o melhor das próximas 12 horas (previsão), tem histerese de R$ 20.
- `regras.py`: regra ingênua, escalonada e sempre ligada.
- `otimo.py`: o ótimo do dia (programação inteira mista, HiGHS via scipy), com a mesma regra de custo. Sabe o futuro inteiro.
- `comparar.py`: compara as estratégias no mesmo dia, com a mesma conta de margem.
- `anual.py`: roda os 365 dias de 2025 nos dois cenários. Imprime o total por estratégia.

**`estimacao/`**:
- `rls.py`: estimador recursivo (mínimos quadrados) da taxa de desgaste. Atualiza a cada medição de tensão.

**`testes/`** (58 testes novos passando; mais os testes antigos da fase 2, que continuam):
- `test_p_faraday.py` (4): Faraday, 21,7 kg/h a plena carga.
- `test_q_curva_silva.py` (5): curva reproduz os quatro pontos; consumo de 63,04 kWh/kg dentro de 1%.
- `test_r_planta_virtual.py` (8): dia de 24 horas; nunca consome mais do que o sol; carga mínima.
- `test_s_clp.py` (6): aceita, recusa carga acima de 1, abaixo do mínimo, acima do sol; watchdog.
- `test_t_servidor_modbus.py` (2): CLP responde por Modbus de verdade.
- `test_o_api.py` (6): API com CLP; sem sol espera; sem CLP responde 503.
- `test_u_malha.py` (5): dia inteiro pela API e CLP; nunca passa do sol; noite sem produção.
- `test_v_controlador.py` (14): custo da troca; partida; fator de carga; controlador ganha das regras; ótimo não perde; cenário B cobra energia e limita a rede.
- `test_w_falhas.py` (5): falhas injetadas.
- `test_x_estimacao.py` (3): estimador acha a taxa escondida; literatura erra mais.

**`firmware/`**:
- `teste_wokwi_rede/sketch.ino`: ESP32 que conecta no Wi-Fi do Wokwi e pede uma página pública (teste de saída). **Passou.**
- `teste_wokwi_api/sketch.ino`: ESP32 que chama `/oi` e `/decisao` da API pelo túnel. **Passou** (código 200 nas duas perguntas).

**`docs/`**:
- `superpowers/specs/2026-12-05-controlador-supervisorio-design.md`: documento de design aprovado pelo Igor (etapas e decisões).
- `o_que_foi_feito_em_portugues.md`: explicação em português simples de cada peça e dos resultados.
- `resumo_completo_para_explicar.md`: este documento.
- `referencias/silva_2024_dissertacao.pdf`: a dissertação de Silva, para conferência.

**`dados_demo/`**: dados de entrada e resultados (ver seção 6), mais:
- `comparacao_A_2025-04-28.csv`, `sensibilidade_preco_h2_ano_A.csv`, `anual_A_saida.txt`, `anual_B_saida.txt`, `sens_tarifa_100.txt`.

### 8.2 Memória do Claude (preferências guardadas)

Em `C:\Users\AdminUser\.claude\projects\c--Users-AdminUser-Desktop-tcc\memory\`:
- `feedback_pesquisa_via_agente.md`: pesquisa e download viram prompt para o agente do Igor.
- `feedback_preferir_software_externo.md`: preferir software externo gratuito para o visual.

### 8.3 Alterações no TCC

- v4 (agente do Igor): seção 8.2 reescrita (ESP32 não fala com o CLP; API fala por Modbus TCP; OpenPLC como CLP de demonstração), RS-485 marcado como opcional, referência do OpenPLC.
- v5 (agente do Igor): passo 1 da seção 8.4 e primeiro item da 8.1 corrigidos (ESP32 envia pedido e grava histórico).
- v6: prompt enviado ao agente para acrescentar a base PCS (p. 55 e 58 da dissertação) na seção 7.2 e na Tabela 1. **Não confirmado se foi aplicado.**
- Ainda não atualizado: capítulos 8 (versão nova do controlador, CLP, malha) e 9 (resultados). Os números do capítulo 9 estão na seção 5 deste documento.

---

## 9. Erros que cometemos e foram corrigidos (a banca pode perguntar)

1. **Dataset errado do ONS.** Baixamos o "detalhamento por usina" (dados de geração estimada e verificada), não a restrição por usina. Corrigido: baixamos o arquivo certo (mesmo formato do janeiro). O errado ficou guardado.
2. **Previsão "perfeita" de primeira.** A primeira previsão veio idêntica ao dado real (era a reanálise, não a previsão). Corrigido: usamos a API de execuções anteriores, que dá a previsão feita antes. O erro real médio é de 48,5 W/m², e a previsão superestima a energia do dia em 65%.
3. **Regra de dia de nuvem errada.** A primeira regra escolhia dias de sol limpo (a curva solar já varia muito). Corrigido: compara o meio-dia com os 15 dias vizinhos.
4. **Planta gerando hidrogênio com carga de 1%.** A planta reduzia a carga abaixo do mínimo de 15%. Corrigido: abaixo do mínimo, a carga vai a zero.
5. **Escrita de registrador apagou o sol.** Um teste escreveu o sol como zero sem querer. Corrigido no teste.
6. **Contador fora de 16 bits.** Um teste usou um número maior que 65.535. Corrigido.
7. **Controlador que nunca ligava.** Com a partida de R$ 1.015, o controlador olhava só a hora atual. Corrigido: olha a previsão das próximas 12 horas e compara com o estado que a decisão deixa.
8. **Biblioteca Modbus.** A versão nova do pymodbus mudou a interface. Fixada na 3.6.9.
9. **Background que não terminava.** Processos rodados com `&` no terminal eram encerrados antes do fim. Corrigido: cada cenário rodado em primeiro plano ou com a ferramenta de segundo plano.
10. **Modelo de planta genérico no início.** O projeto tinha um modelo de 4 módulos e 2.000 cm² por célula, sem relação com a planta do Pecém. Substituído pelos números de Silva.

---

## 10. Premissas (escolhas do projeto, sem fonte forte)

- Preço do hidrogênio: R$ 22/kg (faixa de sensibilidade R$ 20 a R$ 40).
- Capital instalado: US$ 1.400/kW × 1.250 kW × R$ 5,5/US$ (= R$ 9,6 milhões). Custo de troca: 15% disso (= R$ 1,44 milhão).
- Custo por partida: cerca de R$ 1.015 (150 µV sobre a tensão de fim de vida).
- Curva de desgaste por carga: linear de 3,5 vezes (carga de 15%) a 1 vez (carga de 50% ou mais). A curva exata da Figura 6 do TCC não foi lida.
- Desgaste parado: 2,5 µV/h (Tegani).
- Tarifa da rede (cenário B): zero por enquanto; sensibilidade com R$ 100/MWh.
- Previsão do corte (cenário B): o mesmo horário do dia anterior.
- Horizonte de previsão do controlador: 12 horas.
- Histerese: R$ 20.
- Fator de desempenho solar: 0,85.
- Limite de compra da rede (B): 1.250 kW.

---

## 11. Limites que precisam ser ditos na banca

- O CLP é um programa de demonstração (Python), não um CLP industrial. A lógica de limites é a mesma que seria escrita num CLP real.
- O ESP32 é simulado no Wokwi, não é hardware.
- O desgaste vem da literatura (Tegani et al., 2026), não de medição de longo prazo.
- A estimação da taxa não usa a temperatura, como o TCC prevê. Só funciona numa planta virtual.
- A tarifa do cenário B ainda não foi fechada, e ela muda o resultado do B.
- A comparação do clima de Pecém com a geração medida por Silva (2024) ainda não foi feita.
- O dia 28/04/2025 é nublado, e nele o controlador perde dinheiro com H2 a R$ 22/kg. O resultado de ano inteiro é o que deve ser mostrado.
- A API está num túnel temporário. Para a banca, precisa de hospedagem fixa.
- A tela do ScadaBR tem os 4 pontos lendo o CLP, mas ainda não foi montada uma tela com a malha rodando.

---

## 12. O que falta (em ordem)

1. Fechar a tarifa do cenário B com a conta de encargos (o número mais frágil).
2. Rodar a malha do dia pela API (`python -m planta_virtual.malha`) para os valores mudarem na tela do ScadaBR.
3. Pedir ao agente do Igor para atualizar o ESP32 no Wokwi com a decisão nova (o sketch atual já funciona com a API nova).
4. Comparar o clima de Pecém com Silva (2024).
5. Atualizar os capítulos 8 e 9 do TCC com a versão atual.
6. Decidir a hospedagem fixa da API para a banca.
7. Opcional: 3D, se sobrar tempo.

---

## 13. Como rodar tudo (para quem for estudar)

Na pasta `Desktop\tcc`, no PowerShell:

- Testes novos: `python -m pytest testes\test_p_faraday.py testes\test_q_curva_silva.py testes\test_r_planta_virtual.py testes\test_s_clp.py testes\test_t_servidor_modbus.py testes\test_o_api.py testes\test_u_malha.py testes\test_v_controlador.py testes\test_w_falhas.py testes\test_x_estimacao.py`
- Subir o CLP: `python -m clp.servidor`
- Subir a API: `python -m uvicorn api.main:app --host 127.0.0.1 --port 8000`
- Rodar o dia A na malha (com CLP e API no ar): `python -m planta_virtual.malha`
- Comparar as estratégias no dia A: `python -m controlador.comparar`
- Ano de 2025, cenário A: `python -m controlador.anual A` (cerca de 1 min 15 s)
- Ano de 2025, cenário B: `python -m controlador.anual B` (cerca de 3 min)

---

## 14. Glossário rápido

- **Eletrolisador PEM:** equipamento que separa a água em hidrogênio e oxigênio com eletricidade.
- **Pilha (stack):** conjunto de células em série. Aqui são duas: A e BC.
- **PCS (HHV):** poder calorífico superior. Base de cálculo da eficiência usada por Silva.
- **Desgaste:** a tensão da pilha sobe com o uso. Ao chegar a 10% acima da inicial, a pilha precisa ser trocada.
- **PLD:** preço de liquidação das diferenças, o preço horário da energia no mercado brasileiro.
- **Corte (curtailment):** energia que uma usina produziria, mas o ONS manda não entregar.
- **CLP:** controlador lógico programável. Aqui, um programa que aplica os limites.
- **Modbus TCP:** protocolo que liga um programa a outro por rede (porta 5020 aqui).
- **Malha fechada:** o sol gera informação, a decisão age sobre a planta, e a planta mostra o efeito de volta.
- **RLS:** estimação recursiva por mínimos quadrados. Corrige um número a cada medição.
- **Watchdog:** temporizador que coloca o sistema em modo seguro se o controlador ficar mudo.
- **Ótimo:** melhor operação possível sabendo o futuro. Serve de régua, não é alcançável na prática.
