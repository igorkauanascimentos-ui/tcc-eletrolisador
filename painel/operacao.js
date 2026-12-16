"use strict";
const API = "http://127.0.0.1:8000";
const SD = "sem dado";

// tag, nome real do sensor em /sensores (clp/servidor.py, SENSORES_LIDOS), rótulo, unidade, casas decimais
const SENSORES = [
  ["IRR-101", "potencia_solar", "Irradiância (potência solar)", "kW", 0],
  ["TIT-201", "temperatura_pilha", "Temperatura da pilha", "°C", 1],
  ["PIT-301", "pressao", "Pressão", "bar", 2],
  ["AIT-401", "condutividade", "Condutividade da água", "µS/cm", 2],
  ["AIT-402", "pureza_h2_o2", "Detector de hidrogênio (H2 no O2)", "%", 2],
  ["FIT-501", "vazao_h2", "Vazão de H2", "kg/h", 2],
  ["IT-A", "corrente_A", "Corrente da pilha A", "A", 0],
  ["IT-BC", "corrente_BC", "Corrente da pilha BC", "A", 0],
  ["TIT-901", "temperatura_ar", "Temperatura do ar", "°C", 1],
  ["MIT-902", "umidade_ar", "Umidade do ar", "%", 1],
  ["FD-1", null, "Detector de chama", "", 0],
];
const PILHAS = [["A", "Pilha A", "carga_A", "clp_carga_aplicada"], ["BC", "Pilha BC", "carga_BC", "clp_carga_aplicada_bc"]];

const nf = (x, d) => Number(x).toLocaleString("pt-BR", { minimumFractionDigits: d, maximumFractionDigits: d });
const el = (id) => document.getElementById(id);

async function pegar(caminho) {
  const r = await fetch(API + caminho, { cache: "no-store" });
  if (!r.ok) throw new Error(caminho + " " + r.status);
  return r.json();
}
function novo(tag, classe, texto) {
  const e = document.createElement(tag);
  if (classe) e.className = classe;
  if (texto !== undefined) e.textContent = texto;
  return e;
}
function led(estado) { return novo("span", "led " + (estado || "")); }
function limpar(e) { while (e.firstChild) e.removeChild(e.firstChild); }
function horaLocal(d) { return d.toLocaleTimeString("pt-BR"); }

function par(rotulo, valor, classe) {
  const d = novo("div", "par");
  d.appendChild(novo("span", "r", rotulo));
  d.appendChild(novo("span", "v " + (classe || ""), valor));
  return d;
}

function chip(online) {
  el("chip-led").className = "led " + (online ? "ok" : "erro");
  el("chip-txt").textContent = online ? "Online" : "sem conexão";
}

function semConexao() {
  chip(false);
  el("atualizado").textContent = SD;
  const s = el("situacao"); s.textContent = SD; s.className = "situacao";
  const tb = el("tab-sensores"); limpar(tb);
  for (const [tag, , rot] of SENSORES) {
    const tr = novo("tr");
    tr.appendChild(novo("td", "tag", tag)); tr.appendChild(novo("td", "", rot));
    tr.appendChild(novo("td", "valor sd", SD)); tr.appendChild(novo("td", "sd", SD)); tr.appendChild(novo("td", "sd", SD));
    tb.appendChild(tr);
  }
  const an = el("analise"); limpar(an); an.appendChild(novo("li", "vazio", SD));
  for (const [id, nome] of PILHAS) {
    const c = el("dec-" + id); limpar(c);
    c.appendChild(novo("h3", "", nome));
    for (const r of ["Carga escolhida", "Estado", "Justificativa", "CLP aplicou"]) c.appendChild(par(r, SD, "texto sd"));
  }
  const sa = el("saude"); limpar(sa);
  for (const [, nome] of PILHAS) {
    const c = novo("div", "cartao"); c.appendChild(novo("h3", "", nome));
    for (const r of ["Desgaste acumulado", "Horas em operação", "Partidas", "% do limite"]) c.appendChild(par(r, SD, "sd"));
    sa.appendChild(c);
  }
  const cc = el("clp-compacto"); limpar(cc);
  for (const [tag, , , ] of SENSORES) {
    const d = novo("div"); d.appendChild(novo("span", "n", tag)); d.appendChild(novo("span", "mono sd", SD)); cc.appendChild(d);
  }
  el("clp-hora").textContent = SD;
  el("clp-wd").textContent = SD;
}

function desenharSensores(sens, hora) {
  const valores = sens.valores || {}, falhas = sens.falhas || [];
  const tb = el("tab-sensores"); limpar(tb);
  const cc = el("clp-compacto"); limpar(cc);
  for (const [tag, nome, rot, un, dec] of SENSORES) {
    const tr = novo("tr");
    tr.appendChild(novo("td", "tag", tag));
    tr.appendChild(novo("td", "", rot));
    const v = nome ? valores[nome] : undefined;
    const temValor = v !== undefined && v !== null && !falhas.includes(nome);
    const tdv = novo("td", "valor" + (temValor ? "" : " sd"));
    const q = novo("td");
    const tdh = novo("td", "mono" + (temValor ? "" : " sd"));
    if (!nome) {
      tdv.textContent = SD; q.appendChild(novo("span", "sd", "sem sensor no projeto")); tdh.textContent = SD;
    } else if (temValor) {
      tdv.appendChild(document.createTextNode(nf(v, dec)));
      tdv.appendChild(novo("span", "un", un));
      const w = novo("span", "q"); w.appendChild(led("ok")); w.appendChild(document.createTextNode("OK")); q.appendChild(w);
      tdh.textContent = hora;
    } else {
      tdv.textContent = SD;
      const w = novo("span", "q"); w.appendChild(led(falhas.includes(nome) ? "erro" : ""));
      w.appendChild(document.createTextNode(falhas.includes(nome) ? "FALHA" : SD)); q.appendChild(w);
      tdh.textContent = SD;
    }
    tr.appendChild(tdv); tr.appendChild(q); tr.appendChild(tdh);
    tb.appendChild(tr);

    const d = novo("div"); d.appendChild(novo("span", "n", tag));
    const sp = novo("span", "mono" + (temValor ? "" : " sd"), temValor ? nf(v, dec) + " " + un : SD);
    d.appendChild(sp); cc.appendChild(d);
  }
}

function desenharSituacao(sens) {
  const s = el("situacao"), falhas = sens.falhas || [], sol = (sens.valores || {}).potencia_solar;
  if (falhas.length) { s.textContent = "Falha de sensor: " + falhas.join(", "); s.className = "situacao erro"; }
  else if (typeof sol === "number" && sol < 1) { s.textContent = "Sem sol disponível"; s.className = "situacao alerta"; }
  else if (typeof sol === "number") { s.textContent = "Operação normal"; s.className = "situacao ok"; }
  else { s.textContent = SD; s.className = "situacao"; }
}

const SITUACAO_TXT = { SEM_FALHA: "sem falha", RESTRICAO_CLP: "restrição do CLP", FALHA_SENSOR: "falha de sensor", FALHA_CLP: "CLP fora" };

// Trilha da análise: um registro por hora decidida (o mais recente primeiro), vinda de GET /analise
function desenharAnalise(registros) {
  const ul = el("analise"); limpar(ul);
  if (!Array.isArray(registros) || registros.length === 0) {
    ul.appendChild(novo("li", "vazio", "sem registro de análise nesta sessão")); return;
  }
  for (const ev of registros.slice().reverse()) {
    const li = novo("li");
    li.appendChild(novo("span", "mono", typeof ev.hora === "number" ? String(ev.hora).padStart(2, "0") + " h" : SD));
    li.appendChild(novo("span", "fonte", ev.fonte));
    const sit = SITUACAO_TXT[ev.hipotese] || ev.hipotese;
    li.appendChild(novo("span", "", ev.dado + ". Situação: " + sit + ". Decisão: " + ev.decisao + ". " + ev.resultado + "."));
    ul.appendChild(li);
  }
}

function estadoPilha(dec, carga) {
  if (typeof carga !== "number") return SD;
  if (carga > 0) return "ligada";
  if (dec.acao === "esperar") return "espera";
  return "parada";
}

function desenharDecisao(dec) {
  const pct = (x) => nf(x * 100, 0) + " %";
  for (const [id, nome, campoEsc, campoApl] of PILHAS) {
    const c = el("dec-" + id); limpar(c);
    const h = novo("h3", "", nome);
    const temDec = dec && dec.motivo !== undefined;
    const esc = temDec ? dec[campoEsc] : undefined;
    const est = temDec ? estadoPilha(dec, esc) : SD;
    h.insertBefore(led(est === "ligada" ? "ok" : est === "espera" ? "alerta" : ""), h.firstChild);
    c.appendChild(h);
    c.appendChild(par("Carga escolhida", typeof esc === "number" ? pct(esc) : SD));
    c.appendChild(par("Estado", est));
    c.appendChild(par("Justificativa", temDec ? dec.motivo : SD, "texto"));
    // "CLP aplicou": valor que o CLP respondeu ao pedido (guardado pela API em /ultima_decisao)
    const apl = temDec ? dec[campoApl] : undefined;
    if (typeof apl === "number") {
      const dif = typeof esc === "number" && Math.abs(apl - esc) > 0.0005;
      c.appendChild(par("CLP aplicou", pct(apl) + (dif ? "  CLP ajustou ou recusou" : ""), dif ? "alerta" : ""));
    } else {
      c.appendChild(par("CLP aplicou", SD));
    }
  }
}

function desenharSaude(saude) {
  const sa = el("saude"); limpar(sa);
  for (const [id, nome] of PILHAS) {
    const s = saude && saude[id];
    const c = novo("div", "cartao"); c.appendChild(novo("h3", "", nome));
    if (!s) {
      for (const r of ["Desgaste acumulado", "Horas em operação", "Partidas", "% do limite"]) c.appendChild(par(r, SD, "sd"));
    } else {
      c.appendChild(par("Desgaste acumulado", nf(s.desgaste_v * 1000, 3) + " mV"));
      c.appendChild(par("Horas em operação", nf(s.horas, 1) + " h"));
      c.appendChild(par("Partidas", String(s.partidas)));
      c.appendChild(par("% do limite", typeof s.fracao_vida_usada === "number" ? nf(s.fracao_vida_usada * 100, 3) + " %" : SD));
    }
    sa.appendChild(c);
  }
}

// Módulo de adaptação: perda, alertas (só recomendação) e log da investigação, vindos de GET /adaptacao
function desenharAdaptacao(ad) {
  const pe = el("adp-perda"); limpar(pe);
  const pl = el("adp-alertas"); limpar(pl);
  const lg = el("adp-log"); limpar(lg);
  const dg = el("adp-diag"); limpar(dg);
  if (!ad || !ad.perda) {
    pe.appendChild(par("Perda", SD, "sd")); pl.appendChild(novo("p", "vazio", SD));
    lg.appendChild(novo("li", "vazio", SD)); return;
  }
  const p = ad.perda;
  pe.appendChild(par("Horas medidas", String(p.horas_medidas)));
  pe.appendChild(par("Perda medida", nf(p.perda_kg, 2) + " kg de H2"));
  pe.appendChild(par("Perda como fração da teórica", p.fracao === null ? SD : nf(p.fracao * 100, 2) + " %"));
  pe.appendChild(par("Perda em R$ por mês (estimativa)", "R$ " + nf(p.perda_r_mes, 0), "texto"));
  pe.appendChild(par("Premissa", p.premissa_mes, "texto"));
  for (const s of (ad.ausentes || [])) pe.appendChild(par("Sensor " + s, "sensor não instalado", "alerta"));

  if (!ad.alertas || ad.alertas.length === 0) {
    pl.appendChild(novo("p", "vazio", "nenhum alerta: nenhuma hipótese plausível ou confirmada"));
  }
  for (const h of (ad.alertas || [])) {
    const c = novo("div", "cartao");
    c.appendChild(novo("h3", "", h.nome + " (" + h.status + ")"));
    c.appendChild(par("Observado", h.evidencia, "texto"));
    c.appendChild(par("O que confirmaria ou descartaria", h.confirmaria || SD, "texto"));
    c.appendChild(par("Medição sugerida", h.medida || SD, "texto"));
    c.appendChild(par("Custo aproximado", h.custo, "texto"));
    for (const f of (h.fontes_detalhe || [])) {
      c.appendChild(par("Fonte (acesso " + f.acesso + ", ano " + f.ano + ")", f.titulo + " " + f.url, "texto"));
    }
    pl.appendChild(c);
  }
  if (ad.diagnostico) {
    const d = ad.diagnostico;
    dg.appendChild(par("Decisão recomendada", d.tipo_principal, "texto"));
    dg.appendChild(par("Fator de produção aprendido (medido / teórico)", d.fator_producao === null ? SD : nf(d.fator_producao * 100, 1) + " %"));
    for (const r of (d.recomendacoes || [])) dg.appendChild(par(r.tipo, r.problema + ". " + r.motivo, "texto"));
  }
  if (ad.ramos) {
    const liga = Object.entries(ad.ramos.ligado).map(([f, v]) => f + " Hz: " + (v ? "ligado" : "desligado")).join("; ");
    dg.appendChild(par("Ramos de correção de ripple", liga, "texto"));
  }
  for (const pso of (ad.passos || [])) {
    const li = novo("li");
    li.appendChild(novo("span", "mono", String(pso.passo)));
    li.appendChild(novo("span", "", pso.texto));
    lg.appendChild(li);
  }
}

let ocupado = false;
async function atualizar() {
  if (ocupado) return;
  ocupado = true;
  try {
    await pegar("/oi");
    const [sens, dec, saude, analise, adp] = await Promise.all([pegar("/sensores"), pegar("/ultima_decisao"), pegar("/saude"), pegar("/analise?n=20"), pegar("/adaptacao")]);
    const hora = horaLocal(new Date());
    chip(true);
    el("atualizado").textContent = hora;
    el("clp-hora").textContent = hora;
    el("clp-wd").textContent = SD;
    desenharSensores(sens, hora);
    desenharSituacao(sens);
    desenharAnalise(analise);
    desenharDecisao(dec);
    desenharSaude(saude);
    desenharAdaptacao(adp);
  } catch (e) {
    semConexao();
  } finally {
    ocupado = false;
  }
}
semConexao();
atualizar();
setInterval(atualizar, 2000);
