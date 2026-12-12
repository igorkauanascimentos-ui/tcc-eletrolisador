"""O controlador com o erro da previsão aprendido dia a dia (cenário A, ano de 2025).

Cada dia: o controlador usa a previsão corrigida pelo fator k aprendido até ali.
Depois do dia, o estimador aprende com as 24 horas que já aconteceram (sol previsto × sol real).
Nada do dia de amanhã entra antes da hora. Compara com o controlador sem aprendizado.
"""
from planta_virtual import planta as PL

from estimacao.previsao import ErroPrevisao

from . import anual as AN
from . import comparar as CM
from . import contexto as X
from . import decisao as D



def rodar_a():
    linhas = AN._ler_ou_baixar_sol()
    dias = AN._por_dia(linhas, "data_hora")
    erro = ErroPrevisao()
    margem_com = 0.0
    margem_sem = 0.0
    k_historico = []
    for d in sorted(dias):
        horas = dias[d]
        if len(horas) != 24:
            continue
        reais = [X.ctx_a(PL.potencia_solar_kw(float(x["real_w_m2"]))) for x in horas]
        previs = [PL.potencia_solar_kw(float(x["previsao_w_m2"])) for x in horas]
        previs_corr = [X.ctx_a(erro.corrigir(p)) for p in previs]
        previs_sem = [X.ctx_a(p) for p in previs]

        for nome, futuros_lista in (("com", previs_corr), ("sem", previs_sem)):
            estado = D.Estado()
            cargas = []
            for i, c in enumerate(reais):
                d_ = D.decidir(estado, c, futuros_lista[i + 1: i + 1 + 12])
                cargas.append(d_["cargas"])
            r = CM.avaliar(reais, cargas)
            if nome == "com":
                margem_com += r["margem_r"]
            else:
                margem_sem += r["margem_r"]

        for p, x in zip(previs, horas):
            erro.atualizar(p, PL.potencia_solar_kw(float(x["real_w_m2"])))
        k_historico.append(erro.k)
    return {"margem_com_aprendizado": margem_com, "margem_sem_aprendizado": margem_sem,
            "k_final": erro.k, "k_inicial_meio_ano": k_historico[len(k_historico) // 2]}


if __name__ == "__main__":
    r = rodar_a()
    print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()})
