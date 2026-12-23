"""Musica e suoni del video C · «Scopri…»  (Mi, 100 BPM, 6 battute): funk di carta un po' sfacciato
Si rilancia con:  python3 c.py      -> c.wav, c-effetti.wav, c-report.json   (legge ../c-manifesto/timeline.json)

Forma: qualcuno bussa, il contrabbasso cammina in punta di piedi, silenzio, poi cade il ritmo. Ogni pagina = uno stab
di ottoni sul battere e una risposta di chitarrina e fischio (il tema: Mi-Sol-La-Si). Armonia Em9 A13 C9 B7 Em9 | salita |
e il logo apre in Mi MAGGIORE: lo stesso tema, ma col sorriso."""
import sys
from synth import *
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(HERE, '..', 'c-manifesto', 'timeline.json')))
os.makedirs('/tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-audio', exist_ok=True)
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-audio'; os.makedirs(WORK, exist_ok=True)
F = TL['frames']; BT = TL['beat']; PG = TL['pages']; S = lambda f: f / FPS
SW = .29                                                                     # swing dei sedicesimi (0 = dritto, .33 = terzina)
r = rng(100); hum = lambda: float(np.clip(r.normal(0, .0025), -.006, .006)); V = lambda v: float(np.clip(v * r.normal(1, .06), .08, 1))
def Q(page, s):                                                              # pagina (fotogramma d'inizio) + sedicesimi con swing
    f0 = PG[page] if isinstance(page, str) else page; k = int(np.floor(s)); return S(f0 + s * BT / 4 + (SW * BT / 4 * .8 if k % 2 == 1 and s == k else 0))
mx = Mix(F, dict(room=make_ir((.55, .5, .32), .004, .7, 13, 7000, 9), hall=make_ir((1.7, 1.5, .8), .018, 2.0, 19, 6000)))
_sd = [5000]
def sd(): _sd[0] += 1; return _sd[0]
P = lambda bus, x, t, g, pan=0, room=-13, hall=-24: mx.put(bus, x, t, g, pan, dict(room=room, hall=hall))
CELLS = ['P1', 'P2', 'P3', 'P4', 'P5', 'storm']; KNK = TL['knocks']; LOGO = TL['logo']

# ---------------- MUSICA ----------------
# battuta 1: contrabbasso in punta di piedi + schiocchi, risponde a chi bussa
for f, m, v in ((TL['peek'], 52, .8), (TL['peek'] + 4.5 * 2, 55, .7), (TL['peek'] + 4.5 * 3 + 1, 57, .75), (KNK[-1] + 4, 58, .75), (KNK[-1] + 7.2, 59, .85)): P('bas', bass(m - 12, V(v), sd(), .2, .5), S(f) + hum(), -4, 0, -20)
for f, v in ((TL['peek'], .8), (KNK[-1] + 10 if False else TL['peek'] + 2 * BT, .0)):
    if v: P('per', snap(v, sd()), S(f) - .004, -9, .2, -10, -16)
for f, m in ((TL['peek'] + 9, 67), (TL['peek'] + 14.5, 69), (KNK[-1] + 7.2, 71)): P('mus', mute_gtr(m, .6, sd()), S(f) + hum(), -12, .3, -10, -16)
# giro di basso: (sedicesimo, semitoni dalla fondamentale, durata, forza)
ROOT = dict(P1=40, P2=45, P3=48, P4=47, P5=40, storm=45)
RIFF = dict(P1=[(0, 0, .30, 1), (3, 0, .1, .6), (4, 12, .16, .8), (6, 10, .14, .75), (7, 7, .1, .6)], P2=[(0, 0, .30, 1), (3, 0, .1, .6), (4, 7, .16, .8), (6, 9, .14, .75), (7, 2, .1, .6)],
            P3=[(0, 0, .30, 1), (2.5, 0, .1, .5), (4, 7, .16, .8), (6, 0, .14, .75), (7, -2, .1, .65)], P4=[(0, 0, .30, 1), (3, 0, .1, .6), (4, -5, .16, .85), (6, -8, .14, .8), (7, -9, .1, .7), (8, 0, .24, 1), (10, 7, .12, .8), (11, -2, .1, .75)],
            P5=[(0, 0, .30, 1), (3, 0, .1, .6), (4, 12, .16, .8), (6, 10, .12, .8), (7, 12, .12, .8)], storm=[(0, 0, .2, 1), (2, 2, .12, .95), (3, 2, .1, .9)])
for c in CELLS:
    for s, d, ln, v in RIFF[c]: P('bas', bass(ROOT[c] + d, V(v), sd(), ln + .06, 1.2, 1.2), Q(c, s) + (hum() if s else 0), -3.5, 0, -22, -40)
# stab d'ottoni + organo su ogni pagina (voci alte: si sentono dal telefono)
STAB = dict(P1=(59, 62, 66, 67), P2=(61, 64, 67, 71), P3=(58, 62, 64, 67), P4=(57, 62, 63, 66), P5=(62, 66, 67, 71), storm=(60, 64, 67, 69))
for i, c in enumerate(CELLS):
    P('mus', brass(STAB[c], .15 if i % 2 else .2, 1, sd()), Q(c, 0), -7.5, 0, -11, -17); P('mus', organ([m + 12 for m in STAB[c]], .11, .8, sd()), Q(c, 0), -16, .3, -12, -20)
    if c in ('P2', 'P4', 'P5'): P('mus', brass(STAB[c], .07, .6, sd()), Q(c, 5), -13, .1, -11, -18)
    if c == 'P4': P('mus', brass(STAB[c], .12, .8, sd()), Q(c, 8), -10.5, 0, -11, -18)            # questa pagina dura tre movimenti
# tema: chitarrina stoppata + fischio. (sedicesimo, nota, forza, durata del fischio)
TH = dict(P1=[(2, 76, .85, .1), (3, 79, .75, .1), (4, 81, .9, .16), (6, 83, 1, .3)], P2=[(2, 83, .8, .1), (3, 81, .75, .1), (4, 79, .9, .16), (6, 76, .95, .3)],
          P3=[(2, 76, .85, .1), (3, 79, .75, .1), (4, 82, .95, .16), (6, 79, .9, .3)], P4=[(2, 78, .85, .1), (3, 81, .8, .1), (4, 84, .95, .16), (6, 83, .95, .16), (7, 81, .7, .1), (9, 83, .75, .1), (10, 84, .8, .1), (11, 87, .9, .12)],
          P5=[(1, 83, .8, .1), (2, 86, .9, .12), (3, 88, 1, .28), (6, 86, .8, .12), (7, 83, .8, .12)], storm=[(1, 88, .8, 0), (2, 90, .85, 0), (3, 95, 1, 0)])
def whistle(m, d, seed):
    f = hz(m); return fade(glide(f * .93, (f, f, f * .995), d + .05, (1, .06, .02), .008 if d > .2 else 0, .09, seed, 1, lambda u: np.minimum(u / .1, 1) * np.clip((1 - u) / .25, 0, 1)), 0, .01)
def theme(t, m, v, d, k=0.):
    P('lead', mute_gtr(m - 12, v, sd(), .34, .3), t, -5.5 + k, -.28, -11, -17); P('lead', mute_gtr(m, v * .8, sd(), .3, .25), t + .002, -11 + k, -.4, -12, -18)
    if d: P('lead', whistle(m, d, sd()), t - .008, -14.5 + k, .22, -12, -13)
for c in CELLS:
    for s, m, v, d in TH[c]: theme(Q(c, s) + hum(), m, V(v), d)
# logo: Mi maggiore 6/9, poi il tema torna col Sol diesis, coda leggera che riporta a chi bussa
lg = S(LOGO); b = BT / FPS
P('mus', brass((59, 64, 66, 68, 73), .55, 1, sd()), lg, -7.5, 0, -12, -12); P('mus', organ((64, 68, 71, 73, 76), .5, .8, sd()), lg, -15, .2, -14, -14); P('bas', bass(40, 1, sd(), .75, 2.2), lg, -3, 0, -22)
for i, m in enumerate((64, 68, 71, 76, 80, 83)): P('mus', mute_gtr(m, .8, sd(), .7, .7), lg + .011 * i, -13, -.5 + .2 * i, -12, -12)
MAJ = [(TL['line'], [(0, 76, .9, .1), (1, 80, .8, .1), (2, 81, .9, .14), (3, 83, .95, .24)]), (TL['ring'][0], [(3, 85, .75, .1)]), (TL['ring'][1], [(2, 83, .75, .1), (3, 80, .75, .1)]),
       (TL['ring'][1] + BT, [(0, 81, .85, .12), (1, 80, .75, .1), (2, 78, .8, .14), (3, 76, .9, .26)]), (TL['ring'][1] + 2 * BT, [(2, 71, .6, 0), (3, 75, .6, 0)])]
for f0, ns in MAJ:
    for s, m, v, d in ns: theme(Q(f0, s) + hum(), m, V(v), d, .5)
bl = [(TL['segui'], 40, .3), (TL['line'], 45, .3), (TL['ring'][0], 45, .16), (TL['ring'][1], 40, .3), (TL['ring'][1] + BT, 42, .28), (TL['ring'][1] + 2 * BT, 47, .28)]
for f0, m, ln in bl:
    P('bas', bass(m, V(.9), sd(), ln, 1.2, 1.2), S(f0), -4, 0, -22); P('bas', bass(m + (12 if m < 45 else -5 if m > 45 else 7), V(.6), sd(), .12, .7), Q(f0, 3) + hum(), -7, 0, -22)
for f0, ms in ((TL['line'], (57, 61, 64, 68)), (TL['ring'][0], (57, 61, 64, 66)), (TL['ring'][1], (59, 64, 66, 68)), (TL['ring'][1] + BT, (57, 61, 64, 66)), (TL['ring'][1] + 2 * BT, (57, 61, 63, 66))): P('mus', organ([m + 12 for m in ms], .09, .7, sd()), Q(f0, 2) + hum(), -16, .3, -12, -18)

for q_, v in ((2, .75), (3, .9)): P('mus', brass((59, 64, 66, 68), .07, v, sd()), Q(TL['segui'], q_), -12, .1, -11, -16)
for q_, m, v in ((2, 47, .55), (3, 35, .7)): P('bas', bass(m, v, sd(), .13), Q(TL['back_wave']['start'], q_), -6, 0, -22)
P('per', snap(.8, sd()), Q(TL['segui'], 2) - .004, -12, .2, -10, -16)
# batteria di carta: cassa asciutta, rullante+anta, charleston con swing, fantasmi
kicks = []
for c in CELLS:
    for s, v in ((0, 1), (3 if c in ('P1', 'P3', 'P5') else 5.99, .6)) + (((6, .75),) if c in ('P2', 'P4') else ()) + (((8, .95), (11, .5)) if c == 'P4' else ()): kicks.append((Q(c, round(s) if s != 5.99 else 3), v))
    if c in ('P5', 'storm'): P('per', snare(.9, sd(), .7), Q(c, 0), -8, .05, -10, -20)              # qui il battere cade sul 2 e sul 4
    if c != 'storm':
        P('per', snare(1, sd(), .7), Q(c, 4), -6, .05, -10, -20); P('per', clap(.8, sd()), Q(c, 4) + .003, -13, -.15, -10, -18); P('per', snare(.25, sd(), 1), Q(c, 7) + hum(), -12, .1, -12, -26)
        for s in range(12 if c == 'P4' else 8): P('per', hat(V((.9, .35, .65, .4, .8, .35, .7, .45)[s % 8]), sd(), .055 if s == 6 else .025), Q(c, s) + (hum() if s % 4 else 0), -17.5, .35, -18, -34)
for f0 in (LOGO, TL['segui'], TL['line'], TL['ring'][0], TL['ring'][1], TL['ring'][1] + BT):
    odd = round((f0 - LOGO) / BT) % 2 == 1
    if not odd: kicks += [(S(f0), .95), (Q(f0, 3), .5)]
    elif f0 != TL['segui']: P('per', snare(.8, sd(), .7), S(f0), -8.5, .05, -10, -20)
    for s in range(4):
        if f0 != LOGO: P('per', hat(V((.8, .35, .6, .4)[s]), sd(), .025), Q(f0, s) + (hum() if s else 0), -19, .35, -18, -34)
    if f0 == TL['line'] or f0 == TL['ring'][1] + BT: P('per', snap(.8, sd()), Q(f0, 2), -13, .2, -10, -16)
kicks.append((S(TL['ring'][1] + 2 * BT), .7))
for t, v in kicks: P('kik', kick(V(v), sd(), 54, .22, 1.3), t, -5, 0, -24, -40)
# rullata: tremito prima del ritmo e tempesta di sedicesimi, poi trentaduesimi
for i in range(5): P('per', snare(.2 + .1 * i, sd(), 1), S(TL['tremble'] + 1.6 * i), -9, .1, -12, -24)
for i in range(16):
    f = PG['storm'] + i * BT / 8
    if f < LOGO - 1: P('per', snare(.35 + .04 * i, sd(), .8), S(f) + hum() * .5, -9.5, -.3 + .6 * (i % 2), -12, -22)

# ---------------- EFFETTI ----------------
FX = lambda x, f, g, pan=0, room=-12, hall=-18: mx.put('fx', x, S(f), g, pan, dict(room=room, hall=hall))
COL, ROW = TL.get('cols', 9), TL.get('rows', 16)
# ogni porta nell'istante esatto in cui sbatte: porte.json lo scrive la pagina stessa (c-manifesto/porte.cjs)
PORTE = {(w['to'], w['start']): [(r_, c, f) for r_, c, f in w['doors']] for w in json.load(open(os.path.join(HERE, '..', 'c-manifesto', 'porte.json')))}
POOL = [flap(1, 9000 + i, .8 + .9 * (i % 7) / 6) for i in range(56)]
def wave(w, seed, g=-21.5):
    """onda di ante: ogni quadrato di carta suona dove sta (sinistra-destra) e nell'istante in cui sbatte nel film"""
    dr = PORTE[w.get('to', 'P0'), w['start']]; q = rng(seed + 1); g += 10 * np.log10(144 / len(dr)) * .7
    for y, x, f in dr: mx.put('fx', POOL[q.integers(56)], S(f) - FLAP_PRE, g + (4.5 if q.random() < .22 else -9 + 6 * q.random()), .85 * (2 * x / (COL - 1) - 1), dict(room=-17, hall=-34))
    n = w['len'] + 6; d0 = {'snail': (-.8, .8), 'cross': (-.6, .8)}.get(w['pattern'], (0, 0)); FX(pan_move(whoosh(n / FPS, .5, (500, 2100, 800), .8, seed + 2), *d0), w['start'] - 1, -28)
for i, w in enumerate(TL['waves']): wave(w, 700 + 10 * i); 
# chi bussa dietro la parete: legno sottile, due colpi alla volta
for i, f in enumerate(KNK): FX(knock((1, .85, 1, .9)[i], 720 + i, 235 if i % 2 == 0 else 262, .6), f, .5, .05, -9, -14); mx.mark(f'toc {i + 1}', f)
pk = TL['peek']; FX(squeak(.24, (520, 760, 690, 900), 730, .3), pk, -12.5, .1, -10, -14); mx.mark('spiraglio', pk)
# il piccione fa «prr-uu?» e richiude in fretta
def coo(f0, f1, d, seed): n = int(d * SR); u = np.arange(n) / n; y = glide(f0, (f1, f1 * .93), d, (1, .55, .2, .1), 0, .05, seed, 1, lambda u: np.sin(np.pi * u ** .7)); return y * (.6 + .4 * np.sin(2 * np.pi * 27 * u * d))
FX(coo(430, 520, .16, 731), pk + 4.5, -12, .1); FX(coo(560, 470, .2, 732), TL['peek_turns'][1] - 5, -10.5, .1)
c0 = TL['peek_in'] + 3.4; FX(flap(1, 733, 2), c0 - .4, -10, .1); FX(knock(.5, 734, 320, .8), c0, -11, .1); c1 = TL['silence'] - 1; FX(flap(1, 735, 2), c1 - .4, -8, .1); FX(knock(.6, 736, 300, .8), c1, -9, .1)      # si richiude piano, poi silenzio
# silenzio, poi tremito: tutta la parete vibra prima di aprirsi
tr = TL['tremble']; q = rng(740); T0 = TL['waves'][0]['start']
for i in range(70): u = (i / 70) ** .75; FX(POOL[q.integers(56)], tr + u * (PG['P1'] - tr - 1), -27 + 9 * u + 4 * q.random(), q.uniform(-.8, .8), -10, -24)
FX(whoosh((PG['P1'] - tr + 4) / FPS, .75, (200, 1200, 500), .8, 741), tr, -15)
for i, c in enumerate(CELLS): FX(thud(1, 750 + i, 72), PG[c], -15.5, 0, -20, -30); mx.mark({'storm': 'tempesta'}.get(c, 'pagina ' + c[1]), PG[c])
for i, c in enumerate(CELLS): FX(flap(1, 760 + i, 1.8), PG[c] - .36, -7 if i == 0 else -9.5, 0)      # l'ultima anta, la piu' grossa, sbatte sul battere
# P1: il cane robot trotta, zampe di latta da sinistra al centro
for i in range(6):
    f = PG['P1'] + 1 + i * BT / 3; m = (86, 81, 88, 83)[i % 4]
    if f < PG['P2'] - 3: FX(lay((modal(hz(m), [(1, .7, .16), (1.51, .8, .1), (2.74, .6, .07), (4.1, .3, .04)], .2, .0004, 770 + i, 6), 0), (.6 * click(1100, .003, 780 + i), 0)), f, -20 + (2 if i % 2 == 0 else 0), -.7 + .1 * i, -12, -24)
# P2: il piccione sfila in scarpe da ginnastica
for i in range(6):
    f = PG['P2'] + 1 + i * BT / 3
    if f < PG['P3'] - 1: FX(lay((thud(.5, 790 + i, 95)[:9000], 0), (.7 * click(600, .008, 791 + i), 0)), f, -15, -.25 + .5 * (i % 2))
    if f < PG['P3'] - 1 and i % 2: FX(squeak(.075, ((1150, 1500, 1300), (1350, 1050, 1200))[i % 2], 795 + i, .2, (1300, 2300, 3100)), f + .8, -18, .25 * (1 if i % 4 == 1 else -1))
# P3: coniglio dal portatile: molla, scintille, tasti che volano
b0 = PG['P3'] - 1; FX(glide(260, (780, 620), .15, (1, .45, .2, .1), 0, .04, 800), b0, -14, .1)
for i, m in enumerate((88, 91, 95, 98, 100)): FX(celesta(m, .8, 801 + i), b0 + 2 + 1.3 * i, -18.5, -.3 + .18 * i, -14, -9)
q = rng(810)
for i in range(16): FX(lay((click(q.uniform(1500, 2800), .002, 811 + i, 3), 0), (.5 * modal(q.uniform(650, 1000), [(1, 1, .03)], .05, .0004, i), 0)), b0 + 3 + 27 * q.beta(1.1, 2), -19 - 6 * q.random(), q.uniform(-.8, .8), -10, -20)
for k_ in range(2): FX(lay((knock(.8, 826 + k_, 420 + 60 * k_, .4), 0), (.8 * click(1500, .004, 828 + k_), 0)), PG['P3'] + 8 + 3 * k_, -11, .3 + .25 * k_)     # i due tasti A e I atterrano
# P4: la lente passa sulla parola: scivolata e «ting» di vetro
LN = TL['lens']; FX(glide(700, (1000, 1400), .24, (1, .08), 0, .25, 830), LN['word'][0] - 5, -21, -.2); FX(glide(1300, (1000, 720), .22, (1, .08), 0, .25, 829), LN['word'][1] + 1, -24, .1); gl = LN['word'][0]; FX(ting(95, 1, 831, .8, .3), gl, -13, .1, -14, -12); FX(glass(95, .7, 832), gl, -16, .1); mx.mark('lente', gl)
for f in (LN['wink1'][1], LN['wink2'][1], LN['blink'][1], LN['blink'][2] + 1): FX(lay((flap(.5, int(f) + 7, 1), 0), (.5 * click(1500, .003, int(f)), 0)), f, -16, .1)      # le palpebre di carta
# P5: lumaca a razzo: miccia, passaggio con effetto Doppler, scia
SN = TL['snail']; sn = SN['start'] - 1; W0, G0, G1 = SN['windup'] - sn, SN['go'] - sn, SN['gone'] - sn; n = int((G1 + 5) / FPS * SR); x_ = np.arange(n) / SR * FPS; base = rng(840).normal(0, 1, n); K_ = lambda xs, ys: signal.savgol_filter(np.interp(x_, xs, ys), 4801, 2)
amp = K_([0, 5, 10, W0, G0, G1 - 3, G1 + 4], [.1, 1, .42, .32, .6, 1.1, 0]); fc = K_([0, 6, 12, W0, G0, G1 - 3, G1 + 4], [350, 1250, 520, 420, 700, 1900, 800]); pos = K_([0, 7, W0, G0, G1, G1 + 4], [-.95, .0, .05, -.1, .9, .95])
roar = (svf(base, fc, .7) + .5 * svf(base, fc * 2, .8)) * (1 + .4 * np.sin(2 * np.pi * 27 * x_ / FPS)); roar = roar / roar.std() * .25 + .10 * np.sin(2 * np.pi * np.cumsum(fc * .33) / SR); roar = filt(roar * np.clip(amp, 0, 1), ('lp', 6000, .6), ('hp', 130)); an = (pos + 1) * np.pi / 4
FX(norm(np.array([roar * np.cos(an), roar * np.sin(an)])), sn, -9.5, 0, -14, -20)
# tempesta: onde che si incrociano sempre piu' fitte, aria che sale fino al logo
n0, n1 = PG['storm'], LOGO
for i, w in enumerate(TL.get('storm', [])): wave(w, 850 + 10 * i, -20.5)
FX(whoosh((n1 - n0 + 3) / FPS, .95, (260, 3000, 2600), .8, 920), n0, -14.5, 0, -14, -16)
FX(glide(hz(59), (hz(71), hz(83)), (n1 - n0) / FPS, (1, .3, .15), .004, .04, 921, 1.2, lambda u: u ** 1.8 * np.clip((1 - u) / .05, 0, 1)), n0, -19, 0, -14, -14)
# logo: il coperchio cade al suo posto, due rimbalzi, Segui, campanella
FX(ting(88, 1, 930, 2.2), LOGO, -4.5, .1, -14, -10); FX(ting(83, .5, 931, 1.6, .4), LOGO, -11, -.1); FX(thud(1, 932, 62), LOGO, -8, 0, -20, -22); FX(ting(88, .25, 933, .4), LOGO + 5, -9, .1); FX(ting(88, .14, 934, .3), LOGO + 7.6, -9, .1); mx.mark('ting logo', LOGO)
sg = TL['segui']; FX(knock(1, 940, 190, .8), sg, -4, 0, -10, -16); FX(thud(1, 941, 70), sg, -9, 0, -20, -24); FX(flap(1, 942, 2), sg - .36, -9); mx.mark('Segui', sg)
FX(squeak(.14, (300, 420, 520), 943, .3), TL['segui_open'] - 4, -18, 0); FX(whoosh(.28, .8, (300, 1500, 700), .8, 944), TL['segui_open'] - 1, -16)          # la porta piu' grande si alza da sotto e si porta dietro l'insegna
for i in range(18): FX(POOL[(i * 7) % 56], sg + 2 + i * .55, -21 - .45 * i, .8 * (-1) ** i * (i % 5) / 4)                                                       # il colpo corre nelle porte intorno
for i, f in enumerate(TL['ring']): FX(handbell((95, 100)[i] - 5, 1, 950 + 5 * i, 3 + i), f, -9, .2, -14, -11); mx.mark(f'campanella {i + 1}', f)
# il piccione torna sotto l'insegna; occhietti e scarpe dietro le porticine (premio per chi riguarda)
# la campanella richiama tutti: tre porte grandi cadono aperte (coniglio, cane, piccione) e si richiudono insieme
for k_, e_ in enumerate(TL['encore']):
    t_ = e_['t']; p_ = (-.6, 0, .6)[k_]; FX(flap(1, 955 + k_, 2), t_ - 1.5, -10, p_); FX(knock(.6, 970 + k_, 260, .5), t_ + 1.2, -13, p_)
FX(squeak(.12, (900, 1300, 1100), 974, .3), TL['encore'][0]['t'] + 1, -19, -.5); FX(coo(470, 590, .15, 956), TL['encore'][2]['t'] + 4, -15, .4); FX(coo(520, 640, .2, 957), TL['pigeon_turn'] + 1, -12, .4); FX(flap(.6, 958, 1), TL['pigeon_turn'] + .5, -16, .4)
for k_ in range(3): FX(flap(1, 976 + k_, 2), TL['encore_close'] + 5.3 + .25 * k_, -12, (-.6, 0, .6)[k_])
for f, p in ((45, -.6), (82, -.8), (120, -.8), (154, -.8), (200, .8), (240, -.6)): FX(POOL[f % 56], f + 1, -23, p)
bw = TL['back_wave']; wave(dict(bw, to='P0'), 960, -20); FX(whoosh((F - bw['start']) / FPS, .7, (300, 1400, 500), .8, 963), bw['start'], -20); mx.mark('ritorno', bw['start']); FX(flap(1, 964, 1.6), bw['start'] - .36, -11)

# ---------------- MISSAGGIO ----------------
kt = [t for t, _ in kicks]; gk = duck(F, kt, .3, .09); tn = duck(F, [S(LOGO), S(sg), S(gl)] + [S(f) for f in TL['ring']], .3, .13)
gate = curve(F, [(0, 1), (TL['silence'] + .6, 1), (TL['silence'] + 2.6, .03), (tr - 1, .03), (tr + 1, 1), (F, 1)], 1); hit = curve(F, [(0, 1), (LOGO - 3.2, 1), (LOGO - 2.2, .06), (LOGO - .7, .06), (LOGO - .1, 1), (F, 1)], .3)      # il silenzio e' silenzio davvero, anche nel riverbero
lead = cfilt(mx.bus('lead'), ('hp', 170), ('pk', 2400, .8, 2)) * (.6 + .4 * tn); mus = cfilt(mx.bus('mus') * (.6 + .4 * gk) * tn, ('hp', 140), ('pk', 350, .9, -2), ('hs', 4500, .7, 2))
bas = cfilt(mx.bus('bas') * gk, ('hp', 40)); per = mx.bus('per') * (.7 + .3 * tn); kik = mx.bus('kik')
G = dict(tema=-3, accomp=3, basso=-3, perc=3.5, cassa=1, effetti=2.5)            # equilibrio dei gruppi, in dB
lead, mus, bas, per, kik = (x * db(G[k]) for x, k in zip((lead, mus, bas, per, kik), ('tema', 'accomp', 'basso', 'perc', 'cassa')))
music = (lead + mus + bas + per + kik) * gate * hit; pre = cfilt(mx.bus('fx'), ('hp', 40), ('hs', 6500, .7, -3)) * db(G['effetti']) * np.maximum(gate, .15) * hit
full, info = master(cfilt(music + pre, ('pk', 3000, .6, 1.8)), -14.0); fxo, _ = master(pre, -19.0)
write_wav(os.path.join(HERE, 'c.wav'), full); write_wav(os.path.join(HERE, 'c-effetti.wav'), fxo)
sil = full[:, int(S(TL['silence'] + 3) * SR):int(S(tr - 1) * SR)]
rep = report(os.path.join(HERE, 'c-report.json'), 'c.wav', full, fxo, mx.ev, info, extra=dict(timeline=TL, music_vs_effects_lu=round(lufs(music) - lufs(pre), 1), silence_rms_dbfs=round(float(10 * np.log10((sil ** 2).mean() + 1e-12)), 1)))
picture(os.path.join(WORK, 'c-spettro.jpg'), full, mx.ev, F, list(PG.values())); picture(os.path.join(WORK, 'c-fx-spettro.jpg'), fxo, mx.ev, F, list(PG.values())); np.save(os.path.join(WORK, 'c-stems.npy'), np.stack([music, pre, lead * gate, mus, bas, per, kik]).astype('f4'))
print('LUFS gruppi', {k: round(lufs(v * db(info['gain_db'])), 1) for k, v in dict(tema=lead, accomp=mus, basso=bas, perc=per, cassa=kik, effetti=pre).items()})
print({k: v for k, v in rep.items() if k not in ('events_effects', 'events_in_full_mix', 'timeline', 'file', 'samples')})
print('errore max nel mix', max(abs(b['error_frames']) for b in rep['events_in_full_mix']), 'forza minima', min(b['strength'] for b in rep['events_in_full_mix']))
