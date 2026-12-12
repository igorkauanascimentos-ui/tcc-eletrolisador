"""Máquina de estados do módulo: monitoramento <-> ativo, com persistência (N e M janelas).

- Monitoramento: o atuador está desconectado e só se observa a corrente.
- Ativo: o atuador está conectado. Para entrar exige N janelas seguidas com decisão "nocivo";
  para sair exige M janelas seguidas sem "nocivo", com M maior que N (histerese).
- Proteção (opcional, objetivo c): só se registra o evento crítico, sem alterar a corrente.
A decisão tomada ao fim da janela k vale a partir da janela k+1 (atraso de N janelas na entrada).
"""
import numpy as np

from . import config as C


def maquina(flags, n_pers: int = C.N_PERSISTENCIA, m_pers: int = C.M_PERSISTENCIA):
    """flags[k] = decisão "nocivo" da janela k. Retorna (conectado[k], número de manobras)."""
    flags = np.asarray(flags, bool)
    n = len(flags)
    conectado = np.zeros(n, bool)
    estado, seq_noc, seq_ok, manobras = False, 0, 0, 0
    for k in range(n):
        conectado[k] = estado
        if flags[k]:
            seq_noc, seq_ok = seq_noc + 1, 0
        else:
            seq_ok, seq_noc = seq_ok + 1, 0
        if not estado and seq_noc >= n_pers:
            estado, manobras = True, manobras + 1
        elif estado and seq_ok >= m_pers:
            estado, manobras = False, manobras + 1
    return conectado, manobras


def maquina_histerese(tipo_ok, amp_est, n_pers: int = C.N_PERSISTENCIA, m_pers: int = C.M_PERSISTENCIA,
                      lim_liga: float = C.LIMITE_DANO_PP, lim_desliga: float = C.LIMITE_DESLIGAR_PP):
    """Máquina com persistência (N e M) e histerese de limiar.

    Entra quando N janelas seguidas têm tipo nocivo e amplitude estimada >= lim_liga.
    Sai quando M janelas seguidas têm amplitude estimada < lim_desliga ou tipo não nocivo.
    O sensor mede a corrente na saída do conversor (antes do nó do atuador), então a amplitude
    medida não cai quando o atuador liga.
    """
    tipo_ok = np.asarray(tipo_ok, bool)
    amp_est = np.asarray(amp_est, float)
    liga = tipo_ok & (amp_est >= lim_liga)
    mantem = tipo_ok & (amp_est >= lim_desliga)
    n = len(liga)
    conectado = np.zeros(n, bool)
    estado, seq_noc, seq_ok, manobras = False, 0, 0, 0
    for k in range(n):
        conectado[k] = estado
        seq_noc = seq_noc + 1 if liga[k] else 0
        seq_ok = seq_ok + 1 if not mantem[k] else 0
        if not estado and seq_noc >= n_pers:
            estado, manobras, seq_ok = True, manobras + 1, 0
        elif estado and seq_ok >= m_pers:
            estado, manobras, seq_noc = False, manobras + 1, 0
    return conectado, manobras


def eventos_criticos(ripple_pp, limite: float = C.LIMITE_CRITICO_PP) -> int:
    """Número de trechos em que o ripple passa do limite crítico (registro do modo de proteção)."""
    acima = np.asarray(ripple_pp) >= limite
    return int(np.sum(acima[1:] & ~acima[:-1]) + (1 if acima.size and acima[0] else 0))


def atraso_s(n_pers: int = C.N_PERSISTENCIA) -> float:
    return n_pers * C.JANELA_S
