// Versione «storia animata» del post Claude Desktop / umber-finch: ogni slide è un MP4 senza audio 1080x1350, più il PNG finale.
// Uso: node carousels/2026-12-28-news-claude-desktop-umber-finch/genera-storia.mjs [--solo N,M] [--anteprima]
// Esce in exports-storia/ (slide-NN.mp4, slide-NN.png, contact-sheet-storia.jpg, controllo-NN.jpg a metà animazione).
import { createRequire } from 'node:module';
import { writeFileSync, mkdirSync, rmSync, existsSync } from 'node:fs';
import { execSync, spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
const require = createRequire(import.meta.url);
let pw; try { pw = require('playwright'); } catch { pw = require(execSync('npm root -g').toString().trim() + '/playwright'); }
const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const out = path.join(here, 'exports-storia'); mkdirSync(out, { recursive: true });
const tmp = process.env.TMPFRAMES || path.join(here, '_frames');
const AV = pathToFileURL(path.join(root, 'brand/logo/ufficiale/foto-profilo.png')).href;
const OSM = pathToFileURL(path.join(here, 'media/post-osmani.png')).href;
const FPS = 24, AC = '#8FA3FF', GR = '#71767B';
const F = "'Google Sans Flex','Noto Color Emoji',sans-serif";
const args = process.argv.slice(2);
const solo = (args.find(a => a.startsWith('--solo=')) || '').slice(7).split(',').filter(Boolean).map(Number);

// mini-motore: ogni elemento con data-a (inizio, s) e data-d (durata) entra con data-m (up, pop, left, fade, fill)
const motore = `<script>
const E=(x)=>x<0?0:x>1?1:1-Math.pow(1-x,3);
window.setT=function(t){
 document.querySelectorAll('[data-a]').forEach(el=>{
  const a=+el.dataset.a,d=+(el.dataset.d||.5),m=el.dataset.m||'up',p=E((t-a)/d);
  if(m==='fill'){el.style.opacity=p;return;}
  el.style.opacity=p;
  const tr=m==='up'?'translateY('+(1-p)*36+'px)':m==='pop'?'scale('+(.6+.4*p)+')':m==='left'?'translateX('+(1-p)*(-1100)+'px)':m==='right'?'translateX('+(1-p)*1100+'px)':'';
  el.style.transform=tr;
 });
 document.querySelectorAll('[data-n]').forEach(el=>{
  const a=+el.dataset.a,d=+(el.dataset.d||1.2);el.textContent=Math.round(+el.dataset.n*E((t-a)/d));
 });
 document.querySelectorAll('[data-pulse]').forEach(el=>{
  const a=+el.dataset.a, k=t>a?(0.5+0.5*Math.sin((t-a)*5)):0;
  el.style.boxShadow='0 0 '+(20+60*k)+'px '+(8+20*k)+'px rgba(35,64,255,'+(.35+.4*k)+')';
 });
};
</script>`;
const doc = (body) => `<!doctype html><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400;500;600;700;800;900&display=block" rel="stylesheet">
<style>*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1350px;overflow:hidden;background:#000;font-family:${F};color:#fff;-webkit-font-smoothing:antialiased}
.a{position:absolute}.card{background:#fff;color:#0B0E22;border-radius:28px;overflow:hidden}[data-a]{opacity:0}
b.hl{color:${AC};font-weight:inherit}.card b.hl{color:#2340FF}
.riga{font:400 34px/1.38 ${F};color:rgba(255,255,255,.92);white-space:nowrap}</style>${body}${motore}`;
const barra = (t) => `<div style="display:flex;gap:10px;align-items:center;height:56px;padding:0 24px;background:#eef0f7;border-bottom:2px solid #dfe1ea"><i style="width:16px;height:16px;border-radius:50%;background:#c8ccdc"></i><i style="width:16px;height:16px;border-radius:50%;background:#c8ccdc"></i><i style="width:16px;height:16px;border-radius:50%;background:#c8ccdc"></i><span style="margin-left:18px;font:700 25px ${F};color:#5a5f73">${t}</span></div>`;
const profilo = `<div class="a" style="right:44px;top:40px;display:flex;align-items:center;gap:14px"><img src="${AV}" style="width:78px;height:78px;border-radius:50%"><div style="display:flex;flex-direction:column;line-height:1.15"><span style="font:700 30px ${F}">Scopri AI</span><span style="font:400 25px ${F};color:${GR}">@scopri__ai</span></div></div>`;
const hl = (s) => s.replace(/\*([^*]+)\*/g, '<b class="hl">$1</b>');
// testo che compare riga per riga (a = inizio della prima riga)
const testo = (titolo, righe, a0 = 0.3) => `<div class="a" data-a="${a0}" data-d=".5" style="left:60px;top:200px;font:800 40px/1.2 ${F};letter-spacing:-.2px">${titolo}</div>` +
  `<div class="a" style="left:60px;top:262px;width:960px">${righe.map((r, i) => `<div class="riga" data-a="${a0 + .7 + i * .85}" data-d=".55">${hl(r)}</div>`).join('')}</div>`;
const finestra = (inner, h = 608) => `<div class="a card" style="left:40px;top:520px;width:1000px;height:${h}px">${inner}</div>`;

// elementi di scheda
const modulo = (a, k = 1) => `<div data-a="${a}" data-d=".6" data-m="pop" style="white-space:nowrap;display:flex;align-items:center;gap:${22*k}px;padding:0 ${28*k}px;height:104px;border-radius:18px;background:#0B0E22;color:#fff"><span style="font:900 ${44*k}px ${F}">🔒</span><div><div style="font:800 ${44*k}px ${F}">umber-finch</div><div style="font:500 ${26*k}px ${F};color:#aab1d6">modulo cifrato</div></div></div>`;
const account = (a) => { // 12 account, 4 si accendono uno dopo l'altro
  const on = [1, 4, 7, 10]; let h = '';
  for (let i = 0; i < 12; i++) h += `<div style="position:relative;width:62px;height:62px;border-radius:50%;background:#dfe2ee"><div data-a="${on.includes(i) ? a + on.indexOf(i) * .45 : 99}" data-d=".35" data-m="fill" style="position:absolute;inset:0;border-radius:50%;background:#2340FF"></div></div>`;
  return `<div style="display:grid;grid-template-columns:repeat(6,62px);gap:18px">${h}</div>`;
};

const slide = {};
// 1 copertina
slide[1] = { dur: 6.5, mid: 3.2, html: doc(`
 <div class="a" style="inset:0;background:radial-gradient(900px 560px at 50% 430px,#2340FF 0%,#10196b 48%,#000 100%)"></div>
 <div class="a card" data-a=".2" data-d=".8" data-m="up" style="left:70px;top:190px;width:940px;height:470px;box-shadow:0 24px 70px rgba(0,0,0,.8)">${barra('Claude Desktop')}
  <div style="padding:50px 56px"><div style="font:600 32px ${F};color:#5a5f73;margin-bottom:26px">Dentro l'app c'era un modulo cifrato</div>
  <div id="mod" style="position:relative">${modulo(1, 1)}</div>
  <div style="margin-top:34px;font:800 44px/1.2 ${F}">Si accendeva a distanza,<br>solo per <span style="background:#2340FF;color:#fff;padding:0 12px;border-radius:8px">alcuni account</span></div></div></div>
 <div class="a" data-a="1.9" data-d=".6" data-m="fill" style="left:70px;top:190px;width:940px;height:470px;border-radius:28px;box-shadow:0 0 90px 24px rgba(143,163,255,.55);pointer-events:none"></div>
 <div class="a" style="left:0;top:858px;width:1080px;display:flex;align-items:center;justify-content:center;gap:22px" data-a=".6" data-d=".5" data-m="fill"><div style="width:250px;height:2px;background:rgba(255,255,255,.55)"></div><div style="display:flex;align-items:center;gap:6px;font:900 28px ${F};letter-spacing:1px">SCOPRI<span style="background:${AC};color:#0B0E22;border-radius:6px;padding:1px 8px 2px">AI</span></div><div style="width:250px;height:2px;background:rgba(255,255,255,.55)"></div></div>
 <div class="a" data-a=".9" data-d=".6" style="left:50px;top:915px;width:980px;text-align:center;font:600 40px/1.2 ${F};color:rgba(255,255,255,.82)">Usi Claude sul computer?</div>
 <div class="a" style="left:50px;top:978px;width:980px;text-align:center;font:900 66px/1.04 ${F};letter-spacing:-.5px"><div data-a="1.5" data-d=".6" style="display:block">IL CONTROLLO NASCOSTO</div><div data-a="2.2" data-d=".6">DENTRO <b class="hl">CLAUDE DESKTOP</b></div></div>
 <div class="a" data-a="3.2" data-d=".6" data-m="fill" style="left:0;top:1288px;width:1080px;text-align:center;font:700 24px ${F};color:rgba(255,255,255,.85);letter-spacing:3px">SCORRI PER SAPERNE DI PIÙ →</div>`) };
// 2 cos'è: il modulo si accende a distanza, solo alcuni account
slide[2] = { dur: 7, mid: 3.6, html: doc(`${profilo}${testo('IERI È SPUNTATA UNA COSA NASCOSTA', [
  'Dei ricercatori hanno trovato un modulo cifrato',
  'dentro Claude Desktop, l\'app per il computer.',
  'Si chiama «umber-finch» e si accende a distanza,',
  '*solo per alcuni account*.'])}
 ${finestra(`${barra('Claude Desktop')}<div style="padding:30px 48px;display:flex;gap:40px;align-items:center;height:552px">
  <div style="flex:1;min-width:0"><div data-a="1" data-d=".5" style="font:600 27px ${F};color:#5a5f73;margin-bottom:18px">Il modulo, dentro l'app</div>
   <div style="position:relative">${modulo(1.1, .78)}<div data-a="4.2" data-d=".6" data-m="fill" style="position:absolute;inset:0;border-radius:18px;background:#2340FF;display:flex;align-items:center;padding:0 22px;gap:17px;white-space:nowrap;color:#fff"><span style="font:900 34px ${F}">🔓</span><div><div style="font:800 34px ${F}">umber-finch</div><div style="font:600 20px ${F}">acceso a distanza</div></div></div></div>
   <div data-a="3.6" data-d=".5" style="margin-top:26px;font:700 32px/1.25 ${F}">Un segnale dal server<br>lo <span style="background:#2340FF;color:#fff;padding:0 10px;border-radius:8px">accende</span></div></div>
  <div style="width:6px;height:340px;background:#dfe2ee;border-radius:3px;position:relative"><div data-a="3.6" data-d="1" data-m="fill" style="position:absolute;inset:0;background:#2340FF;border-radius:3px"></div></div>
  <div><div data-a="1.6" data-d=".5" style="font:600 27px ${F};color:#5a5f73;margin-bottom:18px;text-align:center">Gli account</div>${account(4.4)}</div>
 </div>`)}`) };
// 3 cosa faceva
const voce = (a, t) => `<div style="display:flex;align-items:center;gap:20px;height:54px;font:600 32px ${F}"><span style="position:relative;flex:none;width:34px;height:34px;border-radius:9px;background:#dfe2ee"><i data-a="${a}" data-d=".3" data-m="fill" style="position:absolute;inset:0;border-radius:9px;background:#2340FF"></i></span><span data-a="${a - .15}" data-d=".4" style="display:block">${t}</span></div>`;
slide[3] = { dur: 8, mid: 4.4, html: doc(`${profilo}${testo('AVREBBE GUARDATO IL TUO PC', [
  'Un «controllo del dispositivo»: rete, antivirus e',
  'identificativi hardware. Test offline, dati finti:',
  'poteva raccogliere, non è detto che abbia inviato.'])}
 ${finestra(`<div style="padding:28px 48px"><div data-a=".8" data-d=".5" style="font:700 26px ${F};color:#5a5f73;margin-bottom:8px">Il «controllo del dispositivo» guardava com'è fatto il PC</div>
  ${[['La rete', 1.4], ["L'antivirus", 2], ["Gli identificativi dell'hardware", 2.6], ['…e altre informazioni sul computer', 3.2]].map(([t, a]) => voce(a, t)).join('')}
  <div style="display:flex;gap:18px;margin-top:20px">
   <div data-a="4" data-d=".6" style="flex:1;border-radius:18px;background:#2340FF;color:#fff;padding:14px 22px"><div style="font:900 54px ${F}"><span data-a="4" data-d="1.8" data-n="153">0</span></div><div style="font:600 25px ${F}">interrogazioni</div></div>
   <div data-a="4.6" data-d=".6" style="flex:1;border-radius:18px;background:#2340FF;color:#fff;padding:14px 22px"><div style="font:900 54px ${F}"><span data-a="4.6" data-d="1.8" data-n="136">0</span></div><div style="font:600 25px ${F}">voci nel rapporto</div></div></div>
  <div data-a="6.4" data-d=".6" style="margin-top:14px;font:600 25px ${F};color:#4a4f63">Test offline con dati finti: mostra cosa poteva raccogliere.</div></div>`)}`) };
// 4 risposta (screenshot Osmani che entra)
slide[4] = { dur: 7, mid: 3, html: doc(`${profilo}${testo('POI È ARRIVATA LA RISPOSTA', [
  'Addy Osmani, della squadra Claude Code, scrive su X:',
  'era un test contro chi rivende l\'accesso a Claude.',
  'Dice che *non leggeva le chat* e che ora è spento.'])}
 <div class="a card" data-a="1.2" data-d=".9" data-m="right" style="left:40px;top:520px;width:1000px;height:608px;display:flex;align-items:center;background:#15202b"><img src="${OSM}" style="width:1000px"></div>
 <div class="a" data-a="3.6" data-d=".5" data-m="fill" style="left:40px;top:520px;width:1000px;height:608px;border-radius:24px;box-shadow:0 0 0 6px ${AC};pointer-events:none"></div>`) };
// 5 cosa non si sa
const dubbio = (a, t) => `<div data-a="${a}" data-d=".5" style="display:flex;align-items:center;gap:22px;height:66px;font:700 34px ${F}"><span style="flex:none;width:44px;height:44px;border-radius:50%;background:#2340FF;color:#fff;display:flex;align-items:center;justify-content:center;font:900 28px ${F}">?</span>${t}</div>`;
slide[5] = { dur: 7, mid: 3.4, html: doc(`${profilo}${testo('QUELLO CHE ANCORA NON SAPPIAMO', [
  'Non c\'è un comunicato ufficiale, solo il post di',
  'un dipendente. E per l\'utente *non c\'è un interruttore*.'])}
 ${finestra(`<div style="padding:34px 48px"><div data-a=".6" data-d=".5" style="font:700 26px ${F};color:#5a5f73;margin-bottom:12px">Quello che non è stato spiegato</div>
  ${['Quanti account erano coinvolti', 'Da quando andava avanti', 'Quali dati sono arrivati davvero', 'Per quanto tempo si conservano', 'Un comunicato ufficiale di Anthropic'].map((t, i) => dubbio(1.4 + i * .8, t)).join('')}</div>`)}`) };
// 6 cosa puoi fare
const passo = (a, n, t, s) => `<div data-a="${a}" data-d=".6" style="display:flex;gap:26px;align-items:flex-start"><span style="flex:none;width:62px;height:62px;border-radius:50%;background:#2340FF;color:#fff;display:flex;align-items:center;justify-content:center;font:900 32px ${F}">${n}</span><div><div style="font:800 38px/1.2 ${F}">${t}</div><div style="margin-top:8px;font:500 28px/1.3 ${F};color:#4a4f63">${s}</div></div></div>`;
slide[6] = { dur: 7, mid: 3.4, html: doc(`${profilo}${testo('COSA PUOI FARE', [
  'Tieni l\'app *aggiornata*. Quello che installi può',
  'sapere molto del tuo computer: guarda cosa chiede',
  'ogni programma.'])}
 ${finestra(`<div style="height:608px;padding:44px 48px;display:flex;flex-direction:column;justify-content:space-between">
  ${passo(1.3, 1, "Aggiorna l'app", 'Una segnalazione dice che la versione del 28/12 non ha più il modulo. Non verificato.')}
  ${passo(2.5, 2, 'Ogni programma sa molto del tuo PC', 'Vale per tutte le app, non solo per questa.')}
  ${passo(3.7, 3, 'Guarda cosa chiede ogni programma', 'Permessi e informativa: leggili prima di installare.')}</div>`)}`) };
// 7 chiusura
slide[7] = { dur: 5, mid: 2.6, html: doc(`
 <div class="a" data-a=".2" data-d=".7" data-m="pop" style="left:0;top:150px;width:1080px;display:flex;flex-direction:column;align-items:center"><img src="${AV}" style="width:230px;height:230px;border-radius:50%"><span style="margin-top:26px;font:700 50px ${F}">Scopri AI</span><span style="margin-top:6px;font:400 36px ${F};color:${GR}">@scopri__ai</span></div>
 <div class="a" style="left:0;top:560px;width:1080px;display:flex;flex-direction:column;align-items:center">
  <div data-a=".9" data-d=".7" style="width:940px;text-align:center;text-wrap:balance;font:900 70px/1.08 ${F};letter-spacing:-.5px">CONOSCI CHI USA <b class="hl">CLAUDE AL PC</b>?</div>
  <div data-a="1.8" data-d=".6" data-m="pop" style="margin-top:52px;background:${AC};color:#0B0E22;border-radius:999px;padding:24px 56px;font:800 44px ${F}">📩 Mandalo a chi usa Claude al PC</div></div>
 <div class="a" data-a="2.6" data-d=".5" data-m="fill" style="left:240px;top:1098px;width:600px;height:2px;background:rgba(255,255,255,.25)"></div>
 <div class="a" data-a="2.6" data-d=".6" style="left:40px;top:1132px;width:1000px;text-align:center;font:600 34px/1.2 ${F}">🔔 Seguici per non perdere le prossime notizie</div>`) };

rmSync(tmp, { recursive: true, force: true }); mkdirSync(tmp, { recursive: true });
const b = await pw.chromium.launch();
for (const n of Object.keys(slide).map(Number)) {
  if (solo.length && !solo.includes(n)) continue;
  const s = slide[n], nn = String(n).padStart(2, '0');
  const f = path.join(tmp, `s${nn}.html`); writeFileSync(f, s.html);
  const p = await b.newPage({ viewport: { width: 1080, height: 1350 } });
  await p.goto(pathToFileURL(f).href, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  // controllo righe
  const over = await p.evaluate(() => [...document.querySelectorAll('.riga')].filter(e => e.scrollWidth > 965).map(e => e.textContent));
  if (over.length) console.log(`ATTENZIONE slide ${n}: righe troppo larghe`, over);
  const dir = path.join(tmp, nn); mkdirSync(dir);
  const N = Math.round(s.dur * FPS);
  for (let i = 0; i < N; i++) { await p.evaluate((t) => window.setT(t), i / FPS); await p.screenshot({ path: path.join(dir, `f${String(i).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 94 }); }
  await p.evaluate((t) => window.setT(t), s.dur + 5); await p.screenshot({ path: path.join(out, `slide-${nn}.png`) });
  await p.evaluate((t) => window.setT(t), s.mid); await p.screenshot({ path: path.join(out, `controllo-${nn}.jpg`), type: 'jpeg', quality: 90 });
  await p.close();
  // 0,5 s di fermo sul finale, poi MP4 senza audio
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%04d.jpg'), '-vf', `tpad=stop_mode=clone:stop_duration=0.5,format=yuv420p`, '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-movflags', '+faststart', '-an', path.join(out, `slide-${nn}.mp4`)]);
  if (r.status) console.log(r.stderr.toString());
  console.log('slide', n, 'ok');
}
await b.close();
rmSync(tmp, { recursive: true, force: true });
