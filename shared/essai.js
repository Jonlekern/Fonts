/* Accueil : la barre « Écris ton mot ».
   Le mot tapé prend la place du sous-titre de chaque carte, dans la police et la graisse du titre. Barre vide : les sous-titres reviennent.
   Les cartes n'ont que les lettres de leur titre (outils/unplugged.py) : la police complète se charge ici, seulement quand on tape, et seulement pour les cartes proches de l'écran.
   shared/accueil/essai.json (écrit par outils/unplugged.py --essai) dit pour chaque carte : w la graisse, h la hauteur des capitales, faces les fichiers et leurs signes (moz : ceux de Firefox). */
(() => {
  const champ = document.getElementById('mot'), catalogue = document.querySelector('.catalogue');
  if (!champ || !catalogue || !document.fonts || !('IntersectionObserver' in window)) return;
  const cartes = [...catalogue.querySelectorAll('.font-card')], proches = new Set(), pretes = new Map(), firefox = CSS.supports('-moz-appearance:none');
  let mot = '', polices;

  // pas d'emoji du téléphone sur le site : ils sont retirés du mot
  const propre = s => s.normalize('NFC').replace(/[\p{Emoji_Presentation}\u{FE0F}\u{200D}]/gu, '').replace(/\s+/g, ' ').trim();

  const prepare = c => {
    if (pretes.has(c)) return pretes.get(c);
    const nom = c.getAttribute('href').replace('/', ''), d = polices[nom]; if (!d) return null;
    const faces = firefox && d.moz || d.faces, famille = `Essai ${nom}`, titre = c.querySelector('.name'), el = document.createElement('div'), plages = [];
    for (const [url, signes] of faces) {
      document.fonts.add(new FontFace(famille, `url("${url}") format("woff2")`, { weight: d.w, unicodeRange: signes }));
      for (const p of signes.split(',')) { const [a, b] = p.slice(2).split('-').map(x => parseInt(x, 16)); plages.push([a, b || a]); }
    }
    const s = titre.style, graisse = s.fontWeight || '400';
    const habille = vrai => {                              // vrai : le mot dans la police ; sinon, la phrase qui dit ce qui manque
      el.className = vrai ? ['essai', ...[...titre.classList].filter(x => x !== 'name')].join(' ') : 'essai manque';
      el.style.cssText = vrai ? `font-family:"${famille}";font-weight:${graisse};line-height:${s.lineHeight || 1.2}` : '';
      if (vrai && s.fontVariationSettings) el.style.fontVariationSettings = s.fontVariationSettings;
    };
    el.translate = false; c.querySelector('.sample').after(el);
    const p = { el, habille, police: `${graisse} 20px "${famille}"`, haut: d.h, a: x => plages.some(([i, j]) => x.codePointAt(0) >= i && x.codePointAt(0) <= j) };
    pretes.set(c, p); return p;
  };

  // la taille : des capitales de la même hauteur dans toutes les polices, un peu plus hautes si la police est étroite, plus petit si le mot est trop large, sur deux lignes si c'est une longue phrase ; un mot n'est jamais coupé
  const cale = ({ el, haut }) => {
    const petit = innerWidth <= 700, place = petit ? 78 : 104, large = el.parentElement.clientWidth - 2 * parseFloat(getComputedStyle(el.parentElement).paddingLeft);
    el.classList.remove('deux'); el.style.fontSize = '100px';
    const r = document.createRange(), t = el.firstChild, mesure = (a, b) => { r.setStart(t, a); r.setEnd(t, b); return r.getBoundingClientRect().width / 100; };
    const tout = mesure(0, t.length), etroite = Math.min(1.7, Math.max(1, .62 * haut * t.length / tout)), ideal = (petit ? 32 : 46) * etroite / haut, haute = place / parseFloat(el.style.lineHeight), une = Math.min(ideal, haute, large * .96 / tout);
    let taille = une, i = 0, long = 0;
    if (t.data.includes(' ')) {
      for (const m of t.data.split(' ')) { long = Math.max(long, mesure(i, i + m.length)); i += m.length + 1; }
      const deux = Math.min(ideal, haute / 2, large * .96 / Math.max(long, tout * .6));
      if (deux > une * 1.1) { taille = deux; el.classList.add('deux'); }
    }
    el.style.fontSize = taille.toFixed(2) + 'px';
  };

  const ecrit = c => {
    const m = mot, p = prepare(c); if (!p) return;
    const manque = [...new Set(m)].filter(x => x !== ' ' && !p.a(x));
    if (manque.length) { p.habille(false); p.el.textContent = `Cette police n’a pas : ${manque.slice(0, 6).join(' ')}`; c.classList.add('testee'); return; }
    document.fonts.load(p.police, m).then(() => {          // l'ancien mot (ou le sous-titre) reste affiché tant que la police n'est pas là
      if (mot !== m) return;
      p.habille(true); p.el.textContent = m; c.classList.add('testee'); cale(p);
    }, () => { if (mot === m) c.classList.remove('testee'); });
  };

  const change = async () => {
    mot = propre(champ.value); catalogue.classList.toggle('essaye', !!mot);
    if (!mot) { cartes.forEach(c => c.classList.remove('testee')); return; }
    try { await (polices || (polices = fetch('shared/accueil/essai.json').then(r => r.json()).then(d => polices = d))); } catch { polices = null; return; }
    if (mot) proches.forEach(ecrit);
  };

  const oeil = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) { proches.delete(e.target); return; }
    proches.add(e.target); if (mot && polices && !polices.then) ecrit(e.target);
  }), { rootMargin: '80% 0px' });
  cartes.forEach(c => oeil.observe(c));

  champ.addEventListener('input', change);
  champ.addEventListener('keydown', e => { if (e.key === 'Enter') champ.blur(); });   // le clavier du téléphone se range
  let attente; addEventListener('resize', () => { clearTimeout(attente); attente = setTimeout(() => { if (mot && polices && !polices.then) proches.forEach(ecrit); }, 120); });
  // retour depuis la page d'une police : le mot est encore là
  const garde = { lit: () => { try { return sessionStorage.getItem('mot') || ''; } catch { return ''; } }, note: () => { try { sessionStorage.setItem('mot', champ.value); } catch { } } };
  champ.addEventListener('input', garde.note);
  if (!champ.value && (performance.getEntriesByType('navigation')[0] || {}).type === 'back_forward') champ.value = garde.lit();
  if (champ.value) change();
})();
