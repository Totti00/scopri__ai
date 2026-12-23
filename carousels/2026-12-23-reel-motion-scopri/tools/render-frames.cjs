// Renders an HTML scene frame by frame with headless Chromium (Playwright) and saves PNGs.
// Scene contract: the page is 1080x1920 CSS px; it sets window.__ready = true when fonts and images are loaded;
// window.renderFrame(t) (t in seconds, may return a Promise) sets the WHOLE visual state for time t, deterministically
// (no Date.now, no requestAnimationFrame loops, no Math.random without a seed, no CSS transitions/animations).
// Usage: node render-frames.cjs <scene.html> <outDir> [--fps 30] [--dur 15] [--from 0] [--to N] [--step 1]
//        [--sub 1] [--ss 1] [--query "a=1&b=2"]
//   --sub k : renders k sub-frames per frame (frame rate fps*k) for motion blur, merged later by encode.sh --sub k
//   --ss s  : device scale factor (2 = supersampling, downscaled later by encode.sh)
//   frames are named f_<index at fps*sub>.png so ranges rendered by parallel workers fit together
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const a = process.argv.slice(2);
const opt = (k, d) => { const i = a.indexOf('--' + k); return i >= 0 ? a[i + 1] : d; };
const scene = path.resolve(a[0]), out = path.resolve(a[1]);
const fps = +opt('fps', 30), dur = +opt('dur', 15), sub = +opt('sub', 1), ss = +opt('ss', 1), step = +opt('step', 1);
const total = Math.round(dur * fps * sub);
const from = +opt('from', 0), to = Math.min(+opt('to', total - 1), total - 1);
const query = opt('query', '');
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
    '--force-color-profile=srgb', '--disable-background-networking', '--disable-component-update', '--no-first-run', '--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: ss });
  page.on('console', m => (m.type() === 'error' || m.type() === 'warning') && console.error('[page]', m.type(), m.text()));
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto('file://' + scene + (query ? '?' + query : ''), { waitUntil: 'load', timeout: 120000 });
  await page.waitForFunction('window.__ready === true', null, { timeout: 180000 });
  await page.evaluate(() => document.fonts && document.fonts.ready);
  const t0 = Date.now(); let n = 0;
  for (let i = from; i <= to; i += step) {
    const t = i / (fps * sub);
    await page.evaluate(async (t) => { await window.renderFrame(t); }, t);
    // two animation frames so the compositor has painted the new state (WebGL and DOM)
    await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.screenshot({ path: path.join(out, `f_${String(i).padStart(5, '0')}.png`), type: 'png', animations: 'disabled' });
    n++;
    if (n % 30 === 0) console.log(`  ${n} frames, ${((Date.now() - t0) / n / 1000).toFixed(2)} s/frame, at t=${t.toFixed(2)} s`);
  }
  console.log(`done: ${n} frames in ${((Date.now() - t0) / 1000).toFixed(0)} s → ${out}`);
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
