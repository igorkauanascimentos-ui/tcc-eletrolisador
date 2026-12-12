"""Sensibilidade do custo de hora parada (2,5 µV/h). NÃO altera controlador/premissas.py.

Troca só K.DESG_PARADA_V_H nesta execução. Com 0, o controlador deixa de cobrar desgaste nas horas paradas.

  python sensibilidade_parada.py <microvolts_por_hora> <cenario A|B>
"""
import sys

sys.path.insert(0, "C:/Users/AdminUser/Desktop/tcc")

import controlador.premissas as K  # noqa: E402
from controlador import anual as AN  # noqa: E402

micro_h = float(sys.argv[1])
cenario = sys.argv[2]
K.DESG_PARADA_V_H = micro_h * 1e-6
print(f"parada = {micro_h} uV/h -> custo por hora parada R$ {K.custo_desgaste_r(K.DESG_PARADA_V_H * 1.0):,.2f} (1 h)", flush=True)
r = AN.rodar(cenario)
print(f"cenário {cenario}: dias simulados {r['dias']}")
for k, v in r["totais"].items():
    print(f"{k:12s} margem {v['margem_r']:>14,.0f} R$   H2 {v['h2_kg'] / 1000:8.2f} t   "
          f"partidas {v['partidas']:5d}   energia comprada {v['energia_kwh'] / 1000:9.1f} MWh", flush=True)
