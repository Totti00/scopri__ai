// Genera ../pubblicazione/10-zoom-infinito.pdf da testi.json: pagine alte e strette, leggibili dal telefono, testo copiabile.
// Uso: NODE_PATH=/opt/node22/lib/node_modules node genera-pdf.cjs [cartella-anteprime]
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const { pathToFileURL } = require('url');
const T = JSON.parse(fs.readFileSync(path.join(__dirname, 'testi.json'), 'utf8'));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const ph = s => esc(s).replace(/\[([^\]]+)\]/g, '<span class="ph">[$1]</span>').replace(/\n/g, '<br>');
const GATTO = fs.readFileSync(path.join(__dirname, '..', 'prompt-immagini', 'A1-gatto-luna.txt'), 'utf8').trim();
const html = `<!doctype html><html lang="it"><head><meta charset="utf-8"><title>Fai il tuo zoom infinito · Scopri AI</title><style>
@font-face{font-family:G;src:url(../fonts/gsf-latin.woff2);font-weight:100 1000}
@font-face{font-family:G;src:url(../fonts/gsf-latin-ext.woff2);font-weight:100 1000;unicode-range:U+0100-02BA,U+02BD-02C5,U+1E00-1E9F}
@page{size:416px 740px;margin:0}*{box-sizing:border-box}
body{margin:0;font:400 11pt/1.42 G,sans-serif;color:#121218;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{width:416px;height:740px;page-break-after:always;overflow:hidden;position:relative}section:last-child{page-break-after:auto}
.cop{color:#fff;background:#0716a8}.cop>img.f{position:absolute;left:0;top:0;width:416px;height:740px;object-fit:cover;object-position:50% 60%}
.cop:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(6,14,120,.55) 0,rgba(6,14,120,0) 22%,rgba(5,9,50,0) 44%,rgba(5,7,30,.93) 74%,#05071c 100%)}
.cop>div{position:absolute;z-index:2;left:30px;right:30px}.cop .l{top:30px}.cop .l img{height:36px}
.cop .t{bottom:34px}.cop h1{margin:0;font:750 34pt/1.02 G;letter-spacing:-.035em}.cop h1 b{display:inline-block;background:#2340FF;border-radius:9px;padding:1px 11px 5px;margin-left:-3px;font-weight:750}
.cop .s{margin:14px 0 0;font-size:13pt;line-height:1.35;color:#E3E5F5}.cop .c{margin-top:18px;border-top:1px solid rgba(255,255,255,.25);padding-top:13px;font-size:10.3pt;line-height:1.45;color:#C9CCE4}.cop .c b{color:#fff}
.pg{background:#F2F2F5;padding:32px 28px 24px;display:flex;flex-direction:column}
.k{font:650 10.5pt/1 G;color:#2340FF}.pg h2{margin:7px 0 9px;font:750 21pt/1.08 G;letter-spacing:-.028em}
.pg p{margin:0 0 11px;font-size:11pt;line-height:1.45;color:#3a3a44;text-wrap:pretty}.pg p b{color:#121218}
.box{background:#fff;border-radius:18px;padding:17px 18px;font:480 11pt/1.43 G;color:#121218}.ph{color:#2340FF;font-weight:700}
.nota{margin-top:auto;font-size:9.6pt;line-height:1.42;color:#5b5b66;text-wrap:pretty}.nota b{color:#121218}
.str{display:flex;gap:5px;margin:4px 0 16px}.str img{width:68px;height:121px;border-radius:9px;object-fit:cover}
ol.s{margin:0;padding:0;list-style:none;counter-reset:a}ol.s li{counter-increment:a;position:relative;padding:12px 0 12px 40px;border-top:1px solid #d6d6de;font-size:10.8pt;line-height:1.42;color:#3a3a44}
ol.s li:before{content:counter(a);position:absolute;left:0;top:12px;width:26px;height:26px;border-radius:50%;background:#2340FF;color:#fff;font:700 10.5pt/26px G;text-align:center}ol.s b{color:#121218}
.id{background:#fff;border-radius:14px;padding:11px 15px;margin-bottom:8px}.id b{display:block;font:700 12pt/1.25 G}.id span{font-size:10.3pt;color:#4a4a55;line-height:1.35}.id em{font-style:normal;color:#2340FF;font-weight:650}
.fx{margin-bottom:9px}.fx b{display:block;font:700 11.3pt/1.3 G;margin-bottom:4px}.fx .box{padding:9px 14px;font-size:10.1pt;line-height:1.38;border-radius:14px}
.es{margin-top:auto;display:flex;gap:14px;align-items:center;font-size:9.8pt;line-height:1.4;color:#4a4a55}.es img{width:92px;height:161px;border-radius:12px;object-fit:cover}.es b{color:#121218}.en .ph{font-weight:600}
.lungo{font-size:8.5pt;line-height:1.4;font-weight:430}
.fine{background:#0A0A0D radial-gradient(85% 48% at 50% 8%,rgba(35,64,255,.62),transparent 74%);color:#fff;padding:38px 30px 36px;display:flex;flex-direction:column}
.fine>img{height:36px;align-self:flex-start}.fine h2{margin:42px 0 14px;font:750 24pt/1.08 G;letter-spacing:-.03em}
.fine ol{margin:0;padding:0;list-style:none}.fine li{padding:14px 0;border-top:1px solid rgba(255,255,255,.18);font-size:11.3pt;line-height:1.45;color:#CFCFDA;text-wrap:pretty}.fine li b{display:block;color:#fff;font-size:12.6pt}
.segui{margin-top:auto;font:700 15pt/1.35 G}.segui small{display:block;font-weight:420;font-size:11pt;color:#B9BACB;margin-top:4px}
</style></head><body>
<section class="cop"><img class="f" src="img/gatto.jpg"><div class="l"><img src="../../../brand/logo/ufficiale/logo-bianco.png"></div>
<div class="t"><h1>Fai il tuo<br><b>zoom infinito</b></h1><p class="s">2 prompt e 3 passi, senza telecamera.</p>
<div class="c"><b>Come si usa.</b> Tieni premuto sul prompt, copialo e incollalo nella chat. Poi cambia le parti tra <b>[PARENTESI]</b>.</div></div></section>
<section class="pg"><div class="k">Il trucco</div><h2>Un cerchio in ogni scena</h2>
<div class="str">${[1, 2, 3, 4, 5].map(i => `<img src="img/zoom-${i}.jpg">`).join('')}</div>
<p>La camera entra nel cerchio e dentro c'è la scena dopo. Nell'ultimo cerchio torna la prima: per questo il video <b>non finisce mai</b>.</p>
<div class="k" style="margin:10px 0 9px">Cosa ti serve</div>
<ol class="s"><li><b>Un'AI che crea immagini.</b> ChatGPT, Gemini o quella che usi già.</li>
<li><b>Claude</b>, che scrive il codice e monta il video. Va bene anche il piano gratuito.</li>
<li><b>Un interruttore acceso.</b> In Claude apri Impostazioni, poi Funzionalità, e controlla che «Esecuzione del codice e creazione di file» sia attivo. In alcune versioni si chiama «Creare e modificare file».</li></ol></section>
<section class="pg"><div class="k">Passo 1</div><h2>Crea 3 immagini</h2><p>Usa lo stesso prompt tre volte: cambia personaggio, cerchio e luogo.</p>
<div class="box" style="font-size:10.3pt;line-height:1.38;padding:14px 16px">${ph(T.prompt1)}</div><div class="es"><img src="img/volpe.jpg"><div><b>La nostra volpe.</b> È uscita così con la versione inglese, due pagine più avanti.<br><br><b>Il cerchio è tutto.</b> Se esce ovale, storto o coperto, rifai l'immagine prima di passare al video.</div></div></section>
<section class="pg"><div class="k">Passo 1</div><h2>Sei idee pronte</h2><p>Metti queste parole al posto delle [PARENTESI].</p>
${T.idee.map(([a, b, c]) => `<div class="id"><b>${esc(a)}</b><span>Cerchio: <em>${esc(b)}</em><br>Dove: ${esc(c)}</span></div>`).join('')}</section>
<section class="pg"><div class="k">Passo 1</div><h2>Lo stesso, in inglese</h2><p style="font-size:10.4pt">Più lungo e più preciso: usalo se la tua AI capisce meglio l'inglese.</p>
<div class="box lungo en">${ph(T.prompt1_en)}</div></section>
<section class="pg"><div class="k">Passo 2</div><h2>Fai il video</h2><p>Apri Claude, allega le 3 immagini e incolla questo.</p>
<div class="box" style="font-size:9.9pt;line-height:1.4;padding:15px 17px">${ph(T.prompt2)}</div></section>
<section class="pg"><div class="k">Passo 3</div><h2>Correggi quello che non va</h2><p style="margin-bottom:6px">A noi è uscito così, al primo colpo:</p>
<div class="str" style="margin-bottom:12px">${[1, 2, 3, 4, 5].map(i => `<img src="img/prova-${i}.jpg">`).join('')}</div><p>Se qualcosa non ti piace, chiedi <b>una cosa per volta</b>:</p>
${T.correzioni.map(([a, b]) => `<div class="fx"><b>${esc(a)}</b><div class="box">${ph(b)}</div></div>`).join('')}
<div class="nota">In quest'ultimo caso il video lo ottieni registrando lo schermo.</div></section>
<section class="pg"><div class="k">In più</div><h2>Il prompt vero del gatto</h2><p style="font-size:10.2pt">È quello della prima scena, in inglese. Il «robot» era un'altra immagine, allegata insieme al prompt.</p>
<div class="box lungo">${esc(GATTO).replace(/\n+/g, '<br><br>')}</div></section>
<section class="fine"><img src="../../../brand/logo/ufficiale/logo-bianco.png"><h2>Prima di pubblicarlo</h2>
<ol><li><b>Aggiungi un titolo corto.</b> Poche parole, in alto, dove hai lasciato lo spazio vuoto.</li>
<li><b>Non mettere una fine.</b> Se il video ricomincia da solo, la gente lo guarda più volte.</li>
<li><b>Dillo che è AI.</b> Se le immagini sembrano foto vere, attiva l'etichetta «Info sull'AI» di Instagram.</li></ol>
<div class="segui">Taggaci, vogliamo vederlo: @scopri__ai<small>Ogni giorno l'AI che funziona davvero.</small></div></section></body></html>`;
(async () => {
  const tmp = path.join(__dirname, '_kit.html'); fs.writeFileSync(tmp, html); const out = path.join(__dirname, '..', 'pubblicazione'); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 416, height: 740 }, deviceScaleFactor: 1.5 });
  await p.goto(pathToFileURL(tmp).href, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
  const fuori = await p.evaluate(() => [...document.querySelectorAll('section')].map((s, i) => [i + 1, s.scrollHeight - s.clientHeight]).filter(([, d]) => d > 1));
  if (fuori.length) console.log('PAGINE TROPPO PIENE (pagina, px):', JSON.stringify(fuori));
  await p.pdf({ path: path.join(out, '10-zoom-infinito.pdf'), printBackground: true, preferCSSPageSize: true });
  if (process.argv[2]) { const s = await p.$$('section'); for (let i = 0; i < s.length; i++) await s[i].screenshot({ path: path.join(process.argv[2], `p${i + 1}.png`) }); }
  await b.close(); fs.unlinkSync(tmp); console.log('ok');
})();
