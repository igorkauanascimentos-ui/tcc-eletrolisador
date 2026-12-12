# Aplicativo de monitoramento (pasta app/)

Resumo: uma página web (HTML, CSS e JavaScript puros) que abre no celular ou no computador, sem loja de aplicativos e sem instalar nada. Ela mostra o filtro de capacitor de filme e o eletrolisador. Para testar sem hardware, ela reproduz **um ano de dados simulado** como se fossem dados ao vivo.

Tudo que o app mostra hoje vem da simulação. Nada foi medido na planta. O app deixa isso escrito na tela ("DADOS SIMULADOS").

## O que tem na pasta

| Arquivo | Para que serve |
|---|---|
| `app/index.html` | O site único, com três partes no topo (Planta, Laboratório, Monitoramento). |
| `app/lab_modelo.js` | O cálculo do laboratório: as mesmas equações do Python (divisor de impedâncias com ESR, ESL e C), sem constante física própria. Roda no navegador e no Node. |
| `app/lab.js` | A interface do laboratório e a navegação entre as três partes. |
| `app/dados/laboratorio.js` | Parâmetros do `config.py` e a grade de conferência calculada pelo Python (cópia da seção `laboratorio` do `resultados.json`). |
| `app/estilo.css` | O visual (claro e escuro automático, funciona em tela de celular). |
| `app/app.js` | A lógica do monitoramento: reproduz o ano, desenha os gráficos, calcula a previsão de troca. |
| `app/dados/ano_simulado.js` e `.json` | O ano simulado. O `.js` existe para a página abrir com duplo clique, sem servidor. |
| `app/servidor_demo.py` | Servidor local de teste, que também imita o `/ultimo.json` que viria do ESP32. |
| `app/capturas/` | Imagens da tela para o texto do TCC. |

## As três partes do site

1. **Planta.** Um desenho de blocos (campo solar, conversor, filtro, os dois sensores, módulo vigia, eletrolisador, celular) e um texto curto para cada peça. Os números do desenho vêm do `config.py`.
2. **Laboratório** (a parte principal para a banca). Controles: situação (sem filtro, filtro novo, filtro envelhecido), capacitância do filtro em % da original, potência do sol e ruído do sensor. A tela mostra o circuito equivalente, a corrente antes e depois do filtro (gráficos que mudam na hora), o ripple para cada capacitância, a conta passo a passo dos dois sensores em português ("sensor 1 mediu X A, sensor 2 mediu Y A, razão = Z, então a capacitância estimada é W%"), um aviso quando o filtro entra em ressonância e passa a aumentar o ripple e uma **caixa de conferência** que mostra o mesmo resultado por três caminhos: cálculo do site, resultado do Python (lido do `resultados.json`) e fórmula do livro, com a diferença entre eles.
3. **Monitoramento.** O app de acompanhamento (seis telas abaixo), com uma frase em cada tela dizendo o que mostra e por que importa, e a tela **Os dois anos**, que põe o ano com troca do filtro e o ano com o aviso ignorado lado a lado.

### Como o laboratório garante o mesmo número do Python

O `lab_modelo.js` repete as equações do `simulacao/buck.py`, do `simulacao/atuadores/filme.py` e do `simulacao/filtro.py` (ponto de operação, divisor de impedâncias com ESR, ESL e C, 80 harmônicas do conversor, pico a pico, inversão da razão em capacitância). Os parâmetros vêm do `config.py` por `simulacao/exportar_laboratorio.py`. O teste `testes/test_n_laboratorio.py` roda o JavaScript no Node.js e compara com o Python em 12 combinações (incluindo a ressonância), com tolerância relativa de 1e-9, e confere que o arquivo do site está em dia com o `resultados.json`. A conferência na tela usa a grade do Python (capacitância de 1% em 1%, potência de 5% em 5%, os mesmos passos dos controles).

Limites honestos do laboratório: o "ruído do sensor" é um erro multiplicativo sorteado em cada leitura (na planta, cada leitura é média de muitas janelas, então o erro real tende a ser menor); a estimativa de capacitância deixa de ser confiável quando a razão passa de 1 (a mesma razão pode vir de duas capacitâncias); a fórmula do livro é uma aproximação (buck ideal e só a fundamental de 10 kHz) e por isso difere de 0,3% a 24% conforme a grandeza.

## Como rodar

1. Gerar os dados (só precisa uma vez, leva cerca de 1 minuto): `python -m simulacao.ano_simulado`
2. Abrir o app, de um destes jeitos:
   - Duplo clique em `app/index.html` (funciona direto, usa o `ano_simulado.js`).
   - Ou `python app/servidor_demo.py` e abrir `http://localhost:8000/`. Para ver no celular, ligue o celular na mesma rede Wi-Fi do computador e abra `http://ENDEREÇO-DO-COMPUTADOR:8000/` (para isso, mude `127.0.0.1` para `0.0.0.0` em `servidor_demo.py`).

Atalhos para a apresentação: `index.html#monitor&dia=283&tela=filtro` abre direto no dia 283, na tela do filtro (telas: `agora`, `filtro`, `alertas`, `historico`, `prejuizo`, `comparar`); `index.html#lab&sit=velho&c=22&p=20&r=1` abre o laboratório com o filtro em 22%, potência de 20% e ruído de 1%. Para o laboratório, gere os dados com `python rodar.py` (ou `python -m simulacao.exportar_laboratorio`, que leva alguns minutos).

## As telas do monitoramento

1. **Agora.** Ripple antes e depois do filtro, potência da planta, hidrogênio por hora, estado do eletrolisador (produzindo, em espera, modo mínimo, parado à noite) e situação do filtro. Um gráfico mostra o ripple do dia até o momento, com a linha do limite de dano.
2. **Filtro.** Capacitância estimada pelos dois sensores (por exemplo, "95,0% da original"), situação (normal, aviso, trocar), previsão de troca e o gráfico do ano com os limites de aviso e de troca. Mostra também o valor real da simulação, que na planta real não existe (serve para ver o erro da estimativa).
3. **Alertas.** Lista dos alertas até o momento: aviso do filtro, troca recomendada, ripple nocivo com eletrolisador em espera, manutenção feita.
4. **Histórico.** Barras por dia, até o dia atual: hidrogênio produzido, hidrogênio não produzido por causa do ripple, horas em espera ou maior ripple depois do filtro.
5. **Prejuízo.** Prejuízo evitado acumulado em reais, e a parte que se deve só ao aviso (contra o filtro envelhecer sem ninguém perceber).
6. **Os dois anos.** Os dois anos de demonstração lado a lado, com o mesmo relógio: capacitância, maior ripple do dia e uma tabela (dia do aviso, da troca, horas em espera, hidrogênio perdido, prejuízo evitado).

## Os dois anos de demonstração

- **Módulo avisa e o filtro é trocado.** O filtro começa com 2,2 anos de idade e envelhecimento rápido (5% de perda em 3 anos, o caso mais duro da varredura). Resultado da simulação: aviso no dia 23, troca recomendada no dia 284, filtro trocado 30 dias depois (dia 314) e módulo recalibrado.
- **Aviso ignorado por anos.** O filtro começa com 9,3 anos e ninguém troca. O filtro chega a cerca de 40% da capacitância, o ripple depois do filtro volta a passar do limite e o módulo coloca o eletrolisador em espera no sol fraco (nascer e pôr do sol).

Os dias e valores acima saem da simulação com as estimativas do `config.py`. Se uma estimativa mudar, rode de novo o passo 1 e eles mudam.

## Como os dados chegam (e qual protocolo recomendo)

O firmware do ESP32 manda uma mensagem em JSON, uma vez por segundo, neste formato:

```json
{"t": 123456, "antes_pp": 0.0391, "depois_pp": 0.0062, "c_est": 0.9704, "filtro": "ok", "cmd": "normal"}
```

e, quando algo muda, um alerta: `{"tipo": "aviso", "mensagem": "..."}`.

**Recomendação: MQTT.** MQTT é um protocolo leve de publicar e assinar mensagens, feito para dispositivos pequenos. Motivos:

- O ESP32 só publica; quem quiser ver (app, planilha, sistema da manutenção) assina o assunto. Cada novo usuário não pesa no ESP32.
- Se a rede cair, o broker (o "correio" central, por exemplo o Mosquitto) pode guardar a última mensagem e avisar quando o módulo ficou mudo.
- Usa pouca banda e pouca memória, o que importa num microcontrolador.

HTTP seria mais simples de entender (o app pergunta "qual o último valor?" a cada 2 s), mas o ESP32 teria que ser um servidor, atender cada app que pergunta e não avisa sozinho quando um alerta acontece.

Situação no código:

- O firmware (`firmware/modulo_esp32/modulo_esp32.ino`) usa MQTT. **Não foi testado em hardware.**
- O navegador não fala MQTT puro; ele precisaria do MQTT sobre WebSocket (um broker como o Mosquitto liga essa opção) e de uma biblioteca JavaScript. **Isso não está feito no app.**
- O que está feito e testado: o app tem a fonte **"Ao vivo (HTTP, /ultimo.json)"**, que busca um JSON no mesmo formato a cada 2 s. O `servidor_demo.py` entrega esse JSON a partir do ano simulado, então o caminho de dados ao vivo pode ser mostrado sem hardware. Num sistema real, uma ponte pequena (um programa que assina o MQTT e serve o `ultimo.json`) fecha o caminho.

## Limitações

- Os dados são simulados com estimativas marcadas em `config.py`.
- O perfil solar é o mesmo todos os dias, com pequena variação sazonal estimada (sem nuvens, que estão fora do escopo).
- Só foi conferido o desenho das telas com capturas de um navegador no computador, em largura de celular e de computador. Não foi aberto em um celular de verdade.
- Sem login, sem histórico de verdade guardado, sem notificação no celular. Seriam o próximo passo.
