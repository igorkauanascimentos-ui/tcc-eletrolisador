"""Segurança: a histerese não pode manter uma carga acima do limite (sensor com falha, temperatura, pureza).

Caso real (11/12/2026): pilha A ligada a 20%, sensor de corrente com falha (limite 0), previsão de sol.
Antes da correção, a histerese mantinha os 20% e a pilha continuava operando.
"""
from controlador import contexto as X
from controlador import decisao as D


def _estado_ligado(a=0.2, bc=0.0):
    e = D.Estado()
    e.cargas = {"A": a, "BC": bc}
    return e


def test_limite_zero_para_mesmo_com_pilha_ligada_e_previsao():
    e = _estado_ligado(a=0.2)
    futuros = [X.ctx_a(1000.0) for _ in range(12)]
    d = D.decidir(e, X.ctx_a(900.0), futuros, {"A": 0.0, "BC": 0.0})
    assert d["cargas"] == {"A": 0.0, "BC": 0.0}


def test_limite_parcial_respeitado_pela_histerese():
    e = _estado_ligado(a=0.4)
    d = D.decidir(e, X.ctx_a(900.0), [], {"A": 0.2, "BC": 1.0})
    assert d["cargas"]["A"] <= 0.2 + 1e-9


def test_sem_limite_a_histerese_continua_valendo():
    # sem restrição, a pilha ligada pode ser mantida pela histerese (comportamento anterior, preservado)
    e = _estado_ligado(a=0.4)
    d = D.decidir(e, X.ctx_a(900.0), [], None)
    assert d["cargas"]["A"] > 0
