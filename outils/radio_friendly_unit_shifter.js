// Tous les curseurs du testeur, poussés du début à la fin.
//   node outils/radio_friendly_unit_shifter.js nachtlicht/ [autre-page/ ...]
// Un curseur qui ne change rien à l'image entre son minimum et son maximum est signalé.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const RACINE = path.dirname(__dirname), T = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.woff2': 'font/woff2' };
const s = http.createServer((q, r) => { let f = path.join(RACINE, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(d); }); }).listen(0, async () => {
  const b = await chromium.launch(); let morts = 0;
  for (const page of process.argv.slice(2)) {
    const p = await (await b.newContext({ viewport: { width: 1000, height: 1400 }, colorScheme: 'light', reducedMotion: 'reduce' })).newPage(), err = []; p.on('pageerror', e => err.push('' + e));
    await p.goto(`http://localhost:${s.address().port}/${page}`); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(500);
    const C = await p.locator('.tester input[type=range]').all(), vue = p.locator('.tester').first(), dit = [];
    for (const c of C) {
      const I = await c.evaluate(e => [e.min || 0, e.max || 100, e.value, e.getAttribute('aria-label') || e.closest('label')?.innerText.trim() || e.id]), images = [];
      for (const v of [I[0], I[1], I[2]]) {
        await c.evaluate((e, v) => { e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); }, v); await p.waitForTimeout(150);
        const t = p.locator('#tester-text'), z = await t.boundingBox(); images.push(Buffer.concat([Buffer.from(JSON.stringify([z.width, z.height])), await t.screenshot({ animations: 'disabled' })]));
      }
      const vit = !images[0].equals(images[1]); morts += !vit; dit.push(`${I[3]}${vit ? '' : ' (NE CHANGE RIEN)'}`);
    }
    console.log(page, '|', C.length ? `${C.length} curseurs : ${dit.join(', ')}` : 'pas de curseur', '|', err.length ? err.join(' ; ') : 'aucune erreur'); await p.close();
  }
  await b.close(); s.close(); process.exitCode = morts ? 1 : 0;
});
