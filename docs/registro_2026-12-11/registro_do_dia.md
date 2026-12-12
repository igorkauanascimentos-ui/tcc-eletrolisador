# Registro do dia 11 de dezembro de 2026

Escrito para: o Igor, para o TCC (registro diário: falhas na malha, correção de segurança e resultados).

## 1. Eventos de falha na malha

Duas falhas, nos dois cenários, entre 10h e 13h (horas 10, 11 e 12):
- **falha de sensor:** o sensor de corrente da pilha A para. O CLP marca a falha no registrador de estado, a API vê a falha e as pilhas param por segurança.
- **falha de CLP:** o CLP inteiro fica fora. A API não responde (503), a malha registra a hora sem decisão e a API conta a hora como parada.

Como a malha derruba e religa os programas: `malha/subir_tudo.py` (`derrubar` e `reerguer`). A malha espera o CLP marcar a falha de verdade (até 8 s), em vez de esperar um tempo fixo. A primeira versão esperava 1,2 s e a API não via a falha.

## 2. Resultados (dia 28/04/2025 no A, dia 27/04/2025 no B)

| Rodada | H₂ (kg) | Partidas | Recusas do CLP | Observação |
|---|---|---|---|---|
| A normal | 48,2 | 1 | 0 | referência |
| A falha de sensor | 5,9 | 1 | 0 | para às 10h e não religa |
| A falha de CLP | 5,9 | 1 | 3 | para às 10h e não religa |
| B normal | 363,0 | 1 | 0 | referência |
| B falha de sensor | 312,3 | 2 | 0 | para 3 horas e religa às 13h |
| B falha de CLP | 312,3 | 2 | 3 | para 3 horas e religa às 13h |

**O que isso mostra:**
- No A, uma falha de três horas no meio do dia custa 42 kg de H₂ (cerca de R$ 930). O motivo não é a falha em si: depois de parar, religar custa uma partida de R$ 1.015, e o sol das 13h às 16h (entre 370 e 460 kW) não paga essa partida. O controlador deixa a pilha parada até o fim do dia. Isso é coerente com a premissa, mas o número depende totalmente do custo da partida (ver registro de 10/12, seção 7).
- No B, a parada de três horas custa 51 kg (cerca de R$ 1.120 de H₂), mas a pilha volta às 13h, porque o corte grátis ainda está alto e compensa a partida.
- As falhas de sensor e de CLP dão o mesmo resultado nos dois cenários. Isso é esperado: nas duas, a pilha para e a volta é uma partida.
- A compra da rede no B é a mesma nas rodadas normal e de falha (7.154 kWh). Não é erro: nas horas 10 a 12 o corte (82 a 109 MW da usina) cobre todo o consumo, então não há compra nessas horas.

Saídas horárias em `dados/`.

## 3. Correção de segurança (importante)

Durante a investigação da falha de sensor, achei que a **histerese do controlador furava o limite de segurança**. Quando a pilha já estava ligada a 20% e o limite era zero, a histerese (margem de R$ 20) mantinha os 20%. Ou seja, com sensor com falha, a pilha continuava operando.

- Corrigido em `controlador/decisao.py`: a histerese só mantém a carga anterior se ela estiver dentro do limite de segurança.
- Teste: `testes/test_ao_limite_nao_e_furado_pela_histerese.py` (3 testes).
- Efeito: nas rodadas sem falha, nada muda (o limite é 1,0). Só mudam as rodadas com falha. Antes da correção, a rodada de falha de sensor do A dava 42,3 kg de H₂ (perda de só 6 kg, porque a pilha seguia operando durante a falha). Agora dá 5,9 kg.

Isso precisa estar no texto: o controlador respeita a segurança mesmo com uma pilha já ligada. Também precisa ser testado na banca, porque foi um erro que só apareceu na malha completa.

## 4. Mudança de contagem: CLP fora conta como parada

Antes, quando o CLP ficava fora, a API continuava achando que as pilhas estavam ligadas, e a volta não era cobrada como partida. Agora a API registra a hora como parada (`/hora_sem_decisao`). Isso segue o que o watchdog do CLP faz na prática: sem pedido, as pilhas desligam.

## 5. Testes

- Suíte com a pilha no ar: **234 passaram**.
- 3 erros de `test_m_firmware` em rodada conjunta, com `PermissionError` no diretório temporário do Windows. O arquivo passa sozinho (6 de 6). É problema do ambiente, não do código.
- Teste novo de segurança (3 testes): passam.

## 6. Código alterado

- `controlador/decisao.py`: histerese respeita o limite de segurança.
- `api/main.py`: `/hora_sem_decisao`.
- `planta_virtual/malha.py`: falhas (`_aplicar_falhas`), espera do bit do CLP (`_esperar_bit_sensor`), hora sem decisão (`_decidir_seguro`).
- `malha/subir_tudo.py`: `derrubar` e `reerguer`.
- `malha/simular.py`: rodadas de falha.

Cópias em `codigo/`.

## 7. Falhas com partida barata (15 µV, R$ 102 por partida)

Mesmas rodadas, com o custo de partida em 15 µV (variável `PEM_DESG_PARTIDA_UV`, só nesta execução; o arquivo de premissas continua com 150 µV). Arquivos em `dados/*_partida15uV.csv`.

| Rodada | H₂ (kg) 150 µV | H₂ (kg) 15 µV | Partidas 15 µV | Observação (15 µV) |
|---|---|---|---|---|
| A normal | 48,2 | 48,2 | 1 | igual: sem partida extra |
| A nuvem | 11,0 | 32,4 | 2 | religa depois da nuvem |
| A falha de sensor | 5,9 | 32,2 | 2 | religa às 13h |
| A falha de CLP | 5,9 | 32,2 | 2 | religa às 13h (3 recusas) |
| B normal | 363,0 | 441,6 | 2 | |
| B eventos | 363,0 | 416,2 | 3 | compra sobe para 17.000 kWh |
| B falha de sensor | 312,3 | 376,4 | 4 | compra 7.326 kWh; custo R$ 3.195 |
| B falha de CLP | 312,3 | 376,4 | 4 | igual à falha de sensor |

**O que muda com partida barata:**
- O mecanismo que derrubava o A (42 kg perdidos) desaparece. Depois da falha de três horas, a pilha religa às 13h, e a perda fica só com as horas paradas: 16 kg, que é a produção dessas três horas.
- No B, o hidrogênio sobe em todas as rodadas (de 363 para 442 kg no normal), e o controlador religa várias vezes por dia para aproveitar o corte. Com partida barata, a falha custa mais (65 kg no B, contra 51 kg com 150 µV), porque ele religa mais e cada religada vai para o dia todo.
- O resultado depende do valor da partida em todos os cenários. Por isso a banca precisa ver os dois valores.

## 7b. Terceira linha: 50 µV (R$ 338 por partida)

Mesmas oito rodadas, com `PEM_DESG_PARTIDA_UV=50`. Arquivos em `dados/*_partida50uV.csv` e `dados/sens50_*.txt`.

| Rodada | H₂ (kg) 150 µV | H₂ (kg) 50 µV | Partidas 50 µV |
|---|---|---|---|
| A normal | 48,2 | 49,7 | 2 |
| A nuvem | 11,0 | 12,4 | 2 |
| A falha de sensor | 5,9 | 33,6 | 3 |
| A falha de CLP | 5,9 | 33,6 | 3 (3 recusas) |
| B normal | 363,0 | 441,6 | 2 |
| B eventos | 363,0 | 421,3 | 2 |
| B falha de sensor | 312,3 | 376,4 | 4 |
| B falha de CLP | 312,3 | 376,4 | 4 (3 recusas) |

Com 50 µV, o A religa depois da falha (perda de 16 kg, a produção das três horas). O B tem o mesmo resultado com 15 e com 50 µV (441,6 kg no normal e 376,4 kg na falha). Conferido hora a hora: as cargas do B normal e do B com falha de sensor são idênticas nos dois valores. No A com falha, há uma hora diferente entre 15 e 50 µV. Entre 150 e 50 µV, a decisão muda.

**Observação de processo:** a primeira rodada de 50 µV teve as falhas do B interrompidas porque a API não abriu a porta a tempo (a espera de subida era de 5 s). Corrigido: a espera agora é de 30 s, e a rodada para com erro se algum programa não abrir. As oito rodadas foram refeitas, e os números acima são dessa rodada limpa.

## 8. Pendências

- **Partida depois de falha:** feito (seções 7 e 7b). Com 15 e com 50 µV a pilha religa no A.
- **Unidade do Tegani (por célula ou por pilha):** pendente de leitura do artigo. Prompt pronto em `docs/prompt_tegani_unidade.md`.
- **CLAUDE.md:** pendente de decisão sua (ver `DECISOES.md`).
- **Falha de três horas no A:** texto precisa dizer que o resultado é consequência do custo de partida, e não de uma regra de falha.
- **Ambiente:** o erro de permissão em `test_m_firmware` precisa de uma olhada na pasta temporária do Windows.

Escrito para: o Igor.
