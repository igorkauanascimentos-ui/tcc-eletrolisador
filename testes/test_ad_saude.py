"""Item 1 do checklist: histórico de saúde por pilha e desempate pela pilha menos desgastada."""
from controlador import decisao as D
from controlador import modelo as M


def test_historico_conta_horas_partidas_e_desgaste():
    e = D.Estado()
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})   # partida da A
    e.registrar({"A": 0.6, "BC": 0.0}, {"A": 0.6, "BC": 0.0})   # continua ligada
    assert e.saude["A"].horas == 2
    assert e.saude["A"].partidas == 1
    assert e.saude["A"].desgaste_v > 0
    assert e.saude["BC"].horas == 0


def test_parar_e_religar_depois_da_janela_conta_nova_partida():
    from controlador import premissas as K
    e = D.Estado()
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})
    e.registrar({"A": 0.6, "BC": 0.0}, {"A": 0.0, "BC": 0.0})
    for _ in range(K.JANELA_ESPERA_H + 1):
        e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.0, "BC": 0.0})
    e.registrar({"A": 0.0, "BC": 0.0}, {"A": 0.6, "BC": 0.0})
    assert e.saude["A"].partidas == 2


def test_desempate_prefere_a_pilha_menos_desgastada():
    e = D.Estado()
    e.saude["A"].desgaste_v = 1e-3     # pilha A muito gasta
    e.saude["BC"].desgaste_v = 0.0     # pilha BC nova
    oa = M.TABELA["A"][10]
    ob = M.TABELA["BC"][10]
    candidatos = [(100.0, oa, M.TABELA["BC"][0]), (100.0, M.TABELA["A"][0], ob)]
    escolhido = D._desempatar(candidatos, e)
    assert escolhido[2] is ob           # escolhe ligar a BC, que está menos desgastada


def test_desempate_nao_troca_opcao_bem_melhor():
    e = D.Estado()
    e.saude["A"].desgaste_v = 1e-3
    oa, ob = M.TABELA["A"][10], M.TABELA["BC"][10]
    candidatos = [(100.0, oa, M.TABELA["BC"][0]), (150.0, M.TABELA["A"][0], ob)]
    assert D._desempatar(candidatos, e)[0] == 150.0


def test_api_mostra_o_historico_de_saude():
    from fastapi.testclient import TestClient
    from api import main as APP
    APP._estado.saude = {"A": D.Saude(), "BC": D.Saude()}
    APP._estado.saude["A"].horas = 5
    corpo = TestClient(APP.app).get("/saude").json()
    assert corpo["A"]["horas"] == 5 and corpo["BC"]["horas"] == 0
