// Une page du site dans ses quatre humeurs : ordi (1280) et téléphone (390), claire et sombre.
//   node outils/lithium.js [page/] [dossier_sortie]      ex. : node outils/lithium.js nachtlicht/ /tmp/vues   (sans page : l'accueil)
// Signale ce qui déborde, les erreurs, les fichiers introuvables et, sur l'accueil, les compteurs de filtres faux.
// Avec un dossier de sortie : une capture de la page entière pour chaque humeur.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const RACINE = path.dirname(__dirname), T = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const [page = '', sortie] = process.argv.slice(2);
const s = http.createServer((q, r) => { let f = path.join(RACINE, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, async () => {
  const u = `http://localhost:${s.address().port}/${page}`, b = await chromium.launch(); let faux = 0; if (sortie) fs.mkdirSync(sortie, { recursive: true });
  await Promise.all([[1280, 'light'], [1280, 'dark'], [390, 'light'], [390, 'dark']].map(async ([w, c]) => {
    const p = await (await b.newContext({ viewport: { width: w, height: 900 }, colorScheme: c })).newPage(), err = [];
    p.on('console', m => m.type() === 'error' && err.push(m.text())); p.on('pageerror', e => err.push('' + e)); p.on('response', r => r.status() >= 400 && err.push(r.status() + ' ' + r.url().replace(/.*localhost:\d+/, '')));
    await p.goto(u); await p.evaluate(() => { document.documentElement.classList.remove('paresse'); document.body.offsetWidth; return document.fonts.ready; }); await p.waitForTimeout(800);       // l'accueil : toutes les cartes dans leur vraie police, même loin de l'écran
    const d = await p.evaluate(() => {
      const o = [], W = document.documentElement.clientWidth; if (document.documentElement.scrollWidth > W) o.push('page plus large que l\'écran : ' + document.documentElement.scrollWidth);
      for (const e of document.querySelectorAll('h1,h2,h3,.sample,.demo .row span,.mot,.version b,.card b,.brand,#tester-text,.name')) {
        const r = document.createRange(); r.selectNodeContents(e); const a = r.getBoundingClientRect(), z = (e.closest('.demo,.papier,.saint,.version,.card,.panneau,.wrow,.feuille,.font-card') || e.parentElement).getBoundingClientRect();
        if (a.width && (a.right > z.right + 1 || a.left < z.left - 1)) o.push(`« ${e.textContent.trim().slice(0, 24)} » dépasse de ${Math.round(Math.max(a.right - z.right, z.left - a.left))} px`);
      }
      const cartes = [...document.querySelectorAll('.font-card')], n = (k, v) => cartes.filter(x => (x.dataset[k] || '').split(' ').includes(v)).length;
      for (const x of document.querySelectorAll('.filtre .chip')) { const k = x.querySelector('small'); if (!k) continue; const v = x.dataset.s ? n('sub', x.dataset.s) : x.dataset.f === 'tout' ? cartes.length : n('fam', x.dataset.f); if (+k.textContent !== v) o.push(`compteur « ${x.textContent.trim()} » : il y en a ${v}`); }
      return o;
    });
    faux += d.length + err.length; console.log(w, c === 'light' ? 'clair ' : 'sombre', '|', d.length ? d.join(' ; ') : 'rien ne déborde', '|', err.length ? err.join(' ; ') : 'aucune erreur');
    if (sortie) await p.screenshot({ path: path.join(sortie, `${(page || 'accueil').replace(/\/$/, '')}_${w}_${c}.png`), fullPage: true });
  }));
  await b.close(); s.close(); process.exitCode = faux ? 1 : 0;
});
