"""Gera os dados que a interface mostra (dia de 28/04/2025, cenário A).

Roda o dia de verdade: a planta calcula o sol, a API decide (HTTP), o CLP aplica (Modbus).
Cada mensagem trocada entre as peças vai para um registro com código encadeado (hash),
para mostrar que o registro não foi editado depois.

Uso (com a API na porta 8000 e o CLP na porta 5020 no ar):
    python painel/gerar_dados.py            -> painel/dados/dia_A.json
    python painel/gerar_dados.py falha      -> painel/dados/dia_A_falha.json (API fora às 12h e 13h)
"""
import csv
import hashlib
import json
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from planta_virtual import planta as PL  # noqa: E402
from planta_virtual import malha as M  # noqa: E402
from controlador import premissas as K  # noqa: E402
from planta_virtual import medicoes as MD  # noqa: E402

SAIDA = RAIZ / "painel" / "dados"


class Canal:
    """Registro das mensagens, com código encadeado (cada linha guarda o código da anterior)."""

    def __init__(self):
        self.mensagens = []
        self.anterior = "0" * 64

    def enviar(self, hora, de, para, tipo, conteudo):
        registro = {"n": len(self.mensagens) + 1, "hora": hora, "de": de, "para": para,
                    "tipo": tipo, "conteudo": conteudo, "anterior": self.anterior}
        texto = json.dumps(registro, sort_keys=True, ensure_ascii=False)
        codigo = hashlib.sha256(texto.encode("utf-8")).hexdigest()
        registro["texto"] = texto          # o texto exato usado no código (a tela confere a partir dele)
        registro["codigo"] = codigo
        self.anterior = codigo
        self.mensagens.append(registro)


def parametros():
    """Lista de parâmetros que a interface mostra, com a origem de cada um."""
    lista = [
        ("Potência nominal do eletrolisador", 1250, "kW", "TCC, Tabela 1 (EDP 2023)"),
        ("Carga mínima por pilha", 15, "%", "TCC, Tabela 1 (Tegani et al., 2026)"),
        ("Pilha A: células e corrente", "120 células, 3.750 A", "", "TCC, Tabela 1 (Silva 2024)"),
        ("Pilha BC: células e corrente", "142 células, 900 A", "", "TCC, Tabela 1 (Silva 2024)"),
        ("Tensão de Faraday (base PCS)", 1.48, "V", "Silva 2024, p. 58"),
        ("Consumo medido da planta", 63.04, "kWh/kg", "Silva 2024, p. 65"),
        ("Auxiliares (BoP)", 10.65, "%", "Silva 2024, p. 65"),
        ("Retificador", 94.61, "%", "TCC, Tabela 1"),
        ("Usina solar", "5.568 módulos × 535 Wp (2,98 MWp)", "", "TCC, Tabela 1 (Silva 2024)"),
        ("Desempenho do sistema solar", 85, "%", "premissa (config antigo)"),
        ("Desgaste em operação", K.TAXA_OPERACAO_V_H * 1e6, "µV/h", "Tegani et al., 2026 (taxa usada pelo controlador)"),
        ("Desgaste por partida", K.DESG_PARTIDA_V * 1e6, "µV", "Tegani et al., 2026"),
        ("Desgaste parado", K.DESG_PARADA_V_H * 1e6, "µV/h", "Tegani et al., 2026"),
        ("Fim de vida (aumento de tensão)", 10, "%", "DOE / TCC, seção 7.4"),
        ("Custo de troca da pilha", round(K.CUSTO_TROCA_R), "R$", "15% do capital (DOE), capital é estimativa"),
        ("Preço do hidrogênio", K.PRECO_H2_R_KG, "R$/kg", "ESTIMATIVA (faixa R$ 20 a 40)"),
        ("Horizonte da previsão", K.HORIZONTE_PREVISAO_H, "horas", "ESTIMATIVA"),
        ("Histerese da decisão", K.HISTERESE_R, "R$", "ESTIMATIVA"),
        ("Watchdog do CLP", 60, "s", "projeto (CLP de demonstração)"),
        ("Tarifa fora da ponta (cenário B)", round(K.TARIFA_FORA_PONTA_R_MWH, 1), "R$/MWh", "ANEEL REH 3.442/2025, com ESS/EER/CCEE estimados e tributos 1,41"),
        ("Tarifa na ponta (cenário B)", round(K.TARIFA_PONTA_R_MWH, 1), "R$/MWh", "ANEEL REH 3.442/2025"),
        ("Demanda contratada", 1250, "kW", "premissa (potência nominal)"),
        ("Custo fixo de demanda (cenário B)", round(K.CUSTO_DEMANDA_ANUAL_R), "R$/ano", "ANEEL, Verde, 28,73 R$/kW·mês"),
    ]
    return [{"nome": n, "valor": v, "unidade": u, "fonte": f} for n, v, u, f in lista]


def impressoes_digitais():
    """Código SHA-256 dos arquivos de entrada. Quem conferir pode recalcular e ver que são os mesmos."""
    arquivos = [
        "dados_demo/dia_A_2025-04-28.csv", "dados_demo/previsao_A_2025-04-28.csv",
        "dados_demo/ano_2025_sol.csv", "dados_demo/cenario_B_2025_cumaru.csv",
    ]
    saida = []
    for a in arquivos:
        caminho = RAIZ / a
        if caminho.exists():
            saida.append({"arquivo": a, "sha256": hashlib.sha256(caminho.read_bytes()).hexdigest(),
                          "bytes": caminho.stat().st_size})
    return saida


def captura_esp32():
    """Saída do último teste no Wokwi (texto copiado do monitor serial, guardado como registro)."""
    linhas = [
        "Wi-Fi conectado. IP do ESP32: 10.10.0.2",
        "Pergunta 1: GET /oi -> Codigo HTTP: 200",
        "Pergunta 2: POST /decisao -> Codigo HTTP: 200",
        '{"acao":"operar","carga":0.7,"carga_bc":0.0,"clp_aceito":true}',
        "Fim do teste.",
    ]
    return chr(10).join(linhas)


def gerar(falha=False):
    dia = PL.ler_dia(RAIZ / "dados_demo" / "dia_A_2025-04-28.csv")
    with open(RAIZ / "dados_demo" / "previsao_A_2025-04-28.csv", encoding="utf-8", newline="") as f:
        previsao_w = [float(r["irradiacao_prevista_dia_anterior_w_m2"]) for r in csv.DictReader(f, delimiter=";")]
    previsao_kw = [PL.potencia_solar_kw(w) for w in previsao_w]

    canal = Canal()
    horas = []
    cargas_hora = {}
    for i, h in enumerate(dia):
        sol = PL.potencia_solar_kw(h.irradiacao_w_m2)
        futuro = previsao_kw[i + 1: i + 1 + K.HORIZONTE_PREVISAO_H]
        canal.enviar(h.hora, "planta", "CLP", "sol", {"potencia_disponivel_kw": round(sol, 1)})

        if falha and h.hora in (12, 13):
            canal.enviar(h.hora, "API", "CLP", "falha", {"motivo": "API fora do ar (falha injetada)"})
            cargas = {"A": 0.0, "BC": 0.0}
            acao, aceito, situacao = "sem decisão", False, 2
            canal.enviar(h.hora, "CLP", "planta", "modo padrão", {"cargas": cargas, "motivo": "watchdog"})
            valor = "API fora do ar: CLP em modo padrão"
        else:
            dec = M.decidir_por_http(h.hora, sol, 0, futuro)
            cargas = {"A": dec["clp_carga_aplicada"], "BC": dec["clp_carga_aplicada_bc"]}
            acao, aceito, situacao = dec["acao"], dec["clp_aceito"], dec["clp_situacao"]
            canal.enviar(h.hora, "API", "CLP", "pedido",
                         {"pedido_A": dec["carga"], "pedido_BC": dec["carga_bc"], "previsao_horas": len(futuro)})
            canal.enviar(h.hora, "CLP", "API", "resposta",
                         {"aceito": aceito, "situacao": situacao, "aplicado_A": cargas["A"], "aplicado_BC": cargas["BC"]})
            canal.enviar(h.hora, "CLP", "planta", "carga aplicada", {"A": cargas["A"], "BC": cargas["BC"]})
            valor = dec.get("motivo", "")
        leitura = PL.passo(h, cargas)
        publicado = MD.publicar(sol, cargas, leitura)
        canal.enviar(h.hora, "planta", "CLP", "medições", {"publicado_no_clp": publicado, "sol_kw": round(sol, 1)})
        canal.enviar(h.hora, "planta", "painel", "resultado",
                     {"consumo_kw": leitura.potencia_consumida_kw, "h2_kg_h": leitura.h2_kg_h})
        cargas_hora[h.hora] = cargas
        horas.append({
            "hora": h.hora,
            "sol_kw": round(sol, 1),
            "previsao_proximas_kw": [round(x, 1) for x in futuro],
            "acao": acao,
            "carga_A": round(cargas["A"], 3),
            "carga_BC": round(cargas["BC"], 3),
            "aceito": aceito,
            "situacao": situacao,
            "consumo_kw": leitura.potencia_consumida_kw,
            "h2_kg_h": leitura.h2_kg_h,
            "motivo": valor,
            "pld_r_mwh": h.pld_r_mwh,
            "irradiacao_w_m2": h.irradiacao_w_m2,
            "nuvens_pct": h.nuvens_pct,
        })

    resumo = {
        "h2_total_kg": round(sum(x["h2_kg_h"] for x in horas), 1),
        "horas_operando": sum(1 for x in horas if x["carga_A"] > 0 or x["carga_BC"] > 0),
        "clp_recusas": sum(1 for x in horas if not x["aceito"]),
        "sol_total_kwh": round(sum(x["sol_kw"] for x in horas), 0),
        "consumo_total_kwh": round(sum(x["consumo_kw"] for x in horas), 0),
    }
    dados = {
        "dia": "2025-04-28",
        "cenario": "A (usina solar dedicada, Pecém)",
        "falha_injetada": falha,
        "horas": horas,
        "mensagens": canal.mensagens,
        "codigo_final": canal.anterior,
        "parametros": parametros(),
        "arquivos_de_entrada": impressoes_digitais(),
        "captura_esp32": captura_esp32(),
        "resumo": resumo,
        "gerado_em": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    SAIDA.mkdir(parents=True, exist_ok=True)
    nome = "dia_A_falha.json" if falha else "dia_A.json"
    (SAIDA / nome).write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    return SAIDA / nome, resumo


if __name__ == "__main__":
    caminho, resumo = gerar(falha=(len(sys.argv) > 1 and sys.argv[1] == "falha"))
    print("gravado:", caminho)
    print(resumo)
