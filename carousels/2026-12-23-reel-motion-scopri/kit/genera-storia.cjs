// Storia col sondaggio: ../pubblicazione/storia-robottino.jpg (1080×1920). Uso: NODE_PATH=/opt/node22/lib/node_modules node genera-storia.cjs
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path'); const { pathToFileURL } = require('url');
const html = `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:G;src:url(../fonts/gsf-latin.woff2);font-weight:100 1000}
*{box-sizing:border-box}body{margin:0;width:1080px;height:1920px;position:relative;overflow:hidden;background:linear-gradient(180deg,#1238e6 0,#1a40ee 30%,#1a3fee 62%,#1a45ea 78%,#1a43e6 100%)}
.r{position:absolute;top:470px;width:560px;height:996px;background-size:cover;-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 9%,#000 86%,transparent 100%),linear-gradient(90deg,transparent 0,#000 4%,#000 95%,transparent 100%);-webkit-mask-composite:source-in}
.a{left:-14px;background-image:url(../media/originali/A6b-robottino-pelato.jpg)}.b{left:526px;background-image:url(../media/originali/A6-robottino-capelli.jpg)}
h1{position:absolute;left:0;right:0;top:268px;margin:0;text-align:center;color:#fff;font:800 100px/1.14 G;letter-spacing:-.03em}h1 b{font-weight:800;background:#fff;color:#2340FF;border-radius:20px;padding:0 24px 8px}
</style><div class="r a"></div><div class="r b"></div><h1>Sotto il coperchio<br><b>pelato</b> o coi capelli?</h1>`;
(async () => {
  const t = path.join(__dirname, '_s.html'); fs.writeFileSync(t, html); const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto(pathToFileURL(t).href, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(__dirname, '..', 'pubblicazione', 'storia-robottino.jpg'), type: 'jpeg', quality: 93 }); await b.close(); fs.unlinkSync(t);
})();
