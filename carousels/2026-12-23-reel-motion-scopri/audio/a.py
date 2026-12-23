"""Musica e suoni del video A · «Fin dove arriva l'AI?»  (Re maggiore, 112,5 BPM, 8 battute)
Si rilancia con:  python3 a.py      -> a.wav, a-effetti.wav, a-report.json   (legge ../a-zoom/timeline.json)

Forma: il carillon propone una frase di tre-quattro note che sale, il coperchio («ting») la conclude sul 4° tempo,
un gradino piu' in alto a ogni mondo (La Si Re Mi Fa#). Il basso scende (Re Do# Si La Sol Fa# Mi La) mentre tutto sale.
Un mondo = uno strumento in piu'. Il robot riprende il tema con tutti; il coperchio cade sulla tonica."""
import sys
from synth import *
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(os.path.join(HERE, '..', 'a-zoom', 'timeline.json')))
os.makedirs('/tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-audio', exist_ok=True)
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/338458521755/scratchpad/motion/v2/lavoro-audio'
F = TL['frames']; BT = TL['beat']; AR = TL['arrivals']; OP = TL['open']; EN = TL['end']; DL = TL.get('dive_len', 19)
S = lambda f: f / FPS
BAR = [AR['w1'], AR['w2'], AR['w3'], AR['w4'], AR['w5'], AR['robot'], EN['logo_lock'], EN['logo_lock'] + 4 * BT]
r = rng(2026); hum = lambda: float(np.clip(r.normal(0, .0028), -.006, .006)); V = lambda v: float(np.clip(v * r.normal(1, .05), .1, 1))
def T(b, e): return S(BAR[b] + e * BT / 2)                                   # battuta (0..7), ottavi
mx = Mix(F, dict(room=make_ir((.9, .8, .45), .006, 1.0, 3), hall=make_ir((2.1, 1.9, 1.0), .022, 2.4, 9, 5800)))
_sd = [0]
def sd(): _sd[0] += 1; return _sd[0]
P = lambda bus, x, t, g, pan=0, room=-14, hall=-15: mx.put(bus, x, t, g, pan, dict(room=room, hall=hall))

# ---------------- MUSICA ----------------
#         basso, armonia (2 accordi per battuta)
CH = [((50, (57, 62, 66)), (49, (57, 64, 67))), ((47, (59, 62, 66)), (45, (59, 62, 66))), ((43, (59, 62, 67)), (42, (57, 62, 69))), ((40, (59, 64, 67)), (45, (57, 61, 67))),
      ((47, (59, 62, 69)), (42, (57, 62, 66))), ((43, (59, 62, 67)), (45, (57, 61, 64))), ((38, (57, 62, 66)), (47, (59, 62, 69))), ((43, (59, 62, 71)), (45, (57, 62, 64)))]
# melodia: (ottavo, nota, forza). Il 4° tempo (ottavo 6) dei mondi 1-5 e' lasciato libero: risponde il coperchio
ME = [[(0, 74, .85), (1, 78, .75), (2, 81, 1), (4, 76, .8), (5, 79, .85)],
      [(0, 74, .8), (1, 78, .8), (2, 83, 1), (4, 81, .75), (5, 78, .7), (7, 81, .5)],
      [(0, 83, .9), (2, 79, .8), (3, 81, .7), (4, 78, .9), (5, 81, .7)],
      [(0, 79, .8), (1, 83, .85), (2, 88, 1), (3.5, 86, .6), (4, 85, .85), (5, 81, .75), (7, 85, .55)],
      [(0, 86, .95), (1.5, 85, .7), (2, 83, .8), (3, 86, .8), (4, 81, .85), (5, 86, .8), (7, 86, .55)],
      [(0, 83, .9), (1, 86, .85), (2, 91, 1), (3.5, 90, .75), (4, 88, .95), (5, 85, .8), (6, 81, .7)],
      [(0, 86, 1), (1, 81, .55), (3, 83, .65), (5, 81, .55), (7, 78, .5)],
      [(0, 83, .85), (1, 81, .7), (2, 79, .75), (3, 78, .65), (4, 76, .75), (5.5, 79, .5), (6, 81, .6), (7, 85, .6)]]
CEL = [-6.5, -7.5, -8, -8, -8, -7.5, -7.5, -7]
for b, notes in enumerate(ME):
    for e, m, v in notes:
        t = T(b, e) + hum(); v = V(v)
        P('lead', celesta(m, v, sd()), t, CEL[b], .12, -16, -10)
        if b in (0, 1, 3, 4, 5, 6, 7): P('lead', pizz(m - 12, v * .9, sd()), t + .003, -13 if b in (0, 1) else -11, -.3, -12, -14)
        if b in (2, 4, 5, 6): P('lead', kalimba(m - 12, v, sd()), t + .002, -8 if b == 2 else -13, .32, -14, -12)
        if b == 5: P('lead', celesta(m + 12 if m < 84 else m, v * .7, sd()), t + .004, -19, .45, -18, -8)
# terzine/sesti di grazia: piccola rincorsa prima della vetta (gesto riconoscibile del tema)
for b, m in ((0, 79), (3, 86), (5, 90)): P('lead', celesta(m, .5, sd()), T(b, 2) - .062, -15, .15, -16, -10)

# basso tondo: fondamentale lunga + rimbalzo, cammina dal mondo 5
for b, (c1, c2) in enumerate(CH):
    for h, (root, _) in enumerate((c1, c2)):
        e = 4 * h; fifth = {47: 42, 45: 52 if b != 1 else 47, 43: 50, 42: 45, 40: 47}.get(root, 45); step = {47: 45, 42: 40, 43: 47, 45: 40}.get(root)
        P('bas', bass(root, V(.95), sd(), .62), T(b, e) + hum() * .5, -7.5, 0, -24, -40)
        if b not in (2, 6): P('bas', bass(root + (12 if root < 43 else 0), V(.55), sd(), .2, .7), T(b, e + 1.5) + hum(), -13, 0, -24, -40)
        if b in (3, 4, 5, 7) or (b == 1 and h): P('bas', bass(fifth, V(.6), sd(), .24, .8), T(b, e + 3) + hum(), -11.5, 0, -24, -40)
        if b in (4, 5): P('bas', bass(step, V(.55), sd(), .14, .6), T(b, e + 3.5) + hum(), -13, 0, -24, -40)

# pizzicati d'accompagnamento: battere al basso, risposta in levare
for b, hs in enumerate(CH):
    for h, (_, tr) in enumerate(hs):
        if b in (0, 6, 7):                                                   # arpeggio leggero
            for i, k in enumerate((0, 2, 1, 2)): P('mus', pizz(tr[k], V(.62 if i else .7), sd()), T(b, 4 * h + i) + hum(), -14.5, -.38 + .1 * i, -12, -14)
        else:
            for i in (1, 3):
                for k, m in enumerate(tr): P('mus', pizz(m, V(.62), sd(), .6), T(b, 4 * h + i) + hum() + .004 * k, -15.5 if b != 2 else -13, -.5 + .16 * k, -11, -14)

# marimba: dal mondo 2, disegno di sedicesimi che gira intorno all'accordo
PAT = {1: (0, 3, 4, 6), 3: (0, 2, 3, 5, 6), 4: (0, 1, 2, 3, 4, 5, 6, 7), 5: (0, 1, 3, 4, 6, 7), 2: (0, 4)}
for b, pt in PAT.items():
    for h, (_, tr) in enumerate(CH[b]):
        ar = [tr[0], tr[2], tr[1], tr[2] + (0 if b != 4 else 3 if tr[2] == 66 else 0), tr[1], tr[2], tr[0] + 12, tr[2]]
        for q in pt: P('mus', marimba(ar[q], V(.8 if q in (0, 3, 6) else .5), sd()), T(b, 4 * h + q / 2) + hum(), -15 if b != 5 else -16, .5, -13, -15)

# glockenspiel di vetro (mondo 4 e robot): rispondono alla melodia nei buchi
for b, e, m in ((3, 3, 95), (3, 3.5, 91), (4, 3.5, 90), (4, 2.5, 93), (5, 3, 95), (5, 5.5, 93), (6, 2.5, 90), (6, 1.5, 93)): P('mus', glass(m, V(.6), sd()), T(b, e) + hum(), -20, -.45, -16, -9)

# archi in sordina: respiro sott'acqua, abbraccio nel finale
for b, h, ms, g in ((2, 0, (55, 62, 67, 71), -17), (2, 1, (54, 62, 66, 69), -17), (4, 0, (59, 62, 66), -24), (4, 1, (57, 62, 66), -23), (5, 0, (55, 62, 67, 71), -18), (5, 1, (57, 61, 64, 69), -17), (6, 0, (50, 57, 62, 66), -17), (6, 1, (59, 62, 66, 69), -20), (7, 0, (55, 59, 62, 67), -20), (7, 1, (57, 62, 64, 69), -20)):
    P('mus', pad(ms, (1.35 if (b, h) == (7, 1) else 2) * BT / FPS, .12 if (b, h) in ((5, 0), (6, 0)) else .2, .4, 1500 if b >= 5 else 1100, sd()), T(b, 4 * h) - .03, g, 0, -30, -14)

# percussioni: schiocchi sul 2 e 4 da subito, cassa leggera, spazzole dal mondo 2, shaker dal 4, battito di mani dal 5
kicks = []
for b in range(8):
    for q in range(4):
        t = T(b, 2 * q)
        if q in (1, 3) and not (b == 6 and q == 1):
            P('per', snap(V(.9), sd()), t + hum() * .5 - .004, -9 if b != 2 else -14, .18, -12, -18)
            if b in (4, 5): P('per', clap(V(.8), sd()), t - .004, -13.5, -.15, -12, -18)
        if q in (0, 2) or (b in (4, 5) and True): kicks.append((t, .9 if q == 0 else .65))
    if b in (3, 4, 5): kicks.append((T(b, 3), .5)); kicks.append((T(b, 7), .4))
    if b in (1, 3, 4, 5, 6, 7):
        for q in range(8):
            if q % 2 == 1 or b in (4, 5): P('per', brush(V(.8 if q % 4 == 3 else .5), sd()), T(b, q) + hum(), -17 if b != 5 else -15.5, -.35, -14, -22)
    if b in (3, 4, 5):
        for q in range(16): P('per', shaker(V((.8, .35, .6, .4)[q % 4]), sd()), T(b, q / 2) - .014 + hum(), -22 if b != 5 else -20, .42, -18, -30)
for t, v in kicks: P('kik', kick(V(v), sd(), 50, .26), t, -9.5, 0, -26, -40)
# rullo di spazzole che porta al robot e al ritornello
for i in range(6): P('per', brush(.3 + .12 * i, sd(), .1, 2100), T(4, 6.5 + i / 4), -18, -.3, -14, -20)
for i, m in enumerate((69, 73, 76, 79)): P('mus', pizz(m, .5 + .12 * i, sd()), T(7, 7 + i / 4) + hum(), -15, -.3 + .2 * i, -12, -13)      # rincorsa verso la battuta 1

# accordo del logo: tutta l'orchestra, arpeggiato in su in 60 ms, poi aria
tl = S(EN['logo_lock'])
for i, m in enumerate((50, 57, 62, 66, 69, 74, 78, 81)):
    P('mus', pizz(m, .9, sd(), 1.3), tl + .007 * i, -12, -.5 + i / 7, -11, -11); P('mus', marimba(m, .8, sd()), tl + .007 * i, -15, .5 - i / 7, -14, -13)
for i, m in enumerate((86, 90)): P('mus', celesta(m, .7, sd()), tl + .012 * i, -20, -.2 + .2 * i, -16, -8)

# ---------------- EFFETTI ----------------
FX = lambda x, f, g, pan=0, room=-12, hall=-11: mx.put('fx', x, S(f), g, pan, dict(room=room, hall=hall))
LAD = dict(w1=81, w2=83, w3=86, w4=88, w5=90); nxt = dict(w1='w2', w2='w3', w3='w4', w4='w5', w5='robot')
for i, (w, o) in enumerate(OP.items()):
    FX(ting(LAD[w], 1, 100 + i), o, -5, .1 * (-1) ** i, -14, -9); mx.mark('ting ' + w, o)
    land = AR[nxt[w]]; d = (land - o + 8) / FPS                             # tuffo: aria che cresce, si apre e finisce morbida dopo l'arrivo
    FX(whoosh(d, (land - o - 2) / (land - o + 8), (260, 1500 + 120 * i, 420), .7, 200 + i), o, -13, 0, -16, -13)
    FX(thud(1, 300 + i, 58 if w != 'w2' else 50), land, -9.5, 0, -22, -20); mx.mark('atterraggio ' + nxt[w], land)
# w1: il gatto tira, lancia e riprende la Luna (f8-16, lancio f17, presa f28, tirata grande f32-40)
for f, lo_, hi_, d, g in ((8, 62, 66, .24, -21), (17, 69, 81, .30, -17), (33, 62, 69, .28, -18)): FX(glide(hz(lo_), (hz(hi_),), d, (1, .35, .12), .01, .05, 600 + f), f, g, 0, -14, -14)
FX(thud(.7, 601, 74), AR['w1'] + 28, -15, 0, -18, -20); FX(flap(.6, 602, 1.4), AR['w1'] + 28, -22, 0); FX(knock(.25, 603, 520, .15), AR['w1'] + 22, -19, .2, -14, -16)
# w1: la farina brilla
q = rng(7)
for i in range(26):
    f = AR['w1'] + 5 + 38 * q.beta(1.2, 1.6); m = int(q.choice([98, 100, 102, 105, 93, 95])); FX(celesta(m, .5, 400 + i), f, -30 + 5 * q.random(), q.uniform(-.8, .2), -20, -9)
FX(rustle(.5, 41, 50, 3000), AR['w1'] + 8, -28, -.5); FX(rustle(.4, 42, 40, 3000), AR['w1'] + 32, -30, -.5)
# w2: pennello sulla carta (4 passate a tempo), pagina che gira
for i, e in enumerate((1, 2, 3, 5)): FX(swirl(.2, 420 + i, 1500 + 250 * (i % 2)), AR['w2'] + e * BT / 2 - 2, -20, -.45 + .12 * i, -16, -24)
FX(rustle(.34, 43, 90, 1800), AR['w2'] + 22, -17, .3); FX(flap(.8, 44, 1.6), AR['w2'] + 33, -20, .35)
# w3: bolle all'ingresso, canto della balena (sale come una domanda, poi risponde piu' piano)
FX(bubbles(1.7, 22, 45, 380, 1300), AR['w3'] + 1, -19, 0, -18, -10); FX(bubbles(.35, 9, 46, 500, 1500), AR['w3'] - 5, -16, 0, -18, -12)
def whale(f, d, sdv): 
    y = glide(f[0], f[1:], d, (1, .42, .2, .08),   .012, .007, sdv, 1, lambda u: np.sin(np.pi * u ** .8) ** 1.1); return norm(filt(y, ('pk', 620, 1.3, 5), ('lp', 1900, .7)))
FX(whale((hz(62), hz(69), hz(74), hz(73.5), hz(69)), 1.0, 47), AR['w3'] + 9, -13, -.25, -20, -5); FX(whale((hz(69), hz(71), hz(66)), .55, 48), AR['w3'] + 37, -18, .3, -20, -4)
# w4: vetri e bollicine piccole
for f, m, g, p in ((6, 100, -21, .5), (9, 95, -23, .55), (22, 98, -21, -.5), (38, 93, -22, .6), (41, 100, -24, .5)): FX(glass(m, .8, 500 + f), AR['w4'] + f, g, p, -16, -12)
FX(bubbles(1.3, 24, 49, 900, 2300), AR['w4'] + 8, -23, 0, -18, -14)
# w5: cestello che gira: rombo morbido che dondola a tempo + calzino che fa «flop»
n = int((OP['w5'] - AR['w5'] + 14) / FPS * SR); u = np.arange(n) / SR; wob = .55 + .45 * np.sin(2 * np.pi * u / (BT / FPS) - 1.2)
rum = svf(rng(50).normal(0, 1, n), 210 + 170 * wob, 1.6) * (.35 + .65 * wob) * np.minimum(u / .12, 1) * np.clip((n / SR - u) / .35, 0, 1); spin = 1 + 1.5 * np.clip((u - (OP['w5'] - AR['w5']) / FPS) / .4, 0, 1); 
FX(norm(rum), AR['w5'] + 1, -15, 0, -18, -26)
for i, e in enumerate((1, 3, 5)): FX(glide(210, (330, 180), .16, (1, .5, .25), 0, .1, 51 + i), AR['w5'] + e * BT / 2, -17, -.2 + .2 * i, -14, -22); FX(flap(.7, 55 + i, 2.2), AR['w5'] + e * BT / 2 + 2, -21, .1)
FX(bubbles(.6, 14, 58, 600, 1800), OP['w5'] - 2, -21, 0, -18, -14)
# robot: molla allegra all'arrivo, saluto
for i, f in enumerate((12, 20, 28, 36, 140, 148)): FX(glide(hz((74, 78)[i % 2]), (hz((78, 74)[i % 2]),), .11, (1, .3, .1), 0, .05, 60 + i), AR['robot'] + f, -23 if f < 60 else -27, -.45, -14, -16)
# il coperchio salta via, vola fischiando, atterra sul logo
lo, lk = EN['lid_off'], EN['logo_lock']; pop = lay((glide(300, (900,), .06, (1, .4, .2), 0, .1, 70, 1, lambda u: (1 - u) ** .7), 0), (.7 * click(900, .005, 71, .9), 0))
FX(norm(pop), lo, -8.5, .1, -13, -16); FX(ting(74, .5, 72, .5, .6), lo, -17, .1); mx.mark('coperchio salta', lo)
fl = (lk - lo) / FPS; FX(glide(hz(74), (hz(83), hz(89), hz(93)), fl, (1, .10, .03), .018, .10, 73, 1, lambda u: np.sin(np.pi * np.clip(u, 0, 1) ** .75) ** .7), lo + 1, -14.5, .15, -14, -8)
FX(whoosh(fl + .1, .8, (500, 2400, 900), .8, 74), lo, -20)
FX(ting(93, 1, 75, 2.2), lk, -2, 0, -14, -7); FX(ting(81, .8, 76, 2.2), lk, -7.5, .1, -14, -8); FX(thud(1, 77, 55), lk, -8.5, 0, -20, -20); mx.mark('ting logo', lk)
FX(ting(88, .22, 78, .5), lk + 5, -14, .15); FX(ting(88, .12, 79, .4), lk + 8, -14, .15)       # due rimbalzini
FX(whoosh(.3, .75, (300, 1000, 500), .8, 80), EN['segui'] - 7, -21); FX(knock(1, 81, 260, .4), EN['segui'], -6, 0, -12, -16); FX(marimba(62, .8, 82), EN['segui'], -13); mx.mark('Segui', EN['segui'])
FX(knock(.35, 83, 330, .3), EN['segui'] + 5, -12, .1, -12, -16)
FX(rustle(.2, 84, 18, 2400), EN['subline'], -26)
for i, f in enumerate(EN['ring']): FX(handbell(90 if i == 0 else 93, 1, 85 + 5 * i, 4 if i else 3), f, -10.5, .2, -14, -8); mx.mark(f'campanella {i + 1}', f)
# il salto del robot: molla in su (f440-446), atterra a f448 e il cartello dondola sui fili
jm = EN.get('jump', 448); FX(glide(hz(62), (hz(78),), .26, (1, .35, .12), .01, .05, 610), jm - 7, -17, -.1, -14, -14); FX(thud(.9, 611, 62), jm, -10.5, 0, -20, -20); mx.mark('salto', jm)
for i, d in enumerate((1, 6, 11)): FX(knock(.35 - .1 * i, 612 + i, 330, .2), jm + d, -14 - 3 * i, .1, -12, -16)
FX(ting(95, .5, 616, 1.2), jm + 24, -17, .05, -14, -8)                          # il riflesso sull'oblo'
# tuffo nella pancia: aria lunga che arriva intera sul primo fotogramma
d0 = EN['dive']; L = F - d0
FX(whoosh((L + 10) / FPS, (L - 2) / (L + 10), (220, 1900, 450), .7, 95), d0, -8, 0, -16, -12); FX(glide(hz(62), (hz(74),), L / FPS, (1, .3), .01, .05, 96, 1.4, lambda u: u ** 1.5 * np.clip((1 - u) / .06, 0, 1)), d0, -24, 0, -14, -8)
FX(knock(.5, 97, 420, .1), d0, -9, 0, -14, -12); mx.mark('tuffo', d0); FX(thud(1, 98, 58), AR['w1'], -9.5, 0, -22, -20); mx.mark('atterraggio w1', AR['w1'])

# salita infinita (Shepard-Risset): 2 ottave per giro, stesse frequenze e fasi all'inizio e alla fine
N = F * SPF; Td = N / SR; ta = np.arange(N) / SR; OCT = 2; f0 = 27.5; ph = 0; ks = range(0, 9); shep = np.zeros((2, N)); inc = lambda k: 2 * np.pi * f0 * 2 ** k * Td / (OCT * np.log(2))
def phase0(k):                                                               # continuita': fase_k(fine) = fase_{k+2}(inizio)
    j = k; p = 0.0
    while j >= OCT: j -= OCT; p += inc(j) * (2 ** OCT - 1)
    return p
for k in range(0, 10):
    fk = f0 * 2 ** (k + OCT * ta / Td); a = np.exp(-.5 * ((np.log2(fk) - np.log2(620)) / 1.15) ** 2); a *= 1
    y = a * np.sin(phase0(k) + inc(k) * (2 ** (OCT * ta / Td) - 1)); pn = .5 * np.sin(2 * np.pi * (k / 3 + ta / Td * 3)); shep += np.array([y * (1 - pn), y * (1 + pn)])
shep *= .75 + .25 * np.sin(2 * np.pi * 16 * ta / Td)                          # respira a mezza battuta
mx.put('shep', shep / np.abs(shep).max(), 0, -33, 0, dict(hall=-6))

# ---------------- MISSAGGIO ----------------
ks_ = [t for t, _ in kicks]; gk = duck(F, ks_, .30, .10); gl = duck(F, [S(EN['logo_lock'])], .25, .3)
tn = duck(F, [S(f) for f in OP.values()] + [S(EN['segui']), S(EN['logo_lock'])] + [S(f) for f in EN['ring']], .32, .16)          # la musica fa spazio a ting, knock e campanelle
lead = cfilt(mx.bus('lead') * (.5 + .5 * tn), ('hp', 180), ('pk', 3000, .7, 4), ('hs', 5000, .7, 4)) * db(-3.5); ld = db(-2.5) + (1 - db(-2.5)) * duck(F, [T(b, e) for b, n in enumerate(ME) for e, *_ in n], 1, .12)      # l'accompagnamento si scosta appena quando canta il tema
mus = mx.bus('mus') * (.55 + .45 * gk) * tn * ld; mus = cfilt(mus, ('hp', 120), ('pk', 320, .9, -2.5), ('pk', 2600, .7, 4), ('hs', 5000, .7, 3)) * db(3)
bas = cfilt(mx.bus('bas') * gk, ('hp', 45), ('pk', 95, .9, -1.5)); per = mx.bus('per') * (.7 + .3 * tn) * db(5.5); kik = mx.bus('kik') * db(1)
wet = curve(F, [(OP['w2'] + 2, 0), (AR['w3'] - 1, 1), (OP['w3'] + 1, 1), (AR['w4'] - 1, 0), (AR['w4'], 0), (0, 0), (F, 0)], 3)
music = lp_sweep(lead + mus + bas + per + kik, wet, 700) * (1 + .55 * wet) + mx.bus('shep')
arc = curve(F, [(0, db(1.2)), (AR['w2'], 1), (AR['w5'], db(.3)), (AR['robot'], db(.8)), (EN['logo_lock'] - 6, db(.8)), (EN['logo_lock'], db(.5)), (EN['segui'], db(-.5)), (EN['dive'], db(1)), (F, db(1.2))], 6)
fx = cfilt(mx.bus('fx'), ('hp', 40), ('hs', 7000, .7, -2)); music *= arc
pre = db(-1) * fx                                                           # gli effetti stanno davanti alla musica
full, info = master(music + pre, -14.0)
fxo, info2 = master(pre, -19.0)
write_wav(os.path.join(HERE, 'a.wav'), full); write_wav(os.path.join(HERE, 'a-effetti.wav'), fxo)
rep = report(os.path.join(HERE, 'a-report.json'), 'a.wav', full, fxo, mx.ev, info, extra=dict(timeline=TL, music_vs_effects_lu=round(lufs(music) - lufs(pre), 1)))
picture(os.path.join(WORK, 'a-spettro.jpg'), full, mx.ev, F, BAR); picture(os.path.join(WORK, 'a-fx-spettro.jpg'), fxo, mx.ev, F, BAR); np.save(os.path.join(WORK, 'a-stems.npy'), np.stack([music, pre, mus, bas, per, kik]).astype('f4'))
print('LUFS gruppi', {k: round(lufs(v * db(info['gain_db'])), 1) for k, v in dict(tema=lead, accomp=mus, basso=bas, perc=per, cassa=kik, shepard=mx.bus('shep'), effetti=pre).items()})
print({k: v for k, v in rep.items() if k not in ('events_effects', 'events_in_full_mix', 'timeline', 'file', 'samples')})
print('errore max nel mix', max(abs(b['error_frames']) for b in rep['events_in_full_mix']), 'forza minima', min(b['strength'] for b in rep['events_in_full_mix']))
