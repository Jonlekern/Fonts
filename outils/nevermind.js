// Une photo : une planche HTML devient une image.
//   node outils/nevermind.js planche.html image.png [largeur 1500] [échelle 1]
const { chromium } = require('playwright'), path = require('path');
(async () => {
  const [html, image, largeur = 1500, echelle = 1] = process.argv.slice(2), b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +largeur, height: 800 }, deviceScaleFactor: +echelle });
  await p.goto('file://' + path.resolve(html)); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(200);
  await p.screenshot({ path: image, fullPage: true }); await b.close();
})().catch(e => { console.error(e); process.exit(1); });
