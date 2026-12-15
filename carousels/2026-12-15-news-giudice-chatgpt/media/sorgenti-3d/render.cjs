// Rende l'oggetto "giudice" di render-giudice.html (copia del renderer della skill) in PNG trasparente.
// Uso: node render.cjs <uscita.png> [ss]
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');
(async () => {
  const [out, ss = '2'] = process.argv.slice(2);
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--force-color-profile=srgb'] });
  const page = await browser.newPage();
  page.on('console', m => m.type() === 'error' && console.error('[page]', m.text()));
  page.on('pageerror', e => console.error('[page]', e.message));
  await page.goto('file://' + path.join(__dirname, 'render-giudice.html') + `?asset=giudice&ss=${ss}`, { waitUntil: 'networkidle' });
  await page.waitForFunction('window.__ready === true', null, { timeout: 120000 });
  const r = await page.evaluate(() => window.renderAsset());
  fs.writeFileSync(out, Buffer.from(r.png.split(',')[1], 'base64'));
  console.log('ok', out, r.gl);
  await browser.close();
})();
