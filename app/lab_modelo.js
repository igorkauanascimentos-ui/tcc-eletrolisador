/* Modelo do laboratório: as mesmas equações do Python (simulacao/buck.py, atuadores/filme.py, filtro.py).
   Não define nenhuma constante física: todos os parâmetros chegam de fora (vêm do config.py, via
   app/dados/laboratorio.js). Funciona no navegador e no Node (o teste confere os dois contra o Python).

   Circuito por módulo (por fase de cálculo, uma harmônica n de 10 kHz):
     fonte chaveada (0 a V_in, razão cíclica D) -> R_L + jωL_buck -> nó
     nó -> ramo do stack:  R_stack + jωL_cabo           (sensor 2 mede esta corrente)
     nó -> ramo do filtro: ESR/u + jω(ESL/u + L_lig) + 1/(jω u C_unid)
   Corrente antes do filtro = corrente do indutor do buck (sensor 1). */
(function (raiz) {
  "use strict";

  // ---------------------------------------------------------------- números complexos mínimos
  const cx = (re, im = 0) => ({ re, im });
  const soma = (a, b) => cx(a.re + b.re, a.im + b.im);
  const mul = (a, b) => cx(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re);
  const div = (a, b) => {
    const d = b.re * b.re + b.im * b.im;
    return cx((a.re * b.re + a.im * b.im) / d, (a.im * b.re - a.re * b.im) / d);
  };
  const inv = (a) => div(cx(1), a);
  const modulo = (a) => Math.hypot(a.re, a.im);

  // ---------------------------------------------------------------- ponto de operação (planta.py)
  function pontoOperacao(P, p) {
    // P_mod = p * P_nom = N A (V0 J + R J²)  ->  J
    const c = (-p * P.p_nom_w) / (P.n_celulas * P.area_cm2);
    const r = P.r_area_ohm_cm2, v0 = P.v_ativacao_v;
    const j = (-v0 + Math.sqrt(v0 * v0 - 4 * r * c)) / (2 * r);
    const vSaida = P.n_celulas * (v0 + r * j);
    return { p, iDc: j * P.area_cm2, vSaida, d: vSaida / P.v_in_v };
  }

  // ---------------------------------------------------------------- impedâncias
  function zStack(P, f) {
    const w = 2 * Math.PI * f;
    return cx(P.r_stack_ohm, w * P.l_cabo_h);
  }

  /** Impedância do filtro com u unidades (u = unidades * capacitância relativa). */
  function zFiltro(P, f, u, esrEsc = 1) {
    const w = 2 * Math.PI * f;
    return cx(esrEsc * P.esr_unidade_ohm / u, w * (P.esl_unidade_h / u + P.l_ligacao_h) - 1 / (w * u * P.c_unidade_f));
  }

  const unidadesDe = (P, cRel) => Math.max(P.unidades * cRel, 1e-9);

  /** Atenuação de 10 kHz = |Zc / (Zc + Zs)| (mesma conta de filtro.razao). */
  function razao(P, cRel, zsEsc = 1, esrEsc = 1) {
    const f = P.f_sw_hz;
    const zc = zFiltro(P, f, unidadesDe(P, cRel), esrEsc);
    const zs = zStack(P, f);
    const zs2 = cx(zs.re * zsEsc, zs.im * zsEsc);
    return modulo(div(zc, soma(zc, zs2)));
  }

  // ---------------------------------------------------------------- harmônicas da rede (buck.Rede.harmonicas)
  function harmonicas(P, pt, cRel, nmax) {
    const comFiltro = cRel > 0;
    const u = comFiltro ? unidadesDe(P, cRel) : 0;
    const coef = [];
    for (let n = 1; n <= nmax; n++) {
      const f = n * P.f_sw_hz, w = 2 * Math.PI * f;
      // c_n = V_in (1 - exp(-j 2π n D)) / (2 j π n)
      const ang = -2 * Math.PI * n * pt.d;
      const um_menos_e = cx(1 - Math.cos(ang), -Math.sin(ang));
      const c = div(mul(cx(P.v_in_v), um_menos_e), cx(0, 2 * Math.PI * n));
      const zl = cx(P.r_l_ohm, w * P.l_buck_h);
      const zs = zStack(P, f);
      let y = inv(zs);
      let zc = null;
      if (comFiltro) { zc = zFiltro(P, f, u); y = soma(y, inv(zc)); }
      const zpar = inv(y);
      const il = div(c, soma(zl, zpar));
      const vn = mul(il, zpar);
      coef.push({ il, istack: div(vn, zs), f });
    }
    return coef;
  }

  /** x(t) = 2 Re Σ c_n exp(j 2π n f t), em t (s). */
  function formaOnda(coef, campo, fsw, ts) {
    return ts.map((t) => {
      let s = 0;
      for (let k = 0; k < coef.length; k++) {
        const a = 2 * Math.PI * (k + 1) * fsw * t, c = coef[k][campo];
        s += c.re * Math.cos(a) - c.im * Math.sin(a);
      }
      return 2 * s;
    });
  }

  function picoAPico(coef, campo, fsw, pontos = 4000) {
    const ts = Array.from({ length: pontos }, (_, i) => i / pontos / fsw);
    const x = formaOnda(coef, campo, fsw, ts);
    let mx = -Infinity, mn = Infinity;
    for (const v of x) { if (v > mx) mx = v; if (v < mn) mn = v; }
    return mx - mn;
  }

  // ---------------------------------------------------------------- inversão atenuação -> capacitância (filtro.py)
  let _tab = null, _tabP = null;
  function tabelaInversa(P) {
    if (_tab && _tabP === P) return _tab;
    const n = 600, par = [];
    for (let i = 0; i < n; i++) {
      const c = 0.02 + (1.3 - 0.02) * i / (n - 1);
      par.push([razao(P, c), c]);
    }
    par.sort((a, b) => a[0] - b[0]);
    _tab = { r: par.map((x) => x[0]), c: par.map((x) => x[1]) }; _tabP = P;
    return _tab;
  }

  /** np.interp: x crescente, fora da faixa usa as pontas. */
  function interp(x, xs, ys) {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[xs.length - 1]) return ys[ys.length - 1];
    let lo = 0, hi = xs.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (xs[m] <= x) lo = m; else hi = m; }
    return ys[lo] + ((ys[hi] - ys[lo]) * (x - xs[lo])) / (xs[hi] - xs[lo]);
  }

  /** Capacitância relativa estimada pela razão medida; razaoCal fixa a escala (calibração na instalação). */
  function capacitanciaDeRazao(P, r, razaoCal = null) {
    const t = tabelaInversa(P);
    const rr = razaoCal != null ? (r * razao(P, 1)) / razaoCal : r;
    return interp(rr, t.r, t.c);
  }

  // ---------------------------------------------------------------- fórmulas de livro
  /** Buck ideal em modo contínuo: ΔI = V_saída (1 - D) / (L f), em pu da corrente média. */
  function livroRipplePP(P, pt) {
    return (pt.vSaida * (1 - pt.d)) / (P.l_buck_h * P.f_sw_hz) / pt.iDc;
  }
  /** Divisor de impedâncias do livro, escrito só com números reais:
      |Zc/(Zc+Zs)| = sqrt((Rc²+Xc²) / ((Rc+Rs)²+(Xc+Xs)²)), com Zc = Rc + jXc (ESR e ESL em série com C). */
  function livroAtenuacao(P, cRel) {
    const w = 2 * Math.PI * P.f_sw_hz, u = unidadesDe(P, cRel);
    const rc = P.esr_unidade_ohm / u;
    const xc = w * (P.esl_unidade_h / u + P.l_ligacao_h) - 1 / (w * u * P.c_unidade_f);
    const rs = P.r_stack_ohm, xs = w * P.l_cabo_h;
    return Math.sqrt((rc * rc + xc * xc) / ((rc + rs) ** 2 + (xc + xs) ** 2));
  }
  /** O mesmo divisor com capacitor ideal (sem ESR e sem ESL): mostra quanto o erro de ignorá-los pesa. */
  function livroAtenuacaoIdeal(P, cRel) {
    const w = 2 * Math.PI * P.f_sw_hz, C = unidadesDe(P, cRel) * P.c_unidade_f;
    return modulo(inv(soma(cx(1), mul(cx(0, w * C), zStack(P, P.f_sw_hz)))));
  }
  /** Ripple depois do filtro pela aproximação de livro: ripple do buck ideal vezes a atenuação de 10 kHz. */
  function livroRippleDepoisPP(P, pt, cRel) { return livroRipplePP(P, pt) * livroAtenuacao(P, cRel); }
  /** Frequência de ressonância do ramo do filtro com a indutância do cabo (Hz). */
  function freqRessonancia(P, cRel) {
    const u = unidadesDe(P, cRel);
    const L = P.l_cabo_h + P.esl_unidade_h / u + P.l_ligacao_h;
    return 1 / (2 * Math.PI * Math.sqrt(L * u * P.c_unidade_f));
  }

  // ---------------------------------------------------------------- tudo de uma vez
  /** Resultado completo para (capacitância relativa, potência). cRel = 0 significa sem filtro. */
  function calcular(P, cRel, p, opcoes = {}) {
    const pt = pontoOperacao(P, p), nmax = P.n_harmonicas;
    const sem = harmonicas(P, pt, 0, nmax);
    const com = cRel > 0 ? harmonicas(P, pt, cRel, nmax) : sem;
    const semPP = picoAPico(sem, "istack", P.f_sw_hz, opcoes.pontos || 4000) / pt.iDc;
    const antesPP = cRel > 0 ? picoAPico(com, "il", P.f_sw_hz, opcoes.pontos || 4000) / pt.iDc : semPP;
    const depoisPP = cRel > 0 ? picoAPico(com, "istack", P.f_sw_hz, opcoes.pontos || 4000) / pt.iDc : semPP;
    const s1 = 2 * modulo(com[0].il), s2 = 2 * modulo(com[0].istack);
    const r = cRel > 0 ? razao(P, cRel) : 1;
    const cEst = cRel > 0 ? capacitanciaDeRazao(P, r) : 0;
    return { pt, com, sem, semPP, antesPP, depoisPP, s1, s2, razao: r, cEst, iDc: pt.iDc };
  }

  const API = { calcular, pontoOperacao, razao, harmonicas, formaOnda, picoAPico, capacitanciaDeRazao,
                livroRipplePP, livroAtenuacao, livroAtenuacaoIdeal, livroRippleDepoisPP, freqRessonancia, zFiltro, zStack, unidadesDe, modulo };
  if (typeof module !== "undefined" && module.exports) module.exports = API;
  else raiz.LabModelo = API;
})(typeof window !== "undefined" ? window : globalThis);
