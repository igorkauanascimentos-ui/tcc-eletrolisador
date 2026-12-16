// Painel de apresentação da banca: Supercontroladora H2.
// Regra de honestidade desta interface: dado da simulação aparece sem marca; valor inventado para ilustrar
// um problema aparece com a marca EXEMPLO; limite que veio de fonte aparece com a fonte; limite do projeto
// aparece como "adotado pelo projeto".

// ---------- constantes do projeto ----------
const FARADAY = 96485;            // C/mol (constante física)
const M_H2 = 2.016;               // g/mol
const CEL_A = 120, CEL_BC = 142;  // células das pilhas (TCC, Tabela 1, Silva 2024)
const A_A = 3750, A_BC = 900;     // corrente nominal das pilhas (TCC, Tabela 1)
const P_NOM_KW = 1250;            // potência nominal do eletrolisador (EDP 2023)
const H2_NOM_KG_H = 22.3;         // produção nominal (EDP 2023)
const USINA_KW = 2980;            // usina solar dedicada, 2,98 MWp
const KWH_REF = 63.04;            // consumo específico medido na planta real (Silva 2024, p. 65)
const TOL_FARADAY = 0.01;         // 1%
const TOL_ESPECIFICO = 0.15;      // 15% em torno do consumo específico de referência
const LIMITE_RIPPLE = 0.10;       // pu pico a pico (LIMITE_DANO_PP do projeto)
const FREQS = [120, 300, 1000, 10000];
const LINK_WOKWI = "";            // URL do projeto Wokwi (ainda não informada)

// ---------- fontes ----------
const REFS = {
  parache: { curto: "Parache et al. (2022)", cit: "Parache, F. et al. (2022). Impact of Power Converter Current Ripple on the Degradation of PEM Electrolyzer Performances. Membranes, 12(2), 109.", url: "https://doi.org/10.3390/membranes12020109", sustenta: "Em ensaio de 3.000 h com 4 eletrolisadores, o ripple triangular de 10 kHz foi a condição mais degradante. Também foram testados triangular de 1 kHz e senoidal de 300 Hz. Células pequenas (cerca de 2 A, ripple de cerca de 10%): extrapolar para o equipamento industrial é incerto.", conf: "Resumo da página da revista, conferido em 15/12/2026" },
  gallay: { curto: "Gallay (2015)", cit: "Gallay, R. (2015). Metallized Film Capacitor Lifetime Evaluation and Failure Mode Analysis. CERN Yellow Reports, CERN-2015-003.", url: "https://doi.org/10.5170/CERN-2015-003.45", sustenta: "O fim de vida de capacitores de filme costuma ser definido como queda de 5% da capacitância. A autocicatrização do filme reduz a capacitância aos poucos até esse ponto.", conf: "Resumo da página do arXiv/CERN, conferido em 15/12/2026" },
  endrodi: { curto: "Endrődi et al. (2025)", cit: "Endrődi, B. et al. (2025). Challenges and Opportunities of the Dynamic Operation of PEM Water Electrolyzers. Energies, 18(9), 2154.", url: "https://www.mdpi.com/1996-1073/18/9/2154", sustenta: "A operação intermitente muda pressão, temperatura e taxa de reação, e as partidas e paradas desgastam componentes.", conf: "Resumo da página da revista, conferido em 15/12/2026" },
  bonanno: { curto: "Bonanno et al. (2024)", cit: "Revisão sobre eletrólise PEM em temperatura elevada: \"Review and Prospects of PEM Water Electrolysis at Elevated Temperature Operation\" (2024). Primeiro autor e periódico a conferir.", url: "https://orbit.dtu.dk/en/publications/review-and-prospects-of-pem-water-electrolysis-at-elevated-temper/", sustenta: "A faixa de operação usual de eletrolisadores PEM é de 50 a 80 °C; acima disso a literatura trata como operação em temperatura elevada, com mais desgaste.", conf: "Trecho de resultado de busca; autoria a conferir" },
  iso: { curto: "ISO 22734-1:2025", cit: "ISO 22734-1:2025. Hydrogen generators using water electrolysis, Part 1: Safety.", url: "https://www.iso.org/standard/82766.html", sustenta: "A norma tem cláusulas de segurança de pressão (4.2.3), de temperatura (4.2.4) e do circuito de controle de segurança (4.6.2). Os valores de ajuste são do fabricante e não são públicos.", conf: "Sumário publicado; texto pago, não lido" },
  modbus: { curto: "Modbus (2012)", cit: "Modbus Organization (2012). MODBUS Application Protocol Specification V1.1b3.", url: "https://modbus.org/specs.php", sustenta: "Quando o servidor recusa uma requisição, ele responde com o código da função somado a 0x80 (resposta de exceção). Sem resposta, o cliente chega ao tempo limite.", conf: "Resumo de resultados de busca; texto original a conferir" },
  jombo: { curto: "Jombo et al. (2024)", cit: "Jombo, G.; Zhang, Y.; Lu, N. (2024). Sensor Fault Detection and Diagnosis: Methods and Challenges. 12th IFAC SAFEPROCESS.", url: "https://uhra.herts.ac.uk/id/eprint/14536/", sustenta: "Define a falha de sensor \"travado\" (fica preso em um valor) e descreve a detecção por resíduo: diferença entre o valor medido e o valor previsto por um modelo. Ainda não implementada no projeto: trabalho futuro.", conf: "Resumo da página do repositório, conferido em 15/12/2026" },
  rsc: { curto: "RSC EES (2025)", cit: "Artigo aberto sobre eletrólise PEM em carga baixa, Energy & Environmental Science (2025), DOI 10.1039/D5EE00048C. Título a conferir.", url: "https://pubs.rsc.org/en/content/articlehtml/2025/ee/d5ee00048c", sustenta: "Em carga baixa o hidrogênio que atravessa a membrana fica menos diluído no oxigênio do anodo. O risco é maior com densidade de corrente menor.", conf: "Trecho de resultado de busca; título a conferir" },
  p2h: { curto: "arXiv:2301.12242", cit: "Extended Load Flexibility of Utility-Scale P2H Plants: Optimal Production Scheduling Considering Dynamic Thermal and HTO Impurity Effects (arXiv:2301.12242).", url: "https://arxiv.org/abs/2301.12242", sustenta: "Usa 2% de H₂ em O₂ como limite de desligamento, metade do limite inferior de explosividade (4%). O foco são eletrolisadores alcalinos: serve de analogia, não de valor para PEM.", conf: "Trecho de resultado de busca" },
  chen: { curto: "Chen et al. (2022)", cit: "Chen, Chou, Blaabjerg, Davari (2022). Applied Sciences, 12(4), 1906.", url: "", sustenta: "Fonte do projeto para conversores intercalados e meta de ripple abaixo de 5%. O trecho exato ainda precisa ser conferido.", conf: "Citada no projeto; texto a conferir" },
  edp: { curto: "EDP, GESEL/UFRJ (2023)", cit: "Apresentação pública da EDP no GESEL/UFRJ (2023), piloto do Porto do Pecém.", url: "", sustenta: "Eletrolisador PEM de 1,25 MW, 22,3 kg/h de H₂, saída a 40 barg, usina solar dedicada de 3 MWp.", conf: "Documento do projeto" },
  tegani: { curto: "Tegani et al. (2026)", cit: "Tegani et al. (2026), fonte do projeto para o modelo de desgaste em volts por célula e a carga mínima de 15% por pilha.", url: "", sustenta: "Carga mínima de 15% por pilha. A base do desgaste por partida (150 µV por célula) não é declarada pelos autores: é premissa do projeto.", conf: "Documento do projeto" },
  silva: { curto: "Silva (2024)", cit: "Silva (2024), dissertação usada na Tabela 1 do TCC.", url: "", sustenta: "Consumo medido da planta de 63,04 kWh/kg, auxiliares de 10,65%, tensão de Faraday de 1,48 V, pilhas de 120 e 142 células.", conf: "Documento do projeto" },
};

const SEM_FONTE = [
  "Limite de temperatura da pilha (70 °C) e teto de carga de 50% acima dele: valores adotados pelo projeto. O valor real é do fabricante; a ISO 22734-1 (cláusula 4.2.4) exige a função, mas não publica o número.",
  "Limite de pressão de 35 bar: estimativa do projeto. A ISO 22734-1 (cláusula 4.2.3) exige a função e o valor real é do fabricante. Os 40 barg são a referência pública da EDP para a saída.",
  "Tempo do watchdog do CLP (60 s): valor do CLP de demonstração.",
  "Atenuação do ramo de 10 kHz (0,0099), indutância e resistências do ramo: parâmetros de exemplo, sem medição.",
  "Expoente k da dose de desgaste por ripple: hipótese do modelo.",
  "Classes de ripple de 1 kHz, 300 Hz e mista: hipóteses de trabalho do projeto. Só o triangular de 10 kHz tem base experimental (Parache et al., 2022).",
  "Aviso do filtro em 97% da capacitância e troca em 95%: estimativas do projeto. O critério de 5% é a convenção de fim de vida para filtros de filme (Gallay, 2015).",
];

// ---------- cenários ----------
const CENARIOS = [
  { id: "normal", nome: "Operação normal", grupo: "sim", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "pico", nome: "Pico de geração solar", grupo: "sim", arquivo: "dados/dia_A.json", hora: "pico" },
  { id: "baixa", nome: "Pouco sol (início da manhã)", grupo: "sim", arquivo: "dados/dia_A.json", hora: "baixa" },
  { id: "nuvem", nome: "Queda brusca de geração (nuvem)", grupo: "sim", arquivo: "dados/dia_A.json", hora: "nuvem" },
  { id: "api", nome: "Falha da API (roteiro, 12h e 13h)", grupo: "sim", arquivo: "dados/dia_A_falha.json", hora: 12 },
  { id: "ripple10k", nome: "Ripple nocivo de 10 kHz", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "misto", nome: "Ripple misto 10 kHz + 120 Hz", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "toleravel", nome: "Ripple tolerável de 1 kHz (IA não age)", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "temp", nome: "Superaquecimento da pilha", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "filtro", nome: "Envelhecimento do filtro (97%)", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "sensor", nome: "Sensor de corrente sem resposta", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "clp", curto: "Modbus TCP 5020", nome: "CLP sem resposta", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
  { id: "pressao", nome: "Pressão alta no tanque", grupo: "ex", arquivo: "dados/dia_A.json", hora: 12 },
];

// ---------- estado ----------
const ES = { dados: null, arquivo: null, cenario: CENARIOS[0], hora: 12, rodando: false, timer: null, token: 0, pronto: false, sel: null, log: [], cont: null, rotulos: true };
const $ = (id) => document.getElementById(id);
const fmt = (x, c = 1) => (x === null || x === undefined || Number.isNaN(x)) ? "–" : Number(x).toLocaleString("pt-BR", { minimumFractionDigits: c, maximumFractionDigits: c });
const horaTxt = (h) => `${String(h).padStart(2, "0")}h`;
const refChips = (ids) => ids.map((id) => `<a class="refchip" href="${REFS[id].url || "#"}" ${REFS[id].url ? 'target="_blank" rel="noopener"' : 'onclick="return false"'} title="${REFS[id].cit.replace(/"/g, "&quot;")}">${REFS[id].curto}</a>`).join("");

// ---------- cálculos do projeto ----------
function faraday(h) {
  const i1 = h.carga_A * A_A, i2 = h.carga_BC * A_BC;
  return ((i1 * CEL_A + i2 * CEL_BC) * 3600 * M_H2) / (2 * FARADAY) / 1000;
}
const acumH2 = (horas, i) => horas.slice(0, i + 1).reduce((s, x) => s + x.h2_kg_h, 0);

function resolverHora(c, d) {
  const hs = d.horas;
  if (c.hora === "pico") return hs.reduce((b, h, i) => (h.sol_kw > hs[b].sol_kw ? i : b), 0);
  if (c.hora === "baixa") return Math.max(0, hs.findIndex((h) => h.sol_kw > 0 && h.sol_kw < 100));
  if (c.hora === "nuvem") {
    let melhor = 12, queda = 0;
    for (let i = 9; i <= 16; i++) { const p = hs[i - 1]; const q = p.sol_kw >= 300 ? (p.sol_kw - hs[i].sol_kw) / p.sol_kw : 0; if (q > queda) { queda = q; melhor = i; } }
    return melhor;
  }
  return c.hora;
}

// ---------- conteúdo de cada cenário ----------
const nd = (nome, un) => ({ nome, valor: null, un, casas: 0, origem: "não simulado", estado: "nd" });

function sinaisBase(h) {
  return [
    { nome: "Irradiância", valor: h.irradiacao_w_m2, un: "W/m²", casas: 0, origem: "dado meteorológico (simulação)", estado: "ok" },
    { nome: "Potência solar disponível", valor: h.sol_kw, un: "kW", casas: 1, origem: "usina solar (simulação)", estado: "ok" },
    { nome: "Corrente da pilha A", valor: h.carga_A * A_A, un: "A", casas: 0, origem: "carga × 3.750 A", estado: "ok" },
    { nome: "Preço da energia (PLD)", valor: h.pld_r_mwh, un: "R$/MWh", casas: 0, origem: "dado de mercado (simulação)", estado: "ok" },
  ];
}

function conteudo(c, d, i) {
  const h = d.horas[i], ant = d.horas[Math.max(0, i - 1)];
  const opera = h.acao === "operar";
  const pedido = [`pedido da pilha A = ${fmt(h.carga_A, 2)}`, `pedido da pilha BC = ${fmt(h.carga_BC, 2)}`];
  const retornoCLP = h.aceito ? { txt: "CLP aceitou o pedido e confirmou a execução", ok: true } : { txt: "CLP não aceitou o pedido", ok: false };
  const naoSim = [nd("Ripple 10 kHz", "pu pp"), nd("Temperatura da pilha", "°C"), nd("Pressão do tanque", "bar"), nd("Capacitância do filtro", "%")];
  const out = {
    gravidade: "normal", farol: "verde", exemplo: c.grupo === "ex", titulo: "Operação normal", sub: "O controlador decidiu com os dados da simulação.",
    sinais: [...sinaisBase(h), ...naoSim], espectro: null, passos: [], acao: { linhas: pedido, retorno: retornoCLP },
    porque: { nivel: "parcial", evid: [], alts: [], limites: [] }, fontes: ["solar"], alvo: "eletrolisador", destaque: null, cor: 0xff4d4f, visual: {},
  };
  const margemTxt = "Modelo de margem horária do projeto: valor do H₂ (R$ 22/kg) menos custo de energia, desgaste e partida.";

  // ----- cenários com dados da simulação -----
  if (c.grupo === "sim" && c.id !== "api") {
    const queda = ant.sol_kw > 0 ? (ant.sol_kw - h.sol_kw) / ant.sol_kw : 0;
    const nuvem = queda >= 0.08 && ant.sol_kw >= 300;
    out.passos = [
      { t: nuvem ? `A potência solar caiu de ${fmt(ant.sol_kw)} para ${fmt(h.sol_kw)} kW em 1 h (queda de ${fmt(queda * 100, 0)}%), com ${fmt(h.nuvens_pct, 0)}% de nuvens. Valores dentro da faixa física da usina (0 a ${USINA_KW} kW).` : `Sol de ${fmt(h.sol_kw)} kW e irradiância de ${fmt(h.irradiacao_w_m2, 0)} W/m² chegaram do CLP, dentro da faixa física da usina (0 a ${USINA_KW} kW).`, r: "Conferência de faixa e de atualização antes de decidir." },
      { t: opera ? "O sol disponível sustenta a operação: o H₂ produzido vale mais que o desgaste e o custo de partida na janela de previsão." : "O sol disponível não compensa operar nesta hora: o H₂ não cobriria o desgaste e a partida.", r: margemTxt },
      { t: h.motivo, r: `A previsão das próximas ${h.previsao_proximas_kw.length} h entra na conta, não só a hora atual.` },
    ];
    out.acao = { linhas: pedido, retorno: retornoCLP };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "A literatura aponta que partidas e paradas desgastam o eletrolisador PEM, por isso o controlador não liga e desliga a cada oscilação do sol.", refs: ["endrodi"] }],
      alts: opera
        ? ["Esperar: perderia H₂ que cobre o desgaste, segundo a margem calculada.", "Pedir mais carga que o sol disponível: a usina é dedicada e não há rede para complementar."]
        : ["Operar mesmo assim: a margem da hora seria negativa (o texto da decisão traz o valor).", "Ligar só para manter a pilha quente: não há modelo térmico na simulação para sustentar essa regra."],
      limites: ["O preço do H₂ (R$ 22/kg) e o custo de partida (150 µV por célula) são premissas do projeto. A base do desgaste por partida não é declarada por Tegani et al. (2026).", "A simulação usa dados horários; variações dentro da hora (nuvens rápidas) não aparecem."],
      resultado: opera ? `Nesta hora a simulação produz ${fmt(h.h2_kg_h, 2)} kg de H₂ com ${fmt(h.consumo_kw)} kW.` : "Nesta hora a simulação não produz H₂ e evita o desgaste de uma partida.",
    };
    out.porque.refsExtra = ["tegani"];
    if (nuvem) { out.gravidade = "alerta"; out.farol = "ambar"; out.titulo = "Queda de geração detectada"; out.sub = "O controlador acompanha a nuvem pela previsão e pelo sol medido."; out.destaque = "solar"; out.cor = 0xf2b441; }
    else if (!opera) { out.titulo = "Aguardando sol suficiente"; out.sub = "Espera é uma decisão válida: evita partida sem ganho."; }
    else if (c.id === "pico") { out.titulo = "Pico de geração do dia"; out.sub = "Maior potência solar do dia simulado."; }
    return out;
  }

  // ----- falha da API (dados da simulação) -----
  if (c.id === "api") {
    const falhou = h.acao === "sem decisão";
    if (!falhou) { out.titulo = "API respondendo"; out.sub = "Neste horário não há falha. Vá para 12h ou 13h para ver o modo padrão."; out.passos = [{ t: `Sol de ${fmt(h.sol_kw)} kW recebido e pedido da API entregue ao CLP.`, r: "Mensagens da malha conferidas por código SHA-256." }, { t: "Pedido dentro dos limites da pilha.", r: "O CLP confere os limites antes de aceitar." }, { t: h.motivo, r: "" }]; out.acao = { linhas: pedido, retorno: retornoCLP }; out.porque = { nivel: "projeto", evid: [], alts: [], limites: [] }; return out; }
    const perdido = d.horas.filter((x) => x.acao === "sem decisão").reduce((s, x) => s + faraday({ carga_A: 0.4, carga_BC: 0 }), 0);
    out.gravidade = "falha"; out.farol = "vermelho"; out.titulo = "API fora do ar: CLP em modo padrão"; out.sub = "A falha é tratada pelo CLP, sem depender da API."; out.destaque = "modulo"; out.cor = 0xff4d4f; out.fontes = ["solar"]; out.alvo = "eletrolisador";
    out.sinais = [...sinaisBase(h).slice(0, 2), { nome: "Comunicação com a API", valor: null, un: "", casas: 0, origem: "sem resposta (falha injetada)", estado: "falha", texto: "fora do ar" }, ...naoSim];
    out.passos = [
      { t: `Hora ${h.hora}: o roteiro marca a API como fora do ar. O sol disponível era de ${fmt(h.sol_kw)} kW.`, r: "Falha escrita pelo gerador dos dados, não provocada." },
      { t: "A regra para esse caso é o watchdog do CLP (temporizador que vigia a API): sem pedido por 60 s, ele zera as cargas.", r: "Implementada em clp/clp.py e coberta por testes." },
      { t: "O CLP assume o modo padrão: cargas zeradas nas duas pilhas até a API voltar.", r: "Decisão de segurança: sem pedido válido, nenhuma pilha recebe carga." },
    ];
    out.acao = { linhas: ["CLP: modo padrão (motivo: watchdog)", "pedido da pilha A = 0,00", "pedido da pilha BC = 0,00"], retorno: { txt: "Consumo e H₂ da hora: zero. A malha registrou 2 recusas do CLP no dia.", ok: false } };
    out.porque = {
      nivel: "projeto",
      evid: [{ t: "O comportamento ilustrado (watchdog e cargas zeradas) é o implementado em clp/clp.py. Esta rodada em particular é roteirizada.", refs: [] }],
      alts: ["Manter a última carga: o pedido ficaria desatualizado enquanto o sol muda (risco de operar sem sol).", "Operar na carga máxima: contraria a premissa de usina dedicada, sem rede de apoio."],
      limites: ["Custo da falha nesta simulação: o dia produz 34,7 kg de H₂ em vez de 48,2 kg (13,5 kg a menos, 28%).", "A falha é roteirizada; o tempo real do watchdog não foi medido em hardware."],
      resultado: "O custo está em produção perdida, não em dano ao equipamento.",
    };
    out.porque.refsExtra = ["modbus"];
    return out;
  }

  // ----- exemplos ilustrativos (valores inventados, marcados) -----
  const ex = (nome, valor, un, casas, origem, estado) => ({ nome, valor, un, casas, origem, estado, exemplo: true });
  const sinaisSemRipple = sinaisBase(h);

  if (c.id === "ripple10k" || c.id === "misto") {
    const misto = c.id === "misto";
    const pp = misto ? { 120: 0.11, 300: 0.01, 1000: 0.02, 10000: 0.12 } : { 120: 0.01, 300: 0.00, 1000: 0.02, 10000: 0.14 };
    const mascara = FREQS.reduce((s, f, k) => s + (pp[f] >= LIMITE_RIPPLE ? 1 << k : 0), 0);
    const ligados = FREQS.filter((f) => pp[f] >= LIMITE_RIPPLE);
    out.gravidade = "alerta"; out.farol = "ambar"; out.exemplo = true;
    out.titulo = misto ? "Ripple misto detectado" : "Ripple nocivo de 10 kHz detectado"; out.sub = "A IA liga só o ramo da frequência que passou do limite."; out.destaque = "eletronica"; out.cor = 0xff4d4f; out.fontes = ["filtro"]; out.alvo = "filtro";
    out.sinais = [...sinaisSemRipple, ex("Ripple 10 kHz", pp[10000], "pu pp", 2, "sensor de corrente (exemplo)", "falha"), ...(misto ? [ex("Ripple 120 Hz", pp[120], "pu pp", 2, "sensor de corrente (exemplo)", "falha")] : []), nd("Temperatura da pilha", "°C"), nd("Pressão do tanque", "bar"), nd("Capacitância do filtro", "%")];
    out.espectro = { pp, mascara };
    out.passos = [
      { t: "Corrente lida a 200 kHz em janelas de 50 ms, antes e depois do filtro, por ADC externo de 16 bits.", r: "O ADC interno do ESP32 não tem resolução nem banda para isso." },
      { t: misto ? `Goertzel (bins exatos de 20 Hz): 10 kHz = ${fmt(pp[10000], 2)} e 120 Hz = ${fmt(pp[120], 2)} pu pp, ambos acima de ${fmt(LIMITE_RIPPLE, 2)} por 3 janelas seguidas (150 ms). Classe: misto 10 kHz + 120 Hz.` : `Goertzel (bin exato de 20 Hz): 10 kHz = ${fmt(pp[10000], 2)} pu pp, acima de ${fmt(LIMITE_RIPPLE, 2)} por 3 janelas seguidas (150 ms). Classe: triangular 10 kHz.`, r: "Limite de dano do projeto: 0,10 pu pico a pico. Histerese: liga após 3 janelas acima, desliga após 3 abaixo." },
      { t: misto ? "Ligar os ramos de 10 kHz e de 120 Hz." : "Ligar apenas o ramo de 10 kHz.", r: "Um ramo LC (indutor e capacitor) por frequência, em paralelo com a carga." },
    ];
    out.acao = { linhas: [`máscara de ramos = 0b${mascara.toString(2).padStart(4, "0")} (${mascara})`, `ramos ligados: ${ligados.map((f) => (f >= 1000 ? `${f / 1000} kHz` : `${f} Hz`)).join(" + ")}`, "escrita no registrador HR16 do CLP"], retorno: { txt: `CLP confirmou: eco IR16 = ${mascara}`, ok: true } };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "O ripple triangular de 10 kHz foi a condição mais degradante no ensaio de 3.000 h. Os casos de 1 kHz e 300 Hz foram testados e não foram os piores.", refs: ["parache"] }, { t: "No projeto, a leitura do ensaio é 96,6 µV/h de degradação com ripple de 10 kHz contra 19,7 µV/h na referência.", refs: ["parache"] }],
      alts: ["Desligar a pilha: perderia a produção para resolver um problema que o ramo resolve.", "Não agir: na simulação de 2025, 5,64% da operação fica exposta ao ripple nocivo e a dose de desgaste acumula.", "Ligar todos os ramos sempre: o filtro de filme já fica ligado o tempo todo; os ramos são seletivos para não agir sem necessidade."],
      limites: ["O ensaio usou células de 16 cm² e cerca de 2 A. A extrapolação para 1,25 MW é incerta (Parache et al., 2022).", "A atenuação do ramo (0,0099) vem de parâmetros de exemplo; o efeito físico do ramo não foi medido, e o atraso de 150 ms para ligar não entra na conta.", misto ? "A classe mista é hipótese de trabalho do projeto: não há ensaio publicado específico." : "As amplitudes desta tela são EXEMPLO."],
      resultado: misto ? "" : "Simulação anual de 2025 (parâmetros de exemplo): com o ramo de 10 kHz a dose de desgaste cai de 53.431,8 para 529,0 (−99,0%, com k = 1).",
    };
    out.porque.refsExtra = ["chen"];
    out.visual = { ripplePp: pp[10000] };
    return out;
  }

  if (c.id === "toleravel") {
    const pp = { 120: 0.01, 300: 0.00, 1000: 0.08, 10000: 0.01 };
    out.titulo = "Ripple de 1 kHz abaixo do limite"; out.sub = "A IA reconhece que não precisa agir. Agir sem necessidade também tem custo."; out.exemplo = true; out.fontes = ["filtro"]; out.alvo = null; out.destaque = null;
    out.sinais = [...sinaisSemRipple, ex("Ripple 1 kHz", pp[1000], "pu pp", 2, "sensor de corrente (exemplo)", "ok"), nd("Temperatura da pilha", "°C"), nd("Pressão do tanque", "bar"), nd("Capacitância do filtro", "%")];
    out.espectro = { pp, mascara: 0 };
    out.passos = [
      { t: "Corrente lida em janelas de 50 ms, antes e depois do filtro.", r: "Mesmo caminho de medição do cenário nocivo." },
      { t: `Goertzel: 1 kHz = ${fmt(pp[1000], 2)} pu pp, abaixo do limite de ${fmt(LIMITE_RIPPLE, 2)}. Classe: triangular 1 kHz (tolerável, hipótese de trabalho).`, r: "Nenhuma frequência acima do limite de dano." },
      { t: "Nenhum ramo é ligado. O filtro de filme, sempre ligado, continua atenuando em segundo plano.", r: "Seletividade: o módulo só age quando há ripple nocivo." },
    ];
    out.acao = { linhas: ["máscara de ramos = 0b0000 (0)", "nenhuma escrita nova no CLP"], retorno: { txt: "Sem comando: o estado dos ramos é mantido", ok: true } };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "O próprio artigo do ensaio observa que, até cerca de 1 kHz, o efeito do ripple sobre a vida útil é mais tênue do que em frequências mais altas.", refs: ["parache"] }],
      alts: ["Ligar o ramo de 1 kHz mesmo assim: gastaria o ramo (e o chaveamento) sem ganho comprovado.", "Alarmar o operador: geraria alarme falso e desgastaria a confiança no sistema."],
      limites: ["A classe de 1 kHz como tolerável é hipótese de trabalho do projeto. Se a amplitude passasse de 0,10, o ramo de 1 kHz seria ligado por precaução.", "Amplitudes desta tela são EXEMPLO."],
      resultado: "Este cenário mostra o valor do classificador: distinguir o ripple nocivo do tolerável evita ação desnecessária.",
    };
    out.porque.refsExtra = [];
    return out;
  }

  if (c.id === "temp") {
    const t = 71, teto = 0.5, pedidoA = Math.min(h.carga_A, teto);
    out.gravidade = "alerta"; out.farol = "ambar"; out.exemplo = true; out.titulo = "Temperatura da pilha acima do limite"; out.sub = "O controlador continua operando, com a carga limitada a 50%."; out.destaque = "eletrolisador"; out.cor = 0xff8a1f; out.fontes = ["eletrolisador"]; out.alvo = "eletrolisador";
    out.sinais = [...sinaisBase(h), nd("Ripple 10 kHz", "pu pp"), ex("Temperatura da pilha", t, "°C", 0, "sensor (exemplo); limite do projeto: 70 °C", "alerta"), nd("Pressão do tanque", "bar"), nd("Capacitância do filtro", "%")];
    out.passos = [
      { t: `A temperatura de ${t} °C chega à API pelo CLP, junto com os outros sensores.`, r: "Leitura por Modbus antes de cada decisão." },
      { t: "Está acima do limite de 70 °C.", r: "LIMITE_TEMP_PILHA_C em controlador/premissas.py. Estimativa do projeto." },
      { t: "O teto de carga das duas pilhas cai para 50%, e o controlador escolhe a melhor carga dentro desse teto.", r: "CARGA_MAX_COM_TEMP_ALTA, aplicada em controlador/restricoes.py. Não há comando de ventilador no projeto." },
    ];
    out.acao = { linhas: ["teto de carga das pilhas = 0,50", `pedido da pilha A = ${fmt(pedidoA, 2)}`], retorno: { txt: h.carga_A <= teto ? "Nesta hora o pedido já estava abaixo do teto, então a carga não muda" : "Pedido reduzido até o teto", ok: true } };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "PEM opera tipicamente entre 50 e 80 °C; acima disso a literatura trata como temperatura elevada, com mais desgaste.", refs: ["bonanno"] }, { t: "A norma exige uma função de segurança de temperatura independente do controle. O teto do controlador não substitui o intertravamento.", refs: ["iso"] }],
      alts: ["Parar no primeiro alarme: perderia produção que ainda é possível em carga reduzida.", "Ignorar a temperatura e seguir só a margem: a regra de segurança vem antes da conta de dinheiro."],
      limites: ["Os 70 °C e o teto de 50% são estimativas do projeto, a calibrar com o fabricante.", "Não há modelo térmico na simulação: a tela mostra a regra, não o efeito dela na temperatura."],
      resultado: "",
    };
    out.porque.refsExtra = [];
    return out;
  }

  if (c.id === "filtro") {
    out.gravidade = "alerta"; out.farol = "ambar"; out.exemplo = true; out.titulo = "Filtro chegou ao limite de aviso"; out.sub = "Manutenção preditiva: avisa antes do fim de vida."; out.destaque = "filtro"; out.cor = 0xf2b441; out.fontes = ["filtro"]; out.alvo = null;
    out.sinais = [...sinaisBase(h), nd("Ripple 10 kHz", "pu pp"), nd("Temperatura da pilha", "°C"), nd("Pressão do tanque", "bar"), ex("Capacitância do filtro", 97, "%", 0, "estimada pela atenuação de 10 kHz (exemplo)", "alerta")];
    out.passos = [
      { t: "Atenuação de 10 kHz medida entre o sensor antes e o sensor depois do filtro.", r: "A capacitância é estimada pela atenuação (método do projeto)." },
      { t: "Capacitância estimada em 97% da inicial, no limite de aviso do projeto.", r: "Aviso em 97% e troca em 95%: estimativas do projeto." },
      { t: "Abrir aviso de manutenção e recalcular a previsão de troca. A planta continua operando.", r: "O filtro ainda protege: o fim de vida é em 95%." },
    ];
    out.acao = { linhas: ["aviso de manutenção registrado", "previsão de troca recalculada (limite de 95%)"], retorno: { txt: "Sem comando ao CLP: a planta segue operando", ok: true } };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "Em capacitores de filme, o fim de vida é convencionalmente definido como queda de 5% da capacitância, e a capacitância cai aos poucos por autocicatrização.", refs: ["gallay"] }],
      alts: ["Esperar a falha: o filtro perde a atenuação sem aviso e o eletrolisador volta a receber ripple nocivo.", "Trocar já: gastaria uma peça que ainda tem vida útil."],
      limites: ["O aviso em 97% é estimativa do projeto (a convenção citada é 5%).", "A estimativa pela atenuação depende da calibração dos dois sensores."],
      resultado: "",
    };
    out.porque.refsExtra = [];
    out.visual = { filtro: 97 };
    return out;
  }

  if (c.id === "sensor") {
    out.gravidade = "falha"; out.farol = "vermelho"; out.exemplo = true; out.titulo = "Sensor de corrente sem resposta"; out.sub = "Sem poder medir, o sistema para as pilhas."; out.destaque = "eletronica"; out.cor = 0xff4d4f; out.fontes = ["eletronica"]; out.alvo = "eletrolisador";
    out.sinais = [...sinaisBase(h), { nome: "Leitura do sensor antes do filtro", valor: null, un: "", casas: 0, origem: "sensor não responde ao CLP (exemplo)", estado: "falha", texto: "sem resposta", exemplo: true }, nd("Temperatura da pilha", "°C"), nd("Pressão do tanque", "bar"), nd("Capacitância do filtro", "%")];
    out.passos = [
      { t: "O programa do sensor de corrente para de responder e o CLP marca a falha num registrador de estado.", r: "Registrador IR14, um bit por sensor." },
      { t: "A API lê o bit antes de decidir e reconhece que está sem uma medição de processo.", r: "Vale para qualquer sensor de processo que pare de responder." },
      { t: "O teto de carga das duas pilhas vai a zero enquanto a falha durar.", r: "controlador/restricoes.py: sensor com falha para as pilhas." },
    ];
    out.acao = { linhas: ["pedido da pilha A = 0,00", "pedido da pilha BC = 0,00"], retorno: { txt: "Pilhas paradas por segurança", ok: true } };
    out.porque = {
      nivel: "projeto",
      evid: [{ t: "O caso foi rodado derrubando o sensor de verdade das 10h às 12h: ver dados_demo/malha_A_falha_sensor.csv e a aba 4.", refs: [] }],
      alts: ["Continuar com um valor estimado: o controlador estaria comandando uma pilha que não consegue medir.", "Manter a última leitura: um valor velho pode esconder uma sobrecorrente."],
      limites: ["Só é detectado o sensor que para de responder. Um sensor travado, que continua respondendo com o mesmo valor, não é detectado hoje: a detecção por resíduo (Jombo et al., 2024) é trabalho futuro."],
      resultado: "Na rodada de 28/04, a margem do dia foi de −R$ 1.933 com o controlador e de −R$ 5.256 com a regra ingênua parada nas mesmas horas.",
    };
    out.porque.refsExtra = ["jombo"];
    return out;
  }

  if (c.id === "clp") {
    out.gravidade = "falha"; out.farol = "vermelho"; out.exemplo = true; out.titulo = "CLP não responde"; out.sub = "Sem confirmação do CLP não há operação: as pilhas ficam paradas."; out.destaque = "modulo"; out.cor = 0xff4d4f; out.fontes = ["eletrolisador"]; out.alvo = "eletrolisador";
    out.sinais = [...sinaisBase(h), { nome: "Resposta do CLP", valor: null, un: "", casas: 0, origem: "sem conexão (exemplo)", estado: "falha", texto: "sem resposta", exemplo: true }, nd("Temperatura da pilha", "°C"), nd("Pressão do tanque", "bar")];
    out.passos = [
      { t: "A API tenta ler os sensores no CLP por Modbus TCP (porta 5020) e a conexão não abre.", r: "Sem o CLP, a API responde com erro 503 e não decide." },
      { t: "A hora é registrada como sem decisão. Nenhuma carga é enviada.", r: "api/main.py, rota /hora_sem_decisao." },
      { t: "As pilhas ficam em zero. Quando o CLP volta, religar conta como partida, com o custo dela.", r: "Se só a API ficasse muda, o watchdog do próprio CLP zeraria as cargas em 60 s." },
    ];
    out.acao = { linhas: ["nenhum pedido enviado", "pilha A = 0,00", "pilha BC = 0,00"], retorno: { txt: "Hora sem decisão: pilhas paradas", ok: false } };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "O caso foi rodado derrubando o CLP de verdade das 10h às 12h: ver dados_demo/malha_A_falha_clp.csv e a aba 4.", refs: [] }, { t: "A norma de segurança exige circuito de controle de segurança próprio, independente deste controle.", refs: ["iso"] }],
      alts: ["Manter a última carga: a planta seguiria operando sem ninguém conferindo os limites.", "Assumir que o comando foi executado: o controlador acreditaria numa carga que não existe."],
      limites: ["O CLP aqui é um programa em Python. O comportamento de um CLP físico não foi testado."],
      resultado: "Na rodada de 28/04, a margem do dia foi de −R$ 1.933 com o controlador e de −R$ 5.256 com a regra ingênua parada nas mesmas horas.",
    };
    out.porque.refsExtra = ["modbus"];
    return out;
  }

  if (c.id === "pressao") {
    out.gravidade = "falha"; out.farol = "vermelho"; out.exemplo = true; out.titulo = "Pressão acima do limite"; out.sub = "O controlador zera a carga; a válvula de alívio mecânica é independente."; out.destaque = "tanque"; out.cor = 0xff4d4f; out.fontes = ["tanque"]; out.alvo = "eletrolisador";
    out.sinais = [...sinaisBase(h), nd("Ripple 10 kHz", "pu pp"), nd("Temperatura da pilha", "°C"), ex("Pressão do tanque", 36.8, "bar", 1, "sensor (exemplo); limite do projeto: 35 bar", "falha"), nd("Capacitância do filtro", "%")];
    out.passos = [
      { t: "A pressão de 36,8 bar chega à API pelo CLP, junto com os outros sensores.", r: "Leitura por Modbus antes de cada decisão." },
      { t: "Está acima do limite de 35 bar.", r: "LIMITE_PRESSAO_BAR em controlador/premissas.py. Estimativa do projeto, abaixo dos 40 barg públicos da EDP." },
      { t: "O teto de carga das duas pilhas vai a zero: a produção para.", r: "controlador/restricoes.py. O intertravamento e a válvula de alívio não dependem deste controle." },
    ];
    out.acao = { linhas: ["pedido da pilha A = 0,00", "pedido da pilha BC = 0,00"], retorno: { txt: "Produção parada por pressão alta", ok: true } };
    out.porque = {
      nivel: "parcial",
      evid: [{ t: "A norma de geradores de hidrogênio por eletrólise tem requisitos de segurança de pressão (cláusula 4.2.3) e de circuito de controle de segurança (4.6.2). Ela não publica os valores de ajuste.", refs: ["iso"] }, { t: "Dado público do piloto: saída do hidrogênio a 40 barg.", refs: ["edp"] }],
      alts: ["Reduzir a carga pela metade: a produção continuaria elevando a pressão.", "Depender só deste controle: a segurança tem de funcionar mesmo se ele falhar."],
      limites: ["Os 36,8 bar são EXEMPLO e os 35 bar são estimativa do projeto."],
      resultado: "",
    };
    out.porque.refsExtra = [];
    return out;
  }
  return out;
}

// ---------- ponte com a maquete 3D ----------
const modelo = (msg) => { const f = $("modelo"); if (f && f.contentWindow) f.contentWindow.postMessage(msg, "*"); };
const HUB = { normal: 0x66b3ff, alerta: 0xf2b441, falha: 0xff4d4f, ok: 0x2fcf7e };

function enviarEstado(h, cont) {
  const d = ES.dados;
  modelo({ t: "estado", hora: h.hora, irrad: h.irradiacao_w_m2, carga: cont.visual.carga ?? Math.min(1, h.consumo_kw / P_NOM_KW), h2fluxo: h.h2_kg_h > 0 ? 1 : 0, nivel: acumH2(d.horas, ES.hora) / (d.resumo.h2_total_kg || 1), farol: cont.farol, filtro: cont.visual.filtro ?? 100, hubCor: HUB[cont.gravidade] });
}

// ---------- renderização ----------
const GRAV = { normal: ["normal", "Operação normal"], alerta: ["alerta", "Atenção"], falha: ["falha", "Falha tratada"] };

// seletor de situações em colunas; "exemplo" continua marcado, para não se confundir com dado da simulação
const CATEGORIAS = [
  { titulo: "Simulação do dia", ids: ["normal", "pico", "baixa", "nuvem", "api"] },
  { titulo: "Corrente e filtro", ids: ["ripple10k", "misto", "toleravel", "filtro"] },
  { titulo: "Processo", ids: ["temp", "pressao"] },
  { titulo: "Instrumentação e comunicação", ids: ["sensor", "clp"] },
];
function renderChips() {
  $("lista-problemas").innerHTML = CATEGORIAS.map((cat) => {
    const itens = cat.ids.map((id) => CENARIOS.find((c) => c.id === id));
    const exemplo = itens[0].grupo === "ex";
    return `<div class="categoria"><h4>${cat.titulo}<span class="origem ${exemplo ? "ex" : ""}">${exemplo ? "Exemplo" : "Simulado"}</span></h4>` +
      itens.map((c) => `<button class="chip" data-id="${c.id}" aria-pressed="false">${c.nome}</button>`).join("") + "</div>";
  }).join("");
  document.querySelectorAll(".chip").forEach((b) => b.addEventListener("click", () => { pausar(); selecionarCenario(b.dataset.id); }));
}

function renderKpis(h) {
  const d = ES.dados;
  const acum = acumH2(d.horas, ES.hora);
  const k = (rot, val, un, pct) => `<div class="kpi"><small>${rot}</small><b>${val}<i>${un}</i></b><div class="barra"><span style="width:${Math.max(0, Math.min(100, pct))}%"></span></div></div>`;
  $("kpis").innerHTML =
    k("Potência solar", fmt(h.sol_kw), "kW", (h.sol_kw / USINA_KW) * 100) +
    k("Consumo do eletrolisador", fmt(h.consumo_kw), "kW", (h.consumo_kw / P_NOM_KW) * 100) +
    k("H₂ nesta hora", fmt(h.h2_kg_h, 2), "kg/h", (h.h2_kg_h / H2_NOM_KG_H) * 100) +
    k("H₂ acumulado no dia", fmt(acum, 1), "kg", (acum / (d.resumo.h2_total_kg || 1)) * 100) +
    `<div class="kpi"><small>Decisão do controlador</small><b style="font-size:17px">${h.acao === "operar" ? "Operar" : h.acao === "esperar" ? "Esperar" : "Sem decisão"}</b><div class="barra"><span style="width:${h.acao === "operar" ? 100 : h.acao === "esperar" ? 30 : 0}%;background:${h.acao === "operar" ? "var(--verde)" : h.acao === "esperar" ? "var(--ambar)" : "var(--vermelho)"}"></span></div></div>` +
    `<div class="kpi"><small>Resposta do CLP</small><b style="font-size:17px">${h.aceito ? "Aceitou" : "Não aceitou"}</b><div class="barra"><span style="width:100%;background:${h.aceito ? "var(--verde)" : "var(--vermelho)"}"></span></div></div>`;
}

function renderHoras() {
  $("horas").innerHTML = ES.dados.horas.map((h, i) => `<button class="hb ${h.acao === "operar" ? "operar" : h.acao === "sem decisão" ? "falha" : ""} ${i === ES.hora ? "sel" : ""}" data-i="${i}" title="${horaTxt(h.hora)}: sol ${fmt(h.sol_kw)} kW, ${h.acao}">${h.hora}</button>`).join("");
  $("horas").querySelectorAll(".hb").forEach((b) => b.addEventListener("click", () => { pausar(); ES.hora = Number(b.dataset.i); renderTudo(true); }));
  $("rot-hora").textContent = `${horaTxt(ES.hora)} de ${ES.dados.dia.split("-").reverse().join("/")}`;
}

function renderIA(h, cont, rapido) {
  const g = GRAV[cont.gravidade];
  $("banner").className = `banner ${g[0]}`;
  $("banner").innerHTML = `<div><b>${cont.titulo} ${cont.exemplo ? '<span class="tag">EXEMPLO</span>' : ""}</b><span>${cont.sub}</span></div>`;
  $("chip-estado").className = `estado ${g[0]}`;
  $("chip-estado").textContent = g[1];

  $("n-sinais").textContent = `${cont.sinais.filter((s) => s.estado !== "nd").length} de ${cont.sinais.length} ativos`;
  $("sinais").innerHTML = cont.sinais.map((s) => {
    const vazio = s.valor === null && !s.texto;
    const valor = s.texto ? s.texto : vazio ? "não simulado" : `${fmt(s.valor, s.casas)} ${s.un}`;
    const tag = s.exemplo && !vazio ? '<span class="tag">EXEMPLO</span> ' : "";
    return `<tr><td><span class="luz ${s.estado === "nd" ? "" : s.estado}"></span></td><td>${s.nome}<small>${tag}${s.origem}</small></td><td class="v ${vazio ? "nd" : ""}">${valor}</td></tr>`;
  }).join("");

  // análise (3 passos) com revelação em sequência
  const rotulos = ["Sinal validado", "Padrão confirmado", "Solução calculada"];
  $("passos").innerHTML = cont.passos.map((p, i) => `<li data-i="${i}"><span class="n">${i + 1}</span><div><b>${rotulos[i]}</b><div class="t">${p.t}</div>${p.r ? `<div class="r">${p.r}</div>` : ""}</div></li>`).join("");

  // espectro
  $("cartao-espectro").hidden = !cont.espectro;
  if (cont.espectro) desenharEspectro(cont.espectro);

  // ação
  $("acao").innerHTML = `<div class="cmd oculto" id="a-cmd">${cont.acao.linhas.map((l) => `<span>${l}</span>`).join("")}</div><div class="ret oculto" id="a-ret">${cont.acao.retorno.txt}</div>`;

  // por que
  const p = cont.porque;
  const refsTodas = [...new Set([...(p.evid || []).flatMap((e) => e.refs), ...(p.refsExtra || [])])];
  $("selo-evid").className = `selo ${p.nivel === "fonte" ? "ok" : "parcial"}`;
  $("selo-evid").textContent = p.nivel === "fonte" ? "com fonte" : p.nivel === "parcial" ? "fonte + decisão do projeto" : "decisão do projeto";
  $("porque").innerHTML =
    (p.evid && p.evid.length ? `<div class="bl"><b>O que a literatura sustenta</b><ul>${p.evid.map((e) => `<li>${e.t} ${refChips(e.refs)}</li>`).join("")}</ul></div>` : "") +
    (p.alts && p.alts.length ? `<div class="bl"><b>Alternativas descartadas</b><ul>${p.alts.map((a) => `<li>${a}</li>`).join("")}</ul></div>` : "") +
    (p.limites && p.limites.length ? `<div class="bl"><b>Limites desta decisão</b><ul>${p.limites.map((a) => `<li>${a}</li>`).join("")}</ul></div>` : "") +
    (p.resultado ? `<div class="bl"><b>Resultado</b>${p.resultado}</div>` : "") +
    (p.refsExtra && p.refsExtra.length ? `<div class="bl"><b>Fontes do projeto</b>${refChips(p.refsExtra)}</div>` : "");

  desenharPrevisao(h);
  rodarSequencia(h, cont, rapido);
}

function desenharEspectro({ pp, mascara }) {
  const W = 380, H = 120, base = 100, topo = 14;
  const maxY = 0.16;
  const Y = (v) => base - (Math.min(v, maxY) / maxY) * (base - topo);
  const larg = 60, gap = (W - 40 - FREQS.length * larg) / (FREQS.length - 1);
  const barras = FREQS.map((f, k) => {
    const x = 20 + k * (larg + gap), v = pp[f], ac = v >= LIMITE_RIPPLE;
    return `<rect x="${x}" y="${Y(v)}" width="${larg}" height="${base - Y(v)}" fill="${ac ? "#ff5a5f" : "#8f89ee"}" rx="3"/><text x="${x + larg / 2}" y="${Y(v) - 3}" text-anchor="middle" style="fill:#262a48;font-size:10px">${fmt(v, 2)}</text><text x="${x + larg / 2}" y="${base + 13}" text-anchor="middle">${f >= 1000 ? f / 1000 + " kHz" : f + " Hz"}</text>${(mascara >> k) & 1 ? `<text x="${x + larg / 2}" y="${topo - 3}" text-anchor="middle" style="fill:#2fb380;font-size:10px">ramo ligado</text>` : ""}`;
  }).join("");
  $("g-esp").innerHTML = `<line x1="10" y1="${Y(LIMITE_RIPPLE)}" x2="${W - 10}" y2="${Y(LIMITE_RIPPLE)}" stroke="#f08a5d" stroke-dasharray="4 3"/><text x="12" y="${Y(LIMITE_RIPPLE) - 3}" style="fill:#f08a5d">limite 0,10 pu pp</text><line x1="10" y1="${base}" x2="${W - 10}" y2="${base}" stroke="#d5d9f0"/>${barras}`;
}

function desenharPrevisao(h) {
  const prev = [h.sol_kw, ...h.previsao_proximas_kw];
  const W = 380, H = 96, base = 78, topo = 8;
  const maxY = Math.max(50, ...prev) * 1.1;
  const larg = (W - 20) / prev.length;
  const barras = prev.map((v, i) => { const alt = (v / maxY) * (base - topo); return `<rect x="${10 + i * larg + 2}" y="${base - alt}" width="${larg - 4}" height="${alt}" fill="${i === 0 ? "#f08a5d" : "#b9b4f5"}" rx="2"/>`; }).join("");
  $("g-prev").innerHTML = `<line x1="10" y1="${base}" x2="${W - 10}" y2="${base}" stroke="#d5d9f0"/>${barras}<text x="10" y="92">agora (${horaTxt(h.hora)})</text><text x="${W - 10}" y="92" text-anchor="end">+${h.previsao_proximas_kw.length} h (previsão)</text><text x="${W - 10}" y="10" text-anchor="end">máx. ${fmt(Math.max(...prev), 0)} kW</text>`;
}

// ---------- sequência animada: dado chega, IA analisa, comando sai, CLP confirma ----------
function logar(txt, tipo) { ES.log.unshift({ h: ES.hora, txt, tipo }); ES.log = ES.log.slice(0, 40); $("log").innerHTML = ES.log.slice(0, 12).map((l) => `<li class="${tipo === undefined ? "" : l.tipo || ""}"><time>${horaTxt(l.h)}</time><span>${l.txt}</span></li>`).join(""); }

function rodarSequencia(h, cont, rapido) {
  const meu = ++ES.token;
  const T = (ms) => (rapido ? ms * 0.35 : ms);
  const passos = $("passos").querySelectorAll("li");
  const ativo = () => meu === ES.token;
  modelo({ t: "destaque", peca: null });
  logar(`${cont.titulo}${cont.exemplo ? " (exemplo)" : ""}`, cont.gravidade === "normal" ? "ok" : cont.gravidade);
  cont.fontes.forEach((f) => { if (f === "solar") modelo({ t: "pulso", peca: "solar", cor: 0xf2b441, ms: 1400 }); else modelo({ t: "pacote", de: f, para: "modulo", cor: 0x66b3ff, dur: T(1100) }); });
  const marca = (i, cls) => setTimeout(() => { if (!ativo()) return; passos[i].classList.add("ok"); if (cls) passos[i].classList.add(cls); }, T(1000 + i * 1200));
  marca(0); marca(1, cont.gravidade === "normal" ? "" : cont.gravidade); marca(2);
  setTimeout(() => { if (!ativo()) return; logar("Sinal validado"); modelo({ t: "pulso", peca: "modulo", cor: 0x66b3ff, ms: 900 }); }, T(1000));
  setTimeout(() => { if (!ativo()) return; logar("Padrão confirmado", cont.gravidade === "normal" ? undefined : cont.gravidade); if (cont.destaque) modelo({ t: "destaque", peca: cont.destaque, cor: cont.cor }); }, T(2200));
  setTimeout(() => { if (!ativo()) return; logar("Solução calculada"); }, T(3400));
  setTimeout(() => {
    if (!ativo()) return;
    $("a-cmd").classList.remove("oculto"); logar(`Comando ao CLP: ${cont.acao.linhas[0]}`);
    if (cont.alvo) modelo({ t: "pacote", de: "modulo", para: cont.alvo, cor: 0x32d6ff, dur: T(1200) });
  }, T(4500));
  setTimeout(() => {
    if (!ativo()) return;
    $("a-ret").classList.remove("oculto"); logar(cont.acao.retorno.txt, cont.acao.retorno.ok ? "ok" : "falha");
    if (cont.alvo) { modelo({ t: "pacote", de: cont.alvo, para: "modulo", cor: cont.acao.retorno.ok ? 0x2fcf7e : 0xff4d4f, dur: T(1100) }); modelo({ t: "pulso", peca: cont.alvo, cor: cont.acao.retorno.ok ? 0x2fcf7e : 0xff4d4f, ms: 1200 }); }
    modelo({ t: "estado", hora: h.hora, irrad: h.irradiacao_w_m2, carga: cont.visual.carga ?? Math.min(1, h.consumo_kw / P_NOM_KW), h2fluxo: h.h2_kg_h > 0 ? 1 : 0, nivel: acumH2(ES.dados.horas, ES.hora) / (ES.dados.resumo.h2_total_kg || 1), farol: cont.farol, filtro: cont.visual.filtro ?? 100, hubCor: cont.acao.retorno.ok ? HUB.ok : HUB[cont.gravidade] });
  }, T(5700));
}

// ---------- aba 2 ----------
const luzTxt = (est, txt) => `<span class="selo"><span class="luz ${est}"></span>${txt}</span>`;

function renderTabelas(h, cont) {
  const d = ES.dados;
  const calc = faraday(h);
  const espec = h.h2_kg_h > 0 ? h.consumo_kw / h.h2_kg_h : null;
  const sol = d.horas.slice(0, ES.hora + 1).reduce((s, x) => s + x.sol_kw, 0);
  const g = GRAV[cont.gravidade];
  $("faixa-cenario").innerHTML = `<span class="estado ${g[0]}">${g[1]}</span><div><b>${ES.cenario.nome}</b> ${cont.exemplo ? '<span class="tag">EXEMPLO</span>' : ""}<div style="color:var(--suave);font-size:12.5px">${horaTxt(h.hora)} de ${d.dia.split("-").reverse().join("/")} · ${cont.sub}</div></div>`;

  $("tab-calc").innerHTML = [
    ["H₂ por Faraday", "m = (ΣI·N)·t·M ÷ 2F, com I em A, N células, M = 2,016 g/mol, F = 96.485 C/mol", `${fmt(calc, 2)} kg/h`],
    ["Corrente da pilha A", "carga × 3.750 A", `${fmt(h.carga_A * A_A, 0)} A`],
    ["Corrente da pilha BC", "carga × 900 A", `${fmt(h.carga_BC * A_BC, 0)} A`],
    ["Consumo específico de referência", "medido na planta real (Silva 2024)", `${fmt(KWH_REF, 2)} kWh/kg`],
    ["Energia solar acumulada", "soma das horas até agora", `${fmt(sol, 0)} kWh`],
    ["H₂ acumulado", "soma das horas até agora", `${fmt(acumH2(d.horas, ES.hora), 1)} kg`],
  ].map((r) => `<tr><td>${r[0]}<small>${r[1]}</small></td><td></td><td class="n">${r[2]}</td></tr>`).join("");

  const okF = Math.abs(h.h2_kg_h - calc) <= TOL_FARADAY * Math.max(calc, 1e-9);
  const desvio = espec === null ? null : (espec - KWH_REF) / KWH_REF;
  const linhas = [
    ["Potência solar", `${fmt(h.sol_kw)} kW`, luzTxt("", "dado de entrada")],
    ["Consumo do eletrolisador", `${fmt(h.consumo_kw)} kW`, luzTxt("", "saída da simulação")],
    ["H₂ produzido na hora", `${fmt(h.h2_kg_h, 2)} kg/h`, luzTxt(okF ? "ok" : "falha", okF ? "confere com Faraday (±1%)" : "não confere com Faraday")],
    ["Consumo específico", espec === null ? "–" : `${fmt(espec, 1)} kWh/kg`, espec === null ? luzTxt("", "sem produção") : luzTxt(Math.abs(desvio) <= TOL_ESPECIFICO ? "ok" : "alerta", `${desvio >= 0 ? "+" : ""}${fmt(desvio * 100, 0)}% da referência (±15%)`)],
    ["Irradiância", `${fmt(h.irradiacao_w_m2, 0)} W/m²`, luzTxt("", "dado de entrada")],
    ["Preço da energia (PLD)", `${fmt(h.pld_r_mwh, 0)} R$/MWh`, luzTxt("", "dado de entrada")],
  ];
  const ex = cont.sinais.filter((s) => ["Ripple 10 kHz", "Ripple 120 Hz", "Ripple 1 kHz", "Temperatura da pilha", "Pressão do tanque", "Capacitância do filtro", "Leitura do sensor antes do filtro", "Eco do CLP", "Comunicação com a API"].includes(s.nome));
  // só entram os valores que este cenário realmente tem: nada de linhas "não simulado" para os demais sensores
  ex.filter((s) => !(s.valor === null && !s.texto)).forEach((s) => { const vazio = s.valor === null && !s.texto; linhas.push([s.nome + (s.exemplo && !vazio ? ' <span class="tag">EXEMPLO</span>' : ""), s.texto || (vazio ? "não simulado" : `${fmt(s.valor, s.casas)} ${s.un}`), luzTxt(vazio ? "" : s.estado === "nd" ? "" : s.estado, vazio ? "sem dado" : s.estado === "ok" ? "dentro do esperado" : s.estado === "alerta" ? "acima do alarme" : "fora do limite")]); });
  $("tab-med").innerHTML = linhas.map((r) => `<tr><td>${r[0]}</td><td class="n">${r[1]}</td><td>${r[2]}</td></tr>`).join("");

  const hs = d.horas;
  grafico($("g-sol"), { series: [{ v: hs.map((x) => x.sol_kw), cor: "#f08a5d", nome: "sol" }, { v: hs.map((x) => x.consumo_kw), cor: "#6c63e8", nome: "consumo" }], cursor: ES.hora, un: "kW" });
  let a = 0;
  grafico($("g-h2"), { series: [{ v: hs.map((x) => (a += x.h2_kg_h)), cor: "#6c63e8", nome: "H₂ acumulado", area: true }], cursor: ES.hora, un: "kg" });
  grafico($("g-pld"), { series: [{ v: hs.map((x) => x.pld_r_mwh), cor: "#f08a5d", nome: "PLD" }], cursor: ES.hora, un: "R$/MWh", ymin: 0 });
  const r = d.resumo;
  desenharRosca(r);
  $("resumo-dia").innerHTML = [["H₂ no dia", `${fmt(r.h2_total_kg, 1)} kg`], ["Horas operando", `${r.horas_operando} h`], ["Recusas do CLP", `${r.clp_recusas}`], ["Energia solar", `${fmt(r.sol_total_kwh, 0)} kWh`], ["Energia consumida", `${fmt(r.consumo_total_kwh, 0)} kWh`], ["Aproveitamento do sol", `${fmt((r.consumo_total_kwh / r.sol_total_kwh) * 100, 0)}%`]].map((x) => `<div><small>${x[0]}</small><b>${x[1]}</b></div>`).join("");
}

// rosca: parte do sol do dia que virou consumo (mesmos totais do resumo do dia)
function desenharRosca(r) {
  const parte = r.sol_total_kwh > 0 ? Math.max(0, Math.min(1, r.consumo_total_kwh / r.sol_total_kwh)) : 0;
  const raio = 60, C = 2 * Math.PI * raio;
  $("g-rosca").innerHTML = `<circle cx="80" cy="80" r="${raio}" fill="none" stroke="#f08a5d" stroke-width="18"/>
    <circle cx="80" cy="80" r="${raio}" fill="none" stroke="#6c63e8" stroke-width="18" stroke-dasharray="${parte * C} ${C}" transform="rotate(-90 80 80)"/>
    <text x="80" y="82" text-anchor="middle" style="fill:#262a48;font-size:28px;font-weight:700">${fmt(parte * 100, 0)}%</text>
    <text x="80" y="101" text-anchor="middle" style="fill:#7b819f;font-size:11px">aproveitado</text>`;
}

// busca: esconde os problemas que não combinam e apaga as ferramentas da malha que não combinam
function buscar(texto) {
  const alvo = texto.trim().toLowerCase();
  const combina = (el) => alvo === "" || el.textContent.toLowerCase().includes(alvo);
  document.querySelectorAll(".chip").forEach((b) => { b.hidden = !combina(b); });
  document.querySelectorAll(".categoria").forEach((c) => { c.hidden = !c.querySelector(".chip:not([hidden])"); });
  document.querySelectorAll(".no").forEach((g) => { g.style.opacity = combina(g) ? "" : ".2"; });
}

function grafico(svg, { series, cursor, un, ymin = 0 }) {
  const W = 400, H = 210, L = 42, R = 10, T = 14, B = 24;
  const ymax = Math.max(1, ...series.flatMap((s) => s.v)) * 1.08;
  const X = (i) => L + (i / 23) * (W - L - R), Y = (v) => H - B - ((v - ymin) / (ymax - ymin)) * (H - B - T);
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((k) => ymin + k * (ymax - ymin));
  let s = ticks.map((t) => `<line x1="${L}" y1="${Y(t)}" x2="${W - R}" y2="${Y(t)}" stroke="#e8eaf7"/><text class="eixo" x="${L - 5}" y="${Y(t) + 3}" text-anchor="end">${fmt(t, ymax < 10 ? 1 : 0)}</text>`).join("");
  s += [0, 4, 8, 12, 16, 20, 23].map((i) => `<text class="eixo" x="${X(i)}" y="${H - 8}" text-anchor="middle">${i}h</text>`).join("");
  // o traço cresce até a hora atual (cursor); o resto do dia aparece tracejado e apagado
  series.forEach((sr) => {
    const todos = sr.v.map((v, i) => `${X(i)},${Y(v)}`).join(" ");
    const ate = sr.v.slice(0, cursor + 1).map((v, i) => `${X(i)},${Y(v)}`).join(" ");
    if (sr.area) s += `<polygon points="${L},${Y(ymin)} ${ate} ${X(cursor)},${Y(ymin)}" fill="${sr.cor}" opacity=".18"/>`;
    s += `<polyline points="${todos}" fill="none" stroke="${sr.cor}" stroke-width="1.2" stroke-dasharray="3 4" opacity=".35"/>`;
    s += `<polyline points="${ate}" fill="none" stroke="${sr.cor}" stroke-width="2.4"/>`;
  });
  s += `<line x1="${X(cursor)}" y1="${T}" x2="${X(cursor)}" y2="${H - B}" stroke="#6c63e8" stroke-dasharray="4 3"/>`;
  s += series.map((sr, k) => `<circle cx="${X(cursor)}" cy="${Y(sr.v[cursor])}" r="4" fill="${sr.cor}"/><text class="eixo" x="${L + 6 + k * 90}" y="${T + 8}" style="fill:${sr.cor}">${sr.nome}</text>`).join("");
  s += `<text class="eixo" x="${W - R}" y="${T + 8}" text-anchor="end">${un}</text>`;
  svg.innerHTML = s;
}

// ---------- aba 3 ----------
const NOS = [
  { id: "wokwi", curto: "HTTP", nome: "Wokwi", status: "confirmado", liga: "HTTP até a API, pelo túnel (GET /oi e POST /decisao)", papel: "Simulador de ESP32 no navegador. O sketch do módulo de medição fez GET /oi e POST /decisao na API e recebeu a decisão do controlador.", prova: "Log da rodada limpa de 15/12/2026 (HTTP 200 nas duas chamadas) e print do monitor serial.", imagem: "../docs/registro_2026-12-15/wokwi_print_rodada_limpa.jpg", url: () => LINK_WOKWI, pend: "Colar a URL do projeto Wokwi salvo em LINK_WOKWI (painel/apresentacao.js)." },
  { id: "scada", curto: "Modbus TCP", nome: "ScadaBR", status: "confirmado", liga: "Modbus TCP (leitura dos pontos do CLP)", papel: "Tela de supervisão. Lê os pontos do CLP simulado por Modbus TCP.", prova: "Instalado e lendo o CLP (4 pontos na fonte \"CLP demonstração\").", url: () => "http://localhost:8080/ScadaBR/", pend: "Só abre no computador onde o ScadaBR está rodando (porta 8080). Para a banca, usar print." },
  { id: "sam", curto: "conferência anual", nome: "SAM (NREL)", status: "em revisão", liga: "Conferência da geração anual (fora do laço de controle)", papel: "Referência de geração solar anual: 4.999 MWh, comparada com o modelo próprio (5.065 MWh), diferença de 1,3%.", prova: "O número consta na conferência do projeto.", pend: "Falta comprovar a execução: salvar o caso do SAM e fazer um print (docs/midia/sam_caso.png). O TCC e o back-end serão corrigidos depois." },
  { id: "proteus", curto: "circuito (proposta)", nome: "Proteus", status: "a comprovar", liga: "Simulação do circuito de medição (proposta)", papel: "Simulação eletrônica do circuito de medição. É uma ferramenta confirmada por você para a apresentação, mas ainda sem registro no projeto.", prova: "Nenhuma: não há arquivo, log nem menção no repositório.", pend: "Gravar vídeo ou print da simulação (docs/midia/proteus.mp4) e definir o papel dela. O TCC e o back-end serão corrigidos depois." },
  { id: "nodered", curto: "canal visual", nome: "Node-RED", status: "em revisão", liga: "Canal visual das mensagens (papel a definir)", papel: "Instalado com dashboard FlowFuse e o nó de Modbus. Os documentos do projeto divergem: um diz que foi descartado, outro que é o canal visual.", prova: "Instalação registrada em docs/resumo_completo_para_explicar.md.", pend: "Definir o papel e fazer um print do fluxo (docs/midia/nodered.png)." },
  { id: "cloudflare", curto: "túnel HTTPS", nome: "Cloudflare Tunnel", status: "confirmado", liga: "Túnel HTTPS até a API (porta 8000)", papel: "Túnel temporário que expôs a API ao Wokwi em 15/12/2026. Já encerrado.", prova: "Log em docs/registro_2026-12-15/tunel_cloudflared.log." },
  { id: "github", curto: "versionamento", nome: "GitHub", status: "confirmado", liga: "Versionamento do código e da documentação", papel: "Repositório público do projeto, com o código, os testes e os registros.", prova: "Repositório tcc-eletrolisador.", url: () => "https://github.com/igorkauanascimentos-ui/tcc-eletrolisador" },
  { id: "excel", curto: "conferência de 1 dia", nome: "Excel", status: "confirmado", liga: "Conferência de um dia com fórmulas abertas", papel: "Planilha que refaz um dia da simulação com fórmulas abertas. Diferença entre a planilha e o modelo: zero (total de −R$ 1.457,56).", prova: "docs/registro_2026-12-13/planilha_conferencia_2025-04-28.xlsx" },
  { id: "clp", curto: "Modbus TCP 5020", nome: "CLP simulado", status: "confirmado", liga: "Modbus TCP, porta 5020 (pedido e eco)", papel: "Servidor Modbus TCP em Python. Recebe o pedido do controlador, confere os limites e confirma a execução.", prova: "Código em clp/servidor.py. A suíte tem 301 testes, que passam com a malha ligada (16/12/2026)." },
];
const COR_ST = { "confirmado": "#2fcf7e", "em revisão": "#f2b441", "a comprovar": "#7c8ea6" };
let noSel = "wokwi";

function renderRede() {
  const cx = 500, cy = 320, rx = 365, ry = 235;
  const pos = NOS.map((n, i) => { const a = -Math.PI / 2 + (i * 2 * Math.PI) / NOS.length; return { x: cx + rx * Math.cos(a), y: cy + ry * Math.sin(a) }; });
  const arestas = NOS.map((n, i) => {
    const p = pos[i], mx = cx + (p.x - cx) * 0.56, my = cy + (p.y - cy) * 0.56;
    return `<line class="aresta ${n.status === "confirmado" ? "" : "fraca"}" x1="${cx}" y1="${cy}" x2="${p.x}" y2="${p.y}" stroke="${COR_ST[n.status]}"/><text x="${mx}" y="${my - 5}" text-anchor="middle" style="fill:#7b819f;font-size:10.5px;paint-order:stroke;stroke:#ffffff;stroke-width:4px">${(n.curto || n.liga.split(" (")[0].split(",")[0])}</text>`;
  }).join("");
  const nos = NOS.map((n, i) => { const p = pos[i]; return `<g class="no ${n.id === noSel ? "sel" : ""}" data-id="${n.id}" tabindex="0" role="button" aria-label="${n.nome}, ${n.status}"><rect class="cx" x="${p.x - 88}" y="${p.y - 32}" width="176" height="64" rx="12" stroke="${COR_ST[n.status]}"/><text x="${p.x}" y="${p.y - 2}" style="fill:#262a48;font-size:14px;font-weight:600">${n.nome}</text><text x="${p.x}" y="${p.y + 16}" style="fill:${COR_ST[n.status]};font-size:11.5px">${n.status}</text></g>`; }).join("");
  $("rede").innerHTML = `<defs><radialGradient id="gh"><stop offset="0" stop-color="#ebe9fd"/><stop offset="1" stop-color="#f6f7ff"/></radialGradient></defs>${arestas}<g><circle cx="${cx}" cy="${cy}" r="96" fill="url(#gh)" stroke="#6c63e8" stroke-width="3"/><circle cx="${cx}" cy="${cy}" r="108" fill="none" stroke="#6c63e8" stroke-opacity=".3"/><text x="${cx}" y="${cy - 14}" text-anchor="middle" style="fill:#262a48;font-size:17px;font-weight:700">Supercontrolador</text><text x="${cx}" y="${cy + 8}" text-anchor="middle" style="fill:#262a48;font-size:17px;font-weight:700">H₂</text><text x="${cx}" y="${cy + 30}" text-anchor="middle" style="fill:#7b819f;font-size:12px">controlador + API</text></g>${nos}`;
  $("rede").querySelectorAll(".no").forEach((g) => { const f = () => { noSel = g.dataset.id; renderRede(); renderDetalhe(); buscar($("busca").value); }; g.addEventListener("click", f); g.addEventListener("keydown", (e) => { if (e.key === "Enter") f(); }); });
}

function renderDetalhe() {
  const n = NOS.find((x) => x.id === noSel);
  const cont = { c: NOS.filter((x) => x.status === "confirmado").length, r: NOS.filter((x) => x.status === "em revisão").length, p: NOS.filter((x) => x.status === "a comprovar").length };
  const url = n.url ? n.url() : "";
  $("detalhe").innerHTML = `
    <div class="contagem"><span class="chipst" style="color:#2fcf7e;border-color:#1d6b49">${cont.c} confirmadas</span><span class="chipst" style="color:#f2b441;border-color:#7a5a17">${cont.r} em revisão</span><span class="chipst" style="color:#7c8ea6;border-color:#3a4a60">${cont.p} a comprovar</span></div>
    <h2>${n.nome}<span class="chipst" style="color:${COR_ST[n.status]};border-color:${COR_ST[n.status]}">${n.status}</span></h2>
    <p class="papel">${n.papel}</p>
    <div class="evid"><b>Como se liga ao supercontrolador</b><br>${n.liga}</div>
    <div class="evid"><b>Prova</b><br>${n.prova}${n.prova.includes("docs/") || n.prova.includes("clp/") ? "" : ""}</div>
    ${n.imagem ? `<img src="${n.imagem}" alt="Print do ${n.nome}" onerror="this.style.display='none'">` : ""}
    ${n.pend ? `<div class="evid" style="border-color:#7a5a17"><b style="color:#f2b441">Pendência</b><br>${n.pend}</div>` : ""}
    ${url ? `<p style="margin-top:12px"><button style="background:var(--azul);border-color:var(--azul)" onclick="window.open('${url}','_blank')">Abrir em nova aba</button></p>` : n.id === "wokwi" ? '<p style="margin-top:12px;color:var(--ambar);font-size:12.5px">Link do projeto ainda não informado.</p>' : ""}`;
}

function renderFontes() {
  const ordem = ["parache", "gallay", "endrodi", "bonanno", "iso", "modbus", "jombo", "rsc", "p2h", "chen", "edp", "tegani", "silva"];
  $("tab-fontes").innerHTML = ordem.map((id) => { const r = REFS[id]; return `<tr><td>${r.url ? `<a href="${r.url}" target="_blank" rel="noopener" style="color:var(--azul2)">${r.curto}</a>` : r.curto}<small>${r.cit}</small></td><td>${r.sustenta}</td><td><small>${r.conf}</small></td></tr>`; }).join("");
  $("lista-sem-fonte").innerHTML = SEM_FONTE.map((t) => `<li>${t}</li>`).join("");
}

// ---------- cartão da peça clicada na maquete ----------
const PECAS = {
  eletrolisador: { nome: "Eletrolisador PEM (contêiner Hytron)", tipo: "planta", resumo: "Eletrolisador PEM modular de 1,25 MW, 22,3 kg/h de H₂ e saída a 40 barg (dados públicos da EDP, GESEL/UFRJ 2023). Número de células e tensão são estimativas do projeto.", lin: (h) => [["Pedido da pilha A", `${fmt(h.carga_A * 100, 0)}%`], ["Corrente da pilha A", `${fmt(h.carga_A * A_A, 0)} A`], ["Consumo", `${fmt(h.consumo_kw)} kW`], ["H₂ nesta hora", `${fmt(h.h2_kg_h, 2)} kg/h`]] },
  eletronica: { nome: "Contêiner de eletrônica de potência", tipo: "planta", resumo: "Na maquete, abriga os quadros e o retificador que alimenta as pilhas. Topologia e frequência do conversor não são públicas: são estimativas do projeto.", lin: (h, c) => [["Ripple 10 kHz", c.sinais.find((s) => s.nome === "Ripple 10 kHz" && s.valor !== null) ? `${fmt(c.sinais.find((s) => s.nome === "Ripple 10 kHz").valor, 2)} pu pp (exemplo)` : "não simulado"]] },
  skid: { nome: "Skid de tubulação", tipo: "planta", resumo: "Quadro externo com as linhas de água de alimentação, hidrogênio (amarelo) e respiro de oxigênio.", lin: (h) => [["H₂ nesta hora", `${fmt(h.h2_kg_h, 2)} kg/h`]] },
  resfriador: { nome: "Resfriador seco", tipo: "planta", resumo: "Rejeita o calor do eletrolisador. Na maquete, os ventiladores giram mais rápido quanto maior o consumo. Não há modelo térmico na simulação.", lin: (h) => [["Consumo", `${fmt(h.consumo_kw)} kW`]] },
  tubovia: { nome: "Tubovia de H₂", tipo: "planta", resumo: "Linha amarela que leva o hidrogênio do skid ao tanque. As partículas aparecem quando há produção.", lin: (h) => [["Produção", h.h2_kg_h > 0 ? "em andamento" : "parada"]] },
  tanque: { nome: "Tanque de H₂", tipo: "planta", resumo: "Armazena o hidrogênio. O visor ao lado mostra o H₂ acumulado do dia em relação ao total do dia simulado. Referência pública da EDP: saída a 40 barg.", lin: (h, c, d, i) => [["H₂ acumulado", `${fmt(acumH2(d.horas, i), 1)} kg`], ["Nível do visor", `${fmt((acumH2(d.horas, i) / (d.resumo.h2_total_kg || 1)) * 100, 0)}%`]] },
  solar: { nome: "Usina solar dedicada (3 MWp)", tipo: "planta", resumo: "Usina com trackers de um eixo. A maquete encurta a distância até ela. Os trackers acompanham a hora do dia no painel.", lin: (h) => [["Potência disponível", `${fmt(h.sol_kw)} kW`], ["Irradiância", `${fmt(h.irradiacao_w_m2, 0)} W/m²`]] },
  ute: { nome: "UTE Pecém (contexto)", tipo: "contexto", resumo: "Termelétrica do Pecém ao fundo, só como contexto da maquete.", lin: () => [] },
  modulo: { nome: "Módulo do TCC (ESP32 + CLP simulado)", tipo: "proposto", resumo: "Proposta do TCC: ESP32 com ADC externo de 16 bits e dois sensores de corrente, falando com a API e com o CLP. Não existe na planta real. Aparece na maquete só para mostrar onde ele ficaria.", lin: (h) => [["Decisão", h.acao], ["Resposta do CLP", h.aceito ? "aceitou" : "não aceitou"]] },
  filtro: { nome: "Filtro de capacitores de filme", tipo: "proposto", resumo: "Proposta do TCC: banco de capacitores de filme ligado o tempo todo entre o retificador e o eletrolisador, para atenuar o ripple de 10 kHz. Não existe na planta real.", lin: (h, c) => [["Capacitância estimada", c.sinais.find((s) => s.nome === "Capacitância do filtro" && s.valor !== null) ? `${fmt(c.sinais.find((s) => s.nome === "Capacitância do filtro").valor, 0)}% (exemplo)` : "não simulada"]] },
};

function mostrarPeca(n) {
  ES.sel = n;
  modelo({ t: "selecionar", peca: n });
  const el = $("cartao-peca");
  if (!n || !PECAS[n]) { el.hidden = true; return; }
  const p = PECAS[n], h = ES.dados.horas[ES.hora];
  const tipo = p.tipo === "proposto" ? '<span class="tag">PROPOSTO NO TCC</span>' : p.tipo === "contexto" ? '<span class="tag" style="color:#7b819f;background:#eceefe">CONTEXTO</span>' : "";
  el.hidden = false;
  el.innerHTML = `<button class="fechar" aria-label="Fechar">×</button><h4>${p.nome} ${tipo}</h4><p>${p.resumo}</p>${p.lin(h, ES.cont, ES.dados, ES.hora).map((l) => `<div class="lin"><span>${l[0]}</span><b>${l[1]}</b></div>`).join("")}`;
  el.querySelector(".fechar").addEventListener("click", () => mostrarPeca(null));
}

// ---------- controle ----------
async function carregarDia(arq) { const r = await fetch(arq); ES.dados = await r.json(); ES.arquivo = arq; $("dia").value = arq; }

async function selecionarCenario(id) {
  const c = CENARIOS.find((x) => x.id === id);
  ES.cenario = c;
  document.querySelectorAll(".chip").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id)));
  if (ES.arquivo !== c.arquivo) await carregarDia(c.arquivo);
  ES.hora = resolverHora(c, ES.dados);
  renderTudo(false);
}

function renderTudo(rapido) {
  const d = ES.dados, h = d.horas[ES.hora], c = ES.cenario;
  ES.cont = conteudo(c, d, ES.hora);
  const descr = { sim: "Resultado da simulação do dia 28/04/2025. O controlador decidiu com estes números.", ex: "EXEMPLO ilustrativo: os valores deste problema foram escolhidos para mostrar o raciocínio da IA. Os limites vêm da literatura ou são adotados pelo projeto, como indicado." }[c.grupo];
  const roteiro = "Simulação roteirizada: as horas 12 e 13 foram marcadas como falha pelo gerador dos dados (painel/gerar_dados.py), sem derrubar programa nenhum. As rodadas com falha de verdade, em que o programa é derrubado, estão na aba 4.";
  $("desc-cenario").innerHTML = `<b>${c.nome}.</b> ${c.id === "api" ? roteiro : descr}`;
  renderKpis(h);
  renderHoras();
  renderIA(h, ES.cont, rapido);
  renderTabelas(h, ES.cont);
  if (ES.pronto) { enviarEstado(h, ES.cont); }
  if (ES.sel) mostrarPeca(ES.sel);
}

function avancar(delta) {
  const n = ES.dados.horas.length;
  ES.hora = Math.min(n - 1, Math.max(0, ES.hora + delta));
  renderTudo(ES.rodando);
  if (ES.hora === n - 1) pausar();
}
const INTERVALO_HORA_MS = 9000;   // uma hora simulada a cada 9 s (antes 4,2 s): dá tempo de ler cada passo
function reproduzir() { if (ES.rodando) return pausar(); ES.rodando = true; $("play").textContent = "Pausar"; ES.timer = setInterval(() => avancar(1), INTERVALO_HORA_MS); avancar(0); }
function pausar() { ES.rodando = false; clearInterval(ES.timer); $("play").textContent = "Reproduzir"; }

function mostrarAba(aba) {
  document.querySelectorAll("nav.abas button").forEach((b) => b.setAttribute("aria-selected", String(b.dataset.aba === aba)));
  document.querySelectorAll("main .vista").forEach((v) => v.classList.remove("ativa"));
  $({ "3d": "v-3d", tab: "v-tab", int: "v-int", prova: "v-prova" }[aba]).classList.add("ativa");
  document.body.classList.toggle("so-prova", aba === "prova");
  const pv = $("prova"); if (aba === "prova" && !pv.src) pv.src = pv.dataset.src;
}

window.addEventListener("message", (ev) => {
  const f = $("modelo");
  if (!f || ev.source !== f.contentWindow) return;
  const m = ev.data;
  if (m.t === "pronto") {
    ES.pronto = true; $("carregando").classList.add("oculto");
    modelo({ t: "vista", nome: "geral" });
    const h = ES.dados.horas[ES.hora]; enviarEstado(h, ES.cont);
    renderIA(h, ES.cont, true);
  } else if (m.t === "clique") {
    mostrarPeca(m.peca || null);
    if (m.peca) { const v = { eletrolisador: "eletrolisador", eletronica: "eletronica", filtro: "eletronica", skid: "skid", tubovia: "skid", resfriador: "eletrolisador", tanque: "tanque", solar: "solar", modulo: "modulo", ute: "geral" }[m.peca]; if (v) modelo({ t: "vista", nome: v }); }
  }
});

async function iniciar() {
  const q = new URLSearchParams(location.hash.slice(1));
  renderChips(); renderRede(); renderDetalhe(); renderFontes();
  $("busca").addEventListener("input", (e) => buscar(e.target.value));
  document.querySelectorAll("nav.abas button").forEach((b) => b.addEventListener("click", () => mostrarAba(b.dataset.aba)));
  document.querySelectorAll(".barra3d [data-vista]").forEach((b) => b.addEventListener("click", () => modelo({ t: "vista", nome: b.dataset.vista })));
  $("bt-rotulos").addEventListener("click", (e) => { const on = e.currentTarget.getAttribute("aria-pressed") !== "true"; e.currentTarget.setAttribute("aria-pressed", String(on)); modelo({ t: "rotulos", on }); });
  $("bt-girar").addEventListener("click", (e) => { const on = e.currentTarget.getAttribute("aria-pressed") !== "true"; e.currentTarget.setAttribute("aria-pressed", String(on)); modelo({ t: "girar", on }); });
  $("play").addEventListener("click", reproduzir);
  $("avancar").addEventListener("click", () => { pausar(); avancar(1); });
  $("voltar").addEventListener("click", () => { pausar(); avancar(-1); });
  $("dia").addEventListener("change", (e) => selecionarCenario(e.target.value.includes("falha") ? "api" : "normal"));
  await selecionarCenario(q.get("cenario") && CENARIOS.some((c) => c.id === q.get("cenario")) ? q.get("cenario") : "normal");
  if (q.get("hora")) { ES.hora = Number(q.get("hora")); renderTudo(true); }
  if (q.get("aba")) mostrarAba(q.get("aba"));
  if (q.get("no") && NOS.some((n) => n.id === q.get("no"))) { noSel = q.get("no"); renderRede(); renderDetalhe(); }
  setTimeout(() => { if (!ES.pronto) { $("msg-carga").innerHTML = "A maquete 3D não respondeu. Ela carrega o three.js pela internet: confira a conexão e recarregue a página."; document.querySelector(".giro").style.display = "none"; } }, 25000);
}
iniciar();
