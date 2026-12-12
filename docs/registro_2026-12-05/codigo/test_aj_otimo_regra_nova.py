"""Item 1 de hoje: o ótimo (régua) respeita a regra nova e nunca perde para o controlador."""
from controlador import anual as AN
from controlador import comparar as CM
from controlador import decisao as D
from controlador import otimo as O
from controlador import contexto as X
from planta_virtual import planta as PL


def test_otimo_nunca_perde_para_o_controlador_nos_primeiros_dias():
    linhas = AN._ler_ou_baixar_sol()
    dias = AN._por_dia(linhas, "data_hora")
    for d in sorted(dias)[:10]:
        horas = dias[d]
        real = [X.ctx_a(PL.potencia_solar_kw(float(x["real_w_m2"]))) for x in horas]
        prev = [X.ctx_a(PL.potencia_solar_kw(float(x["previsao_w_m2"]))) for x in horas]
        e = D.Estado()
        cc = [D.decidir(e, c, prev[i + 1: i + 13])["cargas"] for i, c in enumerate(real)]
        mc = CM.avaliar(real, cc)["margem_r"]
        mo = CM.avaliar(real, O.resolver(real)["cargas"])["margem_r"]
        assert mo >= mc - 1.0, (d, mc, mo)
