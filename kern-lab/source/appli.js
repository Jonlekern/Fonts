"use strict";
// La salle. Tout le calcul se fait dans les ouvriers (fourneau.js) ; ici, on montre et on écoute.
const $ = (q, r = document) => r.querySelector(q), $$ = (q, r = document) => [...r.querySelectorAll(q)];
const h = (t) => String(t ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const sg = (v) => (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(Math.round(v));
const nu = (c) => c.normalize("NFD")[0], nue = (p) => [...p].map(nu).join("");
const borne = (v, a, b) => Math.max(a, Math.min(b, v)), nb = (n) => n.toLocaleString("fr-FR"), des = (n, mot) => `${n} ${mot}${n > 1 ? "s" : ""}`;
const MAX = 150, DE = -300, A = 100, PAS = 15;
const MOTS = ["Tarte", "AVOCAT", "Tomate", "Vanille", "Yaourt", "LAVANDE", "Poivre", "Ravioli", "Wasabi", "PATATE", "Fromage", "KEFTA", "Toast", "Verveine", "Féta", "RHUM", "Lyon", "Waterzooi", "Fève", "KIWI", "TRUFFE", "Pavlova", "Aioli", "LYCHEE", "Kéfir"];
const MOTS_RU = ["ТОРТ", "Торт", "ГРУША", "Груша", "УХА", "Уха", "САЛАТ", "ТВОРОГ", "Творог", "РАГУ", "Рагу", "Чай"];
const CARTE = [["special", "Today's Special", "Le réglage normal"], ["sobre", "Plain", "Sobre"], ["minutieux", "Fine Dining", "Minutieux"], ["franc", "Spicy", "Franc"], ["genereux", "Hearty", "Généreux"], ["profond", "Slow Cooked", "Profond"], ["grandma", "Grandma's Recipe", "Comme l'ancien crénage"], ["sauce", "Secret Sauce", "Comme une autre police"], ["left", "Leftovers", "Garde l'existant, complète"]];
const LIBRES = ["special", "sobre", "minutieux", "franc", "genereux", "profond", "maison", "left"]; // celles que les curseurs assaisonnent

let P = []; // le comptoir
const S = { m: "batch", vue: "four", sous: true, i: 0, cru: false, mot: "AVOCAT", ordre: { id: "special" }, sauce: null, maison: null, marche: false, tour: 0, ret: {}, bruleurs: 0 };
let FICHES = {}; // les recettes de la version pure : leurs habitudes, la place des curseurs
const ici = () => P.find((p) => p.id === S.p), bonne = (p) => p && !p.f?.refus;
const garde = { lis(k) { try { return JSON.parse(localStorage.getItem("kern-lab-" + k)); } catch { return null; } }, ecris(k, v) { try { localStorage.setItem("kern-lab-" + k, JSON.stringify(v)); return true; } catch { return false; /* fichier local, navigation privée : tant pis */ } } };

// ---------------------------------------------------------------- les ouvriers
const PETIT = matchMedia("(pointer:coarse)").matches && Math.min(screen.width, screen.height) < 900;
const SEUL = !!document.getElementById("paquet-moteur"); // le fichier unique
const FEUX = PETIT ? 0 : borne(Math.floor((navigator.hardwareConcurrency || 4) / 2), 1, 4);
S.bruleurs = FEUX || 1;
let paquets = null, numero = 0;
const ouvriers = [], file = [];

async function paquet(nom) {
  const dedans = document.getElementById("paquet-" + nom);
  if (dedans) {
    const b = atob(dedans.textContent.trim()), o = new Uint8Array(b.length);
    for (let i = 0; i < b.length; i++) o[i] = b.charCodeAt(i);
    dedans.textContent = "";
    return new Blob([o]);
  }
  const [adresse, taille] = PAQUETS[nom], r = await fetch(adresse);
  if (!r.ok) throw new Error(`le paquet ${nom} ne se télécharge pas (${r.status})`);
  const lecteur = r.body.getReader(), bouts = [];
  for (;;) { const { done, value } = await lecteur.read(); if (done) break; bouts.push(value); charge.recu += value.length; etat(); }
  const b = new Blob(bouts);
  if (b.size !== taille) throw new Error(`le paquet ${nom} est arrivé incomplet`);
  return b;
}
const charge = { recu: 0, total: PAQUETS.moteur[1] + PAQUETS.outil[1], pret: false, panne: "" };
function etat() {
  const e = $("#etat");
  if (charge.panne) e.innerHTML = `<span class="neuf">The oven won't start</span>`;
  else if (charge.pret) e.textContent = "Oven ready";
  else { const n = SEUL ? 100 : Math.min(100, Math.round(charge.recu / charge.total * 100)); e.innerHTML = `${n < 100 ? "Delivery" : "Heating the oven"} <i><b style="width:${n}%"></b></i>`; }
}
async function embauche(salle) {
  paquets ??= Promise.all([paquet("moteur"), paquet("outil")]);
  const o = { salle, occupe: true, attend: new Map() };
  ouvriers.push(o);
  const [moteur, outil] = await paquets;
  // Pyodide veut un ouvrier « module ». Depuis un fichier local, Chrome n'en accepte un que par une adresse data:.
  const t = $("#fourneau").textContent, adresse = location.protocol === "file:" ? "data:text/javascript;charset=utf-8," + encodeURIComponent(t) : URL.createObjectURL(new Blob([t], { type: "text/javascript" }));
  o.w = new Worker(adresse, { type: "module" });
  o.w.onerror = (e) => eteins(o, e.message || "l'ouvrier s'est arrêté");
  o.w.onmessage = ({ data: d }) => { const a = o.attend.get(d.id); if (!a) return; o.attend.delete(d.id); if (d.memoire) o.memoire = d.memoire; d.erreur ? a.non(new Error(d.erreur)) : a.oui(d); if (d.mort) eteins(o, d.erreur); };
  o.envoie = (m) => new Promise((oui, non) => { const id = ++numero; o.attend.set(id, { oui, non }); o.w.postMessage({ ...m, id }); });
  await o.envoie({ allumer: { moteur, outil } });
  o.occupe = false; o.pret = true;
  distribue();
}
// Un ouvrier qu'on renvoie, ou qui a lâché (plus de mémoire) : un autre prend sa place s'il reste du travail.
function eteins(o, raison) {
  if (o.mort) return;
  o.mort = true; o.w.terminate(); ouvriers.splice(ouvriers.indexOf(o), 1);
  for (const a of o.attend.values()) a.non(new Error(raison));
  if (!o.pret) return;
  if (o.salle) { charge.pret = false; etat(); embauche(true).then(() => { charge.pret = true; etat(); rend(); }).catch((e) => { charge.panne = e.message; etat(); rend(); }); }
  else if (file.some((d) => d.four)) embauche(false).catch((e) => toast(e.message));
}
// Une demande : { four: true } va aux brûleurs, le reste à l'ouvrier de la salle, pour que la page réponde toujours.
function demande(fonction, args, { four = false, rang = 1, debut } = {}) {
  return new Promise((oui, non) => { file.push({ fonction, args, four, rang, debut, oui, non, n: ++numero }); file.sort((a, b) => a.rang - b.rang || a.n - b.n); distribue(); });
}
function distribue() {
  const feux = ouvriers.filter((o) => !o.salle && !o.mort);
  for (const o of ouvriers) {
    if (o.occupe || o.mort) continue;
    if (!o.salle && feux.indexOf(o) >= S.bruleurs) continue;
    const i = file.findIndex((d) => o.salle ? !d.four || !FEUX : d.four || d.fonction === "accueille");
    if (i < 0) continue;
    const [d] = file.splice(i, 1);
    o.occupe = true; o.four = d.four;
    d.debut?.(o);
    o.envoie({ fonction: d.fonction, arguments: d.args.map((a) => a instanceof Uint8Array ? a : JSON.stringify(a ?? null)) })
      .then(d.oui, d.non).finally(() => { o.occupe = false; distribue(); });
  }
}
const dis = async (...a) => (await demande(...a)).reste;

// ---------------------------------------------------------------- les polices
const toast = (t) => { const e = $("#toast"); e.textContent = t; e.hidden = false; clearTimeout(toast.t); toast.t = setTimeout(() => e.hidden = true, 5200); };
async function pose(liste) {
  const bonnes = [...liste].filter((f) => /\.(otf|ttf|woff2?)$/i.test(f.name)), place = MAX - P.length;
  if (!bonnes.length) return toast("Kern-Lab prend des OTF et des TTF.");
  if (bonnes.length > place) toast(`Le comptoir tient ${MAX} polices : ${bonnes.length - place} sont restées dehors.`);
  const neuves = [];
  for (const f of bonnes.slice(0, place)) {
    const octets = new Uint8Array(await f.arrayBuffer());
    if (P.some((p) => p.nom === f.name && p.octets.length === octets.length)) continue;
    const p = { id: ++numero, nom: f.name, octets, f: null, etat: "crue", ret: { sous: {}, chef: {} }, vu: { sous: {}, chef: {} }, D: {}, blancs: {}, cartes: {} };
    P.push(p); neuves.push(p);
  }
  S.p ??= P[0]?.id;
  rend();
  await Promise.all(neuves.map(async (p) => {
    try { p.f = await dis("accueille", [p.octets, p.nom], { rang: 0 }); } catch (e) { p.f = { famille: p.nom, style: "", refus: e.message, signes: "" }; }
    cote();
    if (S.m === "batch" && S.vue === "four") $("[data-cuis]")?.disabled ? batch() : tic(); else if (p.id === S.p) rend();
  }));
  range();
  if (S.m === "batch" && S.vue === "four") batch();
}
function range() { P.sort((a, b) => (a.f?.famille || a.nom).localeCompare(b.f?.famille || b.nom) || (a.f?.largeur || 5) - (b.f?.largeur || 5) || !!a.f?.italique - !!b.f?.italique || (a.f?.poids || 0) - (b.f?.poids || 0) || a.nom.localeCompare(b.nom)); cote(); }
// Ses propres polices arrivent : celles du test laissent la place.
function apporte(l) { if (!S.marche && P.some((p) => p.essai)) { P = P.filter((p) => !p.essai); S.p = P[0]?.id; S.lot = null; } return pose(l); }
const titre = (p) => p.f ? `${p.f.famille} ${p.f.style}`.trim() : p.nom;
const famille = (p) => P.filter((q) => q.f && !q.f.refus && q.f.famille === p.f.famille && q.f.italique === p.f.italique && q.f.largeur === p.f.largeur);
const mots = (p) => (p.f.signes.includes("Ж") ? MOTS_RU : []).concat(MOTS).filter((m) => [...m].every((c) => p.f.signes.includes(c)));
const essai = (p, m) => { const t = [...m].filter((c) => p.f.signes.includes(c)).join(""); return t.length > 1 ? t : mots(p)[0] || [...p.f.signes].filter((c) => /\p{L}/u.test(c)).slice(0, 4).join("") || p.f.signes.trim().slice(0, 4); };
async function lettres(p, t) {
  const manque = [...new Set(t)].filter((c) => !p.D[c] && p.f.signes.includes(c)).join("");
  if (!manque) return;
  const r = await dis("dessins", [p.octets, manque], { rang: 0 });
  Object.assign(p.D, r.lettres);
}
const brut = async (p) => p.brut ??= await dis("crenage", [p.octets], { rang: 0 });
const plat = async (p) => p.cuite ? p.plat ??= await dis("crenage", [p.cuite], { rang: 0 }) : brut(p);
const blanc = async (p, q) => p.blancs[q] ??= await dis("blanc", [p.octets, q[0], q[1]], { rang: 0 });
const auPlusEtroit = (b, v) => { if (!b?.blancs) return null; const i = borne((v - b.de) / b.pas, 0, b.blancs.length - 1), a = Math.floor(i), c = Math.min(a + 1, b.blancs.length - 1); return b.blancs[a] + (b.blancs[c] - b.blancs[a]) * (i - a); };

// la valeur d'une paire : la retouche posée dessus, sinon celle de sa lettre nue, sinon le calcul
const md = () => S.m === "chef" ? "chef" : "sous";
const base = (p, q, m = md()) => (m === "chef" ? p.brut : p.plat || p.brut)?.[q] || 0;
function val(p, q, m = md()) { const e = p.ret[m], n = nue(q); return e[q] ?? (n !== q && e[n] != null ? base(p, q, m) + e[n] - base(p, n, m) : base(p, q, m)); }
function met(p, q, v, m = md()) { const e = p.ret[m]; if (Math.round(v) === base(p, q, m) && !(nue(q) !== q && e[nue(q)] != null)) delete e[q]; else e[q] = Math.round(v); }

// ---------------------------------------------------------------- le dessin des mots
function rangs(p, a, b) {
  const X = p.D[a], Y = p.D[b], o = [];
  if (!X || !Y) return o;
  const R = X[3], L = Y[2], n = Math.min(R.length, L.length), pr = R.filter((v) => v != null), pl = L.filter((v) => v != null);
  if (!pr.length || !pl.length) return o;
  const mr = Math.max(...pr), ml = Math.min(...pl), creux = (q, s, m) => s * (q[0] - m) > -120 && s * (q[q.length - 1] - m) > -120 ? 70 : 240, cr = creux(pr, 1, mr), cl = creux(pl, -1, ml);
  let r = null, l = null;
  for (let i = 0; i < n; i++) { r = R[i] ?? r ?? mr; l = L[i] ?? l ?? ml; o.push([5 + i * PAS, Math.max(r, mr - cr), X[0] + Math.min(l, ml + cl)]); }
  return o;
}
const moyen = (p, a, b, k) => { const r = rangs(p, a, b); return r.length ? r.reduce((s, q) => s + q[2] - q[1], 0) / r.length + k : 0; };
function mot(p, t, K, { act = -1, tous = false, trou = true, marge = 20 } = {}) {
  t = [...t].filter((c) => p.D[c]);
  let x = marge, g = "", d = ""; const pos = [];
  t.forEach((c, i) => { if (i) x += K(t[i - 1] + c); pos.push(x); d += `<path transform="translate(${x.toFixed(1)} 0)" d="${p.D[c][1]}"/>`; x += p.D[c][0]; });
  if (trou) for (let i = 0; i < t.length - 1; i++) {
    if (!tous && i !== act) continue;
    const k = K(t[i] + t[i + 1]), m = 13, a = [], b = [];
    for (const q of rangs(p, t[i], t[i + 1])) { const u = q[1] + m, v = q[2] + k - m, c = (u + v) / 2; a.push([pos[i] + Math.min(u, c), q[0]]); b.push([pos[i] + Math.max(v, c), q[0]]); }
    if (a.length) g += `<path data-g="${i}" fill="var(--gap)" opacity="${act < 0 || i === act ? 1 : .28}" d="M${a.concat(b.reverse()).map((q) => q.map((v) => +v.toFixed(1)).join(" ")).join("L")}Z"/>`;
  }
  const haut = Math.max(660, ...t.map((c) => p.D[c][4])) + 40, bas = Math.min(0, ...t.map((c) => p.D[c][5])) - 30, l = Math.max(60, Math.round(x + marge));
  return { s: `<svg class="word" viewBox="0 ${-haut} ${l} ${haut - bas}" role="img" aria-label="${h(t.join(""))}"><g transform="scale(1 -1)">${g}<g fill="currentColor">${d}</g></g></svg>`, l };
}

// ---------------------------------------------------------------- le comptoir
function cote() {
  const fams = new Map(), q = ici();
  for (const p of P) { const k = p.f?.famille || p.nom; fams.set(k, [...(fams.get(k) || []), p]); }
  const ligne = (p, sub) => {
    const r = p.f?.refus, n = p.gouter && S.sous && p.etat === "cuite" ? p.gouter.filter((x) => !p.vu.sous[x.paire]).length : 0;
    const d = !p.f ? "…" : r ? "refusée" : p.etat === "four" ? "in the oven" : p.etat === "file" ? "waiting" : p.etat === "cuite" ? (n ? n : `<i class="dot" role="img" aria-label="cooked"></i>`) : "";
    return `<div class="lg"><button data-p="${p.id}" class="${r ? "no" : ""} ${sub ? "sub" : ""}" aria-current="${p.id === S.p}"><span>${h(sub ? p.f.style || p.nom : titre(p))}</span><span class="${n ? "bd" : p.etat === "cuite" ? "ok" : ""}">${d}</span></button>${p.id === S.p && !S.marche ? `<button class="x" data-ote="${p.id}" aria-label="Retirer ${h(titre(p))} du comptoir"><svg width="11" viewBox="0 0 11 11" stroke="currentColor" stroke-width="1.6"><path d="M1 1l9 9M10 1l-9 9"/></svg></button>` : ""}</div>`;
  };
  const serre = P.length > 14;
  $("#list").innerHTML = [...fams].map(([k, l]) => l.length < 2 ? ligne(l[0]) : !serre ? l.map((p) => ligne(p)).join("") : `<button class="fh" data-p="${(l.find((p) => p.id === S.p) || l[0]).id}"><span>${h(k)}</span><span>${l.length}</span></button>` + (l.includes(q) ? l.map((p) => ligne(p, true)).join("") : "")).join("");
  $("#combien").textContent = P.length ? `${P.length} sur ${MAX}` : `Tes polices, ${MAX} au plus`;
  const l = $("#list"), c = $("[aria-current=true]", l); if (c && l.scrollWidth > l.clientWidth) l.scrollLeft = c.parentNode.offsetLeft - l.offsetLeft - 20;
}
function vide() {
  $("#main").innerHTML = `<div class="p"><div class="drop"><h2>What's cooking?</h2><button class="go" data-test>Test with Overshoot</button><small>Une police du studio, sans son crénage : tu vois tout de suite ce que Kern-Lab en fait.</small><hr><button class="gh" data-add>Add fonts</button><small>Ou dépose ici tes OTF et tes TTF. Tout se calcule dans ton appareil : tes polices ne partent nulle part.</small></div></div>${charge.panne ? `<div class="p"><h3>The oven won't start</h3><small style="margin-top:6px">${h(charge.panne)}</small><small style="margin-top:6px">Il faut un navigateur à jour : Chrome, Edge, Firefox, ou Safari 16.4 et plus.</small></div>` : ""}`;
  $("#side").innerHTML = emporter();
}
let invite = null;
const IOS = /iP(hone|ad|od)/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1), DEDANS = matchMedia("(display-mode:standalone)").matches || navigator.standalone;
const emporter = () => `<div class="p"><h3>Nothing leaves the kitchen</h3><small style="margin-top:4px">Aucun serveur, aucun compte. Coupe le réseau, ça cuit pareil.</small></div>` + (SEUL ? "" : `<div class="p stack"><div><h3>Take the kitchen home</h3><small>${DEDANS ? "Kern-Lab est installé sur cet appareil." : IOS ? "Sur iPhone et iPad : ouvre la page dans Safari, touche Partager, puis « Sur l'écran d'accueil »." : "Installe-le comme une appli, ou garde-le dans un seul fichier, qui s'ouvre sans réseau sur un ordi."}</small></div>${invite ? `<button class="go" data-installe>Install</button>` : ""}${PETIT ? "" : `<button class="gh" data-seul>Download in one file</button>`}</div>`);

// ---------------------------------------------------------------- Batch Cooking
const aCuire = () => P.filter((p) => p.f && !p.f.refus), cuites = () => P.filter((p) => p.etat === "cuite"), refusees = () => P.filter((p) => p.f?.refus);
const nomRecette = (o) => (o.id === "maison" ? "House Recipe" : CARTE.find((c) => c[0] === o.id)[1]) + (["minutie", "vigueur", "profondeur", "plafond", "blanc_mini"].some((k) => o[k] != null) ? ", seasoned" : "");
const carte = () => S.maison ? [...CARTE, ["maison", "House Recipe", "La tienne"]] : CARTE;
const choixSauce = () => `<label><small style="margin-bottom:6px">La police dont on prend la sauce</small><select data-sauce><option value="">À choisir sur le comptoir</option>${aCuire().filter((p) => p.f.paires).map((p) => `<option value="${p.id}" ${S.sauce === p.id ? "selected" : ""}>${h(titre(p))}</option>`).join("")}</select></label>`;
function batch() {
  if (!P.length) return vide();
  const fini = !S.marche && cuites().length > 0, reste = aCuire().filter((p) => p.etat !== "cuite").length;
  $("#main").innerHTML = `<div class="tiles">${[["On the counter", "sur le comptoir"], ["In the oven", "en cours"], ["Cooked", "crénées"], ["To taste", "à vérifier"], ["Sent back", "refusées"]].map((t, i) => `<div class="tile ${i === 1 ? "on" : ""}"><b class="num" id="t${i}">0</b><small>${t[0]}<br>${t[1]}</small></div>`).join("")}</div>
  <div class="p"><div class="hd"><div><h2>The Oven</h2><small id="os"></small></div></div><div class="oven"><div><div class="grid" style="--c:${P.length < 13 ? 46 : P.length < 50 ? 32 : 22}px">${P.map((p) => `<i data-c="${p.id}" title="${h(titre(p))}"></i>`).join("")}</div><div class="key"><span><i style="background:#2b2a28"></i>Raw, pas encore crénée</span><span><i style="background:var(--gap)"></i>In the oven</span><span><i style="background:#e9e3d9"></i>Cooked</span><span><i style="background:#e9e3d9;box-shadow:inset 0 -5px 0 var(--gap)"></i>To taste</span><span><i style="border:1px solid var(--gap)"></i>Sent back</span></div></div>
  <div class="ring"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="52" fill="none" stroke="#2b2a28" stroke-width="5"/><circle id="arc" cx="60" cy="60" r="52" fill="none" stroke="var(--gap)" stroke-width="5" pathLength="100" stroke-dasharray="0 100" transform="rotate(-90 60 60)"/></svg><div><b class="num" id="tm"></b><small id="tl"></small></div></div></div></div>
  <div class="burn" id="burn" style="grid-template-columns:repeat(${S.bruleurs},minmax(0,1fr))">${Array.from({ length: S.bruleurs }, (_, i) => `<div><small>Burner ${i + 1}</small><span></span><div class="bar"><i></i></div></div>`).join("")}</div>${refusees().length ? `<div class="p"><h3>Sent back</h3><small>Elles ressortiront telles quelles.</small>${refusees().map((p) => `<div class="row"><span>${h(titre(p))}<small>${h(p.f.refus)}</small></span></div>`).join("")}</div>` : ""}`;
  $("#side").innerHTML = `<div class="p stack"><div><h3>Your order</h3><small>Ce que tu demandes à la cuisine</small></div><div class="seg"><button data-sous="0" aria-pressed="${!S.sous}">Full Auto</button><button data-sous="1" aria-pressed="${S.sous}">Sous-Chef</button></div><small>${S.sous ? "Il crène tout, puis te montre où regarder, avec les valeurs. Tu bouges ce que tu veux." : "Il crène tout et te rend un zip. Tu ne touches à rien."}</small>
  <label><small style="margin-bottom:6px">Recipe, la même pour toutes</small><select data-recette ${S.marche ? "disabled" : ""}>${carte().map((c) => `<option value="${c[0]}" ${S.ordre.id === c[0] ? "selected" : ""}>${h(c[1])}, ${h(c[2].toLowerCase())}${S.ordre.id === c[0] && nomRecette(S.ordre).endsWith("seasoned") ? ", assaisonnée" : ""}</option>`).join("")}</select></label>${S.ordre.id === "sauce" ? choixSauce() : ""}
  ${FEUX > 1 ? `<div class="row"><span>Burners<small>Calculs en même temps</small></span><span class="pm"><button data-feu="-1" aria-label="Un brûleur de moins">−</button><b class="num" style="align-self:center;min-width:1.2em;text-align:center">${S.bruleurs}</b><button data-feu="1" aria-label="Un brûleur de plus">+</button></span></div>` : ""}
  ${S.marche ? `<button class="gh" data-stop>Turn off the oven</button>` : `${fini && S.sous ? `<button class="go" data-vue="table">Start the Taste Test</button>` : ""}${fini ? `<button class="${S.sous ? "gh" : "go"}" data-zip>Takeaway, tout télécharger</button>` : ""}${reste || !fini ? `<button class="${fini ? "gh" : "go"}" data-cuis ${charge.pret && reste ? "" : "disabled"}>${fini ? `Cook the last ${reste}` : "Start cooking"}</button>` : `<button class="gh" data-recuis>Cook again, avec cette recette</button>`}`}</div>
  ${note(ici())}${fini ? "" : emporter()}`;
  tic();
}
const note = (p) => p?.etat === "cuite" ? `<div class="p"><h3>The Bill</h3><small style="margin-bottom:8px">${h(titre(p))}, ${h(nomRecette(p.recette))}</small><div class="row"><span>Paires crénées<small>avant, puis après</small></span><b class="num">${nb(p.note.avant)} → ${nb(p.note.apres)}</b></div>${Object.entries(p.note.temoins).slice(0, 4).map(([k, v]) => `<div class="row"><span>${h(k)}</span><b class="num">${sg(v[0]) || 0} → ${sg(v[1]) || 0}</b></div>`).join("")}<details style="margin-top:8px"><summary>All of it</summary><pre>${h(p.note.texte)}</pre></details></div>` : "";
const resteAGouter = (p) => p.etat === "cuite" && S.sous && (!p.gouter || p.gouter.some((x) => !p.vu.sous[x.paire]));
function duree(s) { return s < 60 ? `${Math.max(1, Math.round(s))} s` : s < 5400 ? `${Math.round(s / 60)} min` : `${(s / 3600).toFixed(1).replace(".", ",")} h`; }
function tic() {
  if (!$("#t0")) return;
  const lot = S.lot || [], four = P.filter((p) => p.etat === "four"), faites = lot.filter((p) => p.etat === "cuite" || p.rate), c = cuites(), n = lot.length;
  [P.length, four.length, c.length, c.filter(resteAGouter).length, refusees().length].forEach((v, i) => $("#t" + i).textContent = v);
  for (const e of $$(".grid i[data-c]")) { const p = P.find((q) => q.id === +e.dataset.c); if (!p) continue; e.className = p.f?.refus ? "x" : p.etat === "cuite" ? (resteAGouter(p) ? "t" : "c") : ""; e.style.setProperty("--h", p.etat === "four" ? Math.round(avance(p) * 100) + "%" : "0%"); }
  const part = n ? faites.length / n : 0; $("#arc").setAttribute("stroke-dasharray", `${part * 100} 100`);
  const feux = Math.min(S.bruleurs, Math.max(1, n - faites.length)), r = S.vitesse ? Math.max(1, four.reduce((s, p) => s + temps(p) * (1 - avance(p)), 0) + lot.filter((p) => p.etat === "file").reduce((s, p) => s + temps(p), 0)) / feux : 0;
  $("#tm").textContent = !charge.pret ? "…" : S.marche ? r ? duree(r) : "…" : n && faites.length === n ? "Done" : "Ready";
  $("#tl").textContent = !charge.pret ? "le four chauffe" : S.marche ? r ? "restantes, à peu près" : "premier plat" : n && faites.length === n ? "c'est prêt" : "quand tu veux";
  $("#os").textContent = S.marche ? `${faites.length} sur ${n}, ${nomRecette(S.ordre)}` : c.length ? `${c.length} ${c.length > 1 ? "polices crénées" : "police crénée"}` : aCuire().length ? "Allumé quand tu veux" : P.some((p) => !p.f) ? "Je regarde ce que tu as posé" : "Rien à cuire ici";
  $$("#burn>div").forEach((e, i) => { const p = four[i]; e.children[1].textContent = p ? titre(p) : !S.marche ? "Ready" : four.length || faites.length ? "Off" : "Lighting up"; $("i", e).style.width = p ? avance(p) * 100 + "%" : "0"; });
}
// Le temps d'une police suit son nombre de signes à juger, à la puissance 1,8 (mesuré de 83 à 1168 signes).
const taille = (p) => Math.max(40, p.f?.glyphes || 0) ** 1.8, temps = (p) => taille(p) * (S.vitesse || 0.00124);
// On ne sait pas où en est un calcul : la barre suit le temps qu'ont pris les plats d'avant, sans jamais toucher le bout.
const avance = (p) => 1 - Math.exp(-2.2 * (performance.now() - p.debut) / 1000 / temps(p));
async function cuis(lot) {
  if (S.ordre.id === "sauce" && !P.some((p) => p.id === S.sauce)) return toast("Choisis d'abord la police dont on prend la sauce.");
  S.lot = lot; S.marche = true; S.stop = false;
  for (const p of lot) { p.etat = "file"; p.rate = false; }
  while (FEUX && ouvriers.filter((o) => !o.salle && !o.mort).length < Math.min(S.bruleurs, lot.length)) embauche(false).catch((e) => { toast(`Un brûleur ne s'allume pas : ${e.message}`); });
  rend();
  const t = setInterval(tic, 400);
  await Promise.all(lot.map((p) => cuire(p)));
  clearInterval(t);
  S.marche = false;
  const ratees = lot.filter((p) => p.rate);
  toast(S.stop ? "Four éteint. Ce qui était en cours n'a pas bougé." : ratees.length ? `${des(ratees.length, "police")} à rendre telle quelle : la raison est notée.` : "C'est prêt.");
  rend();
}
async function cuire(p, ordre = { ...S.ordre }, rang = 2) {
  const s = ordre.id === "sauce" ? P.find((q) => q.id === S.sauce) : null;
  try {
    const r = await demande("cuit", [p.octets, p.nom, ordre, s?.octets ?? null, s?.nom ?? "reference.otf"], { four: true, rang, debut() { p.etat = "four"; p.debut = performance.now(); cote(); tic(); } });
    const d = (performance.now() - p.debut) / 1000 / taille(p); S.vitesse = S.vitesse ? S.vitesse * .7 + d * .3 : d;
    if (r.reste.refus) { p.etat = p.cuite ? "cuite" : "crue"; p.rate = true; if (ordre.id !== "sauce") p.f.refus = r.reste.refus; else toast(`${titre(p)} : ${r.reste.refus}`); } else Object.assign(p, { cuite: r.octets, note: r.reste, recette: ordre, etat: "cuite", plat: null, gouter: null, vu: { ...p.vu, sous: {} }, rendue: false });
  } catch (e) { p.etat = p.cuite ? "cuite" : "crue"; if (e.message !== "stop") { p.rate = true; toast(`${titre(p)} : ${e.message}`); } }
  cote(); tic();
}

// ---------------------------------------------------------------- l'atelier : Taste Test et Chef
const attends = (t) => { $("#main").innerHTML = `<div class="p att">${h(t)}</div>`; $("#side").innerHTML = ""; };
const pret = () => charge.pret || (attends(charge.panne ? `Le four ne s'allume pas : ${charge.panne}` : "Le four chauffe, une petite seconde."), false);
const liste = (p) => S.m === "chef" ? p.ou : p.gouter;
async function table() {
  const p = ici(), tour = ++S.tour, chef = S.m === "chef";
  if (!P.length) return vide();
  if (!pret()) return;
  if (!p.f) return attends("Je regarde cette police.");
  if (p.f.refus) return attends(`${titre(p)} ressort telle quelle : ${p.f.refus}`);
  if (!chef && p.etat !== "cuite") { attends("Pas encore cuite."); $("#main .att").insertAdjacentHTML("beforeend", `<div class="acts" style="justify-content:center;margin-top:16px"><button class="go" data-cuis1>Cook this one</button></div>`); return; }
  if (!liste(p)) {
    attends(chef ? "Je cherche où regarder." : "Je dresse les assiettes.");
    const m = mots(p), l = chef ? await dis("ou_regarder", [p.octets, m], { rang: 0 }) : await dis("a_gouter", [p.octets, p.cuite, m], { rang: 0 });
    if (chef) p.ou = l; else p.gouter = l;
    if (!l.length) { const t = essai(p, S.mot); l.push({ paire: t.slice(0, 2), mot: t, place: 0, pourquoi: "Pour commencer" }); }
    cote();
  }
  S.i = borne(S.i, 0, liste(p).length - 1);
  const q = liste(p)[S.i], sœurs = famille(p);
  await Promise.all([brut(p), plat(p), lettres(p, liste(p).map((x) => x.mot).join("")), ...sœurs.map((s) => Promise.all([brut(s), plat(s), lettres(s, q.paire)]))]);
  if (tour !== S.tour) return;
  const vues = liste(p).filter((x) => p.vu[md()][x.paire]).length;
  const suivent = [...p.f.signes].filter((c) => c !== q.paire[0] && nu(c) === q.paire[0]).map((c) => c + q.paire[1]).concat([...p.f.signes].filter((c) => c !== q.paire[1] && nu(c) === q.paire[1]).map((c) => q.paire[0] + c)).slice(0, 5);
  $("#main").innerHTML = `<div class="p"><div class="hd"><div><h2>${chef ? "Chef" : "Taste Test"}</h2><small>${h(titre(p))}. ${chef ? "Kern-Lab te montre où. Les valeurs, c'est toi." : "Kern-Lab a créné. Goûte, et corrige ce qui ne te plaît pas."}</small></div><div class="seg" style="min-width:190px"><button data-cru="1" aria-pressed="${S.cru}">Raw</button><button data-cru="0" aria-pressed="${!S.cru}">${chef ? "Yours" : "Cooked"}</button></div></div><div class="stage" id="stage"></div><form class="mot" data-mot><label><small style="margin-bottom:4px">Un autre mot ? Écris-le, puis touche le blanc à régler.</small><input class="w" name="mot" maxlength="18" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="${h(q.mot)}"></label><button class="gh">Serve it</button></form></div>
  <div class="p stack"><div class="tools"><div class="val"><small>${h(q.paire[0])} et ${h(q.paire[1])}, ${chef ? "ta valeur" : "la valeur"}</small><b class="num" id="v"></b></div><div class="rw"><svg class="rule" id="rule" viewBox="0 0 600 58" preserveAspectRatio="none"></svg></div><div class="pm"><button data-d="-5" aria-label="Serrer de 5"><svg viewBox="0 0 16 16" stroke="currentColor" stroke-width="2"><path d="M2 8h12"/></svg></button><button data-d="5" aria-label="Desserrer de 5"><svg viewBox="0 0 16 16" stroke="currentColor" stroke-width="2"><path d="M2 8h12M8 2v12"/></svg></button></div></div><small id="note"></small>
  <div class="acts"><button class="go" data-ok>Tastes good</button>${sœurs.length > 1 ? `<button class="gh" data-fam>Serve the whole family</button>` : ""}<button class="gh" data-reset>Start over</button></div><small>${suivent.length && nue(q.paire) === q.paire ? `Les accents suivent : ${h(suivent.join(", "))} bougent pareil.` : "Glisse la lettre dans le mot, la jauge, ou les flèches du clavier."}</small></div>
  ${sœurs.length > 1 ? `<div class="p"><div class="hd" style="margin-bottom:12px"><div><h3>The family</h3><small>La même paire dans ${sœurs.length} graisses. Rien ne bouge ailleurs tant que tu ne sers pas la famille.</small></div></div><div class="fam" id="fam"></div></div>` : ""}${chef ? "" : diner(p)}`;
  $("#side").innerHTML = `<div class="p"><h3>${chef ? "Where to look" : "To taste"}</h3><small style="margin-bottom:10px">${vues} sur ${liste(p).length} ${chef ? "réglées" : "goûtées"}</small><div class="tick">${liste(p).map((x, i) => `<button data-i="${i}" aria-current="${i === S.i}">${mot(p, x.paire, (k) => val(p, k), { act: 0, marge: 30 }).s}<span>${h(x.paire)}<small>${h(x.pourquoi)}${x.avant != null && x.avant !== x.valeur ? `, avant ${sg(x.avant) || 0}` : ""}</small></span><span class="num ${p.vu[md()][x.paire] ? "done" : ""}">${p.vu[md()][x.paire] ? "Good" : sg(val(p, x.paire))}</span></button>`).join("")}</div></div><div class="p stack"><button class="go" data-prend>Takeaway, télécharger</button><small>${h(p.nom)}${Object.keys(p.ret[md()]).length ? `, avec ${des(Object.keys(p.ret[md()]).length, "retouche")}` : ""}. ${p.essai ? `Version d'essai, réduite à l'alphabet. <a href="https://jonlekern.github.io/Fonts/overshoot/">La vraie Overshoot est sur sa page</a>.` : "L'originale reste intacte."}</small>${chef ? "" : `<button class="gh" data-vue="four">Back to the oven</button>`}</div>`;
  vif(); blanc(p, q.paire).then(() => tour === S.tour && vif()); plus(p, tour);
}
// les lettres de la famille au complet, pour les dîners
async function plus(p, tour) { if (S.din && S.m !== "chef") { const l = diners(p); await Promise.all(famille(p).map((s) => lettres(s, l.map((x) => x.p).join("")))); if (tour === S.tour && $("#din")) $("#din").innerHTML = assiettes(p, l); } }
function vif() {
  const p = ici(), q = liste(p)[S.i], v = val(p, q.paire), b = p.blancs[q.paire], K = (k) => S.cru ? base(p, k, "chef") : val(p, k), m = auPlusEtroit(b, v);
  $("#stage").innerHTML = mot(p, q.mot, K, { act: q.place, tous: true }).s; $("#v").textContent = sg(v) || 0;
  const R = $("#rule"), L = Math.max(240, R.clientWidth), X = (k) => 20 + (borne(k, DE, A) - DE) / (A - DE) * (L - 40); R.setAttribute("viewBox", `0 0 ${L} 58`);
  let lim = DE; if (b?.blancs) for (let k = A; k >= DE; k -= 5) if (auPlusEtroit(b, k) < b.mini) { lim = k; break; }
  let t = `<rect x="20" y="18" width="${L - 40}" height="20" rx="5" fill="#111110"/><rect x="20" y="18" width="${Math.max(0, X(lim) - 20)}" height="20" rx="5" fill="var(--r)" opacity=".55"/>`;
  for (let k = DE; k <= A; k += 20) t += `<path d="M${X(k)} 18v20" stroke="#565250"/>` + (k % 100 === 0 ? `<text x="${X(k)}" y="55" fill="var(--mu)" font-size="12" text-anchor="middle">${sg(k) || 0}</text>` : "");
  t += `<path d="M${X(base(p, q.paire))} 12v32" stroke="var(--ink)" stroke-width="2" stroke-dasharray="3 3"/>`;
  R.innerHTML = t + `<rect x="${X(v) - 5}" y="10" width="10" height="36" rx="4" fill="var(--gap)"/>`;
  const d = S.m === "chef" ? "ce que la police portait" : "la valeur de Kern-Lab";
  $("#note").innerHTML = m == null ? "&nbsp;" : m < b.mini ? `<span class="neuf">Trop près : il reste ${Math.round(m)} millièmes de blanc entre les deux lettres.</span>` : `Il reste ${Math.round(m)} millièmes de blanc au plus étroit. La zone rouge, c'est trop près. Le trait pointillé, c'est ${d}.`;
  if ($("#fam")) $("#fam").innerHTML = famille(p).map((s) => `<div class="${s === p ? "cur" : ""}">${mot(s, q.paire, (k) => S.cru ? base(s, k, "chef") : val(s, k), { act: 0, marge: 30 }).s}<span style="display:flex;justify-content:space-between;gap:8px;margin-top:6px"><small>${h(s.f.style)}${S.m !== "chef" && !s.cuite ? ", raw" : ""}</small><span class="num">${sg(val(s, q.paire)) || 0}</span></span></div>`).join("");
}
const bouge = (v) => { const p = ici(), q = liste(p)[S.i]; S.cru = false; met(p, q.paire, borne(Math.round(v), DE, A)); };

// Family Dinner : la graisse sans laquelle les autres s'alignent le mieux
const ecart = (v) => { let m = null; v.forEach((_, k) => { const Q = v.map((y, x) => [x, y]).filter((q) => q[0] !== k), n = Q.length, mx = Q.reduce((a, q) => a + q[0], 0) / n, my = Q.reduce((a, q) => a + q[1], 0) / n, a = Q.reduce((s, q) => s + (q[0] - mx) * (q[1] - my), 0) / Q.reduce((s, q) => s + (q[0] - mx) ** 2, 0), f = (x) => my + a * (x - mx), e = Q.reduce((s, q) => s + (q[1] - f(q[0])) ** 2, 0); if (!m || e < m.e - 1e-9) m = { k, e, l: v.map((_, x) => f(x)), m: Math.abs(v[k] - f(k)) }; }); return m; };
const convives = (p) => famille(p).filter((s) => s.cuite && s.plat);
function diners(p) { const F = convives(p), L = [...p.f.signes].filter((c) => nu(c) === c && /\p{L}/u.test(c) && F.every((s) => s.f.signes.includes(c))), o = []; for (const a of L) for (const b of L) { const v = F.map((s) => val(s, a + b)); if (v.every((x) => !x)) continue; const x = ecart(v); if (x.m >= 12) o.push({ p: a + b, v, k: x.k, m: x.m }); } return o.sort((x, y) => y.m - x.m).slice(0, 6); }
const assiettes = (p, o) => { const F = convives(p); return o.map((x) => `<button data-aligne="${h(x.p)}" style="--n:${F.length}" aria-label="Remettre ${h(x.p)} dans la ligne"><b>${h(x.p)}</b>${x.v.map((v, i) => `<span class="num ${i === x.k ? "bad" : ""}">${mot(F[i], x.p, (k) => val(F[i], k), { trou: false, marge: 10 }).s}${sg(v) || 0}</span>`).join("")}${trait(x.v)}</button>`).join(""); };
const trait = (v) => { const d = ecart(v).l, lo = Math.min(...v, ...d) - 6, hi = Math.max(...v, ...d) + 6, n = v.length - 1, X = (i) => 6 + i * 80 / n, Y = (q) => 36 - (q - lo) / (hi - lo) * 32; return `<svg class="ln" viewBox="0 0 92 40" aria-hidden="true"><path d="M${X(0)} ${Y(d[0])}L${X(n)} ${Y(d[n])}" stroke="#6b6660" stroke-dasharray="3 3"/><path d="M${v.map((q, i) => X(i) + " " + Y(q)).join("L")}" fill="none" stroke="var(--gap)" stroke-width="2"/></svg>`; };
function diner(p) {
  const n = famille(p).length, c = convives(p).length; if (n < 4) return "";
  const o = S.din && c >= 4 ? diners(p) : [];
  return `<div class="p"><div class="hd" style="margin:0"><div><h3>Family Dinner</h3><small>${c < 4 ? "Il faut au moins quatre graisses cuites pour dresser la table." : S.din ? (o.length ? "En rouge, la graisse qui sort de la ligne des autres. Ce n'est pas forcément une faute : à toi de juger." : "Rien ne sort de la ligne dans cette famille.") : "Toutes les graisses à table : quelles paires sautent de l'une à l'autre ?"}</small></div>${c < 4 ? "" : `<button class="gh" data-din>${S.din ? "Clear the table" : "Set the table"}</button>`}</div>${o.length ? `<div class="din" id="din" style="margin-top:12px"></div><small style="margin-top:10px">Touche une ligne pour ramener la graisse rouge avec les autres. Start over, sur la paire, la ramène à la valeur de Kern-Lab.</small>` : ""}</div>`;
}

// ---------------------------------------------------------------- Recipe
const ORDRE0 = (id) => id === "maison" ? { id, habitudes: S.maison.habitudes } : { id };
const CURSEURS = [["minutie", "Chop", "Combien de paires sont crénées"], ["vigueur", "Spice", "La force du crénage"], ["profondeur", "Simmer", "La profondeur dans les creux"]];
const place = (k) => S.ordre[k] ?? (S.ordre.id === "maison" ? S.maison.curseurs : FICHES[S.ordre.id === "left" ? "special" : S.ordre.id]?.curseurs)?.[CURSEURS.findIndex((c) => c[0] === k)] ?? 50;
async function recette() {
  const p = ici(), tour = ++S.tour; if (!P.length) return vide(); if (!pret()) return; if (!p.f) return attends("Je regarde cette police."); if (p.f.refus) return attends(`${titre(p)} ressort telle quelle : ${p.f.refus}`);
  const t = essai(p, S.mot), coin = [..."AVTo"].every((c) => p.f.signes.includes(c)) ? "AVTo" : t.slice(0, 4);
  await Promise.all([brut(p), lettres(p, t + coin), blanc(p, t.slice(0, 2))]); if (tour !== S.tour) return;
  const mini = Math.round(p.blancs[t.slice(0, 2)].mini), libre = LIBRES.includes(S.ordre.id);
  $("#main").innerHTML = `<div class="p"><div class="hd"><div><h2>Recipe</h2><small>${h(titre(p))}. Choisis une recette, puis assaisonne avec les curseurs.</small></div><label style="width:220px"><small>Ton mot</small><input class="w" id="w" maxlength="14" autocomplete="off" autocapitalize="off" spellcheck="false" value="${h(t)}"></label></div><small>Raw, ${p.f.paires ? "avec le crénage qu'elle portait" : "sans crénage"}</small><div id="a"></div><small style="margin-top:8px">Cooked, avec ta recette<span id="att"></span></small><div id="b"></div></div>
  <div class="pre" id="pre">${carte().map((c) => `<button data-pre="${c[0]}" aria-pressed="${c[0] === S.ordre.id}"><span class="v"></span><b>${h(c[1])}</b><small>${h(c[2])}</small></button>`).join("")}</div>
  <div class="p"><div class="hd" style="margin-bottom:6px"><div><h3>White on the plate</h3><small>Le blanc moyen entre les lettres de ton mot. Plus les barres se ressemblent, plus le mot est régulier.</small></div><div class="key" style="margin:0"><span><i style="background:#57534f"></i>Raw</span><span><i style="background:var(--gap)"></i>Cooked</span></div></div><div id="c"></div></div>`;
  const sl = (k, n, s, a, b, v, aff, off) => `<label class="sl ${off ? "off" : ""}"><div><span>${n}<small>${s}</small></span><b class="num" data-o="${k}">${aff(v)}</b></div><input type="range" data-k="${k}" min="${a}" max="${b}" value="${v}" ${off ? "disabled" : ""}></label>`;
  $("#side").innerHTML = `<div class="p stack"><div><h3>Seasoning</h3><small>${libre ? "Tes réglages fins. 50, c'est le maître du milieu." : S.ordre.id === "grandma" ? "Cette recette suit la main de l'ancien crénage : les trois premiers curseurs n'y changent rien." : "Cette recette suit la main d'une autre police : les trois premiers curseurs n'y changent rien."}</small></div>${S.ordre.id === "sauce" ? choixSauce() : ""}${CURSEURS.map((c) => sl(c[0], c[1], c[2], 0, 100, place(c[0]), String, !libre)).join("")}<details ${S.feu ? "open" : ""} id="feu"><summary>More heat</summary><div class="stack">${sl("plafond", "Max Heat", "Jamais plus serré que ça", 40, 200, S.ordre.plafond ?? 200, chaud)}${sl("blanc_mini", "Minimum Portion", "Le plus petit blanc permis", 0, 60, S.ordre.blanc_mini ?? mini, String)}</div></details><button class="gh" id="rz">Back to the recipe</button></div>
  <div class="p stack"><button class="go" data-emporte ${p.etat === "four" || p.etat === "file" ? "disabled" : ""}>${p.etat === "four" ? "Cooking…" : "Cook and take away"}</button><small>Recalcule toute la police avec cette recette, puis la télécharge.</small>${aCuire().length > 1 ? `<button class="gh" data-lot>Cook the whole counter</button>` : ""}${S.ordre.id === "maison" ? `<button class="gh" data-style>Save for the Pure Version</button>` : ""}</div>`;
  $("#a").innerHTML = mot(p, t, (k) => p.brut[k] || 0, { tous: true }).s;
  goute(p, t); coins(p, coin, tour);
}
const chaud = (v) => +v >= 200 ? "off" : "−" + v;
const sauceDe = (o) => { const s = o.id === "sauce" ? P.find((q) => q.id === S.sauce) : null; return [s?.octets ?? null, s?.nom ?? "reference.otf"]; };
// Le mot se recalcule en direct : une seule demande à la fois, toujours la dernière.
async function goute(p, t) {
  S.voulu = { p, t, o: { ...S.ordre } }; if (S.goute) return; S.goute = true;
  while (S.voulu) {
    const { p: q, t: u, o } = S.voulu; S.voulu = null;
    if (o.id === "sauce" && !P.some((x) => x.id === S.sauce)) { if ($("#b")) { $("#b").innerHTML = ""; $("#att").textContent = ": choisis d'abord la police dont on prend la sauce"; } continue; }
    if ($("#b") && !$("#b").innerHTML) $("#att").textContent = ": ça mijote";
    try { const K = await dis("apercu", [q.octets, u, o, ...sauceDe(o)], { rang: 0 }); if (S.m === "recipe" && q === ici() && $("#b")) { S.vif = { K, t: u }; sers(q, u, K, o); } } catch (e) { if ($("#att")) $("#att").textContent = ": " + e.message; }
  }
  S.goute = false;
}
function sers(p, t, K, o) {
  $("#b").innerHTML = mot(p, t, (k) => K[k] || 0, { tous: true }).s; $("#att").textContent = ["grandma", "sauce"].includes(o.id) ? ", à peu près : le compte exact des paires se fait à la cuisson" : "";
  const Q = [...t].slice(1).map((c, i) => [...t][i] + c), n = Q.length || 1, w = 720 / n, R = Q.map((q) => moyen(p, q[0], q[1], p.brut[q] || 0)), M = Math.max(...R, 60);
  $("#c").innerHTML = `<svg viewBox="0 0 720 170" style="width:100%;display:block" role="img" aria-label="Blanc moyen, paire par paire">${Q.map((q, i) => { const k = moyen(p, q[0], q[1], K[q] || 0), b = Math.min(w * .3, 44), x = i * w + w / 2, f = (v) => borne(v / M * 120, 2, 125); return `<rect x="${x - b - 1}" y="${135 - f(R[i])}" width="${b}" height="${f(R[i])}" rx="3" fill="#57534f"/><rect x="${x + 1}" y="${135 - f(k)}" width="${b}" height="${f(k)}" rx="3" fill="var(--gap)"/><text x="${x}" y="158" text-anchor="middle" fill="var(--ink)" font-size="15">${h(q)}</text>`; }).join("")}</svg>`;
}
async function coins(p, t, tour) {
  const dessine = (id) => { const e = $(`[data-pre="${id}"] .v`), K = p.cartes[id + t]; if (e && tour === S.tour) e.innerHTML = mot(p, t, (k) => (K || p.brut)[k] || 0, { trou: false, marge: 0 }).s; };
  for (const c of carte()) { if (c[0] === "maison") delete p.cartes["maison" + t]; dessine(c[0]); }
  for (const c of carte()) { if (tour !== S.tour) return; if (c[0] === "sauce" || p.cartes[c[0] + t]) continue; try { p.cartes[c[0] + t] = await dis("apercu", [p.octets, t, ORDRE0(c[0])], { rang: 3 }); dessine(c[0]); } catch { /* la carte garde le mot cru */ } }
}

// ---------------------------------------------------------------- Blind Tasting
const PLATS = 12, CAND = ["special", "sobre", "minutieux", "franc", "genereux", "profond"]; let B = null;
const kv = (r, t) => [...t].slice(1).map((c, i) => B.K[r][[...t][i] + c] || 0), loin = (a, b) => Math.sqrt(a.reduce((s, v, i) => s + (v - b[i]) ** 2, 0));
const pA = (r, a, b, t) => 1 / (1 + Math.exp((loin(kv(a, t), kv(r, t)) - loin(kv(b, t), kv(r, t))) / 14));
function prochain() {
  const H = (p) => -p.reduce((s, v) => s + (v > 1e-9 ? v * Math.log(v) : 0), 0);
  for (const seuil of [22, 14, 8]) {
    let m = null;
    for (const t of B.mots) for (let a = 0; a < CAND.length; a++) for (let b = a + 1; b < CAND.length; b++) {
      if (loin(kv(a, t), kv(b, t)) < seuil || B.h.some((q) => q.t === t && ((q.a === a && q.b === b) || (q.a === b && q.b === a)))) continue;
      const q = CAND.map((_, r) => pA(r, a, b, t)), s = q.reduce((x, v, i) => x + v * B.p[i], 0), g = H(B.p) - s * H(q.map((v, i) => v * B.p[i] / s)) - (1 - s) * H(q.map((v, i) => (1 - v) * B.p[i] / (1 - s))) - B.h.filter((x) => x.t === t).length * .05;
      if (!m || g > m.g) m = { t, a, b, g };
    }
    if (m) return Math.random() < .5 ? { t: m.t, a: m.a, b: m.b } : { t: m.t, a: m.b, b: m.a };
  }
  return null;
}
async function aveugle() {
  const p = ici(), tour = ++S.tour; if (!P.length) return vide(); if (!pret()) return; if (!p.f) return attends("Je regarde cette police."); if (p.f.refus) return attends(`${titre(p)} ressort telle quelle : ${p.f.refus}`);
  if (!B || B.pid !== p.id) {
    attends("Je prépare six cuissons de chaque mot.");
    const m = mots(p).slice(0, 12), K = []; if (m.length < 3) return attends("Il faut une police avec un alphabet complet pour goûter à l'aveugle.");
    const l = m.join(""); await lettres(p, l);
    for (const id of CAND) { K.push(await dis("apercu", [p.octets, l, { id }], { rang: 0 })); if (tour !== S.tour) return; }
    B = { pid: p.id, mots: m, K, p: CAND.map(() => 1 / CAND.length), h: [], sur: 0 }; B.q = prochain();
    if (!B.q) { B = null; return attends("Sur cette police, les recettes donnent presque le même crénage : il n'y a rien à départager."); }
  }
  ardoise(p);
}
function choisit(c) {
  const q = B.q;
  if (q.rep != null) { const o = B.h[q.rep], x = (z, k) => k === null ? null : k === "a" ? z.a : z.b; if (x(o, o.c) === x(q, c)) B.sur++; }
  else if (c) { B.p = B.p.map((v, i) => { const z = pA(i, q.a, q.b, q.t); return v * (c === "a" ? z : 1 - z); }); const s = B.p.reduce((x, y) => x + y); B.p = B.p.map((v) => v / s); }
  B.h.push({ ...q, c }); const n = B.h.length;
  if (n >= PLATS) return maison(); if (n === 6 || n === 10) { const i = n === 6 ? 1 : 3, o = B.h[i]; B.q = { t: o.t, a: o.b, b: o.a, rep: i }; } else B.q = prochain();
  if (!B.q) return maison(); ardoise(ici());
}
async function maison() {
  const m = [0, 1, 2].map((k) => CAND.reduce((s, id, i) => s + FICHES[id].habitudes[k] * B.p[i], 0)), c = [0, 1, 2].map((k) => Math.round(CAND.reduce((s, id, i) => s + FICHES[id].curseurs[k] * B.p[i], 0)));
  S.maison = { habitudes: m, curseurs: c, de: titre(ici()) }; garde.ecris("maison", S.maison); B.fin = true; B.ordre = S.ordre;
  const p = ici(), t = essai(p, S.mot); await lettres(p, t); B.t = t; B.S = await dis("apercu", [p.octets, t, { id: "special" }], { rang: 0 }); B.M = await dis("apercu", [p.octets, t, ORDRE0("maison")], { rang: 0 });
  if (S.m === "blind") ardoise(p);
}
function ardoise(p) {
  const n = B.h.length, pl = `<div class="plates">${Array.from({ length: PLATS }, (_, i) => `<i class="${i < n ? "d" : i === n && !B.fin ? "n" : ""}"></i>`).join("")}</div>`;
  if (!B.fin) {
    const t = B.q.t, K = (r) => (k) => B.K[r][k] || 0, a = mot(p, t, K(B.q.a), { trou: false }), b = mot(p, t, K(B.q.b), { trou: false }), M = Math.max(a.l, b.l) + 10, f = (x) => x.s.replace(/viewBox="0 (\S+) \S+ (\d+)"/, (_, y, z) => `viewBox="${Math.round((x.l - M) / 2)} ${y} ${Math.round(M)} ${z}"`);
    $("#main").innerHTML = `<div class="p"><h2>Blind Tasting</h2><small>Deux assiettes, le même mot, deux crénages. Touche celle que tu préfères, sans réfléchir.</small></div><div class="duel"><button data-plat="a" aria-label="Assiette A"><b>A</b>${f(a)}</button><button data-plat="b" aria-label="Assiette B"><b>B</b>${f(b)}</button></div><div class="acts"><button class="gh" data-plat="0">Same taste, aucune différence</button></div>`;
    $("#side").innerHTML = `<div class="p stack"><div><h3 class="num">Plate ${n + 1} of ${PLATS}</h3><small>Les noms restent cachés jusqu'à la fin.</small></div>${pl}</div><div class="p"><h3>How it works</h3><small style="margin-top:4px">Chaque choix rapproche Kern-Lab de ton goût, et il choisit les deux assiettes suivantes pour apprendre le plus vite possible. Deux assiettes reviennent en douce, pour voir si ton œil dit deux fois la même chose.</small></div>`;
  } else {
    const o = CAND.map((id, i) => [CARTE.find((c) => c[0] === id), B.p[i]]).sort((a, b) => b[1] - a[1]), rep = B.h.filter((q) => q.rep != null).length;
    if (!B.M) return attends("J'écris ta recette.");
    $("#main").innerHTML = `<div class="p"><h2>Your House Recipe</h2><small>Ton goût ressemble surtout à ${h(o[0][0][1])}, ${h(o[0][0][2].toLowerCase())}.</small><small style="margin-top:16px">Today's Special, le réglage normal</small>${mot(p, B.t, (k) => B.S[k] || 0, { tous: true }).s}<small style="margin-top:8px">House Recipe, la tienne</small>${mot(p, B.t, (k) => B.M[k] || 0, { tous: true }).s}</div><div class="p"><h3>What's in it</h3><small style="margin-bottom:10px">La part de chaque recette dans la tienne</small>${o.map((x) => `<div class="mix"><span>${h(x[0][1])}</span><div class="bar"><i style="width:${x[1] * 100}%"></i></div><span class="num">${Math.round(x[1] * 100)} %</span></div>`).join("")}</div>`;
    $("#side").innerHTML = `<div class="p stack"><div><h3>${B.sur >= rep ? "Steady eye" : B.sur ? "Almost steady" : "Shaky eye"}</h3><small>Sur les ${rep} assiettes revenues en douce, tu as répondu pareil ${B.sur} fois.${B.sur < rep ? " Ta recette reste à prendre avec des pincettes : tu peux recommencer." : ""}</small></div>${pl}<button class="go" data-maison>Cook with my recipe</button><button class="gh" data-encore>Taste again</button></div><div class="p stack"><div><h3>Kept in the kitchen</h3><small style="margin-top:4px">Ta House Recipe rejoint les autres dans Recipe et dans Batch Cooking, sur cet appareil. Elle marche aussi dans la version Python.</small></div><button class="gh" data-style>Save for the Pure Version</button></div>`;
  }
}

// ---------------------------------------------------------------- Food Critic
const AVIS = ["Back to the kitchen", "Worth a stop", "Worth a detour", "Worth the trip"], SUITE = ["Son crénage ne suit pas ses formes.", "Son crénage suit ses formes de loin.", "Son crénage suit bien ses formes.", "Son crénage suit ses formes comme chez les bons maîtres."];
const etoiles = (n) => `<div class="stars" role="img" aria-label="${n} étoile(s) sur 3">${[0, 1, 2].map((i) => `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l3 6.6 7.1.8-5.3 4.8 1.5 7L12 17.6 5.7 21.2l1.5-7L1.900 9.400 9 8.600z" fill="${i < n ? "var(--gap)" : "none"}" stroke="${i < n ? "var(--gap)" : "#57534e"}" stroke-width="1.4" stroke-linejoin="round"/></svg>`).join("")}</div>`;
const juge = async (p) => p.avis ??= await dis("critique", [p.octets, mots(p)], { rang: 2 });
async function critique() {
  const p = ici(), tour = ++S.tour; if (!P.length) return vide(); if (!pret()) return; if (!p.f) return attends("Je regarde cette police."); if (p.f.refus) return attends(`${titre(p)} ne se juge pas : ${p.f.refus}`);
  if (!p.avis) attends("Le critique goûte."); const c = await juge(p); await brut(p); if (c.plats) await lettres(p, c.plats.map((x) => x.paire).join("")); if (tour !== S.tour) return;
  $("#main").innerHTML = `<div class="p"><h2>${c.etoiles == null ? "Nothing to review" : AVIS[c.etoiles]}</h2><small>${h(titre(p))}, avec le crénage qu'elle porte déjà. ${c.etoiles == null ? h(c.raison[0].toUpperCase() + c.raison.slice(1)) + "." : SUITE[c.etoiles]}</small>${c.etoiles == null ? `<div class="acts" style="margin-top:18px"><button class="go" data-m="batch">Cook it</button></div>` : etoiles(c.etoiles) + `<small>Mieux accordé à ses formes que ${c.mieux_que} % de 107 polices de maîtres.${c.latin ? "" : " Ces maîtres écrivent en latin : pour cet alphabet, c'est un avis plus fragile."}</small>`}</div>
  ${c.etoiles == null ? "" : `<div class="tiles" style="grid-template-columns:repeat(3,1fr)"><div class="tile"><b class="num">${nb(c.crenees)}</b><small>Seasoned<br>paires de lettres crénées</small></div><div class="tile"><b class="num">${nb(c.oubliees)}</b><small>Forgotten<br>laissées à zéro, et ça se voit</small></div><div class="tile ${c.cognent ? "on" : ""}"><b class="num">${nb(c.cognent)}</b><small>Burnt<br>se cognent, trop serrées</small></div></div>
  ${c.plats.length ? `<div class="p"><div class="hd"><div><h3>What the critic would send back</h3><small>Les paires les plus loin de ce que l'œil attend, avec les habitudes de cette police.</small></div><button class="gh" data-chef>Send to the Chef</button></div><div class="plats">${c.plats.map((x) => `<div>${mot(p, x.paire, (k) => p.brut[k] || 0, { act: 0, marge: 30 }).s}<p><span>${h(x.paire)}, <span class="num">${sg(x.valeur) || 0}</span></span><span>attendu ${sg(x.attendue) || 0}</span></p></div>`).join("")}</div></div>` : ""}`}`;
  const L = aCuire().filter((q) => q.avis);
  $("#side").innerHTML = `<div class="p stack"><div><h3>The whole counter</h3><small>Le critique passe sur toutes tes polices, la moins bonne en premier.</small></div>${L.length > 1 ? `<div class="rev">${L.sort((a, b) => (a.avis.note ?? 9) - (b.avis.note ?? 9)).map((q) => `<button data-p="${q.id}"><span>${h(titre(q))}</span>${q.avis.etoiles == null ? `<small>raw</small>` : etoiles(q.avis.etoiles)}<span class="num">${q.avis.etoiles == null ? "" : q.avis.mieux_que + " %"}</span></button>`).join("")}</div>` : ""}${aCuire().some((q) => !q.avis) ? `<button class="${L.length > 1 ? "gh" : "go"}" data-tous ${S.passe ? "disabled" : ""}>${S.passe ? "Tasting…" : "Review the whole counter"}</button>` : ""}</div><div class="p"><h3>How the stars work</h3><small style="margin-top:4px">Il juge si le crénage suit les formes, pas s'il est fort ou doux. Chez les maîtres, la moitié ont trois étoiles, et un sur dix n'en a aucune : une mauvaise note dit où regarder, pas que tu as tort.</small><small style="margin-top:8px">Il ne note pas ce que Kern-Lab vient de cuire. C'est le même œil, il se mettrait trois étoiles.</small></div>`;
}

// ---------------------------------------------------------------- Takeaway
function donne(nom, octets, type = "application/octet-stream") { const a = document.createElement("a"); a.href = URL.createObjectURL(octets instanceof Blob ? octets : new Blob([octets], { type })); a.download = nom; document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000); }
async function finie(p, m) { const r = p.ret[m], o = m === "chef" ? p.octets : p.cuite; return Object.keys(r).length ? (await demande("sert", [o, r], { rang: 0 })).octets : o; }
const CRC = Uint32Array.from({ length: 256 }, (_, n) => { for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1; return n; });
function zip(fichiers) {
  const te = new TextEncoder(), bouts = [], index = []; let ou = 0; const d = new Date(), date = (d.getFullYear() - 1980) << 9 | (d.getMonth() + 1) << 5 | d.getDate(), heure = d.getHours() << 11 | d.getMinutes() << 5 | d.getSeconds() >> 1;
  for (const [nom, o] of fichiers) {
    let c = -1; for (let i = 0; i < o.length; i++) c = CRC[(c ^ o[i]) & 255] ^ (c >>> 8); c = (c ^ -1) >>> 0;
    const n = te.encode(nom), tete = (central) => { const v = new DataView(new ArrayBuffer(central ? 46 : 30)); let p = 0; const s = (x) => { v.setUint16(p, x, true); p += 2; }, l = (x) => { v.setUint32(p, x, true); p += 4; }; l(central ? 0x02014b50 : 0x04034b50); if (central) s(20); s(20); s(0x800); s(0); s(heure); s(date); l(c); l(o.length); l(o.length); s(n.length); s(0); if (central) { s(0); s(0); s(0); l(0); l(ou); } return new Uint8Array(v.buffer); };
    index.push(tete(true), n); bouts.push(tete(false), n, o); ou += 30 + n.length + o.length;
  }
  const t = index.reduce((s, x) => s + x.length, 0), f = new DataView(new ArrayBuffer(22)); f.setUint32(0, 0x06054b50, true); f.setUint16(8, fichiers.length, true); f.setUint16(10, fichiers.length, true); f.setUint32(12, t, true); f.setUint32(16, ou, true);
  return new Blob([...bouts, ...index, new Uint8Array(f.buffer)], { type: "application/zip" });
}
async function toutEmporter() {
  const l = [], noms = new Set(), nom = (n) => { n = n.replace(/[\\:*?"<>|]/g, "_"); let k = n, i = 2; while (noms.has(k)) k = n.replace(/(\.\w+)?$/, ` (${i++})$1`); noms.add(k); return k; }; let note = `Kern-Lab, The Bill\n\n`;
  toast("J'emballe.");
  for (const p of cuites()) { const r = Object.keys(p.ret.sous).length; l.push([nom(p.nom.replaceAll("/", "_")), await finie(p, "sous")]); note += `${titre(p)}, ${nomRecette(p.recette)}\n${p.note.texte}${r ? `  retouches à la main : ${Object.entries(p.ret.sous).map(([k, v]) => `${k} ${v}`).join("  ")}\n` : ""}\n`; }
  for (const p of refusees()) { l.push([nom("Sent back/" + p.nom.replaceAll("/", "_")), p.octets]); note += `${titre(p)} : ressort telle quelle (${p.f.refus})\n`; }
  note += `\nCrénage : Kern Lab, Jonathan Kern, LaFleurStudio\nhttps://github.com/Jonlekern/Fonts\n`;
  l.push(["The Bill.txt", new TextEncoder().encode(note)]); donne("Kern-Lab.zip", zip(l)); for (const p of cuites()) p.rendue = true; toast(`Dans le zip : ${des(cuites().length, "police")} à jour${refusees().length ? `, et ${des(refusees().length, "police")} à part, dans Sent back` : ""}.`);
}
async function enUnFichier() {
  toast("J'emballe la cuisine, une vingtaine de mégas.");
  const [page, [moteur, outil]] = [await (await fetch("./")).text(), await paquets], en64 = (b) => new Promise((oui) => { const r = new FileReader(); r.onload = () => oui(r.result.slice(r.result.indexOf(",") + 1)); r.readAsDataURL(b); });
  const dedans = (n, t) => `<script type="text/plain" id="paquet-${n}">${t}<\/script>\n`, [a, b] = [await en64(moteur), await en64(outil)];
  const t = page.replace(/<!--EN LIGNE-->[\s\S]*?<!--\/EN LIGNE-->\n?/, () => "").replace("<!--PAQUETS-->", () => dedans("moteur", a) + dedans("outil", b));
  donne("Kern-Lab.html", new Blob([t], { type: "text/html" })); toast("Kern-Lab.html : ouvre-le dans ton navigateur, même sans réseau.");
}
const style = () => donne("house-recipe.json", new TextEncoder().encode(JSON.stringify({ en_bref: "ma recette, sortie d'une dégustation à l'aveugle", part: +S.maison.habitudes[0].toFixed(3), ampleur: +S.maison.habitudes[1].toFixed(3), profondeur: +S.maison.habitudes[2].toFixed(3), source: `Blind Tasting, sur ${S.maison.de}` }, null, 2) + "\n"), "application/json");

// ---------------------------------------------------------------- tout ensemble
function rend() {
  $$("nav button").forEach((b) => b.setAttribute("aria-selected", b.dataset.m === S.m)); $(".app").dataset.m = P.length ? S.m : "vide"; cote();
  const vue = { recipe: recette, chef: table, blind: aveugle, critic: critique, sante }[S.m] || (S.vue === "table" ? table : batch); if (vue === batch) S.tour++;
  Promise.resolve(vue()).catch((e) => attends(`Ça a raté : ${e.message}`));
}
const GESTES = {
  ...INSPECTE,
  add: () => $("#fichiers").click(), m: (v) => { S.m = v; S.i = 0; S.cru = false; if (v === "batch") S.vue = "four"; rend(); scrollTo(0, 0); },
  p: (v) => { S.p = +v; S.i = 0; rend(); }, ote: (v) => { P = P.filter((p) => p.id !== +v); S.lot = null; S.p = P[0]?.id; rend(); },
  test: async () => {
    if (S.test || charge.panne) return;
    S.test = true;
    if (!charge.pret) toast("Le four chauffe. Ça part dès qu'il est prêt.");
    const l = await Promise.all((await dis("essais", [], { rang: 0 })).map(async (n) => { const r = await demande("essai", [n], { rang: 0 }); return new File([r.octets], r.reste.nom); })).finally(() => S.test = false);
    if (P.length) return;
    await pose(l);
    for (const p of P) p.essai = true;
    S.p = P.find((p) => p.nom.includes("Gale")).id; rend();
    if (S.m === "batch") cuis(aCuire());
  },
  sous: (v) => { S.sous = v === "1"; cote(); batch(); }, feu: (v) => { S.bruleurs = borne(S.bruleurs + +v, 1, FEUX); while (S.marche && ouvriers.filter((o) => !o.salle && !o.mort).length < S.bruleurs) embauche(false).catch((e) => toast(e.message)); batch(); distribue(); },
  cuis: () => cuis(aCuire().filter((p) => p.etat !== "cuite")), recuis: () => cuis(aCuire()), cuis1: () => { S.vue = "four"; S.m = "batch"; cuis([ici()]).then(() => { S.vue = "table"; rend(); }); },
  stop: () => { S.stop = true; for (const d of file.splice(0).filter((d) => d.four ? (d.non(new Error("stop")), false) : true)) file.push(d); for (const o of [...ouvriers]) if (o.occupe && o.four && o.pret) eteins(o, "stop"); },
  vue: (v) => { S.vue = v; S.i = 0; if (v === "table" && ici()?.etat !== "cuite") S.p = cuites()[0]?.id; rend(); scrollTo(0, 0); }, zip: toutEmporter,
  cru: (v) => { S.cru = v === "1"; table(); }, d: (v) => { const p = ici(), q = liste(p)[S.i]; bouge(val(p, q.paire) + +v); table(); }, i: (v) => { S.i = +v; table(); },
  ok: () => { const p = ici(), l = liste(p); p.vu[md()][l[S.i].paire] = 1; const n = l.findIndex((x) => !p.vu[md()][x.paire]); if (n < 0) toast("Tout est goûté. À toi le Takeaway."); else S.i = n; cote(); table(); },
  fam: () => { const p = ici(), q = liste(p)[S.i].paire, r = val(p, q) - base(p, q), l = famille(p).filter((s) => s !== p && (S.m === "chef" || s.cuite)); if (!r) return toast("Bouge d'abord la paire : il n'y a rien à servir pour l'instant."); if (!l.length) return toast("Les autres graisses ne sont pas encore cuites."); for (const s of l) met(s, q, borne(base(s, q) + r, DE, A)); table(); toast(`${q} bouge de ${sg(r)} dans ${l.length > 1 ? `les ${l.length} autres graisses` : "l'autre graisse"}. Chacune garde sa propre valeur de départ.`); },
  reset: () => { const p = ici(), q = liste(p)[S.i].paire; delete p.ret[md()][q]; delete p.vu[md()][q]; table(); },
  din: () => { S.din = !S.din; table(); }, aligne: (q) => { const F = convives(ici()), x = ecart(F.map((s) => val(s, q))), n = Math.round(x.l[x.k] / 5) * 5; met(F[x.k], q, n); table(); toast(`${q} passe à ${sg(n) || 0} dans ${F[x.k].f.style}. Les autres graisses n'ont pas bougé.`); },
  prend: async () => { const p = ici(), m = md(); if (m === "chef" && !Object.keys(p.ret.chef).length) return toast("Tu n'as encore rien bougé."); const o = await finie(p, m); donne(p.nom, o); p.rendue = true; },
  pre: (v) => { S.ordre = ORDRE0(v); recette(); }, emporte: async () => { const p = ici(), o = { ...S.ordre }; if (o.id === "sauce" && !P.some((q) => q.id === S.sauce)) return toast("Choisis d'abord la police dont on prend la sauce."); p.etat = "file"; if (FEUX && !ouvriers.some((w) => !w.salle && !w.mort)) embauche(false).catch((e) => toast(e.message)); recette(); toast("Ça cuit. Tu peux continuer à goûter."); await cuire(p, o, 0); if (p.etat === "cuite" && !p.f.refus) { donne(p.nom, await finie(p, "sous")); p.rendue = true; toast(`${titre(p)} est prête.`); } if (S.m === "recipe") recette(); },
  lot: () => { S.m = "batch"; S.vue = "four"; cuis(aCuire()); scrollTo(0, 0); }, style,
  plat: (v) => choisit(v === "0" ? null : v), encore: () => { B = null; aveugle(); }, maison: () => { S.ordre = ORDRE0("maison"); S.m = "recipe"; rend(); scrollTo(0, 0); },
  chef: () => { const p = ici(), m = mots(p); p.ou = p.avis.plats.map((x) => { const t = m.find((y) => y.includes(x.paire)) || x.paire; return { paire: x.paire, mot: t, place: t.indexOf(x.paire), pourquoi: "Pointée par le critique" }; }); S.m = "chef"; S.i = 0; rend(); scrollTo(0, 0); },
  tous: async () => { S.passe = true; critique(); await Promise.all(aCuire().map((p) => juge(p).catch(() => {}))); S.passe = false; if (S.m === "critic") critique(); },
  installe: async () => { invite.prompt(); await invite.userChoice; invite = null; rend(); }, seul: () => enUnFichier().catch((e) => toast(`Le fichier ne se fabrique pas : ${e.message}`)),
};
document.addEventListener("click", (e) => {
  const c = e.target.closest("[data-c]"); if (c) return GESTES.p(c.dataset.c);
  const b = e.target.closest("button"); if (!b || b.disabled) return;
  if (b.id === "rz") { S.ordre = ORDRE0(S.ordre.id); return recette(); }
  for (const k in b.dataset) if (GESTES[k]) { Promise.resolve(GESTES[k](b.dataset[k])).catch((x) => toast(`Ça a raté : ${x.message}`)); return; }
});
document.addEventListener("submit", (e) => { e.preventDefault(); const p = ici(), t = [...new FormData(e.target).get("mot")].filter((c) => p.f.signes.includes(c)).join(""); if (t.length < 2) return toast("Il faut au moins deux signes que la police possède."); const q = t.slice(0, 2); liste(p).push({ paire: q, mot: t, place: 0, pourquoi: "Ton mot" }); S.i = liste(p).length - 1; table(); });
document.addEventListener("change", (e) => { const d = e.target.dataset; if (e.target.id === "fichiers") { apporte([...e.target.files]); e.target.value = ""; } if ("recette" in d) { S.ordre = ORDRE0(e.target.value); batch(); } if ("sauce" in d) { S.sauce = +e.target.value || null; rend(); } });
document.addEventListener("input", (e) => {
  const k = e.target.dataset.k, p = ici();
  if (k) { S.ordre[k] = k === "plafond" && +e.target.value >= 200 ? null : +e.target.value; $(`[data-o="${k}"]`).textContent = k === "plafond" ? chaud(e.target.value) : e.target.value; goute(p, essai(p, S.mot)); }
  if (e.target.id === "w") { S.mot = e.target.value; const t = essai(p, S.mot); lettres(p, t).then(() => { if (!$("#a")) return; $("#a").innerHTML = mot(p, t, (q) => p.brut[q] || 0, { tous: true }).s; goute(p, t); }); }
});
document.addEventListener("toggle", (e) => { if (e.target.id === "feu") S.feu = e.target.open; }, true);
let g = null;
document.addEventListener("pointerdown", (e) => {
  const s = e.target.closest("#stage"), r = e.target.closest("#rule"); if (!s && !r) return; const p = ici(), q = liste(p)[S.i];
  if (!s) { g = { r: r.getBoundingClientRect() }; return glisse(e); }
  const i = e.target.dataset?.g; if (i != null && +i !== q.place) { const t = [...q.mot], k = t[+i] + t[+i + 1], l = liste(p); let n = l.findIndex((x) => x.paire === k); if (n < 0) { l.push({ paire: k, mot: q.mot, place: +i, pourquoi: "Choisie par toi" }); n = l.length - 1; } S.i = n; return table(); }
  S.cru = false; const svg = $("#stage svg"); g = { x: e.clientX, v: val(p, q.paire), u: 1 / (svg.getScreenCTM()?.a || 1) };
});
function glisse(e) { if (!g) return; bouge(g.r ? (e.clientX - g.r.left - 20) / (g.r.width - 40) * (A - DE) + DE : g.v + (e.clientX - g.x) * g.u); vif(); }
document.addEventListener("pointermove", glisse);
for (const x of ["pointerup", "pointercancel"]) document.addEventListener(x, () => { if (g) { g = null; table(); } });
document.addEventListener("keydown", (e) => {
  if (/INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return; if (S.m === "blind" && B && !B.fin && /^[ab]$/i.test(e.key)) return choisit(e.key.toLowerCase());
  if ($("#stage") && (e.key === "ArrowLeft" || e.key === "ArrowRight")) { e.preventDefault(); GESTES.d((e.key === "ArrowLeft" ? -1 : 1) * (e.shiftKey ? 10 : 1)); }
});
for (const x of ["dragover", "dragleave", "drop"]) document.addEventListener(x, (e) => { e.preventDefault(); $(".app").classList.toggle("sur", x === "dragover"); if (x === "drop" && e.dataTransfer.files.length) apporte([...e.dataTransfer.files]); });
addEventListener("beforeunload", (e) => { if (S.marche || V.perdu || P.some((p) => !p.rendue && !p.essai && (p.etat === "cuite" || Object.keys(p.ret.chef).length))) e.preventDefault(); });
addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); invite = e; if (!P.length) rend(); });

S.maison = garde.lis("maison"); const H = location.hash.slice(1); if (["recipe", "chef", "blind", "critic", "sante"].includes(H)) S.m = H;
etat(); rend();
embauche(true).then(async () => { FICHES = Object.fromEntries((await dis("recettes", [])).map((r) => [r.id, r])); charge.pret = true; etat(); rend(); if (!SEUL && "serviceWorker" in navigator) navigator.serviceWorker.register("sw.js").catch(() => {}); })
  .catch((e) => { charge.panne = e.message; etat(); rend(); });
