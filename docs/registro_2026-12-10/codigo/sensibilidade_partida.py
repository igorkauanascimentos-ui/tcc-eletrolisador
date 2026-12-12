"""Sensibilidade do custo de partida. NÃO altera controlador/premissas.py: troca o valor só nesta execução.

  python sensibilidade_partida.py <microvolts> <cenario A|B>
"""
import sys

sys.path.insert(0, "C:/Users/AdminUser/Desktop/tcc")

import controlador.premissas as K  # noqa: E402
from controlador import anual as AN  # noqa: E402

micro = float(sys.argv[1])
cenario = sys.argv[2]
K.DESG_PARTIDA_V = micro * 1e-6
print(f"partida = {micro} uV -> custo por partida R$ {K.custo_desgaste_r(K.DESG_PARTIDA_V):,.2f}", flush=True)
r = AN.rodar(cenario)
print(f"cenário {cenario}: dias simulados {r['dias']}")
for k, v in r["totais"].items():
    print(f"{k:12s} margem {v['margem_r']:>14,.0f} R$   H2 {v['h2_kg'] / 1000:8.2f} t   "
          f"partidas {v['partidas']:5d}   energia comprada {v['energia_kwh'] / 1000:9.1f} MWh", flush=True)
