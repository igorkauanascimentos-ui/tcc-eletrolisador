"""Cenários da banca na API: linha do tempo vem dos CSV de dados_demo/."""
import csv
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from api.main import app


@pytest.fixture
def cliente():
    return TestClient(app)


def test_lista_de_cenarios_tem_os_cinco_da_banca(cliente):
    nomes = cliente.get("/cenarios").json()
    assert set(nomes) == {"nuvem", "sombra_passageira", "falha_sensor", "falha_clp", "corte_preco_alto"}


def test_cenario_desconhecido_responde_404(cliente):
    r = cliente.get("/cenarios/nao_existe")
    assert r.status_code == 404
    assert r.json()["detail"] == "cenário desconhecido"


def test_sombra_passageira_indisponivel_com_motivo(cliente):
    r = cliente.get("/cenarios/sombra_passageira").json()
    assert r["disponivel"] is False
    assert "minuto" in r["motivo"]
    assert r["linha_do_tempo"] == [] and r["resultado"] == {}


def test_nuvem_tem_24_horas_na_linha_do_tempo(cliente):
    r = cliente.get("/cenarios/nuvem").json()
    assert r["disponivel"] is True
    assert len(r["linha_do_tempo"]) == 24
    assert r["linha_do_tempo"][0]["fonte"] == "malha"
    assert r["linha_do_tempo"][0]["hipotese"] == "n/d"


def test_resumo_bate_com_o_csv(cliente):
    caminho = Path("dados_demo/malha_A_nuvem.csv")
    with open(caminho, encoding="utf-8") as f:
        soma = sum(float(l["h2_kg_h"]) for l in csv.DictReader(f, delimiter=";"))
    r = cliente.get("/cenarios/nuvem").json()
    assert abs(r["resultado"]["h2_total_kg"] - soma) < 1e-6


def test_corte_preco_alto_usa_corte_e_pld(cliente):
    r = cliente.get("/cenarios/corte_preco_alto").json()
    assert r["disponivel"] is True
    assert "pld" in r["linha_do_tempo"][0]["dado"].lower()


@pytest.mark.parametrize("nome,arq", [("falha_clp", "malha_A_falha_clp.csv"),
                                      ("falha_sensor", "malha_A_falha_sensor.csv")])
def test_contagens_conferem_com_csv_e_sem_decisao_nao_conta(cliente, nome, arq):
    with open(Path("dados_demo") / arq, encoding="utf-8") as f:
        linhas = list(csv.DictReader(f, delimiter=";"))
    sem = [l for l in linhas if l["decisao"].startswith("sem decisão")]
    if nome == "falha_clp":
        assert sem, "o cenário deveria ter linhas sem decisão"
    esperado = sum(1 for l in linhas if l["decisao"] not in
                   ("esperar", "operar com carga zero") and not l["decisao"].startswith("sem decisão"))
    recusado = sum(1 for l in linhas if l["clp_aceito"] != "True")
    r = cliente.get(f"/cenarios/{nome}").json()["resultado"]
    assert r["horas_com_decisao"] == esperado
    assert r["horas_clp_recusado"] == recusado
