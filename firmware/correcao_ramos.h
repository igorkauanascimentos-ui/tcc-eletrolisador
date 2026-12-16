// Correção de ripple por ramos: detecção e comando (espelho de simulacao/correcao_ramos.py).
//
// O ESP32 não modela o efeito físico dos ramos. Ele faz o que o CLP precisa: para cada frequência de
// C.CORRECAO_RAMOS_HZ, mede o pico a pico equivalente na janela de 50 ms, aplica a histerese por janelas
// e monta a máscara de bits (bit i = ramo i) que é enviada ao CLP no registro HR16.
//
// Não usa nada específico do ESP32, para que o mesmo código rode no computador (teste de equivalência).
#pragma once
#include <math.h>
#include <stdint.h>

#ifndef M_PI
#define M_PI 3.14159265358979323846
#endif

namespace ramos {

// Valores de simulacao/config.py. O teste firmware/teste/teste_ramos.cpp compara com o Python.
const int N_RAMOS = 4;
const float FREQS_HZ[N_RAMOS] = {120.0f, 300.0f, 1000.0f, 10000.0f};
const float LIMITE_DANO_PP = 0.10f;
const int JANELAS_LIGA = 3;
const int JANELAS_DESLIGA = 3;

// Amplitude senoidal de f_hz em n amostras (bin da DFT com a média retirada).
// Com janela de 50 ms a 200 kHz, os bins são de 20 Hz e as frequências dos ramos caem em bins inteiros.
inline float amplitude_bin(const uint16_t* x, int n, float fs, float f_hz) {
  uint32_t soma = 0;
  for (int i = 0; i < n; i++) soma += x[i];
  const float media = (float)soma / (float)n;
  const int k = (int)roundf(f_hz * (float)n / fs);
  const float coef = 2.0f * cosf(2.0f * (float)M_PI * (float)k / (float)n);
  float s1 = 0.0f, s2 = 0.0f;
  for (int i = 0; i < n; i++) {
    const float s0 = (x[i] - media) + coef * s1 - s2;
    s2 = s1;
    s1 = s0;
  }
  const float potencia = s1 * s1 + s2 * s2 - coef * s1 * s2;
  return 2.0f * sqrtf(potencia > 0 ? potencia : 0.0f) / (float)n;
}

// Pico a pico equivalente de uma triangular de mesma fundamental (mesma conta de gz.pp_equivalente).
inline float pp_equivalente(float amplitude, float media) {
  if (media <= 0) return 0.0f;
  const float pi2_4 = (float)(M_PI * M_PI / 4.0);
  return amplitude * pi2_4 / media;
}

struct Passo {
  float pp[N_RAMOS];
  int ligado[N_RAMOS];
  int mascara;  // bit i = ramo i ligado
};

class Controle {
 public:
  Controle() { reiniciar(); }

  void reiniciar() {
    for (int i = 0; i < N_RAMOS; i++) {
      ligado_[i] = 0;
      acima_[i] = 0;
      abaixo_[i] = 0;
    }
  }

  // Uma janela: n amostras de contagem do ADC (16 bits) e a taxa de amostragem fs.
  Passo processar(const uint16_t* x, int n, float fs) {
    Passo s;
    for (int i = 0; i < N_RAMOS; i++) {
      const float a = amplitude_bin(x, n, fs, FREQS_HZ[i]);
      uint32_t soma = 0;
      for (int j = 0; j < n; j++) soma += x[j];
      const float media = (float)soma / (float)n;
      s.pp[i] = pp_equivalente(a, media);
      atualizar(i, s.pp[i]);
      s.ligado[i] = ligado_[i];
    }
    s.mascara = 0;
    for (int i = 0; i < N_RAMOS; i++) s.mascara |= ligado_[i] << i;
    return s;
  }

 private:
  void atualizar(int i, float pp) {
    if (pp >= LIMITE_DANO_PP) {
      acima_[i] += 1;
      abaixo_[i] = 0;
    } else {
      abaixo_[i] += 1;
      acima_[i] = 0;
    }
    if (!ligado_[i] && acima_[i] >= JANELAS_LIGA) {
      ligado_[i] = 1;
    } else if (ligado_[i] && abaixo_[i] >= JANELAS_DESLIGA) {
      ligado_[i] = 0;
    }
  }

  int ligado_[N_RAMOS];
  int acima_[N_RAMOS];
  int abaixo_[N_RAMOS];
};

}  // namespace ramos
