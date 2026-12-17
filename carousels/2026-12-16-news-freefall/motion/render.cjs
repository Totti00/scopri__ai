// Fotografa motion.html fotogramma per fotogramma e lo passa a ffmpeg.
// Uso: node render.cjs <motion.html> <uscita.mp4> [fps] [--solo t1,t2,...  → PNG singoli in <uscita>-t.png]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');

(async () => {
  const [input, uscita, fpsArg, opz, lista] = process.argv.slice(2);
  const fps = +(fpsArg || 30);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 608 } });
  await page.goto('file://' + path.resolve(input), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => Promise.all([...document.images].map(i => i.decode().catch(() => {}))));
  if (opz === '--solo') {
    for (const t of lista.split(',').map(Number)) {
      await page.evaluate(t => window.render(t), t);
      await page.screenshot({ path: uscita.replace(/\.png$/, '') + `-${t}.png` });
    }
    await browser.close();
    return;
  }
  const durata = await page.evaluate(() => window.DURATA);
  const n = Math.round(durata * fps);
  const ff = spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', String(fps), uscita],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  for (let i = 0; i < n; i++) {
    await page.evaluate(t => window.render(t), i / fps);
    const buf = await page.screenshot({ type: 'png' });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log(JSON.stringify({ fotogrammi: n, durata }));
})().catch(e => { console.error(e); process.exit(1); });
