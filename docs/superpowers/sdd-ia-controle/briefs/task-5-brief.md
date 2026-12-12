# Tarefa 5: Cenários da banca na API (brief)

Projeto: IA de controle do eletrolisador PEM (TCC). Tarefas 1 a 4 prontas. Esta tarefa expõe os cenários da banca pela API (FastAPI em `api/main.py`), com a linha do tempo de cada um vinda das rodadas da malha que já existem em `dados_demo/`.

**Global Constraints (copiadas do plano):**
- Nenhum número na resposta da API que não saia da simulação (CSV de `dados_demo/`). Não digitar valores à mão.
- Valores físicos vão para `controlador/premissas.py`.
- Sem modelo de linguagem. Sem aprendizado por reforço.
- Sem em-dash (travessão) em arquivos ou textos. Usar "n/d" (não disponível) quando faltar dado.
- Projeto sem git: não fazer commit. Testes com a malha no ar: `python -m malha.subir_tudo subir`, depois `python -m pytest testes/test_be_cenarios_banca.py -v`, depois `python -m malha.subir_tudo parar`.

**Decisões já tomadas pelo Controlador (rulings, não rediscutir):**
- Mapeamento dos cenários para os CSV de `dados_demo/` (base de 150 µV, sem sufixo `_partida`):
  - `nuvem` → `dados_demo/malha_A_nuvem.csv` (colunas: hora; sol_kw; decisao; carga_A_aplicada; carga_BC_aplicada; clp_aceito; consumo_kw; h2_kg_h; ...)
  - `falha_sensor` → `dados_demo/malha_A_falha_sensor.csv`
  - `falha_clp` → `dados_demo/malha_A_falha_clp.csv`
  - `corte_preco_alto` → `dados_demo/malha_B_eventos.csv` (colunas: hora; corte_kw; pld_r_mwh; decisao; ...)
  - `sombra_passageira` → **indisponível**. A malha é horária (passo de 1 hora) e a sombra dura minutos; não dá para representar sem simulação de 1 minuto, que ainda não existe. Não criar CSV para ela. O endpoint devolve `"disponivel": false` com `"motivo": "a malha é horária; a sombra de minutos depende de simulação de 1 minuto, pendente"`.
- Campos da linha do tempo: cada hora do CSV vira um item com `hora` (int), `fonte` ("malha"), `dado` (texto com sol_kw ou corte_kw, e pld quando houver), `hipotese` ("n/d"), `decisao` (texto com `decisao` e as cargas aplicadas), `resultado` (texto com `h2_kg_h` e `clp_aceito`). Não inventar hipótese: a classificação de hipótese do motor não está nos CSV.
- Resumo do resultado: soma de `h2_kg_h` (kg no dia), número de horas com `decisao` diferente de "esperar" ou de "operar com carga zero", e número de linhas com `clp_aceito` falso. Esses três números são calculados a partir do CSV, não digitados.

**Files:**
- Create: `api/cenarios.py` (leitura dos CSV, montagem da linha do tempo e do resumo; função `listar_cenarios() -> list[str]` e `carregar_cenario(nome: str) -> dict | None`; `None` para nome desconhecido)
- Modify: `api/main.py` (acrescentar dois endpoints, sem alterar os existentes)
- Test: `testes/test_be_cenarios_banca.py`

**Interfaces:**
- Consumes: os CSV de `dados_demo/` (separador `;`).
- Produces:
  - `GET /cenarios` → lista de nomes: `["nuvem", "sombra_passageira", "falha_sensor", "falha_clp", "corte_preco_alto"]`.
  - `GET /cenarios/{nome}` → `{"nome": str, "disponivel": bool, "motivo": str | null, "linha_do_tempo": [ ... ], "resultado": {"h2_total_kg": float, "horas_com_decisao": int, "horas_clp_recusado": int}}`. Para `disponivel: false`, `linha_do_tempo` e `resultado` são listas e dicionários vazios. Nome desconhecido → HTTP 404 com `detail` em português: "cenário desconhecido".

**Step 1 (testes, escrever primeiro, devem falhar):**

```python
def test_lista_de_cenarios_tem_os_cinco_da_banca(cliente):
    nomes = cliente.get("/cenarios").json()
    assert set(nomes) == {"nuvem", "sombra_passageira", "falha_sensor", "falha_clp", "corte_preco_alto"}

def test_cenario_desconhecido_responde_404(cliente):
    r = cliente.get("/cenarios/nao_existe")
    assert r.status_code == 404

def test_sombra_passageira_indisponivel_com_motivo(cliente):
    r = cliente.get("/cenarios/sombra_passageira").json()
    assert r["disponivel"] is False
    assert "minuto" in r["motivo"]

def test_nuvem_tem_24_horas_na_linha_do_tempo(cliente):
    r = cliente.get("/cenarios/nuvem").json()
    assert r["disponivel"] is True
    assert len(r["linha_do_tempo"]) == 24
    assert r["linha_do_tempo"][0]["fonte"] == "malha"

def test_resumo_bate_com_o_csv(cliente):
    # Recalcula a soma de h2_kg_h a partir do CSV, sem passar pela API, e compara.
    import csv
    from pathlib import Path
    caminho = Path("dados_demo/malha_A_nuvem.csv")
    with open(caminho, encoding="utf-8") as f:
        soma = sum(float(l["h2_kg_h"]) for l in csv.DictReader(f, delimiter=";"))
    r = cliente.get("/cenarios/nuvem").json()
    assert abs(r["resultado"]["h2_total_kg"] - soma) < 1e-6
```

Se `cliente` não existir como fixture, usar `fastapi.testclient.TestClient(api.main.app)` dentro do próprio arquivo de teste. Se o teste precisar que a API responda, a malha deve estar no ar.

**Step 2:** rodar o teste; deve falhar.

**Step 3:** implementar `api/cenarios.py` e os dois endpoints.

**Step 4:** rodar o teste (deve passar); depois a suíte completa com a malha no ar (`python -m pytest testes -q`), depois `python -m malha.subir_tudo parar`.

**Report contract:** relatório completo em `docs/superpowers/sdd-ia-controle/reports/task-5-report.md` (arquivos, saída dos testes, dúvidas). Resposta final: status (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT ou BLOCKED), uma linha com o resultado dos testes, preocupações.

**Proibido:** despachar subagentes; alterar `malha/simular.py`; alterar CSV em `dados_demo/` (são dados que o Igor pode querer; não apagar nem sobrescrever); alterar endpoints existentes.
