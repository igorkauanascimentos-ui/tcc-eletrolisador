"""Firmware (C++) decide os ramos igual ao Python: mesma máscara em todas as janelas do roteiro."""
from simulacao import verificar_ramos as VR


def test_mascara_dos_ramos_igual_ao_python():
    r = VR.executar()
    assert r["janelas"] == 28
    assert r["mascaras_iguais"], r
    assert r["erro_max_pp"] < 0.01  # o limite de dano é 0,10 pico a pico
    assert max(r["mascaras"]) == 9  # o roteiro liga ramos em 10 kHz e 120 Hz
