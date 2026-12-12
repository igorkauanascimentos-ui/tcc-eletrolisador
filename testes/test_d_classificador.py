import numpy as np
import pytest
from scipy.signal import sawtooth

from simulacao import config as C
from simulacao import features as feat
from simulacao import sinais as sg
from simulacao import validacao as va
from simulacao import classificador as clf
from simulacao.medicao import Cadeia, IDEAL, medir, variar

FS = C.FS_HZ


def _triangulo(f=10e3, pp=0.1):
    t = np.arange(10000) / FS
    return 1.0 + 0.5 * pp * sawtooth(2 * np.pi * f * t + 0.3, 0.5)


def test_features_do_triangulo_ideal():
    x = _triangulo()
    f = dict(zip(feat.NOMES, feat.extrair(x, FS)))
    assert f["f_dominante_hz"] == pytest.approx(10e3, abs=40)
    assert f["h3_h1"] == pytest.approx(1 / 9, rel=0.15)
    assert f["fator_crista"] == pytest.approx(np.sqrt(3), rel=0.03)
    assert f["amp_rel_pp"] == pytest.approx(0.1, rel=0.02)
    assert f["energia_acima_5k"] > 0.95
    assert len(feat.NOMES) == 9


def test_features_da_senoide_sem_harmonicas():
    t = np.arange(10000) / FS
    x = 1.0 + 0.05 * np.sin(2 * np.pi * 300 * t)
    f = dict(zip(feat.NOMES, feat.extrair(x, FS)))
    assert f["fator_crista"] == pytest.approx(np.sqrt(2), rel=0.03)
    assert f["h3_h1"] < 0.02
    assert f["energia_abaixo_500"] > 0.95


def test_medicao_ideal_nao_altera_o_sinal():
    x = _triangulo()
    y, fs = medir(x, FS, IDEAL, np.random.default_rng(1))
    assert fs == FS
    assert np.allclose(y, x, atol=1e-9)


def test_medicao_adc_e_ruido_e_ganho_e_taxa():
    x = _triangulo()
    rng = np.random.default_rng(2)
    y, _ = medir(x, FS, variar(IDEAL, ideal=False, bits=10, faixa_pu=2.0), rng)
    lsb = 2.0 / 1024
    assert np.max(np.abs(y - x)) <= lsb
    assert len(np.unique(np.round(y / lsb))) < 100
    z, _ = medir(np.ones(10000), FS, variar(IDEAL, ruido_pu=0.01), np.random.default_rng(3))
    assert np.std(z) == pytest.approx(0.01, rel=0.05)
    g, _ = medir(np.ones(10000), FS, variar(IDEAL, ganho_erro=0.02), rng)
    assert g.mean() == pytest.approx(1.02)
    d, fs2 = medir(x, FS, variar(IDEAL, fs_hz=100e3), rng)
    assert fs2 == 100e3 and len(d) == 5000


def test_banda_do_sensor_atenua_alta_frequencia():
    x = _triangulo(f=10e3, pp=0.1)
    y, _ = medir(x, FS, variar(IDEAL, banda_hz=10e3), np.random.default_rng(4))
    assert np.std(y) < 0.8 * np.std(x)


def test_janela_classe1_tem_pico_em_10k_e_media_um():
    rng = np.random.default_rng(5)
    x, m = sg.gerar_janela(1, 0.5, rng)
    f = dict(zip(feat.NOMES, feat.extrair(x, FS)))
    assert f["f_dominante_hz"] == pytest.approx(10e3, rel=0.03)
    assert x.mean() == pytest.approx(1.0, abs=0.01)
    assert m.amp10k_pp == pytest.approx(f["amp_rel_pp"], rel=0.15)


def test_amplitude_cresce_quando_a_potencia_cai():
    rng = np.random.default_rng(6)
    _, a = sg.gerar_janela(1, 0.9, rng)
    _, b = sg.gerar_janela(1, 0.25, rng)
    assert b.amp10k_pp > 2.0 * a.amp10k_pp


def test_rotulo_de_dano_segue_a_regra():
    rng = np.random.default_rng(7)
    _, baixo = sg.gerar_janela(1, 1.0, rng)          # ripple de cerca de 4%, abaixo do limite
    _, alto = sg.gerar_janela(1, 0.25, rng)          # ripple acima do limite
    assert not baixo.nocivo and alto.nocivo
    for c in (0, 2, 3):
        _, m = sg.gerar_janela(c, 0.25, rng)
        assert not m.nocivo
    _, m4 = sg.gerar_janela(4, 0.25, rng)
    assert m4.nocivo


def test_geracao_reproduzivel_com_semente_fixa():
    a, _ = sg.gerar_janela(4, 0.4, np.random.default_rng(11))
    b, _ = sg.gerar_janela(4, 0.4, np.random.default_rng(11))
    c, _ = sg.gerar_janela(4, 0.4, np.random.default_rng(12))
    assert np.array_equal(a, b) and not np.array_equal(a, c)


@pytest.fixture(scope="module")
def pequeno():
    return va.gerar_conjunto(60, 123, Cadeia())


def test_conjunto_tem_5_classes_balanceadas(pequeno):
    assert np.bincount(pequeno["classe"]).tolist() == [60] * 5
    assert pequeno["X"].shape == (300, 9)


def test_regra_e_classificadores_aprendem(pequeno):
    d = pequeno
    modelos, regra = va.treinar_todos(d["X"], d["classe"], d["nocivo"], 1)
    r = va._avaliar_tres(modelos, regra, d["X"], d["classe"], d["nocivo"])
    assert r["svm"]["f1"] > 0.8 and r["floresta"]["f1"] > 0.8 and r["limiar"]["f1"] > 0.5
    assert regra.limite is not None and 0.0 < regra.limite < 1.0


def test_faixa_de_teste_nunca_aparece_no_treino(pequeno):
    d = pequeno
    faixas = C.FAIXAS_POTENCIA
    for b in range(len(faixas) - 1):
        lo, hi = faixas[b], faixas[b + 1]
        teste = (d["p"] >= lo) & (d["p"] <= hi if b == len(faixas) - 2 else d["p"] < hi)
        treino = ~teste
        assert not np.any(treino & teste)
        assert not np.any((d["p"][treino] >= lo) & (d["p"][treino] < hi) & (b < len(faixas) - 2))


def test_cv_agrupado_escolhe_hiperparametros(pequeno):
    d = pequeno
    g = va._grupos_de_faixa(d["p"])
    assert set(np.unique(g)) <= {0, 1, 2, 3}
    m = clf.treinar_svm(d["X"], d["classe"], 1, grupos=g)
    h = va._hiperparametros(m)
    assert h["C"] in C.GRADE_SVM_C and h["gamma"] in C.GRADE_SVM_GAMMA


def test_experimento_de_faixas_roda(pequeno):
    res, prev = va.experimento_faixas(pequeno, 1)
    assert len(res["por_faixa"]) == 4
    assert prev["svm"].shape == (300,)
    probs = va.probabilidades_de_decisao(pequeno, prev["svm"])
    assert len(probs) == 4 and all(0 <= p["p_deteccao"] <= 1 for p in probs)
