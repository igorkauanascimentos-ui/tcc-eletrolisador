"""As regras fixas do TCC: ingênua, escalonada e sempre ligada (esta só no cenário B).

Todas recebem o contexto da hora (o que é grátis, o preço e o limite da rede) e não olham o futuro.
- Ingênua: liga as duas pilhas com a mesma carga, a maior que couber.
- Escalonada: enche a pilha A primeiro; a BC só entra com a sobra.
- Sempre ligada: mantém as duas pilhas na maior carga possível o tempo todo.
"""
from . import contexto as X
from . import modelo as M
from . import premissas as K


def _maior_carga_que_cabe(pilha: str, ctx: X.Ctx, folga_kw: float = None) -> float:
    melhor = 0.0
    for o in M.TABELA[pilha]:
        if o.carga == 0:
            continue
        if folga_kw is None:
            if X.viavel(o.consumo_kw, ctx):
                melhor = max(melhor, o.carga)
        elif o.consumo_kw <= folga_kw + 1e-6:
            melhor = max(melhor, o.carga)
    return melhor


def ingenua(ctx: X.Ctx) -> dict:
    for c in K.CARGAS_GRADE[1:][::-1]:
        o_a = next(o for o in M.TABELA["A"] if o.carga == c)
        o_b = next(o for o in M.TABELA["BC"] if o.carga == c)
        if X.viavel(o_a.consumo_kw + o_b.consumo_kw, ctx):
            return {"A": c, "BC": c}
    return {"A": 0.0, "BC": 0.0}


def escalonada(ctx: X.Ctx) -> dict:
    ca = _maior_carga_que_cabe("A", ctx)
    if ca == 0:
        return {"A": 0.0, "BC": 0.0}
    o_a = next(o for o in M.TABELA["A"] if o.carga == ca)
    folga = ctx.limite_kw() - o_a.consumo_kw
    cb = _maior_carga_que_cabe("BC", ctx, folga_kw=folga)
    return {"A": ca, "BC": cb}


def sempre_ligada(ctx: X.Ctx) -> dict:
    """Mantém as pilhas o tempo todo: a maior carga igual para as duas que couber."""
    return ingenua(ctx)
