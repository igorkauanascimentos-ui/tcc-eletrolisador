# Relatório da Tarefa 1: Registro de evidências

Status: DONE

## Arquivos criados
- `testes/test_ba_evidencias.py` (teste exato do brief)
- `controlador/evidencias.py` (`Evidencia` como dataclass e `Registro` com `registrar`, `ultimas`, `__len__`; usa `collections.deque(maxlen=limite)`, sem dependências externas)

## Comandos e resultados
1. `python -m pytest testes/test_ba_evidencias.py -q` antes de implementar: falhou com `ModuleNotFoundError: controlador.evidencias`.
2. Depois de implementar, `python -m pytest testes/test_ba_evidencias.py -v`: 1 passed.
3. `python -m malha.subir_tudo subir`, `python -m pytest testes -q` e `python -m malha.subir_tudo parar`: 238 passed, 1 warning (de starlette, `TestClient`), 0 falhas, em 197 s. A malha foi parada ao final.

## Dúvidas
Nenhuma. Sem valores físicos, então nada foi para `premissas.py`. Sem travessão. Nenhum arquivo fora da lista foi alterado.
