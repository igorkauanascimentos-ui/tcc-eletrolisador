"""Item 3 de hoje: conversor (retificador) e tanque como programas próprios, com testes."""
from armazenamento.tanque import CAPACIDADE_KG, Tanque
from conversor.retificador import EFICIENCIA, saida_dc


def test_retificador_entrega_a_eficiencia_do_tcc():
    entrada, dc, perdas, ef = saida_dc(1000.0)
    assert ef == round(EFICIENCIA * 100) == 95   # 94,61 % arredondado
    assert dc == round(1000 * EFICIENCIA)
    assert entrada == dc + perdas


def test_retificador_sem_entrada_nao_tem_saida():
    assert saida_dc(0.0) == (0, 0, 0, 95)


def test_tanque_soma_cada_hora_de_producao():
    t = Tanque()
    t.receber(1000)     # 10 kg/h
    t.receber(1500)     # 15 kg/h
    assert round(t.nivel_kg, 1) == 25.0


def test_tanque_repetido_nao_soma_de_novo():
    t = Tanque()
    t.receber(1000)
    t.receber(1000)
    assert round(t.nivel_kg, 1) == 10.0


def test_tanque_satura_na_capacidade():
    t = Tanque()
    t.nivel_kg = CAPACIDADE_KG - 1
    t.receber(5000)
    assert t.nivel_kg == CAPACIDADE_KG
    assert t.registradores()[3] == 1
