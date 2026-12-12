# Registro do dia 10 de dezembro de 2026

Escrito para: o Igor, para o TCC (registro diário: o que foi verificado, o que mudou, resultados e código).

## 1. Auditoria da malha: o que faltava

Ordem da malha: planta, sensores, CLP, API, CLP, planta, com retificador e tanque lendo a planta.

| Ponto | Situação antes de hoje | Situação depois |
|---|---|---|
| Tanque | Contava hora só quando o valor mudava. Horas iguais seguidas eram perdidas. | Conta pelo contador de horas da planta (HR22). Corrigido e testado. |
| Retificador e tanque na malha | Existiam como programas, sem leitura na malha. | A malha grava a entrada, a saída DC, o nível e a produção do tanque em cada hora. |
| Cenário B na malha | Não existia. A API ignorava o PLD e a rede. | A API aceita o cenário B (corte, PLD e previsão do corte). Incluído hoje. |
| Eventos na malha | Não existiam. | Nuvem (A), corte do ONS zerado e PLD triplicado na ponta (B). Incluídos hoje. |
| Reinício entre dias | A API guardava o estado do dia anterior. | Endpoint `/reiniciar`; cada rodada sobe a pilha zerada. |
| Tanque na decisão | Ignorado. | **Continua ignorado.** O tanque de 500 kg enche em um dia e meio no cenário B. Ver pergunta abaixo. |
| Previsão de IA | Correção por faixa não melhorou o ano (dia 5). | Pendente: melhoria a definir com o Igor. Interface da IA: foto pendente. |
| Testes de integração | `test_y` comparava o CLP com a planta valor por valor. | Compara com tolerância do sensor. Corrigido. |
| Registro de 16 bits | Valores acima de 65535 kW davam erro (no B, o corte da usina chega a 109 MW). | A planta e o CLP saturam em 65535 kW no registrador. A decisão recebe o valor real. |

## 2. Resultados das rodadas (dias 28/04 e 27/04 de 2025)

Rodadas pela malha completa, com todos os programas no ar. H₂ e compra são somados no dia. "Margem simples" é H₂ a R$ 22/kg menos a compra da rede. Não inclui desgaste nem custo de partida.

| Rodada | Dia | H₂ (kg) | Partidas | Tanque final (kg) | Compra da rede (kWh) | Custo da compra (R$) | Margem simples (R$) |
|---|---|---|---|---|---|---|---|
| A normal | 28/04 | 48,2 | 1 | 48 | 0 | 0 | 1.061 |
| A nuvem (sol a 30% das 11h às 13h) | 28/04 | 11,0 | 1 | 11 | 0 | 0 | 242 |
| B normal | 27/04 | 363,0 | 1 | 363 | 7.154 | 2.895 | 5.091 |
| B eventos (corte zero das 8h às 15h; PLD ×3 das 18h às 20h) | 27/04 | 363,0 | 1 | 363 | 16.137 | 4.922 | 3.064 |

Os CSVs horários estão em `dados/` desta pasta.

### O que os números mostram

1. **Depois da nuvem, a planta não volta a operar.** Às 11h a pilha para. Das 14h às 16h o sol volta a 371 a 457 kW, mas o controlador fica em espera. Motivo: uma partida custa cerca de **R$ 1.015** no modelo (premissa de 150 µV por partida, com a troca de R$ 1,44 milhão). Em 3 horas de sol, o hidrogênio vale uns R$ 400, então a partida não se paga. O resultado é que a decisão é coerente com a premissa, mas o valor da partida é o que decide o dia inteiro. **Esse é o principal ponto de atenção para a banca.** Precisa confirmar a fonte dos 150 µV.
2. **O B depende da previsão do corte.** Em 27/04 o corte real era alto nas horas 0 a 17 e a previsão acertou, então a margem simples fica positiva. Numa rodada de teste no dia 28/04 (sem corte nenhum, mas com a previsão do dia 27/04 mandando operar), a planta comprou 10.995 kWh a R$ 5.708 e produziu 185 kg de H₂ (cerca de R$ 4.073). Ou seja, perdeu dinheiro antes do desgaste. Esse é o risco de usar "mesmo horário do dia anterior" como previsão.
3. **No evento de corte zerado, o hidrogênio foi o mesmo** (363 kg), mas a compra subiu de 7.154 para 16.137 kWh. Ou seja, o controlador manteve a produção e pagou pela energia que antes era grátis. Isso é o custo do evento: R$ 2.027 a mais no dia.
4. **O tanque chega a 363 kg no cenário B em um dia.** Com 500 kg de capacidade e nenhuma saída de hidrogênio, enche em um dia e meio. O modelo não diz o que acontece depois (produção parada? perda?). Por isso o tanque precisa entrar na decisão. Hoje não entra.

## 3. Mudanças de código feitas hoje

- `planta_virtual/planta.py`: `passo` aceita a energia disponível (no B, corte mais rede).
- `planta_virtual/malha.py`: lê retificador e tanque em cada hora; cenário B (`rodar_b`); eventos na rodada A.
- `planta_virtual/medicoes.py`: contador de horas em HR22; saturação do registrador em 65535.
- `api/main.py`: cenário B (`_decidir_b`); `/reiniciar`; resposta comum (`_responder`).
- `api/clp_cliente.py`: potência disponível satura em 65535 kW no registrador.
- `armazenamento/tanque.py`: conta pelo contador de horas.
- `malha/simular.py`: roda as quatro rodadas, reinicia a pilha em cada uma e grava os CSVs.
- `malha/subir_tudo.py`: sobe e para todos os programas.
- Testes: `testes/test_an_cenario_b.py` (4 testes novos), `test_al` (tanque corrigido), `test_y` (tolerância).

Suíte completa com a pilha no ar: **230 testes passando** antes dos 4 novos; os 4 novos passam isoladamente.

## 4. Decisões do Igor (respondidas no mesmo dia)

**Destino do H₂: consumo interno, valor de referência.** O hidrogênio de Pecém substitui o cinza no resfriamento do turbogerador. Os R$ 22/kg são um **custo evitado**, não uma receita. O tanque fica fora da decisão: no cenário A o preço é fixo, então guardar não rende. O volume do tanque de Pecém não foi encontrado (500 kg é estimativa). Texto precisa dizer isso claramente (ver `docs/diario_de_mudancas.md`).

**Fonte dos 150 µV por partida: Tegani et al. (2026).** O artigo fixa 1,5 × 10⁻⁴ V por evento de partida e parada. Caso-base mantido. Ambiguidade: o artigo não diz se é por célula, por pilha ou por módulo. Leitura adotada: por célula (consistente com o código, que divide pela tensão de uma célula). Se fosse por pilha, a partida custaria cerca de R$ 8, e não R$ 1.015. Precisa ser confirmado no artigo.

**Sensibilidade do custo de partida:** rodada com 50 µV e 15 µV, cenários A e B, sem alterar o arquivo de premissas (ver seção 7).

## 5. Limitações novas

Registradas em `docs/limitacoes.md`: custo de partida domina a decisão (sensibilidade na seção 7); tanque fora da decisão, com destino de consumo interno; previsão do corte no B pode falhar num dia; eventos de sensor e de CLP ainda não rodaram na malha.

## 6. Próximos passos (ordem combinada)

1. Eventos de falha de sensor e de CLP na malha (ainda não rodaram).
2. Melhorar a IA (o Igor define como).
3. Ajustar a interface da IA (foto da identidade visual pendente).
4. Integrar o tanque com o retificador (e a decisão com o nível do tanque, se o destino do H₂ for definido).
5. Modelo 3D e apresentação para a banca.

## 7. Sensibilidade do custo de partida (anual 2025, 365 dias)

Rodada com `codigo/sensibilidade_partida.py`, que troca só `DESG_PARTIDA_V` na execução. O arquivo `controlador/premissas.py` não foi alterado. Saídas completas em `dados/sens_*.txt`. Margem anual em R$, H₂ a R$ 22/kg.

**Cenário A (sol, Pecém):**

| Custo por partida | Ingênua | Escalonada | Controlador | Ótimo | Partidas (controlador) |
|---|---|---|---|---|---|
| 150 µV (R$ 1.015), caso-base | 118 mil | 155 mil | 422 mil | 431 mil | 365 |
| 50 µV (R$ 338) | 612 mil | 653 mil | 689 mil | 746 mil | 690 |
| 15 µV (R$ 102) | 785 mil | 828 mil | 857 mil | 915 mil | 727 |

Distância do controlador ao ótimo: 2% (150 µV), 8% (50 µV), 6% (15 µV).

**Cenário B (corte do Cumaru e rede):**

| Custo por partida | Ingênua | Escalonada | Controlador | Ótimo | Partidas (controlador) |
|---|---|---|---|---|---|
| 150 µV (R$ 1.015), caso-base | −789 mil | −962 mil | 718 mil | 925 mil | 542 |
| 50 µV (R$ 338) | −295 mil | −468 mil | 1.157 mil | 1.352 mil | 674 |
| 15 µV (R$ 102) | −122 mil | −296 mil | 1.402 mil | 1.535 mil | 774 |

Controlador como fração do ótimo: 78% (150 µV), 86% (50 µV), 91% (15 µV).

**Leitura para o texto:**
- A ordem entre as estratégias não muda em nenhum valor: ótimo ≥ controlador > escalonada > ingênua.
- O resultado absoluto depende muito do valor da partida. Por isso a banca precisa ver as três linhas, não só o caso-base.
- Com partida barata, o controlador liga e desliga quase todo dia (ele se aproxima da ingênua em partidas). O ganho dele vem de evitar partidas caras.
- O cenário B é o mais sensível: com 150 µV, a ingênua dá prejuízo; com 15 µV, ela ainda dá. O ganho do controlador sobre a ingênua fica em torno de R$ 1,5 milhão por ano nos dois extremos (150 µV e 15 µV). O que muda é a distância para o ótimo, que diminui quando a partida é barata.
- O solver (HiGHS) imprimiu avisos de solução intermediária no B com 15 µV, mas terminou com código 0 e resultado ótimo. Os avisos não indicam erro.

Escrito para: o Igor.
