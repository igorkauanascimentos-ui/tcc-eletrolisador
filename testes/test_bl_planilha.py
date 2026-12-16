"""Conferência da planilha de um dia: a conta em fórmulas precisa bater com a simulação (diferença zero)."""
import zipfile
import xml.etree.ElementTree as ET

from controlador import planilha_dia as PD


def test_planilha_bate_com_simulacao(tmp_path, monkeypatch):
    monkeypatch.setattr(PD, "SAIDA", tmp_path / "planilha.xlsx")
    r = PD.gerar()
    assert r["diferenca"] == 0.0
    assert abs(r["margem_planilha"] - r["margem_simulacao"]) < 0.005


def test_xlsx_bem_formado(tmp_path, monkeypatch):
    monkeypatch.setattr(PD, "SAIDA", tmp_path / "planilha.xlsx")
    PD.gerar()
    with zipfile.ZipFile(tmp_path / "planilha.xlsx") as z:
        for nome in z.namelist():
            ET.fromstring(z.read(nome))
        folha = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
    assert "<f>" in folha and "SUM(" in folha
