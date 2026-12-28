// Compone le immagini del carosello tweet (copertina e schede) dai file in media/.
// Uso: node carousels/2026-12-28-news-sony-playstation-ai/genera-schede.mjs
// informativa.png e informativa-riga.png sono screenshot veri di playstation.com/it-it/legal/privacy-policy/ (28/12/2026),
// con la riga sull'AI evidenziata; ps5-slim-dualsense.png è la foto ufficiale di PlayStation.
import { createRequire } from 'node:module';
import { writeFileSync, unlinkSync } from 'node:fs';
import { execSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const media = path.join(path.dirname(fileURLToPath(import.meta.url)), 'media');

const doc = (h, body) => `<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400;500;600;700;800;900&display=block" rel="stylesheet">
<style>*{box-sizing:border-box}html,body{margin:0;width:1080px;height:${h}px;overflow:hidden;background:#000;font-family:'Google Sans Flex',sans-serif;color:#fff}
.a{position:absolute}.card{background:#fff;color:#0B0E22;border-radius:28px;overflow:hidden}</style>${body}`;

const cover = doc(900, `
<div class="a" style="inset:0;background:radial-gradient(1000px 560px at 50% 190px,#2340FF 0%,#10196b 48%,#000 100%)"></div>
<img class="a" src="ps5-slim-dualsense.png" style="left:255px;top:20px;width:570px">
<div class="a card" style="left:40px;top:560px;width:1000px;padding:8px 0;box-shadow:0 24px 70px rgba(0,0,0,.8)"><img src="informativa-riga.png" style="width:1000px;display:block"></div>`);

// Variante di copertina: la riga vera, grande, senza la console.
const cover2 = doc(900, `
<div class="a" style="inset:0;background:radial-gradient(900px 560px at 50% 330px,#2340FF 0%,#10196b 45%,#000 100%)"></div>
<div class="a card" style="left:30px;top:150px;width:1020px;height:590px;display:flex;align-items:center;box-shadow:0 24px 70px rgba(0,0,0,.8)"><img src="informativa.png" style="width:1020px;display:block"></div>`);

const riga = doc(608, `<div class="a card" style="left:0;top:0;width:1080px;height:608px;display:flex;align-items:center"><img src="informativa.png" style="width:1080px"></div>`);

const voce = (t, ok) => `<div style="display:flex;align-items:center;gap:22px;height:58px;font:600 34px 'Google Sans Flex'">
<span style="width:38px;height:38px;border-radius:10px;background:#2340FF;color:#fff;display:flex;align-items:center;justify-content:center;font:800 26px sans-serif">✓</span>${t}</div>`;
const scelte = doc(608, `<div class="a card" style="left:40px;top:0;width:1000px;height:608px;padding:30px 48px">
<div style="font:700 26px 'Google Sans Flex';color:#5a5f73;margin-bottom:14px">Scelte elencate nell'informativa PlayStation</div>
${['Consigli per gli acquisti','Pubblicità personalizzate','Dati del dispositivo','Email e notifiche','Condivisione social e contenuti','Trascrizione della voce'].map(v => voce(v, true)).join('')}
<div style="display:flex;align-items:center;gap:22px;margin-top:20px;height:96px;padding:0 24px;border-radius:18px;background:#2340FF;color:#fff;font:800 38px 'Google Sans Flex'">
<span style="font:900 40px sans-serif">✕</span>Addestramento dell'AI: non c'è</div></div>`);

const ps5 = doc(608, `<div class="a" style="inset:0;background:radial-gradient(700px 420px at 50% 50%,#2340FF 0%,#0d1350 55%,#000 100%)"></div>
<img class="a" src="ps5-slim-dualsense.png" style="left:227px;top:24px;width:626px">`);

const passo = (n, t, s) => `<div style="display:flex;gap:28px;align-items:flex-start">
<span style="flex:none;width:64px;height:64px;border-radius:50%;background:#2340FF;color:#fff;display:flex;align-items:center;justify-content:center;font:900 34px 'Google Sans Flex'">${n}</span>
<div><div style="font:800 40px/1.25 'Google Sans Flex'">${t}</div><div style="margin-top:10px;font:500 31px/1.35 'Google Sans Flex';color:#4a4f63">${s}</div></div></div>`;
const fare = doc(608, `<div class="a card" style="left:40px;top:0;width:1000px;height:608px;padding:50px 48px;display:flex;flex-direction:column;justify-content:space-between">
${passo(1, 'Sulla PS5: «Dati limitati»', 'Parti da Impostazioni → Utenti e account → Privacy.<br>Con «Dati limitati» la console raccoglie solo il necessario.')}
${passo(2, 'Scrivi a Sony che ti opponi', '<b style="color:#2340FF">playstation.com/data-subject-request</b><br>oppure siee.dpo@sony.com')}
<div style="border-top:2px solid #dfe1ea;padding-top:28px;font:600 30px 'Google Sans Flex';color:#4a4f63">Sony non dice se basta per fermare l'uso con l'AI.</div></div>`);

const b = await pw.chromium.launch();
for (const [nome, h, html] of [['copertina', 900, cover], ['copertina-riga', 900, cover2], ['riga', 608, riga], ['scelte', 608, scelte], ['ps5', 608, ps5], ['fare', 608, fare]]) {
  const f = path.join(media, `_${nome}.html`); writeFileSync(f, html);
  const p = await b.newPage({ viewport: { width: 1080, height: h } });
  await p.goto(pathToFileURL(f).href, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(media, `scheda-${nome}.png`) }); await p.close(); unlinkSync(f);
}
await b.close(); console.log('ok');
