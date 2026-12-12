import * as THREE from "three";

const $ = (id) => document.getElementById(id);
const NOS = [
  { id: "planta", nome: "Planta", papel: "sol, pilhas e hidrogênio" },
  { id: "CLP", nome: "CLP", papel: "confere e aplica os pedidos" },
  { id: "API", nome: "Controlador", papel: "decide (API)" },
  { id: "painel", nome: "Painel", papel: "mostra o resultado" },
];

const estado = {
  dados: null,
  hora: 0,            // índice da hora mostrada (0 a 23)
  rodando: false,
  timer: null,
  noEscolhido: null,
  msgEscolhida: null,
  cena: null,
};

const fmt = (x, casas = 1) => (x === null || x === undefined ? "–" : Number(x).toLocaleString("pt-BR", { maximumFractionDigits: casas, minimumFractionDigits: casas }));
const pct = (x) => `${fmt(x * 100, 0)}%`;

// ---------- carregamento ----------
async function carregar(arquivo) {
  pausar();
  const resposta = await fetch(arquivo, { cache: "no-store" });
  estado.dados = await resposta.json();
  estado.hora = 0;
  const d = estado.dados;
  $("subtitulo").textContent = `${d.cenario} · dia ${d.dia} · gerado em ${d.gerado_em}`;
  const chip = $("chip-fonte");
  chip.className = d.falha_injetada ? "chip aviso" : "chip";
  chip.textContent = d.falha_injetada ? "falha injetada (API fora às 12h e 13h)" : "dados reais, em replay";
  preencherRestricoes();
  preencherTabela();
  desenharGrafico();
  renderizarTudo();
}

// ---------- restrições ----------
function preencherRestricoes() {
  const corpo = $("corpo-restricoes");
  corpo.innerHTML = "";
  for (const p of estado.dados.parametros) {
    const est = /ESTIMATIVA|premissa/i.test(p.fonte);
    const linha = document.createElement("tr");
    linha.innerHTML = `<td>${p.nome}${est ? ' <span class="badge-est">estimativa</span>' : ""}</td>
      <td>${typeof p.valor === "number" ? fmt(p.valor, 2) : p.valor}</td><td>${p.unidade}</td><td>${p.fonte}</td>`;
    corpo.appendChild(linha);
  }
}

// ---------- tabela e gráfico ----------
function preencherTabela() {
  const corpo = $("corpo-tabela");
  corpo.innerHTML = "";
  estado.dados.horas.forEach((h, i) => {
    const tr = document.createElement("tr");
    tr.dataset.i = i;
    tr.innerHTML = `<td>${String(h.hora).padStart(2, "0")}h</td><td>${fmt(h.sol_kw, 0)}</td>
      <td>${h.acao}</td><td>${pct(h.carga_A)}</td><td>${pct(h.carga_BC)}</td>
      <td>${h.aceito ? "aceitou" : "não aceitou"}</td><td>${fmt(h.consumo_kw, 0)}</td><td>${fmt(h.h2_kg_h, 2)}</td>`;
    corpo.appendChild(tr);
  });
}

function desenharGrafico() {
  const svg = $("grafico");
  const horas = estado.dados.horas;
  const maxY = Math.max(...horas.map((h) => Math.max(h.sol_kw, h.consumo_kw))) * 1.1 || 1;
  const x = (i) => 30 + (i / 23) * 760;
  const y = (v) => 200 - (v / maxY) * 180;
  const linha = (campo) => horas.map((h, i) => `${x(i)},${y(h[campo])}`).join(" ");
  svg.innerHTML = `
    <line x1="30" y1="200" x2="790" y2="200" stroke="currentColor" opacity="0.2"/>
    <polyline points="${linha("sol_kw")}" fill="none" stroke="#f0b043" stroke-width="2.5"/>
    <polyline points="${linha("consumo_kw")}" fill="none" stroke="#1f8a70" stroke-width="2.5"/>
    <line id="marca-hora" x1="30" y1="10" x2="30" y2="200" stroke="#2d6cdf" stroke-dasharray="4 3"/>
    <text x="34" y="18" font-size="12" fill="#f0b043">sol medido (kW)</text>
    <text x="180" y="18" font-size="12" fill="#1f8a70">consumo da planta (kW)</text>`;
}

// ---------- malha (canal) ----------
const POS = {
  planta: { x: 150, y: 90, cor: "#f0b043", titulo: "Planta", sub: "sol, pilhas e hidrogênio" },
  CLP: { x: 750, y: 90, cor: "#2d6cdf", titulo: "CLP", sub: "confere e aplica os pedidos" },
  ESP32: { x: 150, y: 330, cor: "#1f8a70", titulo: "ESP32 (Wokwi)", sub: "pede a decisão pela internet" },
  dados: { x: 750, y: 330, cor: "#7c5cbf", titulo: "Dados", sub: "fontes públicas com código" },
};
const CENTRO = { x: 450, y: 210, titulo: "Controlador", sub: "API · decide a cada hora" };
const CAIXA = { w: 210, h: 92 };
const NOS_TELA = ["planta", "CLP", "API", "ESP32", "dados"];

function desenharMalha() {
  const svg = $("malha");
  const ids = { planta: "planta", CLP: "CLP", ESP32: "ESP32", dados: "dados" };
  let html = `<defs><filter id="sombra" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="2" stdDeviation="3" flood-opacity="0.18"/></filter></defs>`;
  // canais: do centro até cada peça
  const canais = [
    { id: "c-planta", de: "planta", ate: CENTRO },
    { id: "c-clp", de: "CLP", ate: CENTRO },
    { id: "c-esp", de: "ESP32", ate: CENTRO },
    { id: "c-dados", de: "dados", ate: CENTRO },
  ];
  for (const c of canais) {
    const p = POS[c.de];
    const x1 = p.x, y1 = p.y, x2 = CENTRO.x, y2 = CENTRO.y;
    const mx = (x1 + x2) / 2;
    const d = `M${x1},${y1} C${mx},${y1} ${mx},${y2} ${x2},${y2}`;
    const tracejado = c.de === "ESP32" ? ' stroke-dasharray="6 5"' : "";
    html += `<path id="${c.id}" d="${d}" fill="none" stroke="${p.cor}" stroke-width="3" opacity="0.8"${tracejado}/>`;
    html += `<text id="rot-${c.id}" x="${(x1 + x2) / 2}" y="${(y1 + y2) / 2 - 8}" text-anchor="middle" font-size="12" fill="var(--suave)"></text>`;
  }
  // centro
  html += `<g id="no-API" class="no-malha" data-no="API" style="cursor:pointer" filter="url(#sombra)">
    <rect x="${CENTRO.x - CAIXA.w / 2}" y="${CENTRO.y - CAIXA.h / 2}" width="${CAIXA.w}" height="${CAIXA.h}" rx="14" fill="var(--cartao)" stroke="#f6b93b" stroke-width="3"/>
    <image href="logo.svg" x="${CENTRO.x - CAIXA.w / 2 + 10}" y="${CENTRO.y - 22}" width="44" height="44"/>
    <text x="${CENTRO.x - CAIXA.w / 2 + 62}" y="${CENTRO.y - 6}" font-size="15" font-weight="700" fill="var(--texto)">${CENTRO.titulo}</text>
    <text x="${CENTRO.x - CAIXA.w / 2 + 62}" y="${CENTRO.y + 12}" font-size="11" fill="var(--suave)">${CENTRO.sub}</text>
    <text id="cont-API" x="${CENTRO.x}" y="${CENTRO.y + 34}" text-anchor="middle" font-size="11" fill="var(--suave)"></text></g>`;
  for (const nome of Object.keys(POS)) {
    const p = POS[nome];
    const key = nome;
    html += `<g class="no-malha" data-no="${key}" style="cursor:pointer" filter="url(#sombra)">
      <rect x="${p.x - CAIXA.w / 2}" y="${p.y - CAIXA.h / 2}" width="${CAIXA.w}" height="${CAIXA.h}" rx="14" fill="var(--cartao)" stroke="${p.cor}" stroke-width="2.5"/>
      <rect x="${p.x - CAIXA.w / 2}" y="${p.y - CAIXA.h / 2}" width="8" height="${CAIXA.h}" rx="4" fill="${p.cor}"/>
      <text x="${p.x - CAIXA.w / 2 + 20}" y="${p.y - 8}" font-size="15" font-weight="700" fill="var(--texto)">${p.titulo}</text>
      <text x="${p.x - CAIXA.w / 2 + 20}" y="${p.y + 10}" font-size="11" fill="var(--suave)">${p.sub}</text>
      <text id="cont-${key}" x="${p.x - CAIXA.w / 2 + 20}" y="${p.y + 30}" font-size="11" fill="${p.cor}"></text></g>`;
  }
  html += `<g id="pulsos"></g>`;
  svg.innerHTML = html;
  svg.querySelectorAll(".no-malha").forEach((g) => g.addEventListener("click", () => {
    estado.noEscolhido = g.dataset.no;
    estado.msgEscolhida = null;
    renderizarCanal();
  }));
}

function mensagensDoNo(no) {
  const msgs = mensagensAteAgora();
  if (no === "API") return msgs.filter((m) => m.de === "API" || m.para === "API" || (m.de === "CLP" && m.para === "API"));
  if (no === "dados") return [];
  if (no === "ESP32") return [];
  return msgs.filter((m) => m.de === no || m.para === no);
}

function pulsarCanais() {
  const pulsos = $("pulsos");
  if (!pulsos) return;
  pulsos.innerHTML = "";
  const atuais = estado.dados.mensagens.filter((m) => m.hora === estado.dados.horas[estado.hora].hora);
  const pares = new Set();
  for (const m of atuais) {
    if (m.de === "planta" || m.para === "planta") pares.add("c-planta");
    if (m.de === "CLP" || m.para === "CLP") pares.add("c-clp");
  }
  for (const id of pares) {
    const caminho = document.getElementById(id);
    if (!caminho) continue;
    const bola = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    bola.setAttribute("r", "6");
    bola.setAttribute("fill", "#f6b93b");
    const anim = document.createElementNS("http://www.w3.org/2000/svg", "animateMotion");
    anim.setAttribute("dur", "1.4s");
    anim.setAttribute("fill", "freeze");
    anim.setAttribute("path", caminho.getAttribute("d"));
    bola.appendChild(anim);
    pulsos.appendChild(bola);
  }
  // contadores
  const ate = mensagensAteAgora();
  const cont = (no) => ate.filter((m) => m.de === no || m.para === no).length;
  for (const no of ["planta", "CLP", "dados", "ESP32"]) {
    const t = document.getElementById(`cont-${no}`);
    if (t) t.textContent = no === "ESP32" ? "teste no Wokwi (captura)" : no === "dados" ? `${estado.dados.arquivos_de_entrada.length} arquivos com código` : `${cont(no)} mensagens`;
  }
  const api = document.getElementById("cont-API");
  if (api) api.textContent = `${ate.filter((m) => m.de === "API" || m.para === "API").length} mensagens`;
  const rot = { "c-planta": "sol / carga", "c-clp": "pedido / resposta", "c-esp": "teste", "c-dados": "entrada" };
  for (const id of Object.keys(rot)) { const t = document.getElementById(`rot-${id}`); if (t) t.textContent = rot[id]; }
}

function renderizarCanal() {
  if (!$("malha").firstChild) desenharMalha();
  pulsarCanais();
  const tela = $("tela-peca");
  const no = estado.noEscolhido;
  if (!no) {
    tela.innerHTML = '<div class="explica">Clique numa peça na malha acima para ver a tela dela.</div>';
    return;
  }
  if (no === "ESP32") {
    tela.innerHTML = `<h2>ESP32 (Wokwi): monitor serial</h2>
      <p class="explica">Captura do último teste. A placa rodou no simulador do Wokwi e pediu a decisão à API pela internet.</p>
      <pre style="background:#0b1118;color:#cfe8dd;padding:12px;border-radius:8px;font-size:12.5px;white-space:pre-wrap">${estado.dados.captura_esp32}</pre>`;
    return;
  }
  if (no === "dados") {
    const linhas = estado.dados.arquivos_de_entrada.map((a) => `<tr><td>${a.arquivo}</td><td style="font-size:11px;word-break:break-all">${a.sha256}</td><td>${a.bytes.toLocaleString("pt-BR")} bytes</td></tr>`).join("");
    tela.innerHTML = `<h2>Dados de entrada (ONS, CCEE, Open-Meteo)</h2>
      <p class="explica">Cada arquivo tem uma impressão digital (SHA-256). Para conferir no seu computador, rode: <code>certutil -hashfile "arquivo" SHA256</code>. O resultado tem que ser igual.</p>
      <table><thead><tr><th>Arquivo</th><th>SHA-256</th><th>Tamanho</th></tr></thead><tbody>${linhas}</tbody></table>`;
    return;
  }
  const msgs = mensagensDoNo(no);
  const nomes = { planta: "Planta", CLP: "CLP", API: "Controlador (API)" };
  const ultimas = msgs.slice(-40).reverse();
  const lista = ultimas.map((m) => `<div class="msg" data-n="${m.n}" style="cursor:pointer">
      <div class="meta">${String(m.hora).padStart(2, "0")}h · ${m.de} → ${m.para} · ${m.tipo}</div>
      <div>${resumo(m)}</div></div>`).join("") || '<div class="explica">Nenhuma mensagem desta peça até esta hora.</div>';
  tela.innerHTML = `<h2>${nomes[no] || no}: tela e mensagens</h2>
    <p class="explica">Mensagens até a hora mostrada. Clique numa para ver o registro completo.</p>
    <div class="canal-grade"><div class="mensagens">${lista}</div>
    <div class="mensagens" id="registro-bruto"><div class="explica">Clique numa mensagem.</div></div></div>`;
  tela.querySelectorAll(".msg[data-n]").forEach((d) => d.addEventListener("click", () => {
    const m = estado.dados.mensagens.find((x) => x.n === Number(d.dataset.n));
    if (m) mostrarRegistro(m);
  }));
}

function resumo(m) {
  const c = m.conteudo;
  switch (m.tipo) {
    case "sol": return `sol disponível: ${fmt(c.potencia_disponivel_kw, 0)} kW`;
    case "pedido": return c.pedido_A !== undefined ? `pedido: pilha A ${pct(c.pedido_A)}, pilha BC ${pct(c.pedido_BC)}` : "pedido";
    case "resposta": return `CLP ${c.aceito ? "aceitou" : "recusou"} (situação ${c.situacao}); aplicou A ${pct(c.aplicado_A)}, BC ${pct(c.aplicado_BC)}`;
    case "carga aplicada": return `cargas aplicadas: A ${pct(c.A)}, BC ${pct(c.BC)}`;
    case "resultado": return `consumo ${fmt(c.consumo_kw, 0)} kW · H₂ ${fmt(c.h2_kg_h, 2)} kg/h`;
    case "falha": return c.motivo;
    case "modo padrão": return `modo padrão: ${c.motivo}`;
    default: return JSON.stringify(c);
  }
}

function mostrarRegistro(m) {
  estado.msgEscolhida = m;
  const d = $("registro-bruto");
  if (!d) return;
  d.innerHTML = `<div class="msg"><div class="meta">registro n.º ${m.n}</div><pre>${JSON.stringify({ n: m.n, hora: m.hora, de: m.de, para: m.para, tipo: m.tipo, anterior: m.anterior, codigo: m.codigo }, null, 2)}</pre><div class="meta">texto usado no código</div><pre>${m.texto}</pre></div>`;
}

async function sha256(texto) {
  const bytes = new TextEncoder().encode(texto);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function validarCadeia() {
  const saida = $("resultado-validacao");
  saida.textContent = "conferindo…";
  let ok = 0, anterior = "0".repeat(64), primeiro_erro = null;
  for (const m of estado.dados.mensagens) {
    const calculado = await sha256(m.texto);
    const ligado = JSON.parse(m.texto).anterior === anterior;
    if (calculado === m.codigo && ligado) ok++;
    else if (primeiro_erro === null) primeiro_erro = m.n;
    anterior = m.codigo;
  }
  const total = estado.dados.mensagens.length;
  saida.textContent = primeiro_erro === null
    ? `Cadeia íntegra: ${ok} de ${total} mensagens conferidas. Nenhuma foi alterada.`
    : `Cadeia quebrada na mensagem n.º ${primeiro_erro}. ${ok} de ${total} conferidas.`;
  saida.style.color = primeiro_erro === null ? "var(--verde)" : "var(--vermelho)";
}

// ---------- painel do controlador ----------
function renderizarControlador() {
  const h = estado.dados.horas[estado.hora];
  $("hora").textContent = `${String(h.hora).padStart(2, "0")}:00`;
  $("k-sol").textContent = `${fmt(h.sol_kw, 0)} kW`;
  const prev = h.previsao_proximas_kw;
  $("k-prev").textContent = prev.length ? `${fmt(prev[0], 0)} kW na próxima hora` : "sem previsão (fim do dia)";
  const barras = $("barras-previsao");
  barras.innerHTML = "";
  const maxP = Math.max(1, ...prev, h.sol_kw);
  for (const v of prev) {
    const b = document.createElement("div");
    b.style.height = `${Math.max(4, (v / maxP) * 100)}%`;
    b.title = `${fmt(v, 0)} kW previstos`;
    barras.appendChild(b);
  }
  const agora = document.createElement("div");
  agora.className = "agora";
  agora.style.height = `${Math.max(4, (h.sol_kw / maxP) * 100)}%`;
  agora.title = `${fmt(h.sol_kw, 0)} kW agora (medido)`;
  barras.prepend(agora);

  const caixa = $("caixa-decisao");
  const espera = h.acao === "esperar";
  const recusa = !h.aceito;
  caixa.className = "decisao" + (recusa ? " recusa" : espera ? " espera" : "");
  $("k-acao").textContent = recusa ? "CLP não aceitou" : h.acao === "operar" ? "Operar" : h.acao === "esperar" ? "Esperar" : "Sem decisão (API fora)";
  $("k-motivo").textContent = traduzirMotivo(h);
  $("k-cargaA").textContent = pct(h.carga_A);
  $("k-cargaBC").textContent = pct(h.carga_BC);
  $("k-clp").textContent = h.aceito ? "aceitou" : `não aceitou (situação ${h.situacao})`;
  $("k-consumo").textContent = `${fmt(h.consumo_kw, 0)} kW`;
  $("k-h2").textContent = `${fmt(h.h2_kg_h, 2)} kg/h`;
  const acum = estado.dados.horas.slice(0, estado.hora + 1).reduce((s, x) => s + x.h2_kg_h, 0);
  $("k-h2acum").textContent = `${fmt(acum, 1)} kg`;
  estado.h2acum = acum;
}

function traduzirMotivo(h) {
  if (!h.aceito && h.situacao === 2) return "A API não respondeu, então o CLP colocou a planta no modo padrão (tudo desligado).";
  if (h.acao === "esperar") return "O sol desta hora não compensa o custo de ligar a pilha. Espera o sol subir.";
  if (h.acao === "operar") return "O sol desta hora e a previsão das próximas horas compensam ligar a pilha com a carga mostrada.";
  return h.motivo;
}

function renderizarTabela() {
  document.querySelectorAll("#corpo-tabela tr").forEach((tr) => {
    const i = Number(tr.dataset.i);
    tr.className = i === estado.hora ? "atual" : i > estado.hora ? "futura" : "";
  });
  const marca = document.getElementById("marca-hora");
  if (marca) {
    const x = 30 + (estado.hora / 23) * 760;
    marca.setAttribute("x1", x);
    marca.setAttribute("x2", x);
  }
}

function renderizarTudo() {
  renderizarControlador();
  renderizarTabela();
  renderizarCanal();
  atualizarCena();
}

// ---------- 3D ----------
function iniciarCena() {
  const caixa = $("cena3d");
  const largura = caixa.clientWidth || 800;
  const altura = caixa.clientHeight || 420;
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(largura, altura);
  caixa.prepend(renderer.domElement);

  const cena = new THREE.Scene();
  cena.background = new THREE.Color(0xeef4fa);
  const camera = new THREE.PerspectiveCamera(45, largura / altura, 0.1, 200);
  camera.position.set(18, 14, 22);
  camera.lookAt(0, 2, 0);

  cena.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 0.9));
  const sol = new THREE.DirectionalLight(0xffffff, 0.6);
  sol.position.set(10, 20, 6);
  cena.add(sol);

  const chao = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), new THREE.MeshLambertMaterial({ color: 0xdfe7ee }));
  chao.rotation.x = -Math.PI / 2;
  cena.add(chao);

  // placas solares: grade de painéis
  const painel = new THREE.Group();
  const matPlaca = new THREE.MeshLambertMaterial({ color: 0xf0b043 });
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 3; j++) {
      const p = new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 1.4), matPlaca);
      p.position.set(-14 + i * 2.6, 2.6, -8 + j * 2.2);
      p.rotation.x = -0.35;
      painel.add(p);
    }
  }
  cena.add(painel);

  const caixaCor = (cor, larg, alt, prof) => new THREE.Mesh(new THREE.BoxGeometry(larg, alt, prof), new THREE.MeshLambertMaterial({ color: cor }));
  const inversor = caixaCor(0x6b7785, 2.4, 2.2, 1.6); inversor.position.set(-6, 1.1, 0); cena.add(inversor);
  const retificador = caixaCor(0x6b7785, 2.4, 2.2, 1.6); retificador.position.set(-1, 1.1, 0); cena.add(retificador);

  const pilhaA = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 1, 24), new THREE.MeshLambertMaterial({ color: 0x2d6cdf }));
  pilhaA.position.set(4, 0.5, -2); cena.add(pilhaA);
  const pilhaBC = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 1, 24), new THREE.MeshLambertMaterial({ color: 0x1f8a70 }));
  pilhaBC.position.set(4, 0.5, 2); cena.add(pilhaBC);

  const tanque = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 1, 28), new THREE.MeshLambertMaterial({ color: 0xbfc9d4, transparent: true, opacity: 0.85 }));
  tanque.position.set(9, 0.5, 0); cena.add(tanque);

  // fluxo de energia (pontinhos que andam do sol até o tanque)
  const pontos = [];
  const matPonto = new THREE.MeshBasicMaterial({ color: 0xffd166 });
  for (let k = 0; k < 12; k++) {
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 8), matPonto);
    cena.add(p);
    pontos.push(p);
  }
  const trajeto = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-12, 3, 0), new THREE.Vector3(-6, 2.2, 0), new THREE.Vector3(-1, 2.2, 0),
    new THREE.Vector3(4, 2.2, 0), new THREE.Vector3(9, 2.2, 0),
  ]);

  estado.cena = { renderer, cena, camera, pilhaA, pilhaBC, tanque, painel, pontos, trajeto, tempo: 0 };

  const animar = () => {
    if (!estado.cena) return;
    const c = estado.cena;
    c.tempo += 0.006;
    c.pontos.forEach((p, k) => {
      const t = (c.tempo + k / c.pontos.length) % 1;
      const ponto = c.trajeto.getPoint(t);
      p.position.copy(ponto);
      p.visible = estado.cenaFluxo !== 0;
    });
    c.renderer.render(c.cena, c.camera);
    requestAnimationFrame(animar);
  };
  animar();

  let arrastando = false, x0 = 0;
  renderer.domElement.addEventListener("pointerdown", (e) => { arrastando = true; x0 = e.clientX; });
  window.addEventListener("pointerup", () => { arrastando = false; });
  renderer.domElement.addEventListener("pointermove", (e) => {
    if (!arrastando) return;
    const dx = (e.clientX - x0) * 0.01;
    x0 = e.clientX;
    const r = Math.hypot(camera.position.x, camera.position.z);
    const ang = Math.atan2(camera.position.z, camera.position.x) + dx;
    camera.position.set(Math.cos(ang) * r, camera.position.y, Math.sin(ang) * r);
    camera.lookAt(0, 2, 0);
  });
}

function atualizarCena() {
  if (!estado.cena || !estado.dados) return;
  const h = estado.dados.horas[estado.hora];
  const c = estado.cena;
  const sol = h.sol_kw / 2500;
  c.painel.children.forEach((p) => { p.scale.y = Math.max(0.15, sol); p.position.y = 2.6 + (1 - Math.max(0.15, sol)) * 0.4; });
  const escalaCarga = (carga) => Math.max(0.08, carga * 2.4);
  c.pilhaA.scale.y = escalaCarga(h.carga_A);
  c.pilhaA.position.y = escalaCarga(h.carga_A) / 2;
  c.pilhaBC.scale.y = escalaCarga(h.carga_BC);
  c.pilhaBC.position.y = escalaCarga(h.carga_BC) / 2;
  const maxH2 = estado.dados.resumo.h2_total_kg || 1;
  const nivel = Math.max(0.05, (estado.h2acum || 0) / maxH2 * 2.4);
  c.tanque.scale.y = nivel;
  c.tanque.position.y = nivel / 2;
  estado.cenaFluxo = h.consumo_kw > 0 ? 1 : 0;
}

// ---------- replay ----------
function avancar(delta) {
  const n = estado.dados.horas.length;
  estado.hora = Math.min(n - 1, Math.max(0, estado.hora + delta));
  renderizarTudo();
  if (estado.hora === n - 1) pausar();
}

function reproduzir() {
  if (estado.rodando) return pausar();
  estado.rodando = true;
  $("btn-play").textContent = "Pausar";
  const intervalo = Number($("velocidade").value);
  estado.timer = setInterval(() => avancar(1), intervalo);
}

function pausar() {
  estado.rodando = false;
  clearInterval(estado.timer);
  if ($("btn-play")) $("btn-play").textContent = "Reproduzir";
}

// ---------- eventos ----------
function ligarEventos() {
  $("btn-play").addEventListener("click", reproduzir);
  $("btn-avancar").addEventListener("click", () => avancar(1));
  $("btn-voltar").addEventListener("click", () => avancar(-1));
  $("btn-nuvem").addEventListener("click", () => { pausar(); estado.hora = 12; renderizarTudo(); });
  $("seletor-dia").addEventListener("change", (e) => carregar(e.target.value));
  $("btn-validar").addEventListener("click", validarCadeia);
  $("velocidade").addEventListener("change", () => { if (estado.rodando) { pausar(); reproduzir(); } });
  $("btn-restricoes").addEventListener("click", () => {
    const c = $("caixa-restricoes");
    c.hidden = !c.hidden;
    if (!c.hidden) c.scrollIntoView({ behavior: "smooth" });
  });
  document.querySelectorAll(".abas button").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll(".abas button").forEach((x) => x.setAttribute("aria-selected", x === b ? "true" : "false"));
    document.querySelectorAll(".vista").forEach((v) => v.classList.remove("ativa"));
    $(`vista-${b.dataset.aba === "3d" ? "3d" : b.dataset.aba === "tabela" ? "tabela" : "canal"}`).classList.add("ativa");
    if (b.dataset.aba === "3d") { window.dispatchEvent(new Event("resize")); }
  }));
}

ligarEventos();
iniciarCena();
// endereço com opções: #aba=tabela&hora=12&dia=falha
const opcoes = new URLSearchParams(location.hash.slice(1));
if (opcoes.get("dia") === "falha") $("seletor-dia").value = "dados/dia_A_falha.json";
carregar($("seletor-dia").value).then(() => {
  if (opcoes.get("hora")) { estado.hora = Number(opcoes.get("hora")); renderizarTudo(); }
  const aba = opcoes.get("aba");
  if (aba) document.querySelector(`.abas button[data-aba="${aba}"]`)?.click();
  if (opcoes.get("restricoes")) { $("caixa-restricoes").hidden = false; }
  if (opcoes.get("no")) { estado.noEscolhido = opcoes.get("no"); renderizarCanal(); }
  if (opcoes.get("validar")) { validarCadeia(); }
}).catch((erro) => {
  $("subtitulo").textContent = "Não consegui abrir os dados. Rode: python painel/gerar_dados.py e abra pelo servidor da pasta painel.";
  console.error(erro);
});
