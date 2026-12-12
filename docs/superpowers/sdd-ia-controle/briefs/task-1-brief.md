# Tarefa 1: Registro de evidências (brief)

Projeto: IA de controle do eletrolisador PEM (TCC). Este é o primeiro módulo da IA. Leia as Global Constraints do plano antes de codar.

**Global Constraints (copiadas do plano):**
- Nenhuma ação pode pedir carga acima de `cargas_max` (regra de segurança em `controlador/restricoes.py`).
- Valores físicos ou limiares vão para `controlador/premissas.py`, com origem ou marcados como "exemplo" ou "estimativa".
- Sem modelo de linguagem no caminho de decisão. Sem aprendizado por reforço.
- Sem em-dash (travessão, caractere —) em arquivos ou textos.
- Projeto sem git: não fazer commit. Ao final, rodar `python -m pytest testes/test_ba_evidencias.py -v`.

**Files:**
- Create: `controlador/evidencias.py`
- Test: `testes/test_ba_evidencias.py`

**Interfaces:**
- Consumes: nada.
- Produces: `@dataclass Evidencia(hora: int, fonte: str, dado: str, hipotese: str, decisao: str, resultado: str)`; `class Registro` com `registrar(ev: Evidencia) -> None`, `ultimas(n: int) -> list[Evidencia]` (mais recentes por último) e `__len__`. Construtor: `Registro(limite: int)`. Ao passar do limite, descarta o mais antigo.

**Step 1 (teste, escrever primeiro, deve falhar):**

```python
from controlador.evidencias import Evidencia, Registro

def test_registro_mantem_ordem_e_limite():
    r = Registro(limite=3)
    for h in range(5):
        r.registrar(Evidencia(hora=h, fonte="CLP", dado="rad", hipotese="normal", decisao="manter", resultado="ok"))
    assert len(r) == 3
    assert [e.hora for e in r.ultimas(3)] == [2, 3, 4]
```

**Step 2:** rodar `python -m pytest testes/test_ba_evidencias.py -v`; deve falhar (módulo não existe).

**Step 3:** implementar em `controlador/evidencias.py` (sem dependências externas). Sem valores físicos, então nada vai para premissas.py.

**Step 4:** rodar o mesmo comando; deve passar. Rodar também `python -m pytest testes -q` com a malha no ar (`python -m malha.subir_tudo subir`) para confirmar que nada quebrou, e depois `python -m malha.subir_tudo parar`.

**Report contract:** escrever o relatório completo em `docs/superpowers/sdd-ia-controle/reports/task-1-report.md` (arquivos criados, comandos rodados e saída resumida, dúvidas). Retornar só: status (DONE, DONE_WITH_CONCERNS, NEEDS_CONTEXT ou BLOCKED), uma linha com o resultado dos testes, e as preocupações.

**Proibido:** despachar outros subagentes; alterar arquivos fora da lista acima.
