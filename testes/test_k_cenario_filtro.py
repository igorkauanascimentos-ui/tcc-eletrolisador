"""Etapa 3: decisão no sol fraco, envelhecimento sem aviso e prejuízo evitado."""
import numpy as np

from simulacao import config as C
from simulacao import cenario_filtro as cf
from simulacao import cenarios as cn
from simulacao import economia as ec
from simulacao import planta
from simulacao.atuadores import Filme


def test_dose_confere_com_o_modelo_de_economia():
    mod = planta.modulo(C.M_MODULOS)
    av = cn.simular_dia(Filme(mod, C.UNIDADES_FILTRO), "sempre_ligado", None, 1, deteccao_ideal=True)
    d_econ = ec.taxa_desgaste(av["f_h"], av["remocao_efetiva_na_exposicao"], 1.0)
    d_novo = cf.dia_com_politica(1.0, "manter")["horas_eq_dia"] / av["horas_operacao_dia"]
    assert abs(d_novo - d_econ) / d_econ < 0.02
    sem = cf.dia_com_politica(0.0, "manter")
    assert abs(sem["horas_eq_dia"] / sem["horas_operacao_dia"] - ec.taxa_desgaste(av["f_h"], 0.0, 1.0)) < 3e-3


def test_espera_perde_hidrogenio_e_ganha_vida_sem_filtro():
    man, esp = cf.dia_com_politica(0.0, "manter"), cf.dia_com_politica(0.0, "espera")
    mini = cf.dia_com_politica(0.0, "minimo")
    assert man["h2_perdido_kg_dia"] == 0 and esp["h2_perdido_kg_dia"] > mini["h2_perdido_kg_dia"] > 0
    assert cf.vida_anos(esp["horas_eq_dia"]) > cf.vida_anos(mini["horas_eq_dia"]) > cf.vida_anos(man["horas_eq_dia"])
    # com filtro novo nada passa do limite: as três políticas dão o mesmo resultado
    a, b = cf.dia_com_politica(1.0, "manter"), cf.dia_com_politica(1.0, "espera")
    assert a["horas_eq_dia"] == b["horas_eq_dia"] and b["h2_perdido_kg_dia"] == 0


def test_hidrogenio_do_dia_confere_com_faraday():
    r = cf.dia_com_politica(1.0, "manter")
    assert 150 < r["h2_kg_dia"] < C.H2_KG_H * 24


def test_politica_do_sol_fraco_muda_com_o_estado_do_filtro():
    linhas = cf.comparar_politicas(c_lista=(1.0, 0.3))
    melhor = {(x["c_rel"]): x["politica"] for x in linhas if x["melhor"]}
    assert melhor[0.3] == "espera"
    assert [x for x in linhas if x["c_rel"] == 1.0 and x["politica"] == "manter"][0]["melhor"]


def test_filtro_que_envelhece_sem_aviso_perde_vida():
    r = cf.comparar_cenarios(t_eol=3.0)
    assert r["ninguem_percebe"]["vida_stack_anos"] < r["modulo_avisa"]["vida_stack_anos"] - 1.0
    assert r["ninguem_percebe"]["prejuizo_ano_vs_modulo_brl"] > 5e4
    assert r["modulo_avisa"]["trocas_filtro"] >= 1 and r["modulo_avisa"]["t_alerta_troca_anos"] is not None
    assert r["saudavel"]["vida_stack_anos"] >= r["modulo_avisa"]["vida_stack_anos"] - 1e-6
    assert r["sem_filtro"]["vida_stack_anos"] < r["modulo_avisa"]["vida_stack_anos"]


def test_alerta_vem_antes_do_ripple_perigoso():
    r = cf.comparar_cenarios(t_eol=3.0)
    assert r["modulo_avisa"]["t_alerta_troca_anos"] < r["ninguem_percebe"]["t_ripple_perigoso_anos"] - 3.0


def test_prejuizo_evitado_tem_faixa_coerente():
    p = cf.prejuizo_evitado()
    lo, hi = p["liquido_ano_brl"]
    assert 0 < lo <= hi < p["economia_capital_ano_brl"]
    assert p["vida_com_filtro_anos"] > p["vida_sem_filtro_anos"]
