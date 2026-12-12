from controlador.evidencias import Evidencia, Registro


def test_registro_mantem_ordem_e_limite():
    r = Registro(limite=3)
    for h in range(5):
        r.registrar(Evidencia(hora=h, fonte="CLP", dado="rad", hipotese="normal", decisao="manter", resultado="ok"))
    assert len(r) == 3
    assert [e.hora for e in r.ultimas(3)] == [2, 3, 4]
