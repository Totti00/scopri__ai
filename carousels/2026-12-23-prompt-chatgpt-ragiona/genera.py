# Genera index.html (copertina A, 10 slide prompt, chiusura) e copertine.html (copertine B e C).
# I testi dei prompt vengono solo da prompts.json. Uso, dalla cartella del carosello:
#   python3 genera.py && npm run export && node export-copertine.mjs
import json, re, html, pathlib

here = pathlib.Path(__file__).parent
P = json.loads((here / 'prompts.json').read_text())
esc = lambda s: html.escape(s, quote=False)


def tieni(s):
    """Ultime due parole insieme: niente parola sola sull'ultima riga."""
    i = s.rfind(' ')
    return s[:i] + '\u00a0' + s[i + 1:] if i > 0 else s


def ph(s):
    s = tieni(esc(s))
    return re.sub(r'\[([^\]]+)\]', lambda m: f'<span class="ph">[{m.group(1)}]</span>', s)


# copertina D, poi prompt L/A/D a rotazione, chiusura D (accento mai su due slide vicine)
MODES = ['light', 'accent', 'dark', 'light', 'accent', 'dark', 'light', 'accent', 'dark', 'light']
SEND = '<span class="send"><svg viewBox="0 0 24 24"><path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/></svg></span>'


def prompt_slide(i, p):
    prima, chiave = re.match(r'(.*?)\s*\*(.+)\*$', p['titolo']).groups()
    mode = MODES[i]
    atmosfera = '<div class="layer dots"></div>' if mode == 'light' else '<div class="glow" data-for=".pcard"></div>'
    return f'''
<!-- ============ {i + 1}. {prima} {chiave} · {mode.upper()} ============ -->
<div class="slot"><section class="slide mode-{mode}">
  <div class="layer bg"></div>
  {atmosfera}
  <div class="pill invece qa-text">Invece di <span class="pigra">«{esc(p['invece'])}»</span></div>
  <div class="stack prompt">
    <h2 class="h2 qa-text" data-lines="2">{i + 1}. {esc(prima)}<br><span class="em">{esc(chiave)}</span></h2>
    <div class="pcard card qa-text">
      <p>{ph(p['prompt'])}</p>
      <div class="barra"><span class="ui-meta">Copia e incolla</span>{SEND}</div>
    </div>
    <p class="usalo qa-text" data-lines="1"><b>Usalo per:</b> {esc(p['usalo'])}</p>
  </div>
</section></div>'''


COVER_A = '''<div class="slot"><section class="slide mode-dark cv-a">
  <div class="layer bg"></div>
  <div class="img-box cover-photo" style="background-image:url(media/altman-ted.jpg)"></div>
  <div class="cover-fade"></div>
  <div class="gpt"><img src="media/chatgpt-bianco.svg" alt="ChatGPT"></div>
  <p class="kicker qa-text" style="top:216px" data-lines="1">ChatGPT non è Google</p>
  <h2 class="txt display qa-text ta" data-lines="2">10 prompt per farlo<br><span class="em">ragionare</span> con te</h2>
</section></div>'''

COVER_B = f'''<div class="slot"><section class="slide mode-dark">
  <div class="layer bg"></div>
  <div class="layer rings" style="--rx:540px;--ry:830px"></div>
  <div class="glow" data-for=".scrivi"></div>
  <p class="kicker qa-text" style="top:216px" data-lines="1">10 prompt da copiare</p>
  <h2 class="txt display qa-text tb" data-lines="2">Smetti di scrivere<br><span class="em">«fammi un piano»</span></h2>
  <div class="card abs scrivi qa-text">
    <span class="ui-meta">Nuovo messaggio</span>
    <p class="pigro"><span><s>Fammi un<br>piano</s><i></i></span></p>
    <div class="riga"><span class="piu">+</span>{SEND}</div>
  </div>
</section></div>'''

COVER_C = '''<div class="slot"><section class="slide mode-dark">
  <div class="layer bg"></div>
  <div class="layer rings" style="--rx:540px;--ry:830px"></div>
  <div class="glow" data-for=".chat"></div>
  <p class="kicker qa-text" style="top:216px" data-lines="1">10 prompt per ChatGPT</p>
  <h2 class="txt display qa-text tc" data-lines="2">Smetti di fare domande:<br><span class="em">fattele fare</span></h2>
  <div class="card abs chat qa-text">
    <div class="msg ai"><small>AI</small>Prima di risponderti: che lavoro fai adesso?</div>
    <div class="msg me"><small>Tu</small>La commessa, da&nbsp;12&nbsp;anni</div>
    <div class="msg ai"><small>AI</small>E cosa vuoi cambiare per primo: orari, stipendio o&nbsp;mansioni?</div>
  </div>
</section></div>'''

CSS = '''
/* ===== Slide prompt ===== */
.pill.invece{font-size:27px;letter-spacing:.06em;gap:14px}
.pill.invece .pigra{opacity:.65;margin-left:-4px}
.stack.prompt{top:262px}
.stack.prompt .h2{font-size:80px;line-height:1.1}
.pcard{margin-top:40px;font-size:46px;line-height:1.34;padding:40px 44px 30px}
.pcard .ph{font-weight:500;padding:0 .04em}
.pcard .barra{display:flex;align-items:center;justify-content:space-between;margin-top:22px}
.send{width:60px;height:60px;border-radius:50%;background:var(--accent-500);display:grid;place-items:center;flex:none}
.send svg{width:28px;height:28px;fill:none;stroke:#fff;stroke-width:2.6;stroke-linecap:round;stroke-linejoin:round}
.usalo{margin-top:30px;font:400 29px/1.3 var(--font-primary);letter-spacing:-.008em;color:var(--body)}
.usalo b{font-weight:600;color:var(--tp)}
/* ===== Copertine ===== */
.cv-a .thread{z-index:7}   /* la linea corta resta sopra la foto */
.ta,.tb,.tc{left:96px;top:278px;width:888px}
.ta{font-size:96px;line-height:1.17}
.tb{font-size:98px;line-height:1.16}
.tc{font-size:78px;line-height:1.14}
.cover-photo{left:0;top:490px;width:1080px;height:860px;border-radius:0;box-shadow:none;background-size:1966px auto;background-position:-487px -24px}
.cover-fade{position:absolute;left:0;top:490px;width:1080px;height:130px;z-index:6;background:linear-gradient(#0A0A0D,rgba(10,10,13,0))}
.gpt{position:absolute;left:716px;top:700px;width:280px;height:280px;border-radius:50%;background:#0A0A0D;border:6px solid #fff;display:grid;place-items:center;z-index:7;box-shadow:0 30px 70px -10px rgba(0,0,0,.6)}
.gpt img{width:190px;height:190px;display:block}
.card.scrivi{left:96px;top:540px;width:888px;height:570px;padding:40px 44px;display:flex;flex-direction:column}
.scrivi .pigro{flex:1;display:flex;align-items:center;font:600 138px/1.08 var(--font-primary);letter-spacing:-.035em;color:var(--snow)}
.scrivi .pigro s{text-decoration-color:var(--accent-500);text-decoration-thickness:14px}
.scrivi .pigro i{display:inline-block;width:8px;height:130px;background:var(--accent-300);margin-left:18px;vertical-align:-20px}
.scrivi .riga{display:flex;align-items:center;justify-content:space-between}
.scrivi .piu{font:300 60px/1 var(--font-primary);color:var(--gray-400)}
.scrivi .send{width:88px;height:88px}.scrivi .send svg{width:40px;height:40px}
.card.chat{left:96px;top:496px;width:888px;padding:26px 30px;display:flex;flex-direction:column;gap:18px}
.chat .msg{padding:20px 30px 22px;border-radius:30px;font:400 40px/1.26 var(--font-primary);color:var(--snow);text-wrap:pretty}
.chat .msg small{display:block;font:600 24px/1 var(--font-primary);letter-spacing:.08em;text-transform:uppercase;color:var(--accent-300);margin-bottom:10px}
.chat .ai{align-self:flex-start;width:700px;background:rgba(255,255,255,.08);border-bottom-left-radius:8px}
.chat .me{align-self:flex-end;background:var(--accent-500);border-bottom-right-radius:8px}
.chat .me small{color:#fff}
/* ===== Chiusura ===== */
.apill{font-size:36px}
.apill .hl{background:#fff;color:var(--accent-700);border-radius:14px;padding:6px 10px;margin:0 -4px}
'''

page = (here / 'index.html').read_text()
head = page[:page.index('<main class="deck" id="deck">')]
a, b = head.index('/* ===== Slide-specific CSS'), head.index('</style>')
head = head[:a] + '/* ===== Slide-specific CSS for this carousel goes here (generato da genera.py) ===== */' + CSS + head[b:]

closing = '''
<!-- ============ Chiusura · DARK ============ -->
<div class="slot"><section class="slide mode-dark">
  <div class="layer bg"></div>
  <div class="layer rings" style="--rx:540px;--ry:300px"></div>
  <div class="glow" style="left:540px;top:290px"></div>
  <div class="logo-full qa-text" data-logo></div>
  <div class="cstack">
    <h2 class="h1 qa-text" style="max-width:880px" data-lines="2">Vuoi i 10 prompt<br><span class="em">in PDF?</span></h2>
    <div class="actions"><span class="apill qa-text"><svg viewBox="0 0 24 24"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.4-4.9A8 8 0 1 1 21 12z"/></svg>Commenta <span class="hl">«RAGIONA»</span> e ti mando il PDF</span></div>
    <p class="follow qa-text" data-lines="1"></p>
  </div>
</section></div>
</main>

<script>
window.CAROUSEL = {
  title: 'ChatGPT non è Google: 10 prompt per farlo ragionare',
  format: 'static',
  tipo: 'prompt',
  seams:  [1150, 1150, 1150, 1150, 1150, 1150, 1150, 1150, 1150, 1150, 1150],
  routes: ['start', 'straight', 'straight', 'straight', 'straight', 'straight', 'straight', 'straight', 'straight', 'straight', 'straight', 'end'],
  threadEndX: 48,
};
</script>
<script src="engine/carousel.js"></script>
</body>
</html>
'''

slides = ''.join(prompt_slide(i, p) for i, p in enumerate(P))
(here / 'index.html').write_text(head + '<main class="deck" id="deck">\n<!--COVER-START-->\n' + COVER_A + '\n<!--COVER-END-->\n' + slides + closing)
(here / 'copertine.html').write_text('<!--VARIANT b-->\n' + COVER_B + '\n<!--VARIANT c-->\n' + COVER_C + '\n')
print('index.html:', len(P), 'prompt + copertina e chiusura; copertine.html: b, c')
