"""Etapa 6: o laboratório do site calcula o mesmo número que o Python.

O site (app/lab_modelo.js) é executado no Node com os parâmetros do config.py e comparado, caso a caso,
com o modelo de harmônicas do Python (buck.py, atuadores/filme.py, filtro.py).
"""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from simulacao import config as C
from simulacao import exportar_laboratorio as el
from simulacao import filtro as fl
from simulacao import planta
from simulacao.atuadores import Filme
from simulacao.buck import com_atuador, pico_a_pico, rede_base

RAIZ = Path(__file__).resolve().parent.parent
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js não encontrado (necessário para rodar o JavaScript do site)")

CASOS = [(0.0, 0.2), (0.0, 1.0), (1.0, 1.0), (1.0, 0.2), (0.92, 0.55), (0.6, 0.2), (0.44, 0.2),
         (0.22, 0.2), (0.2, 0.5), (0.1, 0.3), (0.05, 0.2), (0.97, 0.8)]

ROTEIRO_JS = r"""
const L = require(process.argv[1]);
const entrada = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const P = entrada.parametros;
const saida = entrada.casos.map(([c, p]) => {
  const r = L.calcular(P, c, p);
  return { c, p, i_dc_a: r.iDc, sem_pp: r.semPP, antes_pp: r.antesPP, depois_pp: r.depoisPP,
           s1_a: r.s1, s2_a: r.s2, razao: r.razao, c_est: r.cEst };
});
console.log(JSON.stringify(saida));
"""


def _rodar_js(casos):
    dados = json.dumps({"parametros": el.parametros(), "casos": casos})
    arq = RAIZ / "app" / "lab_modelo.js"
    r = subprocess.run([NODE, "-e", ROTEIRO_JS, str(arq)], input=dados, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def _python(c, p):
    return el._caso(planta.modulo(C.M_MODULOS), c, p)


@pytest.fixture(scope="module")
def js():
    return _rodar_js([list(x) for x in CASOS])


def test_site_e_python_dao_o_mesmo_ripple_e_as_mesmas_correntes(js):
    for linha in js:
        py = _python(linha["c"], linha["p"])
        for k in ("i_dc_a", "sem_pp", "antes_pp", "depois_pp", "s1_a", "s2_a"):
            assert linha[k] == pytest.approx(py[k], rel=1e-9, abs=1e-12), (linha["c"], linha["p"], k)


def test_site_e_python_dao_a_mesma_razao_e_a_mesma_capacitancia_estimada(js):
    for linha in js:
        py = _python(linha["c"], linha["p"])
        assert linha["razao"] == pytest.approx(py["razao"], rel=1e-9)
        assert linha["c_est"] == pytest.approx(py["c_est"], abs=1e-9)


def test_razao_das_duas_correntes_e_a_atenuacao_do_filtro(js):
    # sensor 2 / sensor 1 é o |Zc/(Zc+Zs)| de filtro.razao
    for linha in js:
        if linha["c"] > 0:
            assert linha["s2_a"] / linha["s1_a"] == pytest.approx(float(fl.razao(linha["c"])), rel=1e-9)


def test_com_filtro_novo_a_capacitancia_estimada_e_cem_por_cento(js):
    novo = [x for x in js if x["c"] == 1.0]
    assert novo and all(abs(x["c_est"] - 1.0) < 0.002 for x in novo)


def test_ressonancia_o_filtro_pode_aumentar_o_ripple(js):
    # perto de 22% da capacitância o filtro piora o ripple (ver docs/projeto_sistema.md)
    pior = [x for x in js if x["c"] in (0.22, 0.2, 0.1) and x["depois_pp"] > x["sem_pp"]]
    assert pior, "esperava ao menos um caso em que o filtro aumenta o ripple"
    bom = [x for x in js if x["c"] == 1.0]
    assert all(x["depois_pp"] < x["sem_pp"] for x in bom)


def test_formulas_de_livro_ficam_perto_do_modelo():
    script = r"""
    const L = require(process.argv[1]);
    const P = JSON.parse(require('fs').readFileSync(0, 'utf8'));
    const saida = [[1.0, 1.0], [1.0, 0.2], [0.6, 0.2]].map(([c, p]) => {
      const pt = L.pontoOperacao(P, p), r = L.calcular(P, c, p);
      return {c, p, livro_sem: L.livroRipplePP(P, pt), sem: r.semPP, livro_dep: L.livroRippleDepoisPP(P, pt, c),
              dep: r.depoisPP, ratio_livro: L.livroAtenuacao(P, c), ratio_ideal: L.livroAtenuacaoIdeal(P, c), ratio: r.razao};
    });
    console.log(JSON.stringify(saida));
    """
    out = subprocess.run([NODE, "-e", script, str(RAIZ / "app" / "lab_modelo.js")], input=json.dumps(el.parametros()),
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, out.stderr
    for d in json.loads(out.stdout):
        assert abs(d["livro_sem"] - d["sem"]) / d["sem"] < 0.03        # buck ideal x modelo completo
        assert d["ratio_livro"] == pytest.approx(d["ratio"], rel=1e-9)  # divisor em números reais = modelo
        assert abs(d["livro_dep"] - d["dep"]) / d["dep"] < 0.30        # aproximação só com a fundamental
        assert d["ratio_ideal"] / d["ratio"] > 1.1                     # ignorar ESR e ESL erra feio


def test_arquivos_do_site_estao_em_dia_com_o_resultados_json():
    """O laboratorio.js do site é cópia da seção 'laboratorio' do resultados.json, com os parâmetros atuais."""
    js_txt = (RAIZ / "app" / "dados" / "laboratorio.js").read_text(encoding="utf-8")
    assert js_txt.startswith("window.LAB_DADOS = ")
    dados_js = json.loads(js_txt[len("window.LAB_DADOS = "):].rstrip().rstrip(";"))
    res = json.loads((RAIZ / "resultados" / "resultados.json").read_text(encoding="utf-8"))["laboratorio"]
    assert dados_js["grade_python"]["valores"]["razao"] == res["grade_python"]["valores"]["razao"]
    assert dados_js["parametros"] == pytest.approx(res["parametros"]) or dados_js["parametros"] == res["parametros"]
    atual = el.parametros()
    for k, v in atual.items():
        assert dados_js["parametros"][k] == pytest.approx(v, rel=1e-12), k


def test_grade_do_python_bate_com_o_site_em_pontos_da_grade():
    """A caixa 'três caminhos' compara o site com a grade do Python: confere alguns pontos da grade."""
    js_txt = (RAIZ / "app" / "dados" / "laboratorio.js").read_text(encoding="utf-8")
    g = json.loads(js_txt[len("window.LAB_DADOS = "):].rstrip().rstrip(";"))["grade_python"]
    casos = [(0.92, 0.55), (0.5, 0.2), (1.0, 1.0), (0.0, 0.8), (0.3, 0.35)]
    saida = _rodar_js([list(x) for x in casos])
    for linha in saida:
        i = min(range(len(g["c_rel"])), key=lambda k: abs(g["c_rel"][k] - linha["c"]))
        j = min(range(len(g["p_pu"])), key=lambda k: abs(g["p_pu"][k] - linha["p"]))
        for campo in ("sem_pp", "antes_pp", "depois_pp", "razao", "s1_a", "s2_a"):
            assert linha[campo] == pytest.approx(g["valores"][campo][i][j], rel=1e-8), (linha["c"], linha["p"], campo)
