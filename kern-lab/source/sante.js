"use strict";
// Health Inspection, le contrôle sanitaire : les lettres une par une à la loupe, des cercles sur les défauts,
// et un fichier pour celui qui corrige. Chargé avant appli.js, dont il se sert : rien ne s'y exécute au chargement.
const SORTES = [["tout", "All", "Tout"], ["cap", "Caps", "Majuscules"], ["bas", "Lowercase", "Minuscules"], ["accent", "Accents", "Lettres accentuées"], ["chiffre", "Figures", "Chiffres"], ["special", "Specials", "Ponctuation, symboles"], ["autre", "Alternates", "Ligatures, variantes"], ["cercle", "Marked", "Déjà annotées"]];
const V = { nom: null, sorte: "tout", famille: false, sel: -1, d: 120, z: 1, c: null, notes: null, perdu: false, passe: [], geste: null, menu: false, outil: "rond", g: 12, st: -1, seules: null };
// Au téléphone, la lettre prend tout l'écran : les filtres et l'export passent derrière Menu.
const TEL = matchMedia("(pointer:coarse)").matches && Math.min(screen.width, screen.height) < 600; // la vitre
// Le curseur règle la taille du cercle ou l'épaisseur du feutre, selon l'outil pris.
const COURSE = { rond: [12, 600], trait: [2, 80] };
const cran = (d, [a, b] = COURSE[V.outil]) => Math.round(100 * Math.log(d / a) / Math.log(b / a)), diam = (v, [a, b] = COURSE[V.outil]) => Math.round(a * (b / a) ** (v / 100));

// ---------------------------------------------------------------- les cercles, gardés sur l'appareil
const cle = (p) => `${p.nom}|${p.octets.length}`;
const CARNETS = { ronds: "sante", traits: "sante-traits" };
const carnet = (quoi = "ronds") => (V.notes ??= {})[quoi] ??= garde.lis(CARNETS[quoi]) || {};
const cercles = (p, nom) => carnet()[cle(p)]?.[nom] || [];
const traits = (p, nom) => carnet("traits")[cle(p)]?.[nom] || []; // {t: [x, y, x, y…], g: épaisseur}
const annotee = (p, s) => cercles(p, s.nom).length + traits(p, s.nom).length > 0;
function inscrit(p, nom, l, quoi = "ronds") {
  const c = carnet(quoi), k = cle(p);
  c[k] ??= {}; if (l.length) c[k][nom] = l; else delete c[k][nom];
  if (!Object.keys(c[k]).length) delete c[k];
  V.perdu = !garde.ecris(CARNETS[quoi], c) && Object.keys(c).length > 0;
}
const entoures = (p) => (p.etal || []).filter((s) => annotee(p, s));

// ---------------------------------------------------------------- ce qu'on passe en revue
const soeurs = (p) => P.filter((q) => q.f && q.f.famille === p.f.famille);
const sortes = async (p) => p.etal ??= await dis("etal", [p.octets], { rang: 0 });
async function verres(p, noms) {
  p.verres ??= {};
  const manque = noms.filter((n) => !p.verres[n]);
  if (manque.length) Object.assign(p.verres, await dis("loupe", [p.octets, manque], { rang: 0 }));
}
const garde_t_on = (p, s) => V.sorte === "tout" || (V.sorte === "cercle" ? annotee(p, s) : s.sorte === V.sorte);
const passe = (p) => V.famille ? soeurs(p) : [p];
const vides = (k) => !passe(ici()).some((q) => k === "cercle" ? entoures(q).length : k === "tout" || q.etal.some((s) => s.sorte === k));
const revue = (p) => passe(p).flatMap((q) => (q.etal || []).filter((s) => garde_t_on(q, s)).map((s) => ({ p: q, s })));
const ou = (l) => l.findIndex((x) => x.p.id === S.p && x.s.nom === V.nom);

async function sante() {
  const p = ici(), tour = ++S.tour;
  if (!P.length) return vide();
  if (!pret()) return;
  if (!p.f) return attends("Je regarde cette police.");
  if (!p.etal) attends("L'inspecteur enfile ses gants.");
  try { for (const q of passe(p)) await sortes(q); } catch { return tour === S.tour && attends(`${titre(p)} ne se laisse pas inspecter : ce fichier ne se lit pas comme une police.`); }
  if (tour !== S.tour) return;
  const l = revue(p); let i = ou(l);
  // La lettre gardée n'est pas dans ce filtre : on reprend à la première de la même graisse.
  if (i < 0 && l.length) { i = Math.max(0, l.findIndex((x) => x.p.id === S.p)); S.p = l[i].p.id; V.nom = l[i].s.nom; neuve(); cote(); }
  const x = l[i], pres = l.slice(Math.max(0, i - 12), i + 13);
  for (const q of new Set(pres.map((y) => y.p))) await verres(q, pres.filter((y) => y.p === q).map((y) => y.s.nom));
  if (tour !== S.tour) return;
  $("#main").innerHTML = `<div class="p stack"><div class="hd" style="margin:0"><div><h2>Health Inspection</h2><small>Le contrôle sanitaire : chaque lettre à la loupe, un cercle sur chaque défaut, un trait bleu pour montrer.</small></div>${soeurs(ici()).length > 1 ? `<label class="poids"><small style="margin-bottom:6px">Weight, la graisse à passer en revue</small><select data-poids><option value="0" ${V.famille ? "selected" : ""}>Toute la famille, graisse après graisse</option>${soeurs(ici()).map((q) => `<option value="${q.id}" ${!V.famille && q.id === S.p ? "selected" : ""}>${h(titre(q))}</option>`).join("")}</select></label>` : ""}</div>
  <div class="tri" role="group" aria-label="Quelles lettres">${SORTES.map(([k, t, f]) => `<button data-sorte="${k}" aria-pressed="${V.sorte === k}" ${k !== V.sorte && vides(k) ? "disabled" : ""}><b>${t}</b><small>${f}</small></button>`).join("")}</div></div>
  ${TEL ? `<button class="go" data-menu="0" ${x ? "" : "disabled"}>Open the loupe</button>` : ""}
  ${x ? `<div class="p vitrine ${TEL ? V.menu ? "cache" : "plein" : ""}"><div class="hd tete">${TEL ? `<button class="menu" data-menu="1"><b>Menu</b><small>Filtres</small></button>` : ""}<div><h3>${h(x.s.texte || x.s.nom)} <span class="num" id="rang">${i + 1} / ${l.length}</span></h3><small>${h(titre(x.p))}${x.s.texte && x.s.nom !== x.s.texte ? `, ${h(x.s.nom)}` : ""}</small></div><div class="defais"><button data-defais><b>Undo</b><small>Annuler</small></button><button data-efface><b>Remove</b><small>Enlever</small></button></div></div>
  <svg id="vitre" role="img" aria-label="${h(x.s.texte || x.s.nom)} à la loupe"><g transform="scale(1 -1)"><g id="lame"><path class="rep" d="M-9999 0H9999M0 -9999V9999M${x.p.verres[x.s.nom][1]} -9999V9999"/><path fill="currentColor" d="${x.p.verres[x.s.nom][0]}"/></g></g><g id="ronds"></g></svg>${TEL ? `<button class="un" data-zoom="0" hidden aria-label="Revenir à la taille d'origine"></button>` : ""}
  <div class="loupe"><button data-saute="-1" aria-label="Lettre d'avant" ${i ? "" : "disabled"}>←</button><span><button data-zoom="0.5" aria-label="Reculer">−</button><b class="num" id="grossi"></b><button data-zoom="2" aria-label="Grossir">+</button></span><div class="seg"><button data-outil="rond" aria-pressed="${V.outil === "rond"}">Circle</button><button data-outil="trait" aria-pressed="${V.outil === "trait"}"><i></i>Blue pen</button></div><button data-saute="1" aria-label="Lettre d'après" ${i < l.length - 1 ? "" : "disabled"}>→</button></div>
  <div class="sl"><div><span id="quoi"></span><b class="num" id="dit"></b></div><input type="range" id="diam" min="0" max="100">${TEL ? `<button data-note>Note</button>` : ""}</div>
  <div id="choisi"></div>
  <div class="bande">${pres.map((y) => { const [d, w, b] = y.p.verres[y.s.nom], g = Math.min(0, b[0]), e = Math.max(w, b[2], g + 300) - g; return `<button data-va="${y.p.id} ${h(y.s.nom)}" aria-current="${y === x}" aria-label="${h(y.s.texte || y.s.nom)}"><svg viewBox="${g - 40} ${-Math.max(960, b[3] + 30)} ${e + 80} ${Math.max(960, b[3] + 30) + Math.max(260, 30 - b[1])}" aria-hidden="true"><path transform="scale(1 -1)" fill="currentColor" d="${d}"/></svg>${annotee(y.p, y.s) ? "<i></i>" : ""}</button>`; }).join("")}</div></div>`
    : `<div class="p att">${V.sorte === "cercle" ? "Aucun cercle posé pour l'instant." : "Cette police n'a aucun signe de cette sorte."}</div>`}`;
  cotePlat();
  const f = $(".tri [aria-pressed=true]"); f.parentNode.scrollLeft = f.offsetLeft - f.parentNode.offsetLeft - 14;
  if (!x) return;
  V.v = { p: x.p, nom: x.s.nom, b: x.p.verres[x.s.nom][2], w: x.p.verres[x.s.nom][1] };
  cadre(); tire();
  if (V.entre) { $("#vitre").classList.add(V.entre); V.entre = null; }
  const c = $(".bande [aria-current=true]"); c.parentNode.scrollLeft = c.offsetLeft - c.parentNode.offsetLeft - c.parentNode.clientWidth / 2 + c.offsetWidth / 2;
}
function cotePlat() {
  const L = P.filter((p) => p.etal).flatMap((p) => entoures(p).map((s) => ({ p, s, n: cercles(p, s.nom).length + traits(p, s.nom).length }))), a = compte(), b = compte("traits"), n = a + b;
  $("#side").innerHTML = `<div class="p stack"><div><h3>The report</h3><small>${n ? `${[a && des(a, "cercle"), b && des(b, "trait")].filter(Boolean).join(" et ")} en tout, sur les polices du comptoir` : "Touche un défaut : un cercle se pose dessus."}</small></div>${n ? `<div class="pv">${L.slice(0, 60).map((x) => `<button data-va="${x.p.id} ${h(x.s.nom)}"><span>${h(x.s.texte || x.s.nom)}<small>${h(titre(x.p))}</small></span><b class="num">${x.n}</b></button>`).join("")}</div>` : ""}<button class="go" data-pdf ${n ? "" : "disabled"}>For the designer, PDF</button><button class="gh" data-ia ${n ? "" : "disabled"}>For an AI, zip</button><button class="coche" role="switch" data-seules aria-checked="${seules()}"><i></i><span>Marked letters only<small>Le zip ne donne que les lettres annotées, pas toute la police</small></span></button><small>Le PDF ne montre que les lettres annotées, avec chaque défaut en gros. Le zip y ajoute les points exacts du tracé et ${seules() ? "un extrait de la police" : "la police entière"}, pour qu'une IA puisse corriger.</small></div>
  <div class="p"><h3>How to inspect</h3><small style="margin-top:4px">Glisse à gauche ou à droite pour changer de lettre. Touche un défaut pour l'entourer. Attrape un cercle par son bord pour le déplacer.</small><small style="margin-top:8px">Prends Blue pen pour dessiner en bleu sur la lettre. Pour changer de lettre, prends alors les flèches.</small><small style="margin-top:8px">Undo annule ton dernier geste. Remove enlève le cercle ou le trait choisi : touche-le pour le choisir.</small><small style="margin-top:8px">${TEL ? "Pince pour voir de plus près. Une fois grossi, glisser promène la lettre : touche la pastille pour revenir à la taille d'origine." : "Prends + et −, ou la molette, pour voir de plus près. Une fois grossi, glisser promène la lettre : pour changer, prends les flèches."}</small><small style="margin-top:8px">${V.perdu ? "Ce navigateur ne garde rien : exporte avant de fermer la page." : "Tout reste gardé sur cet appareil."}</small></div>`;
}
const seules = () => V.seules ??= garde.lis("sante-seules") === true;
const compteur = () => { cotePlat(); $("[data-sorte=cercle]").disabled = V.sorte !== "cercle" && vides("cercle"); };
const compte = (quoi = "ronds") => P.reduce((n, p) => n + Object.values(carnet(quoi)[cle(p)] || {}).reduce((m, l) => m + l.length, 0), 0);

// ---------------------------------------------------------------- la vitre : grossir, promener, dessiner les cercles
const neuve = () => { V.z = 1; V.c = null; V.sel = V.st = -1; };
const boite = () => { const { b, w } = V.v, x0 = TEL ? b[0] : Math.min(b[0], 0), x1 = TEL ? b[2] : Math.max(b[2], w), m = TEL ? (x1 - x0) * .03 + 6 : 60, r = TEL ? 90 : 360, l = Math.max(x1 - x0, r) + 2 * m, t = Math.max(b[3] - b[1], r) + 2 * m; return { x: (x0 + x1) / 2, y: (b[1] + b[3]) / 2, l, t }; };
const px = () => 1 / ($("#vitre").getScreenCTM()?.a || 1); // ce que vaut un point d'écran, en millièmes
function cadre() {
  const o = boite(); V.c ??= [o.x, o.y];
  V.c = [borne(V.c[0], o.x - o.l / 2, o.x + o.l / 2), borne(V.c[1], o.y - o.t / 2, o.y + o.t / 2)];
  $("#vitre").setAttribute("viewBox", [V.c[0] - o.l / V.z / 2, -V.c[1] - o.t / V.z / 2, o.l / V.z, o.t / V.z].map((v) => v.toFixed(2)).join(" "));
  $("#grossi").textContent = `× ${V.z < 10 ? String(Math.round(V.z * 10) / 10).replace(".", ",") : Math.round(V.z)}`;
  const un = $(".un"); if (un) { un.hidden = V.z === 1; un.textContent = $("#grossi").textContent + " → × 1"; }
}
const rond = (c, i, u) => { const r = c.d / 2, s = i === V.sel; return `<g><circle cx="${c.x}" cy="${-c.y}" r="${r}" class="${s ? "sel" : ""}"/>${i < 0 ? "" : `<text x="${c.x + r * .71 + 5 * u}" y="${-c.y - r * .71 - 4 * u}" font-size="${15 * u}" stroke-width="${4 * u}">${i + 1}</text>`}</g>`; };
const lettre = (i) => (i > 25 ? lettre(Math.floor(i / 26) - 1) : "") + String.fromCharCode(97 + i % 26); // les traits portent des lettres, les cercles des numéros
const encreBleue = ({ t, g }, choisi) => { const d = `M${t[0]} ${-t[1]}` + (t.length < 3 ? "h.01" : "") + t.slice(2).reduce((s, v, i) => s + (i % 2 ? ` ${-v}` : `L${v}`), ""); return `${choisi ? `<path class="halo" stroke-width="${g + 7 * px()}" d="${d}"/>` : ""}<path class="bleu" stroke-width="${g}" d="${d}"/>`; };
function tire(fantome) {
  const { p, nom } = V.v, l = cercles(p, nom), e = traits(p, nom), feutre = V.outil === "trait", c = feutre ? e[V.st] : l[V.sel], u = px();
  $("#ronds").innerHTML = e.map((x, i) => encreBleue(x, feutre && i === V.st)).join("") + (V.cours ? encreBleue(V.cours) : "") + l.map((x, i) => rond(x, i, u)).join("") + (!fantome ? "" : feutre ? encreBleue({ t: [V.c[0], V.c[1]], g: V.g }) : rond({ x: V.c[0], y: V.c[1], d: V.d }, -1, u));
  $("[data-efface]").disabled = !c; $("[data-defais]").disabled = !V.passe.length;
  if (c) feutre ? V.g = c.g : V.d = c.d;
  const gros = feutre ? V.g : V.d;
  $("#quoi").innerHTML = feutre ? "Pen size<small>L'épaisseur du trait, avant de le tracer ou après</small>" : "Circle size<small>La taille du cercle, avant de le poser ou après</small>";
  $("#diam").setAttribute("aria-label", feutre ? "Épaisseur du trait" : "Taille du cercle");
  if (document.activeElement !== $("#diam") || c) $("#diam").value = cran(gros);
  $("#dit").textContent = `${gros} ‰`;
  const nb = $("[data-note]"); if (nb) { nb.classList.toggle("neuf", !!c?.note); }
  const z = $("#choisi"), n = `${V.outil} ${feutre ? V.st : V.sel}`; if (z.dataset.n === n && c) return;
  z.dataset.n = n; z.innerHTML = c ? `<div class="mot"><label><small style="margin-bottom:6px">${feutre ? `Blue line ${lettre(V.st)}, ce que tu veux montrer` : `Circle ${V.sel + 1}, ce qui cloche`}, si tu veux le dire</small><input class="w" id="note" maxlength="300" placeholder="${feutre ? "Courbe plus ronde, comme ça" : "Bosse, trou, trait trop maigre"}" value="${h(c.note)}"></label></div>` : "";
}
// Chaque geste se défait d'un coup : `geste` rassemble tout un glissement de doigt, ou tout un passage du curseur.
function change(f, geste = null, quoi = V.outil === "trait" ? "traits" : "ronds") {
  const { p, nom } = V.v, avant = (quoi === "traits" ? traits : cercles)(p, nom), l = avant.map((c) => ({ ...c }));
  if (!geste || geste !== V.geste) V.passe.push({ p, nom, avant, quoi });
  V.geste = geste; f(l); inscrit(p, nom, l, quoi);
}
async function defais() {
  let x; do x = V.passe.pop(); while (x && !P.includes(x.p));
  V.geste = null; if (!x) return tire();
  inscrit(x.p, x.nom, x.avant, x.quoi); V.sel = V.st = -1;
  if (V.v.p !== x.p || V.v.nom !== x.nom) await INSPECTE.va(`${x.p.id} ${x.nom}`);
  compteur(); tire();
}
// Un cercle se prend par son bord ; un petit, ou celui qu'on vient de choisir, par tout son dedans.
function prise(q, dedans) {
  const u = px(), l = cercles(V.v.p, V.v.nom); let m = -1, pres = 1e9;
  l.forEach((c, i) => { const e = Math.hypot(c.x - q[0], c.y - q[1]), r = c.d / 2, v = r < 26 * u ? Math.max(0, e - r) : Math.abs(e - r); if (v < 16 * u && v < pres) { m = i; pres = v; } });
  if (m < 0 && dedans && l[V.sel] && Math.hypot(l[V.sel].x - q[0], l[V.sel].y - q[1]) < l[V.sel].d / 2) m = V.sel;
  return m;
}
const point = (x, y) => { const q = new DOMPoint(x, y).matrixTransform($("#vitre").getScreenCTM().inverse()); return [q.x, -q.y]; };
function grossis(f, q = V.c) { const z = borne(V.z * f, 1, 32), k = V.z / z; V.c = [q[0] + (V.c[0] - q[0]) * k, q[1] + (V.c[1] - q[1]) * k]; V.z = z; if (z === 1) V.c = null; cadre(); tire(); }
function saute(n) { const p = ici(), l = revue(p), x = l[ou(l) + n]; if (!x) return; const autre = x.p.id !== S.p; S.p = x.p.id; V.nom = x.s.nom; neuve(); if (autre) cote(); V.entre = n > 0 ? "droite" : "gauche"; return sante(); }

let t = null; const doigts = new Map();
document.addEventListener("pointerdown", (e) => {
  if (!e.target.closest?.("#vitre") || e.button) return;
  e.preventDefault(); document.activeElement?.blur?.();
  const v = $("#vitre");
  if (e.isPrimary) { doigts.clear(); t = V.cours = null; glisseLame(0); } // un doigt dont le lever s'est perdu ne doit pas compter
  // Changer de lettre refait la vitre. Sur iPhone, le doigt encore posé continue de parler à l'ancienne : on l'écoute aussi.
  v.onpointermove = (x) => v.isConnected || doigtBouge(x); v.onpointerup = v.onpointercancel = (x) => v.isConnected || doigtLeve(x);
  v.setPointerCapture(e.pointerId); doigts.set(e.pointerId, [e.clientX, e.clientY]);
  if (doigts.size === 2) { glisseLame(0); V.cours = null; const [a, b] = [...doigts.values()]; t = { pince: Math.hypot(a[0] - b[0], a[1] - b[1]), milieu: [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] }; tire(); return; }
  if (doigts.size > 2) return;
  if (V.outil === "trait") { t = { x: e.clientX, y: e.clientY, trait: true, v: V.v, q: point(e.clientX, e.clientY) }; return; }
  const q = point(e.clientX, e.clientY), i = prise(q, true), c = cercles(V.v.p, V.v.nom)[i];
  t = { x: e.clientX, y: e.clientY, q, i, de: c && [c.x, c.y], c: V.c, v: V.v, u: px(), t: e.timeStamp };
});
// Le feutre : un point tous les deux points d'écran, c'est assez pour une courbe lisse.
function trace(e) {
  const pas = 2 * px();
  for (const x of e.getCoalescedEvents?.().length ? e.getCoalescedEvents() : [e]) {
    if (!V.cours) { if (Math.hypot(x.clientX - t.x, x.clientY - t.y) < 4) continue; V.cours = { t: t.q.map(Math.round), g: V.g }; V.st = -1; }
    const q = point(x.clientX, x.clientY), l = V.cours.t;
    if (Math.hypot(q[0] - l.at(-2), q[1] - l.at(-1)) >= pas) l.push(Math.round(q[0]), Math.round(q[1]));
  }
  if (V.cours) tire();
}
// Doigt levé : le trait est posé. Sans avoir bougé, c'était pour choisir un trait déjà là.
function leve(g) {
  const c = V.cours; V.cours = null;
  if (c) { if (c.t.length > 2) { change((l) => l.push(c)); V.st = traits(V.v.p, V.v.nom).length - 1; compteur(); } return tire(); }
  let pres = 16 * px(); V.st = -1;
  traits(V.v.p, V.v.nom).forEach((x, i) => { for (let k = 0; k < x.t.length; k += 2) { const e = Math.hypot(x.t[k] - g.q[0], x.t[k + 1] - g.q[1]) - x.g / 2; if (e < pres) { pres = e; V.st = i; } } });
  tire();
}
const glisseLame = (x) => { for (const s of ["#lame", "#ronds"]) $(s)?.setAttribute("transform", x ? `translate(${x} 0)` : ""); };
// La lettre a changé, ou va changer, depuis que le doigt est posé : il peut encore glisser, mais plus rien écrire.
const passee = (g) => g.v !== V.v || !V.c;
function doigtBouge(e) {
  if (!t || !doigts.has(e.pointerId) || !$("#vitre")) return;
  doigts.set(e.pointerId, [e.clientX, e.clientY]);
  if (t.pince) { const [a, b] = [...doigts.values()]; if (!b || !V.c) return; const n = Math.hypot(a[0] - b[0], a[1] - b[1]); const m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], u = px(); V.c = [V.c[0] - (m[0] - t.milieu[0]) * u, V.c[1] + (m[1] - t.milieu[1]) * u]; cadre(); grossis(n / t.pince, point(...m)); t.pince = n; t.milieu = m; return; }
  if (t.trait) return passee(t) ? void (V.cours = null) : trace(e);
  const dx = e.clientX - t.x, dy = e.clientY - t.y;
  if (!t.va && Math.hypot(dx, dy) < 8) return;
  t.va = true;
  if (passee(t)) return;
  if (t.i >= 0) { V.sel = t.i; change((l) => Object.assign(l[t.i], { x: Math.round(t.de[0] + dx * t.u), y: Math.round(t.de[1] - dy * t.u) }), t); tire(); }
  else if (V.z > 1) { V.c = [t.c[0] - dx * t.u, t.c[1] + dy * t.u]; cadre(); tire(); }
  else glisseLame(dx * t.u);
}
function doigtLeve(e) {
  if (!doigts.delete(e.pointerId) || !t) return;
  if (!$("#vitre")) { t = null; return; }
  const g = t, dx = e.clientX - g.x, dy = e.clientY - g.y; if (g.pince) { if (!doigts.size) t = null; if (V.c && V.z > 1 && V.z < 1.12) grossis(1 / V.z); return; } // à peine grossi : on revient à × 1, où glisser change de lettre
  t = null; glisseLame(0);
  if (e.type === "pointercancel") { V.cours = null; return tire(); }
  if (g.trait) return passee(g) ? void (V.cours = null) : leve(g);
  if (g.va) { if (g.i < 0 && V.z === 1 && Math.abs(dx) > Math.abs(dy) && (Math.abs(dx) > 70 || (Math.abs(dx) > 25 && e.timeStamp - g.t < 260))) saute(dx < 0 ? 1 : -1); return; }
  if (passee(g)) return;
  const i = prise(g.q, false);
  if (i >= 0) V.sel = i; else { change((l) => l.push({ x: Math.round(g.q[0]), y: Math.round(g.q[1]), d: V.d, note: "" })); V.sel = cercles(V.v.p, V.v.nom).length - 1; compteur(); }
  tire();
}
document.addEventListener("pointermove", doigtBouge); document.addEventListener("pointerup", doigtLeve); document.addEventListener("pointercancel", doigtLeve);
// Safari grossit la page entière au pincement, quoi que dise la page : ici, c'est la lettre qui grossit.
for (const n of ["gesturestart", "gesturechange"]) document.addEventListener(n, (e) => { if (e.target.closest?.("#vitre, .plein")) e.preventDefault(); }, { passive: false });
document.addEventListener("wheel", (e) => { if (!e.target.closest?.("#vitre")) return; e.preventDefault(); if (V.c) grossis(Math.exp(-e.deltaY * (e.ctrlKey ? .01 : .0022)), point(e.clientX, e.clientY)); }, { passive: false });
document.addEventListener("input", (e) => {
  if (e.target.id === "diam") { const f = V.outil === "trait", i = f ? V.st : V.sel, v = diam(+e.target.value); if (f) V.g = v; else V.d = v; if (i >= 0) change((l) => l[i][f ? "g" : "d"] = v, `taille ${i}`); tire(i < 0); }
  if (e.target.id === "note") { const i = V.outil === "trait" ? V.st : V.sel; change((l) => l[i].note = e.target.value, `note ${i}`); tire(); }
});
document.addEventListener("change", (e) => {
  if (e.target.id === "diam" || e.target.id === "note") { V.geste = null; if (e.target.id === "diam") tire(); }
  if ("poids" in e.target.dataset) { V.famille = e.target.value === "0"; if (!V.famille) S.p = +e.target.value; neuve(); cote(); sante(); }
});
document.addEventListener("keydown", (e) => {
  if (!$("#vitre") || (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName) && e.target.id !== "diam")) return;
  if (e.key.toLowerCase() === "z" && (e.ctrlKey || e.metaKey) && !e.shiftKey) { e.preventDefault(); return defais(); }
  if (e.target.id === "diam") return;
  if (e.key === "ArrowLeft" || e.key === "ArrowRight") { e.preventDefault(); saute(e.key === "ArrowLeft" ? -1 : 1); }
  if ((e.key === "Delete" || e.key === "Backspace") && (V.outil === "trait" ? V.st : V.sel) >= 0) { e.preventDefault(); INSPECTE.efface(); }
  if (e.key === "Escape") { V.sel = V.st = -1; tire(); }
});
document.addEventListener("focusout", (e) => { if (e.target.id === "note") $("#choisi").classList.remove("ouvert"); });
addEventListener("resize", () => { if ($("#vitre") && S.m === "sante") tire(); });
const INSPECTE = {
  saute: (v) => saute(+v), zoom: (v) => !V.c ? 0 : +v ? grossis(+v) : grossis(1 / V.z), menu: (v) => { V.menu = v === "1"; scrollTo(0, 0); return sante(); }, sorte: (v) => { V.sorte = v; neuve(); return sante(); },
  va: (v) => { const [id, ...n] = v.split(" "), p = P.find((q) => q.id === +id); S.p = p.id; V.nom = n.join(" "); const s = p.etal.find((x) => x.nom === V.nom); if (!garde_t_on(p, s)) V.sorte = "tout"; V.menu = false; neuve(); cote(); return sante(); },
  defais, note: () => { // rien de choisi : la note va à la dernière annotation, du même outil d'abord
    const { p, nom } = V.v, l = { rond: cercles(p, nom), trait: traits(p, nom) }, autre = V.outil === "rond" ? "trait" : "rond";
    if ((V.outil === "trait" ? V.st : V.sel) < 0) {
      if (!l[V.outil].length) { if (!l[autre].length) return toast("Pose d'abord un cercle ou un trait : la note s'accroche dessus."); INSPECTE.outil(autre); }
      if (V.outil === "trait") V.st = l.trait.length - 1; else V.sel = l.rond.length - 1;
      tire();
    }
    $("#choisi").classList.add("ouvert"); $("#note").focus();
  },
  outil: (v) => { V.outil = v; V.sel = V.st = -1; V.geste = null; for (const b of $$("[data-outil]")) b.setAttribute("aria-pressed", b.dataset.outil === v); tire(); },
  efface: () => { change((l) => l.splice(V.outil === "trait" ? V.st : V.sel, 1)); V.sel = V.st = -1; compteur(); tire(); },
  seules: () => { V.seules = !seules(); garde.ecris("sante-seules", V.seules); cotePlat(); $("[data-seules]").focus({ preventScroll: true }); },
  pdf: async () => { toast("Je rédige le rapport."); const d = await dossier(); donne(`${nomRapport(d)}.pdf`, await enPdf(d.flatMap(feuilles)), "application/pdf"); },
  ia: async () => { toast("Je rédige le rapport."); const d = await dossier(); donne(`${nomRapport(d)}.zip`, await pourIA(d)); },
};

// ---------------------------------------------------------------- le rapport
const nomRapport = (d) => `Health Inspection ${[...new Set(d.map((x) => x.p.f.famille))].length === 1 ? d[0].p.f.famille : `${d.length} fonts`}`.replace(/[\\/:*?"<>|]/g, "_");
async function dossier() {
  const d = [];
  for (const p of P) {
    if (!p.f || (!carnet()[cle(p)] && !carnet("traits")[cle(p)])) continue;
    await sortes(p); const l = entoures(p); if (!l.length) continue;
    await verres(p, l.map((s) => s.nom));
    d.push({ p, r: await dis("rapport", [p.octets, ...[cercles, traits].map((f) => Object.fromEntries(l.map((s) => [s.nom, f(p, s.nom)])))], { rang: 0 }) });
  }
  return d;
}
const TRACES = new Map();
// Le chemin, en segments absolus : M, L, C, Z. Les courbes du TrueType deviennent des cubiques.
function segments(d) {
  if (TRACES.has(d)) return TRACES.get(d);
  const o = []; let x = 0, y = 0, x0 = 0, y0 = 0;
  for (const [, c, a] of d.matchAll(/([MLHVCQZ])([^MLHVCQZ]*)/g)) {
    const n = (a.match(/-?[\d.]+/g) || []).map(Number), pas = { M: 2, L: 2, H: 1, V: 1, C: 6, Q: 4, Z: 0 }[c];
    if (c === "Z") { o.push(["Z"]); x = x0; y = y0; continue; }
    for (let i = 0; i < n.length; i += pas) {
      const s = n.slice(i, i + pas);
      if (c === "C") { o.push(["C", ...s]); [x, y] = s.slice(4); continue; }
      if (c === "Q") { const [a1, b1, x2, y2] = s; o.push(["C", x + (a1 - x) * 2 / 3, y + (b1 - y) * 2 / 3, x2 + (a1 - x2) * 2 / 3, y2 + (b1 - y2) * 2 / 3, x2, y2]); x = x2; y = y2; continue; }
      if (c === "H") x = s[0]; else if (c === "V") y = s[0]; else [x, y] = s;
      if (c === "M" && !i) { x0 = x; y0 = y; o.push(["M", x, y]); } else o.push(["L", x, y]);
    }
  }
  TRACES.set(d, o); return o;
}
// Une feuille A4, dessinée par une plume : la même mise en page sort en PDF et en image.
const LARGE = 595, HAUTE = 842, MARGE = 40, GROS = 6;
function feuilles({ p, r }) {
  return Object.entries(r.signes).flatMap(([nom, s]) => {
    const l = cercles(p, nom), bleus = traits(p, nom), [d, w, b] = p.verres[nom], seg = segments(d), cases = [...l.map((c, i) => ({ x: c.x, y: c.y, d: c.d, nom: String(i + 1), note: c.note, rond: true, dit: `centre ${s.cercles[i].centre.join(", ")}   ø ${s.cercles[i].diametre}` })), ...bleus.map((q, i) => {
      const [x, y] = [0, 1].map((k) => q.t.filter((_, j) => j % 2 === k)).map((v) => [v.reduce((a, b) => Math.min(a, b)), v.reduce((a, b) => Math.max(a, b))]);
      return { x: (x[0] + x[1]) / 2, y: (y[0] + y[1]) / 2, d: Math.max(x[1] - x[0], y[1] - y[0], 20) + q.g, nom: lettre(i), note: q.note || "", dit: `trait bleu   épaisseur ${s.traits[i].epaisseur}`, de: q.t };
    })], pages = Math.ceil(cases.length / GROS);
    const bx = bleus.flatMap((q) => q.t.filter((_, i) => !(i % 2))), by = bleus.flatMap((q) => q.t.filter((_, i) => i % 2));
    return Array.from({ length: pages }, (_, n) => ({ p, nom, n, dessine(k) {
      k.texte(MARGE, 58, 20, titre(p), true);
      k.texte(MARGE, 78, 11, [s.code, nom, pages > 1 ? `feuille ${n + 1} sur ${pages}` : "", s.pieces.length ? `composée de ${s.pieces.join(" + ")}` : ""].filter(Boolean).join("   "));
      const bord = (f, v) => v.reduce((m, x) => f(m, x)), x0 = bord(Math.min, [0, b[0], ...bx, ...l.map((c) => c.x - c.d / 2)]), x1 = bord(Math.max, [w, b[2], ...bx, ...l.map((c) => c.x + c.d / 2)]), y0 = bord(Math.min, [0, b[1], ...by, ...l.map((c) => c.y - c.d / 2)]), y1 = bord(Math.max, [b[3], ...by, ...l.map((c) => c.y + c.d / 2)]), L = LARGE - 2 * MARGE, T = 320;
      const e = Math.min(L / (x1 - x0), T / (y1 - y0), 1.2), vue = [e, MARGE + (L - (x1 - x0) * e) / 2 - x0 * e, 100 + (T - (y1 - y0) * e) / 2 + y1 * e];
      const X = (v) => vue[1] + v * e, Y = (v) => vue[2] - v * e;
      k.ligne(MARGE, Y(0), LARGE - MARGE, Y(0)); k.encre(seg, vue); for (const q of bleus) k.feutre(q, vue);
      l.forEach((c, i) => { const q = c.d / 2 * e; k.rond(X(c.x), Y(c.y), q, 1.6); k.texte(X(c.x) + q * .71 + 3, Y(c.y) - q * .71 - 2, 11, String(i + 1), true, "rouge"); });
      cases.filter((c) => c.de).forEach((c) => k.texte(X(c.de[0]) + 5, Y(c.de[1]) - 5, 11, c.nom, true, "bleu"));
      cases.slice(n * GROS, n * GROS + GROS).forEach((c, j) => {
        const t = 118, g = MARGE + (j % 3) * 178, h0 = 440 + Math.floor(j / 3) * 192, z = t / (c.d * 1.5);
        k.cadre(g, h0, t, t, () => { const v = [z, g + t / 2 - c.x * z, h0 + t / 2 + c.y * z]; k.encre(seg, v); for (const q of bleus) k.feutre(q, v); if (c.rond) k.rond(g + t / 2, h0 + t / 2, c.d / 2 * z, 1.6); });
        k.texte(g, h0 + t + 15, 11, `${c.nom}.`, true, c.rond ? "rouge" : "bleu");
        k.texte(g + 16, h0 + t + 15, 9, c.dit);
        coupe(c.note, 9, 158).slice(0, 4).forEach((u, v) => k.texte(g, h0 + t + 29 + v * 11, 9, u));
      });
      k.texte(MARGE, HAUTE - 26, 8, `Kern-Lab, Health Inspection. Mesures en unités de la police, ${r.unites_par_em} par em, depuis la ligne de base.`);
    } }));
  });
}
const POLICE = (t, gras) => `${gras ? "bold " : ""}${t}px Helvetica, Arial, sans-serif`;
const regle = () => regle.g ??= document.createElement("canvas").getContext("2d");
const long = (s, t, gras) => { regle().font = POLICE(t, gras); return regle().measureText(s).width; };
function coupe(note, t, l) { const o = [""]; for (let m of note.trim().split(/\s+/)) { if (o.at(-1) && long(`${o.at(-1)} ${m}`, t) > l) o.push(""); while (long(m, t) > l) { let n = m.length - 1; while (n > 1 && long(m.slice(0, n), t) > l) n--; o[o.length - 1] = m.slice(0, n); m = m.slice(n); o.push(""); } o[o.length - 1] += (o.at(-1) ? " " : "") + m; } if (o.length > 4) o[3] = o[3].slice(0, -1) + "…"; return o.filter(Boolean); }

const TEINTES = { rouge: "#d3200a", bleu: "#1565d8" };
function plumeImage(k) {
  const g = document.createElement("canvas").getContext("2d"); g.canvas.width = LARGE * k; g.canvas.height = HAUTE * k; g.scale(k, k); g.fillStyle = "#fff"; g.fillRect(0, 0, LARGE, HAUTE);
  return { g,
    texte(x, y, t, s, gras, teinte) { g.font = POLICE(t, gras); g.fillStyle = TEINTES[teinte] || "#111"; g.fillText(s, x, y); },
    ligne(x, y, a, b) { g.strokeStyle = "#bbb"; g.lineWidth = .5; g.beginPath(); g.moveTo(x, y); g.lineTo(a, b); g.stroke(); },
    rond(x, y, r, e) { g.strokeStyle = "#d3200a"; g.lineWidth = e; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); },
    encre(seg, [e, a, b]) { g.fillStyle = "#adadad"; g.beginPath(); for (const [c, ...n] of seg) { const q = n.map((v, i) => i % 2 ? b - v * e : a + v * e); c === "M" ? g.moveTo(...q) : c === "L" ? g.lineTo(...q) : c === "C" ? g.bezierCurveTo(...q) : g.closePath(); } g.fill(); },
    feutre({ t, g: l }, [e, a, b]) { g.save(); g.globalAlpha = .7; g.strokeStyle = "#1565d8"; g.lineWidth = Math.max(.8, l * e); g.lineCap = g.lineJoin = "round"; g.beginPath(); for (let i = 0; i < t.length; i += 2) g[i ? "lineTo" : "moveTo"](a + t[i] * e, b - t[i + 1] * e); g.stroke(); g.restore(); },
    cadre(x, y, l, t, f) { g.save(); g.beginPath(); g.rect(x, y, l, t); g.clip(); f(); g.restore(); g.strokeStyle = "#bbb"; g.lineWidth = .5; g.strokeRect(x, y, l, t); },
  };
}
const WIN = "€\0‚ƒ„…†‡ˆ‰Š‹Œ\0Ž\0\0‘’“”•–—˜™š›œ\0žŸ";
// Le texte en octets de la police standard du PDF, ou rien si un signe n'y est pas (cyrillique, émoji).
function enWin(s) { let o = ""; for (const c of s) { const n = c.codePointAt(0), i = WIN.indexOf(c); if ((n > 31 && n < 127) || (n > 159 && n < 256)) o += c; else if (n && i >= 0) o += String.fromCharCode(128 + i); else return null; } return o; }
function plumePdf(images) {
  let o = ""; const f = (v) => +v.toFixed(3), H = (y) => HAUTE - y;
  return { fin: () => o,
    texte(x, y, t, s, gras, teinte) {
      const w = enWin(s);
      if (w != null) { o += `BT ${{ rouge: ".83 .13 .04", bleu: ".08 .4 .85" }[teinte] || ".07 .07 .07"} rg /${gras ? "G" : "N"} ${t} Tf ${f(x)} ${f(H(y))} Td (${w.replace(/[\\()]/g, "\\$&")}) Tj ET\n`; return; }
      const l = Math.ceil(long(s, t, gras)) + 2, g = document.createElement("canvas").getContext("2d"), k = 4; g.canvas.width = l * k; g.canvas.height = Math.ceil(t * 1.4) * k; g.scale(k, k); g.fillStyle = "#fff"; g.fillRect(0, 0, l, t * 2); g.font = POLICE(t, gras); g.fillStyle = TEINTES[teinte] || "#111"; g.fillText(s, 0, t);
      images.push({ b: atob(g.canvas.toDataURL("image/jpeg", .92).split(",")[1]), l: g.canvas.width, t: g.canvas.height }); o += `q ${l} 0 0 ${Math.ceil(t * 1.4)} ${f(x)} ${f(H(y) - Math.ceil(t * 1.4) + t)} cm /I${images.length - 1} Do Q\n`;
    },
    ligne(x, y, a, b) { o += `.73 G .5 w ${f(x)} ${f(H(y))} m ${f(a)} ${f(H(b))} l S\n`; },
    rond(x, y, r, e) { const c = r * .5523, Y = H(y), p = (...n) => n.map(f).join(" "); o += `.83 .13 .04 RG ${e} w ${p(x + r, Y)} m ${p(x + r, Y + c, x + c, Y + r, x, Y + r)} c ${p(x - c, Y + r, x - r, Y + c, x - r, Y)} c ${p(x - r, Y - c, x - c, Y - r, x, Y - r)} c ${p(x + c, Y - r, x + r, Y - c, x + r, Y)} c h S\n`; },
    encre(seg, [e, a, b]) { o += ".68 .68 .68 rg\n"; // gris, pour que le rouge ressorte
      for (const [c, ...n] of seg) o += n.map((v, i) => f(i % 2 ? H(b - v * e) : a + v * e)).join(" ") + ` ${{ M: "m", L: "l", C: "c", Z: "h" }[c]}\n`; o += "f\n"; },
    feutre({ t, g: l }, [e, a, b]) { o += `q /B gs .08 .4 .85 RG 1 J 1 j ${f(Math.max(.8, l * e))} w `; for (let i = 0; i < t.length; i += 2) o += `${f(a + t[i] * e)} ${f(H(b - t[i + 1] * e))} ${i ? "l" : "m"} `; o += "S Q\n"; },
    cadre(x, y, l, t, g) { const q = `${f(x)} ${f(H(y + t))} ${l} ${t} re`; o += `q ${q} W n\n`; g(); o += `Q .73 G .5 w ${q} S\n`; },
  };
}
const octet = (s) => Uint8Array.from(s, (c) => c.charCodeAt(0));
async function enPdf(pages) {
  const images = [], objets = [], n = (x) => objets.push(x), tasse = async (s) => new Uint8Array(await new Response(new Blob([octet(s)]).stream().pipeThrough(new CompressionStream("deflate"))).arrayBuffer());
  const textes = pages.map((q) => { const k = plumePdf(images); q.dessine(k); return k.fin(); }), debutI = 5, debutP = debutI + images.length;
  n(["<</Type/Catalog/Pages 2 0 R>>"]); n([`<</Type/Pages/Count ${pages.length}/Kids[${pages.map((_, i) => `${debutP + 2 * i} 0 R`).join(" ")}]>>`]);
  for (const g of ["", "-Bold"]) n([`<</Type/Font/Subtype/Type1/BaseFont/Helvetica${g}/Encoding/WinAnsiEncoding>>`]);
  for (const i of images) n([`<</Type/XObject/Subtype/Image/Width ${i.l}/Height ${i.t}/ColorSpace/DeviceRGB/BitsPerComponent 8/Filter/DCTDecode/Length ${i.b.length}>>stream\n`, octet(i.b), "\nendstream"]);
  for (let i = 0; i < pages.length; i++) {
    const z = await tasse(textes[i]);
    n([`<</Type/Page/Parent 2 0 R/MediaBox[0 0 ${LARGE} ${HAUTE}]/Contents ${debutP + 2 * i + 1} 0 R/Resources<</ExtGState<</B<</CA .7>>>>/Font<</N 3 0 R/G 4 0 R>>/XObject<<${images.map((_, j) => `/I${j} ${debutI + j} 0 R`).join("")}>>>>>>`]);
    n([`<</Filter/FlateDecode/Length ${z.length}>>stream\n`, z, "\nendstream"]);
  }
  const bouts = [octet("%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")], places = []; let ou = bouts[0].length; const ajoute = (b) => { b = typeof b === "string" ? octet(b) : b; bouts.push(b); ou += b.length; };
  objets.forEach((x, i) => { places.push(ou); ajoute(`${i + 1} 0 obj\n`); x.forEach(ajoute); ajoute("\nendobj\n"); });
  const table = ou; ajoute(`xref\n0 ${objets.length + 1}\n0000000000 65535 f \n${places.map((v) => String(v).padStart(10, "0") + " 00000 n \n").join("")}trailer\n<</Size ${objets.length + 1}/Root 1 0 R>>\nstartxref\n${table}\n%%EOF\n`);
  return new Blob(bouts, { type: "application/pdf" });
}
async function pourIA(d) {
  const te = new TextEncoder(), l = [], propre = (s) => s.replace(/[^\p{L}\p{N}._-]+/gu, "-"), json = { outil: "Kern-Lab, Health Inspection", polices: [] };
  let md = `# Health Inspection\n\nDes défauts de dessin, entourés à la main dans des polices. À corriger dans les fichiers du dossier \`polices\`.\n\n## Comment lire\n\n- Les mesures sont dans les unités de la police, x vers la droite, y vers le haut, depuis l'origine du glyphe sur la ligne de base.\n- Chaque cercle a un centre, un diamètre, parfois une note, et les points du tracé qu'il entoure. Aucun point : le défaut est sur un trait entre deux points, ou c'est un vide.\n- Les traits bleus sont dessinés à main levée : ils montrent ce que la forme devrait faire. Suis l'intention, pas le tremblement du doigt.\n- \`inspection.json\` donne la même chose, avec tous les points, ceux des traits bleus compris. \`images\` montre chaque lettre avec ses cercles, et chaque défaut en gros.\n\n## Comment corriger\n\n- Ne touche qu'à ce qui est entouré ou redessiné en bleu. Le reste du dessin, la chasse, le crénage et les noms ne bougent pas.\n- Si la lettre est composée, corrige la pièce fautive : la correction servira à toutes les lettres qui l'utilisent.\n- Regarde l'image avant de corriger, et redessine la lettre après pour comparer.\n- Si un cercle ne montre aucun défaut évident et n'a pas de note, demande au lieu d'inventer.\n- Enregistre dans un nouveau fichier, et dis ce que tu as changé, lettre par lettre.\n${seules() ? "- Chaque police est un extrait : seulement les lettres annotées et leurs pièces, sans crénage. Garde les noms des glyphes, les lettres corrigées retourneront dans la police entière.\n" : ""}`;
  for (const x of d) {
    const nom = x.p.nom.replaceAll("/", "_"), fichier = `polices/${seules() ? nom.replace(/(\.\w+)?$/, "-extrait$1") : nom}`, signes = [];
    l.push([fichier, seules() ? (await demande("extrait", [x.p.octets, Object.keys(x.r.signes)], { rang: 0 })).octets : x.p.octets]); md += `\n## ${titre(x.p)}\n\nFichier : \`${fichier}\`, ${x.r.unites_par_em} unités par em.\n`;
    for (const f of feuilles(x)) {
      const k = plumeImage(2); f.dessine(k); const b = await new Promise((ok) => k.g.canvas.toBlob(ok, "image/png")), s = x.r.signes[f.nom];
      const image = `images/${propre(x.p.nom.replace(/\.\w+$/, ""))}/${propre(f.nom)}-${x.p.etal.findIndex((y) => y.nom === f.nom)}${f.n ? `-${f.n + 1}` : ""}.png`; l.push([image, new Uint8Array(await b.arrayBuffer())]);
      if (f.n) { signes.at(-1).images.push(image); continue; }
      signes.push({ glyphe: f.nom, ...s, images: [image] });
      md += `\n### ${f.nom}${s.texte ? ` (${s.texte}, ${s.code})` : ""}\n\nImage : \`${image}\`${s.pieces.length ? `. Composée de ${s.pieces.join(", ")}` : ""}\n\n${s.cercles.map((c, i) => `${i + 1}. Centre ${c.centre.join(", ")}, diamètre ${c.diametre}. ${c.note ? `Note : ${c.note.replace(/\s+/g, " ")}` : "Sans note"}. ${c.points.length ? `Points : ${c.points.slice(0, 12).map((q) => `(${q.en.join(", ")})`).join(" ")}${c.points.length > 12 ? `, et ${c.points.length - 12} autres` : ""}` : "Aucun point dedans"}.`).join("\n")}${s.traits.length ? `${s.cercles.length ? "\n\n" : ""}${s.traits.map((q, i) => `- Trait bleu ${lettre(i)}. ${q.note ? `Note : ${q.note.replace(/\s+/g, " ")}` : "Sans note"}. Épaisseur ${q.epaisseur}, de (${q.points[0].join(", ")}) à (${q.points.at(-1).join(", ")}), ${q.points.length} points dans le JSON.`).join("\n")}` : ""}\n`;
    }
    json.polices.push({ police: titre(x.p), fichier, extrait: seules(), unites_par_em: x.r.unites_par_em, signes });
  }
  l.unshift(["Inspection.md", te.encode(md)], ["inspection.json", te.encode(JSON.stringify(json, null, 1))]);
  return zip(l);
}

