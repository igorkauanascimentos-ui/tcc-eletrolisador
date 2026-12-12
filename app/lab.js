/* Navegação entre as três partes do site e interface do Laboratório.
   O cálculo está em lab_modelo.js (mesmas equações do Python). Nenhuma constante física é definida aqui:
   todos os valores vêm de window.LAB_DADOS.parametros (gerado do config.py). */
"use strict";

(function () {
  const DADOS = window.LAB_DADOS, M = window.LabModelo;
  const $ = (id) => document.getElementById(id);
  const fmt2 = (v, d = 1) => v.toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
  const pc = (v, d = 1) => fmt2(v * 100, d) + "%";
  const sup = (v, d = 2) => fmt2(v, d);

  /* ---------------------------------------------------------------- navegação */
  const PARTES = ["planta", "lab", "monitor"];
  function irPara(parte, atualizarHash = true) {
    if (!PARTES.includes(parte)) parte = "planta";
    estado.parte = parte;
    document.querySelectorAll(".partes button").forEach((b) => b.classList.toggle("ativa", b.dataset.parte === parte));
    PARTES.forEach((p) => $("parte-" + p).classList.toggle("ativa", p === parte));
    if (atualizarHash && !/dia=|tela=/.test(location.hash)) history.replaceState(null, "", "#" + parte);
    if (parte === "lab") desenhar();
    if (parte === "monitor") render();
    window.scrollTo(0, 0);
  }
  document.querySelectorAll(".partes button").forEach((b) => (b.onclick = () => irPara(b.dataset.parte)));
  document.querySelectorAll("[data-vai]").forEach((b) => (b.onclick = () => irPara(b.dataset.vai)));

  if (!DADOS || !M) {
    $("parte-lab").insertAdjacentHTML("afterbegin", '<p class="faixa perigo">Faltam os dados do laboratório. Rode <code>python -m simulacao.exportar_laboratorio</code>.</p>');
    return;
  }
  const P = DADOS.parametros;
  let GRADE = DADOS.grade_python, FONTE_PY = "cópia em dados/laboratorio.js, gerada do resultados.json";

  // tenta ler o resultados.json de verdade quando o site é servido por HTTP (com duplo clique o navegador não deixa)
  if (location.protocol.startsWith("http")) {
    fetch("../resultados/resultados.json", { cache: "no-store" }).then((r) => r.json()).then((j) => {
      if (j.laboratorio && j.laboratorio.grade_python) { GRADE = j.laboratorio.grade_python; FONTE_PY = "lido de resultados/resultados.json"; desenhar(); }
    }).catch(() => {});
  }

  /* ---------------------------------------------------------------- números preenchidos a partir dos parâmetros */
  $("subtitulo").textContent = `Planta piloto de ${fmt2(P.p_planta_w / 1e6, 2)} MW (simulação)`;
  $("pConv").textContent = `um por módulo (${P.m_modulos})`;
  $("pFiltro").textContent = `filme, ${fmt2(P.unidades * P.c_unidade_f * 1e3, 0)} mF`;
  $("pEletro").textContent = `${P.m_modulos} módulos em paralelo`;
  $("pEletro2").textContent = `${fmt2(P.h2_kg_h, 1)} kg/h de H₂`;

  /* ---------------------------------------------------------------- estado dos controles */
  const S = { sit: "velho", c: P.c_envelhecido, p: 0.55, ruido: 0, semente: P.semente_ruido };

  function lerControles() {
    S.sit = document.querySelector('input[name="sit"]:checked').value;
    const slider = Number($("rC").value) / 100;
    if (S.sit === "novo") S.c = 1; else if (S.sit === "sem") S.c = 0; else S.c = slider;
    S.p = Number($("rP").value) / 100;
    S.ruido = Number($("rR").value) / 100;
    $("rC").disabled = S.sit !== "velho";
    if (S.sit === "novo") $("rC").value = 100;
    $("oC").textContent = S.sit === "sem" ? "sem filtro" : pc(S.sit === "novo" ? 1 : slider, 0);
    $("oP").textContent = pc(S.p, 0);
    $("oR").textContent = pc(S.ruido, 1);
  }

  // ruído reproduzível (mulberry32 + Box-Muller)
  function gaussianas(semente, n) {
    let a = semente >>> 0;
    const u = () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const out = [];
    for (let i = 0; i < n; i++) out.push(Math.sqrt(-2 * Math.log(u() + 1e-12)) * Math.cos(2 * Math.PI * u()));
    return out;
  }

  /* ---------------------------------------------------------------- gráficos */
  function ondas(r) {
    const T = 1 / P.f_sw_hz, n = 360, ts = Array.from({ length: n }, (_, i) => (3 * T * i) / (n - 1));
    const antes = M.formaOnda(r.com, "il", P.f_sw_hz, ts).map((v) => (100 * v) / r.iDc);
    const depois = M.formaOnda(r.com, "istack", P.f_sw_hz, ts).map((v) => (100 * v) / r.iDc);
    const sem = M.formaOnda(r.sem, "istack", P.f_sw_hz, ts).map((v) => (100 * v) / r.iDc);
    return { xs: ts.map((t) => t * 1e6), antes, depois, sem };
  }

  const cacheCurva = {};
  function curva(p) {
    const chave = p.toFixed(3);
    if (cacheCurva[chave]) return cacheCurva[chave];
    const pt = M.pontoOperacao(P, p), xs = [], ys = [];
    const sem = M.picoAPico(M.harmonicas(P, pt, 0, P.n_harmonicas), "istack", P.f_sw_hz, 800) / pt.iDc;
    for (let c = 0.02; c <= 1.0001; c += 0.02) {
      xs.push(c * 100);
      ys.push((M.picoAPico(M.harmonicas(P, pt, c, P.n_harmonicas), "istack", P.f_sw_hz, 800) / pt.iDc) * 100);
    }
    return (cacheCurva[chave] = { xs, ys, sem: sem * 100 });
  }

  function graficos(r) {
    const o = ondas(r);
    const lim = (P.limite_dano_pp * 100) / 2;
    const amp = Math.max(6, ...o.antes.map(Math.abs), ...o.depois.map(Math.abs), ...o.sem.map(Math.abs));
    const ymax = Math.ceil((amp * 1.1) / 2) * 2;
    const comum = { xmin: 0, xmax: o.xs[o.xs.length - 1], ymin: -ymax, ymax, xfmt: (v) => Math.round(v), yfmt: (v) => (v > 0 ? "+" : "") + Math.round(v) + "%" };
    const refs = [{ y: lim, cor: "--s3" }, { y: -lim, cor: "--s3" }];
    linhas($("gAntes"), { ...comum, series: [{ xs: o.xs, ys: o.antes, cor: "--s1" }], refs });
    linhas($("gDepois"), { ...comum, series: [{ xs: o.xs, ys: o.sem, cor: "--s4" }, { xs: o.xs, ys: o.depois, cor: "--s2" }], refs });
    const k = curva(S.p);
    const topo = Math.max(20, Math.ceil(Math.max(...k.ys, k.sem) / 10) * 10);
    linhas($("gCurva"), {
      xmin: 0, xmax: 100, ymin: 0, ymax: topo, xfmt: (v) => Math.round(v) + "%", yfmt: (v) => Math.round(v) + "%",
      series: [{ xs: k.xs, ys: k.ys, cor: "--s2" }],
      refs: [{ y: P.limite_dano_pp * 100, cor: "--s3" }, { y: k.sem, cor: "--s4" }], marca: S.c > 0 ? S.c * 100 : null,
    });
  }

  /* ---------------------------------------------------------------- círculo, faixas e números */
  function circuito() {
    const pt = M.pontoOperacao(P, S.p), u = M.unidadesDe(P, S.c);
    $("cV").textContent = `${fmt2(P.v_in_v, 0)} V, D = ${fmt2(pt.d, 2)}`;
    $("cL").textContent = `${fmt2(P.l_buck_h * 1e6, 0)} µH`;
    $("cRl").textContent = `${fmt2(P.r_l_ohm * 1e3, 1)} mΩ`;
    $("cRs").textContent = `${fmt2(P.r_stack_ohm * 1e3, 2)} mΩ`;
    $("cLc").textContent = `${fmt2(P.l_cabo_h * 1e9, 0)} nH`;
    const g = $("gFiltroCirc");
    g.style.opacity = S.c > 0 ? 1 : 0.22;
    if (S.c > 0) {
      $("cEsr").textContent = `${fmt2((P.esr_unidade_ohm / u) * 1e3, 2)} mΩ`;
      $("cEsl").textContent = `${fmt2((P.esl_unidade_h / u + P.l_ligacao_h) * 1e9, 0)} nH`;
      $("cC").textContent = `${fmt2(u * P.c_unidade_f * 1e3, 2)} mF`;
      $("cFiltroNome").textContent = `Filtro (${pc(S.c, 0)} da original)`;
    } else {
      $("cEsr").textContent = $("cEsl").textContent = $("cC").textContent = "";
      $("cFiltroNome").textContent = "Sem filtro";
    }
    $("legCirc").textContent = "A fonte chaveada gera a ondulação. O sensor 1 mede a corrente que sai do conversor; o filtro desvia parte dela para o ramo ESR + ESL + C; o sensor 2 mede o que chega ao eletrolisador.";
  }

  function faixa(r) {
    const el = $("avisoRes"), lim = P.limite_dano_pp;
    let cls = "", html = "";
    if (S.c > 0 && r.depoisPP > r.semPP * 1.0001) {
      cls = "perigo";
      html = `<b>Ressonância: o filtro está AUMENTANDO o ripple.</b> Com ${pc(S.c, 0)} da capacitância, o ripple que chega ao eletrolisador é ${pc(r.depoisPP)}, maior que os ${pc(r.semPP)} que haveria sem filtro. O filtro ressoa com a indutância do cabo perto de ${fmt2(M.freqRessonancia(P, S.c) / 1000, 1)} kHz, perto dos 10 kHz do conversor.`;
    } else if (S.c > 0 && r.depoisPP >= lim) {
      cls = "aviso";
      html = `<b>Atenção:</b> o ripple depois do filtro (${pc(r.depoisPP)}) está acima do limite de dano de ${pc(lim, 0)}. Com ${pc(S.c, 0)} da capacitância o filtro já não protege o suficiente.`;
    } else if (S.c === 0 && r.semPP >= lim) {
      cls = "aviso";
      html = `<b>Sem filtro,</b> com esta potência o ripple é ${pc(r.semPP)}, acima do limite de dano de ${pc(lim, 0)}.`;
    } else if (S.c > 0 && S.c < P.c_troca) {
      cls = "aviso";
      html = `<b>Hora de trocar o filtro:</b> ele está com ${pc(S.c, 0)} da capacitância, abaixo do limite de troca de ${pc(P.c_troca, 0)}. O ripple ainda está dentro do limite, mas o filtro está perto de piorar rápido.`;
    } else {
      cls = "ok";
      html = S.c > 0 ? `<b>Tudo certo:</b> o filtro reduz o ripple de ${pc(r.semPP)} para ${pc(r.depoisPP)}.` : `Sem filtro, o ripple é ${pc(r.semPP)}.`;
    }
    el.className = "faixa " + cls; el.innerHTML = html;
  }

  /* ---------------------------------------------------------------- sensores e a conta */
  function sensores(r) {
    const g = gaussianas(S.semente, 2);
    const s1 = r.s1 * (1 + S.ruido * g[0]), s2 = r.s2 * (1 + S.ruido * g[1]);
    return { s1, s2 };
  }

  function passos(r) {
    const { s1, s2 } = sensores(r), lista = $("passos"), res = $("resumoEst");
    const ruidoTxt = S.ruido > 0 ? ` (com ruído de ${pc(S.ruido, 1)} sorteado)` : "";
    if (S.c === 0) {
      lista.innerHTML = `<li>O <b>sensor 1</b> mediu <b>${sup(s1)} A</b> de corrente na frequência de 10 kHz${ruidoTxt}.</li>
        <li>O <b>sensor 2</b> mediu <b>${sup(s2)} A</b>.</li>
        <li>Sem filtro, os dois sensores veem a mesma corrente: razão ${sup(s2 / s1, 3)}, ou seja, 1,000.</li>
        <li>Não há capacitância para estimar. O ripple que chega ao eletrolisador é o do conversor: ${pc(r.semPP)}.</li>`;
      res.className = "resumo"; res.textContent = "Sem filtro não há estimativa de capacitância."; return;
    }
    const razao = s2 / s1, rCal = M.razao(P, 1);
    const est = M.capacitanciaDeRazao(P, razao), erro = (est - S.c) * 100;
    const naoConfia = razao > 1;
    lista.innerHTML = `<li>O <b>sensor 1</b> (antes do filtro) mediu <b>${sup(s1)} A</b> de corrente na frequência de 10 kHz${ruidoTxt}. É a ondulação que sai do conversor.</li>
      <li>O <b>sensor 2</b> (depois do filtro) mediu <b>${sup(s2)} A</b>. É a ondulação que passou para o eletrolisador.</li>
      <li>Razão = sensor 2 ÷ sensor 1 = ${sup(s2)} ÷ ${sup(s1)} = <b>${sup(razao, 3)}</b>. Quanto menor, melhor o filtro. Perto de 1, ele quase não atua; acima de 1, ele piora o ripple.</li>
      <li>Na instalação, com o filtro novo, o módulo guardou a razão de referência <b>${sup(rCal, 3)}</b>. Na curva do modelo (a mesma conta do Python), a razão ${sup(razao, 3)} corresponde a uma capacitância de <b>${pc(est)}</b> da original.</li>
      <li>Verificação com o valor "real" dos controles: ${pc(S.c, 1)}. Erro da estimativa: <b>${erro >= 0 ? "+" : ""}${fmt2(erro, 2)} pontos percentuais</b>${S.ruido > 0 ? ", causado pelo ruído das leituras" : ""}.</li>`;
    const situacao = est <= P.c_troca ? "troca recomendada" : est <= P.c_aviso ? "aviso de desgaste" : "filtro normal";
    res.className = "resumo " + (naoConfia ? "perigo" : est <= P.c_troca ? "perigo" : est <= P.c_aviso ? "aviso" : "ok");
    res.innerHTML = naoConfia
      ? `Razão acima de 1: o filtro está piorando o ripple, e nessa região a estimativa não é confiável (a mesma razão pode vir de duas capacitâncias). Troque o filtro.`
      : `Capacitância estimada: <b>${pc(est)}</b> da original (limite de aviso ${pc(P.c_aviso, 0)}, de troca ${pc(P.c_troca, 0)}). Situação: <b>${situacao}</b>.`;
  }

  /* ---------------------------------------------------------------- conferência: site x Python x livro */
  function indiceGrade(valores, alvo) {
    let m = 0;
    valores.forEach((v, i) => { if (Math.abs(v - alvo) < Math.abs(valores[m] - alvo)) m = i; });
    return m;
  }

  function conferencia(r) {
    $("fontePy").textContent = FONTE_PY;
    const i = indiceGrade(GRADE.c_rel, S.c), j = indiceGrade(GRADE.p_pu, S.p);
    const py = (k) => GRADE.valores[k][i][j];
    const pt = r.pt;
    const linhas_ = [];
    const add = (nome, site, python, livro, fmt, nota) => linhas_.push({ nome, site, python, livro, fmt, nota });
    add("Ripple sem filtro (pico a pico)", r.semPP, py("sem_pp"), M.livroRipplePP(P, pt), (v) => pc(v, 3), "livro: ΔI = V(1−D) ÷ (L·f), do buck ideal");
    if (S.c > 0) {
      add("Ripple antes do filtro", r.antesPP, py("antes_pp"), M.livroRipplePP(P, pt), (v) => pc(v, 3), "livro: o mesmo buck ideal");
      add("Atenuação do filtro (razão sensor 2 ÷ sensor 1)", r.razao, py("razao"), M.livroAtenuacao(P, S.c), (v) => sup(v, 5), "livro: divisor de impedâncias em números reais");
      add("Ripple depois do filtro", r.depoisPP, py("depois_pp"), M.livroRippleDepoisPP(P, pt, S.c), (v) => pc(v, 3), "livro: ripple do buck × atenuação (só a fundamental)");
      add("Capacitância estimada pelos sensores (sem ruído)", r.cEst, py("c_est"), S.c, (v) => pc(v, 3), "livro: o valor real do controle (deveria voltar igual)");
    }
    add("Sensor 1, corrente de 10 kHz", r.s1, py("s1_a"), null, (v) => sup(v, 4) + " A", "");
    add("Sensor 2, corrente de 10 kHz", r.s2, py("s2_a"), null, (v) => sup(v, 4) + " A", "");
    let maxRel = 0;
    const cab = '<tr><th>Grandeza</th><th>Cálculo do site</th><th>Python</th><th>Fórmula do livro</th><th>Site − Python</th><th>Livro − site</th></tr>';
    const corpo = linhas_.map((l) => {
      const dPy = l.site - l.python, rel = Math.abs(dPy) / (Math.abs(l.python) || 1);
      maxRel = Math.max(maxRel, rel);
      const dLv = l.livro == null ? null : l.livro - l.site, relL = l.livro == null ? null : Math.abs(dLv) / (Math.abs(l.site) || 1);
      return `<tr><td>${l.nome}${l.nota ? `<small>${l.nota}</small>` : ""}</td><td>${l.fmt(l.site)}</td><td>${l.fmt(l.python)}</td><td>${l.livro == null ? "-" : l.fmt(l.livro)}</td>
        <td class="${rel < 1e-6 ? "bom" : "ruim"}">${rel < 1e-12 ? "0" : fmt2(rel * 100, 6) + "%"}</td>
        <td>${relL == null ? "-" : fmt2(relL * 100, 2) + "%"}</td></tr>`;
    }).join("");
    $("tabConf").innerHTML = cab + corpo;
    const ok = maxRel < 1e-6;
    $("vereditoConf").className = "resumo " + (ok ? "ok" : "perigo");
    $("vereditoConf").innerHTML = ok
      ? `<b>O site e o Python concordam</b> (maior diferença relativa: ${maxRel < 1e-12 ? "abaixo de 0,0000000001%" : fmt2(maxRel * 100, 8) + "%"}). A fórmula do livro é uma aproximação mais simples, por isso difere um pouco; a diferença mostra o que ela deixa de fora (por exemplo, as harmônicas acima de 10 kHz no ripple depois do filtro).`
      : `<b>Atenção:</b> o site e o Python divergem em ${fmt2(maxRel * 100, 6)}%. Rode <code>python -m pytest testes/test_n_laboratorio.py</code> e <code>python -m simulacao.exportar_laboratorio</code>.`;
  }

  /* ---------------------------------------------------------------- desenho completo */
  function desenhar() {
    if (estado.parte !== "lab") return;
    lerControles();
    const r = M.calcular(P, S.c, S.p);
    circuito();
    faixa(r);
    $("lAntes").textContent = pc(r.antesPP);
    $("lDepois").textContent = pc(r.depoisPP);
    $("lDepois").style.color = r.depoisPP >= P.limite_dano_pp ? css("--perigo") : "";
    $("lDepoisNota").textContent = `limite de dano: ${pc(P.limite_dano_pp, 0)} · sem filtro: ${pc(r.semPP)}`;
    $("lIdc").textContent = `${fmt2(r.iDc, 0)} A`;
    $("lIdcNota").textContent = `${fmt2(S.p * 100, 0)}% da potência do módulo, tensão do stack ${fmt2(r.pt.vSaida, 0)} V`;
    $("lFres").textContent = S.c > 0 ? `${fmt2(M.freqRessonancia(P, S.c) / 1000, 1)} kHz` : "sem filtro";
    graficos(r); passos(r); conferencia(r);
  }

  document.querySelectorAll('input[name="sit"]').forEach((e) => (e.onchange = () => {
    if (e.value === "velho" && Number($("rC").value) >= 100) $("rC").value = Math.round(P.c_envelhecido * 100);
    desenhar();
  }));
  ["rC", "rP", "rR"].forEach((id) => ($(id).oninput = desenhar));
  $("btnSorteio").onclick = () => { S.semente = (S.semente * 1103515245 + 12345) >>> 0; desenhar(); };
  document.querySelectorAll("[data-ex]").forEach((b) => (b.onclick = () => {
    const ex = b.dataset.ex;
    const set = (sit, c, p) => { document.querySelector(`input[name="sit"][value="${sit}"]`).checked = true; if (c != null) $("rC").value = c; $("rP").value = p; desenhar(); };
    if (ex === "novo") set("novo", 100, 100);
    else if (ex === "limite") set("velho", Math.round(P.c_troca * 100), 55);
    else set("velho", 22, 20);
  }));
  window.addEventListener("resize", () => { if (estado.parte === "lab") desenhar(); });

  // atalho para a demonstração: index.html#lab&sit=velho&c=22&p=20&r=1
  (function () {
    const q = (n) => (new RegExp("[&#]" + n + "=([0-9a-z.]+)").exec(location.hash) || [])[1];
    if (q("sit")) { const e = document.querySelector(`input[name="sit"][value="${q("sit")}"]`); if (e) e.checked = true; }
    if (q("c")) $("rC").value = q("c");
    if (q("p")) $("rP").value = q("p");
    if (q("r")) $("rR").value = q("r");
  })();

  /* ---------------------------------------------------------------- começo: hash decide a parte */
  const h = (location.hash.match(/^#(planta|lab|monitor)/) || [])[1];
  irPara(h || (/dia=|tela=/.test(location.hash) ? "monitor" : "planta"), false);
  // o app.js já trata dia= e tela=; se o hash pede tela do monitor, garante que as abas reflitam isso
  window.addEventListener("hashchange", () => { const m = (location.hash.match(/^#(planta|lab|monitor)/) || [])[1]; if (m) irPara(m, false); });
})();
