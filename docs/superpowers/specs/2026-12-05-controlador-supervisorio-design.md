# Controlador supervisório para eletrolisador PEM: design (rascunho para aprovação)

Escrito para: Igor, para aprovar antes do plano de etapas.

## Intenção

Provar à banca que o controlador supervisório funciona de ponta a ponta, em malha fechada, com dados públicos reais, e que a decisão nasce do caminho entre programas separados, e não de um número escrito à mão. Não há planta, CLP nem ESP32 físicos. A prova é por simulação em malha, com as conferências do TCC.

## Metas

- Cenário A (usina solar dedicada, Pecém) e cenário B (eletrolisador ligado a conjunto eólico com corte do ONS, subestação João Câmara III).
- Mostrar que o controlador ganha dinheiro sobre as três regras fixas, com faixa em R$/ano.
- Demonstração ao vivo com um dia real de nome forte, escolhido por regra antes de ver o resultado.
- Falhas injetadas e perturbações escolhidas em um menu de 5 eventos.

## Não metas

- Não provar que funciona na planta do Pecém ou em qualquer planta real.
- Não provar que o aprendizado converge com dado real de desgaste (não existe esse dado).
- Não usar a palavra "inteligência artificial" na banca. Dizer "controlador supervisório" e "estimação recursiva".
- Não controlar o setpoint do inversor (fica como trabalho futuro).

## Decisões

1. **ESP32 fala com a API por HTTP.** O ESP32 pede a decisão a cada hora, recebe a resposta e grava o histórico. Ele não lê a planta.
2. **A API fala com o CLP por Modbus TCP.** A API lê os sensores e envia os pedidos pelo CLP.
3. **CLP de demonstração: OpenPLC** (código aberto, Modbus TCP na porta 502). Os limites (carga mínima, pedido fora de faixa, watchdog) são escritos por nós. Se o OpenPLC não instalar em um dia, o CLP vira um servidor Modbus em Python com as mesmas regras, e o TCC diz isso.
4. **API em servidor público com HTTPS.** Para o ESP32 no Wokwi alcançar. Primeiro teste: servidor de teste e um ESP32 no Wokwi lendo uma resposta dele. Se falhar, avaliar o gateway privado do Wokwi (plano pago; preço a confirmar em wokwi.com/pricing).
5. **Planta virtual em processo separado**, com a taxa de desgaste verdadeira escondida. Ela não aparece em nenhuma porta de comunicação.
6. **Controlador só fala com o CLP.** Nunca lê o estado interno da planta.
7. **Cada estratégia roda do zero**, com a mesma semente. Controlador, regra ingênua, regra escalonada, regra sempre ligada (cenário B) e o ótimo (HiGHS) como régua.
8. **Log com encadeamento de hashes**, escrito pelo CLP. A ponta da cadeia é registrada antes da banca (no TCC).
9. **Dia de demonstração**: escolhido por regra fixada antes (maior queda de irradiação em A; maior corte no ano em B, após o total anual). O hash do arquivo de entradas vai no TCC. Também mostramos um dia em que o controlador ganha pouco.
10. **Decisão determinística.** A decisão fica na API. O ESP32 só transporta. Variações de tempo do Wokwi não mudam a decisão.
11. **Dados**:
    - ONS: arquivo de restrição por usina, 12 meses de 2025. Cenário B usa o conjunto de João Câmara III com maior corte anual: Conj. Cumaru (903 mil MW·meia-hora no ano, cerca de 451 mil MWh). Unidade: MW médio por meia hora, confirmada pela relação "geração referência − geração = não realizada" em 114 mil de 132 mil linhas comparáveis (o dicionário ainda não foi encontrado).
    - CCEE: PLD horário do Nordeste, 2025, como está.
    - Clima: cenário A com série de satélite para Pecém (NASA POWER ou Open-Meteo, a confirmar, com início do histórico verificado antes). Cenário B com série do ponto de João Câmara; INMET A304 Natal como conferência.
    - Todos os dados em horário de Fortaleza (UTC-3).
12. **Perturbações**: menu de 5 eventos já testados (nuvem, preço alto, API fora, sensor fora de faixa, CLP recusa). A banca escolhe o evento, não o valor.
13. **Linguagem**: "controlador supervisório" e "estimação recursiva" na banca.

## Arquitetura

Cinco processos, que só trocam mensagens:

- **Planta virtual** (Python): irradiação ou vento (dados reais), inversor, pilhas com estado escondido. Expõe sensores com ruído e atraso.
- **CLP** (OpenPLC ou Python): lê sensores, aplica limites, recusa pedidos fora de faixa, comanda a planta. Escreve o log.
- **Controlador / API** (Python, servidor público): lê o CLP, decide com as regras de custo, envia pedidos.
- **ESP32 no Wokwi**: pede decisão à API a cada hora, grava histórico, mostra resultado.
- **Painel web 2D**: mostra mensagens reais do log. Sem número calculado na tela.

Ligações: planta ↔ CLP (Modbus TCP, interno); CLP ↔ API (Modbus TCP, rede); ESP32 ↔ API (HTTPS).

## Ordem de construção (com critério de pronto)

| # | Etapa | Critério de pronto |
|---|---|---|
| 1 | Dados: 12 meses ONS, PLD, clima; dicionário confirmado | Arquivos locais; script que falha se faltar mês ou hora; unidade confirmada |
| 2 | Escolha do dia A e do dia B por regra | Arquivo de entradas de cada dia, hash gravado |
| 3 | Modelo da planta com parâmetros de Silva | Consumo simulado comparado com 63,04 kWh/kg; teste automático |
| 4 | Planta virtual em processo separado | Taxa escondida não aparece em nenhuma porta |
| 5 | CLP com limites | Pedido fora de faixa é recusado e registrado |
| 6 | Controlador com regras de custo na API | Malha fechada de 24 h sem violar limites; log com hash |
| 7 | Regras fixas e ótimo com HiGHS | Tabela de comparação por um comando |
| 8 | ESP32 no Wokwi pedindo decisão à API | Log do Wokwi igual ao da etapa 6 no mesmo dia |
| 9 | Falhas injetadas (API fora, CLP recusa, sensor fora de faixa, sem comunicação) | Cada falha com resultado registrado |
| 10 | Painel 2D com mensagens do log | Só dados vindos do log |
| 11 | Estimação recursiva da taxa (planta virtual) | Convergência dentro de faixa definida antes de rodar |
| 12 | Ganho em R$/ano, cenários A e B | Faixa com sensibilidade ao preço do H₂ e ao custo de troca |
| 13 | 3D | Só se sobrar tempo |

**Cortes, nesta ordem, se o prazo apertar:** 13 (3D), depois o painel além do 2D, depois o cenário B, depois a demonstração de estimação ao vivo (vira seção do TCC). Não cortar: 4, 5, 6, 8 e 9.

## Limites que vão para o TCC

- CLP de demonstração é software (OpenPLC ou Python), não um CLP físico. ESP32 é simulado.
- Desgaste vem da literatura (Tegani et al., 2026), não de medição de longo prazo.
- Conclusão correta: a arquitetura funciona e se comporta como esperado em simulação com dados reais. Não: funciona na planta do Pecém.
- Se o controlador não ganhar das regras fixas num dos cenários, isso é resultado e entra no TCC.

## Pendências

- Confirmar início do histórico do clima do Pecém antes de comparar com Silva (2024).
- Dicionário do ONS ainda não encontrado; a unidade foi conferida pelos dados (ver decisão 11).
- CCEE bloqueia download automático (erro 403). Igor baixa manualmente o PLD horário 2025 (Nordeste) de https://dadosabertos.ccee.org.br/dataset/pld_horario e salva em `Downloads\pld_ccee_2025\`.
- Dias de demonstração candidatos (ver `dados_demo/_candidatos_dias.json`): A = 2025-04-28 (nuvens 100% ao meio-dia); B = 2025-10-02 (maior corte do Cumaru). Escolha final e hash no TCC depois da conferência.
- Clima do Pecém: Open-Meteo responde com irradiação, nuvens e vento horários para 2025 (testado). Comparação com Silva (2024) ainda não feita.
- Teste Wokwi → API pública: **passou** (ESP32 simulado fez GET /oi e POST /decisao pelo túnel Cloudflare, ambos com código 200). O túnel é temporário: o endereço muda se o túnel reiniciar, e só funciona com o computador ligado. Para a banca, a API precisa de hospedagem fixa (pendente).
- Preço do gateway privado do Wokwi, se o teste público falhar.
- Download dos 11 meses restantes de 2025 (cerca de 2,5 GB em Downloads), com aprovação do Igor.
- Textos do TCC que ainda dizem "inteligência artificial" (seções 5.8 e 6.3): aguardam aprovação do Igor.
- Figuras de blocos, ligação e fluxograma: refazer depois de construído.
