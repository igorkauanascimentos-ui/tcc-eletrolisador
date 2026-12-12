# Tarefa 3: Escolha da ação por cálculo (brief)

Projeto: IA de controle do eletrolisador PEM (TCC). Tarefas 1 (registro de evidências) e 2 (motor de hipóteses) estão prontas e aprovadas. Esta tarefa escolhe a ação a partir da hipótese e do custo esperado de cada opção.

**Global Constraints (copiadas do plano):**
- Nenhuma ação pode pedir carga acima de `cargas_max` (regra de segurança).
- Valores físicos ou de preço vão para `controlador/premissas.py`. Não criar número físico dentro de `escolha.py`, exceto zero de fronteira.
- Sem modelo de linguagem no caminho de decisão. Sem aprendizado por reforço.
- Sem em-dash (travessão) em arquivos ou textos.
- Projeto sem git: não fazer commit. Rodar `python -m pytest testes/test_bc_escolha.py -v`.

**Files:**
- Create: `controlador/escolha.py`
- Test: `testes/test_bc_escolha.py`
- Modify: nenhum arquivo existente. (Não alterar `premissas.py`.)

**Constantes usadas (já existem em `controlador/premissas.py`, não duplicar):**
- `PRECO_H2_R_KG` = 22.0 (valor do H₂, custo evitado).
- `custo_desgaste_r(delta_v)` (função: converte queda de tensão em reais).
- Preço da energia: vem do dicionário `precos` recebido por parâmetro (chave `energia_r_kwh`). Não criar constante de preço.
- Risco de falha: criar em `premissas.py` uma constante `PENALIDADE_RISCO_R = 1.0e9` com comentário "bloqueio: escolha com penalidade alta, usada só se nenhuma opção for segura" (e nada mais).

**Interfaces:**
- Consumes: `Hipotese` de `controlador/hipoteses.py` (Tarefa 2); constantes de `premissas.py`.
- Produces:
  - `@dataclass Opcao(nome: str, cargas: dict, h2_kg: float, desgaste_uv: float, energia_kwh: float)`; `cargas` tem chaves `"A"` e `"BC"` (fração da carga nominal, 0 a 1).
  - `@dataclass Escolha(nome: str, cargas: dict, custo_esperado_r: float, justificativa: str)`.
  - `escolher(hipotese: Hipotese, opcoes: list[Opcao], cargas_max: dict, precos: dict) -> Escolha`.

**Custo de uma opção (em reais):**
`custo = -h2_kg * PRECO_H2_R_KG + custo_desgaste_r(desgaste_uv * 1e-6) + energia_kwh * precos["energia_r_kwh"] + penalidade`
onde `penalidade = PENALIDADE_RISCO_R` se a opção for inválida para a hipótese (regra 2 abaixo), senão zero.

**Ordem das regras:**
1. Opção é **viável** se `cargas["A"] <= cargas_max["A"] + 1e-9` e `cargas["BC"] <= cargas_max["BC"] + 1e-9`. Opção não viável nunca é escolhida (ela não entra na lista de candidatas).
2. Se a hipótese for `FALHA_SENSOR` ou `FALHA_CLP`: candidatas são só as opções com `cargas` zeradas (A e BC iguais a 0). Se não houver nenhuma, devolver `Escolha(nome="zero", cargas={"A": 0.0, "BC": 0.0}, custo_esperado_r=0.0, justificativa="falha: cargas zero")`.
3. Se a hipótese for `SOMBRA_PASSAGEIRA`: candidatas são só as opções com `nome == "monitorar"`. Se não houver, aplicar a regra 4. A justificativa da escolha deve conter a palavra "monitorar".
4. Caso contrário: candidatas são todas as viáveis. Escolher a de menor custo; em empate, a de menor `desgaste_uv`.
5. Justificativa em português: `f"{nome}: custo esperado R$ {custo:,.2f}"`; se a escolha for "monitorar", acrescentar " (monitorar por 5 minutos antes de agir)".

Se nenhuma opção for viável e nenhuma regra acima cobrir o caso, devolver `Escolha(nome="zero", cargas={"A": 0.0, "BC": 0.0}, custo_esperado_r=0.0, justificativa="nenhuma opção viável: cargas zero")`.

**Step 1 (testes, escrever primeiro, devem falhar):**

```python
from controlador.escolha import Opcao, escolher
from controlador.hipoteses import Hipotese

PRECOS = {"energia_r_kwh": 0.30}

def opcoes_exemplo():
    return [
        Opcao("manter",    {"A": 0.8, "BC": 0.6}, h2_kg=10.0, desgaste_uv=2.0, energia_kwh=100.0),
        Opcao("reduzir",   {"A": 0.5, "BC": 0.5}, h2_kg=6.0,  desgaste_uv=1.0, energia_kwh=60.0),
        Opcao("monitorar", {"A": 0.8, "BC": 0.6}, h2_kg=10.0, desgaste_uv=2.0, energia_kwh=100.0),
        Opcao("zero",      {"A": 0.0, "BC": 0.0}, h2_kg=0.0,  desgaste_uv=0.0, energia_kwh=0.0),
    ]

CHEIO = {"A": 1.0, "BC": 1.0}

def test_nunca_passa_do_limite():
    e = escolher(Hipotese.NORMAL, opcoes_exemplo(), cargas_max={"A": 0.5, "BC": 0.5}, precos=PRECOS)
    assert e.cargas["A"] <= 0.5 + 1e-9 and e.cargas["BC"] <= 0.5 + 1e-9

def test_sombra_passageira_escolhe_monitorar():
    e = escolher(Hipotese.SOMBRA_PASSAGEIRA, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.nome == "monitorar"
    assert "monitorar" in e.justificativa.lower()

def test_falha_de_sensor_zera_cargas():
    e = escolher(Hipotese.FALHA_SENSOR, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.cargas == {"A": 0.0, "BC": 0.0}

def test_falha_do_clp_zera_cargas():
    e = escolher(Hipotese.FALHA_CLP, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.cargas == {"A": 0.0, "BC": 0.0}

def test_normal_escolhe_a_de_menor_custo_entre_as_viaveis():
    e = escolher(Hipotese.NORMAL, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.nome in {"manter", "reduzir", "monitorar", "zero"}
    assert e.custo_esperado_r == min(
        e.custo_esperado_r for _ in [0]
    )  # placeholder: o implementador deve trocar por checagem real, ver abaixo

def test_sem_opcao_viavel_devolve_zero():
    e = escolher(Hipotese.NORMAL, [Opcao("manter", {"A": 0.8, "BC": 0.6}, 10.0, 2.0, 100.0)],
                 cargas_max={"A": 0.0, "BC": 0.0}, precos=PRECOS)
    assert e.cargas == {"A": 0.0, "BC": 0.0}
```

**Atenção ao último bloco de `test_normal_escolhe_a_de_menor_custo_entre_as_viaveis`:** o placeholder acima não prova nada. Reescreva esse teste para calcular, para cada opção viável, o custo pela fórmula, e afirmar que `e.nome` é o nome da opção de menor custo (com desempate pelo menor `desgaste_uv`). Use a própria `custo_desgaste_r` de `premissas`.

**Step 2:** rodar `python -m pytest testes/test_bc_escolha.py -v`; deve falhar (módulo não existe).

**Step 3:** acrescentar `PENALIDADE_RISCO_R` em `controlador/premissas.py` (no fim do arquivo, sem alterar valores existentes) e implementar `controlador/escolha.py` seguindo a ordem de regras. Nenhum número físico no código de escolha.

**Step 4:** rodar `python -m pytest testes/test_bc_escolha.py -v` (deve passar); depois a suíte completa com a malha no ar (`python -m malha.subir_tudo subir`; `python -m pytest testes -q`; `python -m malha.subir_tudo parar`).

**Report contract:** relatório completo em `docs/superpowers/sdd-ia-controle/reports/task-3-report.md` (arquivos alterados, saída dos testes, dúvidas). Resposta final: status (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT ou BLOCKED), uma linha com o resultado dos testes, preocupações.

**Proibido:** despachar subagentes; alterar arquivos fora da lista; mudar valores existentes em premissas.py.

**Teste substituto (use este no lugar do placeholder de `test_normal_escolhe_a_de_menor_custo_entre_as_viaveis`):**

```python
from controlador import premissas as K

def custo_da(o):
    return -o.h2_kg * K.PRECO_H2_R_KG + K.custo_desgaste_r(o.desgaste_uv * 1e-6) + o.energia_kwh * PRECOS["energia_r_kwh"]

def test_normal_escolhe_a_de_menor_custo_entre_as_viaveis():
    opcoes = opcoes_exemplo()
    viaveis = [o for o in opcoes if o.cargas["A"] <= 1.0 and o.cargas["BC"] <= 1.0]
    melhor = min(viaveis, key=lambda o: (custo_da(o), o.desgaste_uv))
    e = escolher(Hipotese.NORMAL, opcoes, cargas_max=CHEIO, precos=PRECOS)
    assert e.nome == melhor.nome
    assert abs(e.custo_esperado_r - custo_da(melhor)) < 1e-6
```
