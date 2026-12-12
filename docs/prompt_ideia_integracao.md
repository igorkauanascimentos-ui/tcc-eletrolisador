Quero te explicar uma ideia específica, a de como vamos PROVAR para a banca que o nosso sistema funciona, já que não temos planta, CLP nem ESP32 físicos. Você já leu o TCC. Aqui é só essa ideia. Quero que você entenda o raciocínio, critique, e a gente decida junto como fazer.

## O raciocínio
Se eu chegar com um site bonito, com 3D e gráficos, ele não prova nada. Se eu mostrar só o resultado de um dia simulado, a banca pode achar que foi calculado e desenhado, sem nada funcionando de verdade. Eu quero que exista um sistema vivo, em que programas diferentes trocam informação entre si, e a gente consiga mostrar que a decisão nasceu desse caminho, e não de um número escrito pelo Claude.

O nome técnico disso é simulação em malha (software-in-the-loop): o controlador real conversa com uma planta simulada, como conversaria com uma planta de verdade, e a planta reage ao que ele manda. A malha se fecha: a planta informa, o controlador decide, o CLP executa, a planta muda, e isso volta como nova informação.

## Como eu imagino o canal
Programas separados, cada um no seu processo, que só se falam por mensagens (Modbus e HTTP), nunca compartilhando variáveis internas:

1. Planta virtual: simula a usina solar (potência calculada com dados reais de irradiação), o inversor e as pilhas do eletrolisador. Ela tem um estado interno que o resto não enxerga, como a taxa de desgaste verdadeira das pilhas. Ela expõe sensores (tensão, corrente, temperatura, potência disponível) e recebe comandos, como uma planta real.
2. CLP virtual, em outro software: lê os sensores da planta, recebe pedidos do controlador, aplica seus próprios limites (carga mínima, intertravamentos, watchdog) e só então comanda a planta. Ele pode recusar um pedido. Mostrar isso acontecendo é parte da prova.
3. Controlador com a IA: só fala com o CLP, nunca com a planta. Lê o que o CLP lê, decide, pede. É o que o TCC promete na seção 8.3.
4. ESP32 no Wokwi: o programa de microcontrolador, que pede a decisão e envia o pedido.
5. Painel web com o modelo 3D: desenha o que está passando no canal. Ele só MOSTRA mensagens reais, nunca resultados pré-calculados.

Exemplo: o simulador de sol informa que vai passar uma nuvem. A planta virtual reduz a potência. O CLP lê, o controlador decide manter uma pilha em espera para não pagar uma partida (150 µV), o pedido vai ao CLP, que executa. O painel mostra a decisão, o motivo e o 3D reagindo. Em seguida, a tensão sobe um pouco, e o controlador usa isso para ajustar sua estimativa de desgaste, sem nunca ver o valor verdadeiro escondido na planta.

Um exemplo hipotético de controle sobre as placas: limitar a potência do inversor. A usina tem cerca de 3 MWp para um eletrolisador de 1,25 MW, então esse setpoint faria sentido, desde que nunca desperdice energia aproveitável. Avalie se entra no escopo, e diga o que mudaria no Quadro 1 do TCC.

## O que precisa existir para isso ser sério (as correções que eu quero)
Quero que você proponha como garantir cada ponto abaixo e me diga onde discorda.

- Barreira de informação. O controlador só pode ver o que um sensor real daria: com ruído, amostragem e atraso. Nada de ler o estado interno da planta. A taxa de desgaste verdadeira fica escondida e ele precisa descobri-la.
- Entradas exógenas reais, estado interno simulado. Sol, vento, cortes do ONS e PLD são dados reais e não dependem da decisão. O estado das pilhas depende da decisão, e por isso a malha precisa ser fechada. Não confundir replay de dado com simulação em malha.
- Mesma planta, mesmo dia, para todos. As regras fixas (ingênua e escalonada) e o controlador rodam pelo mesmo canal, na mesma planta, com as mesmas entradas, para a comparação ser justa.
- Falhas injetadas. Mostrar o sistema aguentando: CLP recusando um pedido, API fora do ar, sensor fora da faixa, perda de comunicação (o watchdog volta ao modo padrão). Isso prova a promessa do TCC de que a segurança continua com o CLP.
- Perturbação ao vivo. A banca escolhe: injetar nuvem, cortar a energia, mudar o preço. Ver a decisão mudar na hora é muito mais difícil de acusar de gravado.
- Reprodutibilidade. Mesma entrada e mesma semente aleatória dão a mesma saída em qualquer computador. Cada mensagem do canal vai para um log com data e hora, e cada linha pode carregar o hash da anterior, para mostrar que o log não foi editado depois.
- Dia de demonstração escolhido antes. A regra de escolha é fixada antes de ver o resultado (por exemplo, o dia de maior corte do ano). Guardamos o hash SHA-256 do arquivo de entradas e escrevemos no TCC. Mostrar também um dia em que o controlador ganha pouco ou perde, para não parecer escolha a dedo.
- Separar o que cada prova prova. O canal prova que o sistema funciona de ponta a ponta. Não prova que a decisão é boa nem que o modelo é fiel. Isso fica com as outras conferências do TCC (63,04 kWh/kg de Silva 2024, comparação com regras fixas, ótimo exato com HiGHS, planilha de um dia, reprodução de Pontes et al. 2024).

## Limites que a gente precisa dizer com honestidade
- O CLP é um software, não um CLP físico. O ESP32 é simulado. O desgaste vem de modelo da literatura (Tegani et al. 2026), não de medição de longo prazo.
- A conclusão correta para a banca é: "a arquitetura funciona e se comporta como esperado em simulação com dados reais", e não "funciona na planta do Pecém".
- Se os testes mostrarem que o controlador não ganha das regras fixas, isso é resultado. Melhor o TCC dizer isso do que esconder.

## O que quero de você
1. Me diga com suas palavras como entendeu a ideia, para eu ver se transmiti certo.
2. Diga o que discorda, o que é caro demais para 13 dias e o que está faltando para ser sério.
3. Para cada decisão grande, me dê pelo menos 2 caminhos com vantagens e desvantagens: qual CLP virtual, como o Wokwi alcança a API (ele roda na nuvem e não enxerga o localhost; pesquise e teste, não presuma), qual protocolo entre os apps, como fazer o log com hash, onde roda o 3D.
4. Proponha uma ordem de construção em etapas pequenas, cada uma com um critério de pronto que eu consiga conferir, começando por um canal mínimo funcionando (planta virtual, CLP, controlador) antes de qualquer coisa bonita.
5. Diga o que cortar primeiro se o prazo apertar. Minha opinião: o 3D, depois o painel. O que não pode cair: planta virtual, CLP com limites, controlador, log das mensagens e as falhas injetadas.

Decida junto comigo. Não concorde por padrão e aponte furos antes de validar.
