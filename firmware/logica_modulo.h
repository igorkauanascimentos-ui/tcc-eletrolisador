// Lógica de decisão do módulo de monitoramento do eletrolisador.
//
// Este arquivo não usa nada específico do ESP32 (nem Arduino.h). Por isso o mesmo código roda
// no computador, nos testes, e no ESP32. Ele faz exatamente as mesmas contas de
// simulacao/logica_modulo.py; o teste testes/test_m_firmware.py confere que as decisões são iguais.
//
// Fluxo de cada janela de 50 ms (10.000 amostras de cada sensor):
//   1. Goertzel perto de 10 kHz em cada sensor: amplitude do ripple e média da corrente.
//   2. Média móvel de K janelas do ripple relativo.
//   3. Ripple nocivo depois do filtro, com persistência (N e M janelas) e histerese de limiar.
//   4. Atenuação do filtro (amplitude depois / antes) em média móvel exponencial e capacitância estimada.
//   5. Estado do filtro: ok, aviso ou troca, com confirmações seguidas e histerese.
//   6. Comando para o eletrolisador (normal, modo mínimo, espera), segurado por REARME_S.
#pragma once
#include <math.h>
#include <stdint.h>

#include "parametros.h"

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

namespace modulo {

enum EstadoFiltro { FILTRO_OK = 0, FILTRO_AVISO = 1, FILTRO_TROCA = 2 };
enum Comando { CMD_NORMAL = 0, CMD_MINIMO = 1, CMD_ESPERA = 2 };

// Parâmetros que os testes podem encurtar (tempos de horas viram segundos). No ESP32 vale o padrão.
struct Parametros {
  float dt_s;
  float limite_liga_pp, limite_desliga_pp, rip_min_aten_pp, tau_s, rearme_s;
  float c_aviso, c_troca, c_hist;
  int n_pers, m_pers, k_media, confirmacoes, politica;
  float razao_cal;  // atenuação medida na instalação com o filtro novo (calibração)
};

inline Parametros parametros_padrao() {
  Parametros p;
  p.dt_s = JANELA_AMOSTRAS / FS_HZ;
  p.limite_liga_pp = LIMITE_LIGA_PP;
  p.limite_desliga_pp = LIMITE_DESLIGA_PP;
  p.rip_min_aten_pp = RIPPLE_MIN_ATENUACAO_PP;
  p.tau_s = TAU_ATENUACAO_S;
  p.rearme_s = REARME_S;
  p.c_aviso = C_AVISO;
  p.c_troca = C_TROCA;
  p.c_hist = C_HISTERESE;
  p.n_pers = N_PERSISTENCIA;
  p.m_pers = M_PERSISTENCIA;
  p.k_media = K_MEDIA;
  p.confirmacoes = CONFIRMACOES;
  p.politica = POLITICA_PADRAO;
  p.razao_cal = RAZAO_MODELO_FILTRO_NOVO;
  return p;
}

struct Medida {
  float amplitude;  // amplitude do componente de 10 kHz (mesma unidade das amostras)
  float media;      // média da janela (corrente contínua)
};

// Passo 1: Goertzel (energia de uma frequência) em um banco de bins em volta de F_GOERTZEL_HZ.
// A soma da energia do banco dá a amplitude, onde quer que o tom caia dentro de f0 ± 2%.
inline Medida medir_10k(const uint16_t* x, int n, float fs) {
  uint32_t soma = 0;
  for (int i = 0; i < n; i++) soma += x[i];
  const float media = (float)soma / (float)n;
  const float df = fs / (float)n;
  const int meia = (int)ceilf(GOERTZEL_TOL * F_GOERTZEL_HZ / df) + GOERTZEL_MARGEM_BINS;
  const int k0 = (int)roundf(F_GOERTZEL_HZ / df);
  float potencia = 0.0f;
  for (int k = k0 - meia; k <= k0 + meia; k++) {
    const float coef = 2.0f * cosf(2.0f * (float)M_PI * (float)k / (float)n);
    float s1 = 0.0f, s2 = 0.0f;
    for (int i = 0; i < n; i++) {
      const float s0 = (x[i] - media) + coef * s1 - s2;
      s2 = s1;
      s1 = s0;
    }
    potencia += s1 * s1 + s2 * s2 - coef * s1 * s2;
  }
  Medida m;
  m.amplitude = 2.0f * sqrtf(potencia) / (float)n;
  m.media = media;
  return m;
}

struct Saida {
  float pp_antes, pp_depois;  // ripple relativo de 10 kHz (pico a pico equivalente), em média móvel
  float c_est;                // capacitância estimada do filtro, em fração da original
  float razao;                // atenuação (média móvel exponencial)
  int ripple_nocivo;          // 1 se o ripple depois do filtro está nocivo
  int cmd;                    // Comando
  int filtro;                 // EstadoFiltro
};

class Logica {
 public:
  explicit Logica(const Parametros& par) : p_(par) { reiniciar(); }

  void reiniciar() {
    n_antes_ = n_depois_ = 0;
    seq_noc_ = seq_ok_ = 0;
    ripple_nocivo_ = 0;
    hold_ = 0;
    hold_janelas_ = (int)roundf(p_.rearme_s / p_.dt_s);
    if (hold_janelas_ < 1) hold_janelas_ = 1;
    aval_janelas_ = (int)roundf(p_.tau_s / (float)p_.confirmacoes / p_.dt_s);
    if (aval_janelas_ < 1) aval_janelas_ = 1;
    cmd_ = CMD_NORMAL;
    tem_ema_ = false;
    n_ema_ = 0;
    ema_ = 0.0f;
    t_aval_ = 0;
    cont_aviso_ = cont_troca_ = 0;
    filtro_ = FILTRO_OK;
    c_est_ = 1.0f;
  }

  // Passo único por janela, já com as duas medidas de Goertzel.
  Saida processar_medidas(const Medida& antes, const Medida& depois) {
    const float pi2_4 = (float)(M_PI * M_PI / 4.0);
    const float pp_a = antes.media > 0 ? antes.amplitude * pi2_4 / antes.media : 0.0f;
    const float pp_d = depois.media > 0 ? depois.amplitude * pi2_4 / depois.media : 0.0f;
    const float pa = media_movel(anel_antes_, n_antes_, pp_a);
    const float pd = media_movel(anel_depois_, n_depois_, pp_d);

    if (hold_ > 0) {
      hold_ -= 1;
      if (hold_ <= 0) {
        hold_ = 0;
        cmd_ = CMD_NORMAL;
        ripple_nocivo_ = 0;
        seq_noc_ = seq_ok_ = 0;
        n_antes_ = n_depois_ = 0;
      }
    } else {
      const bool liga = pd >= p_.limite_liga_pp;
      const bool mantem = pd >= p_.limite_desliga_pp;
      seq_noc_ = liga ? seq_noc_ + 1 : 0;
      seq_ok_ = !mantem ? seq_ok_ + 1 : 0;
      if (!ripple_nocivo_ && seq_noc_ >= p_.n_pers) {
        ripple_nocivo_ = 1;
        seq_ok_ = 0;
        if (p_.politica != CMD_NORMAL) {
          cmd_ = p_.politica;
          hold_ = hold_janelas_;
        }
      } else if (ripple_nocivo_ && seq_ok_ >= p_.m_pers) {
        ripple_nocivo_ = 0;
        seq_noc_ = 0;
      }
    }

    if (cmd_ == CMD_NORMAL && pa >= p_.rip_min_aten_pp && antes.amplitude > 0) {
      const float r = depois.amplitude / antes.amplitude;
      // no começo vale a média simples (alfa = 1/n); depois, a média exponencial de constante tau
      n_ema_ += 1;
      const float a_exp = p_.dt_s / p_.tau_s;
      const float a_med = 1.0f / (float)n_ema_;
      const float alfa = a_exp > a_med ? a_exp : a_med;
      if (!tem_ema_) {
        ema_ = r;
        tem_ema_ = true;
      } else {
        ema_ += alfa * (r - ema_);
      }
    }
    if (tem_ema_) c_est_ = capacitancia_da_razao(ema_);

    t_aval_ += 1;
    if (t_aval_ >= aval_janelas_) {
      t_aval_ = 0;
      if (tem_ema_) avaliar_filtro();
    }
    Saida s;
    s.pp_antes = pa;
    s.pp_depois = pd;
    s.c_est = c_est_;
    s.razao = tem_ema_ ? ema_ : 0.0f;
    s.ripple_nocivo = ripple_nocivo_;
    s.cmd = cmd_;
    s.filtro = filtro_;
    return s;
  }

  Saida processar_janela(const uint16_t* antes, const uint16_t* depois, int n, float fs) {
    return processar_medidas(medir_10k(antes, n, fs), medir_10k(depois, n, fs));
  }

 private:
  static const int MAX_K = 16;

  float media_movel(float* anel, int& n, float v) {
    if (n < p_.k_media) {
      anel[n++] = v;
    } else {
      for (int i = 1; i < n; i++) anel[i - 1] = anel[i];
      anel[n - 1] = v;
    }
    float soma = 0.0f;
    for (int i = 0; i < n; i++) soma += anel[i];
    return soma / (float)n;
  }

  // Interpolação linear na tabela gerada pela simulação (razão crescente).
  float capacitancia_da_razao(float r) const {
    const float rc = r * RAZAO_MODELO_FILTRO_NOVO / p_.razao_cal;
    if (rc <= TABELA_RAZAO[0]) return TABELA_CAPACITANCIA[0];
    if (rc >= TABELA_RAZAO[N_TABELA - 1]) return TABELA_CAPACITANCIA[N_TABELA - 1];
    int i = 0;
    while (TABELA_RAZAO[i + 1] < rc) i++;
    const float t = (rc - TABELA_RAZAO[i]) / (TABELA_RAZAO[i + 1] - TABELA_RAZAO[i]);
    return TABELA_CAPACITANCIA[i] + t * (TABELA_CAPACITANCIA[i + 1] - TABELA_CAPACITANCIA[i]);
  }

  void avaliar_filtro() {
    const float c = c_est_;
    cont_aviso_ = c <= p_.c_aviso ? cont_aviso_ + 1 : 0;
    cont_troca_ = c <= p_.c_troca ? cont_troca_ + 1 : 0;
    if (cont_troca_ >= p_.confirmacoes) {
      filtro_ = FILTRO_TROCA;
    } else if (filtro_ == FILTRO_TROCA && c > p_.c_troca + p_.c_hist) {
      filtro_ = c <= p_.c_aviso ? FILTRO_AVISO : FILTRO_OK;
    }
    if (filtro_ != FILTRO_TROCA) {
      if (cont_aviso_ >= p_.confirmacoes) {
        filtro_ = FILTRO_AVISO;
      } else if (filtro_ == FILTRO_AVISO && c > p_.c_aviso + p_.c_hist) {
        filtro_ = FILTRO_OK;
      }
    }
  }

  Parametros p_;
  float anel_antes_[MAX_K], anel_depois_[MAX_K];
  int n_antes_, n_depois_;
  int seq_noc_, seq_ok_, ripple_nocivo_, cmd_;
  int hold_, hold_janelas_, aval_janelas_, t_aval_;
  bool tem_ema_;
  int n_ema_;
  float ema_, c_est_;
  int cont_aviso_, cont_troca_, filtro_;
};

}  // namespace modulo
