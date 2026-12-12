Leia primeiro, antes de qualquer código: o TCC em TCC_Igor_Kaua fase 3 editada v3.docx (capítulos 5 a 8 principalmente), o CLAUDE.md, o README.md e docs/pesquisa_tcc_fase3.md. Depois olhe o código que já existe em app, simulacao, firmware e testes. Não apague nada sem me perguntar.

## O projeto mudou
Antes era um módulo de proteção contra ripple. Isso foi abandonado. Agora é um controlador supervisório para eletrolisadores PEM. A cada hora ele decide se vale operar, quantas pilhas ligar e com que carga, comparando valor do H2, custo da energia, custo de desgaste e custo de partida. Ele começa com fórmulas e aprende com o tempo: corrige a taxa de desgaste (mínimos quadrados recursivos) e o erro da previsão do tempo. Ele roda acima do CLP e nunca toca na segurança. Dois cenários: A, planta piloto da EDP no Pecém (solar dedicada, dados de Silva 2024); B, eletrolisador do mesmo porte ligado a um conjunto eólico do RN com cortes do ONS (João Câmara III). Entrega do TCC em 18/12/2026, somos dois alunos (Igor e Mário).

## O problema que precisamos resolver: como provar para a banca
Não temos planta nem equipamento físico. Nem CLP, nem ESP32. Um replay de um dia gravado não basta, porque a banca pode achar que o resultado foi só calculado pelo Claude. Quero provar que o sistema funciona de ponta a ponta com aplicativos de verdade conectados entre si, formando um canal. Isso se chama software-in-the-loop (simulação em malha com o controlador real conversando com uma planta simulada).

## A ideia (a minha opinião, para você criticar)
Um aplicativo web em Python que integra e mostra tudo, em tempo acelerado, com gráficos, tabelas, preços, decisão e motivo. Por cima, um modelo 3D da planta e do painel, só para apresentação. Por baixo, programas separados, cada um no seu processo:

1. Planta simulada: usina solar (pvlib com irradiação real do dia), clima, inversor e as pilhas do eletrolisador, com a taxa de desgaste ESCONDIDA do controlador. Ela expõe sensores e recebe setpoints como uma planta real, por Modbus.
2. CLP simulado por outro software (por exemplo OpenPLC, ou um CLP virtual com pymodbus), com um programa que aplica limites, intertravamentos, carga mínima e watchdog. Ele pode recusar pedidos do controlador. Mostrar o CLP atuando é parte da prova.
3. Controlador com a IA (API), que só fala com o CLP, nunca direto com a planta (como o TCC promete na seção 8.3).
4. ESP32 simulado no Wokwi, rodando o programa de microcontrolador, que pede a decisão à API e a envia ao CLP.
5. Painel web, com 3D, gráficos e o log das mensagens trocadas.

Exemplo do que quero ver: uma nuvem vai passar, o simulador da planta informa a queda de potência, a IA decide manter a pilha A em espera em vez de desligar (cada partida custa 150 µV de desgaste), o painel mostra a decisão e o motivo, o sinal vai ao CLP, o CLP executa e a planta reage. Quero também um botão para a banca injetar uma nuvem ou um corte ao vivo e ver a decisão mudar.

Sobre as placas solares: o controlador pode ter controle sobre o inversor, como um limite de potência (a usina tem cerca de 3 MWp para um eletrolisador de 1,25 MW). Mas isso deve seguir a lógica do projeto: nunca jogar fora energia que poderia ser usada. O 50% que eu citei era só um exemplo hipotético. Avalie se o setpoint do inversor entra no escopo e, se entrar, diga o que muda no Quadro 1 do TCC.

## O que o canal prova e o que não prova
Prova que o sistema funciona de ponta a ponta. Não prova sozinho que a decisão é boa. Isso depende das outras provas: consumo simulado perto de 63,04 kWh/kg (Silva 2024), controlador contra regras fixas, ótimo exato com HiGHS, planilha de conferência de um dia, reprodução de Pontes et al. (2024). Os testes podem mostrar que o projeto não funciona, e isso também é resultado, se for honesto.

## Defesa contra "o simulador é seu"
- Simulador e controlador são programas separados, e o controlador não enxerga a taxa de desgaste escondida.
- O sol vem do pvlib, as restrições vêm do ONS (dados reais), o PLD vem da CCEE. Nada inventado.
- Cada mensagem entre os apps fica num log com data e hora.
- Fixamos o dia de demonstração antes de ver o resultado, com uma regra escolhida de antemão (por exemplo, o dia de maior corte do ano), e guardamos o hash SHA-256 do arquivo de entradas e decisões, que escrevemos no TCC. Mostre também pelo menos um dia em que o controlador não ganha tanto.
- Git com histórico, testes automáticos, e nós dois precisamos saber rodar e explicar tudo.

## Dados
- ONS, restrições eólicas: arquivos RESTRICAO_COFF_EOLICA_2025_MM.csv estão em Downloads (vou mover para dados). Confira se os 12 meses estão completos. Separador ponto e vírgula, dados semi-horários, colunas listadas em docs/pesquisa_tcc_fase3.md.
- Faltam: PLD horário do Nordeste (CCEE) de 2025 e o clima. Para o clima considere a Open-Meteo (previsões arquivadas), mas teste uma consulta real antes, porque as fontes divergem sobre o início do arquivo.
- O TCC cita INMET e PVWatts do NREL e o modelo H2A do DOE como conferências externas. Diga se vale a pena manter cada um, dado o prazo.

## O que quero de você agora, antes de escrever código
1. Diga o que está inconsistente entre o TCC e o código existente.
2. Faça um brainstorm comigo sobre a arquitetura acima. Para cada decisão importante me dê pelo menos 2 caminhos com vantagens e desvantagens: qual CLP simulado usar, como o ESP32 do Wokwi alcança a API (o Wokwi roda na nuvem e não enxerga o localhost; pesquise a documentação e teste, não presuma), qual protocolo entre os apps, onde roda o modelo 3D.
3. Não concorde comigo por padrão. Aponte furos antes de validar.
4. Proponha etapas pequenas, cada uma com critério de pronto que eu consiga conferir.
5. Diga o que cortar primeiro se o prazo apertar. Minha sugestão: o modelo 3D. O que não pode cair: planta simulada, CLP simulado com limites, controlador e o log das mensagens.
6. Depois que decidirmos, atualize o CLAUDE.md para refletir o projeto atual, e registre as decisões em docs/.

Regras: nenhum resultado vale só porque você calculou. Cada um deve ser conferido por outro caminho. Trabalhe uma etapa por vez e me mostre a prova antes de seguir.
