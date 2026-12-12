"""Controlador online: decide hora a hora, olhando a hora atual (medida) e as próximas H horas (previsão).

Para cada hora, testa as combinações (carga de A × carga de BC) que cabem no que a hora oferece,
e soma:
  - a margem desta hora (valor do H2, menos desgaste, menos partida se a pilha estava parada,
    menos a energia comprada da rede, se houver);
  - uma estimativa do melhor que as próximas horas podem render, com a previsão (grátis e preço).
Escolhe a maior soma. Se a melhora em relação à decisão anterior for menor que a histerese,
mantém a anterior (TCC, seção 7.5).
"""
from dataclasses import dataclass, field

from planta_virtual import planta as PL

from . import contexto as X
from . import modelo as M
from . import premissas as K


@dataclass
class Saude:
    """Histórico de cada pilha: horas em operação, partidas e desgaste acumulado (V)."""
    horas: float = 0.0          # horas ligada
    partidas: int = 0
    desgaste_v: float = 0.0
    horas_total: float = 0.0    # todas as horas da simulação (ligada ou parada)


@dataclass
class Estado:
    cargas: dict = field(default_factory=lambda: {"A": 0.0, "BC": 0.0})
    saude: dict = field(default_factory=lambda: {"A": Saude(), "BC": Saude()})
    horas_parada: dict = field(default_factory=lambda: {"A": 999, "BC": 999})      # 999 = desligada há muito
    horas_desde_partida: dict = field(default_factory=lambda: {"A": 999, "BC": 999})

    def em_espera(self, s: str) -> bool:
        """Parada há pouco tempo: a pilha está aquecida, e religar não tem custo de partida."""
        return self.cargas[s] == 0 and self.horas_parada[s] <= K.JANELA_ESPERA_H

    def religar_custa_partida(self, s: str) -> bool:
        return self.cargas[s] == 0 and self.horas_parada[s] > K.JANELA_ESPERA_H

    def pode_partir(self, s: str) -> bool:
        return self.horas_desde_partida[s] >= K.MIN_HORAS_ENTRE_PARTIDAS

    def registrar(self, anterior: dict, nova: dict) -> None:
        """Atualiza o histórico e os estados de cada pilha com o que aconteceu nesta hora."""
        for s in ("A", "BC"):
            h = self.saude[s]
            h.horas_total += 1
            custa = anterior[s] == 0 and nova[s] > 0 and self.horas_parada[s] > K.JANELA_ESPERA_H
            if nova[s] > 0:
                h.horas += 1
                if custa:
                    h.partidas += 1
                    h.desgaste_v += K.DESG_PARTIDA_V
                    self.horas_desde_partida[s] = 0
                op = next(o for o in M.TABELA[s] if o.carga == nova[s])
                h.desgaste_v += K.TAXA_OPERACAO_V_H * op.fator
                self.horas_parada[s] = 0
            else:
                h.desgaste_v += K.DESG_PARADA_V_H
                self.horas_parada[s] += 1
            if not custa:
                self.horas_desde_partida[s] += 1


TOLERANCIA_EMPATE_R = 1.0   # opções com margem até R$ 1 abaixo da melhor são consideradas empatadas


def _desempatar(candidatos, estado: "Estado"):
    """Entre as opções de margem parecida, prefere a que usa as pilhas menos desgastadas (TCC, 7.5)."""
    melhor = max(v for v, _, _ in candidatos)
    empatados = [(v, oa, ob) for v, oa, ob in candidatos if v >= melhor - TOLERANCIA_EMPATE_R]
    def custo_desgaste(c):
        _, oa, ob = c
        total = 0.0
        if oa.carga > 0:
            total += estado.saude["A"].desgaste_v
        if ob.carga > 0:
            total += estado.saude["BC"].desgaste_v
        return total
    return min(empatados, key=custo_desgaste)


_CACHE_G = {}


def _margem_combo(oa, ob, ligada_a, ligada_bc, ctx, partida_a=None, partida_b=None) -> float:
    """Margem de uma combinação numa hora, com o custo da energia comprada.

    partida_a/partida_b: se religar custa partida (False quando a pilha está em espera).
    Sem essa informação, religar sempre custa partida (critério antigo).
    """
    pa = (not ligada_a and oa.carga > 0) if partida_a is None else partida_a
    pb = (not ligada_bc and ob.carga > 0) if partida_b is None else partida_b
    m = M.margem_hora(oa, partida=pa) + M.margem_hora(ob, partida=pb)
    return m - X.energia_custo_r(oa.consumo_kw + ob.consumo_kw, ctx)


def _melhor_hora(ctx: X.Ctx, ligada_a: bool, ligada_bc: bool) -> float:
    """Melhor margem de UMA hora futura, dado o que a hora oferece e se as pilhas começam ligadas."""
    chave = (round(ctx.gratis_kw, 2), round(ctx.preco_kwh, 6), ctx.grid_max_kw, ligada_a, ligada_bc)
    if chave in _CACHE_G:
        return _CACHE_G[chave]
    melhor = None
    for oa in M.TABELA["A"]:
        for ob in M.TABELA["BC"]:
            if not X.viavel(oa.consumo_kw + ob.consumo_kw, ctx):
                continue
            v = _margem_combo(oa, ob, ligada_a, ligada_bc, ctx)
            if melhor is None or v > melhor:
                melhor = v
    if melhor is None:
        melhor = _margem_combo(M.TABELA["A"][0], M.TABELA["BC"][0], ligada_a, ligada_bc, ctx)
    _CACHE_G[chave] = melhor
    return melhor


def _valor_futuro(oa, ob, futuros) -> float:
    """Soma do melhor que as próximas horas rendem, a partir do estado que esta combinação deixa."""
    ligada_a, ligada_bc = oa.carga > 0, ob.carga > 0
    return sum(_melhor_hora(c, ligada_a, ligada_bc) for c in futuros)


def _valor(anterior, oa, ob, ctx, futuros, estado=None) -> float:
    ligada_a_ant = anterior["A"] > 0
    ligada_bc_ant = anterior["BC"] > 0
    pa = pb = None
    if estado is not None:
        pa = estado.religar_custa_partida("A") and oa.carga > 0
        pb = estado.religar_custa_partida("BC") and ob.carga > 0
    agora = _margem_combo(oa, ob, ligada_a_ant, ligada_bc_ant, ctx, pa, pb)
    return agora + _valor_futuro(oa, ob, futuros)


def _combinacoes(ctx: X.Ctx, cargas_max=None, estado=None):
    limite = cargas_max or {"A": 1.0, "BC": 1.0}
    for oa in M.TABELA["A"]:
        if oa.carga > limite["A"] + 1e-9:
            continue
        if estado is not None and oa.carga > 0 and estado.cargas["A"] == 0 and not estado.pode_partir("A"):
            continue
        for ob in M.TABELA["BC"]:
            if ob.carga > limite["BC"] + 1e-9:
                continue
            if estado is not None and ob.carga > 0 and estado.cargas["BC"] == 0 and not estado.pode_partir("BC"):
                continue
            if X.viavel(oa.consumo_kw + ob.consumo_kw, ctx):
                yield oa, ob


def decidir(estado: Estado, ctx_agora: X.Ctx, futuros=(), cargas_max=None) -> dict:
    """Escolhe as cargas desta hora. futuros: previsão (Ctx). cargas_max: limite de carga por pilha (segurança)."""
    futuros = list(futuros)
    candidatos = [(_valor(estado.cargas, oa, ob, ctx_agora, futuros, estado), oa, ob)
                  for oa, ob in _combinacoes(ctx_agora, cargas_max, estado)]
    melhor = _desempatar(candidatos, estado) if candidatos else None
    if melhor is None:
        escolha = {"A": 0.0, "BC": 0.0}
        valor = 0.0
    else:
        valor, oa, ob = melhor
        escolha = {"A": oa.carga, "BC": ob.carga}
        anterior = estado.cargas
        if anterior != escolha:
            opa = next(o for o in M.TABELA["A"] if o.carga == anterior["A"])
            opb = next(o for o in M.TABELA["BC"] if o.carga == anterior["BC"])
            # a histerese nunca mantém uma carga acima do limite de segurança (sensor com falha, temperatura etc.)
            dentro_do_limite = (cargas_max is None
                                or (opa.carga <= cargas_max["A"] + 1e-9 and opb.carga <= cargas_max["BC"] + 1e-9))
            if dentro_do_limite and X.viavel(opa.consumo_kw + opb.consumo_kw, ctx_agora):
                v_ant = _valor(anterior, opa, opb, ctx_agora, futuros, estado)
                if valor - v_ant < K.HISTERESE_R:
                    escolha = dict(anterior)
                    valor = v_ant
    anterior_antes = dict(estado.cargas)
    estado.cargas = escolha
    estado.registrar(anterior_antes, escolha)
    return {"cargas": escolha, "valor_r": round(valor, 2)}


def decidir_sol(estado: Estado, sol_kw: float, previsao_kw=(), cargas_max=None) -> dict:
    """Atalho para o cenário A: o sol medido agora e a previsão do sol das próximas horas."""
    return decidir(estado, X.ctx_a(sol_kw), [X.ctx_a(f) for f in previsao_kw], cargas_max)
