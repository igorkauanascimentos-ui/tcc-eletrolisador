"""Malha fechada do cenário A, um dia por vez.

Para cada hora:
  1. a planta calcula a energia que o sol dá naquela hora;
  2. a API decide a carga com essa energia e envia o pedido ao CLP (Modbus);
  3. o CLP aplica (ou recusa) e a planta recebe a carga aplicada;
  4. a planta calcula o consumo e o hidrogênio dessa carga.

Quem decide é a API. A planta só mostra o que acontece com o que foi aplicado.

Depois de cada hora, a malha também lê o retificador (porta 5300) e o tanque (porta 5400) e grava
o que eles mostram na mesma linha. Hoje eles não entram na decisão (ver docs/limitacoes.md).
"""
import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path

from pymodbus.client import ModbusTcpClient

from planta_virtual import medicoes as MD
from planta_virtual import planta as PL

RAIZ = Path(__file__).resolve().parent.parent
URL_API = "http://127.0.0.1:8000/decisao"
PORTA_RETIFICADOR = 5300
PORTA_TANQUE = 5400
ESPERA_PROPAGACAO_S = 1.2     # os programas atualizam a cada 0,5 s; esperamos duas atualizações


def ler_retificador_e_tanque() -> dict:
    """Lê os quatro registradores de cada programa. Valor None se o programa não estiver no ar."""
    saida = {"retificador_entrada_kw": None, "retificador_dc_kw": None, "retificador_perdas_kw": None,
             "tanque_kg": None, "tanque_nivel_pct": None, "tanque_producao_kg_h": None, "tanque_cheio": None}
    for porta, nomes in ((PORTA_RETIFICADOR, ["retificador_entrada_kw", "retificador_dc_kw",
                                              "retificador_perdas_kw"]),
                         (PORTA_TANQUE, ["tanque_kg", "tanque_nivel_pct", "tanque_producao_kg_h",
                                         "tanque_cheio"])):
        c = ModbusTcpClient("127.0.0.1", port=porta)
        if not c.connect():
            continue
        try:
            r = c.read_input_registers(0, 4)
            if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
                continue
            valores = list(r.registers)
            if porta == PORTA_RETIFICADOR:
                saida[nomes[0]], saida[nomes[1]], saida[nomes[2]] = valores[0], valores[1], valores[2]
            else:
                saida[nomes[0]], saida[nomes[1]] = valores[0], valores[1]
                saida[nomes[2]] = valores[2] / 100.0
                saida[nomes[3]] = valores[3]
        finally:
            c.close()
    return saida


def decidir_por_http(hora: int, potencia_kw: float, preco: float, previsao_kw=()) -> dict:
    """Cenário A: o sol medido e a previsão do sol."""
    corpo = json.dumps({"hora": hora, "cenario": "A", "potencia_disponivel_kw": potencia_kw,
                        "previsao_kw": list(previsao_kw), "preco_rs_mwh": preco}).encode()
    return _enviar(corpo)


def decidir_b_por_http(hora: int, corte_kw: float, pld: float, previsao_corte_kw=()) -> dict:
    """Cenário B: o corte do ONS (grátis), o PLD da hora e o corte previsto para as próximas horas."""
    corpo = json.dumps({"hora": hora, "cenario": "B", "corte_kw": corte_kw,
                        "previsao_corte_kw": list(previsao_corte_kw), "preco_rs_mwh": pld}).encode()
    return _enviar(corpo)


def _enviar(corpo: bytes) -> dict:
    pedido = urllib.request.Request(URL_API, data=corpo, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(pedido, timeout=20) as resposta:
        return json.loads(resposta.read())


def _aplicar_falhas(hora: int, falhas: list, ativas: set) -> None:
    """Derruba e religa programas nas horas marcadas.

    falhas: lista de {"tipo": "sensor" | "clp", "nome": "corrente_A" (só para sensor), "ini": h, "fim": h}.
    Derruba na hora 'ini' e religa na hora 'fim' (a hora 'fim' já roda com o programa de volta).
    """
    from malha import subir_tudo as ST   # gerenciador de processos (pasta malha/)
    for i, f in enumerate(falhas):
        alvo = f"sensor_{f['nome']}" if f["tipo"] == "sensor" else "clp"
        if hora == f["ini"] and i not in ativas:
            ST.derrubar(alvo)
            ativas.add(i)
            if f["tipo"] == "sensor":
                _esperar_bit_sensor(f["nome"], ligado=True)
        elif hora == f["fim"] and i in ativas:
            ST.reerguer(alvo)
            ativas.discard(i)
            if f["tipo"] == "sensor":
                _esperar_bit_sensor(f["nome"], ligado=False)


NOMES_SENSORES_CLP = ["potencia_solar", "corrente_A", "corrente_BC", "vazao_h2", "temperatura_ar",
                      "umidade_ar", "temperatura_pilha", "pressao", "condutividade", "pureza_h2_o2"]


def _esperar_bit_sensor(nome: str, ligado: bool, limite_s: float = 8.0) -> None:
    """Espera o CLP marcar (ou desmarcar) a falha do sensor no registrador de estado (IR14).

    O CLP só percebe a falha na sua varredura (cerca de 0,5 s por sensor), então esperar um tempo fixo
    não basta. Se o CLP não marcar dentro do limite, a malha segue e registra isso.
    """
    bit = 1 << NOMES_SENSORES_CLP.index(nome)
    fim = time.time() + limite_s
    while time.time() < fim:
        c = ModbusTcpClient("127.0.0.1", port=5020)
        if c.connect():
            try:
                r = c.read_input_registers(14, 1)
                if not getattr(r, "isError", lambda: False)() and hasattr(r, "registers"):
                    if bool(r.registers[0] & bit) == ligado:
                        return
            finally:
                c.close()
        time.sleep(0.3)
    print(f"  aviso: o CLP não marcou a falha de {nome} em {limite_s:.0f} s")


def _decidir_seguro(decidir, *args) -> dict:
    """Se a API não responder (CLP fora), a hora fica sem decisão: nenhuma carga é enviada e a API
    registra a hora como parada (ver /hora_sem_decisao)."""
    try:
        return decidir(*args)
    except urllib.error.URLError:
        try:
            req = urllib.request.Request("http://127.0.0.1:8000/hora_sem_decisao", data=b"", method="POST")
            urllib.request.urlopen(req, timeout=20).read()
        except urllib.error.URLError:
            pass
        return {"acao": "sem decisão (API ou CLP fora)", "clp_carga_aplicada": 0.0,
                "clp_carga_aplicada_bc": 0.0, "clp_aceito": False}


def rodar(dia, decidir, previsao_kw=None, eventos=None, falhas=None) -> list[dict]:
    """Cenário A, uma hora por vez. previsao_kw: kW previstos para cada hora (a API olha as próximas 12).

    eventos: {hora: fator}. Multiplica o sol REAL daquela hora (a previsão não muda). Ex.: nuvem passando
    é {11: 0.3, 12: 0.3}. A decisão recebe o sol real, como um sensor mediria.
    """
    eventos = eventos or {}
    ativas = set()
    linhas = []
    for i, h in enumerate(dia):
        _aplicar_falhas(h.hora, falhas or [], ativas)
        sol_kw = PL.potencia_solar_kw(h.irradiacao_w_m2) * eventos.get(h.hora, 1.0)
        futuro = previsao_kw[i + 1: i + 13] if previsao_kw else []
        dec = _decidir_seguro(decidir, h.hora, sol_kw, h.pld_r_mwh, futuro)
        cargas = {"A": dec["clp_carga_aplicada"], "BC": dec["clp_carga_aplicada_bc"]}
        leitura = PL.passo(h, cargas, disponivel_kw=sol_kw)
        MD.publicar(sol_kw, cargas, leitura)
        time.sleep(ESPERA_PROPAGACAO_S)
        linha = {
            "hora": h.hora,
            "sol_kw": round(sol_kw, 1),
            "decisao": dec["acao"],
            "carga_A_aplicada": cargas["A"],
            "carga_BC_aplicada": cargas["BC"],
            "clp_aceito": dec["clp_aceito"],
            "consumo_kw": leitura.potencia_consumida_kw,
            "h2_kg_h": leitura.h2_kg_h,
        }
        linha.update(ler_retificador_e_tanque())
        linhas.append(linha)
    return linhas


def rodar_b(horas, decidir=decidir_b_por_http, eventos=None, falhas=None) -> list[dict]:
    """Cenário B, uma hora por vez.

    horas: lista de dicts com hora, corte_kw, pld_r_mwh e previsao_corte_kw (lista das próximas horas).
    eventos: {hora: {"corte_kw": x}} ou {"pld_r_mwh": y}: troca o valor REAL daquela hora (a previsão fica).
    Na planta, o corte entra no lugar do sol (HR4); a compra da rede é o consumo que passa do corte.
    """
    from controlador import premissas as K
    eventos = eventos or {}
    ativas = set()
    linhas = []
    for h in horas:
        _aplicar_falhas(h["hora"], falhas or [], ativas)
        ev = eventos.get(h["hora"], {})
        corte = ev.get("corte_kw", h["corte_kw"])
        pld = ev.get("pld_r_mwh", h["pld_r_mwh"])
        dec = _decidir_seguro(decidir, h["hora"], corte, pld, h.get("previsao_corte_kw", []))
        cargas = {"A": dec["clp_carga_aplicada"], "BC": dec["clp_carga_aplicada_bc"]}
        hora_planta = PL.Hora(h["hora"], 0.0, 0.0, 0.0, pld)
        leitura = PL.passo(hora_planta, cargas, disponivel_kw=corte + K.GRID_MAX_KW)
        MD.publicar(corte, cargas, leitura)
        time.sleep(ESPERA_PROPAGACAO_S)
        comprada = max(0.0, leitura.potencia_consumida_kw - corte)
        tarifa = K.TARIFA_PONTA_R_MWH if h["hora"] in K.HORAS_PONTA else K.TARIFA_FORA_PONTA_R_MWH
        linha = {
            "hora": h["hora"],
            "corte_kw": round(corte, 1),
            "pld_r_mwh": pld,
            "decisao": dec["acao"],
            "carga_A_aplicada": cargas["A"],
            "carga_BC_aplicada": cargas["BC"],
            "clp_aceito": dec["clp_aceito"],
            "consumo_kw": leitura.potencia_consumida_kw,
            "comprada_kw": round(comprada, 2),
            "custo_compra_r": round(comprada * (pld + tarifa) / 1000.0, 2),
            "h2_kg_h": leitura.h2_kg_h,
        }
        linha.update(ler_retificador_e_tanque())
        linhas.append(linha)
    return linhas


def salvar_csv(linhas: list[dict], caminho: Path) -> None:
    with open(caminho, "w", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0].keys()), delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas)


if __name__ == "__main__":
    dia = PL.ler_dia(RAIZ / "dados_demo" / "dia_A_2025-04-28.csv")
    with open(RAIZ / "dados_demo" / "previsao_A_2025-04-28.csv", encoding="utf-8", newline="") as f:
        previsao = [PL.potencia_solar_kw(float(r["irradiacao_prevista_dia_anterior_w_m2"]))
                    for r in csv.DictReader(f, delimiter=";")]
    linhas = rodar(dia, decidir_por_http, previsao)
    caminho = RAIZ / "dados_demo" / "malha_completa_A_2025-04-28.csv"
    salvar_csv(linhas, caminho)
    for l in linhas:
        print(f"{l['hora']:02d}h sol={l['sol_kw']:7.1f} kW  {l['decisao']:8s} A={l['carga_A_aplicada']:.2f} "
              f"BC={l['carga_BC_aplicada']:.2f}  aceito={l['clp_aceito']}  consumo={l['consumo_kw']:7.1f} kW  "
              f"H2={l['h2_kg_h']:5.2f} kg/h  | retif. DC={l['retificador_dc_kw']} kW  "
              f"tanque={l['tanque_kg']} kg ({l['tanque_nivel_pct']} %)")
    print("\nsalvo em", caminho)
