"""Escolha da ação por custo esperado, respeitando os limites de carga (Tarefa 3)."""
from dataclasses import dataclass

from controlador import premissas as K
from controlador.hipoteses import Hipotese


@dataclass
class Opcao:
    nome: str
    cargas: dict          # chaves "A" e "BC": fração da carga nominal (0 a 1)
    h2_kg: float
    desgaste_uv: float
    energia_kwh: float


@dataclass
class Escolha:
    nome: str
    cargas: dict
    custo_esperado_r: float
    justificativa: str


def _custo(o: Opcao, precos: dict, penalidade: float = 0.0) -> float:
    return (-o.h2_kg * K.PRECO_H2_R_KG
            + K.custo_desgaste_r(o.desgaste_uv * 1e-6)
            + o.energia_kwh * precos["energia_r_kwh"]
            + penalidade)


def _viavel(o: Opcao, cargas_max: dict) -> bool:
    return (o.cargas["A"] <= cargas_max["A"] + 1e-9
            and o.cargas["BC"] <= cargas_max["BC"] + 1e-9)


def _zero(just: str) -> Escolha:
    return Escolha("zero", {"A": 0.0, "BC": 0.0}, 0.0, just)


def _melhor(candidatas: list, precos: dict) -> Escolha:
    melhor = min(candidatas, key=lambda o: (_custo(o, precos), o.desgaste_uv))
    custo = _custo(melhor, precos)
    just = f"{melhor.nome}: custo esperado R$ {custo:,.2f}"
    if melhor.nome == "monitorar":
        just += " (monitorar por 5 minutos antes de agir)"
    return Escolha(melhor.nome, dict(melhor.cargas), custo, just)


def escolher(hipotese: Hipotese, opcoes: list, cargas_max: dict, precos: dict) -> Escolha:
    viaveis = [o for o in opcoes if _viavel(o, cargas_max)]

    if hipotese in (Hipotese.FALHA_SENSOR, Hipotese.FALHA_CLP):
        zeradas = [o for o in viaveis if o.cargas["A"] == 0 and o.cargas["BC"] == 0]
        if not zeradas:
            return _zero("falha: cargas zero")
        return _melhor(zeradas, precos)

    if hipotese == Hipotese.SOMBRA_PASSAGEIRA:
        monitorar = [o for o in viaveis if o.nome == "monitorar"]
        if monitorar:
            return _melhor(monitorar, precos)

    if not viaveis:
        return _zero("nenhuma opção viável: cargas zero")
    return _melhor(viaveis, precos)
