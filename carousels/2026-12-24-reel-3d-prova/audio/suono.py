"""Suono del film 3D «Riposa il pollice. Scorro io.»: la manovella e' un carillon.
La melodia (48 note, 8 per giro) suona solo quando la manovella gira, alla velocita' della manovella: si ferma con lui, si inceppa
con lui, scappa via quando cede. Ogni stanza ha la sua musichetta, che si sente quando la stanza e' davanti a noi.
Tutti i tempi vengono da ../blender/tempi.json (posa = 2 fotogrammi, 15 al secondo; 100 BPM = 9 pose a movimento).
    python3 suono.py [CARTELLA]  -> CARTELLA/suono.wav e suono-effetti.wav, piu' suono-report.json qui"""
import os, sys, json
QUI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(QUI, '..', '..', '2026-12-23-reel-motion-scopri', 'audio'))
from synth import *
from scipy.interpolate import PchipInterpolator
TP = json.load(open(os.path.join(QUI, '..', 'blender', 'tempi.json'))); NP = TP['pose']; F = NP * 2; T = lambda p: p / 15.0
WORK = sys.argv[1] if len(sys.argv) > 1 else '/tmp/claude-0/s/338458521755/scratchpad/tre-d/mio'; os.makedirs(WORK, exist_ok=True)
mx = Mix(F, dict(room=make_ir((.50, .45, .30), .004, .6, 13, 7000, 9), hall=make_ir((1.6, 1.4, .8), .016, 1.9, 19, 6000)))
_s = [9000]
def sd(): _s[0] += 1; return _s[0]
def P(bus, x, p, g, pan=0, room=-14, hall=-26): mx.put(bus, x, T(p), g, pan, dict(room=room, hall=hall))
N_ = lambda p: p if p < 135.5 else p + 3 if p < 195.5 else p + 6 if p < 202.7 else p + 12      # tempi della prima bozza (216 pose) -> tempi di adesso (228)
def FX(x, p, g, pan=0, room=-13, hall=-26, nome=None, vero=False):
    p = p if vero else N_(p); P('fx', x, p, g, pan, room, hall)
    if nome: mx.mark(nome, p * 2)

# ---------------- la manovella: angolo in ogni istante, note e denti dell'argano ----------------
K = [(float(a), float(b)) for a, b in TP['giro']]; DG = K[-1][1] - K[0][1]
Kx = [(a - NP, b - DG) for a, b in K[-4:-1]] + K + [(a + NP, b + DG) for a, b in K[1:4]]; gi = PchipInterpolator(*zip(*Kx))
u = np.arange(0, NP, .01); G = gi(u); M = np.maximum.accumulate(G)
def passaggi(passo):
    """istanti in cui la manovella supera, in avanti, un nuovo multiplo di `passo`"""
    q = np.floor(M / passo + 1e-9); i = np.flatnonzero(np.diff(q) > 0) + 1; return [(float(u[j]), int(n)) for j in i for n in range(int(q[j-1]) + 1, int(q[j]) + 1)]
ARIA = [84, 81, 77, 81, 84, 89, 88, 86,   84, 86, 84, 81, 82, 79, 81, 76,   77, 77, 81, 86, 89, 88, 86, 81,   86, 82, 86, 89, 91, 89, 86, 84,
        88, 84, 86, 88, 89, 91, 93, 94,   96, 82, 79, 72, 76, 79, 82, 86]
SOTTO = {0: 65, 4: 69, 8: 60, 12: 64, 16: 65, 20: 62, 24: 62, 28: 58, 32: 60, 36: 64, 40: 72, 44: 64}
V = np.gradient(G, .01)                                                                                    # giri per posa
for p, n in passaggi(1/8):
    v = float(np.interp(p, u, np.abs(V))); f = .62 + 1.6 * min(v, .22); m = ARIA[n % 48]; ultimo = n in (16, 24, 32, 40)
    P('car', celesta(m, min(1, f + .2 * ultimo), sd()), p, -9.5, .22, -13, -19); P('car', .5 * kalimba(m, f, sd()), p, -15, .22, -16, -30)
    if n % 48 in SOTTO: P('car', celesta(SOTTO[n % 48], .7, sd()), p, -14, .1, -13, -19)
for p, n in passaggi(1/20):
    q = rng(n); FX(lay((click(q.uniform(1500, 2100), .0022, n, 2.2), 0), (.45 * modal(q.uniform(520, 640), [(1, 1, .03), (2.7, .4, .015)], .06, .0004, n), .001)), p, -23.5 + 2 * (n % 5 == 0), .28, -16, -34, vero=True)
# il palazzo che scorre: aria e legno, forte quanto la velocita'
N = F * SPF; w = np.interp(np.arange(N) / SPF / 2, u, np.abs(V)); w = np.clip(w / .16, 0, 1.3) ** 1.25; b = rng(3).normal(0, 1, (2, N)); fc = 170 + 620 * np.clip(w, 0, 1.2)
giro_ = lambda x: np.concatenate([x[-9600:], x]); rot = np.array([(svf(giro_(c), giro_(fc), .7) + .25 * svf(giro_(c), giro_(fc) * 3.1, .8))[9600:] for c in b]); rot = rot / rot.std() * .16 * w; rot = np.fft.irfft(np.fft.rfft(rot) / np.sqrt(1 + (np.fft.rfftfreq(N, 1/SR) / 1500) ** 4), N); mx.put('fx', rot, 0, -12, 0, dict(room=-18, hall=-30))      # scuro: legno che corre, non vento

# ---------------- voce del robottino: una trombetta con la sordina ----------------
def voce(f, d, voc=(380, 700), seed=0, vib=0., trem=0.):
    n = int(d * SR); x = np.arange(n) / n; t = np.arange(n) / SR; c = np.exp(np.interp(x, np.linspace(0, 1, len(f)), np.log(f))); c = signal.savgol_filter(c, max(5, (n // 6) | 1), 2) * (1 + vib * np.sin(2 * np.pi * 6.2 * t))
    ph = 2 * np.pi * np.cumsum(c) / SR; y = sum(np.sin(k * ph) / k ** .75 for k in range(1, 13)); F1 = np.interp(x, np.linspace(0, 1, len(voc)), voc)
    z = svf(y, F1, 3.2) + .55 * svf(y, F1 * 2.25, 4) + .05 * y + .10 * svf(rng(seed).normal(0, 1, n), F1 * 2.2, 2); e = np.minimum(t / .014, 1) * np.minimum((d - t) / min(.06, d * .4), 1) * (1 - trem * (.5 + .5 * np.sin(2 * np.pi * 17 * t)))
    return fade(norm(filt(z * e, ('hs', 4200, .7, -9), ('hp', 180))), .002, .01)
def parla(p, g, *a, **k): FX(voce(*a, seed=sd(), **k), p, g, -.32, -12, -26)
parla(8.6, -17, (330, 430), .15, (330, 520))                                                               # hm?
parla(52, -14.5, (430, 600, 520), .24, (420, 800))                                                         # oh!
parla(59, -18, (360, 290), .11, (500, 380)); parla(65, -19, (300, 390), .16, (320, 420))                   # uh. mh?
parla(94.5, -16, (350, 520, 540, 500), .46, (300, 430, 420), vib=.008)                                     # uuuh
parla(110.5, -18, (330, 420), .14, (330, 500))                                                             # eh?
parla(114, -17.5, (250, 285, 270), .34, (270, 340), trem=.55); parla(119.4, -15.5, (270, 330, 390, 420), .46, (280, 380), trem=.65)      # nnngh!
parla(127, -12.5, (520, 860, 640), .32, (520, 1050))                                                       # uaaah
parla(136.6, -14.5, (450, 720, 660), .26, (420, 1150)); parla(146.6, -13, (640, 380), .19, (950, 480)); parla(151, -19, (390, 350, 385, 335), .4, (420, 330), vib=.05)
parla(163.2, -16, (430, 330, 215), .34, (600, 330)); parla(180.4, -15, (420, 540, 410), .38, (650, 950))   # uff... aaah
for i, p in enumerate((198.2, 199.8, 201.4)): parla(p, -17, (520 + 30*i, 640 + 30*i), .075, (600, 900))    # hi hi hi
parla(192.4, -18, (420, 560), .16, (420, 760)); parla(204.5, -14, (500, 780), .13, (480, 1000)); parla(209.6, -18, (340, 300, 380), .16, (340, 480))       # eh! op

# ---------------- rumori ----------------
def ferma(p, g=0): FX(knock(.9, sd(), 128, .5), p, -9 + g, .3, nome='fermata %d' % p); FX(thud(.6, sd(), 66), p, -15 + g, .2)
ferma(16); ferma(45, -1); ferma(83, -1); ferma(131.6, 2)
for t0, nome in TP['ribalta']:                                                                             # il cartello che si ribalta
    FX(whoosh(.24, .6, (350, 1500, 700), .8, sd()), t0 + .2, -19, 0, vero=True); FX(lay((knock(.8, sd(), 235, .4), 0), (.35 * ting(80, .5, sd(), .5, .5), .002)), t0 + 4, -11.5, 0, nome='cartello ' + nome, vero=True)
for p in (9, 26, 51, 131, 167, 197, 206): FX(flap(.4, int(p) + 40, .8), p, -24, -.3)                       # battito di ciglia
FX(whoosh(.2, .7, (300, 1200, 600), .8, sd()), 14.4, -20, -.4); FX(glide(420, (640, 520, 560), .17, (1, .35, .15), 0, .03, sd()), 16.6, -21, -.4)       # la mano: fermo!
# B: tostapane, giornale
FX(lay((click(900, .006, sd(), 2), 0), (.9 * ting(93, 1, sd(), 1.4), .004), (.5 * knock(.7, sd(), 330, .3), 0)), 50.4, -9, .3, -12, -18, nome='tostapane')
FX(glide(240, (700, 520), .16, (1, .4, .2), 0, .03, sd()), 50.5, -19, .3); FX(pan_move(whoosh(.42, .5, (400, 2100, 700), .8, sd()), .35, -.3), 51, -17); FX(rustle(.5, sd(), 70, 2300), 51.5, -17, .05)
FX(lay((flap(1, sd(), 1.7), 0), (.5 * thud(.7, sd(), 90), .012), (.22 * ting(81, .4, sd(), .5, .6), .014)), 57.8, -9.5, -.32, nome='giornale in testa'); FX(rustle(.3, sd(), 30, 2700), 60, -23, -.3)
FX(rustle(.42, sd(), 60, 2200), 75.6, -17, -.4); FX(whoosh(.3, .5, (900, 600, 300), .8, sd()), 77, -22, -.6)
# C: telescopio
FX(squeak(.30, (430, 620, 560), sd(), .3), 84.4, -24, .35)
for i, p in enumerate((90, 92, 94)): FX(lay((knock(.6, sd(), 420 + 70*i, .2), 0), (.6 * click(1900, .002, sd(), 3), 0), (.25 * modal(620 + 120*i, [(1, 1, .12), (2.3, .4, .06)], .2, .0005, sd()), 0)), p, -15, .35, nome='telescopio %d' % (i + 1))
FX(squeak(.16, (700, 520), sd(), .25), 94.2, -24, -.3)
# D: bloccata, cede, frigo, pallone
FX(lay((knock(1, sd(), 105, .5), 0), (.5 * modal(310, [(1, 1, .1), (1.7, .7, .08), (2.9, .5, .05)], .25, .0005, sd(), 4), 0)), 109, -9.5, .28, nome='bloccata')
FX(squeak(.42, (62, 80, 74, 96), sd(), .8, (420, 900, 1700)), 113.5, -17, .2); FX(squeak(.48, (70, 92, 120, 150), sd(), .8, (450, 1000, 1900)), 119, -14, .2)
for p in (113, 117.5): FX(thud(.5, sd(), 85), p, -16, -.35)
for p in (116.2, 118.3, 120.1, 121.6, 122.8, 123.8, 124.6, 125.3): FX(click(1700, .003, sd(), 3), p, -18, .28)
FX(glide(hz(41), (hz(48), hz(53)), .92, (1, .5, .25, .12), .01, .03, sd(), 1.2, lambda x: x ** 1.6 * np.clip((1 - x) / .04, 0, 1)), 112, -17, 0, -14, -20)
FX(glide(980, (300, 620, 340, 470, 380), .42, (1, .5, .25, .15), .02, .03, sd()), 126, -12.5, .15, nome='cede'); FX(knock(1, sd(), 160, .4), 126, -10, .28); FX(whoosh(.5, .45, (300, 2300, 500), .7, sd()), 126, -13, 0)
FX(lay((thud(1, sd(), 72), 0), (.6 * thud(.8, sd(), 84), .045)), 131, -9, -.35, nome='atterra')
FX(lay((click(1300, .006, sd(), 2), 0), (.7 * knock(.7, sd(), 300, .2), 0)), 132.2, -12, .4, nome='frigo'); FX(squeak(.24, (380, 560, 500), sd(), .3), 132.6, -21, .35); FX(rustle(.55, sd(), 110, 3300), 133, -21, .4)
def palla(p, g, pan, f=165): FX(lay((glide(f * 2.1, (f * 1.35, f * 1.1), .13, (1, .4, .15), 0, .02, sd(), 1, lambda x: (1 - x) ** 1.6 * np.minimum(x / .02, 1)), 0), (.5 * thud(.5, sd(), 120), 0), (.12 * modal(f * 5.3, [(1, 1, .09), (1.6, .5, .06)], .15, .0005, sd()), 0)), p, g, pan, -11, -22, nome='pallone %d' % p, vero=True)
B_ = [x[0] for x in TP['pallone']['rimbalzi']]; palla(B_[1], -11, .35); palla(B_[2], -10, .05, 180)
FX(lay((ting(76, 1, sd(), 1.8), 0), (.7 * thud(1, sd(), 90), 0), (.5 * glide(420, (260, 220), .14, (1, .4, .2), 0, .02, sd()), 0)), 146, -5.5, -.3, -12, -16, nome='BONK')
for p, v in ((148.4, .42), (150.3, .30), (151.8, .2), (153, .13)): FX(ting(76, v, sd(), .5, .4), p, -9, -.3)
palla(153.6, -21, -.8, 175)
# E: ante, crollo, sbuffo, cartello, campanello
FX(pan_move(whoosh(.36, .92, (160, 700, 500), .7, sd()), -.8, -.1), 155.8, -14); FX(pan_move(whoosh(.36, .92, (160, 700, 500), .7, sd()), .8, .1), 155.8, -14)
FX(lay((knock(1, sd(), 98, .6), 0), (.9 * thud(1, sd(), 56), 0), (.4 * knock(.7, sd(), 150, .5), .03)), 161, -4.5, .15, -11, -17, nome='ante')
FX(lay((thud(.9, sd(), 78), 0), (.3 * squeak(.09, (520, 390), sd(), .2), .01)), 167, -10, -.35, nome='seduto')
for p in (169.6, 171): FX(whoosh(.12, .4, (700, 1500, 800), 1, sd()), p, -21, -.35)
FX(glide(620, (900, 1900), .22, (1, .12), .02, .25, sd(), 1, lambda x: x ** 1.4 * np.clip((1 - x) / .05, 0, 1)), 169.9, -19, -.3)
q = rng(77); t = tt(.75); vap = filt(q.normal(0, 1, len(t)) * np.minimum(t / .006, 1) * (np.exp(-t / .07) + .22 * np.exp(-t / .26)), ('bp', 2300, .55), ('hs', 7000, .7, -7)); FX(norm(vap), 173, -12, -.32, -12, -20)
FX(glide(300, (520, 460), .16, (1, .4, .2), 0, .05, sd()), B_[0], -19, .4, vero=True); FX(lay((glide(300, (760,), .07, (1, .3), 0, .05, sd(), 1, lambda x: np.sin(np.pi * x) ** .7), 0), (.8 * ting(81, .8, sd(), 1.2), .012)), 172.9, -10, -.32, nome='PUFF')
FX(ting(79, .55, sd(), .35, .5), 178, -12, -.4); q = rng(78); t = tt(.5); FX(norm(filt(q.normal(0, 1, len(t)) * np.minimum(t / .05, 1) * np.exp(-t / .12), ('bp', 2100, .6))), 188, -25, -.35)
FX(whoosh(.28, .85, (500, 1500, 500), .8, sd()), 174.6, -18, .35); FX(lay((knock(1, sd(), 180, .6), 0), (.6 * thud(.9, sd(), 72), 0), (.22 * ting(84, .5, sd(), .6, .5), .004)), 179, -7.5, .3, -11, -18, nome='Segui')
for i in range(4): FX(squeak(.07, ((560, 640), (640, 560))[i % 2], sd(), .2), (185, 189, 193, 199)[i], -28, -.3)                                # le punte dei piedi
FX(lay(*[(handbell(93, 1 - .06*i, 600 + i, 1), i * .055) for i in range(7)]), 203.6, -10.5, .45, -12, -16, nome='campanello')
FX(lay((ting(81, .9, sd(), 1.0, .2), 0), (.5 * knock(.6, sd(), 380, .3), 0)), 206, -9, -.32, nome='coperchio'); FX(whoosh(.3, .3, (500, 1500, 900), .8, sd()), 204.4, -19, .35)
FX(thud(.6, sd(), 80), 208, -15, -.35); FX(pan_move(whoosh(.4, .5, (180, 700, 400), .7, sd()), -.1, -.8), 206.4, -16); FX(pan_move(whoosh(.4, .5, (180, 700, 400), .7, sd()), .1, .8), 206.4, -16); FX(knock(.6, sd(), 120, .5), 212, -15, .5)

# ---------------- le musichette delle stanze (100 BPM, 1 movimento = 9 pose) ----------------
Q = lambda p, k: p + k * 2.25                                                                              # sedicesimi
def bs(m, p, v=.8, d=.32): P('mus', bass(m, v, sd(), d, 1.0), p, -8, 0, -20, -40)
def gt(ms, p, v=.6, g=-15, d=.2):
    for i, m in enumerate(ms): P('mus', mute_gtr(m, v, sd(), d, .14), p + .06 * i, g, -.25, -14, -26)
for i, p in enumerate((18, 22.5, 27, 31.5)): P('mus', lay((knock(.5, 40 + i, (640, 520)[i % 2], .1), 0)), p, -21, .1, -12)                       # A: tic tac, tutto fermo
bs(41, 18); bs(36, 27, .7)
for k in (0, 1, 3, 4, 5, 7): P('mus', glass(86 if k < 7 else 89, .7, 50 + k), Q(54, k), -20, .4, -12, -22)                                        # B: la telescrivente delle notizie
bs(38, 54); bs(33, 63, .75); bs(38, 67.5, .6, .15); gt((65, 69, 74), 58.5); gt((65, 69, 74), 67.5); P('mus', brush(.6, 61), 58.5, -21, .1); P('mus', brush(.6, 62), 67.5, -21, .1)
P('mus', pad((58, 62, 65, 69), 1.35, .25, .5, 1500, 63), 87, -17, 0, -14, -14); bs(34, 90, .7, .5); bs(36, 99, .7, .4)                              # C: le stelle
for i, (p, m) in enumerate(((90, 82), (92.25, 86), (94.5, 89), (96.75, 93), (99, 96), (103.5, 91))): P('mus', celesta(m, .6, 64 + i), p, -16.5, .4 - .12*i, -12, -13)
for i, p in enumerate((108, 112.5, 117, 121.5)): bs((36, 36, 37, 38)[i], p, .5 + .13*i, .16); P('mus', brush(.4 + .15*i, 70 + i), p + 2.25, -21 + i, .1)     # D: la fatica
for i, (p, m) in enumerate((135 + 2.25 * i, m) for i, m in enumerate((77, 81, 84, 81, 86, 84, 81, 84, 82, 79, 81, 84, 89))): P('mus', marimba(m, .85, 80 + i), p, -11, .35, -13, -22)      # la spiaggia nel frigo
for i in range(13):
    p = Q(135, i)
    if i % 4 in (2, 3) or i % 4 == 0: gt((69, 72, 77) if i < 8 else (70, 74, 79), p, (.7, 0, .8, .55)[i % 4], -15.5, .14)
    P('mus', shaker((.8, .4, .6, .45)[i % 4], 100 + i), p, -21, .2)
for m, p in ((41, 135), (48, 139.5), (41, 144), (45, 148.5), (46, 153), (48, 157.5), (41, 162)): bs(m, p, .8, .2)
for i, m in enumerate((65, 69, 72, 74, 79)): P('fin', celesta(m + 12 if i > 2 else m, .85, 120 + i), 183 + .10*i, -10.5, -.3 + .15*i, -12, -13)          # E: casa. Il logo
P('fin', brass((60, 65, 69, 74), .5, .7, 126), 183, -14, 0, -12, -16)
for m, p, d in ((41, 183, .5), (48, 192, .3), (46, 201, .3), (48, 205.5, .2), (41, 210, .3)): P('fin', bass(m, .85, sd(), d, 1.1), p, -7.5, 0, -20, -40)
for i, (p, m) in enumerate(((187.5, 84), (189.75, 81), (192, 77), (194.25, 81), (196.5, 84), (201, 86), (203.25, 82), (205.5, 86), (207.75, 88), (210, 89))): P('fin', celesta(m, .8, 130 + i), p, -11, .2, -12, -16); P('fin', .5 * kalimba(m, .8, 140 + i), p, -15, .2)
for p in (187.5, 196.5, 205.5, 214.5): P('fin', snap(.7, int(p)), p, -17, .15, -12, -20)
for i in range(14): P('fin', shaker((.7, .35)[i % 2], 150 + i), 183 + 2.25*i, -23, -.2)

# ---------------- missaggio ----------------
chiude = curve(F, [(0, 0), (2*158, 0), (2*164, 1), (2*169, 1), (2*175, 0), (F, 0)], 1); taglia = curve(F, [(0, 1), (2*163.6, 1), (2*164.6, 0), (2*173, 0), (2*175, 1), (F, 1)], .5); suona = curve(F, [(0, 1), (2*215.4, 1), (2*216.6, .15), (2*222, .1), (2*223, 1), (F, 1)], .5)
car, mus, fin = (cfilt(mx.bus(k), ('hp', 60)) for k in ('car', 'mus', 'fin')); mus = lp_sweep(mus, chiude * .85, 500) * taglia; fin = fin * suona; tn = duck(F, [T(p) for p in (50.4, 57.8, 126, 149, 164, 182, 215.6)], .35, .14)
L = dict(carillon=-5.5, stanze=5.5, finale=-1.5, effetti=2.5); car, mus, fin = car * db(L['carillon']) * (.6 + .4*tn), mus * db(L['stanze']) * tn, fin * db(L['finale'])
fx = cfilt(mx.bus('fx'), ('hp', 38), ('hs', 6500, .7, -3)) * db(L['effetti']); musica = car + mus + fin
full, info = master(cfilt(musica + fx, ('pk', 3000, .6, 1.5)), -14.0); fxo, _ = master(fx, -19.0)
write_wav(os.path.join(WORK, 'suono.wav'), full); write_wav(os.path.join(WORK, 'suono-effetti.wav'), fxo)      # pesanti: fuori da GitHub, si rifanno in 20 secondi
rep = report(os.path.join(QUI, 'suono-report.json'), 'suono.wav', full, fxo, mx.ev, info, extra=dict(musica_contro_effetti_lu=round(lufs(musica) - lufs(fx), 1), note_carillon=[(round(p, 1), n) for p, n in passaggi(1/8)]))
picture(os.path.join(WORK, 'suono-spettro.jpg'), full, mx.ev, F, [2*p for p in (0, 36, 73, 107, 132, 164, 183, 216)])
print('LUFS gruppi', {k: round(lufs(x * db(info['gain_db'])), 1) for k, x in dict(carillon=car, stanze=mus, finale=fin, effetti=fx).items()})
print({k: v for k, v in rep.items() if k not in ('events_effects', 'events_in_full_mix', 'file', 'samples')})
