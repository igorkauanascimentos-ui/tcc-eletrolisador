import json
import math
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
JSON = RAIZ / "resultados" / "resultados.json"
pytestmark = pytest.mark.skipif(not JSON.exists(), reason="rode python rodar.py antes")


@pytest.fixture(scope="module")
def r():
    return json.loads(JSON.read_text(encoding="utf-8"))


def _percorrer(o):
    if isinstance(o, dict):
        for v in o.values():
            yield from _percorrer(v)
    elif isinstance(o, list):
        for v in o:
            yield from _percorrer(v)
    else:
        yield o


def test_json_sem_nan_e_com_secoes_obrigatorias(r):
    for v in _percorrer(r):
        assert not (isinstance(v, float) and math.isnan(v))
    for chave in ("planta", "parametros", "perfil_dia", "classificador", "atuadores_alvo", "cenarios",
                  "cobertura_duracao", "validacao_tempo", "tabela3_tcc", "seletivo_compensa"):
        assert chave in r


def test_estimativas_estao_marcadas(r):
    tipos = {p["tipo"] for p in r["parametros"].values()}
    assert tipos <= {"estimativa", "publico"}
    assert r["parametros"]["H2_KG_H"]["tipo"] == "publico"
    assert r["parametros"]["J_A_CM2"]["tipo"] == "estimativa"
    assert r["planta"]["tipo"]["tensao_stack_v"] == "estimativa"


def test_planta_na_escala_da_edp(r):
    p = r["planta"]
    assert p["produto_celulas_corrente_ka"] == pytest.approx(593, rel=0.01)
    assert p["celulas_por_modulo"] == 37 and p["modulos"] == 4


def test_cenarios_coerentes(r):
    sims = r["cenarios"]["alvo"]
    assert len(sims) == 6
    for s in sims:
        assert 0.0 <= s["cobertura"] <= 1.0 and s["energia_perdas_kwh_dia"] >= 0
    for nome in {s["atuador"] for s in sims}:
        sel = [s for s in sims if s["atuador"] == nome and s["modo"] == "seletivo"][0]
        sem = [s for s in sims if s["atuador"] == nome and s["modo"] == "sempre_ligado"][0]
        assert sem["cobertura"] == pytest.approx(1.0)
        assert sel["cobertura"] <= sem["cobertura"] + 1e-12
        assert sel["tempo_ligado_sem_necessidade_h"] < sem["tempo_ligado_sem_necessidade_h"]
        assert set(r["seletivo_compensa"]) >= {nome}


def test_validacao_no_tempo_dentro_da_tolerancia(r):
    assert r["validacao_tempo"]["erro_relativo_max_fund_e_3a"] < 0.01


def test_tabela3_reproduzida(r):
    d = {round(x["f_h"], 2): x["d"] for x in r["tabela3_tcc"]}
    assert d[0.1] == pytest.approx(1.39, abs=0.005) and d[1.0] == pytest.approx(4.904, abs=0.001)


def test_figuras_e_tabelas_existem():
    figs = sorted((RAIZ / "resultados" / "figuras").glob("fig*.png"))
    tabs = sorted((RAIZ / "resultados" / "tabelas").glob("tab*.md"))
    assert len(figs) == 16 and len(tabs) >= 15
    assert all(f.stat().st_size > 5000 for f in figs)
