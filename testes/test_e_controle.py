import numpy as np
import pytest

from simulacao import config as C
from simulacao import controle as ct
from simulacao import cenarios as cn
from simulacao import planta
from simulacao.atuadores import SupercapPassivo, Filme, Indutor

MOD = planta.modulo(4)
PROBS = {"vies_rel": 0.03, "dp_rel": 0.04, "tipo_ok_por_faixa": [0.95, 1.0, 1.0, 1.0]}


def test_histerese_de_limiar_evita_alternar_perto_do_limite():
    rng = np.random.default_rng(1)
    amp = 0.10 + 0.006 * rng.standard_normal(20000)       # ripple parado no limite, com ruído de estimativa
    ok = np.ones_like(amp, bool)
    _, man_sem = ct.maquina_histerese(ok, amp, 3, 10, 0.10, 0.10)
    _, man_com = ct.maquina_histerese(ok, amp, 3, 10, 0.10, 0.08)
    assert man_com < 0.2 * man_sem


def test_histerese_entra_e_sai_nos_limites_certos():
    amp = np.concatenate([np.full(10, 0.05), np.full(20, 0.15), np.full(30, 0.09), np.full(30, 0.05)])
    con, man = ct.maquina_histerese(np.ones(len(amp), bool), amp, 3, 10, 0.10, 0.08)
    assert not con[:13].any() and con[13]               # entra após 3 janelas com 0,15
    assert con[30:59].all()                              # 0,09 está entre os limites: continua ligado
    assert man == 2 and not con[-1]


def test_tipo_nao_nocivo_desliga_mesmo_com_amplitude_alta():
    amp = np.full(50, 0.2)
    ok = np.concatenate([np.ones(10, bool), np.zeros(40, bool)])
    con, man = ct.maquina_histerese(ok, amp, 3, 10, 0.10, 0.08)
    assert con[5] and not con[-1] and man == 2


def test_maquina_transicoes_conhecidas():
    f = np.array([0, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], bool)
    con, man = ct.maquina(f, n_pers=3, m_pers=10)
    # entra ao fim da 3ª janela nociva (índice 3), vale a partir do índice 4
    assert not con[:4].any() and con[4]
    # sai depois de 10 janelas seguidas sem nociva: contagem começa no índice 5, completa no 14
    assert con[14] and not con[15]
    assert man == 2


def test_persistencia_ignora_pulsos_curtos():
    f = np.zeros(200, bool)
    f[[10, 40, 41, 80, 120, 121]] = True
    con, man = ct.maquina(f, 3, 10)
    assert not con.any() and man == 0


def test_histerese_nao_alterna_com_falha_curta():
    f = np.ones(100, bool)
    f[50:53] = False            # falha de 3 janelas, menor que M
    con, man = ct.maquina(f, 3, 10)
    assert con[4:].all() and man == 1


def test_atraso_de_entrada_igual_a_n_janelas():
    f = np.ones(50, bool)
    con, _ = ct.maquina(f, 3, 10)
    assert np.argmax(con) == 3
    assert ct.atraso_s(3) == pytest.approx(0.15)


def test_eventos_criticos():
    r = np.array([0.1, 0.4, 0.5, 0.1, 0.35, 0.1])
    assert ct.eventos_criticos(r, 0.3) == 2


def test_cobertura_por_duracao_confere_com_conta_analitica():
    res = cn.cobertura_vs_duracao([0.1, 0.2, 0.5, 1.0, 10.0, 100.0], p_det=1.0, p_fa=0.0, semente=1)
    for x in res:
        assert x["cobertura_simulada"] == pytest.approx(x["cobertura_analitica_ideal"], abs=1e-9)
    assert res[0]["cobertura_simulada"] == 0.0          # evento menor que o atraso
    assert res[-1]["cobertura_simulada"] > 0.99


def test_cobertura_cai_com_deteccao_imperfeita():
    a = cn.cobertura_vs_duracao([2.0], 1.0, 0.0, 1)[0]["cobertura_simulada"]
    b = cn.cobertura_vs_duracao([2.0], 0.7, 0.0, 1)[0]["cobertura_simulada"]
    assert b < a


@pytest.fixture(scope="module")
def dia_ideal():
    return {a.nome: {modo: cn.simular_dia(a, modo, PROBS, 7, deteccao_ideal=True)
                     for modo in ("sempre_ligado", "seletivo")}
            for a in (SupercapPassivo(MOD), Filme(MOD), Indutor(MOD))}


def test_sempre_ligado_cobre_tudo_sem_manobras(dia_ideal):
    for nome, d in dia_ideal.items():
        s = d["sempre_ligado"]
        assert s["cobertura"] == pytest.approx(1.0)
        assert s["manobras_por_dia"] == 0
        assert s["tempo_ligado_sem_necessidade_h"] > s["tempo_ligado_h"] * 0.5


def test_seletivo_liga_menos_e_cobre_quase_tudo(dia_ideal):
    for nome, d in dia_ideal.items():
        s, a = d["seletivo"], d["sempre_ligado"]
        assert s["tempo_ligado_h"] < a["tempo_ligado_h"]
        assert 0.97 < s["cobertura"] < 1.0           # eventos de cerca de 18 min: só o atraso de 150 ms
        assert s["manobras_por_dia_por_modulo"] == 4 and s["manobras_por_dia"] == 16
        assert s["tempo_nocivo_sem_protecao_s"] < 4 * 0.5


def test_indutor_perde_menos_no_modo_seletivo(dia_ideal):
    d = dia_ideal["indutor"]
    assert d["seletivo"]["energia_perdas_kwh_dia"] < 0.2 * d["sempre_ligado"]["energia_perdas_kwh_dia"]


def test_perda_do_supercap_e_pequena(dia_ideal):
    d = dia_ideal["supercap_passivo"]
    assert d["seletivo"]["energia_perdas_kwh_dia"] < d["sempre_ligado"]["energia_perdas_kwh_dia"] + 1e-9


def test_deteccao_imperfeita_fica_perto_da_ideal():
    a = SupercapPassivo(MOD)
    ideal = cn.simular_dia(a, "seletivo", PROBS, 3, deteccao_ideal=True)
    real = cn.simular_dia(a, "seletivo", PROBS, 3, deteccao_ideal=False)
    # o viés positivo da amplitude estimada pode antecipar a ligação, então a cobertura real
    # não é necessariamente menor que a ideal; ela só precisa ficar perto
    assert abs(real["cobertura"] - ideal["cobertura"]) < 0.01
    assert real["janelas_nocivas"] == ideal["janelas_nocivas"]


def test_tipo_nocivo_nao_reconhecido_derruba_a_cobertura():
    a = SupercapPassivo(MOD)
    ruim = dict(PROBS, tipo_ok_por_faixa=[0.5, 1.0, 1.0, 1.0])
    s = cn.simular_dia(a, "seletivo", ruim, 3)
    bom = cn.simular_dia(a, "seletivo", PROBS, 3)
    assert s["cobertura"] < bom["cobertura"]


def test_histerese_reduz_manobras_no_dia():
    a = SupercapPassivo(MOD)
    com = cn.simular_dia(a, "seletivo", PROBS, 3, histerese=True)
    sem = cn.simular_dia(a, "seletivo", PROBS, 3, histerese=False)
    assert com["manobras_por_dia"] <= sem["manobras_por_dia"]
    assert com["manobras_por_dia_por_modulo"] < 40
