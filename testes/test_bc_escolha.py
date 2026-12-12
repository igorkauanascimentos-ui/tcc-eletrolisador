from controlador import premissas as K
from controlador.escolha import Opcao, escolher
from controlador.hipoteses import Hipotese

PRECOS = {"energia_r_kwh": 0.30}


def opcoes_exemplo():
    return [
        Opcao("manter",    {"A": 0.8, "BC": 0.6}, h2_kg=10.0, desgaste_uv=2.0, energia_kwh=100.0),
        Opcao("reduzir",   {"A": 0.5, "BC": 0.5}, h2_kg=6.0,  desgaste_uv=1.0, energia_kwh=60.0),
        Opcao("monitorar", {"A": 0.8, "BC": 0.6}, h2_kg=10.0, desgaste_uv=2.0, energia_kwh=100.0),
        Opcao("zero",      {"A": 0.0, "BC": 0.0}, h2_kg=0.0,  desgaste_uv=0.0, energia_kwh=0.0),
    ]


CHEIO = {"A": 1.0, "BC": 1.0}


def custo_da(o):
    return -o.h2_kg * K.PRECO_H2_R_KG + K.custo_desgaste_r(o.desgaste_uv * 1e-6) + o.energia_kwh * PRECOS["energia_r_kwh"]


def test_nunca_passa_do_limite():
    e = escolher(Hipotese.NORMAL, opcoes_exemplo(), cargas_max={"A": 0.5, "BC": 0.5}, precos=PRECOS)
    assert e.cargas["A"] <= 0.5 + 1e-9 and e.cargas["BC"] <= 0.5 + 1e-9


def test_sombra_passageira_escolhe_monitorar():
    e = escolher(Hipotese.SOMBRA_PASSAGEIRA, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.nome == "monitorar"
    assert "monitorar" in e.justificativa.lower()


def test_falha_de_sensor_zera_cargas():
    e = escolher(Hipotese.FALHA_SENSOR, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.cargas == {"A": 0.0, "BC": 0.0}


def test_falha_do_clp_zera_cargas():
    e = escolher(Hipotese.FALHA_CLP, opcoes_exemplo(), cargas_max=CHEIO, precos=PRECOS)
    assert e.cargas == {"A": 0.0, "BC": 0.0}


def test_normal_escolhe_a_de_menor_custo_entre_as_viaveis():
    opcoes = opcoes_exemplo()
    viaveis = [o for o in opcoes if o.cargas["A"] <= 1.0 and o.cargas["BC"] <= 1.0]
    melhor = min(viaveis, key=lambda o: (custo_da(o), o.desgaste_uv))
    e = escolher(Hipotese.NORMAL, opcoes, cargas_max=CHEIO, precos=PRECOS)
    assert e.nome == melhor.nome
    assert abs(e.custo_esperado_r - custo_da(melhor)) < 1e-6


def test_sem_opcao_viavel_devolve_zero():
    e = escolher(Hipotese.NORMAL, [Opcao("manter", {"A": 0.8, "BC": 0.6}, 10.0, 2.0, 100.0)],
                 cargas_max={"A": 0.0, "BC": 0.0}, precos=PRECOS)
    assert e.cargas == {"A": 0.0, "BC": 0.0}
