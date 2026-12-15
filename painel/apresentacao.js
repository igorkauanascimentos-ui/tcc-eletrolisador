import * as THREE from "three";

// ---------- constantes ----------
// Valores do TCC e da simulação. Marcados no texto da interface quando são exemplo.
const KWH_POR_KG = 63.04;     // consumo medido da planta (Silva 2024, p. 65)
const A_PILHA_A = 3750;       // corrente nominal da pilha A (TCC, Tabela 1)
const A_PILHA_BC = 900;       // corrente nominal da pilha BC (TCC, Tabela 1)
const TOLERANCIA = 0.01;      // 1% para dizer que o cálculo confere com a medição
const LINK_WOKWI = "";        // URL do projeto Wokwi (ainda não informada)

const CENARIOS = [
  { id: "normal", nome: "Operação normal", exemplo: false, arquivo: "dados/dia_A.json", hora: null, destaque: null },
  { id: "sol", nome: "Baixa geração solar", exemplo: false, arquivo: "dados/dia_A.json", hora: "sol_baixo", destaque: "placas" },
  { id: "api", nome: "Falha de API (12h e 13h)", exemplo: false, arquivo: "dados/dia_A_falha.json", hora: 12, destaque: null },
  { id: "ripple", nome: "Ripple anômalo 10 kHz", exemplo: true, arquivo: "dados/dia_A.json", hora: 12, destaque: "retificador" },
  { id: "temp", nome: "Superaquecimento", exemplo: true, arquivo: "dados/dia_A.json", hora: 12, destaque: "pilhaA" },
  { id: "filtro", nome: "Degradação do filtro", exemplo: true, arquivo: "dados/dia_A.json", hora: 12, destaque: "filtro" },
];

const DESC = {
  placas: "Placas solares: potência da simulação (sol_kw)",
  inversor: "Inversor: converte o sol em corrente contínua (ilustrativo)",
  retificador: "Retificador: alimenta as pilhas com a corrente pedida pelo controlador",
  filtro: "Filtro de capacitor de filme: atenua o ripple (ilustrativo)",
  pilhaA: "Pilha A: carga = pedido do controlador",
  pilhaBC: "Pilha BC: carga = pedido do controlador",
  tanque: "Tanque de H₂: nível = H₂ acumulado na simulação",
};

const NOS = [
  { id: "wokwi", nome: "Wokwi (ESP32)", status: "confirmado", papel: "Placa ESP32 simulada no navegador. Faz GET /oi e POST /decisao na API pelo túnel.", tipo: "link", url: () => LINK_WOKWI, nota: "Link do projeto ainda não informado. Cole a URL em LINK_WOKWI, no arquivo painel/apresentacao.js.", imagem: "../docs/registro_2026-12-15/wokwi_print_rodada_limpa.jpg" },
  { id: "scada", nome: "ScadaBR 1.2", status: "confirmado", papel: "Tela de supervisão. Lê as variáveis do CLP por Modbus TCP.", tipo: "link", url: () => "http://localhost:8080/ScadaBR/", nota: "Só abre no computador onde o ScadaBR está rodando (Tomcat, porta 8080)." },
  { id: "sam", nome: "SAM (NREL)", status: "em revisão", papel: "Geração solar anual de referência: 4.999 MWh, comparada com o modelo próprio (5.065 MWh). Falta comprovar a execução no projeto.", tipo: "arquivo", caminho: "Print a gravar: docs/midia/sam_caso.png (ainda não existe)." },
  { id: "proteus", nome: "Proteus", status: "a comprovar", papel: "Citado como ferramenta de simulação. Não há arquivo, log nem menção no projeto. Precisa de vídeo ou print da simulação.", tipo: "arquivo", caminho: "Vídeo a gravar: docs/midia/proteus.mp4 (ainda não existe)." },
  { id: "nodered", nome: "Node-RED", status: "em revisão", papel: "Instalado com dashboard FlowFuse. O resumo diz que foi descartado; o plano de integração diz que é canal visual. Papel a definir.", tipo: "arquivo", caminho: "Print a gravar: docs/midia/nodered.png (ainda não existe)." },
  { id: "cloudflare", nome: "Cloudflare Tunnel", status: "confirmado", papel: "Túnel temporário que expôs a API (porta 8000) para o Wokwi em 15/12. Já encerrado.", tipo: "arquivo", caminho: "docs/registro_2026-12-15/tunel_cloudflared.log" },
  { id: "github", nome: "GitHub", status: "confirmado", papel: "Repositório público do projeto, com o código e a documentação.", tipo: "link", url: () => "https://github.com/igorkauanascimentos-ui/tcc-eletrolisador" },
  { id: "excel", nome: "Excel", status: "confirmado", papel: "Planilha de conferência de um dia, com fórmulas abertas. Diferença entre a planilha e o modelo: zero.", tipo: "arquivo", caminho: "docs/registro_2026-12-13/planilha_conferencia_2025-04-28.xlsx" },
  { id: "clp", nome: "CLP simulado", status: "confirmado", papel: "Servidor Modbus TCP na porta 5020. Recebe as medições e manda os pedidos das pilhas.", tipo: "arquivo", caminho: "clp/servidor.py" },
];

// ---------- estado e utilidades ----------
const ESTADO = { dados: null, arquivo: null, cenario: CENARIOS[0], hora: 12, rodando: false, timer: null, cena: null, fluxo: true, destaque: null, hover: null, token: 0 };
const $ = (id) => document.getElementById(id);
const fmt = (x, casas = 1) => (x === null || x === undefined || Number.isNaN(x)) ? "–" : Number(x).toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
const casasDe = (un) => (un === "pu pp" ? 2 : (un === "°C" || un === "%" || un === "W/m²" || un === "bar") ? 0 : 1);

function valoresExemplo(c) {
  return {
    ripple: c.id === "ripple" ? 0.14 : null,   // limite do projeto: 0,10 pu pp
    temp: c.id === "temp" ? 71 : null,
    filtro: c.id === "filtro" ? 97 : null,     // aviso de manutenção em 97%
  };
}

function sinais(h, c) {
  const ex = valoresExemplo(c);
  return [
    { nome: "Irradiância", valor: h.irradiacao_w_m2, un: "W/m²", origem: "dado meteorológico (simulação)", exemplo: false },
    { nome: "Potência solar", valor: h.sol_kw, un: "kW", origem: "usina (simulação)", exemplo: false },
    { nome: "Corrente pilha A", valor: h.carga_A * A_PILHA_A, un: "A", origem: "carga × 3.750 A", exemplo: false },
    { nome: "Corrente pilha BC", valor: h.carga_BC * A_PILHA_BC, un: "A", origem: "carga × 900 A", exemplo: false },
    { nome: "Ripple 10 kHz", valor: ex.ripple, un: "pu pp", origem: "sensor de corrente", exemplo: true },
    { nome: "Temperatura do stack", valor: ex.temp, un: "°C", origem: "sensor", exemplo: true },
    { nome: "Pressão de H₂", valor: null, un: "bar", origem: "não simulada", exemplo: false },
    { nome: "Capacitância do filtro", valor: ex.filtro, un: "%", origem: "estimativa", exemplo: true },
  ];
}

function analise(h, c) {
  if (c.id === "ripple") return { passos: ["sinal validado: corrente lida em janelas de 50 ms", "padrão confirmado: 10 kHz acima de 0,10 pu por 3 janelas", "solução calculada: ligar o ramo de correção de 10 kHz"], acao: "HR16 = 0b0100 (ramo 10 kHz ligado)" };
  if (c.id === "temp") return { passos: ["sinal validado: temperatura de 71 °C", "padrão confirmado: acima do limite por 3 leituras", "solução calculada: reduzir o pedido da pilha A em 20%"], acao: `pedido pilha A: ${fmt(h.carga_A, 2)} → ${fmt(h.carga_A * 0.8, 2)}` };
  if (c.id === "filtro") return { passos: ["sinal validado: atenuação de 10 kHz medida", "padrão confirmado: capacitância em 97% (limite do aviso)", "solução calculada: aviso de manutenção e nova previsão de troca"], acao: "aviso enviado à manutenção" };
  if (c.id === "api") return { passos: [`sinal: API sem resposta na hora ${h.hora}`, "padrão confirmado: falha de comunicação, não de sensor", `solução calculada: ${h.motivo}`], acao: `CLP ${h.aceito ? "aceitou" : "recusou"} o pedido · pilha A ${fmt(h.carga_A, 2)} · pilha BC ${fmt(h.carga_BC, 2)}` };
  return { passos: [`sinal validado: sol de ${fmt(h.sol_kw, 1)} kW`, `padrão confirmado: ${h.acao === "operar" ? "sol suficiente para operar" : "sol insuficiente para operar"}`, `solução calculada: ${h.motivo}`], acao: `pedido pilha A ${fmt(h.carga_A, 2)} · pilha BC ${fmt(h.carga_BC, 2)} · CLP ${h.aceito ? "aceitou" : "recusou"}` };
}

function acumuladoH2(horas, hora) {
  return horas.filter((x) => x.hora <= hora).reduce((s, x) => s + x.h2_kg_h, 0);
}

// ---------- painel de IA (Aba 1) ----------
function renderPainelIA(h, c) {
  $("sinais").innerHTML = sinais(h, c).map((s) => {
    const nd = s.valor === null;
    const valor = nd ? "não simulado" : `${fmt(s.valor, casasDe(s.un))} ${s.un}`;
    const tag = s.exemplo && !nd ? '<em class="ex">EXEMPLO</em>' : "";
    return `<li><span>${s.nome}</span><b class="${nd ? "nd" : ""}">${valor}</b><small>${tag}${s.origem}</small></li>`;
  }).join("");

  const a = analise(h, c);
  const rotulos = ["Sinal validado", "Padrão confirmado", "Solução calculada"];
  $("passos").innerHTML = a.passos.map((t, i) => `<li><i>${i + 1}</i><div><b>${rotulos[i]}</b><span>${t}</span></div></li>`).join("");
  $("acao").innerHTML = `<b>Ação enviada ao CLP ${c.exemplo ? '<em class="ex">EXEMPLO</em>' : ""}</b><span class="pendente" id="acao-txt">${a.acao}</span>`;

  // revela os passos em sequência, como uma análise em andamento
  const meu = ++ESTADO.token;
  const itens = $("passos").querySelectorAll("li");
  itens.forEach((li, i) => setTimeout(() => { if (meu === ESTADO.token) li.classList.add("ok"); }, 350 * (i + 1)));
  setTimeout(() => { if (meu === ESTADO.token) $("acao-txt").classList.remove("pendente"); }, 350 * (itens.length + 1));
}

// ---------- tabelas e gráficos (Aba 2) ----------
function renderTabelas(h, c) {
  const horas = ESTADO.dados.horas;
  const h2Calc = h.consumo_kw / KWH_POR_KG;
  const energiaSol = horas.filter((x) => x.hora <= h.hora).reduce((s, x) => s + x.sol_kw, 0);
  const calc = [
    { nome: "H₂ (kg/h) = consumo ÷ 63,04 kWh/kg", valor: h2Calc, un: "kg/h" },
    { nome: "Corrente pilha A (A) = carga × 3.750", valor: h.carga_A * A_PILHA_A, un: "A" },
    { nome: "Corrente pilha BC (A) = carga × 900", valor: h.carga_BC * A_PILHA_BC, un: "A" },
    { nome: "Energia solar acumulada no dia (kWh)", valor: energiaSol, un: "kWh" },
  ];
  $("tab-calc").innerHTML = calc.map((r) => `<tr><td>${r.nome}</td><td class="num">${fmt(r.valor, r.un === "A" ? 0 : 2)} ${r.un}</td></tr>`).join("");

  const ex = valoresExemplo(c);
  const med = [
    { nome: "Potência solar (kW)", valor: h.sol_kw, casas: 1 },
    { nome: "Consumo do eletrolisador (kW)", valor: h.consumo_kw, casas: 1 },
    { nome: "H₂ produzido na hora (kg/h)", valor: h.h2_kg_h, casas: 2, ref: h2Calc },
    { nome: "Temperatura do stack (°C)", valor: ex.temp, casas: 0, exemplo: true },
    { nome: "Ripple 10 kHz (pu pp)", valor: ex.ripple, casas: 2, exemplo: true },
    { nome: "Capacitância do filtro (%)", valor: ex.filtro, casas: 0, exemplo: true },
    { nome: "Pressão de H₂ (bar)", valor: null, casas: 0 },
  ];
  $("tab-med").innerHTML = med.map((r) => {
    const valor = r.valor === null ? "não simulado" : fmt(r.valor, r.casas);
    const tag = r.exemplo && r.valor !== null ? '<em class="ex">EXEMPLO</em>' : "";
    let luz = '<span class="luz"></span> sem referência';
    if (r.valor === null) luz = '<span class="luz"></span> sem dado';
    else if (r.ref !== undefined) {
      const ok = Math.abs(r.valor - r.ref) <= TOLERANCIA * Math.max(Math.abs(r.ref), 1e-9);
      luz = `<span class="luz ${ok ? "ok" : "falha"}"></span> ${ok ? "confere" : "não confere"}`;
    }
    return `<tr><td>${r.nome}</td><td class="num">${tag}${valor}</td><td>${luz}</td></tr>`;
  }).join("");

  desenharSol(h.hora);
  desenharH2(h.hora);
}

function desenharSol(hora) {
  const horas = ESTADO.dados.horas;
  const W = 560, H = 200, pad = 28;
  const maxY = Math.max(10, ...horas.map((x) => Math.max(x.sol_kw, x.consumo_kw))) * 1.1;
  const X = (i) => pad + (i / 23) * (W - pad * 2);
  const Y = (v) => H - pad - (v / maxY) * (H - pad * 2);
  const linha = (campo) => horas.map((x) => `${X(x.hora)},${Y(x[campo])}`).join(" ");
  $("g-sol").innerHTML = `
    <line x1="${pad}" y1="${H - pad}" x2="${W - pad}" y2="${H - pad}" stroke="#2a3d57"/>
    <polyline points="${linha("sol_kw")}" fill="none" stroke="#f0b043" stroke-width="2"/>
    <polyline points="${linha("consumo_kw")}" fill="none" stroke="#2fbf71" stroke-width="2"/>
    <line x1="${X(hora)}" y1="${pad}" x2="${X(hora)}" y2="${H - pad}" stroke="#2d8cff" stroke-dasharray="4 3"/>
    <text class="eixo" x="${pad}" y="${H - 8}">0h</text><text class="eixo" x="${W - pad - 18}" y="${H - 8}">23h</text>
    <text class="eixo" x="${pad + 4}" y="16" fill="#f0b043">sol</text><text class="eixo" x="${pad + 40}" y="16" fill="#2fbf71">consumo</text>`;
}

function desenharH2(hora) {
  const horas = ESTADO.dados.horas.filter((x) => x.hora <= hora);
  const W = 560, H = 200, pad = 28;
  const maxY = Math.max(1, ...ESTADO.dados.horas.map((x) => x.h2_kg_h)) * 1.1;
  const largura = (W - pad * 2) / 24;
  const barras = horas.map((x) => {
    const altura = (x.h2_kg_h / maxY) * (H - pad * 2);
    return `<rect x="${pad + x.hora * largura + 2}" y="${H - pad - altura}" width="${largura - 4}" height="${altura}" fill="#2d8cff"/>`;
  }).join("");
  $("g-h2").innerHTML = `<line x1="${pad}" y1="${H - pad}" x2="${W - pad}" y2="${H - pad}" stroke="#2a3d57"/>${barras}<text class="eixo" x="${pad}" y="${H - 8}">0h</text><text class="eixo" x="${W - pad - 18}" y="${H - 8}">23h</text>`;
}

// ---------- cena 3D (Aba 1) ----------
function iniciarCena() {
  const caixa = $("cena");
  const w = caixa.clientWidth || 900;
  const hh = caixa.clientHeight || 520;
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(w, hh);
  caixa.prepend(renderer.domElement);

  const cena = new THREE.Scene();
  cena.background = new THREE.Color(0xeef4fa);
  const camera = new THREE.PerspectiveCamera(45, w / hh, 0.1, 200);
  camera.position.set(18, 14, 22);
  camera.lookAt(0, 2, 0);
  cena.add(new THREE.HemisphereLight(0xffffff, 0x8899aa, 0.9));
  const luz = new THREE.DirectionalLight(0xffffff, 0.6);
  luz.position.set(10, 20, 6);
  cena.add(luz);
  const chao = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), new THREE.MeshLambertMaterial({ color: 0xdfe7ee }));
  chao.rotation.x = -Math.PI / 2;
  cena.add(chao);

  const interativos = [];
  const registrar = (nome, malha) => { malha.userData.peca = nome; interativos.push(malha); return malha; };
  const material = (cor, transparente = false) => new THREE.MeshLambertMaterial({ color: cor, transparent: transparente, opacity: transparente ? 0.85 : 1 });

  const placas = [];
  for (let i = 0; i < 4; i++) {
    for (let j = 0; j < 3; j++) {
      const p = registrar("placas", new THREE.Mesh(new THREE.BoxGeometry(2.2, 0.12, 1.4), material(0xf0b043)));
      p.position.set(-14 + i * 2.6, 2.6, -8 + j * 2.2);
      p.rotation.x = -0.35;
      cena.add(p);
      placas.push(p);
    }
  }
  const caixaCor = (nome, cor, x, larg, alt, prof) => {
    const m = registrar(nome, new THREE.Mesh(new THREE.BoxGeometry(larg, alt, prof), material(cor)));
    m.position.set(x, alt / 2, 0);
    cena.add(m);
    return m;
  };
  caixaCor("inversor", 0x6b7785, -6, 2.4, 2.2, 1.6);
  caixaCor("retificador", 0x6b7785, -1, 2.4, 2.2, 1.6);
  const filtro = caixaCor("filtro", 0x9aa8b6, 2.2, 0.9, 1.0, 1.2);

  const cilindro = (nome, cor, z, transparente = false, raio = 0.9) => {
    const m = registrar(nome, new THREE.Mesh(new THREE.CylinderGeometry(raio, raio, 1, 24), material(cor, transparente)));
    m.position.set(nome === "tanque" ? 9 : 4, 0.5, z);
    cena.add(m);
    return m;
  };
  const pilhaA = cilindro("pilhaA", 0x2d6cdf, -2);
  const pilhaBC = cilindro("pilhaBC", 0x1f8a70, 2);
  const tanque = cilindro("tanque", 0xbfc9d4, 0, true, 1.2);
  tanque.position.set(9, 0.5, 0);

  const pontos = [];
  for (let k = 0; k < 12; k++) {
    const p = new THREE.Mesh(new THREE.SphereGeometry(0.16, 8, 8), new THREE.MeshBasicMaterial({ color: 0xffd166 }));
    cena.add(p);
    pontos.push(p);
  }
  const trajeto = new THREE.CatmullRomCurve3([
    new THREE.Vector3(-12, 3, 0), new THREE.Vector3(-6, 2.2, 0), new THREE.Vector3(-1, 2.2, 0),
    new THREE.Vector3(4, 2.2, 0), new THREE.Vector3(9, 2.2, 0),
  ]);

  ESTADO.cena = { renderer, cena, camera, interativos, placas, filtro, pilhaA, pilhaBC, tanque, pontos, trajeto, tempo: 0 };

  const raio = new THREE.Raycaster();
  const ponteiro = new THREE.Vector2();
  const dica = $("dica3d");
  renderer.domElement.addEventListener("pointermove", (e) => {
    const r = renderer.domElement.getBoundingClientRect();
    ponteiro.x = ((e.clientX - r.left) / r.width) * 2 - 1;
    ponteiro.y = -((e.clientY - r.top) / r.height) * 2 + 1;
    raio.setFromCamera(ponteiro, camera);
    const hit = raio.intersectObjects(interativos, false)[0];
    ESTADO.hover = hit ? hit.object.userData.peca : null;
    if (ESTADO.hover) {
      dica.hidden = false;
      dica.textContent = DESC[ESTADO.hover];
      dica.style.left = `${e.clientX - r.left + 14}px`;
      dica.style.top = `${e.clientY - r.top + 14}px`;
    } else {
      dica.hidden = true;
    }
    if (arrastando) {
      const dx = (e.clientX - x0) * 0.01;
      x0 = e.clientX;
      const dist = Math.hypot(camera.position.x, camera.position.z);
      const ang = Math.atan2(camera.position.z, camera.position.x) + dx;
      camera.position.x = Math.cos(ang) * dist;
      camera.position.z = Math.sin(ang) * dist;
      camera.lookAt(0, 2, 0);
    }
  });
  let arrastando = false;
  let x0 = 0;
  renderer.domElement.addEventListener("pointerdown", (e) => { arrastando = true; x0 = e.clientX; });
  window.addEventListener("pointerup", () => { arrastando = false; });
  renderer.domElement.addEventListener("pointerleave", () => { dica.hidden = true; });
  renderer.domElement.addEventListener("wheel", (e) => {
    e.preventDefault();
    const k = e.deltaY > 0 ? 1.08 : 0.92;
    const novo = camera.position.length() * k;
    if (novo < 12 || novo > 45) return;
    camera.position.multiplyScalar(k);
    camera.lookAt(0, 2, 0);
  }, { passive: false });

  const loop = () => {
    const s = ESTADO.cena;
    if (!s) return;
    s.tempo += 0.006;
    const pulso = 0.5 + 0.5 * Math.sin(performance.now() / 250);
    s.pontos.forEach((p, k) => {
      const t = (s.tempo + k / s.pontos.length) % 1;
      p.position.copy(s.trajeto.getPoint(t));
      p.visible = ESTADO.fluxo;
    });
    s.interativos.forEach((m) => {
      const nome = m.userData.peca;
      if (nome === ESTADO.destaque) m.material.emissive.setHex(Math.floor(pulso * 0x66) << 16);
      else if (nome === ESTADO.hover) m.material.emissive.setHex(0x223344);
      else m.material.emissive.setHex(0x000000);
    });
    s.renderer.render(s.cena, s.camera);
    requestAnimationFrame(loop);
  };
  loop();
}

function atualizarCena(h, c) {
  const s = ESTADO.cena;
  if (!s) return;
  const sol = Math.max(0.15, Math.min(1, h.sol_kw / 2500));
  s.placas.forEach((p) => { p.scale.y = sol; p.position.y = 2.6 + (1 - sol) * 0.4; });
  const escala = (carga) => Math.max(0.08, carga * 2.4);
  s.pilhaA.scale.y = escala(h.carga_A);
  s.pilhaA.position.y = escala(h.carga_A) / 2;
  s.pilhaBC.scale.y = escala(h.carga_BC);
  s.pilhaBC.position.y = escala(h.carga_BC) / 2;
  const total = ESTADO.dados.resumo.h2_total_kg || 1;
  const nivel = Math.max(0.05, (acumuladoH2(ESTADO.dados.horas, h.hora) / total) * 2.4);
  s.tanque.scale.y = nivel;
  s.tanque.position.y = nivel / 2;
  ESTADO.fluxo = h.consumo_kw > 0;
  ESTADO.destaque = c.destaque;
}

// ---------- malha de integração (Aba 3) ----------
const COR_STATUS = { "confirmado": "#2fbf71", "em revisão": "#f0b043", "a comprovar": "#5d6e84" };

function renderRede() {
  const cx = 450, cy = 250, rx = 330, ry = 180;
  const posicoes = NOS.map((n, i) => {
    const ang = -Math.PI / 2 + (i * 2 * Math.PI) / NOS.length;
    return { x: cx + rx * Math.cos(ang), y: cy + ry * Math.sin(ang) };
  });
  const linhas = NOS.map((n, i) => `<line x1="${cx}" y1="${cy}" x2="${posicoes[i].x}" y2="${posicoes[i].y}" stroke="${COR_STATUS[n.status]}" stroke-width="2" opacity="0.8"/>`).join("");
  const nos = NOS.map((n, i) => {
    const p = posicoes[i];
    return `<g class="no" data-id="${n.id}" tabindex="0" role="button" aria-label="${n.nome}">
      <rect x="${p.x - 82}" y="${p.y - 27}" width="164" height="54" rx="8" stroke="${COR_STATUS[n.status]}"/>
      <text x="${p.x}" y="${p.y - 3}">${n.nome}</text>
      <text x="${p.x}" y="${p.y + 14}" style="font-size:11px;fill:#8fa3bb;text-anchor:middle">${n.status}</text>
    </g>`;
  }).join("");
  $("rede").innerHTML = `${linhas}
    <g><circle cx="${cx}" cy="${cy}" r="72" fill="#0e2a4a" stroke="#2d8cff" stroke-width="3"/>
    <text x="${cx}" y="${cy - 6}" fill="#e6edf5" font-size="15" font-weight="700" text-anchor="middle">Supercontrolador</text>
    <text x="${cx}" y="${cy + 14}" fill="#e6edf5" font-size="15" font-weight="700" text-anchor="middle">H₂</text>
    <text x="${cx}" y="${cy + 32}" fill="#8fa3bb" font-size="11" text-anchor="middle">controlador + API</text></g>
    ${nos}`;
  $("rede").querySelectorAll(".no").forEach((g) => {
    g.addEventListener("click", () => abrirModal(g.dataset.id));
    g.addEventListener("keydown", (e) => { if (e.key === "Enter") abrirModal(g.dataset.id); });
  });
}

function abrirModal(id) {
  const n = NOS.find((x) => x.id === id);
  $("m-titulo").textContent = n.nome;
  $("m-status").textContent = n.status;
  $("m-status").style.color = COR_STATUS[n.status];
  $("m-status").style.borderColor = COR_STATUS[n.status];
  $("m-papel").textContent = n.papel;
  let corpo = "";
  if (n.tipo === "link") {
    const url = n.url();
    corpo += url
      ? `<p><button class="primario" onclick="window.open('${url}','_blank')">Abrir em nova aba</button></p>`
      : `<p class="explica" style="color:#f0b043">${n.nota || "Link não informado."}</p>`;
    if (n.nota && url) corpo += `<p style="color:#8fa3bb;font-size:12px">${n.nota}</p>`;
  } else {
    corpo += `<p>Arquivo: <code>${n.caminho}</code></p>`;
  }
  if (n.imagem) corpo += `<img src="${n.imagem}" alt="Print da ferramenta ${n.nome}">`;
  $("m-corpo").innerHTML = corpo;
  $("modal").hidden = false;
}

// ---------- controle geral ----------
async function carregarDia(arquivo) {
  const resposta = await fetch(arquivo);
  ESTADO.dados = await resposta.json();
  ESTADO.arquivo = arquivo;
}

async function selecionarCenario(id) {
  const c = CENARIOS.find((x) => x.id === id);
  ESTADO.cenario = c;
  document.querySelectorAll(".chip-problema").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id)));
  if (ESTADO.arquivo !== c.arquivo) {
    await carregarDia(c.arquivo);
    $("dia").value = c.arquivo;
  }
  if (c.hora === "sol_baixo") {
    ESTADO.hora = Math.max(0, ESTADO.dados.horas.findIndex((h) => h.sol_kw > 0 && h.sol_kw < 100));
  } else if (typeof c.hora === "number") {
    ESTADO.hora = c.hora;
  }
  renderTudo();
}

function renderTudo() {
  const d = ESTADO.dados;
  const h = d.horas[ESTADO.hora];
  const c = ESTADO.cenario;
  $("hora").value = ESTADO.hora;
  $("hora-txt").textContent = `${ESTADO.hora}h`;
  $("subtitulo").innerHTML = `${d.dia} · ${ESTADO.hora}h · ${c.nome} ${c.exemplo ? '<em class="tag">EXEMPLO</em>' : ""}`;
  renderPainelIA(h, c);
  atualizarCena(h, c);
  renderTabelas(h, c);
}

function avancar(delta) {
  const n = ESTADO.dados.horas.length;
  ESTADO.hora = Math.min(n - 1, Math.max(0, ESTADO.hora + delta));
  renderTudo();
  if (ESTADO.hora === n - 1) pausar();
}

function reproduzir() {
  if (ESTADO.rodando) return pausar();
  ESTADO.rodando = true;
  $("play").textContent = "Pausar";
  ESTADO.timer = setInterval(() => avancar(1), 1200);
}

function pausar() {
  ESTADO.rodando = false;
  clearInterval(ESTADO.timer);
  $("play").textContent = "Reproduzir";
}

function montarChips() {
  $("chips").innerHTML = CENARIOS.map((c) =>
    `<button class="chip-problema" data-id="${c.id}" aria-pressed="false">${c.nome}${c.exemplo ? ' <em class="tag">EXEMPLO</em>' : ""}</button>`
  ).join("");
  $("chips").querySelectorAll(".chip-problema").forEach((b) => b.addEventListener("click", () => { pausar(); selecionarCenario(b.dataset.id); }));
}

function mostrarAba(aba) {
  document.querySelectorAll("nav.abas button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.aba === aba)));
  document.querySelectorAll("main .vista").forEach((v) => v.classList.remove("ativa"));
  const alvo = { "3d": "v-3d", tab: "v-tab", int: "v-int" }[aba];
  $(alvo).classList.add("ativa");
  if (aba === "3d" && ESTADO.cena) ESTADO.cena.renderer.setSize($("cena").clientWidth, $("cena").clientHeight);
}

async function iniciar() {
  montarChips();
  document.querySelectorAll("nav.abas button").forEach((b) => b.addEventListener("click", () => mostrarAba(b.dataset.aba)));
  $("play").addEventListener("click", reproduzir);
  $("avancar").addEventListener("click", () => { pausar(); avancar(1); });
  $("voltar").addEventListener("click", () => { pausar(); avancar(-1); });
  $("hora").addEventListener("input", (e) => { pausar(); ESTADO.hora = Number(e.target.value); renderTudo(); });
  $("dia").addEventListener("change", (e) => selecionarCenario(e.target.value.includes("falha") ? "api" : "normal"));
  $("m-fechar").addEventListener("click", () => { $("modal").hidden = true; });
  $("modal").addEventListener("click", (e) => { if (e.target.id === "modal") $("modal").hidden = true; });
  renderRede();
  iniciarCena();
  await selecionarCenario("normal");
}

iniciar();
