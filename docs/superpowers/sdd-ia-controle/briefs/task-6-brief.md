# Tarefa 6: Interface da banca (brief)

Projeto: IA de controle do eletrolisador PEM (TCC). Tarefas 1 a 5 prontas e aprovadas. Esta tarefa monta a interface que a banca vai usar: linha do tempo, diagrama de canais, botões de cenário e curva de aprendizado. A base é `painel/ia.html` (112 linhas, já existente) com `painel/estilo.css`.

**Global Constraints (copiadas do plano):**
- Nenhum número na interface sem origem na simulação. Valores de exemplo marcados como "exemplo".
- Sem modelo de linguagem. Sem aprendizado por reforço. Sem chat.
- Sem em-dash (travessão) em arquivos ou textos.
- Projeto sem git: não fazer commit.

**Identidade visual (imagem enviada pelo Igor, salva em `docs/registro_2026-12-11/imagens/interface_ia_identidade.png`):** fundo escuro, verde de destaque (#22c55e ou próximo), logotipo de gota azul com folha verde (já existe `painel/logo.svg`; conferir), cartões com cantos arredondados, linha do tempo vertical com ícones circulares. Ler a imagem antes de codar.

**Files:**
- Modify: `painel/ia.html`
- Modify: `painel/estilo.css`
- Modify: `api/main.py` (acrescentar o endpoint `GET /aprendizado`, sem alterar os existentes)
- Modify: `controlador/premissas.py` (acrescentar `SEMENTE_APRENDIZADO = 7` no fim, com comentário "semente fixa da curva da interface; registrada")
- Test: `testes/test_bf_aprendizado_endpoint.py`

**Interfaces:**
- Consumes: `GET /cenarios`, `GET /cenarios/{nome}` (Tarefa 5); `curva_aprendizado(dias, semente)` de `controlador/aprendizado_painel.py` (Tarefa 4).
- Produces: `GET /aprendizado?dias=60` → o dict de `curva_aprendizado(dias, SEMENTE_APRENDIZADO)`. `dias` entre 1 e 365 (fora disso, HTTP 422 pelo FastAPI).

**Step 1 (teste, escrever primeiro, deve falhar):**

```python
from fastapi.testclient import TestClient
from api.main import app
from controlador import premissas as K

def test_endpoint_aprendizado_devolve_a_curva():
    r = TestClient(app).get("/aprendizado?dias=10").json()
    assert len(r["estimada_uv_h"]) == 11
    assert abs(r["literatura_uv_h"] - K.DESG_OPERACAO_V_H * 1e6) < 1e-9

def test_endpoint_aprendizado_recusa_dias_invalidos():
    assert TestClient(app).get("/aprendizado?dias=0").status_code == 422
```

**Step 2:** rodar `python -m pytest testes/test_bf_aprendizado_endpoint.py -v`; deve falhar.

**Step 3:** acrescentar a constante, o endpoint e implementar a interface:
- **Linha do tempo:** uma lista vertical, um item por hora do cenário escolhido (vindo de `linha_do_tempo`), com hora, fonte, dado, hipótese ("n/d" quando for esse o valor), decisão e resultado.
- **Diagrama de canais:** cinco blocos (sensores, fontes, IA, CLP, interface) ligados por setas; o bloco ativo acende na ordem do ciclo quando o usuário clica em "Reproduzir". Sem números no diagrama.
- **Botões de cenário:** um por cenário da lista de `GET /cenarios`. `sombra_passageira` aparece desabilitado, com o texto "indisponível: a malha é horária; depende de simulação de 1 minuto" (vindo de `motivo`).
- **Curva de aprendizado:** gráfico em SVG simples (sem biblioteca externa) com a estimativa por dia, a literatura (6 µV/h) e a verdadeira (9 µV/h, marcada "escondida da IA, valor da simulação"). Todo valor com rótulo "exemplo" se não vier de `/aprendizado`.
- **Painel de resultado:** H₂ total, horas com decisão e horas com CLP recusado, do cenário escolhido (vindos de `resultado`).
- **Cabeçalho:** "Online" quando `GET /oi` responde; senão "sem conexão". Sem dados inventados quando a API cai: mostrar "sem dados" em vez de número.

**Step 4:** rodar o teste (deve passar); rodar a suíte completa com a malha no ar; parar a malha.

**Step 5 (verificação manual, que o Igor faz; você só descreve):** no relatório, liste os passos para o Igor conferir: abrir `painel/ia.html` no navegador com a API no ar; clicar em cada cenário e ver a linha do tempo; conferir que "sombra_passageira" aparece desabilitado; conferir que a curva começa em 6 µV/h e se aproxima de 9 µV/h; conferir que nenhum número aparece sem origem.

**Report contract:** relatório em `docs/superpowers/sdd-ia-controle/reports/task-6-report.md` (arquivos alterados, saída dos testes, passos da verificação manual, dúvidas). Resposta final: status (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT ou BLOCKED), uma linha com o resultado dos testes, preocupações.

**Proibido:** despachar subagentes; alterar `malha/simular.py` e os CSV em `dados_demo/`; alterar endpoints existentes; mudar valores existentes em premissas.py.
