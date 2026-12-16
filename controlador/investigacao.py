"""Investigação de perda oculta: hipóteses a partir dos sensores (presentes e ausentes), testadas nos dados.

Regras (só sobe de nível com dado que sustenta):
- confirmada pelos dados: o padrão aparece com horas suficientes (K.MIN_HORAS_CONFIRMAR);
- plausível: há perda, mas os dados não bastam (ou não há referência para confirmar);
- descartada: o dado não mostra o padrão ou não há perda acima de K.LIMITE_PERDA_FRAC.
Não altera setpoint nem decisão: só lê o registro e devolve o alerta e o log.
"""
from controlador import premissas as K
from controlador import perfil as PF
from controlador.fontes_adaptacao import FONTES, DATA_ACESSO

CRUZAMENTO = "cruzamento de H2 pela membrana (mais forte em baixa carga)"
DEGRADACAO = "degradação da membrana (perda crescente ao longo do tempo)"
MEDIDOR_H2 = "medidor de vazão de H2 com erro (sem referência de calibração)"
SEM_O2 = "sem medidor de O2: balanço de massa O2/H2 não fecha (causa escondida pelo sensor ausente)"
PLAUSIVEIS = ("confirmada", "plausível")


def _fracao(itens):
    t = sum(r["teorica_kg"] for r in itens)
    p = sum(r["perda_kg"] for r in itens)
    return (p / t) if t > 0 else None


def investigar(registros: list[dict], perfil: dict) -> dict:
    passos = []
    validos = [r for r in registros if r.get("perda_kg") is not None and r.get("teorica_kg", 0) > 0]
    ausentes = PF.nao_instalados(perfil)
    passos.append({"passo": 1, "texto": "Sensores ausentes no perfil: " + (", ".join(ausentes) or "nenhum") + "."})

    perda_t = sum(r["perda_kg"] for r in validos)
    teor_t = sum(r["teorica_kg"] for r in validos)
    fr = _fracao(validos)
    perda = {"horas_medidas": len(validos), "teorica_kg": round(teor_t, 3), "perda_kg": round(perda_t, 3),
             "fracao": None if fr is None else round(fr, 4),
             "perda_r": round(perda_t * K.PRECO_H2_R_KG, 2),
             "perda_r_mes": round(perda_t * K.PRECO_H2_R_KG * K.DIAS_MES, 2),
             "perda_kg_mes": round(perda_t * K.DIAS_MES, 2),
             "premissa_mes": "estimativa: as horas medidas tratadas como um dia típico"}
    passos.append({"passo": 2, "texto": (f"Perda medida em {len(validos)} h: {perda_t:.2f} kg de H2"
                   + (f" ({fr * 100:.2f} % da teórica)." if fr is not None else ". Sem horas com produção teórica."))})

    if fr is None:
        passos.append({"passo": 3, "texto": "Dados insuficientes: nenhuma hora com produção medida. Nada a investigar."})
        return {"perda": perda, "passos": passos, "hipoteses": [], "alertas": [], "ausentes": ausentes}

    relevante = fr >= K.LIMITE_PERDA_FRAC
    hip = []

    def add(nome, status, evid, fontes, confirmaria, medida):
        hip.append({"nome": nome, "status": status, "evidencia": evid, "fontes": fontes,
                    "confirmaria": confirmaria, "medida": medida, "custo": "a levantar (sem fonte)"})

    if not relevante:
        txt = f"perda de {fr * 100:.2f} % abaixo do limite de {K.LIMITE_PERDA_FRAC * 100:.0f} %"
        for nome, fontes in [(CRUZAMENTO, ["rwth"]), (DEGRADACAO, ["aau", "arxiv"]), (MEDIDOR_H2, ["ees2025"])]:
            add(nome, "descartada", txt, fontes, "", "")
        if "vazao_o2" in ausentes:
            add(SEM_O2, "descartada", txt, ["fau"], "", "")
        passos.append({"passo": 3, "texto": f"Perda abaixo do limite: nenhuma hipótese sobe de nível ({txt})."})
        return {"perda": perda, "passos": passos, "hipoteses": hip, "alertas": [], "ausentes": ausentes}

    # 1. cruzamento: perda relativa maior em baixa carga
    baixa = [r for r in validos if r["carga_media"] < K.CARGA_BAIXA_PERDA]
    alta = [r for r in validos if r["carga_media"] >= K.CARGA_BAIXA_PERDA]
    fb, fa = _fracao(baixa), _fracao(alta)
    if fb is None:
        st, ev = "plausível", "sem horas em baixa carga para testar"
    elif fb > K.LIMITE_PERDA_FRAC and (fa is None or fb > 2 * fa) and len(baixa) >= K.MIN_HORAS_CONFIRMAR:
        st, ev = "confirmada", f"perda de {fb * 100:.2f} % em {len(baixa)} h de baixa carga, contra {'' if fa is None else f'{fa * 100:.2f} % em carga alta'}"
    elif fb > K.LIMITE_PERDA_FRAC:
        st, ev = "plausível", f"perda de {fb * 100:.2f} % em baixa carga, poucas horas para confirmar ({len(baixa)} h)"
    else:
        st, ev = "descartada", f"perda em baixa carga de {0 if fb is None else fb * 100:.2f} %"
    add(CRUZAMENTO, st, ev, ["rwth", "ees2025"],
        "perda relativa maior em carga baixa, com horas suficientes (medido pelo balanço por hora)",
        "balanço de H2 por hora na saída das pilhas; medidor de vazão com faixa para baixa carga")

    # 2. degradação: tendência ao longo do tempo
    if len(validos) < K.HORAS_TENDENCIA:
        st, ev = ("plausível", f"só {len(validos)} h medidas; tendência precisa de {K.HORAS_TENDENCIA} h") if relevante else ("descartada", "")
    else:
        meio = len(validos) // 2
        f1, f2 = _fracao(validos[:meio]), _fracao(validos[meio:])
        if f2 - f1 > K.LIMITE_PERDA_FRAC / 2 and len(validos) >= K.HORAS_TENDENCIA:
            st, ev = "confirmada", f"perda sobe de {f1 * 100:.2f} % para {f2 * 100:.2f} % ao longo do período"
        elif f2 > f1:
            st, ev = "plausível", f"perda sobe de {f1 * 100:.2f} % para {f2 * 100:.2f} %, abaixo do critério de tendência"
        else:
            st, ev = "descartada", f"perda não sobe ({f1 * 100:.2f} % e {f2 * 100:.2f} %)"
    add(DEGRADACAO, st, ev, ["aau", "arxiv"],
        "perda que cresce com as horas de operação, em vários dias de medição",
        "registro diário de vazão e corrente; ensaio de curva de polarização para ver o cruzamento")

    # 3. medidor de vazão: sem referência de calibração, nunca passa de plausível
    add(MEDIDOR_H2, "plausível", f"perda de {fr * 100:.2f} % sem padrão de referência de calibração; não pode ser confirmada",
        ["ees2025"], "comparação com medidor de referência calibrado na mesma vazão",
        "medidor de referência (padrão) na linha de H2; ponto de instalação a definir")

    # 4. sensor ausente que pode esconder a causa
    if "vazao_o2" in ausentes:
        add(SEM_O2, "plausível", f"perda de {fr * 100:.2f} % e nenhum medidor de O2 para fechar o balanço",
            ["fau"], "balanço de massa O2/H2 com vazão de O2 medida, fechando a perda",
            "medidor de vazão de O2 na saída do anodo; ponto de instalação a definir")

    passos.append({"passo": 3, "texto": "Hipóteses testadas: " + "; ".join(f"{h['nome']} = {h['status']}" for h in hip) + "."})
    alertas = [h for h in hip if h["status"] in PLAUSIVEIS]
    for h in alertas:
        h["fontes_detalhe"] = [{"titulo": FONTES[f]["titulo"], "url": FONTES[f]["url"], "ano": FONTES[f]["ano"],
                                "acesso": DATA_ACESSO} for f in h["fontes"]]
    passos.append({"passo": 4, "texto": f"Alertas gerados: {len(alertas)}. Recomendação só para o responsável; nada é alterado."})
    return {"perda": perda, "passos": passos, "hipoteses": hip, "alertas": alertas, "ausentes": ausentes}
