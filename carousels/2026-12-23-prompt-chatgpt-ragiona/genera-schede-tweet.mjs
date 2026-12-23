// Versione tweet: disegna le immagini che strumenti/tweet.py mette nelle slide (fondo nero, Google Sans Flex).
//   media/tweet-prompt-01.png … -10.png  una scheda per prompt, 1080×900 a doppia definizione, per "finestra": "alta" (da prompts.json)
//   media/tweet-copertina-a.png          foto vera + logo di ChatGPT, 1080×900
//   media/tweet-copertina-b.png          riquadro di una chat con «Fammi un piano» barrato
//   media/tweet-copertina-c.png          chat in cui è l'AI a fare le domande
// Uso (dalla cartella del carosello): node genera-schede-tweet.mjs [solo un nome, es. prompt-01]
import puppeteer from 'puppeteer-core';
import { readFile, writeFile, unlink } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const P = JSON.parse(await readFile(path.join(here, 'prompts.json'), 'utf8'));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
// le ultime due parole restano insieme: nessuna parola sola sull'ultima riga
const lega = s => s.replace(/ (\S+)$/, '\u00A0$1');
const ph = s => esc(s).replace(/\[([^\]]+)\]/g, (_, x) => `<b class="ph">[${x.replace(/ /g, '\u00A0')}]</b>`);
const I = {
  x: '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  su: '<svg viewBox="0 0 24 24"><path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/></svg>',
  piu: '<svg viewBox="0 0 24 24"><path d="M12 5v14M5 12h14"/></svg>',
  mic: '<svg viewBox="0 0 24 24"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/></svg>',
};
const logo = (await readFile(path.join(here, 'media/chatgpt-logo-commons.svg'), 'utf8')).replace(/<path d="M1 578[^>]*\/>/, '').replace('<svg ', '<svg class="gpt" ');

const foto = pathToFileURL(path.join(here, 'media/altman-ted.jpg')).href;
const css = `
html,body{margin:0;width:1080px;height:900px;background:#000;overflow:hidden;-webkit-font-smoothing:antialiased;font-family:'Google Sans Flex','Noto Color Emoji',sans-serif;color:#fff}
svg{fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.gpt{fill:#fff;stroke:none}
.col{position:absolute;inset:42px 60px 0;display:flex;flex-direction:column}
.no{display:flex;align-items:center;gap:20px;color:#A6ABB0;font:500 42px/1.2 'Google Sans Flex';letter-spacing:-.2px}
.no .x{flex:none;width:54px;height:54px;border-radius:50%;background:#26282D;display:grid;place-items:center;color:#D5D8DC}
.no .x svg{width:28px;height:28px;stroke-width:3.2}
.box{margin-top:34px;background:#F7F7FA;color:#0A0A0D;border-radius:44px;padding:44px 46px 34px}
.box p{margin:0;font:500 49px/1.32 'Google Sans Flex';letter-spacing:-.6px;text-wrap:pretty}
.ph{font-weight:700;color:#2340FF;background:rgba(35,64,255,.10);border-radius:10px;padding:1px 8px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.bar{display:flex;align-items:center;gap:26px;margin-top:30px;color:#8A8A94}
.bar svg{width:38px;height:38px;stroke-width:2}
.bar .send{margin-left:auto;width:70px;height:70px;border-radius:50%;background:#2340FF;color:#fff;display:grid;place-items:center}
.bar .send svg{width:36px;height:36px;stroke-width:2.8}
.uso{margin-top:34px;font:400 35px/1.35 'Google Sans Flex';color:#B7BBC0;letter-spacing:-.25px;text-wrap:pretty}
.uso b{color:#8FA3FF;font-weight:700}
/* copertine */
.foto{position:absolute;inset:0;background:url('${foto}') no-repeat;background-size:1990px auto;background-position:-232px -8px}
.app{position:absolute;left:92px;top:150px;width:330px;height:330px;border-radius:78px;background:#000;display:grid;place-items:center;transform:rotate(-7deg);box-shadow:0 0 0 5px rgba(255,255,255,.95),0 40px 90px rgba(0,0,0,.55)}
.app svg{width:300px;height:300px}
.luce{position:absolute;inset:0;background:radial-gradient(64% 50% at 50% 47%,rgba(35,64,255,.60) 0%,rgba(35,64,255,.16) 58%,transparent 82%),#000}
.riga{position:absolute;display:flex;align-items:center;gap:32px;background:#F7F7FA;color:#0A0A0D;border-radius:90px;padding:36px 40px 36px 62px;font:600 78px/1.1 'Google Sans Flex';letter-spacing:-1.8px;box-shadow:0 34px 80px rgba(0,0,0,.5);white-space:nowrap}
.riga s{text-decoration-thickness:7px;text-decoration-color:#2340FF}
.riga .no2{width:92px;height:92px;border-radius:50%;background:#2340FF;color:#fff;display:grid;place-items:center}
.riga .no2 svg{width:50px;height:50px;stroke-width:3.4}
.b{position:absolute;box-sizing:border-box;border-radius:50px;padding:34px 44px 36px;font:500 52px/1.22 'Google Sans Flex';letter-spacing:-.8px;box-shadow:0 26px 60px rgba(0,0,0,.4)}
.b i{display:block;font:700 26px/1 'Google Sans Flex';letter-spacing:.06em;margin-bottom:14px;color:#2340FF}
.tu i{color:#C9D0FF}
.ai{background:#F7F7FA;color:#0A0A0D;border-bottom-left-radius:12px}
.tu{background:#2340FF;color:#fff;border-bottom-right-radius:12px}
.ai b,.tu b{font-weight:700}
`;
const doc = body => `<!doctype html><html lang="it"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400;500;600;700;800;900&display=block" rel="stylesheet"><style>${css}</style></head><body>${body}</body></html>`;
const barra = `<div class="bar">${I.piu}<span style="margin-left:auto;display:flex">${I.mic}</span><span class="send" style="margin-left:0">${I.su}</span></div>`;

const pagine = P.map((p, i) => [`tweet-prompt-${String(i + 1).padStart(2, '0')}.png`, doc(`<div class="col">
  <div class="no"><span class="x">${I.x}</span><span>Invece di «${esc(p.invece)}»</span></div>
  <div class="box"><p>${ph(lega(p.prompt))}</p>${barra}</div>
  <div class="uso"><b>Usalo per:</b> ${esc(lega(p.usalo))}</div></div>`)]);

pagine.push(['tweet-copertina-a.png', doc(`<div class="foto"></div><div class="app">${logo}</div>`)]);
pagine.push(['tweet-copertina-b.png', doc(`<div class="luce"></div>` + [['Dammi un consiglio', 54, 104, -3], ['Fammi un piano', 268, 342, 2.5], ['Dammi delle idee', 88, 576, -2]]
  .map(([t, x, y, r]) => `<div class="riga" style="left:${x}px;top:${y}px;transform:rotate(${r}deg)"><s>${t}</s><span class="no2">${I.x}</span></div>`).join(''))]);
pagine.push(['tweet-copertina-c.png', doc(`<div class="luce"></div>
  <div class="b ai" style="left:60px;top:84px;width:830px"><i>AI</i>Prima di risponderti: <b>che lavoro fai adesso?</b></div>
  <div class="b tu" style="right:60px;top:340px"><i>TU</i>La commessa, da 12 anni</div>
  <div class="b ai" style="left:60px;top:536px;width:850px"><i>AI</i>E cosa vuoi cambiare per primo: <b>orari, stipendio o mansioni?</b></div>`)]);

const solo = process.argv[2];
const executablePath = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium', '/usr/bin/google-chrome'].filter(Boolean).find(p => existsSync(p));
const browser = await puppeteer.launch({ executablePath, headless: true, args: process.getuid?.() === 0 ? ['--no-sandbox'] : [] });
try {
  await Promise.all(pagine.filter(([n]) => !solo || n.includes(solo)).map(async ([name, html]) => {
    const tmp = path.join(here, `_${name}.html`);
    await writeFile(tmp, html);
    const pg = await browser.newPage();
    await pg.setViewport({ width: 1080, height: 900, deviceScaleFactor: 2 });
    await pg.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle0' });
    await pg.evaluate(async () => { await document.fonts.load("500 40px 'Google Sans Flex'", 'Aàè'); await document.fonts.ready; });
    if (!await pg.evaluate(() => document.fonts.check("500 40px 'Google Sans Flex'", 'Aàè'))) throw new Error('Google Sans Flex non caricato');
    const h = await pg.evaluate(() => { const r = [...document.querySelectorAll('.col > *')].map(e => e.getBoundingClientRect()); return r.length ? r.at(-1).bottom - r[0].top : 0; });
    if (h > 884) console.error(`${name}: troppo alta (${Math.round(h)} px)`);
    await pg.screenshot({ path: path.join(here, 'media', name) });
    await pg.close(); await unlink(tmp);
    console.log('media/' + name, Math.round(h));
  }));
} finally { await browser.close(); }
