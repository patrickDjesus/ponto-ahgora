/* Ponto: a página da ferramenta (visual do crachá).
   Segurança: tudo que vem do servidor entra na tela com textContent/setAttribute.
   innerHTML só é usado para os desenhos fixos (ícones, presilha, chip). */
const SVG = {
  navPessoa: '<svg viewBox="0 0 24 24"><g class="pula"><circle cx="12" cy="7.5" r="4.2" fill="currentColor"/><path class="t" d="M4 21a8 8 0 0 1 16 0z" fill="currentColor"/></g></svg>',
  navPredio: '<svg viewBox="0 0 24 24"><g class="pula"><path class="t" d="M3.5 10.5 12 4.3l8.5 6.2V21h-17z" fill="currentColor"/><path d="M2.5 11 12 4l9.5 7" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><rect x="9.5" y="14" width="5" height="7" rx="1.2" fill="currentColor"/></g></svg>',
  navBalao: '<svg viewBox="0 0 24 24"><g class="pula"><path class="t" d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z" fill="currentColor"/><circle cx="8" cy="12" r="1.5" fill="currentColor"/><circle cx="12" cy="12" r="1.5" fill="currentColor"/><circle cx="16" cy="12" r="1.5" fill="currentColor"/></g></svg>',
  buscar: '<svg viewBox="0 0 24 24"><g class="lupa"><circle class="t" cx="10.5" cy="10.5" r="7" fill="currentColor"/><circle cx="10.5" cy="10.5" r="7" fill="none" stroke="currentColor" stroke-width="2.6"/><path d="M15.8 15.8 20.5 20.5" stroke="currentColor" stroke-width="3.6" stroke-linecap="round"/><path class="reflexo" d="M7.2 9.2a3.8 3.8 0 0 1 2.6-2.6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" opacity=".6"/></g></svg>',
  copiar: '<svg viewBox="0 0 24 24"><rect class="t folha-a" x="3" y="2.5" width="12" height="15" rx="3" fill="currentColor"/><g class="folha-b"><rect x="8.5" y="6.5" width="12.5" height="15" rx="3" fill="currentColor"/><rect x="11.5" y="10.5" width="6.5" height="1.9" rx=".95" style="fill:var(--cor-btn,#15181B)"/><rect x="11.5" y="14.2" width="4.5" height="1.9" rx=".95" style="fill:var(--cor-btn,#15181B)"/></g></svg>',
  feito: '<svg viewBox="0 0 24 24"><circle class="pop" cx="12" cy="12" r="9.5" fill="currentColor"/><path class="risco" d="M7.8 12.4l2.9 2.9 5.6-6" fill="none" style="stroke:var(--sinal)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  girar: '<svg viewBox="0 0 24 24"><circle class="t" cx="12" cy="12" r="9.5" fill="currentColor"/><g class="giro"><path d="M17 8.6A6 6 0 1 0 18 12.4" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/><path d="M14.2 5.6 19 5.2l-.6 4.8z" fill="currentColor" stroke="currentColor" stroke-width="1.2" stroke-linejoin="round"/></g></svg>',
  trocar: '<svg viewBox="0 0 24 24"><rect class="t cel-a" x="2.5" y="3.5" width="8.5" height="15" rx="2.4" fill="currentColor"/><g class="cel-b"><rect x="13" y="5.5" width="8.5" height="15" rx="2.4" fill="currentColor"/><rect x="15.8" y="17.2" width="3" height="1.5" rx=".75" style="fill:var(--cor-btn)"/></g></svg>',
  adicionar: '<svg viewBox="0 0 24 24"><circle cx="9" cy="7.5" r="4" fill="currentColor"/><path class="t" d="M2 20.5a7 7 0 0 1 14 0z" fill="currentColor"/><g class="badge"><circle cx="18.5" cy="11" r="4.3" style="fill:var(--sinal)"/><rect x="17.6" y="8.8" width="1.8" height="4.4" rx=".9" fill="#FFFFFF"/><rect x="16.3" y="10.1" width="4.4" height="1.8" rx=".9" fill="#FFFFFF"/></g></svg>',
  colar: '<svg viewBox="0 0 24 24"><rect class="t" x="4" y="4" width="16" height="18" rx="3" fill="currentColor"/><rect class="presilha-ico" x="8.5" y="2" width="7" height="4.6" rx="1.6" fill="currentColor"/><g class="linhas"><rect x="7.5" y="9.5" width="9" height="2" rx="1" fill="currentColor"/><rect x="7.5" y="13.3" width="6" height="2" rx="1" fill="currentColor"/><rect x="7.5" y="17" width="7.5" height="2" rx="1" fill="currentColor"/></g></svg>',
  criar: '<svg viewBox="0 0 24 24"><rect x="3.5" y="2.5" width="11.5" height="19" rx="3" fill="currentColor"/><rect x="5.7" y="5" width="7.1" height="12.3" rx="1.3" style="fill:var(--cor-btn,#15181B)" opacity=".45"/><g class="badge"><circle cx="18.3" cy="6.3" r="4.4" style="fill:var(--sinal)"/><rect x="17.4" y="4.1" width="1.8" height="4.4" rx=".9" fill="#FFFFFF"/><rect x="16.1" y="5.4" width="4.4" height="1.8" rx=".9" fill="#FFFFFF"/></g></svg>',
  lixeira: '<svg viewBox="0 0 24 24"><path class="t" d="M5.5 8.5h13l-1 11.7a2 2 0 0 1-2 1.8h-7a2 2 0 0 1-2-1.8z" fill="currentColor"/><g class="tampa"><rect x="3.5" y="5" width="17" height="2.6" rx="1.3" fill="currentColor"/><rect x="9" y="2.5" width="6" height="3.2" rx="1.3" fill="currentColor"/></g><rect x="9.4" y="11" width="1.8" height="7.5" rx=".9" fill="currentColor"/><rect x="12.8" y="11" width="1.8" height="7.5" rx=".9" fill="currentColor"/></svg>',
  salvar: '<svg viewBox="0 0 24 24"><path class="t" d="M7 19.5a5 5 0 0 1-.7-9.95A6.5 6.5 0 0 1 18.9 10 4.8 4.8 0 0 1 18 19.5z" fill="currentColor"/><g class="subir"><rect x="10.8" y="10.5" width="2.4" height="7" rx="1.2" fill="currentColor"/><path d="M8.6 13.2 12 9.8l3.4 3.4" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g></svg>',
  entrar: '<svg viewBox="0 0 24 24"><rect class="t" x="11" y="3" width="10" height="18" rx="2.5" fill="currentColor"/><g class="seta-entra"><rect x="2.5" y="10.8" width="11" height="2.4" rx="1.2" fill="currentColor"/><path d="M10.5 7.8 14.7 12l-4.2 4.2" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g></svg>',
  arquivar: '<svg viewBox="0 0 24 24"><path class="t" d="M4.5 9h15v10a2.5 2.5 0 0 1-2.5 2.5H7A2.5 2.5 0 0 1 4.5 19z" fill="currentColor"/><g class="tampa"><rect x="2.5" y="4" width="19" height="4.5" rx="1.5" fill="currentColor"/></g><rect x="9.5" y="12" width="5" height="2.2" rx="1.1" fill="currentColor"/></svg>',
  etiqueta: '<svg viewBox="0 0 24 24"><g class="etiqueta"><path class="t" d="M3 5a2 2 0 0 1 2-2h6.2a2 2 0 0 1 1.4.6l8.2 8.2a2 2 0 0 1 0 2.8l-6.2 6.2a2 2 0 0 1-2.8 0L3.6 12.6A2 2 0 0 1 3 11.2z" fill="currentColor"/><circle cx="8" cy="8" r="2.1" fill="currentColor"/></g></svg>',
  naoAchou: '<svg viewBox="0 0 24 24"><circle class="t" cx="10.5" cy="10.5" r="7" fill="currentColor"/><circle cx="10.5" cy="10.5" r="7" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M15.8 15.8 20.5 20.5" stroke="currentColor" stroke-width="3.2" stroke-linecap="round"/><path d="m8.3 8.3 4.4 4.4m0-4.4-4.4 4.4" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
  navEngrenagem: '<svg viewBox="0 0 24 24"><g class="pula"><path class="t" d="M10.3 2.5h3.4l.6 2.6 2.3 1 2.3-1.4 2.4 2.4-1.4 2.3 1 2.3 2.6.6v3.4l-2.6.6-1 2.3 1.4 2.3-2.4 2.4-2.3-1.4-2.3 1-.6 2.6h-3.4l-.6-2.6-2.3-1-2.3 1.4-2.4-2.4 1.4-2.3-1-2.3-2.6-.6v-3.4l2.6-.6 1-2.3-1.4-2.3 2.4-2.4 2.3 1.4 2.3-1z" fill="currentColor"/><circle cx="12" cy="12" r="3.6" fill="currentColor"/></g></svg>',
  olho: '<svg viewBox="0 0 24 24"><path class="t" d="M12 5C6.5 5 2.7 9.3 1.5 12c1.2 2.7 5 7 10.5 7s9.3-4.3 10.5-7C21.3 9.3 17.5 5 12 5z" fill="currentColor"/><circle cx="12" cy="12" r="3.5" fill="currentColor"/></svg>',
  olhoFechado: '<svg viewBox="0 0 24 24"><path class="t" d="M12 5C6.5 5 2.7 9.3 1.5 12c1.2 2.7 5 7 10.5 7s9.3-4.3 10.5-7C21.3 9.3 17.5 5 12 5z" fill="currentColor"/><rect x="11" y="1" width="2.4" height="22" rx="1.2" transform="rotate(-45 12.2 12)" fill="currentColor"/></svg>',
  iphone: '<svg viewBox="0 0 24 24"><rect class="t" x="3" y="2.5" width="11.5" height="19" rx="3" fill="currentColor"/><rect x="6.5" y="17.4" width="4.5" height="1.7" rx=".85" fill="currentColor"/><g class="pino"><path d="M18 2.5a4.2 4.2 0 0 0-4.2 4.2c0 3.1 4.2 6.8 4.2 6.8s4.2-3.7 4.2-6.8A4.2 4.2 0 0 0 18 2.5z" style="fill:var(--sinal)"/><circle cx="18" cy="6.7" r="1.6" fill="#FFFFFF"/></g></svg>',
  usuario: '<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4.3" fill="currentColor"/><path class="t" d="M3.5 21a8.5 8.5 0 0 1 17 0z" fill="currentColor"/></svg>',
  seta: '<svg viewBox="0 0 24 24"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  cadeado: '<svg viewBox="0 0 24 24"><rect class="t" x="4" y="10" width="16" height="11.5" rx="3" fill="currentColor"/><path d="M8 10V7.5a4 4 0 0 1 8 0V10" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/><rect x="10.8" y="13.5" width="2.4" height="4.5" rx="1.2" fill="currentColor"/></svg>',
};

/* Code 128 (conjunto B): larguras barra/espaço de cada símbolo, 0 a 106 (106 = parada). */
const C128 = ["212222","222122","222221","121223","121322","131222","122213","122312","132212","221213","221312","231212","112232","122132","122231","113222","123122","123221","223211","221132","221231","213212","223112","312131","311222","321122","321221","312212","322112","322211","212123","212321","232121","111323","131123","131321","112313","132113","132311","211313","231113","231311","112133","112331","132131","113123","113321","133121","313121","211331","231131","213113","213311","213131","311123","311321","331121","312113","312311","332111","314111","221411","431111","111224","111422","121124","121421","141122","141221","112214","112412","122114","122411","142112","142211","241211","221114","413111","241112","134111","111242","121142","121241","114212","124112","124211","411212","421112","421211","212141","214121","412121","111143","111341","131141","114113","114311","411113","411311","113141","114131","311141","411131","211412","211214","211232","2331112"];
function code128B(texto) {
  const codigos = [104, ...[...String(texto)].map(c => c.charCodeAt(0) - 32)];
  const soma = codigos.reduce((s, c, i) => s + c * (i || 1), 0);
  codigos.push(soma % 103, 106);
  return codigos.map(c => C128[c]).join("");
}

/* Peças fixas desenhadas à mão (texto constante, nunca dado de fora) */
const PRESILHA = '<svg viewBox="0 0 34 46" aria-hidden="true"><rect x="4" y="0" width="26" height="11" rx="2.5" fill="#B9BEC7"/><rect x="4" y="0" width="26" height="4" rx="2" fill="#E6E9ED"/><rect x="6" y="9" width="22" height="2" fill="#868C96"/><ellipse cx="17" cy="21" rx="7.2" ry="7.8" fill="none" stroke="#C4C9D1" stroke-width="3.6"/><path d="M11.4 17.4a7.2 7.8 0 0 1 6.4-4.2" fill="none" stroke="#F1F3F6" stroke-width="1.5" stroke-linecap="round"/><rect x="13" y="27.5" width="8" height="5" rx="1.5" fill="#979DA7"/><rect x="11" y="31" width="12" height="14" rx="4" fill="none" stroke="#C4C9D1" stroke-width="3.4"/><path d="M12.8 35v5" stroke="#F1F3F6" stroke-width="1.3" stroke-linecap="round"/></svg>';
const CHIP = '<svg viewBox="0 0 30 22" aria-hidden="true"><rect x=".5" y=".5" width="29" height="21" rx="4.5" fill="#E5CB80" stroke="#C6A453"/><path d="M10 .5V7H.5M10 21.5V15H.5M20 .5V7h9.5M20 21.5V15h9.5M10 7h10v8H10z" fill="none" stroke="#B08C3B" stroke-width="1"/></svg>';
const TEXTO_CORDAO = "REGISTRO DE PONTO  •  ".repeat(8);

const $ = (id) => document.getElementById(id);
let info = { modo_teste: false, nome_teste: "Teste" };
const REDUZIR = matchMedia("(prefers-reduced-motion: reduce)");
/* Velocidade das animações: o mesmo número (--t) do estilo.css vale aqui. 1 = rápido; maior = mais lento. */
const LENTO = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--t")) || 1.8;
const ms = (x) => Math.round(x * LENTO);
/* a física do cordão roda em "câmera lenta" na mesma proporção: balanço calmo, não nervoso */
const CAMERA = Math.pow(LENTO, -0.8);

/* ============================ PEÇAS BÁSICAS ============================ */
function el(tag, props = {}, ...filhos) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) {
    if (v == null) continue;
    if (k === "class") e.className = v;
    else if (k === "style") e.setAttribute("style", v);
    else if (k.startsWith("on")) e.addEventListener(k.slice(2), v);
    else if (k.includes("-")) e.setAttribute(k, v);
    else e[k] = v;
  }
  for (const f of filhos) if (f != null && f !== false) e.append(f);
  return e;
}
const NS = "http://www.w3.org/2000/svg";
function svgEl(tag, attrs = {}) { const e = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v); return e; }
function icone(nome) { const s = el("span", { class: "ico", "aria-hidden": "true" }); s.innerHTML = SVG[nome]; return s; }
function montarBotao(btn, texto, ico) {
  if (btn._tile) { btn.replaceChildren(icone(ico), el("b", { textContent: texto }), el("small", { textContent: btn._desc })); btn._ico = ico; btn._txt = texto; return; }
  const filhos = [icone(ico)];
  if (btn._soIcone) filhos.push(el("span", { class: "dica-btn", "aria-hidden": "true", textContent: texto }));
  else filhos.push(el("span", { class: "txt", textContent: texto }));
  btn.replaceChildren(...filhos);
  btn._ico = ico; btn._txt = texto;
}
function botao(texto, classes, ico, onclick) {
  const b = el("button", { type: "button", class: "btn " + classes, onclick });
  montarBotao(b, texto, ico);
  return b;
}
function botaoIcone(rotulo, ico, classes, onclick) {
  const b = el("button", { type: "button", class: "btn so-icone " + classes, "aria-label": rotulo, onclick });
  b._soIcone = true; montarBotao(b, rotulo, ico);
  return b;
}
function carregando(btn, texto) {
  btn.disabled = true;
  const giro = el("span", { class: "ico" }, el("span", { class: "giro-carregando" }));
  if (btn._tile) { btn.replaceChildren(giro, el("b", { textContent: texto }), el("small", { textContent: btn._desc })); return; }
  if (btn._soIcone) btn.replaceChildren(giro); else btn.replaceChildren(giro, el("span", { class: "txt", textContent: texto }));
}
function soltar(btn) { btn.disabled = false; montarBotao(btn, btn._txt, btn._ico); }
document.querySelectorAll("[data-ico]").forEach(s => { s.innerHTML = SVG[s.dataset.ico]; s.style.display = "inline-flex"; });
$("btnBuscar").innerHTML = SVG.buscar;

let toastTimer;
function toast(texto) {
  const tt = $("toast"); tt.textContent = texto; tt.classList.remove("ver"); void tt.offsetWidth; tt.classList.add("ver");
  clearTimeout(toastTimer); toastTimer = setTimeout(() => $("toast").classList.remove("ver"), ms(2600));
}
async function copiarTexto(texto) {
  try { await navigator.clipboard.writeText(texto); return true; }
  catch {
    try { const t = el("textarea", { value: texto }); document.body.append(t); t.select(); const ok = document.execCommand("copy"); t.remove(); return ok; }
    catch { return false; }
  }
}
function estado(tipo, texto) {
  if (info.modo_teste && tipo === "online") { tipo = "teste"; texto = "Modo teste"; }
  $("estado").className = "estado " + tipo;
  $("estado").querySelector(".txt").textContent = texto;
}

/* O Ahgora manda tudo em MAIÚSCULO; na tela mostramos "Maria Clara da Silva".
   (Só a exibição muda: mensagens e o que vai pro Ahgora continuam iguais.) */
const PARTICULAS = new Set(["da", "de", "do", "das", "dos", "e", "di", "du", "del", "van", "von"]);
function nomeBonito(nome) {
  return String(nome).toLocaleLowerCase("pt-BR").split(/\s+/).filter(Boolean)
    .map((p, i) => (i > 0 && PARTICULAS.has(p)) ? p : p.replace(/(^|[-'])(\p{L})/gu, (m, a, b) => a + b.toLocaleUpperCase("pt-BR")))
    .join(" ");
}
function nomeCurto(nome) {
  const p = nomeBonito(nome).split(/\s+/).filter(x => !PARTICULAS.has(x));
  return p.length > 1 ? `${p[0]} ${p[p.length - 1]}` : p[0];
}
const agora = () => new Date().toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });

/* ======================= SELO, CÓDIGO DE BARRAS, CHAVE ======================= */
/* Selo: um desenho 5x5 espelhado que sai da matrícula. Mesma matrícula, mesmo selo;
   homônimos (matrículas diferentes) ficam com selos diferentes. */
function hash32(s) { let h = 0x811c9dc5; for (const ch of String(s)) { h ^= ch.codePointAt(0); h = Math.imul(h, 16777619) >>> 0; } return h; }
const CORES_SELO = [["#2335F0", "#E6E9FF"], ["#E0533A", "#FFE8E2"], ["#0E9467", "#DDF5EA"], ["#C28100", "#FFF1D2"], ["#7A3FE0", "#EEE5FF"], ["#0A87A8", "#DCF2F8"]];
function selo(chave, classe) {
  const [cor, fundo] = CORES_SELO[hash32(chave) % CORES_SELO.length];
  let bits = hash32("selo:" + chave), cel = [], tentativa = 0;
  do {
    cel = Array.from({ length: 15 }, (_, i) => (bits >>> i) & 1);
    bits = hash32(bits + ":" + (++tentativa));
  } while ((cel.filter(Boolean).length < 6 || cel.filter(Boolean).length > 11) && tentativa < 30);
  const s = svgEl("svg", { viewBox: "0 0 7 7", width: "100%", height: "100%", "aria-hidden": "true", "shape-rendering": "crispEdges" });
  s.append(svgEl("rect", { width: 7, height: 7, fill: fundo }));
  for (let y = 0; y < 5; y++) for (let x = 0; x < 3; x++) {
    if (!cel[y * 3 + x]) continue;
    for (const xx of new Set([x, 4 - x])) s.append(svgEl("rect", { class: "px", style: "--i:" + ((y * 5 + xx) * 7 % 25), x: 1 + xx, y: 1 + y, width: 1.02, height: 1.02, fill: cor }));
  }
  const caixa = el("span", { class: classe }); caixa.append(s);
  return caixa;
}
function codigoBarras(texto) {
  const padrao = code128B(texto);
  const total = [...padrao].reduce((s, n) => s + Number(n), 0);
  const s = svgEl("svg", { viewBox: `0 0 ${total} 30`, preserveAspectRatio: "none", "shape-rendering": "crispEdges", "aria-hidden": "true" });
  let x = 0;
  [...padrao].forEach((w, i) => { if (i % 2 === 0) s.append(svgEl("rect", { x, y: 0, width: Number(w), height: 30, fill: "#0D0E12" })); x += Number(w); });
  return s;
}
function celulas(chave, classe = "") {
  const caixa = el("div", { class: "celulas " + classe, role: "img", "aria-label": chave ? "Chave " + chave : "Sem chave" });
  const n = Math.max(7, chave ? chave.length : 0);
  for (let i = 0; i < n; i++) caixa.append(el("span", { style: "--i:" + i, textContent: chave ? (chave[i] || "") : "" }));
  return caixa;
}
/* A chave "decodifica": letras sorteadas até travar, da esquerda pra direita. */
const SORTEIO = "abcdefghijkmnpqrstuvwxyz23456789";
function decodificar(caixa, chave, aoFim) {
  caixa.className = "celulas nova";
  caixa.setAttribute("aria-label", "Chave " + chave);
  while (caixa.children.length < chave.length) caixa.append(el("span"));
  const spans = [...caixa.children];
  if (REDUZIR.matches) { spans.forEach((s, i) => s.textContent = chave[i] || ""); aoFim && aoFim(); return; }
  spans.forEach(s => { s.classList.remove("trava"); s.classList.add("girando"); });
  const inicio = performance.now();
  const passo = (t) => {
    let falta = false;
    spans.forEach((s, i) => {
      if (!s.classList.contains("girando")) return;
      if (t - inicio < ms(240 + i * 85)) { falta = true; if (!(t - (s._troca || 0) < 90)) { s._troca = t; s.textContent = SORTEIO[Math.random() * SORTEIO.length | 0]; } }
      else { s.classList.remove("girando"); s.textContent = chave[i] || ""; s.classList.add("trava"); }
    });
    if (falta) requestAnimationFrame(passo); else aoFim && aoFim();
  };
  requestAnimationFrame(passo);
}

/* ============================ FÍSICA DO CORDÃO ============================ */
/* Cada cabide é um pêndulo com mola: cai do alto, balança e para.
   Só roda enquanto alguma coisa se mexe; com "reduzir movimento" fica parado. */
const pendulos = new Set();
let rodando = false, ultimoT = 0, relogio = 0;
/* brisa: um balanço bem leve que nunca para, como vento na repartição */
const brisa = (f) => Math.sin(relogio * 0.0012 + f) * 0.6 + Math.sin(relogio * 0.0029 + f * 1.7) * 0.25;
function acordar() { if (!rodando) { rodando = true; ultimoT = performance.now(); requestAnimationFrame(rodar); } }
function rodar(t) {
  const dt = Math.min(0.032, Math.max(0.001, (t - ultimoT) / 1000)); ultimoT = t; relogio = t;
  let algum = false;
  for (const p of [...pendulos]) if (p.passo(dt * CAMERA)) algum = true;
  if (algum) requestAnimationFrame(rodar); else rodando = false;
}
class Pendulo {
  constructor(cabide, cracha) {
    this.el = cabide; this.cracha = cracha;
    this.a = 0; this.v = 0; this.alvo = 0;
    this.y = REDUZIR.matches ? 0 : -760; this.vy = 0; this.yAlvo = 0; this.saindo = false;
    this.brisa = false; this.fase = 0;            // sem vento: depois de assentar, fica parado
    this.caindo = !REDUZIR.matches; this.impulsoQueda = 0;
    pendulos.add(this); this.pintar(); acordar();
  }
  empurrar(v) { if (!REDUZIR.matches && !this.saindo) { this.v += v; acordar(); } }
  quique(vy) { if (!REDUZIR.matches && !this.saindo) { this.vy += vy; acordar(); } }
  passo(dt) {
    if (REDUZIR.matches) { this.a = 0; this.v = 0; this.y = this.yAlvo; this.vy = 0; this.pintar(); if (this.saindo) this.remover(); return false; }
    if (this.caindo && !this.saindo) {
      // queda livre: acelera de verdade, como algo solto lá de cima
      this.vy += 5200 * dt; this.y += this.vy * dt;
      if (this.y >= this.yAlvo) {             // o cordão estica e segura: um quique pequeno e um balanço de leve
        this.y = this.yAlvo; this.vy *= 0.1; this.caindo = false; this.v += this.impulsoQueda;
      }
    } else {
      const ky = this.saindo ? 95 : 90, cy = this.saindo ? 6 : 11;
      this.vy += (-ky * (this.y - this.yAlvo) - cy * this.vy) * dt; this.y += this.vy * dt;
    }
    const alvo = this.alvo + (this.brisa && !this.saindo ? brisa(this.fase) : 0);
    if (!this.segurando) { this.v += (-36 * (this.a - alvo) - 4.2 * this.v) * dt; this.a += this.v * dt; }
    this.pintar();
    if (this.segurando) return true;
    if (this.saindo && this.y < -900) { this.remover(); return false; }
    if (this.caindo) return true;
    if (this.brisa && !this.saindo) return true;
    return Math.abs(this.a - this.alvo) > 0.02 || Math.abs(this.v) > 0.03 || Math.abs(this.y - this.yAlvo) > 0.3 || Math.abs(this.vy) > 0.5;
  }
  pintar() {
    this.el.style.transform = `translateX(-50%) translateY(${this.y.toFixed(1)}px) rotate(${this.a.toFixed(2)}deg)`;
    if (!this.cracha) return;
    const giro = Math.max(-14, Math.min(14, -this.v * 0.45));
    this.cracha.style.transform = `perspective(900px) rotateY(${giro.toFixed(2)}deg)`;
    const luz = this.cracha.querySelector(":scope > .brilho-cracha");
    if (luz) luz.style.setProperty("--luz", (50 + this.a * 9 - giro * 3).toFixed(1) + "%");
  }
  sair() { this.saindo = true; this.yAlvo = -1500; this.vy = -200; acordar(); }
  remover() { pendulos.delete(this); this.el.remove(); }
}

/* ============================ O PALCO ============================ */
const palco = $("palco"), area = $("areaCracha"), infoP = $("infoPalco");
let cabides = [];
let versaoPalco = 0;   // muda a cada troca de palco: crachás atrasados de uma tela antiga não caem na nova
function limparCabides() { for (const c of cabides) c.sair(); cabides = []; }
/* Comprimento do cordão: deixa o crachá no meio da altura do palco (janela baixa = cordão curto). */
function cordaoIdeal() {
  const H = palco.clientHeight, estreito = innerWidth <= 820;
  const topo = estreito ? 120 : Math.max(112, Math.min(230, Math.round((H - 400) / 2)));
  palco.style.setProperty("--topo", (topo - 8) + "px");
  return topo - 30;
}
function pendurar(conteudo, { x = 50, L = cordaoIdeal(), tipo = "", impulso = 30 } = {}) {
  const cordao = (extra = "") => el("div", { class: "cordao", style: `height:${L + 40}px${extra}`, "aria-hidden": "true" }, el("span", { textContent: TEXTO_CORDAO }));
  const presilha = () => { const p = el("div", { class: "presilha", "aria-hidden": "true" }); p.innerHTML = PRESILHA; return p; };
  const cab = el("div", { class: "cabide " + tipo, style: `left:${x}%` });
  if (tipo.includes("largo")) cab.append(el("div", { class: "cordoes" }, cordao(), cordao()), el("div", { class: "presilhas" }, presilha(), presilha()));
  else cab.append(cordao(), presilha());
  if (conteudo) { if (!conteudo.classList.contains("fantasma") && !conteudo.querySelector(":scope > .brilho-cracha")) conteudo.append(el("span", { class: "brilho-cracha", "aria-hidden": "true" })); cab.append(conteudo); }
  area.append(cab);
  const p = new Pendulo(cab, conteudo);
  p.impulsoQueda = (Math.random() < .5 ? -1 : 1) * impulso * 0.5;
  if (REDUZIR.matches) p.impulsoQueda = 0;
  cabides.push(p);
  return p;
}
function prepararPalco(escolha = false) {
  versaoPalco++;
  limparCabides();
  palco.classList.toggle("escolha", escolha);
  infoP.replaceChildren();
}
/* põe coisas no painel do palco, pulando as que não se aplicam (null) */
const por = (...xs) => { let k = infoP.children.length; for (const x of xs.filter(Boolean)) { x.classList.add("entra"); x.style.setProperty("--i", k++); infoP.append(x); } };
const ipTitulo = (t) => el("h2", { class: "ip-titulo", textContent: t });
const ipSub = (t) => el("p", { class: "ip-sub", textContent: t });
const ipAviso = (t, cor = "") => el("div", { class: "ip-aviso " + cor, textContent: t });
const ipDl = (...pares) => el("dl", { class: "ip-dl" }, ...pares.filter(Boolean).flatMap(([k, v, mono]) => [el("dt", { textContent: k }), el("dd", { class: mono ? "mono" : null, textContent: v })]));

/* o mouse "puxa" o crachá de leve */
palco.addEventListener("pointermove", (e) => {
  if (REDUZIR.matches) return;
  for (const p of cabides) {
    const r = p.el.getBoundingClientRect();
    const dx = (e.clientX - (r.left + r.width / 2)) / Math.max(320, palco.clientWidth);
    p.alvo = Math.max(-1.5, Math.min(1.5, -dx * 4));
  }
  acordar();
});
palco.addEventListener("pointerleave", () => { for (const p of cabides) p.alvo = 0; acordar(); });

/* Pegar o crachá e balançar: ele acompanha o mouse pelo cordão e, solto, volta sozinho. */
let arrasto = null;
area.addEventListener("pointerdown", (e) => {
  const cab = e.target.closest(".cabide");
  if (!cab || e.button !== 0 || REDUZIR.matches || e.target.closest("button, a, input")) return;
  const p = cabides.find(c => c.el === cab);
  if (!p) return;
  const r = area.getBoundingClientRect();
  arrasto = { p, ax: r.left + r.width * parseFloat(cab.style.left) / 100, ay: r.top - 40 + p.y, t: performance.now() };
  p.segurando = true; cab.classList.add("segurando");
  cab.setPointerCapture(e.pointerId); e.preventDefault(); acordar();
});
area.addEventListener("pointermove", (e) => {
  if (!arrasto) return;
  const { p, ax, ay } = arrasto, agoraT = performance.now();
  const ang = Math.max(-32, Math.min(32, -Math.atan2(e.clientX - ax, Math.max(40, e.clientY - ay)) * 180 / Math.PI));
  p.v = (ang - p.a) / Math.max(0.008, (agoraT - arrasto.t) / 1000) * 0.6; p.a = ang; arrasto.t = agoraT;
});
const soltarCracha = () => { if (!arrasto) return; arrasto.p.segurando = false; arrasto.p.el.classList.remove("segurando"); arrasto = null; acordar(); };
area.addEventListener("pointerup", soltarCracha);
area.addEventListener("pointercancel", soltarCracha);

/* ============================ O CRACHÁ ============================ */
function topoCracha(texto) { const t = el("div", { class: "c-topo" }, el("span", { textContent: texto })); t.insertAdjacentHTML("beforeend", CHIP); return t; }
function statusPessoa(p) {
  const d = p.dispositivos[0];
  if (p._novo) return ["verde", p._novo, ""];
  if (p.sem_app) return ["ambar", "App desligado", ""];
  if (!d) return ["cinza", "Sem dispositivo", ""];
  if (d.compartilhado) return ["azul", "Coletivo", ""];
  return d.ativacao ? ["verde", "Ativo", "desde " + d.ativacao] : ["ambar", "Nunca ativado", ""];
}
function crachaPessoa(p) {
  const d = p.dispositivos[0];
  const [cor, txt, extra] = statusPessoa(p);
  const nome = nomeBonito(p.nome);
  const chave = celulas(d ? d.chave : "", d && d.chave ? "" : "vazia");
  const c = el("figure", { class: "cracha revelar", "aria-label": `Crachá de ${nome}, matrícula ${p.matricula}` },
    topoCracha(d && d.compartilhado ? "Dispositivo coletivo" : "Registro de ponto"),
    el("div", { class: "c-id" }, selo(p.matricula, "ident"),
      el("div", {}, el("span", { class: "c-rot", textContent: "Matrícula" }), el("span", { class: "c-mat", textContent: p.matricula }))),
    el("div", { class: "c-nome" + (nome.length > 30 ? " longo" : ""), textContent: nome }),
    el("div", { class: "c-chave" }, el("span", { class: "c-rot", textContent: "Chave de ativação" }), chave),
    el("div", { class: "c-barras" }, codigoBarras(p.matricula), el("span", { class: "dig", "aria-hidden": "true", textContent: p.matricula })),
    el("div", { class: "c-status" }, el("span", { class: "st " + cor, textContent: txt }), el("span", { class: "extra", textContent: extra })));
  c._celulas = chave;
  return c;
}
/* O lugar vazio do crachá: tracejado, com o "esqueleto" ou com o nome que não achou */
function crachaFantasma(nome = "") {
  const c = el("figure", { class: "cracha fantasma", "aria-hidden": "true" });
  if (nome) c.append(el("span", { class: "f-texto", textContent: "Nome buscado" }), el("div", { class: "f-nome", textContent: nomeBonito(nome) }));
  else c.append(el("div", { class: "f-id" }, el("span", { class: "f-quadro" }), el("div", { style: "display:flex;flex-direction:column;gap:8px" }, el("div", { class: "f-barra curta" }), el("div", { class: "f-barra" }))),
    el("div", { class: "f-barra" }), el("div", { class: "f-barra curta" }), el("div", { class: "f-celulas" }, ...Array.from({ length: 7 }, () => el("span"))));
  return c;
}
function crachaMini(p, i) {
  const [cor, txt] = statusPessoa(p);
  return el("button", { type: "button", class: "cracha mini revelar", "aria-label": `Escolher ${nomeBonito(p.nome)}, matrícula ${p.matricula}`, onclick: () => selecionar(i) },
    el("div", { class: "c-id" }, selo(p.matricula, "ident"),
      el("div", {}, el("span", { class: "c-rot", textContent: "Matrícula" }), el("span", { class: "c-mat", textContent: p.matricula }))),
    el("div", { class: "c-nome", textContent: nomeBonito(p.nome) }),
    el("div", { class: "c-status" }, el("span", { class: "st " + cor, textContent: txt })));
}

/* ============================ API ============================ */
async function api(caminho, corpo, cancelar) {
  try {
    // nunca fica carregando pra sempre: 45 s sem resposta = avisa
    const ctrl = new AbortController(), limite = setTimeout(() => ctrl.abort(), 45000);
    if (cancelar) { if (cancelar.aborted) ctrl.abort(); else cancelar.addEventListener("abort", () => ctrl.abort()); }
    const r = await fetch(caminho, corpo === undefined ? { signal: ctrl.signal } : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo), signal: ctrl.signal });
    const dados = await r.json();
    clearTimeout(limite);
    if (dados.ok) estado("online", "Conectado ao Ahgora");
    else if (dados.tipo === "sessao") estado("erro", "Sessão expirada");
    return dados;
  } catch (e) {
    if (e && e.name === "AbortError") return { ok: false, tipo: "interno", erro: "O Ahgora demorou demais para responder. Tente de novo em instantes." };
    return { ok: false, tipo: "interno", erro: "A ferramenta não respondeu. Feche e abra de novo pelo ícone." };
  }
}
async function fazerLogin(b) {
  carregando(b, "Faça o login na janela que abriu");
  const r = await fetch("/api/login", { method: "POST" }).then(r => r.json()).catch(() => ({ ok: false }));
  soltar(b);
  if (r.ok) { estado("online", "Conectado ao Ahgora"); toast("Login feito."); }
  else toast("Login não concluído.");
  return r.ok;
}
/* Erro no palco: título claro + o que fazer */
function mostrarErro(dados, repetir) {
  prepararPalco();
  pendurar(crachaFantasma(), { impulso: 45 });
  const sessao = dados.tipo === "sessao";
  const acoes = el("div", { class: "ip-acoes" });
  if (sessao) {
    const b = botao("Entrar no Ahgora", "branco", "entrar", async () => { if (await fazerLogin(b)) repetir && repetir(); });
    acoes.append(b);
  } else if (repetir) acoes.append(botao("Tentar de novo", "branco", "girar", () => repetir()));
  por(ipTitulo(sessao ? "Sessão expirada" : "Não deu certo"),
    ipSub(sessao ? "Entre no Ahgora de novo para continuar." : (dados.erro || "Erro desconhecido.")), acoes);
}

/* ============================ CONFIRMAÇÃO ============================ */
function confirmar({ titulo, conteudo, alerta, textoOk, icone: ico = "criar", onOk, textoCancelar = "Cancelar", perigo = false }) {
  const anterior = document.activeElement;
  const fechar = () => { fundo.classList.add("saindo"); setTimeout(() => fundo.remove(), 150); document.removeEventListener("keydown", tecla); anterior?.focus?.(); };
  const ok = botao(textoOk, "primario" + (perigo ? " perigo" : ""), ico, () => { fechar(); onOk(); });
  const fundo = el("div", { class: "modal-fundo", onclick: (e) => { if (e.target === fundo) fechar(); } },
    el("div", { class: "modal", role: "dialog", "aria-modal": "true", "aria-label": titulo },
      el("h2", { textContent: titulo }),
      el("div", { class: "resumo entrando" }, ...conteudo.map((c, k) => { c.style.setProperty("--k", k); return c; })),
      alerta ? el("div", { class: "modal-aviso", textContent: alerta }) : null,
      el("div", { class: "botoes" }, el("button", { type: "button", class: "btn claro", style: "padding:0 18px", textContent: textoCancelar, onclick: fechar }), ok)));
  const tecla = (e) => { if (e.key === "Escape") fechar(); };
  document.addEventListener("keydown", tecla);
  document.body.append(fundo);
  setTimeout(() => ok.focus(), 40);
}
const dl = (...pares) => el("dl", {}, ...pares.flatMap(([k, v]) => [el("dt", { textContent: k }), el("dd", { textContent: v })]));
const linhaPessoa = (nome, matricula) => el("div", { class: "pessoa-linha" }, selo(matricula, "id-mini"),
  el("div", {}, el("div", { class: "nome", textContent: nomeBonito(nome) }), el("div", { class: "sub", textContent: "Matrícula " + matricula })));

/* ============================ NESTA SESSÃO ============================ */
/* Só na memória desta janela: nada é gravado em disco. */
let sessao = [];
function registrarSessao(nome, texto) {
  if (!nome) return;
  sessao = [{ hora: agora(), nome, texto, nova: true }, ...sessao.filter(s => s.nome !== nome)].slice(0, 8);
  desenharSessao();
}
function desenharSessao() {
  const caixa = $("sessao");
  caixa.hidden = !sessao.length;
  caixa.replaceChildren(el("div", { class: "sessao-cab" }, el("span", { textContent: "Copiadas nesta sessão" }), el("b", { textContent: String(sessao.length) })),
    ...sessao.map(s => {
      const b = el("button", { type: "button", class: "mini-btn", "aria-label": "Copiar de novo a mensagem de " + nomeCurto(s.nome), onclick: async () => {
        if (!(await copiarTexto(s.texto))) return toast("Não consegui copiar.");
        b.classList.add("ok"); b.innerHTML = SVG.feito; toast(`Mensagem de ${nomeCurto(s.nome)} copiada.`);
        setTimeout(() => { b.classList.remove("ok"); b.innerHTML = SVG.copiar; }, ms(1800));
      } });
      b.innerHTML = SVG.copiar;
      const linha = el("div", { class: "ses" + (s.nova ? " nova" : "") }, el("span", { class: "h", textContent: s.hora }), el("span", { class: "n", textContent: nomeBonito(s.nome) }), b);
      delete s.nova;
      return linha;
    }));
}

function botaoCopiar(texto, { copiarJa = false, nome = "", rotulo = "Copiar mensagem", classe = "branco" } = {}) {
  const b = botao(rotulo, classe, "copiar", async () => {
    if (!(await copiarTexto(texto))) return toast("Não consegui copiar. Selecione o texto e use Ctrl+C.");
    confirmarCopia(b); toast("Mensagem copiada."); registrarSessao(nome, texto);
    ondaChave(); voar(b, () => $("sessao").querySelector(".ses"));
    for (const p of cabides) p.empurrar(14);
  });
  if (copiarJa) copiarTexto(texto).then(ok => { if (ok) { confirmarCopia(b); toast("Mensagem copiada."); registrarSessao(nome, texto); voar(b, () => $("sessao").querySelector(".ses"), ms(1350)); } });
  return b;
}
function confirmarCopia(b) {
  const original = b._txt === "Copiado" ? b._orig : b._txt;
  b._orig = original;
  b.classList.add("ok"); montarBotao(b, "Copiado", "feito");
  clearTimeout(b._t); b._t = setTimeout(() => { b.classList.remove("ok"); montarBotao(b, original, "copiar"); }, ms(2200));
}

/* ============================ INDIVIDUAL ============================ */
const lista = $("resultado");
let busca = null;               // { nome, d, sel }
let desenharIndividual = mostrarVazio;

function mostrarVazio() {
  desenharIndividual = mostrarVazio;
  prepararPalco();
  pendurar(crachaFantasma(), { impulso: 40 });
  por(ipTitulo("Quem está pedindo?"), ipSub("Cole o nome que chegou no WhatsApp. O crachá aparece aqui."));
}

let buscaViva = { seq: 0, ctrl: null, nome: "" };
function pararBusca() {
  buscaViva.ctrl?.abort(); buscaViva.ctrl = null; buscaViva.seq++; buscaViva.nome = "";
  $("btnBuscar").disabled = false; $("btnBuscar").classList.remove("buscando");
  $("barraPalco").hidden = true; area.style.opacity = "";
}
async function buscarNome(atualizar = false, querMatricula = null) {
  const nome = $("nome").value.trim();
  if (!nome) return $("nome").focus();
  clearTimeout(digitandoTimer);
  pararBusca();
  camposComSugestao.forEach(c => c.fechar());   // a busca começou: sugestões saem da frente
  const ctrl = new AbortController(), seq = buscaViva.seq;
  buscaViva.ctrl = ctrl; buscaViva.nome = nome;
  $("btnBuscar").disabled = true; $("btnBuscar").classList.add("buscando");
  for (const c of cabides) { c.yAlvo = -54; c.empurrar(12); }
  $("barraPalco").hidden = false;
  area.style.opacity = ".6";
  const d = await api("/api/buscar", { nome, atualizar: atualizar === true }, ctrl.signal);
  if (seq !== buscaViva.seq) return;      // você digitou outro nome: esta resposta não vale mais
  buscaViva.ctrl = null;
  $("btnBuscar").disabled = false; $("btnBuscar").classList.remove("buscando");
  $("barraPalco").hidden = true;
  area.style.opacity = "";
  if (!d.ok) { busca = null; lista.replaceChildren(); desenharIndividual = () => mostrarErro(d, buscarNome); return desenharIndividual(); }
  busca = { nome, d, sel: null, novo: true };
  const quer = querMatricula ? d.pessoas?.findIndex(x => x.matricula === querMatricula) : -1;
  if (quer > 0 || (quer === 0 && d.situacao !== "unico")) { desenharLista(); return selecionar(quer, true); }
  if (d.situacao === "nao_encontrado") { lista.replaceChildren(); desenharIndividual = mostrarNaoEncontrado; return mostrarNaoEncontrado(); }
  if (d.situacao === "unico") return selecionar(0, true);
  desenharLista();
  mostrarEscolha();
}

function mostrarNaoEncontrado() {
  prepararPalco();
  const fantasma = crachaFantasma(busca.nome), versao = versaoPalco;
  pendurar(fantasma, { impulso: 60 });
  setTimeout(() => { if (versao === versaoPalco) carimbar(fantasma, "SEM CADASTRO", "vermelho"); }, REDUZIR.matches ? 0 : ms(750));
  const copiar = botaoCopiar(busca.d.mensagem, { nome: busca.nome, rotulo: "Copiar mensagem do RH" });
  por(ipTitulo("Não está no Ahgora"), ipSub(nomeBonito(busca.nome)),
    ipAviso("Mande a mensagem do RH para fazerem o cadastro.", "vermelho"),
    el("div", { class: "ip-acoes" }, copiar, botao("Nova busca", "contorno", "girar", limparBusca)));
  copiar.focus();
}

function textoContagem(d) {
  const n = d.pessoas.length, exatos = d.pessoas.filter(p => p.exato).length;
  if (d.situacao === "unico") return "1 servidor";
  if (exatos > 1) return `${exatos} com esse nome`;
  if (exatos === 1) return `1 igual e ${n - 1} parecido${n - 1 > 1 ? "s" : ""}`;
  return n === 1 ? "1 nome parecido" : `${n} nomes parecidos`;
}
function statusLinha(p) {
  const d = p.dispositivos[0];
  if (p._novo) return ["verde", p._novo];
  if (p.sem_app) return ["ambar", "App desligado"];
  if (!d) return ["", "Sem dispositivo"];
  return d.compartilhado ? ["azul", "Coletivo"] : ["verde", "Tem dispositivo"];
}
function desenharLista() {
  const d = busca.d, animar = busca.novo; busca.novo = false;
  lista.replaceChildren(
    el("div", { class: "lista-cab" }, el("b", { textContent: textoContagem(d) }), d.pessoas.length > 1 ? el("span", { textContent: "↑ ↓ para trocar" }) : ""),
    ...d.pessoas.map((p, i) => {
      const [cor, txt] = statusLinha(p);
      return el("button", { type: "button", class: "res" + (animar ? " entra-esq" : ""), style: "--i:" + i, "aria-pressed": String(busca.sel === i), onclick: () => selecionar(i) },
        selo(p.matricula, "id-mini"),
        el("span", {}, el("span", { class: "n", textContent: nomeBonito(p.nome) }),
          el("span", { class: "m", textContent: p.matricula + (p.exato ? "" : "  · parecido") })),
        el("span", { class: "st " + cor, textContent: txt }));
    }));
}

function mostrarEscolha() {
  busca.sel = null;
  desenharIndividual = mostrarEscolha;
  desenharLista();
  prepararPalco(true);
  const pessoas = busca.d.pessoas.slice(0, 3);
  const xs = { 1: [50], 2: [30, 70], 3: [18, 50, 82] }[pessoas.length];
  const Ls = [104, 176, 136];
  const versao = versaoPalco;
  pessoas.forEach((p, i) => setTimeout(() => { if (versao === versaoPalco) pendurar(crachaMini(p, i), { x: xs[i], L: Ls[i], tipo: "mini", impulso: 36 }); }, ms(i * 110)));
  const exatos = busca.d.pessoas.filter(p => p.exato).length;
  por(ipTitulo(exatos > 1 ? `${exatos} servidores com esse nome` : textoContagem(busca.d)),
    ipSub(busca.d.pessoas.length > 3 ? `Escolha o crachá certo. Mais ${busca.d.pessoas.length - 3} na lista.` : "Escolha o crachá certo. Confira a matrícula."));
}

function selecionar(i, focar = false) {
  busca.sel = i;
  desenharIndividual = () => mostrarPessoa(busca.sel);
  desenharLista();
  mostrarPessoa(i);
  if (focar) infoP.querySelector(".btn.branco")?.focus();
}

function mostrarPessoa(i) {
  const p = busca.d.pessoas[i];
  prepararPalco();
  const c = crachaPessoa(p);
  pendurar(c, { impulso: 34 });
  desenharInfoPessoa(p, c);
}

function desenharInfoPessoa(p, cracha) {
  infoP.replaceChildren();
  const d = p.dispositivos[0];
  const voltar = busca.d.pessoas.length > 1 ? el("button", { type: "button", class: "ip-link", textContent: `Ver os ${Math.min(3, busca.d.pessoas.length)} crachás lado a lado`, onclick: mostrarEscolha }) : null;
  const parecido = !p.exato ? ipAviso("Nome parecido com o que você digitou. Confira antes de mandar.", "ambar") : null;

  if (p.sem_app) {
    const ativar = botao("Ativar My Ahgora", "branco", "app", () => pedirAtivarApp(p, ativar));
    const denovo = botao("Pesquisar de novo", "contorno", "girar", () => buscarNome(true));
    por(ipTitulo("My Ahgora desligado"), ipSub("Está em Funcionários, mas o app não está liberado. Clique em Ativar My Ahgora: depois já dá para criar o dispositivo."),
      parecido, el("div", { class: "ip-acoes" }, ativar, denovo), ...maisAcoes(p, cracha, []), voltar);
    return;
  }
  if (!d) {
    const criarBtn = botao(info.modo_teste ? "Novo teste" : "Novo dispositivo", "branco", "criar", () => pedirCriacao(p, cracha, false));
    por(ipTitulo("Sem dispositivo"), ipSub("Ainda não tem Meu Registro de Ponto."),
      ipDl(["Nome no Ahgora", info.modo_teste ? info.nome_teste : p.nome], ["Tipo", "Meu Registro de Ponto"], p.email === "" ? ["E-mail", "não cadastrado"] : p.email ? ["E-mail", p.email, true] : null),
      parecido, el("div", { class: "ip-acoes" }, criarBtn), ...maisAcoes(p, cracha, []), voltar);
    return;
  }
  const acoes = el("div", { class: "ip-acoes" });
  if (d.mensagem) acoes.append(botaoCopiar(d.mensagem, { nome: p.nome }));
  const doDispositivo = [tile("Trocar dispositivo", "Arquiva o atual e cria outro", "trocar", () => pedirCriacao(p, cracha, true))];
  if (!d.iphone_ok && d.identity) { const bi = tile("Corrigir iPhone", "Liga a localização e tira o fuso automático", "iphone", () => pedirIphone(p, d, bi)); doDispositivo.push(bi); }
  const titulo = p._novo || (d.compartilhado ? "Está num coletivo" : "Já tem dispositivo");
  const sub = p._novo ? "Chave nova pronta para mandar." : (d.ativacao ? "Ativado em " + d.ativacao : "Ainda não ativou no celular.");
  por(ipTitulo(titulo), ipSub(sub),
    ipDl(["Dispositivo", d.rotulo, true], d.identity ? ["iPhone", d.iphone_ok ? "Ajustado" : "Não ajustado"] : null,
      p.senha === "alterada" ? ["Senha", "Já trocada (a mensagem não manda a padrão)"] : p.senha === "padrao" ? ["Senha", "Ainda é a padrão"] : null,
      p.email === "" ? ["E-mail", "não cadastrado"] : p.email ? ["E-mail", p.email, true] : null,
      p.dispositivos.length > 1 ? ["Outros", `mais ${p.dispositivos.length - 1}`] : null),
    parecido, acoes, ...maisAcoes(p, cracha, doDispositivo));
  if (p._testeId) acoes.append(botaoArquivarTeste(p._testeId));
  for (const a of p._arquivados || []) por(ipAviso("Arquivado: " + a, "verde"));
  for (const a of p._avisos || []) por(ipAviso(a, "ambar"));
  if (voltar) por(voltar);
}

function limparBusca() { pararBusca(); $("nome").value = ""; busca = null; lista.replaceChildren(); mostrarVazio(); $("nome").focus(); }

function pedirCriacao(p, cracha, substituir) {
  const antigos = p.dispositivos.map(d => d.rotulo).join(", ");
  confirmar({
    titulo: substituir ? "Trocar dispositivo" : "Criar dispositivo",
    conteudo: [linhaPessoa(p.nome, p.matricula), dl(["Nome no Ahgora", info.modo_teste ? info.nome_teste : p.nome], ["Tipo", "Meu Registro de Ponto"])],
    alerta: substituir ? `Primeiro o atual (${antigos}) é arquivado e a chave antiga para de funcionar. Depois o novo é criado.` : null,
    textoOk: substituir ? "Sim, trocar" : "Criar",
    icone: substituir ? "trocar" : "criar", perigo: substituir,
    onOk: () => criar(p, cracha, substituir),
  });
}

async function criar(p, cracha, substituir) {
  const btns = [...infoP.querySelectorAll(".btn")];
  btns.forEach(b => b.disabled = true);
  const alvo = btns.find(b => b._ico === (substituir ? "trocar" : "criar"));
  if (alvo) carregando(alvo, substituir ? "Trocando" : "Criando");
  if (cracha._celulas) cracha._celulas.className = "celulas imprimindo";
  const r = await api("/api/criar", { matricula: p.matricula, confirmado: true, substituir });
  if (!r.ok && substituir && (r.erro || "").startsWith("ATENÇÃO")) {
    // o antigo já foi arquivado: busca de novo para mostrar "Novo dispositivo"
    await buscarNome();
    infoP.prepend(ipAviso(r.erro, "forte tremer"));
    return;
  }
  if (!r.ok) {
    btns.forEach(b => { b.disabled = false; if (b._ico) montarBotao(b, b._txt, b._ico); });
    if (cracha._celulas) cracha._celulas.className = "celulas" + (p.dispositivos[0]?.chave ? "" : " vazia");
    if (r.tipo === "sessao") return mostrarErro(r, () => selecionar(busca.d.pessoas.indexOf(p)));
    infoP.querySelector(".ip-aviso.forte")?.remove();
    return infoP.prepend(ipAviso(r.erro, "forte tremer"));
  }
  p.dispositivos = [{ rotulo: info.modo_teste ? info.nome_teste : p.nome, chave: r.chave, ativacao: "", compartilhado: false, identity: r.identity || null, iphone_ok: false, mensagem: r.mensagem }];
  p._novo = r.modo_teste ? "Teste criado" : (substituir ? "Trocado agora" : "Criado agora");
  p.senha = r.senha;
  p._arquivados = r.arquivados || []; p._avisos = r.avisos || [];
  p._testeId = r.modo_teste ? r.identity : null;
  desenharLista();
  let alvoCracha = cracha;
  if (substituir) {
    // a credencial antiga sobe, a nova desce
    prepararPalco();
    alvoCracha = crachaPessoa(p);
    alvoCracha._celulas.className = "celulas imprimindo";
    pendurar(alvoCracha, { impulso: 34 });
    const versao = versaoPalco;
    setTimeout(() => { if (versao === versaoPalco) decodificar(alvoCracha._celulas, r.chave, () => carimbar(alvoCracha, r.modo_teste ? "TESTE" : "TROCADO")); else alvoCracha._celulas.className = "celulas nova"; }, ms(420));
  } else {
    decodificar(cracha._celulas, r.chave, () => carimbar(cracha, r.modo_teste ? "TESTE" : "NOVO"));
    const [cor, txt] = statusPessoa(p);
    const st = cracha.querySelector(".c-status");
    st.replaceChildren(el("span", { class: "st " + cor, textContent: txt }), el("span", { class: "extra" }));
    cabides.forEach(c => c.empurrar(26));
  }
  desenharInfoPessoa(p, alvoCracha);
  const copiar = infoP.querySelector(".btn.branco");
  if (copiar) { copiar.remove(); }
  const novoCopiar = botaoCopiar(r.mensagem, { copiarJa: true, nome: p.nome });
  infoP.querySelector(".ip-acoes").prepend(novoCopiar);
  novoCopiar.focus();
}

function pedirIphone(p, d, btn) {
  confirmar({
    titulo: "Corrigir iPhone",
    conteudo: [linhaPessoa(p.nome, p.matricula), dl(["Liga", "Com geolocalização no dispositivo"], ["Desliga", "Com data, hora e fuso automáticos"])],
    textoOk: "Aplicar", icone: "iphone",
    onOk: async () => {
      carregando(btn, "Aplicando");
      const r = await api("/api/corrigir-iphone", { identity: d.identity, matricula: p.matricula, confirmado: true });
      if (!r.ok) { soltar(btn); return toast(r.erro); }
      d.iphone_ok = true;
      const dd = [...infoP.querySelectorAll(".ip-dl dt")].find(x => x.textContent === "iPhone");
      if (dd) dd.nextSibling.textContent = "Ajustado";
      btn.remove();
      cabides.forEach(c => c.empurrar(22));
      toast(r.ja_estava ? "Esse dispositivo já estava ajustado." : "Ajuste de iPhone aplicado.");
    },
  });
}

function botaoArquivarTeste(identity) {
  const b = botao("Arquivar teste", "contorno", "arquivar", async () => {
    carregando(b, "Arquivando");
    const a = await api("/api/arquivar-teste", { identity });
    if (a.ok) { montarBotao(b, "Arquivado", "feito"); b.disabled = true; } else { soltar(b); toast(a.erro); }
  });
  return b;
}

$("formBusca").addEventListener("submit", (e) => { e.preventDefault(); buscarNome(); });

/* Colou um nome? Limpa sujeira do WhatsApp e já busca. */
function limparColado(texto) {
  const linhas = String(texto).split(/\r?\n/).map(l => l.trim()).filter(Boolean);
  let t = linhas.find(l => l.replace(/\[[^\]]*\]/g, "").split(/\s+/).filter(Boolean).length >= 2) || linhas[0] || "";
  t = t.replace(/^\[[^\]]*\]\s*/, "");                       // [10:32, 25/11/2026]
  if (t.includes(":")) {                                       // "Nome completo: ..." / "Fulano: ..."
    const depois = t.slice(t.lastIndexOf(":") + 1).trim();
    if (depois.split(/\s+/).length >= 2) t = depois;
  }
  return t.replace(/[^\p{L}\s'-]/gu, " ").replace(/\s+/g, " ").trim();
}
$("nome").addEventListener("paste", (e) => {
  const colado = e.clipboardData?.getData("text") || "";
  if (!colado.trim()) return;
  e.preventDefault();
  $("nome").value = limparColado(colado);
  buscarNome();
});
$("nome").addEventListener("keydown", (e) => {
  if (e.key === "Escape") return limparBusca();
  if ((e.key === "ArrowDown" || e.key === "ArrowUp") && busca?.d?.pessoas?.length) {
    e.preventDefault();
    const n = busca.d.pessoas.length, atual = busca.sel ?? (e.key === "ArrowDown" ? -1 : n);
    selecionar((atual + (e.key === "ArrowDown" ? 1 : -1) + n) % n);
  }
});
/* Ctrl+K ou / : vai direto para a busca */
document.addEventListener("keydown", (e) => {
  const digitando = ["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName);
  if ((e.ctrlKey && e.key.toLowerCase() === "k") || (e.key === "/" && !digitando)) {
    e.preventDefault();
    if ($("painel-individual").hidden) abrirAba("individual");
    $("nome").focus(); $("nome").select();
  }
});

/* ============================= COLETIVO ============================= */
let linhas = []; // {tipo:'ok'|'escolher'|'nao', nome, matricula, texto, pessoas, motivo}
let colCriado = null; // resposta da criação (ou da edição)
let colCracha = null;
let colEdit = null;   // editando um coletivo que JÁ existe: {identity, nome, chave, originais:[matrículas]}
montarBotao($("colAdicionar"), "Adicionar", "adicionar");
montarBotao($("colColar"), "Colar lista", "colar");
montarBotao($("colAdicionarTodos"), "Adicionar todos", "adicionar");

function botaoRemover(rotulo, onclick) {
  const b = el("button", { type: "button", class: "remover", "aria-label": "Remover " + rotulo, onclick });
  b.innerHTML = SVG.lixeira; return b;
}
function desenharLinhas() {
  const ok = linhas.filter(l => l.tipo === "ok");
  contar($("colTotal"), ok.length);
  $("colVazio").hidden = linhas.length > 0;
  $("colLinhas").replaceChildren(...linhas.map((l, i) => {
    const remover = botaoRemover(l.nome || l.texto, (ev) => sumirLinha(ev.currentTarget.closest(".pessoa-col"), () => { linhas.splice(linhas.indexOf(l), 1); desenharLinhas(); }));
    const ent = l.animar ? " entra-esq" : ""; delete l.animar;
    if (l.tipo === "ok") {
      const nome = l.nome ? nomeBonito(l.nome) : "Fora da lista de liberados";
      const novoAqui = colEdit && !colEdit.originais.includes(l.matricula);
      return el("div", { class: "pessoa-col clicavel" + ent + (novoAqui ? " entra-agora" : "") + (l.nome ? "" : " fora"),
        role: "button", tabIndex: 0, title: "Ver o crachá com o rosto", "aria-label": `Ver o crachá de ${nome}`,
        onclick: (e) => { if (!e.target.closest(".remover")) verRetrato(l.matricula); },
        onkeydown: (e) => { if ((e.key === "Enter" || e.key === " ") && e.target === e.currentTarget) { e.preventDefault(); verRetrato(l.matricula); } } },
        selo(l.matricula, "id-mini"),
        el("span", { class: "n", textContent: nome }, novoAqui ? el("em", { class: "tag-novo", textContent: "entra" }) : null), el("span", { class: "m", textContent: l.matricula }), remover);
    }
    if (l.tipo === "nao")
      return el("div", { class: "pessoa-col nao" + ent }, el("span"), el("span", { class: "n", textContent: nomeBonito(l.texto) }), el("span", { class: "m", textContent: l.motivo }), remover);
    const mesmoNome = l.pessoas.every(p => p.nome === l.pessoas[0].nome);
    return el("div", { class: "pessoa-col escolher" + ent }, el("span"),
      el("div", {}, el("span", { class: "n", textContent: nomeBonito(mesmoNome ? l.pessoas[0].nome : l.texto) }),
        el("div", { class: "opcoes" }, ...l.pessoas.map(p => el("button", { type: "button", class: "mat", title: nomeBonito(p.nome), textContent: mesmoNome ? p.matricula : `${nomeCurto(p.nome)} · ${p.matricula}`,
          onclick: () => { linhas[i] = { tipo: "ok", nome: p.nome, matricula: p.matricula, novo: true, animar: true }; limparDuplicados(); desenharLinhas(); } })))),
      el("span", { class: "m", textContent: "Qual?" }), remover);
  }));
  if (!$("painel-coletivo").hidden) palcoColetivo();
}
function limparDuplicados() {
  const vistos = new Set();
  linhas = linhas.filter(l => l.tipo !== "ok" || (!vistos.has(l.matricula) && vistos.add(l.matricula)));
}
function receberItens(itens) {
  let novos = 0;
  for (const it of itens) {
    if (it.situacao === "unico") {
      const p = it.pessoas[0];
      if (!linhas.some(l => l.tipo === "ok" && l.matricula === p.matricula)) { linhas.push({ tipo: "ok", nome: p.nome, matricula: p.matricula, novo: true, animar: true }); novos++; }
    } else if (it.situacao === "opcoes") {
      if (!linhas.some(l => l.tipo === "escolher" && l.texto === it.texto)) linhas.push({ tipo: "escolher", texto: it.texto, pessoas: it.pessoas, animar: true });
    } else if (!linhas.some(l => l.tipo === "nao" && l.texto === it.texto)) {
      linhas.push({ tipo: "nao", texto: it.texto, motivo: it.situacao === "incompleto" ? "Nome incompleto" : "Não encontrado", animar: true });
    }
  }
  desenharLinhas();
  return novos;
}
async function resolver(nomes, btn) {
  carregando(btn, btn._txt);
  const r = await api("/api/resolver-nomes", { nomes });
  soltar(btn);
  if (!r.ok) { mostrarErro(r, () => resolver(nomes, btn)); return null; }
  return receberItens(r.itens);
}
/* ---------- sugestões enquanto digita (lista do Ahgora, filtrada aqui mesmo: sem esperar o servidor) ---------- */
// Usado no Individual e no Coletivo. A lista de nomes fica só na memória desta janela; nada é gravado.
let pessoasAhgora = null;
const camposComSugestao = [];
async function carregarPessoas() {
  if (pessoasAhgora || carregarPessoas._pedindo) return;
  carregarPessoas._pedindo = true;
  const r = await api("/api/sugestoes");
  carregarPessoas._pedindo = false;
  if (!r.ok) return;
  pessoasAhgora = r.pessoas.map(([nome, matricula]) => ({ nome, matricula, w: norm(nome).split(" ") }));
  camposComSugestao.forEach(c => { if (document.activeElement === c.input) c.sugerir(); });
}
function sugestoesPara(input, caixa, { aoEscolher, jaTem = () => false }) {
  const st = { itens: [], ativa: -1 };
  const fechar = () => {
    st.itens = []; st.ativa = -1;
    caixa.hidden = true; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant");
  };
  const sugerir = () => {
    const q = norm(input.value);
    const t = q.split(" ").filter(Boolean);
    if (!pessoasAhgora) carregarPessoas();
    if (!pessoasAhgora || !t.length || q.replace(/ /g, "").length < 2) return fechar();
    const numero = /^\d+$/.test(q);
    const achados = [];
    for (const p of pessoasAhgora)
      if (numero ? p.matricula.startsWith(q) : t.every(x => p.w.some(w => w.startsWith(x)))) achados.push(p);
    // primeiro quem COMEÇA com o que foi digitado (primeiro nome), depois o resto
    achados.sort((a, b) => (b.w[0].startsWith(t[0]) - a.w[0].startsWith(t[0])) || a.nome.localeCompare(b.nome));
    st.itens = achados.slice(0, 8);
    st.ativa = st.itens.length === 1 ? 0 : -1;
    if (!st.itens.length) return fechar();
    const base = input.id + "Sug";
    caixa.replaceChildren(...st.itens.map((p, i) => el("li", {
      id: base + i, role: "option", "aria-selected": String(i === st.ativa),
      class: (i === st.ativa ? "ativa" : "") + (jaTem(p) ? " ja" : ""),
      onmousedown: (e) => e.preventDefault(), onclick: () => escolher(p),
    }, el("span", { class: "n", textContent: nomeBonito(p.nome) }),
       el("span", { class: "m", textContent: jaTem(p) ? "já está" : p.matricula }))),
      ...(achados.length > 8 ? [el("li", { class: "mais", role: "presentation", textContent: `+${achados.length - 8}: continue digitando` })] : []));
    caixa.hidden = false; input.setAttribute("aria-expanded", "true");
    if (st.ativa >= 0) input.setAttribute("aria-activedescendant", base + st.ativa);
  };
  const mover = (d) => {
    st.ativa = (st.ativa + d + st.itens.length) % st.itens.length;
    [...caixa.querySelectorAll("li[role=option]")].forEach((li, i) => { li.classList.toggle("ativa", i === st.ativa); li.setAttribute("aria-selected", String(i === st.ativa)); });
    input.setAttribute("aria-activedescendant", input.id + "Sug" + st.ativa);
    caixa.querySelector(".ativa")?.scrollIntoView({ block: "nearest" });
  };
  const escolher = (p) => { fechar(); aoEscolher(p); };
  input.addEventListener("input", sugerir);
  input.addEventListener("focus", () => { if (!pessoasAhgora) carregarPessoas(); });   // abre só ao DIGITAR
  input.addEventListener("blur", () => setTimeout(fechar, 120));
  // captura: roda ANTES dos outros atalhos do campo (setas da lista, Esc que limpa a busca)
  input.addEventListener("keydown", (e) => {
    if (caixa.hidden) return;
    const pegar = () => { e.preventDefault(); e.stopImmediatePropagation(); };
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { pegar(); mover(e.key === "ArrowDown" ? 1 : -1); }
    else if (e.key === "Enter" && st.ativa >= 0) { pegar(); escolher(st.itens[st.ativa]); }
    else if (e.key === "Escape") { pegar(); fechar(); }
  }, true);
  const campo = { input, sugerir, fechar, st };
  camposComSugestao.push(campo);
  return campo;
}
// Coletivo: escolher adiciona na lista
const sugCol = sugestoesPara($("colBusca"), $("colSugestoes"), {
  jaTem: (p) => linhas.some(l => l.tipo === "ok" && l.matricula === p.matricula),
  aoEscolher: (p) => {
    if (linhas.some(l => l.tipo === "ok" && l.matricula === p.matricula)) { toast(`${nomeCurto(p.nome)} já está na lista.`); }
    else { linhas.push({ tipo: "ok", nome: p.nome, matricula: p.matricula, novo: true, animar: true }); desenharLinhas(); }
    $("colBusca").value = ""; $("colBusca").focus();
  },
});
// Individual: escolher já pesquisa e abre a pessoa certa (mesmo com homônimo)
const sugInd = sugestoesPara($("nome"), $("nomeSugestoes"), {
  aoEscolher: (p) => { $("nome").value = p.nome; buscarNome(false, p.matricula); },
});
setTimeout(carregarPessoas, 1500);   // já deixa a lista pronta para a primeira digitação
$("colForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const nome = $("colBusca").value.trim();
  if (!nome) return $("colBusca").focus();
  if ((await resolver([nome], $("colAdicionar"))) !== null) { $("colBusca").value = ""; $("colBusca").focus(); }
});
$("colColar").addEventListener("click", () => { $("colColarBox").hidden = !$("colColarBox").hidden; if (!$("colColarBox").hidden) $("colTexto").focus(); });
$("colAdicionarTodos").addEventListener("click", async () => {
  const nomes = $("colTexto").value.split(/\r?\n/).map(x => x.trim()).filter(Boolean);
  if (!nomes.length) return $("colTexto").focus();
  const novos = await resolver(nomes, $("colAdicionarTodos"));
  if (novos !== null) { $("colTexto").value = ""; $("colColarBox").hidden = true; toast(`${novos} adicionado(s).`); }
});
$("colNome").addEventListener("input", () => {
  if (colCracha) atualizarCrachaColetivo(false);
  desenharLocais();
  clearTimeout(contarVisiveis._t); contarVisiveis._t = setTimeout(contarVisiveis, 250);
});

/* ---------- lista de LOCAIS (dispositivos coletivos que já existem no Ahgora) ---------- */
// Vem do próprio Ahgora: o que alguém muda em um computador aparece nos outros.
const norm = (t) => String(t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toUpperCase().replace(/[^A-Z0-9]+/g, " ").trim();
let locais = null;          // [{identity, nome, grupo, _w:[palavras]}]
let contagem = {};          // identity -> {qtd, arquivado}
/* ícone de cada local, pela palavra do nome (aparelho tem prioridade: "TABLET DA SAÚDE" = tablet) */
const T = (d) => `<path class="t" d="${d}"/>`;   // parte clarinha do desenho
const ICONES_LOCAL = {
  celular: `<svg viewBox="0 0 24 24">${T("M9.5 2.5h5A2.5 2.5 0 0 1 17 5v14a2.5 2.5 0 0 1-2.5 2.5h-5A2.5 2.5 0 0 1 7 19V5a2.5 2.5 0 0 1 2.5-2.5z")}<path d="M9.5 2.5h5A2.5 2.5 0 0 1 17 5v14a2.5 2.5 0 0 1-2.5 2.5h-5A2.5 2.5 0 0 1 7 19V5a2.5 2.5 0 0 1 2.5-2.5zM10.5 18.5h3"/></svg>`,
  tablet: `<svg viewBox="0 0 24 24">${T("M6.5 3h11A2.5 2.5 0 0 1 20 5.5v13a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 18.5v-13A2.5 2.5 0 0 1 6.5 3z")}<path d="M6.5 3h11A2.5 2.5 0 0 1 20 5.5v13a2.5 2.5 0 0 1-2.5 2.5h-11A2.5 2.5 0 0 1 4 18.5v-13A2.5 2.5 0 0 1 6.5 3zM11 18h2"/></svg>`,
  notebook: `<svg viewBox="0 0 24 24">${T("M6.5 5h11A1.5 1.5 0 0 1 19 6.5V15H5V6.5A1.5 1.5 0 0 1 6.5 5z")}<path d="M6.5 5h11A1.5 1.5 0 0 1 19 6.5V15H5V6.5A1.5 1.5 0 0 1 6.5 5zM2.8 18.5h18.4"/></svg>`,
  bebe: `<svg viewBox="0 0 24 24">${T("M3.5 11.5h15a6 6 0 0 1-6 6h-3a6 6 0 0 1-6-6z")}<path d="M3.5 11.5h15a6 6 0 0 1-6 6h-3a6 6 0 0 1-6-6zM11 11.5V4a7.5 7.5 0 0 1 7.5 7.5M18.5 11.5l1.5-4.5h1.5M7.5 21a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3zM15.5 21a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3z"/></svg>`,
  escola: `<svg viewBox="0 0 24 24">${T("M5 10.5 12 6l7 4.5V20.5H5z")}<path d="M3 11.5 12 5.5l9 6M5 10.3V20.5h14V10.3M10 20.5v-5h4v5M12 5.5V2.5h3.5l-1 1.2 1 1.2H12M2.5 20.5h19"/></svg>`,
  saude: `<svg viewBox="0 0 24 24">${T("M7.5 3.5h9a4 4 0 0 1 4 4v9a4 4 0 0 1-4 4h-9a4 4 0 0 1-4-4v-9a4 4 0 0 1 4-4z")}<path d="M7.5 3.5h9a4 4 0 0 1 4 4v9a4 4 0 0 1-4 4h-9a4 4 0 0 1-4-4v-9a4 4 0 0 1 4-4zM12 8v8M8 12h8"/></svg>`,
  coracao: `<svg viewBox="0 0 24 24">${T("M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z")}<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.4 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z"/></svg>`,
  grupo: `<svg viewBox="0 0 24 24">${T("M2.5 20a6.5 6.5 0 0 1 13 0z")}<path d="M9 11.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20a6.5 6.5 0 0 1 13 0zM15.5 4.8a3.4 3.4 0 0 1 0 6.4M17.5 13.6A6.5 6.5 0 0 1 21.5 20"/></svg>`,
  predio: `<svg viewBox="0 0 24 24">${T("M6 3.5h12v17H6z")}<path d="M6 3.5h12v17H6zM9 7.5h2M13 7.5h2M9 11.5h2M13 11.5h2M10.5 20.5v-4h3v4M3.5 20.5h17"/></svg>`,
  cone: `<svg viewBox="0 0 24 24">${T("M10 3.5h4l4.6 16H5.4z")}<path d="M10 3.5h4l4.6 16H5.4zM8.2 10h7.6M6.7 15h10.6M3.5 20.5h17"/></svg>`,
  livro: `<svg viewBox="0 0 24 24">${T("M12 6.5C10 5 7 4.5 3.5 5v13.5c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5c-3.5-.5-6.5 0-8.5 1.5z")}<path d="M12 6.5C10 5 7 4.5 3.5 5v13.5c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5c-3.5-.5-6.5 0-8.5 1.5zM12 6.5V20"/></svg>`,
  bola: `<svg viewBox="0 0 24 24">${T("M12 3.5a8.5 8.5 0 1 1 0 17 8.5 8.5 0 0 1 0-17z")}<path d="M12 3.5a8.5 8.5 0 1 1 0 17 8.5 8.5 0 0 1 0-17zM12 8.2l3.4 2.5-1.3 4h-4.2l-1.3-4zM12 3.5v4.7M15.4 10.7l4.6-1.4M14.1 14.7l2.6 4M9.9 14.7l-2.6 4M8.6 10.7 4 9.3"/></svg>`,
  escudo: `<svg viewBox="0 0 24 24">${T("M12 3l7.5 3v5.5c0 4.6-3.2 8-7.5 9.5-4.3-1.5-7.5-4.9-7.5-9.5V6z")}<path d="M12 3l7.5 3v5.5c0 4.6-3.2 8-7.5 9.5-4.3-1.5-7.5-4.9-7.5-9.5V6zM9 12l2.2 2.2L15.5 10"/></svg>`,
  pino: `<svg viewBox="0 0 24 24">${T("M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11z")}<path d="M12 21s-6.5-6.2-6.5-11a6.5 6.5 0 0 1 13 0c0 4.8-6.5 11-6.5 11zM12 12.4a2.4 2.4 0 1 0 0-4.8 2.4 2.4 0 0 0 0 4.8z"/></svg>`,
};
const PALAVRA_ICONE = {
  TABLET: "tablet", CELULAR: "celular", TOTEM: "celular", NOTEBOOK: "notebook", COMPUTADOR: "notebook",
  CEI: "bebe", CMEI: "bebe", CRECHE: "bebe", BERCARIO: "bebe",
  ESCOLA: "escola", EMEF: "escola", EMEI: "escola", EEB: "escola", EEF: "escola", EMEB: "escola", COLEGIO: "escola", CEJA: "escola", APAE: "escola",
  UBS: "saude", USF: "saude", ESF: "saude", PSF: "saude", UPA: "saude", HOSPITAL: "saude", SAMU: "saude", CAPS: "saude",
  POLICLINICA: "saude", CLINICA: "saude", FARMACIA: "saude", SAUDE: "saude", VIGILANCIA: "saude",
  CRAS: "coracao", CREAS: "coracao", ABRIGO: "coracao", CONSELHO: "grupo", COLETIVO: "grupo",
  GARAGEM: "cone", OBRAS: "cone", OFICINA: "cone", USINA: "cone",
  BIBLIOTECA: "livro", TEATRO: "livro", GINASIO: "bola", ESTADIO: "bola", DEFESA: "escudo", BOMBEIROS: "escudo",
  RUA: "pino", AVENIDA: "pino", BAIRRO: "pino", LOTEAMENTO: "pino", DISTRITO: "pino",
};
const APARELHOS = new Set(["tablet", "celular", "notebook"]);
function iconeDoLocal(palavras) {
  const achados = palavras.map(w => PALAVRA_ICONE[w]).filter(Boolean);
  return achados.find(i => APARELHOS.has(i)) || achados[0] || "predio";
}
let localizacoes = [];      // nomes de localização do Ahgora (para sugerir nome de um coletivo NOVO)
const pedindoContagem = new Set();
montarBotao($("locaisAtualizar"), "Atualizar", "girar");
$("locaisAtualizar").addEventListener("click", () => carregarLocais(true));

async function carregarLocais(atualizar = false) {
  const btn = $("locaisAtualizar");
  carregando(btn, "Atualizar");
  if (!locais) $("locaisLista").replaceChildren(el("div", { class: "locais-vazio", textContent: "Carregando os locais do Ahgora…" }));
  const r = await api("/api/coletivo/locais", { atualizar });
  soltar(btn);
  if (!r.ok) {
    if (r.tipo === "sessao") return mostrarErro(r, () => carregarLocais(atualizar));
    if (!locais) $("locaisLista").replaceChildren(el("div", { class: "locais-vazio", textContent: "Não consegui carregar os locais. Clique em Atualizar." }));
    return;
  }
  if (atualizar) { contagem = {}; pedindoContagem.clear(); toast("Locais atualizados."); }
  locais = r.locais.map(l => ({ ...l, _w: norm(l.nome).split(" ") }));
  desenharLocais(); contarVisiveis();
}
function locaisFiltrados() {
  if (!locais) return [];
  const t = norm($("colNome").value).split(" ").filter(Boolean);
  return locais.filter(l => !contagem[l.identity]?.arquivado && t.every(x => l._w.some(w => bateLocal(w, x))));
}
// palavra curta (até 3 letras, ex.: CEI) tem que ser a palavra INTEIRA; as maiores valem pelo começo
const bateLocal = (palavra, digitado) => digitado.length <= 3 ? palavra === digitado : palavra.startsWith(digitado);
function desenharLocais() {
  const caixa = $("colLocais");
  caixa.hidden = !!(colEdit || colCriado);
  if (caixa.hidden || !locais) return;
  const lista = locaisFiltrados();
  $("locaisTotal").textContent = String(locais.filter(l => !contagem[l.identity]?.arquivado).length);
  if (!lista.length) {
    const digitado = $("colNome").value.trim();
    const t = norm(digitado).split(" ").filter(Boolean);
    const sugest = t.length ? localizacoes.filter(n => t.every(x => norm(n).split(" ").some(w => w.startsWith(x)))).slice(0, 4) : [];
    $("locaisLista").replaceChildren(el("div", { class: "locais-vazio", textContent: digitado
      ? `Nenhum dispositivo com "${digitado}". Monte a lista abaixo para criar um novo.` : "Nenhum local encontrado." }),
      ...sugest.map(n => el("button", { type: "button", class: "local usar-nome", onclick: () => { $("colNome").value = n; $("colNome").dispatchEvent(new Event("input")); $("colBusca").focus(); } },
        el("span", { class: "ln", textContent: n }), el("span", { class: "lq", textContent: "usar este nome" }))));
    $("locaisLista").classList.remove("grade");
    return;
  }
  const MAX = 150;
  const caixaLista = $("locaisLista");
  caixaLista.classList.add("grade");
  caixaLista.replaceChildren(...lista.slice(0, MAX).map((l, i) => {
    const c = contagem[l.identity];
    const ico = l._ico || (l._ico = iconeDoLocal(l._w));
    const desenho = el("span", { class: "li", "aria-hidden": "true" }); desenho.innerHTML = ICONES_LOCAL[ico];
    const b = el("button", { type: "button", class: "local ic-" + ico, "data-id": l.identity, "data-ico": ico, title: l.nome, onclick: (e) => abrirLocal(l, e.currentTarget) },
      desenho,
      el("span", { class: "ln", textContent: l.nome }),
      el("span", { class: "lq" + (c ? "" : " carregando"), textContent: c ? `${c.qtd} ${c.qtd === 1 ? "servidor" : "servidores"}` : "…" }));
    if (!l._visto) { l._visto = true; b.classList.add("chega"); b.style.setProperty("--i", Math.min(i, 18)); }
    return b;
  }), ...(lista.length > MAX ? [el("div", { class: "locais-vazio", textContent: `e mais ${lista.length - MAX}: digite para filtrar.` })] : []));
}
async function contarVisiveis() {
  // pede a quantidade de servidores aos poucos, só do que está aparecendo
  const falta = locaisFiltrados().slice(0, 150).map(l => l.identity).filter(i => !contagem[i] && !pedindoContagem.has(i)).slice(0, 20);
  if (!falta.length) return;
  falta.forEach(i => pedindoContagem.add(i));
  const r = await api("/api/coletivo/contar", { identities: falta });
  falta.forEach(i => pedindoContagem.delete(i));
  if (!r.ok) return;
  Object.assign(contagem, r.contagem);
  desenharLocais();
  contarVisiveis();
}
async function abrirLocal(l, linha) {
  if (linha.classList.contains("abrindo")) return;
  linha.classList.add("abrindo");
  linha.querySelector(".lq").textContent = "abrindo…";
  const r = await api("/api/coletivo/abrir", { identity: l.identity });
  linha.classList.remove("abrindo");
  if (!r.ok) {
    desenharLocais();
    if (r.tipo === "sessao") return mostrarErro(r, () => abrirLocal(l, linha));
    if (/arquivado/i.test(r.erro)) { contagem[l.identity] = { qtd: 0, arquivado: true }; desenharLocais(); }
    return toast(r.erro);
  }
  entrarEdicao(r);
}
function entrarEdicao(a) {
  colEdit = { identity: a.identity, nome: a.nome, chave: a.chave, originais: a.pessoas.map(p => p.matricula),
    pessoas: Object.fromEntries(a.pessoas.map(p => [p.matricula, p.nome])) };
  colCriado = null;
  linhas = a.pessoas.map(p => ({ tipo: "ok", nome: p.nome, matricula: p.matricula, animar: true }));
  $("colNome").value = a.nome; $("colNome").readOnly = true;
  $("colExistente").replaceChildren(el("div", { class: "ce-item editando" },
    el("div", {}, el("b", { textContent: "Editando: " + a.nome }), el("span", { textContent: "A chave continua a mesma. Ninguém precisa reativar." })),
    botao("Sair da edição", "contorno", "girar", sairEdicao)));
  $("colExistente").hidden = false;
  desenharLinhas(); palcoColetivo(true); desenharLocais(); $("colBusca").focus();
}
function sairEdicao() {
  colEdit = null; colCriado = null; linhas = [];
  $("colNome").readOnly = false; $("colNome").value = ""; $("colExistente").hidden = true;
  desenharLinhas(); palcoColetivo(true); desenharLocais(); contarVisiveis(); $("colNome").focus();
}
function diferencaEdicao() {
  const agora = linhas.filter(l => l.tipo === "ok");
  const mats = agora.map(l => l.matricula);
  return { agora, entram: agora.filter(l => !colEdit.originais.includes(l.matricula)), saem: colEdit.originais.filter(m => !mats.includes(m)) };
}
function pedirSalvarColetivo() {
  const { agora, entram, saem } = diferencaEdicao();
  if (!agora.length) return toast("O dispositivo precisa de pelo menos um servidor.");
  const pendente = linhas.find(l => l.tipo === "escolher");
  if (pendente) return toast(`Escolha a matrícula de ${nomeBonito(pendente.texto)} ou tire da lista.`);
  if (!entram.length && !saem.length) return toast("Nada mudou na lista.");
  const nomeDe = m => { const p = colEdit.pessoas[m]; return p ? nomeBonito(p) : "Fora da lista de liberados"; };
  confirmar({
    titulo: "Salvar alterações no coletivo",
    conteudo: [dl(["Dispositivo", colEdit.nome], ["Fica com", `${agora.length} ${agora.length === 1 ? "servidor" : "servidores"}`]),
      entram.length ? el("div", { class: "rotulo", textContent: `Entram (${entram.length})` }) : null,
      entram.length ? el("ul", { class: "lista-nomes" }, ...entram.map(p => el("li", {}, nomeBonito(p.nome), el("span", { textContent: p.matricula })))) : null,
      saem.length ? el("div", { class: "rotulo sai", textContent: `Saem (${saem.length})` }) : null,
      saem.length ? el("ul", { class: "lista-nomes sai" }, ...saem.map(m => el("li", {}, nomeDe(m), el("span", { textContent: m })))) : null].filter(Boolean),
    alerta: saem.length ? "Quem sai não consegue mais bater o ponto nesse celular." : null,
    textoOk: saem.length ? "Sim, salvar e tirar" : "Salvar", icone: "salvar", perigo: saem.length > 0,
    onOk: () => salvarColetivo(agora),
  });
}
async function salvarColetivo(agora) {
  const btn = $("colSalvar");
  if (btn) carregando(btn, "Salvando");
  const r = await api("/api/coletivo/salvar", { identity: colEdit.identity, matriculas: agora.map(l => l.matricula), originais: colEdit.originais, confirmado: true });
  if (!r.ok) {
    if (btn) soltar(btn);
    if (r.tipo === "sessao") return mostrarErro(r, () => palcoColetivo(true));
    infoP.querySelector(".ip-aviso.forte")?.remove();
    return infoP.prepend(ipAviso(r.erro, "forte tremer"));
  }
  delete contagem[colEdit.identity];
  colCriado = r; colEdit = null;
  if (r.mensagem) r._botaoCopiar = botaoCopiar(r.mensagem, { copiarJa: true, nome: r.nome_dispositivo });
  $("colExistente").hidden = true;
  linhas.forEach(l => delete l.novo);
  desenharLinhas();
  const st = colCracha.querySelector(".c-status");
  st.replaceChildren(el("span", { class: "st verde", textContent: "Atualizado agora" }));
  decodificar(colCracha._celulas, r.chave, () => carimbar(colCracha, "ATUALIZADO"));
  cabides.forEach(c => c.empurrar(24));
  desenharInfoColetivo();
  r._botaoCopiar?.focus();
}

function conteudoColetivo() {
  const ok = linhas.filter(l => l.tipo === "ok");
  const nome = colCriado ? colCriado.nome_dispositivo : $("colNome").value.trim();
  const itens = ok.slice(0, 5).map(l => el("li", { class: l.novo ? "novo-item" : null }, el("span", { textContent: l.nome ? nomeBonito(l.nome) : "Fora da lista" }), el("span", { textContent: l.matricula })));
  ok.forEach(l => delete l.novo);
  if (ok.length > 5) itens.push(el("li", { class: "mais", textContent: `e mais ${ok.length - 5}` }));
  const chaveTxt = colCriado ? colCriado.chave : colEdit ? colEdit.chave : "";
  const chave = celulas(chaveTxt, chaveTxt ? "" : "vazia");
  const filhos = [topoCracha("Dispositivo coletivo"),
    el("div", { class: "c-coletivo-nome" + (nome ? "" : " vazio"), textContent: nome || "Sem nome ainda" }),
    el("div", { class: "c-conta" }, el("b", { textContent: String(colCriado ? colCriado.quantidade : ok.length) }), el("span", { textContent: (colCriado ? colCriado.quantidade : ok.length) === 1 ? "servidor" : "servidores" })),
    itens.length ? el("ul", { class: "c-lista" }, ...itens) : null,
    el("div", { class: "c-chave" }, el("span", { class: "c-rot", textContent: "Chave de ativação" }), chave),
    el("div", { class: "c-status" }, el("span", { class: "st " + (colCriado ? "verde" : colEdit ? "ambar" : "cinza"),
      textContent: colCriado ? (colCriado.editado ? "Atualizado agora" : colCriado.modo_teste ? "Teste criado" : "Criado agora") : colEdit ? "Editando" : "Montando a lista" }))];
  return { filhos, chave };
}
function atualizarCrachaColetivo(empurrar = true) {
  const { filhos, chave } = conteudoColetivo();
  const velho = colCracha.querySelector(".c-conta b")?.textContent;
  colCracha.replaceChildren(...filhos.filter(Boolean), el("span", { class: "brilho-cracha", "aria-hidden": "true" }));
  const b = colCracha.querySelector(".c-conta b");
  if (velho != null && b && velho !== b.textContent) { const novo = Number(b.textContent); b.textContent = velho; contar(b, novo); }
  colCracha._celulas = chave;
  if (empurrar) cabides.forEach(c => c.empurrar(20));
}
function palcoColetivo(novo = false) {
  if (novo || !colCracha || !colCracha.isConnected) {
    prepararPalco();
    colCracha = el("figure", { class: "cracha largo revelar", "aria-label": "Crachá do dispositivo coletivo" });
    const quem = colCracha; setTimeout(() => quem.classList.remove("revelar"), ms(2000));
    atualizarCrachaColetivo(false);
    pendurar(colCracha, { tipo: "largo", impulso: 22 });
  } else atualizarCrachaColetivo(true);
  desenharInfoColetivo();
}
function desenharInfoColetivo() {
  infoP.replaceChildren();
  if (colCriado) {
    const r = colCriado;
    const novo = botao("Novo coletivo", "contorno", "girar", sairEdicao);
    const copiar = r._botaoCopiar || (r.mensagem ? botaoCopiar(r.mensagem, { nome: r.nome_dispositivo }) : null);
    const acoes = el("div", { class: "ip-acoes" }, ...[copiar, novo].filter(Boolean));
    if (r.modo_teste && r.identity) {
      acoes.append(botaoArquivarTeste(r.identity));
      // o teste recém-criado também pode ser editado (pra treinar a edição sem mexer em ninguém)
      if (!r.editado) acoes.append(botao("Editar este teste", "contorno", "etiqueta", () => entrarEdicao({
        identity: r.identity, nome: r.nome_dispositivo, chave: r.chave,
        pessoas: linhas.filter(l => l.tipo === "ok").map(l => ({ matricula: l.matricula, nome: l.nome })) })));
    }
    if (r.editado) {
      const partes = [r.entraram ? `${r.entraram} ${r.entraram === 1 ? "entrou" : "entraram"}` : "", r.sairam ? `${r.sairam} ${r.sairam === 1 ? "saiu" : "saíram"}` : ""].filter(Boolean);
      por(ipTitulo("Coletivo atualizado"), ipSub(`${partes.join(" e ")}. Agora são ${r.quantidade}. A chave continua a mesma.`), acoes);
    } else por(ipTitulo(r.modo_teste ? "Teste criado" : "Coletivo criado"), ipSub(`${r.quantidade} servidores num celular só.`), acoes);
    return;
  }
  if (colEdit) {
    const { agora, entram, saem } = diferencaEdicao();
    const salvar = botao("Salvar alterações", "branco", "salvar", pedirSalvarColetivo);
    salvar.id = "colSalvar";
    const pendente = linhas.find(l => l.tipo === "escolher");
    por(ipTitulo(`${agora.length} ${agora.length === 1 ? "servidor" : "servidores"}`),
      ipSub("Editando " + colEdit.nome + ". Adicione ou tire gente da lista e salve."),
      entram.length ? ipAviso(`${entram.length} ${entram.length === 1 ? "entra" : "entram"}.`, "verde") : null,
      saem.length ? ipAviso(`${saem.length} ${saem.length === 1 ? "sai" : "saem"}.`, "vermelho") : null,
      !entram.length && !saem.length ? ipAviso("Nada mudou ainda.", "") : null,
      pendente ? ipAviso(`Escolha a matrícula de ${nomeBonito(pendente.texto)}.`, "ambar") : null,
      el("div", { class: "ip-acoes" }, salvar));
    return;
  }
  const ok = linhas.filter(l => l.tipo === "ok").length;
  const pendente = linhas.find(l => l.tipo === "escolher");
  const fora = linhas.filter(l => l.tipo === "nao").length;
  const criar = botao("Criar dispositivo coletivo", "branco", "criar", pedirColetivo);
  criar.id = "colCriar";
  por(ipTitulo(ok ? `${ok} ${ok === 1 ? "servidor" : "servidores"}` : "Monte a lista"),
    ipSub("Um celular para vários servidores, como o da CEI."),
    pendente ? ipAviso(`Escolha a matrícula de ${nomeBonito(pendente.texto)}.`, "ambar") : null,
    fora ? ipAviso(`${fora} nome(s) não encontrado(s) ficam de fora.`, "vermelho") : null,
    el("div", { class: "ip-acoes" }, criar));
}
function pedirColetivo() {
  const nome = $("colNome").value.trim().replace(/\s+/g, " ");
  const pessoas = linhas.filter(l => l.tipo === "ok");
  if (nome.length < 3) { $("colNome").focus(); return toast("Dê um nome ao dispositivo."); }
  if (!pessoas.length) { $("colBusca").focus(); return toast("Adicione pelo menos um servidor."); }
  const pendente = linhas.find(l => l.tipo === "escolher");
  if (pendente) return toast(`Escolha a matrícula de ${nomeBonito(pendente.texto)} ou tire da lista.`);
  const ignorados = linhas.filter(l => l.tipo === "nao").length;
  confirmar({
    titulo: "Criar dispositivo coletivo",
    conteudo: [dl(["Nome no Ahgora", info.modo_teste ? info.nome_teste : nome], ["Servidores", String(pessoas.length)]),
      el("ul", { class: "lista-nomes" }, ...pessoas.map(p => el("li", {}, nomeBonito(p.nome), el("span", { textContent: p.matricula }))))],
    alerta: ignorados ? `${ignorados} nome(s) não encontrado(s) ficam de fora.` : null,
    textoOk: "Criar",
    onOk: () => criarColetivo(nome, pessoas),
  });
}
async function criarColetivo(nome, pessoas) {
  const btn = $("colCriar");
  if (btn) carregando(btn, "Criando");
  if (colCracha?._celulas) colCracha._celulas.className = "celulas imprimindo";
  const r = await api("/api/coletivo", { nome, matriculas: pessoas.map(p => p.matricula), confirmado: true });
  if (!r.ok) {
    if (btn) soltar(btn);
    if (colCracha?._celulas) colCracha._celulas.className = "celulas vazia";
    if (r.tipo === "sessao") return mostrarErro(r, () => palcoColetivo(true));
    infoP.querySelector(".ip-aviso.forte")?.remove();
    return infoP.prepend(ipAviso(r.erro, "forte tremer"));
  }
  colCriado = r;
  desenharLocais(); locais = null;   // recarrega na próxima vez (o novo coletivo entra na lista)
  r._botaoCopiar = botaoCopiar(r.mensagem, { copiarJa: true, nome: r.nome_dispositivo });
  const caixa = colCracha._celulas;
  const st = colCracha.querySelector(".c-status");
  st.replaceChildren(el("span", { class: "st verde", textContent: r.modo_teste ? "Teste criado" : "Criado agora" }));
  decodificar(caixa, r.chave, () => carimbar(colCracha, r.modo_teste ? "TESTE" : "CRIADO"));
  cabides.forEach(c => c.empurrar(24));
  desenharInfoColetivo();
  r._botaoCopiar.focus();
}

/* ---------- crachá com o rosto (clique num servidor de "No dispositivo") ---------- */
const facesVistas = new Map();   // matrícula -> resposta da face (só na memória desta janela)
let retrato = null;              // {fundo, cab, i, lista, tecla}
function pessoasDoColetivo() { return linhas.filter(l => l.tipo === "ok"); }
function verRetrato(matricula) {
  const lista = pessoasDoColetivo();
  const i = lista.findIndex(l => l.matricula === matricula);
  if (i < 0) return;
  if (!retrato) abrirRetrato();
  retrato.lista = lista;
  mostrarRetrato(i, 0);
}
function abrirRetrato() {
  const anterior = document.activeElement;
  const ant = botaoIcone("Servidor anterior", "seta", "claro retrato-ant", () => passarRetrato(-1));
  const prox = botaoIcone("Próximo servidor", "seta", "claro retrato-prox", () => passarRetrato(1));
  const fechar = botao("Fechar", "primario", "feito", () => fecharRetrato());
  const contador = el("span", { class: "retrato-conta" });
  const cab = el("div", { class: "retrato-cabide" });
  const fundo = el("div", { class: "retrato-fundo", role: "dialog", "aria-modal": "true", "aria-label": "Crachá do servidor",
    onclick: (e) => { if (e.target === fundo || e.target.classList.contains("retrato-cena")) fecharRetrato(); } },
    el("div", { class: "retrato-cena" }, cab), el("div", { class: "retrato-controles" }, ant, contador, prox, fechar));
  const tecla = (e) => {
    if (e.key === "Escape") { e.preventDefault(); fecharRetrato(); }
    else if (e.key === "ArrowRight") passarRetrato(1);
    else if (e.key === "ArrowLeft") passarRetrato(-1);
  };
  document.addEventListener("keydown", tecla, true);
  document.body.append(fundo);
  retrato = { fundo, cab, contador, ant, prox, tecla, anterior, i: 0, lista: [] };
  fechar.focus();
}
function fecharRetrato() {
  if (!retrato) return;
  const { fundo, tecla, anterior } = retrato;
  retrato = null;
  document.removeEventListener("keydown", tecla, true);
  fundo.classList.add("saindo");
  setTimeout(() => fundo.remove(), ms(500));
  anterior?.focus?.();
}
function passarRetrato(d) {
  if (!retrato || retrato.lista.length < 2) return;
  const n = retrato.lista.length;
  mostrarRetrato((retrato.i + d + n) % n, d);
}
function mostrarRetrato(i, direcao) {
  const r = retrato, p = r.lista[i];
  r.i = i;
  r.contador.textContent = `${i + 1} de ${r.lista.length}`;
  r.ant.hidden = r.prox.hidden = r.lista.length < 2;
  const nome = p.nome ? nomeBonito(p.nome) : "Fora da lista de liberados";
  const foto = el("div", { class: "retrato-foto carregando" }, selo(p.matricula, "retrato-selo"));
  const status = el("span", { class: "st cinza", textContent: "Buscando o rosto…" });
  const local = ($("colNome").value || "").trim();
  const cracha = el("figure", { class: "cracha retrato", "aria-label": `Crachá de ${nome}, matrícula ${p.matricula}` },
    topoCracha("Registro de ponto"),
    foto,
    el("div", { class: "c-nome" + (nome.length > 30 ? " longo" : ""), textContent: nome }),
    el("div", { class: "retrato-mat" }, el("span", { class: "c-rot", textContent: "Matrícula" }), el("span", { class: "c-mat", textContent: p.matricula })),
    local ? el("div", { class: "retrato-local", textContent: local }) : null,
    el("div", { class: "c-barras" }, codigoBarras(p.matricula), el("span", { class: "dig", "aria-hidden": "true", textContent: p.matricula })),
    el("div", { class: "c-status" }, status),
    el("span", { class: "brilho-cracha", "aria-hidden": "true" }));
  const cordao = () => el("div", { class: "cordao", "aria-hidden": "true" }, el("span", { textContent: TEXTO_CORDAO }));
  const presilha = el("div", { class: "presilha", "aria-hidden": "true" }); presilha.innerHTML = PRESILHA;
  r.cab.replaceChildren(cordao(), presilha, cracha);
  // 1ª vez: cai e balança; trocando de pessoa: só balança pro lado da troca
  r.cab.classList.remove("cair", "balanca-dir", "balanca-esq"); void r.cab.offsetWidth;
  r.cab.classList.add(direcao > 0 ? "balanca-dir" : direcao < 0 ? "balanca-esq" : "cair");
  carregarRosto(p, foto, status);
}
async function carregarRosto(p, foto, status) {
  let r = facesVistas.get(p.matricula);
  if (!r) {
    r = await api("/api/face", { matricula: p.matricula });
    if (r.ok) { facesVistas.set(p.matricula, r); if (facesVistas.size > 60) facesVistas.delete(facesVistas.keys().next().value); }
  }
  if (!foto.isConnected) return;     // já passou para outra pessoa
  foto.classList.remove("carregando");
  if (!r.ok) {
    if (r.tipo === "sessao") { fecharRetrato(); return mostrarErro(r, () => verRetrato(p.matricula)); }
    foto.append(el("span", { class: "retrato-aviso", textContent: "Não consegui buscar o rosto" }));
    status.className = "st vermelho"; status.textContent = r.erro || "Erro ao buscar o rosto";
    return;
  }
  if (typeof r.imagem === "string" && r.imagem.startsWith("data:image/")) {
    const img = el("img", { src: r.imagem, alt: "Rosto de " + (p.nome ? nomeBonito(p.nome) : p.matricula) });
    img.addEventListener("load", () => foto.classList.add("com-foto"));
    foto.append(img);
  } else foto.append(el("span", { class: "retrato-aviso", textContent: r.tem_face ? (r.motivo || "Sem foto para mostrar") : "Sem rosto cadastrado" }));
  const quando = r.quando ? new Date(r.quando * 1000).toLocaleDateString("pt-BR") : "";
  const [cor, txt] = !r.tem_face ? ["ambar", "Sem face cadastrada"]
    : r.novo_cadastro ? ["ambar", "Novo cadastro do rosto pendente"]
    : ["verde", "Face cadastrada" + (quando ? " em " + quando : "")];
  status.className = "st " + cor; status.textContent = txt;
}

/* ============================= ATUALIZAÇÕES ============================= */
montarBotao($("atuProcurar"), "Procurar atualização", "girar");
montarBotao($("atuAplicar"), "Atualizar agora", "salvar");
let atu = null;   // última resposta de /api/atualizacao
function mostrarAtualizacao(r) {
  atu = r;
  $("atuVersao").textContent = "Versão instalada: " + (r.atual || "?");
  const st = $("atuStatus");
  st.className = "atu-status";
  $("atuNotas").hidden = true; $("atuAplicar").hidden = true;
  if (!r.ok) { st.textContent = r.erro; return; }
  if (!r.configurado) { st.textContent = "O endereço do GitHub ainda não foi configurado."; return; }
  if (!r.disponivel) { st.textContent = `Está tudo em dia (última versão: ${r.nova || r.atual}).`; return; }
  st.classList.add("nova");
  st.textContent = `Versão ${r.nova} disponível` + (r.publicada ? ` (publicada em ${r.publicada.split("-").reverse().join("/")})` : "") + ".";
  if (r.notas) { $("atuNotas").textContent = r.notas; $("atuNotas").hidden = false; }
  $("atuAplicar").hidden = false;
}
async function procurarAtualizacao(avisar = false) {
  const btn = $("atuProcurar");
  carregando(btn, "Procurando");
  const r = await api("/api/atualizacao");
  soltar(btn);
  mostrarAtualizacao(r);
  if (avisar && r.ok && !r.disponivel) toast(r.configurado ? "Já está na versão mais nova." : "GitHub ainda não configurado.");
  return r;
}
$("atuProcurar").addEventListener("click", () => procurarAtualizacao(true));
$("atuAplicar").addEventListener("click", () => pedirAtualizacao());

function pedirAtualizacao() {
  if (!atu?.disponivel) return;
  confirmar({
    titulo: `Atualizar para a versão ${atu.nova}?`,
    conteudo: [dl(["Instalada", atu.atual], ["Nova", atu.nova]),
      atu.notas ? el("pre", { class: "atu-notas", textContent: atu.notas }) : null,
      el("p", { class: "nota", style: "margin:0", textContent: "Login, mensagens e configurações ficam como estão. A ferramenta fecha e reabre sozinha." })].filter(Boolean),
    textoOk: "Atualizar agora", icone: "salvar", textoCancelar: "Depois",
    onOk: aplicarAtualizacao,
  });
}
async function aplicarAtualizacao() {
  const tela = el("div", { class: "atualizando", role: "alert" },
    el("div", {}, document.createTextNode(`Baixando a versão ${atu.nova}…`), el("small", { textContent: "Não feche a janela. Ela recarrega sozinha." })));
  document.body.append(tela);
  const r = await api("/api/atualizacao/aplicar", { confirmado: true });
  if (!r.ok) { tela.remove(); toast(r.erro); $("atuStatus").textContent = r.erro; return; }
  tela.firstChild.firstChild.textContent = "Instalando e reabrindo…";
  // espera a ferramenta voltar já na versão nova e recarrega a página
  const inicio = Date.now();
  const tentar = async () => {
    try {
      const v = await (await fetch("/api/info", { cache: "no-store" })).json();
      if (v.versao && v.versao !== atu.atual) return location.reload();
    } catch { /* ainda reiniciando */ }
    if (Date.now() - inicio > 180000) { tela.firstChild.firstChild.textContent = "Demorou demais para reabrir."; tela.querySelector("small").textContent = "Feche e abra a ferramenta de novo."; return; }
    setTimeout(tentar, 1500);
  };
  setTimeout(tentar, 2500);
}
// Ao abrir: procura sozinha e, se tiver versão nova, avisa numa janela na frente.
setTimeout(async () => {
  const r = await procurarAtualizacao();
  if (r.ok && r.disponivel && !document.querySelector(".modal-fundo")) pedirAtualizacao();
}, 2500);

/* ============================= MENSAGENS ============================= */
let msg = null; // {modelos, exemplo, atual, rascunhos}
montarBotao($("msgRestaurar"), "Restaurar padrão", "girar");
montarBotao($("msgSalvar"), "Salvar", "salvar");

async function carregarMensagens() {
  const r = await api("/api/mensagens");
  if (!r.ok) return toast(r.erro || "Não consegui carregar as mensagens.");
  msg = { modelos: r.modelos, exemplo: r.exemplo, atual: msg?.atual || "dispositivo_criado", rascunhos: msg?.rascunhos || {} };
  desenharMensagens();
}
const textoAtual = () => msg.rascunhos[msg.atual] ?? msg.modelos[msg.atual].texto;
const alterado = (k) => msg.rascunhos[k] !== undefined && msg.rascunhos[k] !== msg.modelos[k].texto;
function previa(texto) {
  if (msg.atual === "nao_encontrado") return texto;
  let t = texto;
  for (const [k, v] of Object.entries(msg.exemplo)) t = t.split("{" + k + "}").join(v);
  return t;
}
function marcarAlterado(aba, k) {
  const ponto = aba.querySelector(".ponto-alterado");
  if (alterado(k) && !ponto) aba.append(el("span", { class: "ponto-alterado", title: "Não salvo" }));
  if (!alterado(k) && ponto) ponto.remove();
  $("msgAlterado").hidden = !alterado(msg.atual);
}
function desenharMensagens() {
  const m = msg.modelos[msg.atual];
  if (msg._ultima && msg._ultima !== msg.atual) { const ed = document.querySelector(".editor"); ed.classList.remove("troca"); void ed.offsetWidth; ed.classList.add("troca"); }
  msg._ultima = msg.atual;
  $("msgAbas").replaceChildren(...Object.entries(msg.modelos).map(([k, v]) => {
    const aba = el("button", { type: "button", role: "tab", class: "aba" + (k === msg.atual ? " ativa" : ""), "aria-selected": String(k === msg.atual),
      onclick: () => { msg.atual = k; desenharMensagens(); } }, v.titulo);
    marcarAlterado(aba, k);
    return aba;
  }));
  $("msgAlterado").hidden = !alterado(msg.atual);
  $("msgTexto").value = textoAtual();
  $("msgPrevia").textContent = previa(textoAtual());
  $("msgCampos").replaceChildren(...m.campos.map(c => {
    const b = el("button", { type: "button", class: "campo-chip", onclick: () => inserirCampo(c) });
    const s = el("span", { "aria-hidden": "true", style: "display:inline-flex" }); s.innerHTML = SVG.etiqueta;
    b.append(s, "{" + c + "}"); return b;
  }));
}
function inserirCampo(c) {
  const t = $("msgTexto"), ini = t.selectionStart ?? t.value.length, fim = t.selectionEnd ?? ini;
  t.value = t.value.slice(0, ini) + "{" + c + "}" + t.value.slice(fim);
  t.focus(); t.selectionStart = t.selectionEnd = ini + c.length + 2;
  t.dispatchEvent(new Event("input"));
}
$("msgTexto").addEventListener("input", () => {
  msg.rascunhos[msg.atual] = $("msgTexto").value;
  $("msgPrevia").textContent = previa($("msgTexto").value);
  const pv = $("msgPrevia").parentElement; pv.classList.add("vivo"); clearTimeout(pv._t); pv._t = setTimeout(() => pv.classList.remove("vivo"), 160);
  marcarAlterado($("msgAbas").querySelector(".ativa"), msg.atual);
});
$("msgRestaurar").addEventListener("click", () => { $("msgTexto").value = msg.modelos[msg.atual].padrao; $("msgTexto").dispatchEvent(new Event("input")); });
$("msgSalvar").addEventListener("click", async () => {
  const b = $("msgSalvar");
  carregando(b, "Salvando");
  const r = await api("/api/mensagens", { chave: msg.atual, texto: $("msgTexto").value });
  soltar(b);
  if (!r.ok) return toast(r.erro);
  msg.modelos[msg.atual].texto = r.texto;
  delete msg.rascunhos[msg.atual];
  desenharMensagens();
  b.classList.add("ok"); montarBotao(b, "Salvo", "feito");
  clearTimeout(b._t); b._t = setTimeout(() => { b.classList.remove("ok"); montarBotao(b, "Salvar", "salvar"); }, ms(2200));
});

/* =========================== LOGIN DO AHGORA =========================== */
$("lgVer").innerHTML = SVG.olho;
montarBotao($("lgApagar"), "Apagar dados", "lixeira");
montarBotao($("lgEntrar"), "Entrar agora", "entrar");
montarBotao($("lgSalvar"), "Salvar", "salvar");

function mostrarLogin(d) {
  $("lgUsuario").value = d.usuario || "";
  $("lgEmpresa").value = d.empresa || "";
  $("lgSenha").value = "";
  $("lgSenha").placeholder = d.tem_senha ? "Salva. Digite só para trocar" : "";
  $("lgStatus").textContent = d.tem_senha ? "Senha guardada no chaveiro do sistema." : "Nenhuma senha salva.";
}
async function carregarLogin() {
  const r = await fetch("/api/login-config").then(r => r.json()).catch(() => null);
  if (r && r.ok) mostrarLogin(r); else $("lgStatus").textContent = "Não consegui ler os dados de login.";
}
$("lgVer").addEventListener("click", () => {
  const ver = $("lgSenha").type === "password";
  $("lgSenha").type = ver ? "text" : "password";
  $("lgVer").innerHTML = ver ? SVG.olhoFechado : SVG.olho;
  $("lgVer").setAttribute("aria-label", ver ? "Esconder senha" : "Mostrar senha");
});
$("lgSalvar").addEventListener("click", async () => {
  const b = $("lgSalvar");
  carregando(b, "Salvando");
  const r = await api("/api/login-config", { usuario: $("lgUsuario").value, empresa: $("lgEmpresa").value, senha: $("lgSenha").value || null });
  soltar(b);
  if (!r.ok) return toast(r.erro);
  mostrarLogin(r);
  $("lgSenha").type = "password"; $("lgVer").innerHTML = SVG.olho;
  b.classList.add("ok"); montarBotao(b, "Salvo", "feito");
  clearTimeout(b._t); b._t = setTimeout(() => { b.classList.remove("ok"); montarBotao(b, "Salvar", "salvar"); }, ms(2200));
});
$("lgApagar").addEventListener("click", () => confirmar({
  titulo: "Apagar dados de login",
  conteudo: [el("p", { style: "margin:0;color:var(--tinta-2)", textContent: "Usuário, código da empresa e senha saem da ferramenta e do chaveiro. A sessão atual continua valendo." })],
  textoOk: "Apagar", icone: "lixeira",
  onOk: async () => { await fetch("/api/login-config", { method: "DELETE" }).catch(() => null); carregarLogin(); toast("Dados de login apagados."); },
}));
$("lgEntrar").addEventListener("click", () => fazerLogin($("lgEntrar")));

/* ======================== NAVEGAÇÃO E INÍCIO ======================== */
let locaisOk = false;
const ORDEM_ABAS = ["individual", "coletivo", "mensagens"];
function abrirAba(nome) {
  const anterior = $("app").dataset.aba;
  $("app").dataset.aba = nome;
  if (anterior !== nome) {
    animarEntrada($("painel-" + nome), ORDEM_ABAS.indexOf(nome) >= ORDEM_ABAS.indexOf(anterior) ? 1 : -1);
    const b = document.querySelector(`.nav button[data-aba="${nome}"]`); b.classList.remove("ativando"); void b.offsetWidth; b.classList.add("ativando");
  }
  document.querySelectorAll(".nav button").forEach(b => { b.classList.toggle("ativa", b.dataset.aba === nome); b.setAttribute("aria-current", b.dataset.aba === nome ? "page" : "false"); });
  for (const p of ORDEM_ABAS) $("painel-" + p).hidden = p !== nome;
  moverIndicador();
  if (nome === "individual") { if (anterior !== "individual") desenharIndividual(); $("nome").focus(); }
  if (nome === "coletivo") {
    if (anterior !== "coletivo") palcoColetivo(true);
    $("colNome").focus();
    if (!locaisOk) { locaisOk = true; api("/api/locais").then(r => { if (r.ok) { localizacoes = r.locais; desenharLocais(); } else locaisOk = false; }); }
    if (!locais) carregarLocais(); else desenharLocais();
    carregarPessoas();
  }
  if (nome === "mensagens") { carregarMensagens(); carregarLogin(); }
}
document.querySelectorAll(".nav button").forEach(b => b.addEventListener("click", () => abrirAba(b.dataset.aba)));

desenharLinhas();
mostrarVazio();
fetch("/api/info").then(r => r.json()).then(async i => {
  info = i;
  // Aquece: conecta no Ahgora e deixa as listas prontas antes da 1ª busca
  estado("carregando", "Conectando");
  const r = await api("/api/aquecer", {});
  if (!r.ok) {
    if (r.tipo !== "sessao") estado("erro", "Sem conexão");
    if (!busca && $("app").dataset.aba === "individual") {
      desenharIndividual = () => mostrarErro(r, () => api("/api/aquecer", {}).then(x => { if (x.ok) mostrarVazio(); else mostrarErro(x); }));
      desenharIndividual();
    }
  }
}).catch(() => estado("erro", "Sem conexão"));

/* ============================ MOVIMENTO ============================ */
/* Carimbo: bate no crachá e ele sacode com o impacto. */
function carimbar(cracha, texto, cor = "") {
  if (!cracha || !cracha.isConnected) return;
  cracha.querySelector(".c-carimbo")?.remove();
  cracha.append(el("span", { class: "c-carimbo " + cor, "aria-hidden": "true", textContent: texto }));
  const p = cabides.find(x => x.cracha === cracha);
  setTimeout(() => { if (p) { p.quique(190); p.empurrar((Math.random() < .5 ? -1 : 1) * 18); } }, REDUZIR.matches ? 0 : ms(250));
}
/* Copiou: as letras da chave fazem uma onda */
function ondaChave() {
  for (const c of document.querySelectorAll(".cabide .celulas:not(.vazia)")) { c.classList.remove("onda"); void c.offsetWidth; c.classList.add("onda"); }
}
/* Um bilhete sai do botão e voa até a lista "Copiadas nesta sessão" */
function voar(de, alvoFn, atraso = 0) {
  if (REDUZIR.matches) return;
  setTimeout(() => {
    const alvo = alvoFn();
    if (!alvo || !de.isConnected) return;
    const a = de.getBoundingClientRect(), b = alvo.getBoundingClientRect();
    if (!b.width || b.bottom < 0 || b.top > innerHeight) return;
    const bilhete = el("div", { class: "voo", "aria-hidden": "true" }); bilhete.innerHTML = SVG.copiar;
    document.body.append(bilhete);
    const x0 = a.left + a.width / 2 - 22, y0 = a.top + a.height / 2 - 22, x1 = b.left + 8, y1 = b.top + b.height / 2 - 22;
    const anim = bilhete.animate([
      { transform: `translate(${x0}px, ${y0}px) scale(.5) rotate(0deg)`, opacity: 0 },
      { transform: `translate(${x0}px, ${y0 - 34}px) scale(1.12) rotate(-10deg)`, opacity: 1, offset: .18 },
      { transform: `translate(${(x0 + x1) / 2}px, ${Math.min(y0, y1) - 130}px) scale(1) rotate(-24deg)`, opacity: 1, offset: .55 },
      { transform: `translate(${x1}px, ${y1}px) scale(.45) rotate(0deg)`, opacity: .15 },
    ], { duration: ms(950), easing: "cubic-bezier(.45, 0, .25, 1)" });
    anim.onfinish = () => { bilhete.remove(); alvo.classList.remove("chegou", "nova"); void alvo.offsetWidth; alvo.classList.add("chegou"); };
  }, atraso);
}
/* Números contam até o valor novo e dão um pulinho */
function contar(alvo, novo) {
  const velho = Number(alvo.textContent) || 0;
  if (velho === novo || REDUZIR.matches) { alvo.textContent = novo; return; }
  alvo.classList.remove("pulo"); void alvo.offsetWidth; alvo.classList.add("pulo");
  const ini = performance.now();
  const passo = (t) => {
    const k = Math.min(1, (t - ini) / ms(420));
    alvo.textContent = Math.round(velho + (novo - velho) * (1 - (1 - k) ** 3));
    if (k < 1) requestAnimationFrame(passo);
  };
  requestAnimationFrame(passo);
}
/* Linha removida escorrega pra fora antes de sumir */
function sumirLinha(linha, fim) {
  if (!linha || REDUZIR.matches) return fim();
  linha.style.overflow = "hidden";
  const h = linha.offsetHeight;
  linha.animate([
    { opacity: 1, transform: "none", height: h + "px" },
    { opacity: 0, transform: "translateX(48px)", height: "0px", paddingTop: "0px", paddingBottom: "0px" },
  ], { duration: ms(280), easing: "cubic-bezier(.4, 0, .2, 1)" }).onfinish = fim;
}
/* Conteúdo de uma aba entra em cascata, vindo do lado para onde você foi */
function animarEntrada(caixa, dir = 1) {
  if (!caixa) return;
  [...caixa.children].forEach((c, k) => c.style.setProperty("--k", k));
  caixa.style.setProperty("--dir", dir);
  caixa.classList.remove("entrando"); void caixa.offsetWidth; caixa.classList.add("entrando");
  clearTimeout(caixa._t); caixa._t = setTimeout(() => caixa.classList.remove("entrando"), ms(1400));
}
/* A marcação da aba ativa desliza até a aba nova */
function moverIndicador(semAnimar = false) {
  const nav = document.querySelector(".nav"), ind = $("navInd"), ativa = nav?.querySelector("button.ativa");
  if (!ind || !ativa) return;
  ind.classList.toggle("sem-transicao", semAnimar);
  ind.style.width = ativa.offsetWidth + "px";
  ind.style.transform = `translateX(${ativa.offsetLeft}px)`;
}
/* A dica do campo de busca se digita sozinha */
const DICAS = ["Cole ou digite o nome", "Ctrl V já busca sozinho", "Ex.: Maria Clara Nunes"];
async function dicaDigitando() {
  const campo = $("nome"), pausa = (ms) => new Promise(r => setTimeout(r, ms));
  if (REDUZIR.matches) return;
  for (let k = 0; ; k = (k + 1) % DICAS.length) {
    const f = DICAS[k];
    for (let i = 1; i <= f.length; i++) { campo.placeholder = f.slice(0, i); await pausa(75); }
    await pausa(3000);
    for (let i = f.length; i >= 0; i--) { campo.placeholder = f.slice(0, i); await pausa(35); }
    await pausa(550);
  }
}
/* Onda que sai do ponto do clique, em qualquer botão */
document.addEventListener("pointerdown", (e) => {
  if (REDUZIR.matches || e.button !== 0) return;
  const alvo = e.target.closest(".btn, .btn-buscar, .nav button, .res, .mat, .campo-chip, .aba, .mini-btn");
  if (!alvo || alvo.disabled) return;
  const r = alvo.getBoundingClientRect(), tam = Math.max(r.width, r.height) * 2.2;
  const caixa = el("span", { class: "ondinha", "aria-hidden": "true" },
    el("span", { style: `left:${e.clientX - r.left - tam / 2}px;top:${e.clientY - r.top - tam / 2}px;width:${tam}px;height:${tam}px` }));
  alvo.append(caixa);
  setTimeout(() => caixa.remove(), ms(650));
}, true);
document.addEventListener("click", (e) => {
  const chip = e.target.closest(".campo-chip");
  if (chip) { chip.classList.remove("pop"); void chip.offsetWidth; chip.classList.add("pop"); }
});
function iniciarMovimento() {
  moverIndicador(true);
  new ResizeObserver(() => moverIndicador(true)).observe(document.querySelector(".nav"));
  document.fonts?.ready.then(() => moverIndicador(true));
  if (REDUZIR.matches) return;
  document.body.classList.add("abrindo");
  animarEntrada(document.querySelector(".topo"));
  animarEntrada($("painel-individual"));
  setTimeout(() => document.body.classList.remove("abrindo"), ms(1600));
  dicaDigitando();
}

iniciarMovimento();

/* ===================== FICHA: FACE, SENHA E MY AHGORA ===================== */
Object.assign(SVG, {
  rosto: '<svg viewBox="0 0 24 24"><circle class="t" cx="12" cy="12" r="6.6" fill="currentColor"/><circle cx="9.7" cy="10.6" r="1.1" fill="currentColor"/><circle cx="14.3" cy="10.6" r="1.1" fill="currentColor"/><path d="M9.5 13.9a3.4 3.4 0 0 0 5 0" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><path class="cantos" d="M3 7.5V5.2A2.2 2.2 0 0 1 5.2 3h2.3M16.5 3h2.3A2.2 2.2 0 0 1 21 5.2v2.3M21 16.5v2.3a2.2 2.2 0 0 1-2.2 2.2h-2.3M7.5 21H5.2A2.2 2.2 0 0 1 3 18.8v-2.3" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>',
  rostoReset: '<svg viewBox="0 0 24 24"><circle class="t" cx="10.5" cy="11" r="6.6" fill="currentColor"/><circle cx="8.3" cy="9.8" r="1.1" fill="currentColor"/><circle cx="12.7" cy="9.8" r="1.1" fill="currentColor"/><path d="M8.2 13a3.2 3.2 0 0 0 4.6 0" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><g class="giro"><circle cx="17.5" cy="17.5" r="5" style="fill:var(--sinal)"/><path d="M19.6 16.1a2.5 2.5 0 1 0 .3 2.2" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round"/><path d="M20.3 14.6v1.9h-1.9" fill="none" stroke="#FFFFFF" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></g></svg>',
  email: '<svg viewBox="0 0 24 24"><rect class="t" x="2.5" y="5" width="19" height="14" rx="2.6" fill="currentColor"/><path d="M3.6 7.2 12 13l8.4-5.8" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  chave: '<svg viewBox="0 0 24 24"><g class="chave-gira"><circle class="t" cx="8" cy="12" r="5.2" fill="currentColor"/><circle cx="8" cy="12" r="2.1" style="fill:var(--cor-btn,#2335F0)"/><rect x="11.8" y="10.9" width="10" height="2.3" rx="1.15" fill="currentColor"/><rect x="17.2" y="12" width="2.2" height="4.2" rx="1.1" fill="currentColor"/><rect x="20" y="12" width="1.9" height="3.2" rx=".95" fill="currentColor"/></g></svg>',
  app: '<svg viewBox="0 0 24 24"><rect class="t" x="4" y="2.5" width="11.5" height="19" rx="3" fill="currentColor"/><rect x="7.5" y="17.4" width="4.5" height="1.7" rx=".85" fill="currentColor"/><g class="pino"><circle cx="17.6" cy="7.4" r="4.6" style="fill:var(--sinal)"/><path d="M15.6 7.5l1.4 1.4 2.7-2.8" fill="none" stroke="#FFFFFF" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g></svg>',
});

/* botão-cartão: ícone em cima, nome, e uma linha dizendo o que faz */
function tile(titulo, desc, ico, onclick) {
  const b = el("button", { type: "button", class: "btn-tile", onclick });
  b._tile = true; b._desc = desc; montarBotao(b, titulo, ico);
  return b;
}
function maisAcoes(p, cracha, doDispositivo) {
  const verFace = tile("Ver face", "Mostra a foto cadastrada", "rosto", () => abrirFace(p, verFace, cracha, false));
  const resetFace = tile("Resetar face", "Mostra a foto e pede um novo cadastro", "rostoReset", () => abrirFace(p, resetFace, cracha, true));
  const senha = tile("Resetar senha", "Volta para a senha padrão", "chave", () => pedirResetSenha(p, senha));
  const app = tile("Ativar My Ahgora", "Liga o app na ficha", "app", () => pedirAtivarApp(p, app));
  // e-mail: cadastrar (ficha sem e-mail) ou alterar (corrigir um errado); some se não deu pra ler a ficha
  const email = p.email === "" ? tile("Cadastrar e-mail", "A ficha está sem e-mail", "email", () => pedirEmail(p, email))
    : p.email ? tile("Alterar e-mail", "Corrige um e-mail errado", "email", () => pedirEmail(p, email, p.email)) : null;
  return [el("div", { class: "ip-rot", textContent: "Ações do servidor" }), el("div", { class: "tiles" }, ...doDispositivo, verFace, resetFace, senha, app, ...(email ? [email] : []))];
}

async function abrirFace(p, btn, cracha, paraResetar) {
  carregando(btn, "Buscando a face");
  const r = await api("/api/face", { matricula: p.matricula });
  soltar(btn);
  if (!r.ok) return r.tipo === "sessao" ? mostrarErro(r, () => selecionar(busca.d.pessoas.indexOf(p))) : toast(r.erro);
  const temImagem = typeof r.imagem === "string" && r.imagem.startsWith("data:image/");
  const foto = temImagem ? el("img", { src: r.imagem, alt: "Face cadastrada de " + nomeBonito(p.nome) })
                         : el("div", { class: "face-vazia", textContent: r.motivo || "Sem foto para mostrar." });
  const quando = r.quando ? new Date(r.quando * 1000).toLocaleDateString("pt-BR") : "";
  const situacao = !r.tem_face ? "Sem face cadastrada" : r.novo_cadastro ? "Novo cadastro já pedido (pendente)" : "Cadastrada" + (quando ? " em " + quando : "");
  confirmar({
    titulo: paraResetar ? "Resetar face" : "Face cadastrada",
    conteudo: [linhaPessoa(p.nome, p.matricula), el("div", { class: "face-box" }, foto), dl(["Situação", situacao])],
    alerta: paraResetar ? "Depois do reset, a pessoa cadastra o rosto de novo na próxima batida pelo app." : null,
    textoOk: "Resetar face", icone: "rostoReset", textoCancelar: "Fechar",
    onOk: () => confirmarResetFace(p, btn, cracha),
  });
}
function confirmarResetFace(p, btn, cracha) {
  confirmar({
    titulo: "Tem certeza que quer resetar a face?",
    conteudo: [linhaPessoa(p.nome, p.matricula),
      el("p", { style: "margin:0;color:var(--tinta-2)", textContent: "A face atual deixa de valer. A pessoa vai precisar cadastrar o rosto de novo na próxima batida." })],
    textoOk: "Sim, resetar face", icone: "rostoReset", perigo: true,
    onOk: () => resetarFace(p, btn, cracha),
  });
}
async function resetarFace(p, btn, cracha) {
  carregando(btn, "Resetando");
  const r = await api("/api/face/resetar", { matricula: p.matricula, confirmado: true });
  soltar(btn);
  if (!r.ok) { infoP.querySelector(".ip-aviso.forte")?.remove(); return infoP.prepend(ipAviso(r.erro, "forte tremer")); }
  carimbar(cracha, "FACE");
  toast("Face resetada. A pessoa cadastra o rosto de novo.");
  por(ipAviso(r.confirmado ? "Face resetada: novo cadastro do rosto pedido." : "O Ahgora aceitou o reset, mas não consegui confirmar. Confira no Ahgora.", r.confirmado ? "verde" : "ambar"));
}

/* Senha e My Ahgora: a ferramenta só abre a ficha da pessoa no Ahgora (janela já logada).
   Quem altera e salva é você, no próprio site: nada é mudado pela ferramenta. */
/* ---------- ativar My Ahgora (marca o app na ficha; mesmo motor do reset de senha) ---------- */
function pedirAtivarApp(p, btn) {
  confirmar({
    titulo: "Ativar o My Ahgora",
    conteudo: [linhaPessoa(p.nome, p.matricula),
      el("p", { class: "nota", style: "margin:0", textContent: "Liga a opção \"App Meu Registro de Ponto\" na ficha do Ahgora. A ferramenta marca só essa opção, salva e confere." })],
    textoOk: "Sim, ativar", icone: "app",
    onOk: () => ativarApp(p, btn),
  });
}
async function ativarApp(p, btn) {
  carregando(btn, "Ativando o My Ahgora");
  const r = await fetch("/api/app/ativar", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ matricula: p.matricula, confirmado: true }) }).then(x => x.json())
    .catch(() => ({ ok: false, erro: "A ferramenta não respondeu. Confira a ficha no Ahgora." }));
  soltar(btn);
  infoP.querySelector(".ip-aviso.forte")?.remove();
  if (!r.ok) {
    infoP.prepend(ipAviso(r.erro || "Não consegui ativar o My Ahgora.", "forte tremer"));
    const abrir = botao("Abrir a ficha no navegador", "contorno", "app", () => abrirNoAhgora(p, abrir));
    infoP.querySelector(".ip-aviso.forte").after(abrir);
    return;
  }
  if (r.ja_estava) toast(`O My Ahgora de ${nomeCurto(p.nome)} já estava ligado.`);
  else toast(r.conferido && !r.outros_mudaram ? "My Ahgora ligado e conferido." : "Salvo, mas a conferência estranhou algo. Confira no Ahgora.");
  buscarNome(true, p.matricula);   // pesquisa de novo: agora dá para criar o dispositivo
}

/* ---------- cadastrar e-mail (só quando a ficha está sem; mesmo motor do reset de senha) ---------- */
const EMAIL_OK = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/;
function pedirEmail(p, btn, inicial = "") {
  const alterar = !!p.email;                       // já tem e-mail: é correção
  const campo = el("input", { type: "email", class: "campo-texto", placeholder: "nome@exemplo.com", value: inicial,
    autocomplete: "off", spellcheck: false, "aria-label": "E-mail" });
  confirmar({
    titulo: alterar ? "Alterar e-mail" : "Cadastrar e-mail",
    conteudo: [linhaPessoa(p.nome, p.matricula), alterar ? dl(["Hoje", p.email]) : null, campo,
      el("p", { class: "nota", style: "margin:0", textContent: "Vai direto para a ficha do Ahgora. A ferramenta muda só o e-mail e confere depois." })].filter(Boolean),
    textoOk: "Continuar", icone: "email",
    onOk: () => {
      const email = campo.value.trim();
      if (!EMAIL_OK.test(email) || email.length > 120) { toast("E-mail inválido. Confira e tente de novo."); return pedirEmail(p, btn, email); }
      if (alterar && email.toLowerCase() === p.email.toLowerCase()) return toast("É o mesmo e-mail que já está cadastrado.");
      confirmar({
        titulo: alterar ? "Confere a troca?" : "Confere o e-mail?",
        conteudo: [linhaPessoa(p.nome, p.matricula), alterar ? dl(["De", p.email], ["Para", email]) : dl(["E-mail", email])],
        textoOk: alterar ? "Sim, alterar" : "Sim, cadastrar", icone: "email",
        onOk: () => cadastrarEmail(p, btn, email, alterar ? p.email : null),
      });
    },
  });
  setTimeout(() => { campo.focus(); campo.select(); }, 50);
}
async function cadastrarEmail(p, btn, email, antigo = null) {
  carregando(btn, antigo ? "Alterando o e-mail" : "Cadastrando o e-mail");
  const r = await fetch("/api/email/cadastrar", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ matricula: p.matricula, email, antigo, confirmado: true }) }).then(x => x.json())
    .catch(() => ({ ok: false, erro: "A ferramenta não respondeu. Confira a ficha no Ahgora." }));
  soltar(btn);
  infoP.querySelector(".ip-aviso.forte")?.remove();
  if (!r.ok) return infoP.prepend(ipAviso(r.erro || "Não consegui cadastrar o e-mail.", "forte tremer"));
  const certo = r.conferido && !r.outros_mudaram;
  toast(certo ? (antigo ? "E-mail alterado e conferido." : "E-mail cadastrado e conferido.") : "E-mail salvo, mas a conferência estranhou algo.");
  p.email = email;
  buscarNome(true, p.matricula);
}

/* ---------- resetar senha (numa janela do Ahgora; a ferramenta confere antes e depois) ---------- */
function pedirResetSenha(p, btn) {
  if (p.senha === "padrao") return toast(`A senha de ${nomeCurto(p.nome)} já é a padrão.`);
  confirmar({
    titulo: "Resetar a senha do My Ahgora",
    conteudo: [linhaPessoa(p.nome, p.matricula),
      dl(["Senha nova", "a padrão (1234567)"], ["Hoje", p.senha === "alterada" ? "trocada pela pessoa" : "não sei"]),
      el("p", { class: "nota", style: "margin:0", textContent: "A ferramenta faz isso por trás, sem abrir nada: troca só a senha, salva e confere. Só se o Ahgora pedir login aparece uma janela para você entrar." })],
    textoOk: "Continuar", icone: "chave",
    onOk: () => confirmar({
      titulo: "Tem certeza que quer resetar a senha?",
      conteudo: [linhaPessoa(p.nome, p.matricula),
        el("p", { style: "margin:0;color:var(--tinta-2)", textContent: "A senha que a pessoa usa hoje deixa de valer. Ela vai entrar no app com 1234567." })],
      textoOk: "Sim, resetar senha", icone: "chave", perigo: true,
      onOk: () => resetarSenha(p, btn),
    }),
  });
}
async function resetarSenha(p, btn) {
  carregando(btn, "Resetando a senha");
  toast("Resetando a senha. Leva alguns segundos.");
  const r = await fetch("/api/senha/resetar", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ matricula: p.matricula, confirmado: true }) }).then(x => x.json())
    .catch(() => ({ ok: false, erro: "A ferramenta não respondeu. Confira a ficha no Ahgora." }));
  soltar(btn);
  infoP.querySelector(".ip-aviso.forte")?.remove();
  if (!r.ok) {
    infoP.prepend(ipAviso(r.erro || "Não consegui resetar a senha.", "forte tremer"));
    const abrir = botao("Abrir a ficha no navegador", "contorno", "app", () => abrirNoAhgora(p, abrir));
    infoP.querySelector(".ip-aviso.forte").after(abrir);
    return;
  }
  if (r.ja_estava) { p.senha = "padrao"; return toast(`A senha de ${nomeCurto(p.nome)} já era a padrão.`); }
  p.senha = "padrao";
  const certo = r.conferido_padrao && !r.outros_mudaram;
  toast(certo ? "Senha resetada para 1234567 e conferida." : "Senha salva, mas a conferência estranhou algo.");
  if (!certo) infoP.prepend(ipAviso("A senha foi salva, mas a conferência estranhou algo na ficha. Confira no Ahgora.", "forte"));
  buscarNome(true, p.matricula);   // atualiza: a mensagem volta a mandar a senha padrão
}
async function abrirNoAhgora(p, btn) {
  carregando(btn, "Abrindo o Ahgora");
  const r = await api("/api/abrir-ficha", { matricula: p.matricula });
  soltar(btn);
  if (!r.ok) {
    if (r.tipo === "sessao") return mostrarErro(r, () => selecionar(busca.d.pessoas.indexOf(p)));
    return toast(r.erro || "Não consegui abrir o Ahgora.");
  }
  toast("Abrindo a ficha no seu navegador. Altere e clique em Salvar lá.");
}

/* Digitou de novo? A busca antiga é descartada e, quando você para de digitar
   (e já tem nome + sobrenome), busca o nome novo sozinho. */
const PARTICULAS_BUSCA = new Set(["da", "de", "do", "das", "dos", "e", "di", "du"]);
let digitandoTimer;
function nomeCompletoDigitado(t) {
  return t.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().split(/[^a-z']+/).filter(w => w.length > 1 && !PARTICULAS_BUSCA.has(w)).length >= 2;
}
$("nome").addEventListener("input", () => {
  const nome = $("nome").value.trim();
  clearTimeout(digitandoTimer);
  if (buscaViva.ctrl && nome !== buscaViva.nome) pararBusca();
  if (!nomeCompletoDigitado(nome) || nome === buscaViva.nome || nome === busca?.nome) return;
  digitandoTimer = setTimeout(() => { if ($("nome").value.trim() === nome) buscarNome(); }, 700);
});
