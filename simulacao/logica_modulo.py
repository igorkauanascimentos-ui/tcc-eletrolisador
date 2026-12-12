"""Lógica de decisão do módulo (referência em Python do firmware do ESP32).

O firmware em firmware/logica_modulo.h faz exatamente as mesmas contas. O teste
testes/test_m_firmware.py compila o firmware e confere que as decisões são iguais.

Entrada: a cada janela de 50 ms, as amostras dos dois sensores (antes e depois do filtro).
Passos:
 1. Goertzel em torno de 10 kHz em cada sensor: amplitude do ripple e média da janela.
 2. Média móvel de K janelas do ripple relativo (pico a pico equivalente de uma triangular).
 3. Ripple nocivo depois do filtro: liga com N janelas seguidas acima do limite de dano e só desliga
    com M janelas seguidas abaixo do limite menor (histerese).
 4. Atenuação do filtro = amplitude depois / amplitude antes, em média móvel exponencial (só quando
    há ripple suficiente antes do filtro). A tabela do filtro dá a capacitância que sobrou.
 5. Estado do filtro (ok, aviso, troca) com confirmações seguidas e histerese.
 6. Comando para o eletrolisador: se o ripple nocivo persistir, aplica a política (manter, modo mínimo ou
    espera) e segura o comando por T_REARME_S; depois tenta voltar.
"""
from dataclasses import dataclass, replace

import numpy as np

from . import config as C
from . import filtro as fl
from . import goertzel as gz

OK, AVISO, TROCA = 0, 1, 2
NORMAL, MINIMO, ESPERA = 0, 1, 2
NOMES_FILTRO = ("ok", "aviso", "troca")
NOMES_CMD = ("normal", "minimo", "espera")
POLITICAS = {"manter": NORMAL, "minimo": MINIMO, "espera": ESPERA}
PI2_4 = np.pi ** 2 / 4.0


def tabela_filtro(m: int = C.M_MODULOS):
    """Tabela (razão, capacitância relativa) enviada ao firmware, com razão crescente."""
    c = np.linspace(0.05, 1.2, C.K_TABELA_FIRMWARE)
    r = fl.razao(c, m)
    ordem = np.argsort(r)
    return r[ordem], c[ordem], float(fl.razao(1.0, m))


@dataclass(frozen=True)
class Parametros:
    dt_s: float = C.JANELA_S
    limite_liga_pp: float = C.LIMITE_DANO_PP
    limite_desliga_pp: float = C.LIMITE_DESLIGAR_PP
    rip_min_aten_pp: float = C.RIPPLE_MIN_ATENUACAO_PP
    tau_s: float = C.TAU_ATENUACAO_S
    c_aviso: float = C.C_AVISO_FRACAO
    c_troca: float = C.C_TROCA_FRACAO
    c_hist: float = C.C_HISTERESE_FRACAO
    n_pers: int = C.N_PERSISTENCIA
    m_pers: int = C.M_PERSISTENCIA
    k_media: int = C.GOERTZEL_JANELAS_MEDIA
    confirmacoes: int = C.ALERTA_CONFIRMACOES
    rearme_s: float = C.T_REARME_S
    politica: int = POLITICAS[C.POLITICA_SOL_FRACO]
    razao_cal: float = 0.0           # razão medida na instalação com o filtro novo (0 = usa a do modelo)


class LogicaModulo:
    def __init__(self, par: Parametros = None, m: int = C.M_MODULOS):
        self.p = par or Parametros()
        self.tab_r, self.tab_c, self.razao_modelo = tabela_filtro(m)
        self.razao_cal = self.p.razao_cal or self.razao_modelo
        self.anel_antes, self.anel_depois = [], []
        self.seq_noc = self.seq_ok = 0
        self.ripple_nocivo = False
        self.hold_restante = 0
        self.cmd = NORMAL
        self.ema = None
        self.n_ema = 0
        self.t_aval = 0
        # tempos contados em janelas inteiras (igual ao firmware, sem erro de soma de decimais)
        self.hold_janelas = max(1, int(round(self.p.rearme_s / self.p.dt_s)))
        self.aval_janelas = max(1, int(round(self.p.tau_s / self.p.confirmacoes / self.p.dt_s)))
        self.cont_aviso = self.cont_troca = 0
        self.estado_filtro = OK
        self.c_est = 1.0

    # ---- etapa 1: medida
    def medir(self, x, fs: float = C.FS_HZ):
        x = np.asarray(x, dtype=np.float64)
        a, media = gz.amplitude_10k(x, fs)
        return float(a[0]), float(media[0])

    def _media_movel(self, anel, v):
        anel.append(v)
        if len(anel) > self.p.k_media:
            anel.pop(0)
        return sum(anel) / len(anel)

    def _c_da_razao(self, r):
        r_corr = r * self.razao_modelo / self.razao_cal
        return float(np.interp(r_corr, self.tab_r, self.tab_c))

    # ---- uma janela, já com as medidas de Goertzel
    def processar_medidas(self, a_antes, media_antes, a_depois, media_depois, stack_ligado: bool = True):
        p = self.p
        pp_a = (a_antes * PI2_4 / media_antes) if media_antes > 0 else 0.0
        pp_d = (a_depois * PI2_4 / media_depois) if media_depois > 0 else 0.0
        pa = self._media_movel(self.anel_antes, pp_a)
        pd = self._media_movel(self.anel_depois, pp_d)
        # etapa 3 e 6: ripple nocivo e comando
        if self.hold_restante > 0:
            self.hold_restante -= 1
            if self.hold_restante <= 0:
                self.hold_restante, self.cmd, self.ripple_nocivo = 0, NORMAL, False
                self.seq_noc = self.seq_ok = 0
                self.anel_antes.clear()
                self.anel_depois.clear()
        else:
            liga = pd >= p.limite_liga_pp
            mantem = pd >= p.limite_desliga_pp
            self.seq_noc = self.seq_noc + 1 if liga else 0
            self.seq_ok = self.seq_ok + 1 if not mantem else 0
            if not self.ripple_nocivo and self.seq_noc >= p.n_pers:
                self.ripple_nocivo, self.seq_ok = True, 0
                if p.politica != NORMAL:
                    self.cmd, self.hold_restante = p.politica, self.hold_janelas
            elif self.ripple_nocivo and self.seq_ok >= p.m_pers:
                self.ripple_nocivo, self.seq_noc = False, 0
        # etapa 4: atenuação
        if self.cmd == NORMAL and pa >= p.rip_min_aten_pp and a_antes > 0:
            r = a_depois / a_antes
            # no começo vale a média simples (alfa = 1/n); depois, a média exponencial de constante tau
            self.n_ema += 1
            alfa = max(p.dt_s / p.tau_s, 1.0 / self.n_ema)
            self.ema = r if self.ema is None else self.ema + alfa * (r - self.ema)
        if self.ema is not None:
            self.c_est = self._c_da_razao(self.ema)
        # etapa 5: estado do filtro, avaliado a cada tau/confirmacoes
        self.t_aval += 1
        if self.t_aval >= self.aval_janelas:
            self.t_aval = 0
            if self.ema is not None:
                self._avaliar_filtro()
        return {"pp_antes": pa, "pp_depois": pd, "c_est": self.c_est, "ripple_nocivo": self.ripple_nocivo,
                "cmd": self.cmd, "filtro": self.estado_filtro, "razao": self.ema if self.ema is not None else 0.0}

    def _avaliar_filtro(self):
        p, c = self.p, self.c_est
        self.cont_aviso = self.cont_aviso + 1 if c <= p.c_aviso else 0
        self.cont_troca = self.cont_troca + 1 if c <= p.c_troca else 0
        if self.cont_troca >= p.confirmacoes:
            self.estado_filtro = TROCA
        elif self.estado_filtro == TROCA and c > p.c_troca + p.c_hist:
            self.estado_filtro = AVISO if c <= p.c_aviso else OK
        if self.estado_filtro != TROCA:
            if self.cont_aviso >= p.confirmacoes:
                self.estado_filtro = AVISO
            elif self.estado_filtro == AVISO and c > p.c_aviso + p.c_hist:
                self.estado_filtro = OK

    def processar_janela(self, x_antes, x_depois, fs: float = C.FS_HZ):
        a1, m1 = self.medir(x_antes, fs)
        a2, m2 = self.medir(x_depois, fs)
        return self.processar_medidas(a1, m1, a2, m2)
