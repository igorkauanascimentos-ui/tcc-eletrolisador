"""Perfil da instalação: quais sensores existem, faixa e unidade. Nova instalação = novo arquivo em perfis/."""
import json
from pathlib import Path

PERFIS_DIR = Path(__file__).resolve().parents[1] / "perfis"
PERFIL_PADRAO = "pecem"


def carregar(nome: str = PERFIL_PADRAO) -> dict:
    with open(PERFIS_DIR / f"{nome}.json", encoding="utf-8") as f:
        return json.load(f)


def sensor_instalado(perfil: dict, sensor: str) -> bool:
    """Sensor ausente do perfil conta como não instalado (a tela mostra 'sensor não instalado')."""
    return bool(perfil.get("sensores", {}).get(sensor, {}).get("instalado", False))


def nao_instalados(perfil: dict) -> list[str]:
    return [s for s, dados in perfil.get("sensores", {}).items() if not dados.get("instalado", False)]
