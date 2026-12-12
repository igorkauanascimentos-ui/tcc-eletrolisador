from .base import Atuador
from .supercap_passivo import SupercapPassivo
from .filme import Filme
from .indutor import Indutor

ATUADORES = (SupercapPassivo, Filme, Indutor)


def todos(mod):
    """Os três atuadores desta entrega, no tamanho base."""
    return [cls(mod) for cls in ATUADORES]
