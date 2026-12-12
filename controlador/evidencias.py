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
