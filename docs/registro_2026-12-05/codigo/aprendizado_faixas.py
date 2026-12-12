"""Ano de 2025 (cenário A): controlador com a previsão corrigida por faixa de sol, aprendida dia a dia."""
from planta_virtual import planta as PL

from estimacao.previsao_faixas import ErroPorFaixa

from . import anual as AN
from . import comparar as CM
from . import contexto as X
from . import decisao as D


def rodar():
    linhas = AN._ler_ou_baixar_sol()
    dias = AN._por_dia(linhas, "data_hora")
    erro = ErroPorFaixa()
    margem_com = margem_sem = 0.0
    for d in sorted(dias):
        horas = dias[d]
        if len(horas) != 24:
            continue
        reais = [X.ctx_a(PL.potencia_solar_kw(float(x["real_w_m2"]))) for x in horas]
        prev_w = [float(x["previsao_w_m2"]) for x in horas]
        prev_corr = [X.ctx_a(PL.potencia_solar_kw(erro.corrigir(p))) for p in prev_w]
        prev_sem = [X.ctx_a(PL.potencia_solar_kw(p)) for p in prev_w]
        for nome, previs in (("com", prev_corr), ("sem", prev_sem)):
            e = D.Estado()
            cargas = [D.decidir(e, c, previs[i + 1: i + 13])["cargas"] for i, c in enumerate(reais)]
            m = CM.avaliar(reais, cargas)["margem_r"]
            if nome == "com":
                margem_com += m
            else:
                margem_sem += m
        for p, x in zip(prev_w, horas):
            erro.atualizar(p, float(x["real_w_m2"]))
    return {"margem_com_faixas": round(margem_com), "margem_sem_correcao": round(margem_sem),
            "fatores_finais": erro.fatores()}


if __name__ == "__main__":
    print(rodar())
