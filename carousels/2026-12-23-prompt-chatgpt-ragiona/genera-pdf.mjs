// Genera pubblicazione/10-prompt-chatgpt.pdf da prompts.json: pagine alte e strette, leggibili dal telefono, testo copiabile.
// Uso (dalla cartella del carosello): node genera-pdf.mjs
import puppeteer from 'puppeteer-core';
import { readFile, writeFile, mkdir, unlink } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

const here = path.dirname(fileURLToPath(import.meta.url));
const P = JSON.parse(await readFile(path.join(here, 'prompts.json'), 'utf8'));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const ph = s => esc(s).replace(/\[([^\]]+)\]/g, '<span class="ph">[$1]</span>');
const tit = s => esc(s).replace(/\*([^*]+)\*/, '<span>$1</span>');
const scheda = (p, i) => `<div class="p">
  <h2><b>${i + 1}</b>${tit(p.titolo)}</h2>
  <div class="no">Invece di «${esc(p.invece)}»</div>
  <div class="box">${ph(p.prompt)}</div>
  <div class="es"><b>Esempio.</b> ${p.esempio.map(([k, v]) => `[${esc(k)}] → ${esc(v)}`).join('<br>')}</div>
</div>`;
let pagine = '';
for (let k = 0; k < P.length; k += 2) pagine += `<section class="pg">${scheda(P[k], k)}${scheda(P[k + 1], k + 1)}</section>`;

const html = `<!doctype html><html lang="it"><head><meta charset="utf-8"><title>10 prompt per far ragionare ChatGPT con te · Scopri AI</title>
<link href="https://fonts.googleapis.com/css2?family=Google+Sans+Flex:wght@400;500;600;700;800&display=block" rel="stylesheet">
<style>
@page{size:416px 740px;margin:0}
*{box-sizing:border-box}
body{margin:0;font:400 11pt/1.42 'Google Sans Flex',sans-serif;color:#121218;-webkit-print-color-adjust:exact;print-color-adjust:exact}
.pg,.cop,.fine{width:416px;height:740px;page-break-after:always;overflow:hidden;position:relative}
.fine{page-break-after:auto}
.cop{background:#0A0A0D radial-gradient(75% 45% at 78% 72%,rgba(35,64,255,.6),transparent 72%);color:#fff;padding:14mm 11mm 12mm;display:flex;flex-direction:column}
.cop img,.fine img{height:10mm;width:auto;align-self:flex-start}
.cop .k{margin-top:26mm;color:#A1A1AC;font-size:13pt}
.cop h1{margin:3mm 0 0;font:700 32pt/1.06 'Google Sans Flex';letter-spacing:-.035em}
.cop h1 span{color:#8FA3FF}
.come{margin-top:auto;border-top:1px solid rgba(255,255,255,.18);padding-top:5mm;font-size:10.5pt;line-height:1.5;color:#D0D0D8}
.come b{color:#fff}
.come p{margin:0 0 2mm}
.pg{background:#F2F2F5;padding:10mm 8mm 8mm;display:flex;flex-direction:column;gap:9mm}
.p h2{margin:0;font:700 16pt/1.15 'Google Sans Flex';letter-spacing:-.02em}
.p h2 b{display:inline-block;min-width:8mm;color:#2340FF}
.p h2 span{color:#2340FF}
.no{margin:1.2mm 0 2.6mm;color:#6A6A75;font-size:10.5pt}
.box{background:#fff;border-radius:5mm;padding:5mm 5.5mm;font:500 12.8pt/1.42 'Google Sans Flex';text-wrap:pretty}
.ph{color:#2340FF;font-weight:700;white-space:nowrap}
.es{text-wrap:pretty;margin:2.6mm 1mm 0;font-size:9.8pt;line-height:1.45;color:#55555F}
.es b{color:#121218}
.fine{background:#0A0A0D radial-gradient(70% 40% at 50% 22%,rgba(35,64,255,.5),transparent 72%);color:#fff;padding:22mm 11mm 14mm;display:flex;flex-direction:column}
.fine h2{margin:14mm 0 6mm;font:700 21pt/1.12 'Google Sans Flex';letter-spacing:-.03em}
.fine h2 span{color:#8FA3FF}
.fine ol{margin:0;padding:0;list-style:none;font-size:11.5pt;line-height:1.45;color:#D0D0D8;text-wrap:pretty}
.fine li{padding:4mm 0;border-top:1px solid rgba(255,255,255,.16)}
.fine li b{display:block;color:#fff;font-size:12.5pt}
.fine .segui{margin-top:auto;font:600 13pt/1.4 'Google Sans Flex'}
.fine .segui small{display:block;font-weight:400;font-size:10.5pt;color:#A1A1AC}
</style></head><body>
<section class="cop"><img src="brand/scopri-ai-logo-negativo.png" alt="Scopri AI">
  <div class="k">ChatGPT non è Google</div>
  <h1>10 prompt per farlo <span>ragionare</span> con te</h1>
  <div class="come"><p><b>Come si usano.</b> Tieni premuto sul prompt, copialo e incollalo nella chat. Poi cambia le parti tra <b>[PARENTESI]</b>: sotto ogni prompt trovi un esempio.</p>
  <p>Vanno bene anche con Gemini e Claude.</p></div></section>
${pagine}
<section class="fine"><img src="brand/scopri-ai-logo-negativo.png" alt="Scopri AI">
  <h2>Tre cose da <span>ricordare</span></h2>
  <ol><li><b>Racconta la tua situazione.</b> Chi sei, cosa hai già provato, quanto puoi spendere: più cose sa, meno la risposta è generica.</li>
  <li><b>Niente dati personali.</b> Togli nomi, indirizzi, IBAN e codice fiscale prima di incollare un testo.</li>
  <li><b>Controlla sempre.</b> L'AI può sbagliare: su soldi, salute e contratti chiedi a chi se ne intende.</li></ol>
  <div class="segui">Ti è servito? Seguici: @scopri__ai<small>Ogni giorno l'AI che funziona davvero.</small></div></section>
</body></html>`;

const tmp = path.join(here, '_pdf.html');
await writeFile(tmp, html);
await mkdir(path.join(here, 'pubblicazione'), { recursive: true });
const executablePath = [process.env.CHROME_PATH, '/opt/pw-browsers/chromium', '/usr/bin/google-chrome'].filter(Boolean).find(p => existsSync(p));
const browser = await puppeteer.launch({ executablePath, headless: true, args: process.getuid?.() === 0 ? ['--no-sandbox'] : [] });
try {
  const page = await browser.newPage();
  await page.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle0' });
  await page.evaluate(() => document.fonts.ready);
  if (!await page.evaluate(() => document.fonts.check("600 20px 'Google Sans Flex'", 'Aàè'))) throw new Error('Google Sans Flex non caricato');
  const fuori = await page.evaluate(() => [...document.querySelectorAll('section')].map((s, i) => [i + 1, s.scrollHeight - s.clientHeight]).filter(([, d]) => d > 1));
  if (fuori.length) throw new Error('Pagine troppo piene (pagina, px): ' + JSON.stringify(fuori));
  await page.pdf({ path: path.join(here, 'pubblicazione', '10-prompt-chatgpt.pdf'), printBackground: true, preferCSSPageSize: true });
  console.log('pubblicazione/10-prompt-chatgpt.pdf');
} finally { await browser.close(); await unlink(tmp); }
