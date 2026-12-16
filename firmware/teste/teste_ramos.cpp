// Programa de teste (roda no computador) da correção de ripple por ramos.
// Entrada (little endian): int32 n_janelas, int32 n_amostras, float32 fs, depois por janela n_amostras uint16.
// Saída (uma linha por janela): mascara pp0 pp1 pp2 pp3 (pp = pico a pico equivalente em cada ramo).
#include <stdio.h>
#include <stdint.h>
#include <vector>

#include "../correcao_ramos.h"

int main(int argc, char** argv) {
  if (argc < 2) {
    fprintf(stderr, "uso: teste_ramos entrada.bin\n");
    return 2;
  }
  FILE* f = fopen(argv[1], "rb");
  if (!f) return 3;
  int32_t nj = 0, n = 0;
  float fs = 0;
  fread(&nj, 4, 1, f);
  fread(&n, 4, 1, f);
  fread(&fs, 4, 1, f);
  std::vector<uint16_t> x(n);
  ramos::Controle c;
  for (int j = 0; j < nj; j++) {
    fread(x.data(), 2, n, f);
    ramos::Passo s = c.processar(x.data(), n, fs);
    printf("%d %.9g %.9g %.9g %.9g\n", s.mascara, s.pp[0], s.pp[1], s.pp[2], s.pp[3]);
  }
  fclose(f);
  return 0;
}
