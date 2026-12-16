"""Planilha de conferência de um dia (cenário A): a conta da margem por hora, com fórmulas abertas.

Os valores que vêm do controlador (cargas, consumo da planta e partidas) entram como dados.
Todo o resto é fórmula: hidrogênio (Faraday), valor, desgaste, custo de partida, energia e margem.
Gera um .xlsx sem biblioteca externa, com um valor calculado guardado em cada fórmula.
A mesma fórmula é avaliada aqui em Python, e o total precisa bater com a simulação.
"""
import csv
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from controlador import comparar as CM
from controlador import contexto as X
from controlador import decisao as D
from controlador import modelo as M
from controlador import premissas as K
from planta_virtual import pecem as P
from planta_virtual import planta as PL

DIA = "2025-04-28"
ARQ_SOL = Path("dados_demo/ano_2025_sol.csv")
SAIDA = Path("docs/registro_2026-12-13/planilha_conferencia_2025-04-28.xlsx")


def _dados_do_dia():
    linhas = [l for l in csv.DictReader(open(ARQ_SOL, encoding="utf-8"), delimiter=";")
              if l["data_hora"].startswith(DIA)]
    linhas.sort(key=lambda l: l["data_hora"])
    assert len(linhas) == 24, len(linhas)
    sol = [PL.potencia_solar_kw(float(l["real_w_m2"])) for l in linhas]
    ctx = [X.ctx_a(s) for s in sol]
    prev = [X.ctx_a(PL.potencia_solar_kw(float(l["previsao_w_m2"]))) for l in linhas]
    return sol, ctx, prev


def _cargas_e_partidas(ctx, prev):
    """Cargas do controlador no dia (mesma rotina de controlador/comparar.py) e partidas hora a hora."""
    estado = D.Estado()
    cargas = []
    for i, c in enumerate(ctx):
        futuros = prev[i + 1: i + 1 + K.HORIZONTE_PREVISAO_H]
        cargas.append(D.decidir(estado, c, futuros)["cargas"])
    anterior = {"A": 0.0, "BC": 0.0}
    parada = {"A": 999, "BC": 999}
    partidas = []
    for cg in cargas:
        n = 0
        for s in ("A", "BC"):
            custa = anterior[s] == 0 and cg[s] > 0 and parada[s] > K.JANELA_ESPERA_H
            n += 1 if custa else 0
            parada[s] = 0 if cg[s] > 0 else parada[s] + 1
        partidas.append(n)
        anterior = {"A": cg["A"], "BC": cg["BC"]}
    consumo = [PL.potencia_eletrica_kw({"A": cg["A"], "BC": cg["BC"]}) for cg in cargas]
    return cargas, partidas, consumo


def _parametros():
    cel_a, cel_bc = P.PILHAS["A"]["celulas"], P.PILHAS["BC"]["celulas"]
    return [
        ("PRECO", "Preço do hidrogênio (R$/kg)", K.PRECO_H2_R_KG),
        ("CUSTO_TROCA", "Custo de troca da pilha (R$)", K.CUSTO_TROCA_R),
        ("FIM_VIDA", "Fração de aumento de tensão no fim de vida", K.FRACAO_FIM_VIDA),
        ("V0", "Tensão de célula nova em carga nominal (V)", K.V0_CELULA),
        ("TAXA_OP", "Desgaste em operação, carga média (V/h)", K.TAXA_OPERACAO_V_H),
        ("DESG_PARADA", "Desgaste com pilha parada (V/h)", K.DESG_PARADA_V_H),
        ("DESG_PARTIDA", "Desgaste por partida (V por célula)", K.DESG_PARTIDA_V),
        ("CORR_A", "Corrente nominal da pilha A (A)", P.PILHAS["A"]["corrente_a"]),
        ("CEL_A", "Células da pilha A", cel_a),
        ("CORR_BC", "Corrente nominal da pilha BC (A)", P.PILHAS["BC"]["corrente_a"]),
        ("CEL_BC", "Células da pilha BC", cel_bc),
        ("MM_H2", "Massa molar do H2 (g/mol)", P.MASSA_MOLAR_H2_G_MOL),
        ("FARADAY", "Constante de Faraday (C/mol)", P.FARADAY_C_MOL),
        ("CUSTO_ENERGIA", "Custo da energia no cenário A (R$/kWh)", K.CUSTO_ENERGIA_CENARIO_A),
        ("CARGA_BAIXA", "Carga baixa (fração)", K.CARGA_BAIXA),
        ("CARGA_MEDIA", "Carga média (fração)", K.CARGA_MEDIA),
        ("MU_BAIXA", "Multiplicador do desgaste em carga baixa", K.FATOR_CARGA_BAIXA),
    ]


def montar():
    sol, ctx, prev = _dados_do_dia()
    cargas, partidas, consumo = _cargas_e_partidas(ctx, prev)
    _tab, saida = CM.resumo(ctx, prev, incluir_otimo=False)
    # resumo() arredonda a margem para inteiro; a conferência usa o valor sem arredondamento.
    margem_sim = CM.avaliar(ctx, saida["controlador"])["margem_r"]

    celulas = {}   # endereço -> ("v", valor) ou ("f", fórmula)
    nomes = {}
    linha = 3
    celulas["A1"] = ("t", f"Conferência da margem de um dia (cenário A), {DIA}. Dados do controlador em azul; fórmulas abertas.")
    celulas["A2"] = ("t", "Parâmetros (vêm de controlador/premissas.py e planta_virtual/pecem.py)")
    for chave, rotulo, valor in _parametros():
        celulas[f"A{linha}"] = ("t", rotulo)
        celulas[f"B{linha}"] = ("v", float(valor))
        nomes[chave] = f"$B${linha}"
        linha += 1
    cab = 22
    cols = ["Hora", "Sol (kW)", "Carga A", "Carga BC", "Consumo da planta (kW)", "Fator A", "Fator BC",
            "H2 (kg/h)", "Valor do H2 (R$)", "Desgaste (V)", "Custo do desgaste (R$)", "Partidas",
            "Custo das partidas (R$)", "Custo da energia (R$)", "Margem da hora (R$)", "Margem acumulada (R$)"]
    for j, nome in enumerate(cols):
        celulas[f"{chr(65 + j)}{cab}"] = ("t", nome)
    fator = ("IF({c}>0,IF({c}<={cb},{mu},IF({c}>={cm},1,{mu}+(1-{mu})*({c}-{cb})/({cm}-{cb}))),0)")
    for h in range(24):
        r = cab + 1 + h
        celulas[f"A{r}"] = ("v", float(h))
        celulas[f"B{r}"] = ("v", round(sol[h], 4))
        celulas[f"C{r}"] = ("v", cargas[h]["A"])
        celulas[f"D{r}"] = ("v", cargas[h]["BC"])
        celulas[f"E{r}"] = ("v", round(consumo[h], 6))
        celulas[f"F{r}"] = ("f", fator.format(c=f"C{r}", cb=nomes["CARGA_BAIXA"], cm=nomes["CARGA_MEDIA"], mu=nomes["MU_BAIXA"]))
        celulas[f"G{r}"] = ("f", fator.format(c=f"D{r}", cb=nomes["CARGA_BAIXA"], cm=nomes["CARGA_MEDIA"], mu=nomes["MU_BAIXA"]))
        celulas[f"H{r}"] = ("f", f"(C{r}*{nomes['CORR_A']}*{nomes['CEL_A']}+D{r}*{nomes['CORR_BC']}*{nomes['CEL_BC']})/(2*{nomes['FARADAY']})*{nomes['MM_H2']}*3600/1000")
        celulas[f"I{r}"] = ("f", f"H{r}*{nomes['PRECO']}")
        celulas[f"J{r}"] = ("f", f"IF(C{r}>0,{nomes['TAXA_OP']}*F{r},{nomes['DESG_PARADA']})+IF(D{r}>0,{nomes['TAXA_OP']}*G{r},{nomes['DESG_PARADA']})")
        celulas[f"K{r}"] = ("f", f"J{r}/({nomes['FIM_VIDA']}*{nomes['V0']})*{nomes['CUSTO_TROCA']}")
        celulas[f"L{r}"] = ("v", float(partidas[h]))
        celulas[f"M{r}"] = ("f", f"L{r}*{nomes['DESG_PARTIDA']}/({nomes['FIM_VIDA']}*{nomes['V0']})*{nomes['CUSTO_TROCA']}")
        celulas[f"N{r}"] = ("f", f"E{r}*{nomes['CUSTO_ENERGIA']}")
        celulas[f"O{r}"] = ("f", f"I{r}-K{r}-M{r}-N{r}")
        celulas[f"P{r}"] = ("f", f"O{r}" if h == 0 else f"P{r-1}+O{r}")
    tot = cab + 25
    ini, fim = cab + 1, cab + 24
    celulas[f"A{tot}"] = ("t", "Total do dia")
    for col in "HIKMNO":
        celulas[f"{col}{tot}"] = ("f", f"SUM({col}{ini}:{col}{fim})")
    conf = tot + 2
    celulas[f"A{conf}"] = ("t", "Margem do dia pela simulação (controlador/comparar.py)")
    celulas[f"B{conf}"] = ("v", float(margem_sim))
    celulas[f"A{conf+1}"] = ("t", "Diferença: total da planilha menos a simulação (deve ser zero)")
    celulas[f"B{conf+1}"] = ("f", f"ROUND(O{tot}-B{conf},2)")
    return celulas, tot, conf, margem_sim


def _avaliar(celulas):
    """Calcula as fórmulas com as mesmas regras do Excel usadas aqui (+ - * / ( ), SUM, IF, ROUND)."""
    val = {k: v[1] for k, v in celulas.items() if v[0] in ("v",)}
    for k, v in celulas.items():
        if v[0] == "t":
            val[k] = v[1]
    pendentes = {k: v[1] for k, v in celulas.items() if v[0] == "f"}
    def ref(m):
        return f"_v('{m.group(0)}')"
    def sum_(m):
        col, a, b = m.group(1), int(m.group(2)), int(m.group(3))
        return "(" + "+".join(f"{col}{r}" for r in range(a, b + 1)) + ")"
    ambiente = {"_if": lambda c, a, b: a if c else b, "ROUND": lambda x, n: round(x, int(n))}
    for _ in range(60):
        for k, f in list(pendentes.items()):
            expr = re.sub(r"SUM\(([A-Z])(\d+):[A-Z](\d+)\)", lambda m: sum_(m), f)
            expr = expr.replace("IF(", "_if(")
            expr = re.sub(r"\$?[A-Z]+\$?\d+", lambda m: f"_v('{m.group(0).replace('$', '')}')", expr)
            try:
                ambiente["_v"] = lambda a: val[a]
                val[k] = eval(expr.replace("<>", "!="), ambiente)
                del pendentes[k]
            except KeyError:
                continue
    if pendentes:
        raise RuntimeError(f"fórmulas não resolvidas: {list(pendentes)[:5]}")
    return val


def _xlsx(celulas, valores, caminho: Path):
    def col_linha(ref):
        m = re.match(r"([A-Z]+)(\d+)", ref)
        return m.group(1), int(m.group(2))
    linhas = {}
    for ref in celulas:
        c, r = col_linha(ref)
        linhas.setdefault(r, []).append((c, ref))
    xml_linhas = []
    for r in sorted(linhas):
        partes = []
        for c, ref in sorted(linhas[r], key=lambda x: (len(x[0]), x[0])):
            tipo, conteudo = celulas[ref]
            if tipo == "t":
                partes.append(f'<c r="{ref}" t="inlineStr"><is><t>{escape(conteudo)}</t></is></c>')
            elif tipo == "v":
                partes.append(f'<c r="{ref}"><v>{repr(float(conteudo))}</v></c>')
            else:
                v = valores[ref]
                partes.append(f'<c r="{ref}"><f>{escape(conteudo)}</f><v>{repr(float(v))}</v></c>')
        xml_linhas.append(f'<row r="{r}">' + "".join(partes) + "</row>")
    planilha = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                "<sheetData>" + "".join(xml_linhas) + "</sheetData></worksheet>")
    arquivos = {
        "[Content_Types].xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            "</Types>",
        "_rels/.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            "</Relationships>",
        "xl/workbook.xml": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Dia" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels": '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            "</Relationships>",
        "xl/worksheets/sheet1.xml": planilha,
    }
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(caminho, "w", zipfile.ZIP_DEFLATED) as z:
        for nome, conteudo in arquivos.items():
            z.writestr(nome, conteudo)


def gerar():
    celulas, tot, conf, margem_sim = montar()
    valores = _avaliar(celulas)
    _xlsx(celulas, valores, SAIDA)
    return {"margem_planilha": round(valores[f"O{tot}"], 2), "margem_simulacao": round(margem_sim, 2),
            "diferenca": valores[f"B{conf+1}"], "arquivo": str(SAIDA)}


if __name__ == "__main__":
    print(gerar())
