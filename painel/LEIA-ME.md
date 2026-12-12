# Painel do controlador (demonstração)

## Como abrir
1. Dê dois cliques em `abrir_painel.bat`. Ele abre o navegador em http://localhost:8090/index.html.
2. Para parar, feche a janela preta do terminal.

Não precisa de internet nem da API: o painel lê os arquivos da pasta `dados` (um replay do dia real).

## Como gerar os dados de novo
Com a API (porta 8000) e o CLP (porta 5020) no ar, rode na pasta `Desktop\tcc`:

    python painel\gerar_dados.py
    python painel\gerar_dados.py falha

Isso refaz `dados\dia_A.json` e `dados\dia_A_falha.json`, rodando o dia de verdade pela API e pelo CLP.

## O que tem em cada parte
- **Controlador (esquerda):** hora, sol, previsão, decisão, cargas, situação do CLP e hidrogênio.
- **Planta em 3D:** ilustração. Não prova nada; os números vêm do dia real.
- **Prática:** tabela hora a hora e gráfico do sol e do consumo.
- **Ligação:** cada peça (planta, CLP, controlador, painel) e as mensagens trocadas. Cada mensagem tem um código que encadeia com a anterior.
- **Restrições e parâmetros:** cada número com a origem. Os marcados como "estimativa" precisam ser ditos na banca.

## Links para abrir uma tela específica
- Tabela na hora 12: http://localhost:8090/index.html#aba=tabela&hora=12
- Ligação na hora 12: http://localhost:8090/index.html#aba=canal&hora=12
- Dia com falha: http://localhost:8090/index.html#dia=falha&aba=tabela&hora=12
- Restrições abertas: http://localhost:8090/index.html#restricoes=1

## Limites que precisam ser ditos
- A tela é um replay: o dia já foi rodado, e a tela mostra o que aconteceu. Não é uma decisão ao vivo.
- O 3D é ilustração.
- Os valores marcados como estimativa são premissas do projeto.
