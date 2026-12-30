/* Titres sur téléphone : aussi grands que la largeur le permet.
   - en haut des pages : le nom de la police et les mots d'exemple touchent les deux marges ;
   - sur l'accueil : le nom de chaque police touche les deux bords de sa carte.
   Chaque ligne est agrandie jusqu'aux bords (un titre peut passer sur plusieurs lignes). */
(() => {
  const RULES = [
    ['.hero h1, .hero .titres span', el => el.closest('.wrap')],
    ['.font-card .name:not([style*="--l:"])', el => el]     // accueil : une carte dont la largeur du nom n'est pas encore écrite (outils/unplugged.py l'écrit, et la feuille de style fait le reste)
  ];
  const widest = el => {
    const r = document.createRange(); r.selectNodeContents(el);
    const rows = {};
    for (const b of r.getClientRects()) {                  // une boîte par morceau de ligne : on regroupe par ligne
      const k = Math.round(b.top);
      rows[k] = rows[k] ? { l: Math.min(rows[k].l, b.left), r: Math.max(rows[k].r, b.right) } : { l: b.left, r: b.right };
    }
    return Math.max(0, ...Object.values(rows).map(x => x.r - x.l));
  };
  const inner = box => {
    const cs = getComputedStyle(box);
    return box.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
  };
  // un titre animé change de largeur : on le mesure à son moment le plus large, puis l'animation reprend où elle en était
  const auPlusLarge = (el, f) => {
    const A = (el.getAnimations ? el.getAnimations({ subtree: true }) : []).filter(a => a.effect && a.effect.getComputedTiming().duration > 0);
    if (!A.length) return f();
    const t0 = A.map(a => a.currentTime), pose = k => A.forEach(a => { a.currentTime = a.effect.getComputedTiming().duration * k / 20; });
    let large = 0, ou = 0;
    for (let k = 0; k < 20; k++) { pose(k + .5); const w = widest(el); if (w > large) { large = w; ou = k + .5; } }
    pose(ou); f(); A.forEach((a, i) => { a.currentTime = t0[i]; });
  };
  const cale = (el, boxOf) => {
    if (el.dataset.fs0 === undefined) el.dataset.fs0 = el.style.fontSize || '';
    el.style.fontSize = el.dataset.fs0;                      // taille d'origine (ordi)
    if (!matchMedia('(max-width: 700px)').matches) return;
    const box = boxOf(el); if (!box || el.closest('[hidden]')) return;
    const avail = inner(box);
    auPlusLarge(el, () => {
      for (let i = 0; i < 4; i++) {
        const w = widest(el); if (!w) return;
        const fs = parseFloat(getComputedStyle(el).fontSize);
        el.style.fontSize = Math.min(fs * avail * 0.97 / w, 260) + 'px';
      }
    });
  };
  const tous = f => RULES.forEach(([sel, boxOf]) => document.querySelectorAll(sel).forEach(el => f(el, boxOf)));
  const fit = () => tous(cale);
  // chaque titre se cale dès que SA police est là, puis se montre (shared/site.css le cache en attendant) ; on n'attend pas les autres polices de la page
  const run = () => {
    if (!document.fonts) { tous((el, b) => { el.classList.add('cale'); cale(el, b); }); return; }
    tous((el, boxOf) => {
      const s = getComputedStyle(el), montre = () => { el.classList.add('cale'); cale(el, boxOf); };
      document.fonts.load(`${s.fontStyle} ${s.fontWeight} 20px ${s.fontFamily}`, el.textContent).then(montre, montre);
    });
    document.fonts.ready.then(fit);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run();
  let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(fit, 120); });
  document.addEventListener('click', e => { if (e.target.closest('.filtre')) setTimeout(fit, 30); });   // cartes qui réapparaissent après un filtre
})();

/* Le site affiché dans un autre (lafleurstudio.ch/fonts, ou la fenêtre Fonts de son bureau) :
   - un lien vers GitHub ou ailleurs s'ouvre dans un nouvel onglet, car ces sites refusent de s'afficher dans un cadre ;
   - on dit à la page autour quelle police est affichée, pour que son adresse suive (lafleurstudio.ch/fonts/#nachtlicht). */
(() => {
  if (self === top) return;
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (a && /^https?:$/.test(a.protocol) && a.origin !== location.origin) { a.target = '_blank'; a.rel = 'noopener'; }
  }, true);
  const racine = new URL('..', document.currentScript.src).pathname;
  const dossier = location.pathname.slice(racine.length).split('/')[0].replace(/\.html$/, '');
  addEventListener('pageshow', () => parent.postMessage({ fonts: dossier === 'index' ? '' : dossier, titre: document.title }, '*'));
})();
