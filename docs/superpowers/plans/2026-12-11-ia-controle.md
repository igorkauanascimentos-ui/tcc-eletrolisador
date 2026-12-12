# IA de controle: plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans (execução nesta sessão, sem subagentes). Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir a IA de controle descrita no desenho: ela confere as leituras com evidências, classifica a situação em hipóteses, escolhe a ação por cálculo de custo esperado, aprende o desgaste de cada pilha e mostra tudo numa interface para a banca.

**Architecture:** Um motor de hipóteses (regras escritas) alimenta um escolhedor por cálculo que usa o otimizador e as restrições de segurança já existentes. Cada passo grava uma evidência num registro. A API expõe o registro e os cenários; o painel mostra a linha do tempo, o diagrama de canais e a curva de aprendizado.

**Tech Stack:** Python 3 (pytest), FastAPI (API já existente em `api/main.py`), HTML e JavaScript simples no painel (`painel/ia.html`, `painel/estilo.css`).

**Spec:** `docs/superpowers/specs/2026-12-11-ia-controle-design.md` (seções 1 a 9).

## Global Constraints

- Nenhuma ação pode pedir carga acima de `cargas_max` (regra de segurança já existente em `controlador/restricoes.py`).
- Todo valor físico ou de limiar vai para `controlador/premissas.py`, com a origem escrita ou marcado como "exemplo" ou "estimativa".
- Nenhum número na interface sem origem na simulação. Os valores de exemplo ficam marcados como "exemplo".
- Sem modelo de linguagem no caminho de decisão. Sem aprendizado por reforço.
- Sem em-dash (travessão) em arquivos ou textos do projeto.
- Projeto sem git: o passo de commit vira "rodar a suíte completa" (`python -m pytest testes -q`, com os programas da malha no ar: `python -m malha.subir_tudo subir`).
- Não alterar `controlador/premissas.py` valores existentes sem pedido do Igor.

## Review Focus

1. Leitura de sensor ausente ou com valor fora da faixa física (ex.: radiação negativa): a IA não pode agir sobre isso. Esperado: tratar como falha de sensor e cargas em zero.
2. Queda de radiação que dura mais que o limite da sombra passageira: a hipótese não pode ficar "sombra". Esperado: reclassificar como queda real e agir de forma conservadora.
3. Previsão indisponível (sem internet ou fonte fora do ar): a IA usa o último instantâneo e registra no log que a evidência é antiga. Esperado: nenhuma ação bloqueada.
4. Pilha com taxa de desgaste estimada acima do esperado logo no início: a curva de aprendizado não pode divergir nem produzir taxa negativa. Esperado: taxa sempre maior ou igual a zero.
5. Cenário pedido pela interface com nome desconhecido: a API responde erro claro, sem derrubar o painel.

---

### Task 1: Registro de evidências

**Files:**
- Create: `controlador/evidencias.py`
- Test: `testes/test_ba_evidencias.py`

**Interfaces:**
- Consumes: nada.
- Produces: `@dataclass Evidencia(hora: int, fonte: str, dado: str, hipotese: str, decisao: str, resultado: str)`; `class Registro` com `registrar(ev: Evidencia) -> None`, `ultimas(n: int) -> list[Evidencia]` (mais recentes por último) e `__len__`.

- [ ] **Step 1: Escrever o teste que falha**

```python
def test_registro_mantem_ordem_e_limite():
    r = Registro(limite=3)
    for h in range(5):
        r.registrar(Evidencia(hora=h, fonte="CLP", dado="rad", hipotese="normal", decisao="manter", resultado="ok"))
    assert len(r) == 3
    assert [e.hora for e in r.ultimas(3)] == [2, 3, 4]
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest testes/test_ba_evidencias.py -v`
Expected: FAIL (módulo não existe).

- [ ] **Step 3: Implementar em `controlador/evidencias.py`**

Lista com limite; ao passar do limite, descarta o mais antigo. Sem dependências externas.

- [ ] **Step 4: Rodar e ver passar**

Run: `python -m pytest testes/test_ba_evidencias.py -v`
Expected: PASS.

---

### Task 2: Motor de hipóteses

**Files:**
- Create: `controlador/hipoteses.py`
- Modify: `controlador/premissas.py` (acrescentar os limiares, marcados como exemplo até calibração)
- Test: `testes/test_bb_hipoteses.py`

**Interfaces:**
- Consumes: `Evidencia` de Task 1 (para o histórico).
- Produces: `class Hipotese(str, Enum)` com `NORMAL`, `SOMBRA_PASSAGEIRA`, `QUEDA_REAL`, `DESGASTE_ALTO`, `FALHA_SENSOR`, `FALHA_CLP`; `classificar(leitura: dict, previsao_rad: float, minutos_queda: int, historico: list[Evidencia]) -> Hipotese`.
- Limiares em `premissas.py`: `SOMBRA_MAX_MIN` (ex.: 5 minutos, exemplo), `SOMBRA_QUEDA_MIN_PCT` (ex.: 30%, exemplo), `RAD_MIN_VALIDA` (0 W/m²).

- [ ] **Step 1: Escrever os testes que falham**

```python
def test_queda_curta_com_ceu_limpo_e_sombra():
    assert classificar(leitura_com_queda(40), previsao_rad=800, minutos_queda=3, historico=[]) == Hipotese.SOMBRA_PASSAGEIRA

def test_queda_longa_vira_queda_real():
    assert classificar(leitura_com_queda(40), previsao_rad=800, minutos_queda=30, historico=[]) == Hipotese.QUEDA_REAL

def test_radiacao_negativa_e_falha_de_sensor():
    assert classificar({"rad": -5, "temp": 30}, 800, 0, []) == Hipotese.FALHA_SENSOR
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest testes/test_bb_hipoteses.py -v`
Expected: FAIL.

- [ ] **Step 3: Implementar `classificar` na ordem: falha de sensor, falha do CLP (leitura ausente), sombra passageira, queda real, desgaste alto, normal.**

Os limiares vêm de `premissas.py`. A ordem importa: falha de sensor sempre vence.

- [ ] **Step 4: Rodar e ver passar**

Run: `python -m pytest testes/test_bb_hipoteses.py -v`
Expected: PASS.

---

### Task 3: Escolha da ação por cálculo

**Files:**
- Create: `controlador/escolha.py`
- Test: `testes/test_bc_escolha.py`

**Interfaces:**
- Consumes: `Hipotese` (Task 2); `Registro` (Task 1); as opções de carga e as restrições já existentes em `controlador/decisao.py` e `controlador/restricoes.py` (conferir os nomes ao implementar).
- Produces: `@dataclass Escolha(cargas: dict[str, float], custo_esperado_r: float, justificativa: str)`; `escolher(hipotese, opcoes, cargas_max, precos) -> Escolha`.
- Custo de cada opção: `- valor do H₂ + custo de desgaste + custo de energia comprada + penalidade de risco`. Penalidade de risco para `FALHA_SENSOR` e `FALHA_CLP` sobe ao máximo: nesses casos a escolha é carga zero.

- [ ] **Step 1: Escrever os testes que falham**

```python
def test_nunca_escolhe_carga_acima_do_limite():
    e = escolher(Hipotese.NORMAL, opcoes_exemplo(), cargas_max={"A": 0.5, "BC": 0.5}, precos=precos_exemplo())
    assert e.cargas["A"] <= 0.5 and e.cargas["BC"] <= 0.5

def test_sombra_passageira_mantem_operacao():
    e = escolher(Hipotese.SOMBRA_PASSAGEIRA, opcoes_exemplo(), cargas_max=cargas_cheias(), precos=precos_exemplo())
    assert e.cargas == cargas_atuais_exemplo()
    assert "monitorar" in e.justificativa.lower()

def test_falha_de_sensor_zera_cargas():
    e = escolher(Hipotese.FALHA_SENSOR, opcoes_exemplo(), cargas_max=cargas_cheias(), precos=precos_exemplo())
    assert e.cargas == {"A": 0.0, "BC": 0.0}
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest testes/test_bc_escolha.py -v`
Expected: FAIL.

- [ ] **Step 3: Implementar `escolher`.** Avalia cada opção com o custo da seção 3 do desenho, filtra as que passam de `cargas_max`, escolhe a de menor custo esperado. Justificativa em português, com o custo de cada opção.

- [ ] **Step 4: Rodar e ver passar**

Run: `python -m pytest testes/test_bc_escolha.py -v`
Expected: PASS.

---

### Task 4: Curva de aprendizado visível

**Files:**
- Create: `controlador/aprendizado_painel.py`
- Test: `testes/test_bd_aprendizado_painel.py`

**Interfaces:**
- Consumes: `controlador/desgaste_aprende.py` (taxa verdadeira escondida, estimativa RLS por dia).
- Produces: `curva_aprendizado(dias: int, semente: int) -> dict` com `dia: list[int]`, `estimada_uv_h: list[float]`, `verdadeira_uv_h: float`, `literatura_uv_h: float`. A semente vem de `config.py` ou de `premissas.py` (não fixa no código).

- [ ] **Step 1: Escrever os testes que falham**

```python
def test_curva_comeca_na_literatura_e_nunca_fica_negativa():
    c = curva_aprendizado(dias=60, semente=SEMENTE)
    assert c["estimada_uv_h"][0] == c["literatura_uv_h"]
    assert min(c["estimada_uv_h"]) >= 0

def test_curva_se_aproxima_da_verdadeira():
    c = curva_aprendizado(dias=60, semente=SEMENTE)
    assert abs(c["estimada_uv_h"][-1] - c["verdadeira_uv_h"]) < abs(c["estimada_uv_h"][0] - c["verdadeira_uv_h"])
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest testes/test_bd_aprendizado_painel.py -v`
Expected: FAIL.

- [ ] **Step 3: Implementar `curva_aprendizado` chamando a rotina de `desgaste_aprende.py`.** Não duplicar o RLS. Clampar a taxa em zero.

- [ ] **Step 4: Rodar e ver passar**

Run: `python -m pytest testes/test_bd_aprendizado_painel.py -v`
Expected: PASS.

---

### Task 5: Cenários da banca na API

**Files:**
- Create: `testes/test_be_cenarios_banca.py`
- Modify: `api/main.py` (novo endpoint `GET /cenarios/{nome}` e `GET /cenarios`)
- Modify: `malha/simular.py` (novo cenário `A_sombra_passageira`, queda curta de radiação, mesma estrutura dos demais)

**Interfaces:**
- Consumes: `Registro` (Task 1), `escolher` (Task 3), `curva_aprendizado` (Task 4).
- Produces: `GET /cenarios` devolve a lista `[nuvem, sombra_passageira, falha_sensor, falha_clp, corte_preco_alto]`. `GET /cenarios/{nome}` devolve `{"linha_do_tempo": [Evidencia...], "resultado": {...}}`; nome desconhecido responde 404 com mensagem em português.

- [ ] **Step 1: Escrever os testes que falham**

```python
def test_lista_de_cenarios_tem_os_cinco_da_banca(cliente):
    nomes = cliente.get("/cenarios").json()
    assert set(nomes) == {"nuvem", "sombra_passageira", "falha_sensor", "falha_clp", "corte_preco_alto"}

def test_cenario_desconhecido_responde_404(cliente):
    r = cliente.get("/cenarios/nao_existe")
    assert r.status_code == 404
```

- [ ] **Step 2: Rodar e ver falhar**

Run: `python -m pytest testes/test_be_cenarios_banca.py -v`
Expected: FAIL.

- [ ] **Step 3: Implementar os endpoints e o cenário de sombra em `malha/simular.py`** (queda de radiação de até 3 minutos, dentro dos limiares da Task 2). Os resultados vêm das rodadas da malha, nunca de número digitado à mão.

- [ ] **Step 4: Rodar a suíte com a malha no ar**

Run: `python -m malha.subir_tudo subir` e depois `python -m pytest testes/test_be_cenarios_banca.py -v`
Expected: PASS. Depois `python -m malha.subir_tudo parar`.

---

### Task 6: Interface da banca

**Files:**
- Modify: `painel/ia.html` (linha do tempo, diagrama de canais, botões de cenário, curva de aprendizado)
- Modify: `painel/estilo.css` (identidade da imagem: fundo escuro, verde de destaque)
- Test: verificação manual, descrita abaixo (não há teste automatizado de interface nesta etapa).

**Interfaces:**
- Consumes: `GET /cenarios`, `GET /cenarios/{nome}`, `curva_aprendizado` (via endpoint a criar em `api/main.py`, se ainda não existir).
- Produces: nada consumido por outra tarefa.

- [ ] **Step 1: Montar a linha do tempo com as cinco etapas da imagem** (dados recebidos, pesquisa, confirmação, decisão, ação), cada uma com hora e fonte vindas de `linha_do_tempo`.

- [ ] **Step 2: Montar o diagrama de canais** (sensores, fontes, IA, CLP, interface), acendendo na ordem do ciclo.

- [ ] **Step 3: Montar os botões de cenário e a curva de aprendizado.** Números de exemplo marcados como "exemplo".

- [ ] **Step 4: Verificação manual**

Abrir `painel/ia.html` no navegador com a API no ar. Conferir: cada botão mostra a linha do tempo do cenário; a curva começa na literatura e se aproxima da verdadeira; nenhum número sem origem; nenhum travessão no texto.

---

## Ordem e critério de término

Tasks 1 a 5 têm testes automatizados e devem passar antes da Task 6. Ao final, rodar a suíte completa (`python -m pytest testes -q`, com a malha no ar). O plano só é considerado pronto quando a suíte passar e a verificação manual da Task 6 for feita.
