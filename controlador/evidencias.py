"""Registro de evidências da IA de controle (o que viu, o que supôs, o que decidiu)."""
from collections import deque
from dataclasses import dataclass


@dataclass
class Evidencia:
    hora: int | None   # None quando o registro não tem hora (ex.: CLP fora, sem pedido)
    fonte: str
    dado: str
    hipotese: str
    decisao: str
    resultado: str
    carga_media: float | None = None     # fração média das pilhas aplicada pelo CLP (None sem pedido)
    teorica_kg: float | None = None      # produção pela lei de Faraday, kg/h
    medido_kg: float | None = None       # vazão de H2 medida pelo sensor, kg/h
    perda_kg: float | None = None        # teórica menos medida, kg/h
    potencial_kg: float | None = None    # produção máxima com a potência disponível, kg/h
    sol_kw: float | None = None         # potência disponível na hora (sol no cenário A, limite da rede no B), kW


class Registro:
    """Guarda as últimas evidências; ao passar do limite descarta a mais antiga."""

    def __init__(self, limite: int):
        self._itens: deque[Evidencia] = deque(maxlen=limite)

    def registrar(self, ev: Evidencia) -> None:
        self._itens.append(ev)

    def ultimas(self, n: int) -> list[Evidencia]:
        if n <= 0:
            return []
        return list(self._itens)[-n:]

    def __len__(self) -> int:
        return len(self._itens)
