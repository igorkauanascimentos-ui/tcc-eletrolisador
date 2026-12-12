# Relatório da Tarefa 6: interface da banca

Arquivos
- Alterado: `controlador/premissas.py` (acrescentado `SEMENTE_APRENDIZADO = 7` no fim; nenhum valor existente mexido).
- Alterado: `api/main.py` (acrescentado `GET /aprendizado?dias=60`, dias entre 1 e 365, 422 fora disso; nada existente mexido).
- Alterado: `painel/ia.html` (botões de cenário, diagrama de canais com Reproduzir, painel de resultado, linha do tempo, curva de aprendizado em SVG, chip Online/sem conexão; os cartões ao vivo anteriores foram mantidos).
- Alterado: `painel/estilo.css` (bloco novo no fim, tema escuro com verde #22c55e escopado em `body.ia`, então `index.html` não muda).
- Criado: `painel/logo-ia.svg` (gota azul com folha verde, como na imagem de identidade). O `painel/logo.svg` antigo (sol em quadrado) não combina com a identidade, mas continua em uso pelo `index.html`; não foi alterado.
- Criado: `testes/test_bf_aprendizado_endpoint.py` (2 testes: os do brief, com um limite extra de dias=366).

Testes
- Antes da implementação: 2 falharam (esperado). Depois: 2 passaram.
- Suíte completa com a malha no ar: 268 passaram, 0 falhas. Malha parada depois (API não responde mais).
- Conferência da curva via API: começa em 6,0 µV/h e termina em 8,99 µV/h no dia 60 (verdadeira 9,0).

Verificação manual (Igor)
1. Subir a malha: `python -m malha.subir_tudo subir`.
2. Em `painel/`, rodar `abrir_painel.bat` (servidor na porta 8090, exigida pelo CORS da API) e abrir http://localhost:8090/ia.html. Abrir o arquivo direto (file://) não funciona por causa do CORS.
3. Conferir o chip "Online" no cabeçalho; parar a API e ver "sem conexão" e "sem dados" nos painéis.
4. Clicar em cada cenário (nuvem, falha sensor, falha clp, corte preco alto) e ver a linha do tempo (hora, fonte, dado, hipótese "n/d", decisão, resultado) e os três números do resultado.
5. Conferir que "sombra passageira" está desabilitado, com o texto "indisponível: a malha é horária; a sombra de minutos depende de simulação de 1 minuto, pendente".
6. Clicar em Reproduzir: os cinco blocos acendem em ordem (sensores, fontes, IA, CLP, interface), sem números.
7. Na curva: começa em 6 µV/h (literatura), se aproxima de 9 µV/h (verdadeira, rotulada "escondida da IA, valor da simulação").
8. Conferir que nenhum número aparece sem origem (todos vêm da API; sem API aparece "sem dados").

Dúvidas e observações
- O texto do botão desabilitado segue o `motivo` da API, que começa com "a malha é horária..."; o brief citava o texto com "indisponível:" na frente, que a página acrescenta.
- Para achar qual cenário está indisponível, a página consulta `/cenarios/{nome}` de cada um (a lista só traz nomes).
- Etapa 1 do TDD: o teste falhou como esperado antes da implementação.
- Não foi feita conferência visual em navegador (sem acesso a um): só validação sintática do JavaScript e dos endpoints. A verificação visual fica com o Igor.
