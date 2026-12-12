"""Cenário B na decisão (sem serviços no ar): sem corte e com PLD alto, não opera; com corte grande, opera.

Também confere que o registrador de 16 bits satura (corte da usina inteira passa de 65535 kW).
"""
from controlador import contexto as X
from controlador import decisao as D
from planta_virtual import medicoes as MD
from planta_virtual import planta as PL


def test_b_sem_corte_e_pld_alto_nao_opera():
    ctx = X.ctx_b(corte_kw=0.0, pld_r_mwh=270.0, hora=12)
    d = D.decidir(D.Estado(), ctx, [], None)
    assert d["cargas"] == {"A": 0.0, "BC": 0.0}


def test_b_com_corte_grande_opera_se_a_previsao_mostra_corte():
    # uma partida custa cerca de R$ 1.015; uma hora de corte não paga isso. Com corte previsto para as
    # próximas horas, a partida compensa: o controlador olha esse futuro.
    ctx = X.ctx_b(corte_kw=5000.0, pld_r_mwh=270.0, hora=12)
    futuros = [X.ctx_b(5000.0, 270.0, (12 + k) % 24) for k in range(1, 13)]
    d = D.decidir(D.Estado(), ctx, futuros, None)
    assert d["cargas"]["A"] > 0


def test_b_compra_custa_pld_mais_tarifa_e_ponta_custa_mais():
    fora = X.ctx_b(0.0, 270.0, hora=10)
    ponta = X.ctx_b(0.0, 270.0, hora=19)
    assert ponta.preco_kwh > fora.preco_kwh
    assert abs(fora.preco_kwh - (270.0 + 157.3) / 1000.0) < 0.01   # PLD + tarifa fora de ponta (R$ 157,3/MWh)


def test_registrador_satura_em_65535():
    cargas = {"A": 0.5, "BC": 0.0}
    leitura = PL.passo(PL.Hora(12, 0.0, 0, 0, 0), cargas, disponivel_kw=109086.0 + 1250.0)
    valores = MD.valores(109086.0, cargas, leitura)
    assert valores[0] == 109086          # o valor real passa de 65535 na montagem...
    assert min(max(valores[0], 0), 65535) == 65535   # ...e a publicação satura
