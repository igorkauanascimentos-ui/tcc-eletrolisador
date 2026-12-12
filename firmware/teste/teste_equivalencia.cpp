// Programa de teste (roda no computador). Lê um arquivo binário com janelas de amostras dos dois
// sensores, passa pela mesma lógica do firmware e imprime a decisão de cada janela.
//
// Formato do arquivo de entrada (little endian):
//   int32 n_janelas, int32 n_amostras, float32 fs, 12 float32 de parâmetros (ver ler_parametros),
//   depois, para cada janela, n_amostras uint16 do sensor "antes" e n_amostras uint16 do sensor "depois".
// Saída (uma linha por janela): ripple_nocivo cmd filtro pp_antes pp_depois c_est razao
#include <stdio.h>
#include <stdint.h>
#include <vector>

#include "../logica_modulo.h"

int main(int argc, char** argv) {
  if (argc < 2) {
    fprintf(stderr, "uso: teste_equivalencia entrada.bin\n");
    return 2;
  }
  FILE* f = fopen(argv[1], "rb");
  if (!f) return 3;
  int32_t nj = 0, n = 0;
  float fs = 0;
  fread(&nj, 4, 1, f);
  fread(&n, 4, 1, f);
  fread(&fs, 4, 1, f);
  float v[12];
  fread(v, 4, 12, f);
  modulo::Parametros p = modulo::parametros_padrao();
  p.dt_s = v[0];
  p.tau_s = v[1];
  p.rearme_s = v[2];
  p.limite_liga_pp = v[3];
  p.limite_desliga_pp = v[4];
  p.rip_min_aten_pp = v[5];
  p.c_aviso = v[6];
  p.c_troca = v[7];
  p.c_hist = v[8];
  p.razao_cal = v[9];
  p.politica = (int)v[10];
  p.confirmacoes = (int)v[11];
  modulo::Logica logica(p);
  std::vector<uint16_t> a(n), d(n);
  for (int j = 0; j < nj; j++) {
    fread(a.data(), 2, n, f);
    fread(d.data(), 2, n, f);
    modulo::Saida s = logica.processar_janela(a.data(), d.data(), n, fs);
    printf("%d %d %d %.9g %.9g %.9g %.9g\n", s.ripple_nocivo, s.cmd, s.filtro, s.pp_antes, s.pp_depois,
           s.c_est, s.razao);
  }
  fclose(f);
  return 0;
}
