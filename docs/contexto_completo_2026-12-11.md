# Contexto completo do projeto (estado em 11/12/2026)

Escrito para: o Igor, e para qualquer nova conversa com o assistente retomar o trabalho sem perder nada.

## 1. O que é o projeto

TCC de Igor Kauã (Técnico Integrado em Eletrotécnica, IFRN Campus João Câmara). Um **controlador supervisório** para um conjunto de eletrolisadores PEM (membrana de troca protônica, que separa água em hidrogênio e oxigênio com eletricidade). Tudo por simulação em Python, com programas separados que conversam por rede Modbus TCP, como em uma planta real.

O controlador decide, hora a hora, quais pilhas ligar e com qual carga, para dar o maior valor possível: valor do hidrogênio menos o desgaste das pilhas, menos a energia comprada da rede e menos o custo de cada partida.

## 2. Os dois cenários

- **Cenário A (Pecém):** planta solar dedicada. A energia do sol é grátis e não há rede. Dia de referência: 28/04/2025.
- **Cenário B (João Câmara III):** eletrolisador ligado ao parque eólico Cumaru. O corte do ONS (energia que seria desperdiçada) é grátis. O resto é comprado da rede pelo PLD horário (CCEE) mais a tarifa Cosern (A4 Verde: R$ 157,3/MWh fora da ponta, R$ 2.662/MWh na ponta, ponta de 18h a 20h, demanda de R$ 607 mil por ano). Dia de referência: 27/04/2025 (no 28/04 não houve corte).

## 3. Arquitetura (programas e portas)

Cada peça é um programa separado. A malha está em `malha/` (sobe e para tudo) e `planta_virtual/malha.py` (roda o dia).

| Programa | Porta | O que faz |
|---|---|---|
| planta (`planta_virtual/servidor.py`) | 5200 | Modelo físico: sol, pilhas, H₂, consumo. Registradores HR4 a HR22 com as medições |
| sensores (10 programas) | 5101 a 5110 | Cada um lê um registrador da planta, com erro típico do sensor |
| CLP (`clp/servidor.py`) | 5020 | Recebe o pedido da API, aplica (ou recusa) a carga, guarda os sensores e o estado (IR14) |
| retificador (`conversor/retificador.py`) | 5300 | Entrada AC, saída DC (eficiência 94,61%), perdas |
| tanque (`armazenamento/tanque.py`) | 5400 | Nível de H₂ (capacidade estimada de 500 kg), produção, cheio |
| API (`api/main.py`, FastAPI) | 8000 | Decide (controlador), respeita as restrições de segurança, envia ao CLP |
| painel (`painel/`) | 8090 | Interface estática; a aba de IA lê a API a cada 2 s |

Sensores (porta, registrador da planta, erro típico):
- potência solar 5108 (2%), corrente A 5101 (1%), corrente BC 5110 (1%), vazão H₂ 5109 (1%)
- temperatura do ar 5103 (2%, real, Open-Meteo), umidade 5104 (3%, real)
- temperatura da pilha 5102 (1%, estimativa), pressão 5105 (2%, estimativa), condutividade 5106 (5%, estimativa), pureza H₂ no O₂ 5107 (5%, estimativa)

Fluxo de uma hora: planta calcula o sol → API lê os sensores e as restrições → controlador decide → CLP aplica ou recusa → planta calcula consumo e H₂ → planta publica as medições (HR4 a HR22) → retificador e tanque leem a planta.

Para subir tudo: `python -m malha.subir_tudo subir`. Para parar: `python -m malha.subir_tudo parar`. Rodar o dia: `python -m planta_virtual.malha`. Rodar as rodadas com eventos: `python -m malha.simular [nomes]`.

## 4. Premissas principais (`controlador/premissas.py`)

Cada número tem a origem anotada no arquivo. Os principais:
- **Custo de partida:** 150 µV por partida (Tegani et al., 2026). Vale R$ 1.015 por partida, com troca de R$ 1,44 milhão (15% de US$ 1.400/kW). **Unidade não confirmada: por célula ou por pilha.** Se for por pilha, vale cerca de R$ 8.
- **Desgaste:** 6 µV/h em operação, com fator de carga (3,5 vezes em carga baixa, 1 vez a partir de 50%); parada de 2,5 µV/h; fim de vida em 10% da tensão inicial (2,114 V, por célula).
- **Janela de espera:** 2 h. Pilha parada até 2 h religa sem partida. Mínimo de 2 h entre partidas.
- **Hidrogênio:** R$ 22/kg. É **valor de referência**: custo evitado (o H₂ substitui o cinza no resfriamento do turbogerador), não receita.
- **Eletroquímica:** Faraday; tensão de célula V = 1,695 + 0,439 · carga; 63,04 kWh/kg; auxiliares 10,65%; retificador 94,61% (Silva, 2024).
- **Planta solar:** desempenho de 76% (validado contra o SAM: 4.999 MWh no ano, contra 5.065 MWh do modelo, diferença de 1,3%).
- **Limites de segurança:** temperatura da pilha 70 °C (carga limitada a 50% acima disso), pressão 35 bar, condutividade 1 µS/cm, pureza do H₂ no O₂ 2%. Os valores de 70 °C, 35 bar e 1 µS/cm são estimativas (não há norma fechada para esse caso).
- **Tanque:** 500 kg (estimativa; o volume de Pecém não foi encontrado).
- **Restrições:** sensor de processo com falha (que não seja o sol) para as pilhas (carga zero) por segurança.

## 5. Resultados até hoje

### 5.1 Anual 2025 (sem falhas), H₂ a R$ 22/kg

**Cenário A (sol):**

| Custo por partida | Ingênua | Escalonada | Controlador | Ótimo |
|---|---|---|---|---|
| 150 µV (caso-base) | R$ 118 mil | R$ 155 mil | R$ 422 mil | R$ 431 mil |
| 50 µV | R$ 612 mil | R$ 653 mil | R$ 689 mil | R$ 746 mil |
| 15 µV | R$ 785 mil | R$ 828 mil | R$ 857 mil | R$ 915 mil |

**Cenário B (corte e rede), margem anual:**

| Custo por partida | Ingênua | Escalonada | Controlador | Ótimo |
|---|---|---|---|---|
| 150 µV (caso-base) | −R$ 789 mil | −R$ 962 mil | R$ 718 mil | R$ 925 mil |
| 50 µV | −R$ 295 mil | −R$ 468 mil | R$ 1.157 mil | R$ 1.352 mil |
| 15 µV | −R$ 122 mil | −R$ 296 mil | R$ 1.402 mil | R$ 1.535 mil |

A ordem entre as estratégias não muda em nenhum valor: ótimo ≥ controlador > escalonada > ingênua. O ótimo é uma régua (conhece o dia inteiro); nenhum operador real chega a ele.

### 5.2 Malha completa (um dia, 28/04 no A e 27/04 no B)

| Rodada | H₂ (kg) 150 µV | H₂ (kg) 50 µV | H₂ (kg) 15 µV |
|---|---|---|---|
| A normal | 48,2 | 49,7 | 48,2 |
| A nuvem (sol a 30% das 11h às 13h) | 11,0 | 12,4 | 32,4 |
| A falha de sensor (10h às 13h) | 5,9 | 33,6 | 32,2 |
| A falha de CLP (10h às 13h) | 5,9 | 33,6 | 32,2 |
| B normal | 363,0 | 441,6 | 441,6 |
| B eventos (corte zero 8h às 15h; PLD ×3 na ponta) | 363,0 | 421,3 | 416,2 |
| B falha de sensor | 312,3 | 376,4 | 376,4 |
| B falha de CLP | 312,3 | 376,4 | 376,4 |

Leituras principais:
- A perda de uma falha de três horas no A depende do custo da partida: com 150 µV a pilha não religa (42 kg perdidos); com 50 e 15 µV religa às 13h (perda de 16 kg, a produção das três horas).
- O B é estável entre 15 e 50 µV (decisões idênticas hora a hora). Com 150 µV a decisão muda.
- No B, a previsão do corte ("mesmo horário do dia anterior") falha em dias sem corte: no dia 28/04 a planta comprou R$ 5.708 de energia para produzir R$ 4.073 de H₂.

### 5.3 Controlador com a histerese corrigida

Em 11/12 foi achado e corrigido um erro de segurança: a histerese do controlador mantinha uma pilha ligada mesmo com o limite de segurança zerado. Testes em `testes/test_ao_limite_nao_e_furado_pela_histerese.py`. As rodadas sem falha não mudam.

## 6. Decisões já tomadas (com quem)

- **Destino do H₂** (Igor, 10/12): consumo interno; R$ 22/kg é custo evitado, não receita. O tanque fica fora da decisão, porque no cenário A o preço é fixo e guardar não rende.
- **Custo de partida** (Igor, 10/12): caso-base de 150 µV (Tegani). Sensibilidade com 50 e 15 µV, sem mudar o arquivo de premissas.
- **Correção de segurança** (assistente, 11/12, por ser regra já acordada): histerese respeita o limite.
- **CLP fora conta como hora parada** (assistente, 11/12): a volta é cobrada como partida.
- **Subida dos programas:** espera de 30 s por porta e erro explícito (assistente, 11/12).
- **Escopo:** o controlador supervisório é o foco do TCC (não o filtro de ripple, que era o começo do trabalho).

Todas as decisões do assistente estão em `DECISOES.md`.

## 7. Pendências abertas

1. **Unidade do custo de partida (Tegani et al., 2026): por célula ou por pilha?** Muda o caso-base em cerca de cem vezes. Prompt pronto em `docs/prompt_tegani_unidade.md`. Aguardando a resposta do agente de pesquisa do Igor.
2. **CLAUDE.md:** já existe na raiz, com 65 linhas de regras do projeto. O texto do modo autônomo não foi aplicado, para não apagar as regras. Igor escolhe: substituir, acrescentar no fim ou guardar em arquivo separado. Está em `DECISOES.md`.
3. **IA (item 4):** Igor vai explicar a melhoria que quer e enviar a foto da identidade visual da interface da IA. A correção por faixa de irradiância (módulo pronto) não melhorou o ano de 2025 (R$ 422.233 com, R$ 422.236 sem).
4. **Interface da IA e identidade visual:** aguardando a foto e a explicação do Igor.
5. **3D da planta:** Igor faz o artefato; depois o assistente conecta. Ainda não recebido.
6. **Tanque e retificador:** já estão na malha (leitura hora a hora). Integração com a decisão não é necessária, porque o H₂ é consumo interno e o tanque fica fora da decisão.

## 8. Limitações que precisam ser ditas na banca

Estão em `docs/limitacoes.md`. Principais:
- O custo de partida domina o resultado (e a unidade ainda não está confirmada).
- O tanque não tem saída modelada e o volume de Pecém não foi encontrado.
- A previsão do corte no B é a mais simples possível e falha em dias sem corte.
- O ótimo é uma régua, não um operador real.
- O CLP é um programa de demonstração, não um CLP industrial. Os limites de segurança são estimativas.
- O histórico de saúde fica na memória da API (zera se ela reiniciar).
- Os túneis da Cloudflare (Wokwi, ESP32) são temporários; o ESP32 no Wokwi não conecta desde a instabilidade do serviço.

## 9. Como conferir que está tudo funcionando

- Suíte de testes: `python -m pytest testes -q`. Algumas partes precisam da pilha no ar: subir antes com `python -m malha.subir_tudo subir`. Último resultado: **237 passaram** (11/12/2026).
- Registros do dia: `docs/registro_2026-12-05/`, `docs/registro_2026-12-10/`, `docs/registro_2026-12-11/`. Cada um com o texto, os dados (CSV), o código alterado e os prints.
- Diário de mudanças (o que é bom, o que é ruim e o que muda no texto): `docs/diario_de_mudancas.md`.
- Decisões do assistente e pendências: `DECISOES.md` (na raiz).

## 10. Arquivos de referência

- Plano e checklist: `docs/checklist_funcoes_tcc.md`, `docs/superpowers/specs/2026-12-05-controlador-supervisorio-design.md`.
- Texto do TCC: `TCC_Igor_Kaua fase 3 editada v6.docx` (e as versões anteriores). O texto do TCC é a referência para o código.
- Artigo de Silva (2024), dissertação: `docs/referencias/silva_2024_dissertacao.pdf`.
- Premissas com origem: `controlador/premissas.py`.

Escrito para: o Igor.
