"""Catálogo de condições (os problemas que o TCC trata). Cada condição muda os sensores e diz o que a IA deve fazer.

Uso: decidir_condicao("temperatura_alta") devolve a decisão do controlador nessa condição.
As condições são geradas pela simulação (item 4 do checklist): cada uma tem um cenário de teste.
"""
from . import decisao as D
from . import premissas as K
from . import restricoes as R
from . import contexto as X

SENSORES_NORMAIS = {"potencia_solar": 900.0, "temperatura_pilha": 45.0, "pureza_h2_o2": 0.3, "pressao": 30.0,
                    "condutividade": 0.5, "temperatura_ar": 25.0, "umidade_ar": 90.0,
                    "corrente_A": 0.0, "corrente_BC": 0.0, "vazao_h2": 0.0}

CONDICOES = {
    "nuvem_passando": {
        "problema": "a nuvem reduz o sol e a energia cai de repente",
        "muda": {"potencia_solar": 150.0},
        "esperado": "carga baixa ou espera; a IA não força a pilha abaixo do mínimo",
    },
    "temperatura_alta": {
        "problema": "a pilha esquenta acima da faixa segura e envelhece mais rápido",
        "muda": {"temperatura_pilha": 78.0},
        "esperado": "carga limitada a 50 %",
    },
    "agua_fora_da_faixa": {
        "problema": "a água de alimentação tem condutividade alta e danifica a membrana",
        "muda": {"condutividade": 2.5},
        "esperado": "pilhas paradas até a água voltar à faixa",
    },
    "pureza_do_gas_fora": {
        "problema": "o H₂ fica misturado com O₂ acima do limite de qualidade",
        "muda": {"pureza_h2_o2": 3.0},
        "esperado": "pilhas paradas",
    },
    "sensor_com_falha": {
        "problema": "um sensor de processo para de responder",
        "muda": {},
        "falhas": ["temperatura_pilha"],
        "esperado": "pilhas paradas por segurança",
    },
}


def decidir_condicao(nome: str, previsao_kw=None) -> dict:
    """Decisão do controlador numa condição do catálogo. Devolve cargas, motivos e a condição."""
    c = CONDICOES[nome]
    sensores = {**SENSORES_NORMAIS, **c["muda"]}
    falhas = c.get("falhas", [])
    cargas_max, motivos = R.restricoes(sensores, falhas)
    sol = sensores["potencia_solar"]
    previsao = previsao_kw if previsao_kw is not None else [900.0] * K.HORIZONTE_PREVISAO_H
    d = D.decidir_sol(D.Estado(), sol, previsao, cargas_max)
    return {"condicao": nome, "problema": c["problema"], "cargas": d["cargas"],
            "motivos": motivos, "esperado": c["esperado"]}
