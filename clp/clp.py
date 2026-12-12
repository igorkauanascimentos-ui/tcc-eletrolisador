"""CLP (controlador lógico) de demonstração.

Ele fica entre o controlador e a planta. Recebe um pedido de carga, confere os limites
e só então aceita. Pode recusar. Se o controlador ficar mudo por tempo demais (watchdog),
ele coloca a planta no modo padrão (cargas zero), sem depender de ninguém.

Limites do TCC (Quadro 1 e Tabela 1):
- carga entre 0 e 1 (fração da nominal da pilha);
- carga entre 0 e a carga mínima (15%) não é aceita: ou zero, ou pelo menos 15%;
- o pedido não pode passar da energia disponível do sol.
"""
from dataclasses import dataclass, field

from planta_virtual import planta as PL

WATCHDOG_S = 60.0   # sem pedido por este tempo (segundos), o CLP volta ao modo padrão


@dataclass
class Resposta:
    aceito: bool
    carga_aplicada: dict
    motivo: str


@dataclass
class Clp:
    ultimo_pedido_s: float = 0.0
    registro: list = field(default_factory=list)

    def _registrar(self, agora_s, pedido, resposta):
        self.registro.append({"t_s": agora_s, "pedido": pedido,
                              "aceito": resposta.aceito, "carga_aplicada": resposta.carga_aplicada,
                              "motivo": resposta.motivo})

    def receber(self, agora_s: float, pedido: dict, potencia_disponivel_kw: float) -> Resposta:
        self.ultimo_pedido_s = agora_s
        motivo = None
        for nome, carga in pedido.items():
            if carga < 0 or carga > 1:
                motivo = f"pilha {nome}: carga {carga} fora de 0 a 1"
                break
            if 0 < carga < PL.CARGA_MINIMA:
                motivo = f"pilha {nome}: carga {carga:.2f} abaixo do mínimo de {PL.CARGA_MINIMA:.0%}"
                break
        if motivo is None:
            consumo = PL.potencia_eletrica_kw(pedido)
            if consumo > potencia_disponivel_kw + 1e-6:
                motivo = (f"pedido consome {consumo:.0f} kW, acima dos {potencia_disponivel_kw:.0f} kW "
                          "disponíveis do sol")
        if motivo is None:
            resposta = Resposta(True, dict(pedido), "aceito: dentro dos limites")
        else:
            resposta = Resposta(False, {k: 0.0 for k in pedido}, "recusado: " + motivo)
        self._registrar(agora_s, pedido, resposta)
        return resposta

    def verificar_watchdog(self, agora_s: float):
        """Se o controlador ficou mudo por tempo demais, o CLP zera as cargas (modo padrão)."""
        if agora_s - self.ultimo_pedido_s > WATCHDOG_S:
            resposta = Resposta(False, {"A": 0.0, "BC": 0.0},
                                f"watchdog: sem pedido há mais de {WATCHDOG_S:.0f} s, modo padrão")
            self._registrar(agora_s, None, resposta)
            return resposta
        return None
