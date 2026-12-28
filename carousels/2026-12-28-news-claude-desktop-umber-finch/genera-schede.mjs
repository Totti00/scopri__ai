// Schede del carosello tweet (cover e slide 2,3,5,6) fatte col codice. Il post di Osmani è lo screenshot in media/post-osmani.png.
// Uso: node carousels/2026-12-28-news-claude-desktop-umber-finch/genera-schede.mjs
import { createRequire } from 'node:module';
import { writeFileSync, unlinkSync } from 'node:fs';
import { execSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const media = path.join(path.dirname(fileURLToPath(import.meta.url)), 'media');
const F = "'Google Sans Flex',sans-serif";
const doc = (h, body) => `<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400;500;600;700;800;900&display=block" rel="stylesheet">
<style>*{box-sizing:border-box}html,body{margin:0;width:1080px;height:${h}px;overflow:hidden;background:#000;font-family:${F};color:#fff}
.a{position:absolute}.card{background:#fff;color:#0B0E22;border-radius:28px;overflow:hidden}</style>${body}`;
const bg = (y) => `<div class="a" style="inset:0;background:radial-gradient(900px 560px at 50% ${y}px,#2340FF 0%,#10196b 48%,#000 100%)"></div>`;
const barra = (t) => `<div style="display:flex;gap:10px;align-items:center;height:56px;padding:0 24px;background:#eef0f7;border-bottom:2px solid #dfe1ea"><i style="width:16px;height:16px;border-radius:50%;background:#c8ccdc"></i><i style="width:16px;height:16px;border-radius:50%;background:#c8ccdc"></i><i style="width:16px;height:16px;border-radius:50%;background:#c8ccdc"></i><span style="margin-left:18px;font:700 25px ${F};color:#5a5f73">${t}</span></div>`;
const modulo = `<div style="display:flex;align-items:center;gap:22px;padding:0 28px;height:104px;border-radius:18px;background:#0B0E22;color:#fff"><span style="font:900 44px ${F};color:#8FA3FF">🔒</span><div><div style="font:800 44px ${F}">umber-finch</div><div style="font:500 26px ${F};color:#aab1d6">modulo cifrato</div></div></div>`;

const cover = doc(900, `${bg(430)}
<div class="a card" style="left:70px;top:190px;width:940px;height:470px;box-shadow:0 24px 70px rgba(0,0,0,.8)">${barra('Claude Desktop')}
<div style="padding:50px 56px"><div style="font:600 32px ${F};color:#5a5f73;margin-bottom:26px">Dentro l'app c'era un modulo cifrato</div>${modulo}
<div style="margin-top:34px;font:800 44px/1.2 ${F}">Si accendeva a distanza,<br>solo per <span style="background:#2340FF;color:#fff;padding:0 12px;border-radius:8px">alcuni account</span></div></div></div>`);

const cosa = doc(608, `<div class="a card" style="left:40px;top:0;width:1000px;height:608px">${barra('Claude Desktop')}
<div style="padding:34px 48px"><div style="font:600 29px ${F};color:#5a5f73;margin-bottom:20px">L'app di Claude da installare sul computer</div>${modulo}
<div style="margin-top:26px;font:700 36px/1.25 ${F}">Acceso a distanza, solo per alcuni account.</div>
<div style="margin-top:12px;font:500 30px/1.3 ${F};color:#4a4f63">Lo hanno trovato dei ricercatori.</div></div></div>`);

const voce = (t) => `<div style="display:flex;align-items:center;gap:20px;height:54px;font:600 32px ${F}"><span style="flex:none;width:34px;height:34px;border-radius:9px;background:#2340FF"></span>${t}</div>`;
const faceva = doc(608, `<div class="a card" style="left:40px;top:0;width:1000px;height:608px;padding:28px 48px">
<div style="font:700 26px ${F};color:#5a5f73;margin-bottom:8px">Il «controllo del dispositivo» guardava com'è fatto il PC</div>
${['La rete','L\'antivirus','Gli identificativi dell\'hardware','…e altre informazioni sul computer'].map(voce).join('')}
<div style="display:flex;gap:18px;margin-top:20px">
<div style="flex:1;border-radius:18px;background:#2340FF;color:#fff;padding:14px 22px"><div style="font:900 54px ${F}">153</div><div style="font:600 25px ${F}">interrogazioni</div></div>
<div style="flex:1;border-radius:18px;background:#2340FF;color:#fff;padding:14px 22px"><div style="font:900 54px ${F}">136</div><div style="font:600 25px ${F}">voci nel rapporto</div></div></div>
<div style="margin-top:14px;font:600 25px ${F};color:#4a4f63">Test offline con dati finti: mostra cosa poteva raccogliere.</div></div>`);

const post = doc(608, `<div class="a card" style="left:0;top:0;width:1080px;height:608px;display:flex;align-items:center"><img src="post-osmani.png" style="width:1080px"></div>`);

const dubbio = (t) => `<div style="display:flex;align-items:center;gap:22px;height:66px;font:700 34px ${F}"><span style="flex:none;width:44px;height:44px;border-radius:50%;background:#2340FF;color:#fff;display:flex;align-items:center;justify-content:center;font:900 28px ${F}">?</span>${t}</div>`;
const nonsi = doc(608, `<div class="a card" style="left:40px;top:0;width:1000px;height:608px;padding:34px 48px">
<div style="font:700 26px ${F};color:#5a5f73;margin-bottom:12px">Quello che non è stato spiegato</div>
${['Quanti account erano coinvolti','Da quando andava avanti','Quali dati sono arrivati davvero','Per quanto tempo si conservano','Un comunicato ufficiale di Anthropic'].map(dubbio).join('')}</div>`);

const passo = (n, t, s) => `<div style="display:flex;gap:26px;align-items:flex-start">
<span style="flex:none;width:62px;height:62px;border-radius:50%;background:#2340FF;color:#fff;display:flex;align-items:center;justify-content:center;font:900 32px ${F}">${n}</span>
<div><div style="font:800 38px/1.2 ${F}">${t}</div><div style="margin-top:8px;font:500 28px/1.3 ${F};color:#4a4f63">${s}</div></div></div>`;
const fare = doc(608, `<div class="a card" style="left:40px;top:0;width:1000px;height:608px;padding:44px 48px;display:flex;flex-direction:column;justify-content:space-between">
${passo(1, 'Aggiorna l\'app', 'Una segnalazione dice che la versione del 28/12 non ha più il modulo. Non verificato.')}
${passo(2, 'Ogni programma sa molto del tuo PC', 'Vale per tutte le app, non solo per questa.')}
${passo(3, 'Guarda cosa chiede ogni programma', 'Permessi e informativa: leggili prima di installare.')}</div>`);

const b = await pw.chromium.launch();
for (const [nome, h, html] of [['copertina', 900, cover], ['cosa', 608, cosa], ['faceva', 608, faceva], ['post', 608, post], ['nonsi', 608, nonsi], ['fare', 608, fare]]) {
  const f = path.join(media, `_${nome}.html`); writeFileSync(f, html);
  const p = await b.newPage({ viewport: { width: 1080, height: h } });
  await p.goto(pathToFileURL(f).href, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: path.join(media, `scheda-${nome}.png`) }); await p.close(); unlinkSync(f);
}
await b.close(); console.log('ok');
