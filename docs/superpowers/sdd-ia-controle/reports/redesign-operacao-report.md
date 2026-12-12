# Relatório: painel de operação

## Arquivos criados
- `painel/operacao.html`
- `painel/operacao.css`
- `painel/operacao.js`

Nada mais foi alterado (API, CLP, controlador, `ia.html` e `LEIA-ME.md` intactos).

## Nomes de sensores usados (de `/sensores`, conforme `clp/servidor.py`)
potencia_solar (IRR-101), temperatura_pilha (TIT-201), pressao (PIT-301), condutividade (AIT-401), pureza_h2_o2 (AIT-402), vazao_h2 (FIT-501), corrente_A, corrente_BC, temperatura_ar, umidade_ar. Atenção: o brief dizia `vazao` e `umidade`, mas os nomes reais são `vazao_h2` e `umidade_ar`. As tags IT-A, IT-BC, TIT-901 e MIT-902 foram criadas por mim para os sinais sem tag no brief. FD-1 (chama) não tem sensor.

Unidades: kW, °C, bar, µS/cm, %, kg/h, A, %. As de pressão (bar) e potência (kW) vêm de suposição razoável, não conferida em código; vazão em kg/h vem de `planta_virtual/medicoes.py`.

## O que fica "sem dado" e por quê
- Detector de chama FD-1: não existe sensor no projeto (nota "sem sensor no projeto").
- Preço da energia, tensão das pilhas, watchdog do CLP: não há endpoint (preço e tensão nem aparecem na tela; watchdog aparece como "sem dado").
- "CLP aplicou" (cargas aplicadas): os campos `clp_carga_aplicada` e `clp_carga_aplicada_bc` só existem na resposta de `POST /decisao`. O `GET /ultima_decisao` não os traz (só `acao`, `carga_A`, `carga_BC`, `motivo`, `sensores`, `falhas`, `restricoes`, `previsao_kw`). Como a tela só lê, essa linha fica sempre "sem dado". O destaque "CLP ajustou ou recusou" está implementado e ativa se o dado chegar, mas hoje nunca chega.
- Quando a API cai (qualquer endpoint falha): todos os números viram "sem dado" e o chip mostra "sem conexão". Nada de valor antigo.
- Antes de a IA decidir (`acao: "ainda não decidiu"`): registro de análise mostra "sem registro de análise nesta sessão" e carga/estado/justificativa ficam "sem dado".

## Desvio do brief
"% do limite": o brief mandou "sem dado", mas `/saude` devolve `fracao_vida_usada` (calculada no servidor a partir do limite). Usei esse campo, porque é dado real do endpoint e não põe o limite no painel. Se o Igor preferir seguir o brief ao pé da letra, é trocar uma linha em `desenharSaude`.

## Verificação feita
- `node --check` no JS (copiado para a pasta temporária): sem erros.
- Malha subida com `python -m malha.subir_tudo subir`. `/sensores`, `/ultima_decisao`, `/saude`, `/oi` responderam 200 com JSON esperado (todos os sensores em 0, sem decisão ainda, saúde zerada).
- `python -m http.server 8090` dentro de `painel`: `operacao.html`, `.js` e `.css` retornaram 200. Servidor parado depois. A malha continua no ar (não foi derrubada).
- Não foi possível abrir no navegador nem capturar tela.

## Passos para o Igor conferir no navegador
1. Com a malha no ar, rode `python -m http.server 8090` dentro de `painel` e abra http://localhost:8090/operacao.html.
2. Chip "Online" verde e hora de atualização mudando a cada 2 s. Tabela de sensores com 11 linhas (FD-1 em "sem dado").
3. Situação deve dizer "Sem sol disponível" (sol = 0 kW agora). Mande uma decisão (POST /decisao, por exemplo pelo `ia.html` ou pelo simulador) e veja Registro de análise, Decisão e Saúde preencherem.
4. Derrube a API (`python -m malha.subir_tudo parar`, se existir esse comando) e confira que tudo vira "sem dado" e o chip "sem conexão".
5. Mande prints para conferência visual (largura 1366 px).
