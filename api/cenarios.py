"""Cenários da banca: linha do tempo e resumo lidos dos CSV de dados_demo/.

Nenhum número é digitado aqui: tudo sai das rodadas da malha (base de 150 µV).
"""
import csv
from pathlib import Path

_DADOS = Path(__file__).resolve().parent.parent / "dados_demo"

_ARQUIVOS = {
    "nuvem": "malha_A_nuvem.csv",
    "falha_sensor": "malha_A_falha_sensor.csv",
    "falha_clp": "malha_A_falha_clp.csv",
    "corte_preco_alto": "malha_B_eventos.csv",
}
_MOTIVO_SOMBRA = "a malha é horária; a sombra de minutos depende de simulação de 1 minuto, pendente"
_SEM_DECISAO_REAL = ("esperar", "operar com carga zero", "sem decisão (API ou CLP fora)")

_NOMES = ["nuvem", "sombra_passageira", "falha_sensor", "falha_clp", "corte_preco_alto"]


def listar_cenarios() -> list[str]:
    return list(_NOMES)


def _ler(arquivo: str) -> list[dict]:
    with open(_DADOS / arquivo, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def _linha(l: dict) -> dict:
    if "corte_kw" in l:
        dado = f"corte_kw={l['corte_kw']}; pld_r_mwh={l['pld_r_mwh']}"
    else:
        dado = f"sol_kw={l['sol_kw']}"
    return {
        "hora": int(l["hora"]),
        "fonte": "malha",
        "dado": dado,
        "hipotese": "n/d",
        "decisao": f"{l['decisao']} (carga A={l['carga_A_aplicada']}; carga BC={l['carga_BC_aplicada']})",
        "resultado": f"h2_kg_h={l['h2_kg_h']}; clp_aceito={l['clp_aceito']}",
    }


def carregar_cenario(nome: str) -> dict | None:
    if nome not in _NOMES:
        return None
    if nome == "sombra_passageira":
        return {"nome": nome, "disponivel": False, "motivo": _MOTIVO_SOMBRA,
                "linha_do_tempo": [], "resultado": {}}
    linhas = _ler(_ARQUIVOS[nome])
    return {
        "nome": nome, "disponivel": True, "motivo": None,
        "linha_do_tempo": [_linha(l) for l in linhas],
        "resultado": {
            "h2_total_kg": sum(float(l["h2_kg_h"]) for l in linhas),
            "horas_com_decisao": sum(1 for l in linhas if l["decisao"] not in _SEM_DECISAO_REAL),
            "horas_clp_recusado": sum(1 for l in linhas if l["clp_aceito"].strip().lower() != "true"),
        },
    }
