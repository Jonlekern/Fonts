// Pour chaque carte, en « em » : la largeur du nom dans sa vraie police (--l), et de combien serrer ou écarter chaque lettre du sous-titre,
// dans la police d'attente, pour qu'il prenne la même place que dans la vraie (--e). Appelé par outils/unplugged.py, qui les écrit dans la page.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 390, height: 900 } });
  await p.goto(process.argv[3], { waitUntil: 'load' });
  const r = await p.evaluate(async () => {
    document.querySelectorAll('[hidden]').forEach(e => e.removeAttribute('hidden'));
    document.documentElement.classList.remove('paresse');
    const noms = [...document.querySelectorAll('.font-card .name')], sous = [...document.querySelectorAll('.font-card .sample')];
    await Promise.all([...noms, ...sous].map(async e => { const s = getComputedStyle(e); const f = await document.fonts.load(`${s.fontStyle} ${s.fontWeight} 20px ${s.fontFamily}`, e.textContent); if (!f.length) throw new Error('police absente : ' + e.textContent); }));
    await document.fonts.ready;
    const large = e => {
      for (const [k, v] of [['font-size', '100px'], ['width', 'max-content'], ['white-space', 'nowrap'], ['letter-spacing', '0']]) if (k !== 'letter-spacing' || e.matches('.sample')) e.style.setProperty(k, v, 'important');
      const q = document.createRange(); q.selectNodeContents(e); return q.getBoundingClientRect().width / 100;
    };
    return noms.map((e, i) => {
      const s = sous[i], vrai = large(s); s.style.setProperty('font-family', 'var(--sans)', 'important');
      return [e.textContent.trim(), large(e), s.textContent.trim(), (vrai - large(s)) / s.textContent.length];
    });
  });
  require('fs').writeFileSync(process.argv[2], JSON.stringify(r)); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
