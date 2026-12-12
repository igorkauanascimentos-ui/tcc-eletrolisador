"""Item 3 do checklist: previsão de troca da pilha, com o custo da troca."""
import math

from controlador import decisao as D
from controlador import premissas as K
from controlador.saude import previsao_troca


def test_sem_desgaste_nao_ha_previsao():
    p = previsao_troca(D.Saude())
    assert p["fracao_vida_usada"] == 0 and p["dias_ate_troca"] is None


def test_fracao_da_vida_e_custo_proporcional_ao_desgaste():
    limite = K.FRACAO_FIM_VIDA * K.V0_CELULA
    h = D.Saude(desgaste_v=limite / 4, horas_total=100)
    p = previsao_troca(h)
    assert abs(p["fracao_vida_usada"] - 0.25) < 1e-6
    assert abs(p["custo_da_troca_consumido_r"] - 0.25 * K.CUSTO_TROCA_R) < 1.0


def test_dias_ate_troca_seguem_o_ritmo_medio():
    limite = K.FRACAO_FIM_VIDA * K.V0_CELULA
    # 1/4 gasto em 100 h → ritmo de (limite/4)/100 por hora → restam 3/4 de 400 h = 300 h = 12,5 dias
    h = D.Saude(desgaste_v=limite / 4, horas_total=100)
    assert abs(previsao_troca(h)["dias_ate_troca"] - 12.5) < 0.1


def test_api_mostra_a_previsao_de_troca():
    from fastapi.testclient import TestClient
    from api import main as APP
    APP._estado.saude = {"A": D.Saude(desgaste_v=1e-4, horas_total=50), "BC": D.Saude()}
    corpo = TestClient(APP.app).get("/saude").json()
    assert "dias_ate_troca" in corpo["A"] and "fracao_vida_usada" in corpo["A"]
    assert corpo["BC"]["dias_ate_troca"] is None
