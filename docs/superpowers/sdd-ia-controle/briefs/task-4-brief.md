# Tarefa 4: Curva de aprendizado visível (brief)

Projeto: IA de controle do eletrolisador PEM (TCC). Tarefas 1 a 3 prontas e aprovadas. Esta tarefa produz os dados da curva que a banca vai ver: a estimativa de desgaste convergindo ao valor verdadeiro da simulação, que a IA não conhece.

**Global Constraints (copiadas do plano):**
- Valores físicos e sementes vão para `controlador/premissas.py`, com origem ou marcados como exemplo.
- Não duplicar o RLS: usar `EstimadorRLS` de `estimacao/rls.py`.
- Sem modelo de linguagem. Sem aprendizado por reforço.
- Sem em-dash (travessão) em arquivos ou textos.
- Projeto sem git: não fazer commit. Rodar `python -m pytest testes/test_bd_aprendizado_painel.py -v`.

**Files:**
- Modify: `controlador/premissas.py` (acrescentar, no fim, duas constantes; não alterar valores existentes)
- Create: `controlador/aprendizado_painel.py`
- Test: `testes/test_bd_aprendizado_painel.py`

**Constantes a acrescentar em `controlador/premissas.py`:**
```python
# Curva de aprendizado da interface (espelha controlador/desgaste_aprende.py)
TAXA_VERDADEIRA_V_H = 9e-6      # escondida da IA; valor da simulação (exemplo, igual a desgaste_aprende.py)
RUIDO_MEDICAO_V = 2e-4          # ruído da medição de tensão (exemplo, igual a desgaste_aprende.py)
```
Os valores acima devem ser exatamente os de `controlador/desgaste_aprende.py` (linhas 26 e 28). Não inventar outro.

**Interfaces:**
- Consumes: `EstimadorRLS(taxa: float, P, lam)` e `atualizar(horas, delta_v_medido) -> float` de `estimacao/rls.py`; `DESG_OPERACAO_V_H` de `premissas.py` (taxa de partida da literatura, 6e-6 V/h).
- Produces: `curva_aprendizado(dias: int, semente: int) -> dict` com chaves:
  - `"dia"`: lista de inteiros de 1 a `dias`;
  - `"estimada_uv_h"`: lista de floats (µV/h), mesmo tamanho de `dia`, já com piso em zero;
  - `"verdadeira_uv_h"`: float (`TAXA_VERDADEIRA_V_H * 1e6`);
  - `"literatura_uv_h"`: float (`DESG_OPERACAO_V_H * 1e6`).

**Regras de cálculo:**
- Gerador de ruído: `random.Random(semente)`. Mesma semente, mesma curva.
- Cada dia tem 24 horas de operação. `horas_total` acumula 24 por dia.
- Antes de qualquer medição, o primeiro valor de `estimada_uv_h` é a taxa de partida da literatura (`DESG_OPERACAO_V_H * 1e6`). Ou seja: a lista é a estimativa ao fim de cada dia, mas o primeiro ponto é o valor inicial (dia 0). Montar a lista com o valor inicial primeiro e depois um ponto por dia; então `len(estimada_uv_h) == dias + 1`, e `dia` vai de 0 a `dias`.
- Medição do dia: `delta_v = TAXA_VERDADEIRA_V_H * horas_total + rnd.gauss(0.0, RUIDO_MEDICAO_V)`.
- Atualizar o estimador com `atualizar(horas_total, delta_v)`. Guardar `max(0.0, est.taxa) * 1e6` na lista. O estado interno do estimador não recebe o piso (só o valor reportado).

**Step 1 (testes, escrever primeiro, devem falhar):**

```python
from controlador.aprendizado_painel import curva_aprendizado
from controlador import premissas as K

def test_primeiro_ponto_e_a_literatura_e_lista_tem_dias_mais_um():
    c = curva_aprendizado(dias=60, semente=7)
    assert len(c["estimada_uv_h"]) == 61
    assert c["dia"][0] == 0 and c["dia"][-1] == 60
    assert abs(c["estimada_uv_h"][0] - c["literatura_uv_h"]) < 1e-9

def test_nunca_fica_negativa():
    c = curva_aprendizado(dias=60, semente=7)
    assert min(c["estimada_uv_h"]) >= 0.0

def test_se_aproxima_da_verdadeira():
    c = curva_aprendizado(dias=60, semente=7)
    inicio = abs(c["estimada_uv_h"][0] - c["verdadeira_uv_h"])
    fim = abs(c["estimada_uv_h"][-1] - c["verdadeira_uv_h"])
    assert fim < inicio

def test_mesma_semente_mesma_curva():
    assert curva_aprendizado(dias=10, semente=3) == curva_aprendizado(dias=10, semente=3)

def test_valores_batem_com_premissas():
    c = curva_aprendizado(dias=1, semente=7)
    assert abs(c["verdadeira_uv_h"] - K.TAXA_VERDADEIRA_V_H * 1e6) < 1e-12
    assert abs(c["literatura_uv_h"] - K.DESG_OPERACAO_V_H * 1e6) < 1e-12
```

**Step 2:** rodar `python -m pytest testes/test_bd_aprendizado_painel.py -v`; deve falhar.

**Step 3:** acrescentar as duas constantes em `controlador/premissas.py`, e implementar `controlador/aprendizado_painel.py`.

**Step 4:** rodar `python -m pytest testes/test_bd_aprendizado_painel.py -v` (deve passar); depois a suíte completa com a malha no ar (`python -m malha.subir_tudo subir`; `python -m pytest testes -q`; `python -m malha.subir_tudo parar`).

**Report contract:** relatório completo em `docs/superpowers/sdd-ia-controle/reports/task-4-report.md` (arquivos alterados, saída dos testes, dúvidas). Resposta final: status (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT ou BLOCKED), uma linha com o resultado dos testes, preocupações.

**Proibido:** despachar subagentes; alterar arquivos fora da lista; mudar valores existentes em premissas.py; alterar `estimacao/rls.py` ou `controlador/desgaste_aprende.py`.
