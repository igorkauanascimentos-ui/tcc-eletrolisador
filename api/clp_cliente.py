"""Cliente Modbus da API: envia o pedido ao CLP e lê a resposta.

Mapa de registradores: ver clp/servidor.py.
A API escreve o sol (HR2), os pedidos (HR0 e HR1) e o contador (HR3). O CLP responde em IR0 a IR3.
"""
import time

from pymodbus.client import ModbusTcpClient

CLP_HOST = "127.0.0.1"
CLP_PORTA = 5020
TIMEOUT_S = 5.0

_ultimo_contador = 0


class ConexaoClp(Exception):
    pass


def _proximo_contador() -> int:
    """Número novo a cada pedido, mesmo se a API reiniciar (o CLP só processa quando o número muda)."""
    global _ultimo_contador
    _ultimo_contador = max(_ultimo_contador + 1, int(time.time() * 10) % 60000 + 1)
    return _ultimo_contador


def enviar(sol_kw: float, carga_a: float, carga_bc: float = 0.0) -> dict:
    contador = _proximo_contador()
    cliente = ModbusTcpClient(CLP_HOST, port=CLP_PORTA)
    if not cliente.connect():
        raise ConexaoClp(f"sem conexão com o CLP em {CLP_HOST}:{CLP_PORTA}")
    try:
        # registrador de 16 bits: satura em 65535 kW. No cenário B a potência disponível (corte + rede) pode
        # passar disso, mas as pilhas consomem bem menos, então o CLP continua checando corretamente.
        cliente.write_registers(2, [min(max(int(round(sol_kw)), 0), 65535)])
        cliente.write_registers(0, [int(round(carga_a * 1000)), int(round(carga_bc * 1000))])
        cliente.write_registers(3, [contador])
        fim = time.time() + TIMEOUT_S
        while time.time() < fim:
            r = cliente.read_input_registers(0, 4)
            if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
                time.sleep(0.1)     # resposta com erro de Modbus: tenta de novo até o prazo
                continue
            if r.registers[3] == contador:
                situacao = r.registers[2]
                return {
                    "aceito": situacao == 1,
                    "situacao": situacao,
                    "carga_aplicada": {"A": r.registers[0] / 1000.0, "BC": r.registers[1] / 1000.0},
                }
            time.sleep(0.1)
        raise ConexaoClp("o CLP não respondeu a tempo")
    finally:
        cliente.close()


def ler_sol_do_clp():
    """Lê o sol que o CLP recebeu do sensor de potência solar (IR4). Devolve (kW, ok).

    ok é False se o sensor estiver marcado como falho no CLP (bit 0 de IR14) ou se o CLP não responder.
    """
    cliente = ModbusTcpClient(CLP_HOST, port=CLP_PORTA)
    if not cliente.connect():
        raise ConexaoClp(f"sem conexão com o CLP em {CLP_HOST}:{CLP_PORTA}")
    try:
        r = cliente.read_input_registers(4, 11)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            raise ConexaoClp("o CLP não respondeu à leitura dos sensores")
        sol, estado = r.registers[0], r.registers[10]
        return float(sol), not bool(estado & 1)
    finally:
        cliente.close()


# Sensores lidos pelo CLP (IR4..IR13). Ordem = bit de falha em IR14.
NOMES_SENSORES = ["potencia_solar", "corrente_A", "corrente_BC", "vazao_h2", "temperatura_ar", "umidade_ar",
                  "temperatura_pilha", "pressao", "condutividade", "pureza_h2_o2"]
ESCALA = {"temperatura_ar": 10, "umidade_ar": 10, "temperatura_pilha": 10, "condutividade": 100,
          "pureza_h2_o2": 100, "vazao_h2": 100}


def ler_todos_sensores():
    """Lê todos os sensores do CLP. Devolve {nome: valor} e a lista dos sensores com falha."""
    cliente = ModbusTcpClient(CLP_HOST, port=CLP_PORTA)
    if not cliente.connect():
        raise ConexaoClp(f"sem conexão com o CLP em {CLP_HOST}:{CLP_PORTA}")
    try:
        r = cliente.read_input_registers(4, 11)
        if getattr(r, "isError", lambda: False)() or not hasattr(r, "registers"):
            raise ConexaoClp("o CLP não respondeu à leitura dos sensores")
        valores, falhas = {}, []
        estado = r.registers[10]
        for i, nome in enumerate(NOMES_SENSORES):
            if estado & (1 << i):
                falhas.append(nome)
                valores[nome] = None
            else:
                valores[nome] = r.registers[i] / ESCALA.get(nome, 1)
        return valores, falhas
    finally:
        cliente.close()


def enviar_ramos(mascara: int) -> int:
    """Escreve a máscara dos ramos de correção (HR16) e espera o CLP devolver o mesmo valor (IR16)."""
    cliente = ModbusTcpClient(CLP_HOST, port=CLP_PORTA)
    if not cliente.connect():
        raise ConexaoClp(f"sem conexão com o CLP em {CLP_HOST}:{CLP_PORTA}")
    try:
        cliente.write_registers(16, [int(mascara) & 0xFFFF])
        fim = time.time() + TIMEOUT_S
        while time.time() < fim:
            r = cliente.read_input_registers(16, 1)
            if not getattr(r, "isError", lambda: False)() and hasattr(r, "registers") and r.registers[0] == (int(mascara) & 0xFFFF):
                return r.registers[0]
            time.sleep(0.1)
        raise ConexaoClp("o CLP não confirmou os ramos a tempo")
    finally:
        cliente.close()
