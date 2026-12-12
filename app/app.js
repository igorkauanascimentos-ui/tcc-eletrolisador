/* Monitor do Eletrolisador: reproduz o ano simulado (dados/ano_simulado.js) como se fosse ao vivo.
   Sem bibliotecas externas. Todos os dados são de simulação; nada foi medido na planta. */
"use strict";

const PACOTE = window.ANO_SIMULADO;
const META = PACOTE.meta;
const MIN_ANO = 365 * 1440;
const NOMES_FILTRO = ["Normal", "Aviso", "Trocar"];
const CLASSE_FILTRO = ["ok", "aviso", "perigo"];

const el = (id) => document.getElementById(id);
const fmt = (v, d = 1) => v.toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (v, d = 1) => fmt(v * 100, d) + "%";
const reais = (v) => "R$ " + Math.round(v).toLocaleString("pt-BR");
const css = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();

const estado = { chave: null, ano: null, t: 0, tocando: true, vel: 1440, tela: "agora", fonte: "sim", http: null, parte: "planta" };

/* ---------------------------------------------------------------- dados */
function carregarAno(chave) {
  estado.chave = chave;
  estado.ano = PACOTE.anos[chave];
  estado.ano.abs = estado.ano.amostras.dia.map((d, i) => d * 1440 + estado.ano.amostras.min[i]);
  estado.t = 0;
  el("barra").max = MIN_ANO - 1;
  el("barra").step = 10;
  el("subtitulo").textContent = META.planta;
}

function indiceAmostra(t) {
  const a = estado.ano.abs;
  let lo = 0, hi = a.length - 1, r = -1;
  while (lo <= hi) {
    const m = (lo + hi) >> 1;
    if (a[m] <= t) { r = m; lo = m + 1; } else hi = m - 1;
  }
  return r;
}

function rotuloTempo(t) {
  const dia = Math.floor(t / 1440), min = Math.floor(t % 1440);
  const d = new Date(2027, 0, 1 + dia);
  const hh = String(Math.floor(min / 60)).padStart(2, "0"), mm = String(min % 60).padStart(2, "0");
  return `${d.toLocaleDateString("pt-BR", { day: "2-digit", month: "short" })}, ${hh}:${mm} (dia ${dia + 1})`;
}
const rotuloDia = (dia) => new Date(2027, 0, 1 + dia).toLocaleDateString("pt-BR", { day: "2-digit", month: "short" });

/* ---------------------------------------------------------------- gráficos */
function preparar(canvas) {
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = parseInt(canvas.getAttribute("height"), 10);
  canvas.width = w * dpr; canvas.height = h * dpr;
  const g = canvas.getContext("2d");
  g.setTransform(dpr, 0, 0, dpr, 0, 0);
  g.clearRect(0, 0, w, h);
  return { g, w, h };
}

function eixos(g, w, h, m, xmin, xmax, ymin, ymax, xfmt, yfmt, ny = 4, nx = 5) {
  g.font = "12px system-ui, sans-serif";
  g.fillStyle = css("--suave"); g.strokeStyle = css("--linha"); g.lineWidth = 1;
  for (let i = 0; i <= ny; i++) {
    const y = m.t + (h - m.t - m.b) * (1 - i / ny);
    g.beginPath(); g.moveTo(m.l, y); g.lineTo(w - m.r, y); g.stroke();
    g.textAlign = "right"; g.fillText(yfmt(ymin + (ymax - ymin) * i / ny), m.l - 6, y + 4);
  }
  g.textAlign = "center";
  for (let i = 0; i <= nx; i++) {
    const x = m.l + (w - m.l - m.r) * i / nx;
    g.fillText(xfmt(xmin + (xmax - xmin) * i / nx), x, h - m.b + 16);
  }
}

function linhas(canvas, o) {
  const { g, w, h } = preparar(canvas);
  const m = { l: 68, r: 22, t: 10, b: 26 };
  const X = (v) => m.l + (w - m.l - m.r) * (v - o.xmin) / (o.xmax - o.xmin || 1);
  const Y = (v) => m.t + (h - m.t - m.b) * (1 - (v - o.ymin) / (o.ymax - o.ymin || 1));
  eixos(g, w, h, m, o.xmin, o.xmax, o.ymin, o.ymax, o.xfmt, o.yfmt);
  for (const r of o.refs || []) {
    g.strokeStyle = css(r.cor); g.setLineDash([5, 4]); g.lineWidth = 1.4;
    g.beginPath(); g.moveTo(m.l, Y(r.y)); g.lineTo(w - m.r, Y(r.y)); g.stroke(); g.setLineDash([]);
  }
  if (o.marca != null) {
    g.strokeStyle = css("--suave"); g.lineWidth = 1;
    g.beginPath(); g.moveTo(X(o.marca), m.t); g.lineTo(X(o.marca), h - m.b); g.stroke();
  }
  for (const s of o.series) {
    if (!s.xs.length) continue;
    g.strokeStyle = css(s.cor); g.lineWidth = 2; g.lineJoin = "round";
    g.beginPath();
    s.xs.forEach((x, i) => (i ? g.lineTo(X(x), Y(s.ys[i])) : g.moveTo(X(x), Y(s.ys[i]))));
    g.stroke();
  }
}

function barras(canvas, xs, ys, o) {
  const { g, w, h } = preparar(canvas);
  const m = { l: 68, r: 22, t: 10, b: 26 };
  const ymax = Math.max(o.ymaxMin || 0, ...ys) * 1.1 || 1;
  eixos(g, w, h, m, 0, 365, 0, ymax, (v) => rotuloDia(Math.min(364, Math.round(v))), o.yfmt);
  const larg = Math.max(1, (w - m.l - m.r) / 365 - 0.5);
  g.fillStyle = css("--s1");
  xs.forEach((d, i) => {
    const x = m.l + (w - m.l - m.r) * d / 365, alt = (h - m.t - m.b) * ys[i] / ymax;
    g.fillRect(x, h - m.b - alt, larg, alt);
  });
}

/* ---------------------------------------------------------------- telas */
function chipFiltro(f) { return `<span class="chip ${CLASSE_FILTRO[f]}">${NOMES_FILTRO[f]}</span>`; }

function renderAgora(s) {
  const lim = META.limites.dano_pp;
  if (!s) {
    el("vAntes").textContent = "-"; el("vDepois").textContent = "-";
    el("vPot").textContent = "0%"; el("vH2").textContent = "0 kg/h de H₂";
    el("vEstado").innerHTML = '<span class="chip neutro">Parado (noite)</span>';
    return;
  }
  el("vAntes").textContent = pct(s.antes);
  el("vDepois").textContent = pct(s.depois);
  el("vDepois").style.color = s.depois >= lim ? css("--perigo") : "";
  el("notaDepois").textContent = `limite de dano: ${pct(lim, 0)}`;
  el("vPot").textContent = pct(s.p, 0);
  el("vH2").textContent = `${fmt(s.h2, 1)} kg/h de H₂`;
  el("vEstado").innerHTML = s.cmd === 2 ? '<span class="chip perigo">Em espera (ripple)</span>'
    : s.cmd === 1 ? '<span class="chip aviso">Modo mínimo</span>' : '<span class="chip ok">Produzindo</span>';
  el("vFiltroResumo").innerHTML = "Filtro: " + chipFiltro(s.filtro);
}

function renderDia(t, idx) {
  const a = estado.ano.amostras, dia = Math.floor(t / 1440);
  const xs = [], antes = [], depois = [];
  let ini = idx;
  while (ini > 0 && a.dia[ini - 1] === dia) ini--;
  for (let i = ini; i >= 0 && i <= idx && a.dia[i] === dia; i++) {
    xs.push(a.min[i] / 60); antes.push(a.antes[i] * 100); depois.push(a.depois[i] * 100);
  }
  const ymax = Math.max(20, Math.ceil(Math.max(...antes, ...depois, 0) / 5) * 5);
  linhas(el("gDia"), {
    xmin: 4, xmax: 19, ymin: 0, ymax, xfmt: (v) => Math.round(v) + " h", yfmt: (v) => Math.round(v) + "%",
    series: [{ xs, ys: antes, cor: "--s1" }, { xs, ys: depois, cor: "--s2" }],
    refs: [{ y: META.limites.dano_pp * 100, cor: "--s3" }], marca: (t % 1440) / 60,
  });
}

function previsaoTroca(diaAtual) {
  const dias = estado.ano.dias.slice(Math.max(0, diaAtual - 59), diaAtual + 1);
  if (dias.length < 15) return "Previsão de troca: reunindo dados";
  const n = dias.length, xs = dias.map((_, i) => i), ys = dias.map((d) => d.c_est);
  const mx = xs.reduce((a, b) => a + b) / n, my = ys.reduce((a, b) => a + b) / n;
  const num = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0), den = xs.reduce((s, x) => s + (x - mx) ** 2, 0);
  const incl = num / den, atual = my + incl * (n - 1 - mx), alvo = META.limites.troca;
  if (atual <= alvo) return "Troca já recomendada";
  if (incl >= -1e-6) return "Previsão de troca: sem queda visível";
  const faltam = (atual - alvo) / -incl;
  return faltam > 3650 ? "Previsão de troca: muito distante" : `Previsão de troca: em cerca de ${Math.round(faltam)} dias`;
}

function renderFiltro(s, t) {
  const dia = Math.min(364, Math.floor(t / 1440)), D = estado.ano.dias[dia];
  const est = s ? s.c_est : (D ? D.c_est : 1), f = s ? s.filtro : (D ? D.filtro : 0);
  el("fEst").textContent = pct(est);
  el("fEstado").innerHTML = chipFiltro(f);
  el("fReal").textContent = D ? pct(D.c_real) : "-";
  el("fPrev").textContent = previsaoTroca(dia);
  const dias = estado.ano.dias.slice(0, dia + 1);
  const baixo = Math.min(0.9, ...estado.ano.dias.map((d) => d.c_real), ...estado.ano.dias.map((d) => d.c_est));
  linhas(el("gFiltro"), {
    xmin: 0, xmax: 365, ymin: Math.floor(baixo * 20) / 20, ymax: 1.02,
    xfmt: (v) => rotuloDia(Math.min(364, Math.round(v))), yfmt: (v) => Math.round(v * 100) + "%",
    series: [{ xs: dias.map((d) => d.dia), ys: dias.map((d) => d.c_est), cor: "--s1" },
             { xs: dias.map((d) => d.dia), ys: dias.map((d) => d.c_real), cor: "--s4" }],
    refs: [{ y: META.limites.aviso, cor: "--s2" }, { y: META.limites.troca, cor: "--s3" }], marca: t / 1440,
  });
}

const TIPO_ALERTA = { aviso: ["aviso", "Aviso"], troca: ["perigo", "Troca"], ripple: ["perigo", "Ripple"],
                      manutencao: ["ok", "Manutenção"], info: ["neutro", "Info"] };

function renderAlertas(t) {
  const lista = estado.ano.alertas.filter((a) => a.dia * 1440 + a.minuto <= t).reverse();
  el("nAlertas").textContent = lista.length > 99 ? "99+" : lista.length || "";
  el("nAlertas").dataset.n = lista.length;
  if (estado.tela !== "alertas") return;
  el("listaAlertas").innerHTML = lista.length ? lista.slice(0, 80).map((a) => {
    const [cl, nome] = TIPO_ALERTA[a.tipo] || ["neutro", a.tipo];
    const hh = String(Math.floor(a.minuto / 60)).padStart(2, "0"), mm = String(a.minuto % 60).padStart(2, "0");
    return `<li><time>${rotuloDia(a.dia)}, ${hh}:${mm}</time><span class="chip ${cl}">${nome}</span><span>${a.mensagem}</span></li>`;
  }).join("") : '<li class="vazio">Nenhum alerta até agora.</li>';
}

function renderHistorico(t) {
  const met = el("selMetrica").value, dia = Math.min(364, Math.floor(t / 1440));
  const D = estado.ano.dias.slice(0, dia + 1);
  const pctMet = met === "ripple_depois_max";
  barras(el("gHist"), D.map((d) => d.dia), D.map((d) => d[met] * (pctMet ? 100 : 1)),
         { yfmt: (v) => fmt(v, pctMet || v < 10 ? 1 : 0) + (pctMet ? "%" : ""), ymaxMin: pctMet ? 12 : 1 });
}

function renderPrejuizo(t) {
  const dia = Math.min(364, Math.floor(t / 1440)), D = estado.ano.dias.slice(0, dia + 1), ult = D[D.length - 1];
  el("pTotal").textContent = reais(ult ? ult.prejuizo_evitado_acum_brl : 0);
  el("pAviso").textContent = reais(ult ? ult.evitado_pelo_aviso_acum_brl : 0);
  const todos = estado.ano.dias;
  const maxv = Math.max(1, ...todos.map((d) => d.prejuizo_evitado_acum_brl), ...todos.map((d) => d.evitado_pelo_aviso_acum_brl));
  const minv = Math.min(0, ...todos.map((d) => d.prejuizo_evitado_acum_brl), ...todos.map((d) => d.evitado_pelo_aviso_acum_brl));
  linhas(el("gPrej"), {
    xmin: 0, xmax: 365, ymin: minv, ymax: maxv, xfmt: (v) => rotuloDia(Math.min(364, Math.round(v))),
    yfmt: (v) => "R$ " + Math.round(v / 1000) + " mil",
    series: [{ xs: D.map((d) => d.dia), ys: D.map((d) => d.prejuizo_evitado_acum_brl), cor: "--s1" },
             { xs: D.map((d) => d.dia), ys: D.map((d) => d.evitado_pelo_aviso_acum_brl), cor: "--s2" }],
    marca: t / 1440,
  });
}

/* Comparação dos dois anos lado a lado (mesmo relógio para os dois) */
function renderComparar(t) {
  const dia = Math.min(364, Math.floor(t / 1440)), lim = META.limites;
  const chaves = Object.keys(PACOTE.anos);
  chaves.slice(0, 2).forEach((k, i) => {
    const A = PACOTE.anos[k], D = A.dias.slice(0, dia + 1), xs = D.map((d) => d.dia);
    el("cmpTitulo" + i).textContent = A.rotulo;
    const baixo = Math.min(0.9, ...A.dias.map((d) => d.c_real));
    linhas(el("cmpFiltro" + i), {
      xmin: 0, xmax: 365, ymin: Math.floor(baixo * 20) / 20, ymax: 1.02,
      xfmt: (v) => rotuloDia(Math.min(364, Math.round(v))), yfmt: (v) => Math.round(v * 100) + "%",
      series: [{ xs, ys: D.map((d) => d.c_est), cor: "--s1" }, { xs, ys: D.map((d) => d.c_real), cor: "--s4" }],
      refs: [{ y: lim.aviso, cor: "--s2" }, { y: lim.troca, cor: "--s3" }], marca: t / 1440,
    });
    linhas(el("cmpRipple" + i), {
      xmin: 0, xmax: 365, ymin: 0, ymax: 0.2,
      xfmt: (v) => rotuloDia(Math.min(364, Math.round(v))), yfmt: (v) => Math.round(v * 100) + "%",
      series: [{ xs, ys: D.map((d) => d.ripple_depois_max), cor: "--s2" }],
      refs: [{ y: lim.dano_pp, cor: "--s3" }], marca: t / 1440,
    });
    const al = A.alertas.filter((a) => a.tipo !== "ripple");
    const dAv = al.find((a) => a.tipo === "aviso"), dTr = al.find((a) => a.tipo === "troca"), dMa = al.find((a) => a.tipo === "manutencao");
    const todos = A.dias, ate = D;
    const soma = (arr, f) => arr.reduce((s, d) => s + d[f], 0);
    const linha = (nome, v) => `<tr><th>${nome}</th><td>${v}</td></tr>`;
    el("cmpTab" + i).innerHTML =
      linha("Aviso do filtro", dAv ? "dia " + (dAv.dia + 1) : "nenhum") +
      linha("Troca recomendada", dTr ? "dia " + (dTr.dia + 1) : "nenhuma") +
      linha("Filtro trocado", dMa ? "dia " + (dMa.dia + 1) : "nunca") +
      linha("Capacitância estimada hoje", ate.length ? pct(ate[ate.length - 1].c_est) : "-") +
      linha("Horas em espera até hoje", fmt(soma(ate, "horas_espera"), 1) + " h") +
      linha("Hidrogênio perdido até hoje", Math.round(soma(ate, "h2_perdido_kg")).toLocaleString("pt-BR") + " kg") +
      linha("Prejuízo evitado até hoje", ate.length ? reais(ate[ate.length - 1].prejuizo_evitado_acum_brl) : "R$ 0") +
      linha("Maior ripple depois do filtro (ano todo)", pct(Math.max(...todos.map((d) => d.ripple_depois_max)), 1));
  });
}

function render() {
  const t = estado.t;
  el("relogio").textContent = rotuloTempo(t);
  el("barra").value = t;
  if (estado.fonte === "http") return;
  const idx = indiceAmostra(t), a = estado.ano.amostras;
  const vivo = idx >= 0 && t - estado.ano.abs[idx] <= 15 && a.dia[idx] === Math.floor(t / 1440);
  const s = vivo ? { p: a.p[idx], antes: a.antes[idx], depois: a.depois[idx], c_est: a.c_est[idx], filtro: a.filtro[idx], cmd: a.cmd[idx], h2: a.h2[idx] } : null;
  renderAlertas(t);
  if (estado.tela === "agora") { renderAgora(s); renderDia(t, Math.max(idx, 0)); }
  else if (estado.tela === "filtro") renderFiltro(s, t);
  else if (estado.tela === "historico") renderHistorico(t);
  else if (estado.tela === "prejuizo") renderPrejuizo(t);
  else if (estado.tela === "comparar") renderComparar(t);
}

/* ---------------------------------------------------------------- fonte ao vivo (HTTP) */
async function buscarUltimo() {
  try {
    const r = await fetch("ultimo.json", { cache: "no-store" });
    const j = await r.json();
    renderAgora({ p: j.p ?? 0, antes: j.antes_pp, depois: j.depois_pp, c_est: j.c_est, filtro: ["ok", "aviso", "troca"].indexOf(j.filtro), cmd: ["normal", "minimo", "espera"].indexOf(j.cmd), h2: j.h2 ?? 0 });
    el("relogio").textContent = "ao vivo: " + new Date().toLocaleTimeString("pt-BR");
    el("chipSimulado").textContent = "AO VIVO (HTTP)";
  } catch (e) {
    el("relogio").textContent = "sem resposta de ultimo.json";
  }
}

/* ---------------------------------------------------------------- laço e eventos */
let ultimo = performance.now();
function quadro(agora) {
  const dt = (agora - ultimo) / 1000; ultimo = agora;
  if (estado.fonte === "sim" && estado.tocando && estado.parte === "monitor") {
    estado.t += estado.vel * dt;
    if (estado.t >= MIN_ANO) estado.t = 0;
    render();
  }
  requestAnimationFrame(quadro);
}

function iniciar() {
  const sel = el("selAno");
  Object.keys(PACOTE.anos).forEach((k) => sel.add(new Option(PACOTE.anos[k].rotulo, k)));
  carregarAno(Object.keys(PACOTE.anos)[0]);
  sel.onchange = () => { carregarAno(sel.value); render(); };
  el("btnPlay").onclick = () => { estado.tocando = !estado.tocando; el("btnPlay").textContent = estado.tocando ? "Pausar" : "Reproduzir"; };
  el("selVel").onchange = (e) => (estado.vel = Number(e.target.value));
  estado.vel = Number(el("selVel").value);
  el("barra").oninput = (e) => { estado.t = Number(e.target.value); render(); };
  el("selMetrica").onchange = render;
  el("selFonte").onchange = (e) => {
    estado.fonte = e.target.value;
    clearInterval(estado.http);
    if (estado.fonte === "http") { buscarUltimo(); estado.http = setInterval(buscarUltimo, 2000); }
    else { el("chipSimulado").textContent = "DADOS SIMULADOS"; render(); }
  };
  document.querySelectorAll(".abas button").forEach((b) => (b.onclick = () => {
    document.querySelectorAll(".abas button").forEach((x) => x.classList.toggle("ativa", x === b));
    estado.tela = b.dataset.tela;
    document.querySelectorAll(".tela").forEach((x) => x.classList.toggle("ativa", x.id === "tela-" + estado.tela));
    render();
  }));
  window.addEventListener("resize", render);
  // acesso direto para testes e para a demonstração: app/index.html#dia=283
  const m = /dia=(\d+)/.exec(location.hash);
  if (m) { estado.t = Number(m[1]) * 1440 + 12 * 60; estado.tocando = false; el("btnPlay").textContent = "Reproduzir"; }
  const tela = /tela=(\w+)/.exec(location.hash);
  if (tela) document.querySelector(`.abas button[data-tela="${tela[1]}"]`)?.click();
  render();
  requestAnimationFrame(quadro);
}
iniciar();
