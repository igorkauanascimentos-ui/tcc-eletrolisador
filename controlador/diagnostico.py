"""Diagnóstico com aprendizado pelas saídas: identifica problemas e recomenda o tipo de decisão.

Só recomenda: não altera setpoint nem envia nada ao CLP (limite do módulo de adaptação).
Tipos de decisão: parar, pedir_manutencao, verificar_sensor, reduzir, monitorar, manter.
Aprendizado: fator de produção = vazão medida / produção teórica (Faraday), média móvel exponencial
das horas com produção. Um fator abaixo de 1 menos o limite de perda indica produção abaixo do esperado.
"""
from controlador import premissas as K

TIPOS = ("parar", "pedir_manutencao", "verificar_sensor", "reduzir", "monitorar", "manter")   # por gravidade


def fator_producao(registros: list[dict]) -> float | None:
    """Média móvel exponencial de medido / teórico, em ordem de tempo. None sem horas com produção."""
    fator = None
    for r in registros:
        t, m = r.get("teorica_kg"), r.get("medido_kg")
        if not t or m is None or t <= 0:
            continue
        x = m / t
        fator = x if fator is None else (1 - K.ALFA_PRODUCAO) * fator + K.ALFA_PRODUCAO * x
    return fator


def diagnosticar(registros: list[dict], saude: dict | None) -> dict:
    """registros: trilha em ordem de tempo (mais antigo primeiro). saude: fração de vida por pilha."""
    rec = []
    ultimo = registros[-1] if registros else None
    recusas = sum(1 for r in registros[-24:] if str(r.get("resultado", "")).startswith("CLP recusou"))
    if recusas >= K.RECUSAS_PARAR:
        rec.append({"tipo": "parar", "problema": f"CLP recusou {recusas} pedidos nas últimas 24 h",
                    "motivo": "pedidos repetidos recusados: parar e verificar o CLP antes de religar"})
    fv = [s.get("fracao_vida_usada") for s in (saude or {}).values() if s and s.get("fracao_vida_usada") is not None]
    if fv and max(fv) >= K.FRACAO_VIDA_MANUTENCAO:
        rec.append({"tipo": "pedir_manutencao", "problema": f"vida usada de {max(fv) * 100:.1f} %",
                    "motivo": "desgaste perto do limite: programar manutenção ou troca"})
    elif fv and max(fv) >= K.FRACAO_VIDA_REDUZIR:
        rec.append({"tipo": "reduzir", "problema": f"vida usada de {max(fv) * 100:.1f} %",
                    "motivo": "desgaste em metade da vida: reduzir carga para retardar o desgaste"})
    if ultimo and ultimo.get("hipotese") == "FALHA_SENSOR":
        rec.append({"tipo": "verificar_sensor", "problema": "sensor com falha na última hora",
                    "motivo": "conferir o sensor antes de confiar nas leituras"})
    f = fator_producao(registros)
    if f is not None and f < 1 - K.LIMITE_PERDA_FRAC:
        rec.append({"tipo": "verificar_sensor", "problema": f"produção medida em {f * 100:.1f} % da teórica",
                    "motivo": "produção abaixo do esperado: conferir o medidor de vazão ou a corrente"})
    sol_baixo = len(registros) >= K.HORAS_SOL_BAIXO and all(
        (r.get("sol_kw") is not None and r["sol_kw"] < K.SOL_BAIXO_KW and not r.get("carga_media"))
        for r in registros[-K.HORAS_SOL_BAIXO:])
    if sol_baixo:
        rec.append({"tipo": "monitorar", "problema": f"sol baixo por {K.HORAS_SOL_BAIXO} h seguidas",
                    "motivo": "pilhas paradas com pouco sol: acompanhar sem agir"})
    if not rec:
        rec.append({"tipo": "manter", "problema": "nenhum problema identificado",
                    "motivo": "continuar a estratégia atual"})
    rec.sort(key=lambda r: TIPOS.index(r["tipo"]))
    return {"tipo_principal": rec[0]["tipo"], "recomendacoes": rec, "fator_producao": None if f is None else round(f, 4),
            "so_recomenda": True}


def teto_de_carga(diag: dict) -> float | None:
    """Teto de carga imposto pelo diagnóstico. None = sem mudança. Só "parar" corta (zera a carga).

    Decisão de 15/12 (Igor): "reduzir" virou alerta. Com desgaste 3x, cortar pela metade custou R$ 151 mil de
    margem, porque o fator de carga é 1,0 de 50% a 100%: reduzir não poupa desgaste por hora, só perde produção.
    Verificar sensor e pedir manutenção também só sinalizam."""
    tipo = diag.get("tipo_principal")
    if tipo == "parar":
        return 0.0
    return None
