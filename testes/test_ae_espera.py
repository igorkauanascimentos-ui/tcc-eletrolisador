"""Item 2 do checklist: estado em espera (religar sem partida) e tempo mínimo entre partidas."""
from controlador import decisao as D
from controlador import premissas as K


def test_religar_logo_apos_parar_nao_custa_partida():
    e = D.Estado()
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})      # primeira partida: custa
    e.registrar({"A": 0.6, "BC": 0.0}, {"A": 0.0, "BC": 0.0})      # parou
    assert e.em_espera("A")
    partidas_antes = e.saude["A"].partidas
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})      # religou em 1 h
    assert e.saude["A"].partidas == partidas_antes                # sem nova partida


def test_parada_longa_vira_desligada_e_religar_custa_partida():
    e = D.Estado()
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})
    e.registrar({"A": 0.6, "BC": 0.0}, {"A": 0.0, "BC": 0.0})
    for _ in range(K.JANELA_ESPERA_H + 1):
        e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.0, "BC": 0.0})
    assert not e.em_espera("A") and e.religar_custa_partida("A")
    partidas_antes = e.saude["A"].partidas
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})
    assert e.saude["A"].partidas == partidas_antes + 1


def test_tempo_minimo_entre_partidas_bloqueia_religar_cedo():
    e = D.Estado()
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})      # partida
    e.registrar({"A": 0.6, "BC": 0.0}, {"A": 0.0, "BC": 0.0})      # parou logo
    assert not e.pode_partir("A")                                  # ainda não passou o mínimo
    for _ in range(K.MIN_HORAS_ENTRE_PARTIDAS):
        e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.0, "BC": 0.0})
    assert e.pode_partir("A")


def test_controlador_nao_religa_pilha_antes_do_tempo_minimo():
    from controlador import modelo as M
    from controlador import contexto as X
    e = D.Estado()
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})
    e.registrar({"A": 0.6, "BC": 0.0}, {"A": 0.0, "BC": 0.0})
    d = D.decidir(e, X.ctx_a(2000.0), [X.ctx_a(2000.0)] * 3)
    assert d["cargas"]["A"] == 0.0                                  # ainda não pode partir A
