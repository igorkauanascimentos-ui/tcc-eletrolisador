# Tarefa 2: Motor de hipóteses (brief)

Projeto: IA de controle do eletrolisador PEM (TCC). A Tarefa 1 (registro de evidências, `controlador/evidencias.py`) já está pronta e aprovada. Esta tarefa classifica a situação do momento em uma hipótese.

**Global Constraints (copiadas do plano):**
- Nenhuma ação pode pedir carga acima de `cargas_max` (regra de segurança em `controlador/restricoes.py`).
- Valores de limiar vão para `controlador/premissas.py`, marcados como "exemplo" (ainda não calibrados).
- Sem modelo de linguagem no caminho de decisão. Sem aprendizado por reforço.
- Sem em-dash (travessão) em arquivos ou textos.
- Projeto sem git: não fazer commit. Rodar `python -m pytest testes/test_bb_hipoteses.py -v`.

**Files:**
- Modify: `controlador/premissas.py` (acrescentar, no fim do arquivo, os limiares abaixo; não alterar valores existentes)
- Create: `controlador/hipoteses.py`
- Test: `testes/test_bb_hipoteses.py`

**Constantes a acrescentar em `controlador/premissas.py` (com comentário "exemplo, não calibrado"):**
```python
# Motor de hipóteses da IA (exemplos, não calibrados; ver docs/superpowers/specs/2026-12-11-ia-controle-design.md)
SOMBRA_MAX_MIN = 5              # exemplo: queda de até 5 minutos é sombra passageira
SOMBRA_QUEDA_MIN_PCT = 30.0     # exemplo: queda de pelo menos 30% da radiação
RAD_CEU_LIMPO = 600.0           # exemplo: previsão de radiação (W/m²) acima da qual o céu é considerado limpo
RAD_MIN_VALIDA = 0.0            # radiação negativa é falha de sensor
DESG_ALTO_UV_H = 9.0            # exemplo: taxa estimada acima de 9 µV/h é desgaste alto
```

**Interfaces:**
- Consumes: `controlador/premissas.py` (constantes acima); `Evidencia` de `controlador/evidencias.py` (não usado nesta tarefa, pode ser ignorado).
- Produces: `class Hipotese(str, Enum)` com os membros `NORMAL="normal"`, `SOMBRA_PASSAGEIRA="sombra_passageira"`, `QUEDA_REAL="queda_real"`, `DESGASTE_ALTO="desgaste_alto"`, `FALHA_SENSOR="falha_sensor"`, `FALHA_CLP="falha_clp"`. Função `classificar(leitura: dict | None, previsao_rad: float, minutos_queda: int, historico: list) -> Hipotese`.
- Formato de `leitura`: dict com chaves `rad` (float, W/m²), `temp` (float, °C), `queda_pct` (float, 0 a 100) e, opcionalmente, `desgaste_uv_h` (float). `leitura` = None significa que o CLP não respondeu.

**Ordem das regras (a primeira que se aplicar vence):**
1. `leitura is None` → `FALHA_CLP`.
2. `leitura["rad"] < RAD_MIN_VALIDA` ou `temp` ausente ou `None` → `FALHA_SENSOR`.
3. `queda_pct >= SOMBRA_QUEDA_MIN_PCT` e `minutos_queda <= SOMBRA_MAX_MIN` e `previsao_rad >= RAD_CEU_LIMPO` → `SOMBRA_PASSAGEIRA`.
4. `queda_pct >= SOMBRA_QUEDA_MIN_PCT` (qualquer outro caso de queda) → `QUEDA_REAL`.
5. `desgaste_uv_h` presente e `> DESG_ALTO_UV_H` → `DESGASTE_ALTO`.
6. Caso contrário → `NORMAL`.

`historico` é aceito por compatibilidade e não entra nas regras desta tarefa.

**Step 1 (testes, escrever primeiro, devem falhar):**

```python
from controlador.hipoteses import Hipotese, classificar
from controlador import premissas as K

def leitura_com_queda(pct, rad_base=800.0):
    return {"rad": rad_base * (1 - pct / 100), "temp": 30.0, "queda_pct": pct}

def test_queda_curta_com_ceu_limpo_e_sombra():
    assert classificar(leitura_com_queda(40), previsao_rad=800, minutos_queda=3, historico=[]) == Hipotese.SOMBRA_PASSAGEIRA

def test_queda_longa_vira_queda_real():
    assert classificar(leitura_com_queda(40), previsao_rad=800, minutos_queda=30, historico=[]) == Hipotese.QUEDA_REAL

def test_queda_curta_sem_ceu_limpo_vira_queda_real():
    assert classificar(leitura_com_queda(40), previsao_rad=200, minutos_queda=3, historico=[]) == Hipotese.QUEDA_REAL

def test_radiacao_negativa_e_falha_de_sensor():
    assert classificar({"rad": -5.0, "temp": 30.0, "queda_pct": 0.0}, 800, 0, []) == Hipotese.FALHA_SENSOR

def test_temperatura_ausente_e_falha_de_sensor():
    assert classificar({"rad": 800.0, "temp": None, "queda_pct": 0.0}, 800, 0, []) == Hipotese.FALHA_SENSOR

def test_sem_leitura_e_falha_do_clp():
    assert classificar(None, 800, 0, []) == Hipotese.FALHA_CLP

def test_desgaste_acima_do_limite():
    l = {"rad": 800.0, "temp": 30.0, "queda_pct": 0.0, "desgaste_uv_h": K.DESG_ALTO_UV_H + 1}
    assert classificar(l, 800, 0, []) == Hipotese.DESGASTE_ALTO

def test_leitura_normal():
    l = {"rad": 800.0, "temp": 30.0, "queda_pct": 0.0, "desgaste_uv_h": 6.0}
    assert classificar(l, 800, 0, []) == Hipotese.NORMAL

def test_falha_de_sensor_vence_queda():
    l = {"rad": -1.0, "temp": 30.0, "queda_pct": 50.0}
    assert classificar(l, 800, 2, []) == Hipotese.FALHA_SENSOR
```

**Step 2:** rodar `python -m pytest testes/test_bb_hipoteses.py -v`; deve falhar (módulo não existe).

**Step 3:** acrescentar as constantes em `controlador/premissas.py` e implementar `controlador/hipoteses.py` seguindo a ordem de regras acima. Não criar outras constantes sem necessidade; nenhum número no código fora de premissas.py.

**Step 4:** rodar `python -m pytest testes/test_bb_hipoteses.py -v`; deve passar (10 testes). Depois rodar a suíte completa com a malha no ar (`python -m malha.subir_tudo subir`; `python -m pytest testes -q`; `python -m malha.subir_tudo parar`) e confirmar que o total passa.

**Report contract:** relatório completo em `docs/superpowers/sdd-ia-controle/reports/task-2-report.md` (arquivos alterados, saída dos testes, dúvidas). Resposta final: status (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT ou BLOCKED), uma linha com o resultado dos testes, preocupações.

**Proibido:** despachar subagentes; alterar arquivos fora da lista; mudar valores já existentes em premissas.py.
