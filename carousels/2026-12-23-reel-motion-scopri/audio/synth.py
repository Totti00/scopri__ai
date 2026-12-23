"""Piccola libreria di sintesi per i due Reel (solo numpy/scipy/numba, nessun campione).
Tutto a 48 kHz. Ogni pista e' un buffer CIRCOLARE lungo quanto il video: code, riverbero,
compressore e limiter girano in tondo, quindi il file si ripete senza scatto."""
import json, math, os, struct
import numpy as np
from numba import njit
from scipy import signal
from scipy.ndimage import minimum_filter1d

SR = 48000
FPS = 30
SPF = SR // FPS          # 1600 campioni per fotogramma


def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def db(x): return 10 ** (x / 20)
def tt(d): return np.arange(int(d * SR)) / SR
def rng(seed): return np.random.default_rng(seed)
def fade(x, a=0.0, r=0.01):
    x = x.copy(); n = int(r * SR); n = min(n, len(x))
    if n: x[-n:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n))
    m = min(int(a * SR), len(x))
    if m: x[:m] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, m))
    return x
def norm(x, p=1.0): return x * (p / (np.max(np.abs(x)) + 1e-12))


# ---------- filtri ----------
def bq(kind, f, q=0.707, g=0.0):
    """biquad RBJ -> sos"""
    w = 2 * np.pi * f / SR; c, s = np.cos(w), np.sin(w); al = s / (2 * q); A = 10 ** (g / 40)
    if kind == 'lp': b = [(1 - c) / 2, 1 - c, (1 - c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'hp': b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'bp': b = [al, 0, -al]; a = [1 + al, -2 * c, 1 - al]
    elif kind == 'pk': b = [1 + al * A, -2 * c, 1 - al * A]; a = [1 + al / A, -2 * c, 1 - al / A]
    else:
        r = 2 * np.sqrt(A) * al
        if kind == 'hs':
            b = [A * ((A + 1) + (A - 1) * c + r), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - r)]
            a = [(A + 1) - (A - 1) * c + r, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - r]
        else:
            b = [A * ((A + 1) - (A - 1) * c + r), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - r)]
            a = [(A + 1) + (A - 1) * c + r, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - r]
    b = np.array(b) / a[0]; a = np.array(a) / a[0]
    return np.concatenate([b, a])[None, :]
def filt(x, *stages):
    return signal.sosfilt(np.vstack([bq(*s) for s in stages]), x, axis=-1)
def cfilt(x, *stages):
    """filtro circolare (due giri, si tiene il secondo)"""
    y = filt(np.concatenate([x, x], axis=-1), *stages); return y[..., x.shape[-1]:]


@njit(cache=True, fastmath=True)
def _svf(x, fc, q, mode):
    y = np.zeros_like(x); a = 0.0; b = 0.0
    for i in range(len(x)):
        g = math.tan(math.pi * min(fc[i], 20000.0) / 48000.0); k = 1.0 / q[i]
        h = 1.0 / (1.0 + g * (g + k)); v3 = x[i] - b
        v1 = h * a + g * h * v3; v2 = b + g * h * a + g * g * h * v3
        a = 2 * v1 - a; b = 2 * v2 - b
        y[i] = v2 if mode == 0 else (k * v1 if mode == 1 else x[i] - k * v1 - v2)
    return y
def svf(x, fc, q=0.9, mode='bp'):
    n = len(x); fc = np.broadcast_to(np.asarray(fc, float), n).copy(); q = np.broadcast_to(np.asarray(q, float), n).copy()
    return _svf(np.asarray(x, float).copy(), fc, q, {'lp': 0, 'bp': 1, 'hp': 2}[mode])


# ---------- corde pizzicate ----------
@njit(cache=True, fastmath=True)
def _ks(ex, n, period, g, s):
    L = int(period - s - 0.3); fr = period - s - L; c = (1 - fr) / (1 + fr)
    buf = np.zeros(L); y = np.zeros(n); p = 0; last = 0.0; ax = 0.0; ay = 0.0
    for i in range(n):
        d = buf[p]; v = g * ((1 - s) * d + s * last); last = d
        ap = c * v + ax - c * ay; ax = v; ay = ap
        o = ap + (ex[i] if i < len(ex) else 0.0)
        buf[p] = o; y[i] = o; p += 1
        if p == L: p = 0
    return y
def string(f, dur, t60=1.0, damp=0.4, bright=3000, pos=0.18, seed=0):
    r = rng(seed); per = SR / f; n = int(dur * SR); m = int(per) + 1
    e = np.zeros(m + int(per) + 8); e[2] = 1.0; e[:m] += r.normal(0, .55 / np.sqrt(m), m)      # strappo netto + un po' di grana
    e = filt(e, ('lp', min(bright, 15000), 0.6)); e = signal.lfilter([1], [1, -np.exp(-2 * np.pi * 1.3 * f / SR)], e); k = max(1, int(per * pos))
    e[k:] -= 0.98 * e[:-k].copy(); e[:m] -= e[:m].mean()
    return _ks(e, n, per, 10 ** (-3 / (f * t60)), damp)
BODY = [('pk', 275, 3, 5), ('pk', 460, 4, 5), ('pk', 700, 3, 3), ('pk', 1250, 2, 2.5), ('pk', 2600, 1.4, 3), ('hs', 5200, .7, -9), ('hp', 110, .7)]
def pizz(m, vel=1.0, seed=0, dur=1.1, section=3):
    """pizzicato: tre archi quasi insieme, corda + cassa + polpastrello"""
    f = hz(m); r = rng(seed); out = np.zeros(int((dur + .03) * SR))
    for i in range(section):
        s = string(f * 2 ** (r.normal(0, 3.5) / 1200), dur, t60=np.clip(170 / f, .32, 1.1), damp=.45,
                   bright=1500 + 2600 * vel, pos=.13 + .1 * r.random(), seed=seed * 7 + i)
        d = int(r.uniform(0, .007) * SR) if i else 0; out[d:d + len(s)] += s * (1 if i == 0 else .6)
    out = filt(out, *BODY); t = tt(.03)
    th = filt(r.normal(0, 1, len(t)) * np.exp(-t / .004), ('bp', 480, 1.2)); out = norm(out)
    out[:len(t)] += .5 * th
    return fade(norm(out), .0006, .15) * vel
def mute_gtr(m, vel=1.0, seed=0, dur=.32, t60=.22):
    f = hz(m); s = string(f, dur, t60=t60, damp=.33, bright=2600 + 3600 * vel, pos=.11, seed=seed)
    s += .5 * string(f * 1.0015, dur, t60=t60 * .8, damp=.4, bright=2500, pos=.27, seed=seed + 1)
    s = filt(np.tanh(1.6 * norm(s)), ('hp', 160), ('pk', 1100, 1.2, 4), ('pk', 2500, 1.4, 3), ('hs', 5500, .7, -9))
    return fade(norm(s), .0004, .05) * vel
def bass(m, vel=1.0, seed=0, dur=.5, t60=1.6, growl=1.0):
    """contrabbasso pizzicato: corda scura, fondamentale piena, armoniche che si sentono dal telefono"""
    f = hz(m); r = rng(seed); s = norm(string(f, dur, t60=t60, damp=.5, bright=1100 + 900 * vel, pos=.2, seed=seed)); t = tt(dur)[:len(s)]
    s = .75 * s + .55 * np.sin(2 * np.pi * f * t + .3) * np.exp(-t / (t60 * .33)) * (1 - np.exp(-t / .004))
    s = .55 * s + .6 * np.tanh(2.4 * growl * s); s = filt(s, ('pk', 750, 1, 5), ('pk', 330, 1.2, 2.5), ('lp', 2800, .6), ('hp', 38))
    k = tt(.02); s[:len(k)] += .22 * filt(r.normal(0, 1, len(k)) * np.exp(-k / .003), ('bp', 1300, 1))
    return fade(norm(s), .001, min(.06, dur * .3)) * vel


# ---------- barre, campane, coperchi ----------
def modal(f, modes, dur, attack=.001, seed=0, beat=0.0):
    """modes = [(rapporto, ampiezza, t60)]"""
    t = tt(dur); r = rng(seed); y = np.zeros(len(t))
    for ra, a, d in modes:
        ff = f * ra
        if ff > 15000: continue
        a *= 1 / (1 + (ff / 7000) ** 4); e = np.exp(-6.91 * t / d)
        y += a * e * np.sin(2 * np.pi * ff * t + r.uniform(0, .6))
        if beat: y += .55 * a * e * np.sin(2 * np.pi * (ff + beat * r.uniform(.6, 1.4)) * t + r.uniform(0, 6))
    return y * (1 - np.exp(-t / attack))
def click(f, dur, seed, q=1.0):
    t = tt(dur * 6); return filt(rng(seed).normal(0, 1, len(t)) * np.exp(-t / dur), ('bp', f, q))
def lay(*parts):
    n = max(len(p) + int(o * SR) for p, o in parts); y = np.zeros(n)
    for p, o in parts: i = int(o * SR); y[i:i + len(p)] += p
    return y
def marimba(m, vel=1.0, seed=0):
    f = hz(m); d = np.clip(1.5 * (262 / f) ** .6, .35, 1.8)
    y = modal(f, [(1, 1, d), (3.98, .22 * vel, d * .28), (9.6, .06 * vel, d * .1)], d * .9, .0014, seed)
    return fade(norm(lay((y, 0), (.10 * click(700, .004, seed), 0))), 0, .05) * vel
def kalimba(m, vel=1.0, seed=0):
    f = hz(m); y = modal(f, [(1, 1, 1.1), (2.0, .12, .5), (5.6, .14 * vel, .18), (9.1, .03, .07)], 1.0, .0008, seed, 1.0)
    return fade(norm(lay((y, 0), (.16 * click(1800, .003, seed), 0))), 0, .1) * vel
def celesta(m, vel=1.0, seed=0):
    """celesta / carillon: martelletto di feltro, fondamentale pura, un filo di metallo"""
    f = hz(m); d = np.clip(2.0 * (523 / f) ** .5, .9, 2.4)
    y = modal(f, [(1, 1, d), (2.003, .17, d * .5), (3.01, .07, d * .3), (4.05, .13 * vel, d * .16), (6.27, .05 * vel, .1)], d * .8, .0009, seed, .7)
    return fade(norm(lay((y, 0), (.10 * click(2600, .0025, seed), 0))), 0, .2) * vel
def ting(m, vel=1.0, seed=0, dur=1.9, dark=0.0):
    """coperchio di pentola smaltato: nota chiara + modi di piastra a coppie che battono, si spegne presto in alto"""
    f = hz(m)
    md = [(1, 1, 1.5), (1.504, .30, .75), (2.0, .34, .8), (2.76, .34, .42), (3.51, .2, .28), (4.62, .16, .16), (5.43, .1, .1)]
    y = modal(f, [(a, b * (1 - dark * min(1, (a - 1) / 3)), c) for a, b, c in md], dur, .0004, seed, 3.2)
    cl = .35 * click(2900, .0018, seed, .8); body = .14 * modal(f * .5, [(1, 1, .12)], .2, .001, seed)
    return fade(norm(lay((y, 0), (cl, 0), (body, 0))), 0, .5) * vel
def handbell(m, vel=1.0, seed=0, shakes=3, gap=.075):
    """campanella: piu' battute ravvicinate che calano, come un coperchio che dondola"""
    f = hz(m); parts = []
    for i in range(shakes):
        y = modal(f * (1 if i % 2 == 0 else 2 ** (0 / 12)), [(1, 1, 1.0), (2.01, .5, .55), (2.99, .26, .3), (4.2, .16, .16), (.5, .15, .5)], 1.2, .0006, seed + i, 2.2)
        parts.append((y * .62 ** i, i * gap)); parts.append((.25 * .6 ** i * click(3300, .0015, seed + i), i * gap))
    return fade(norm(lay(*parts)), 0, .3) * vel
def glass(m, vel=1.0, seed=0):
    f = hz(m); return fade(norm(lay((modal(f, [(1, 1, .55), (2.32, .4, .25), (4.25, .18, .1)], .7, .0004, seed, 2), 0), (.2 * click(3500, .001, seed), 0))), 0, .1) * vel


# ---------- batteria ----------
def kick(vel=1.0, seed=0, f0=48, dur=.3, thump=1.0):
    t = tt(dur); f = f0 + 95 * np.exp(-t / .022) + 150 * np.exp(-t / .004)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .085); y = np.tanh(1.5 * y)
    y += thump * .34 * np.sin(2 * np.pi * np.cumsum(170 + 180 * np.exp(-t / .012)) / SR) * np.exp(-t / .03)
    return fade(norm(lay((y, 0), (.12 * thump * click(2100, .002, seed), 0))), .0003, .05) * vel
def snap(vel=1.0, seed=0):
    r = rng(seed); t = tt(.16); f = 1750 * r.uniform(.94, 1.06); n = r.normal(0, 1, len(t))
    a = filt(n * np.exp(-t / .011), ('bp', f, 3)) * 2.2 + filt(n * np.exp(-t / .005), ('bp', f * 1.75, 2.2)) + .5 * filt(n * np.exp(-t / .035), ('bp', f * .72, 1.5))
    pre = .3 * click(2300, .0012, seed + 1)
    return fade(norm(lay((a, .004), (pre, 0))), 0, .03) * vel
def clap(vel=1.0, seed=0):
    r = rng(seed); y = []
    for i, o in enumerate([0, .0085, .0165, .024]):
        t = tt(.16 if i == 3 else .012); y.append((filt(r.normal(0, 1, len(t)) * np.exp(-t / (.034 if i == 3 else .004)), ('bp', 1250 * r.uniform(.9, 1.1), 1.3), ('hs', 5500, .7, -6)) * (.7 + .3 * (i == 3)), o))
    return fade(norm(lay(*y)), 0, .03) * vel
def snare(vel=1.0, seed=0, paper=.5):
    r = rng(seed); t = tt(.22); n = r.normal(0, 1, len(t))
    y = .7 * np.sin(2 * np.pi * np.cumsum(192 + 60 * np.exp(-t / .01)) / SR) * np.exp(-t / .045) + .35 * np.sin(2 * np.pi * 331 * t) * np.exp(-t / .03)
    y += .8 * filt(n * np.exp(-t / .045), ('bp', 2300, .6), ('hs', 6000, .7, -5)); y = lay((y, 0), (paper * flap(1, seed), 0), (paper * .6 * flap(1, seed + 1), .011))
    return fade(norm(np.tanh(1.3 * y)), 0, .04) * vel
def brush(vel=1.0, seed=0, dur=.14, tone=2600):
    r = rng(seed); t = tt(dur); e = np.minimum(t / .006, 1) * np.exp(-t / (dur * .28)); g = .6 + .4 * filt(r.normal(0, 1, len(t)), ('lp', 160)) * 12
    return fade(norm(filt(r.normal(0, 1, len(t)) * e * np.clip(g, .1, 2), ('bp', tone, .6), ('hs', 6000, .7, -8))), 0, .02) * vel
def swirl(dur, seed=0, tone=1900):
    r = rng(seed); t = tt(dur); e = np.sin(np.pi * t / dur) ** 1.3; f = tone * 2 ** (.7 * np.sin(2 * np.pi * t / dur - 1))
    n = r.normal(0, 1, len(t)) * (1 + 3 * np.abs(filt(r.normal(0, 1, len(t)), ('lp', 60)) * 14))
    return norm(svf(n, f, .8) * e)
def shaker(vel=1.0, seed=0, dur=.075):
    r = rng(seed); t = tt(dur); e = np.minimum(t / .014, 1) ** 2 * np.exp(-np.maximum(t - .014, 0) / .016)
    return fade(norm(filt(r.normal(0, 1, len(t)) * e, ('bp', 4800, 1.1), ('hs', 8000, .7, -8))), 0, .01) * vel
def hat(vel=1.0, seed=0, dur=.045):
    r = rng(seed); t = tt(dur * 5); n = r.normal(0, 1, len(t)) + .6 * sum(np.sign(np.sin(2 * np.pi * f * t)) for f in (3170, 4230, 5410))
    return fade(norm(filt(n * np.exp(-t / dur), ('bp', 5600, .9), ('hp', 2800), ('hs', 9000, .7, -8))), .0003, .01) * vel


# ---------- carta, legno, aria ----------
def flap(vel=1.0, seed=0, size=1.0):
    """un'anta di carta: fruscio breve + schiaffo cavo"""
    r = rng(seed); t = tt(.055); n = r.normal(0, 1, len(t)); f = r.uniform(620, 1500) / size
    a = filt(n * np.exp(-t / r.uniform(.003, .007)), ('bp', f, 2.0)) * 1.8 + .8 * filt(n * np.exp(-t / .0035), ('bp', f * 2.6, 1.2))
    a += .35 * np.sin(2 * np.pi * f * .45 * t) * np.exp(-t / .008)
    p = tt(.02); pre = .16 * filt(r.normal(0, 1, len(p)) * (p / .02) ** 2, ('bp', 3300, .7))
    return fade(norm(lay((pre, 0), (a, .012))), 0, .01) * vel          # lo schiaffo cade a +12 ms (FLAP_PRE)
FLAP_PRE = .012
def rustle(dur, seed=0, grains=60, tone=2400):
    """pagina che si muove: tanti piccoli scricchiolii"""
    r = rng(seed); y = np.zeros(int((dur + .05) * SR))
    for i in range(grains):
        u = r.beta(1.6, 2.2); p = int(u * dur * SR); d = r.uniform(.002, .012); t = tt(d * 4)
        g = filt(r.normal(0, 1, len(t)) * np.exp(-t / d), ('bp', tone * 2 ** r.uniform(-1, .8), 1.3)) * r.uniform(.2, 1) ** 2; y[p:p + len(g)] += g[:len(y) - p]
    return norm(filt(y, ('hs', 6500, .7, -6)))
def knock(vel=1.0, seed=0, f=210, card=.5):
    r = rng(seed); k = r.uniform(.97, 1.03)
    y = modal(f * k, [(1, 1, .16), (1.62, .7, .12), (2.41, .6, .09), (3.7, .45, .06), (5.6, .3, .04), (8.2, .18, .025)], .28, .0005, seed)
    y = lay((y, 0), (.5 * click(1500, .003, seed), 0), (card * .6 * click(420, .012, seed + 1, .8), 0))
    return fade(norm(np.tanh(1.4 * norm(y))), 0, .04) * vel
def whoosh(dur, peak=.7, f=(300, 2200, 500), q=.75, seed=0, air=.35, width=.5):
    """aria stereo: filtro che sale e scende, l'intensita' arriva al massimo in `peak` (0..1)"""
    n = int(dur * SR); u = np.arange(n) / n; out = []
    e = np.where(u < peak, np.sin(.5 * np.pi * np.clip(u / peak, 0, 1)) ** 2.6, np.cos(.5 * np.pi * np.clip((u - peak) / (1 - peak), 0, 1)) ** 1.6)
    lf = np.interp(u, [0, peak, 1], np.log2(f)); lf = signal.savgol_filter(lf, (n // 8) | 1, 2); base = rng(seed).normal(0, 1, n)
    for ch in (1, 2):
        x = base * (1 - width) + rng(seed + ch).normal(0, 1, n) * width; fc = 2 ** lf
        y = svf(x, fc, q) + air * .4 * svf(x, np.minimum(fc * 2.7, 6500), .7) + .5 * svf(x, fc * .45, .9); out.append(y * e)
    y = filt(np.array(out), ('lp', 5500, .6), ('hp', 140)); return y / np.max(np.abs(y))
def pan_move(st, p0, p1, curve=1.0):
    """fa attraversare lo spazio a un suono stereo (o mono)"""
    st = np.atleast_2d(st); m = st.mean(0); u = np.linspace(0, 1, st.shape[1]) ** curve; p = p0 + (p1 - p0) * u; a = (p + 1) * np.pi / 4
    s = st - m if st.shape[0] == 2 else 0
    return np.array([m * np.cos(a), m * np.sin(a)]) * 1.414 + .5 * s
def thud(vel=1.0, seed=0, f0=62):
    """atterraggio caldo e morbido"""
    t = tt(.5); y = np.sin(2 * np.pi * np.cumsum(f0 + 60 * np.exp(-t / .03)) / SR) * np.exp(-t / .13) + .4 * np.sin(2 * np.pi * np.cumsum(190 + 90 * np.exp(-t / .02)) / SR) * np.exp(-t / .05)
    return fade(norm(lay((y * (1 - np.exp(-t / .002)), 0), (.35 * click(380, .02, seed, .7), 0))), 0, .1) * vel
def glide(f0, f1, dur, harm=(1, .12, .04), vib=0., breath=.05, seed=0, curve=1.0, env=None):
    """fischio/voce che scivola da f0 a f1"""
    n = int(dur * SR); u = np.arange(n) / n; t = np.arange(n) / SR
    f = np.exp(np.interp(u ** curve, np.linspace(0, 1, len(np.atleast_1d(f1)) + 1), np.log(np.concatenate([[f0], np.atleast_1d(f1)]))))
    f = signal.savgol_filter(f, max(5, (n // 7) | 1), 2) * (1 + vib * np.sin(2 * np.pi * 5.6 * t) * np.minimum(u * 3, 1)); ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(a * np.sin((i + 1) * ph) for i, a in enumerate(harm)); y /= sum(harm)
    y += breath * 3 * svf(rng(seed).normal(0, 1, n), f, 4)
    e = np.sin(np.pi * u ** .7) ** .8 if env is None else env(u)
    return y * e
def squeak(dur, f, seed=0, rough=.25, reson=(900, 1900, 2900)):
    """cigolio / gomma: denti di sega irregolari dentro risonanze. f = curva di altezza"""
    n = int(dur * SR); u = np.arange(n) / n; r = rng(seed); fr = np.exp(np.interp(u, np.linspace(0, 1, len(f)), np.log(f)))
    j = signal.savgol_filter(np.repeat(r.normal(0, 1, n // 240 + 1), 240)[:n], 481, 2); ph = np.cumsum(fr * (1 + rough * .12 * j)) / SR
    x = sum(np.sin(2 * np.pi * k * ph) / k ** .8 for k in range(1, 7)); x *= 1 + rough * j
    y = sum(filt(x, ('bp', q, 5)) for q in reson) + .3 * x; return fade(norm(filt(y, ('hp', 250), ('hs', 5000, .7, -10))), .006, min(.03, dur * .3)) * np.sin(np.pi * np.clip(u, .02, .98)) ** .5
def bubbles(dur, count, seed=0, lo=500, hi=1700):
    r = rng(seed); y = np.zeros((2, int((dur + .2) * SR)))
    for i in range(count):
        d = r.uniform(.03, .085); t = tt(d); f = r.uniform(lo, hi); b = np.sin(2 * np.pi * np.cumsum(f * (1 + .7 * (t / d) ** 1.5)) / SR) * np.exp(-t / (d * .35)) * (1 - np.exp(-t / .0015))
        p = int(r.uniform(0, dur) * SR); a = (r.uniform(-.8, .8) + 1) * np.pi / 4; b = fade(b, 0, .008) * r.uniform(.25, 1)
        y[0, p:p + len(b)] += b * np.cos(a); y[1, p:p + len(b)] += b * np.sin(a)
    return y / np.max(np.abs(y))


# ---------- tenuti ----------
def saws(f, dur, voices=5, det=9, seed=0, kmax=24, fmax=6000):
    t = tt(dur); r = rng(seed); y = np.zeros((2, len(t)))
    for v in range(voices):
        ff = f * 2 ** ((v - (voices - 1) / 2) * det / max(1, voices - 1) / 1200); ph = 2 * np.pi * ff * t + r.uniform(0, 6)
        s = sum(np.sin(k * ph + k * .3 * v) / k for k in range(1, kmax) if k * ff < fmax); a = (.75 * (2 * v / max(1, voices - 1) - 1) + 1) * np.pi / 4
        y += np.array([s * np.cos(a), s * np.sin(a)])
    return y / voices
def pad(ms, dur, att=.18, rel=.35, cut=1300, seed=0):
    """archi in sordina, morbidi"""
    y = sum(saws(hz(m), dur + rel, seed=seed + i, kmax=14, fmax=4000) for i, m in enumerate(ms)); t = tt(dur + rel)[:y.shape[1]]
    e = np.minimum(t / att, 1) ** 1.3 * np.clip((dur + rel - t) / rel, 0, 1) ** 1.4
    return norm(filt(y, ('lp', cut, .6), ('hp', 180)) * e)
def brass(ms, dur=.2, vel=1.0, seed=0):
    """stab di ottoni: il suono si apre e si chiude, piccola salita d'intonazione"""
    n = int((dur + .1) * SR); t = np.arange(n) / SR; out = np.zeros((2, n)); r = rng(seed); e = np.minimum(t / .012, 1) * np.clip((dur + .08 - t) / .07, 0, 1) * (.72 + .28 * np.exp(-t / .06))
    cut = 500 + (2600 + 1400 * vel) * np.minimum(t / .022, 1) * np.exp(-t / .16)
    for i, m in enumerate(ms):
        for ch in (0, 1):
            f = hz(m) * 2 ** (r.normal(0, 4) / 1200) * (1 - .035 * np.exp(-t / .012)); ph = 2 * np.pi * np.cumsum(f) / SR
            s = sum(np.sin(k * ph + r.uniform(0, 1)) / k ** .85 for k in range(1, 20) if k * hz(m) < 7000); out[ch] += s
    out = np.array([svf(o, cut, .8, 'lp') for o in out]) * e; out = filt(out, ('pk', 1300, 1, 3), ('hp', 190))
    return norm(np.tanh(1.2 * norm(out))) * vel
def organ(ms, dur=.2, vel=1.0, seed=0):
    t = tt(dur + .04); y = np.zeros(len(t))
    for m in ms:
        f = hz(m); y += sum(a * np.sin(2 * np.pi * f * h * t * (1 + .0008 * np.sin(2 * np.pi * 6.5 * t))) for h, a in ((.5, .5), (1, 1), (1.5, .45), (2, .6), (3, .35), (4, .22), (6, .1)) if f * h < 6000)
    y *= np.minimum(t / .003, 1) * np.clip((dur + .04 - t) / .035, 0, 1); y[:int(.03 * SR)] += .5 * click(2200, .002, seed)[:int(.03 * SR)].copy() if len(click(2200, .002, seed)) >= int(.03 * SR) else 0
    return norm(np.tanh(.6 * y)) * vel


# ---------- spazio ----------
def make_ir(t60=(1.4, 1.2, .7), pre=.012, dur=1.8, seed=1, hi=6500, er=6):
    n = int(dur * SR); t = np.arange(n) / SR; r = rng(seed); out = []
    for ch in range(2):
        x = r.normal(0, 1, n); lo = filt(x, ('lp', 350)); up = filt(x, ('hp', 2200)); mid = x - lo - up
        y = lo * 10 ** (-3 * t / t60[0]) * .7 + mid * 10 ** (-3 * t / t60[1]) + up * 10 ** (-3 * t / t60[2]) * .8
        y *= 1 - np.exp(-t / .018)
        for i in range(er): y[int(r.uniform(.003, .045) * SR)] += r.choice([-1, 1]) * r.uniform(3, 9) * .8 ** i
        y = np.concatenate([np.zeros(int(pre * SR)), y]); y = fade(filt(y, ('lp', hi, .6), ('hp', 170)), 0, .2); out.append(y / np.sqrt(np.sum(y ** 2)))
    return np.array(out)
def cconv(x, ir):
    n = x.shape[-1]; h = np.zeros((2, n))
    for i in range(0, ir.shape[1], n): s = ir[:, i:i + n]; h[:, :s.shape[1]] += s
    return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), n)


class Mix:
    """buffer circolari per gruppo ('musica' / 'effetti'), ognuno con le sue mandate di riverbero"""
    def __init__(s, frames, irs):
        s.N = frames * SPF; s.irs = irs; s.dry = {}; s.snd = {}; s.ev = []
    def buf(s, d, k): return d.setdefault(k, np.zeros((2, s.N)))
    def put(s, bus, x, t, g=0.0, pan=0.0, send=None):
        """g in dB; t in secondi (anche negativo: gira); send = {'room': dB}"""
        x = np.asarray(x); a = (np.clip(pan, -1, 1) + 1) * np.pi / 4
        if x.ndim == 1: x = np.array([x * np.cos(a), x * np.sin(a)]) * 1.189
        elif pan: x = x * np.array([[min(1, 1 - pan)], [min(1, 1 + pan)]])
        x = x * db(g); i0 = int(round(t * SR)); idx = (i0 + np.arange(x.shape[1])) % s.N
        for ch in (0, 1): np.add.at(s.buf(s.dry, bus)[ch], idx, x[ch])
        for k, v in (send or {}).items():
            for ch in (0, 1): np.add.at(s.buf(s.snd, (bus, k))[ch], idx, x[ch] * db(v))
    def mark(s, name, frame): s.ev.append((name, float(frame)))
    def bus(s, *names, dry_fx=None):
        y = np.zeros((2, s.N))
        for n in names:
            if n in s.dry: y += s.dry[n]
            for (b, k), x in s.snd.items():
                if b == n: y += cconv(x, s.irs[k])
        return y


def curve(frames, pts, smooth=2):
    """automazione circolare: pts = [(fotogramma, valore)] -> un valore per campione"""
    N = frames * SPF; p = sorted((f % frames if f != frames else f, v) for f, v in pts); f = np.array([a for a, _ in p]); v = np.array([b for _, b in p], float)
    f = np.concatenate([[f[-1] - frames], f, [f[0] + frames]]); v = np.concatenate([[v[-1]], v, [v[0]]]); y = np.interp(np.arange(N) / SPF, f, v)
    w = np.hanning(int(smooth * SPF) | 1); w /= w.sum(); h = np.zeros(N); h[:len(w)] = w; h = np.roll(h, -(len(w) // 2)); return np.fft.irfft(np.fft.rfft(y) * np.fft.rfft(h), N)
def duck(frames, times, depth=.35, rel=.16):
    """sidechain: abbassa quando suona la cassa"""
    N = frames * SPF; g = np.ones(N); m = int(rel * 3 * SR); t = np.arange(m) / SR; e = 1 - depth * np.minimum(t / .004, 1) * np.exp(-t / rel)
    for x in times: i = (int(x * SR) + np.arange(m)) % N; g[i] = np.minimum(g[i], e)
    return g
def lp_sweep(x, amount, fc=700, floor=.10):
    """sott'acqua: dissolvenza continua fra copie sempre piu' scure (fase zero, nessun pettine)"""
    N = x.shape[-1]; fr = np.fft.rfftfreq(N, 1 / SR); X = np.fft.rfft(x); cuts = [20000, 7000, 3000, 1500, fc]; out = np.zeros_like(x); pos = np.clip(amount, 0, 1) * (len(cuts) - 1)
    for i, c in enumerate(cuts):
        w = np.clip(1 - np.abs(pos - i), 0, 1)
        if i == 0: y = x
        else: H = 1 / np.sqrt(1 + (fr / c) ** 4); H = H + floor * (1 - H) * (i / (len(cuts) - 1)); y = np.fft.irfft(X * H, N)
        out += y * w
    return out


# ---------- finale: compressore, limiter, misure ----------
@njit(cache=True, fastmath=True)
def _comp(det, thr, ratio, att, rel):
    g = np.zeros(len(det)); e = 0.0
    for i in range(len(det)):
        o = max(0.0, det[i] - thr) * (1 - 1 / ratio); c = att if o > e else rel; e = c * e + (1 - c) * o; g[i] = e
    return g
def compress(x, thr=-18, ratio=2.0, att=.02, rel=.16):
    p = np.convolve(np.concatenate([(x ** 2).mean(0)] * 2), np.ones(240) / 240, 'same'); d = 10 * np.log10(p + 1e-9)
    g = _comp(d, thr, ratio, math.exp(-1 / (att * SR)), math.exp(-1 / (rel * SR)))[x.shape[1]:]
    return x * 10 ** (-g / 20), float(g.max())
def upsample4(x):
    N = x.shape[-1]; X = np.fft.rfft(x); Y = np.zeros((*x.shape[:-1], 2 * N + 1), complex); Y[..., :X.shape[-1]] = X; return np.fft.irfft(Y, 4 * N) * 4
def true_peak(x): return 20 * np.log10(np.max(np.abs(upsample4(x))) + 1e-12)
@njit(cache=True)
def _rel(g, c):
    y = np.empty_like(g); e = 1.0
    for i in range(len(g)): e = min(g[i], 1 - (1 - e) * c); y[i] = e
    return y
def limiter(x, ceil=-1.3, look=.004, rel=.07):
    N = x.shape[1]; pk = np.abs(upsample4(x)).max(0).reshape(N, 4).max(1); g = np.minimum(1, db(ceil) / (pk + 1e-9)); w = int(look * SR) | 1
    g = minimum_filter1d(g, 2 * w + 1, mode='wrap'); g = _rel(np.concatenate([g, g]), math.exp(-1 / (rel * SR)))[N:]
    h = np.hanning(w + 2)[1:-1]; h /= h.sum(); k = np.zeros(N); k[:w] = h; k = np.roll(k, -(w // 2)); g = np.fft.irfft(np.fft.rfft(g) * np.fft.rfft(k), N)
    return x * g, float(-20 * np.log10(g.min()))
def kweight(x):
    s = np.array([[1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585], [1, -2, 1, 1, -1.99004745483398, .99007225036621]])
    return signal.sosfilt(s, np.concatenate([x, x], -1))[..., x.shape[-1]:]
def lufs(x, loops=1):
    y = kweight(x); y = np.concatenate([y, y[:, :int(.4 * SR)]], 1); b = int(.4 * SR); h = b // 4; c = np.cumsum(np.concatenate([[0], (y ** 2).sum(0)])); i = np.arange(0, y.shape[1] - b, h)
    z = (c[i + b] - c[i]) / b; l = -.691 + 10 * np.log10(z + 1e-12); z = z[l > -70]; l = l[l > -70]; th = -.691 + 10 * np.log10(z.mean()) - 10; return float(-.691 + 10 * np.log10(z[l > th].mean()))
def master(x, target=-14.0, ceil=-1.25, thr=-20, ratio=1.8):
    x = x * db(-20 - lufs(x)); x, gr = compress(x, thr, ratio); g = target - lufs(x)
    for _ in range(8):
        y, lr = limiter(x * db(g), ceil); e = target - lufs(y); g += e
        if abs(e) < .03: break
    return y, dict(bus_comp_max_db=round(gr, 1), limiter_max_db=round(lr, 1), gain_db=round(g, 1))
def write_wav(path, x):
    x = np.clip(x.T + 0, -1, 1); r = rng(5); d = (r.random(x.shape) - r.random(x.shape)) / 2 ** 23; v = np.round((x + d) * (2 ** 23 - 1)).astype('<i4'); b = np.clip(v, -2 ** 23, 2 ** 23 - 1).astype('<i4').view(np.uint8).reshape(-1, 4)[:, :3].tobytes()
    with open(path, 'wb') as f:
        f.write(b'RIFF' + struct.pack('<I', 36 + len(b)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, 2, SR, SR * 6, 6, 24) + b'data' + struct.pack('<I', len(b)) + b)


# ---------- controlli ----------
def onset_env(x, hop=48, win=192):
    """aumento di energia per bande, passo 1 ms"""
    f = np.fft.rfft(np.lib.stride_tricks.sliding_window_view(np.concatenate([x[-win // 2:], x, x[:win]]), win)[::hop] * np.hanning(win)); m = np.log1p(300 * np.abs(f)); fl = np.maximum(m - np.roll(m, 4, 0), 0).sum(1); return fl[:len(x) // hop]
def onset_check(x, events, tol=2.5):
    e = onset_env(x.mean(0)); n = len(e); res = []
    for name, fr in events:
        c = int(fr * 1000 / FPS); w = int(tol * 1000 / FPS); i = np.arange(c - w, c + w + 1); v = e[i % n]
        thr = .5 * v.max(); j = np.flatnonzero((v >= thr) & (v >= np.roll(v, 1)) & (v >= np.roll(v, -1))); k = j[np.argmin(np.abs(j - w))] if len(j) else w
        res.append(dict(event=name, frame=fr, error_frames=round(float((k - w) * FPS / 1000), 2), strength=round(float(v[k] / (np.median(e) + 1e-9)), 1)))
    return res
def seam(x):
    """lo scalino fra ultimo e primo campione confrontato con gli scalini normali li' intorno"""
    d = np.abs(np.diff(np.concatenate([x[:, -4800:], x[:, :4800]], 1))); j = d[:, 4799].max(); return dict(jump=float(j), local_p99=float(np.percentile(d, 99)), ok=bool(j <= np.percentile(d, 99.9)))
def bands(x):
    p = (np.abs(np.fft.rfft(x)) ** 2).sum(0); f = np.fft.rfftfreq(x.shape[1], 1 / SR); t = p.sum(); out = {}
    for a, b in ((20, 120), (120, 250), (250, 700), (700, 2000), (2000, 4000), (4000, 6000), (6000, 10000), (10000, 20000)): out[f'{a}-{b}'] = round(float(10 * np.log10(p[(f >= a) & (f < b)].sum() / t + 1e-12)), 1)
    return out
def picture(path, x, events=(), frames=None, bars=(), w=1500, h=420):
    from PIL import Image, ImageDraw
    m = x.mean(0); n = 4096; hop = len(m) / w; pd = np.concatenate([m[-n // 2:], m, m[:n]]); S = np.array([np.abs(np.fft.rfft(pd[int(i * hop):int(i * hop) + n] * np.hanning(n))) for i in range(w)]).T
    fr = np.geomspace(50, 16000, h); S = 20 * np.log10(S[np.round(fr / SR * n).astype(int)] + 1e-6); S = np.clip((S - S.max() + 75) / 75, 0, 1)[::-1]
    im = np.stack([np.clip(S * 1.6 - .5, 0, 1), np.clip(S * 1.3 - .1, 0, 1) ** 1.5, np.clip(S * 1.7, 0, 1) * (1 - .3 * S)], -1); I = Image.new('RGB', (w, h + 190), (12, 12, 16)); I.paste(Image.fromarray((im * 255).astype('uint8')), (0, 0)); d = ImageDraw.Draw(I)
    k = m[:len(m) // w * w].reshape(w, -1)
    for i in range(w): d.line([(i, h + 75 - 70 * k[i].max()), (i, h + 75 - 70 * k[i].min())], fill=(133, 149, 255))
    for f0 in (100, 250, 1000, 4000, 6000): y = h - 1 - np.searchsorted(fr, f0); d.line([(0, y), (12, y)], fill=(255, 255, 255)); d.text((14, y - 5), str(f0), fill=(255, 255, 255))
    for b in bars: d.line([(b / frames * w, 0), (b / frames * w, h + 150)], fill=(90, 90, 110))
    for i, (nm, f0) in enumerate(events): X = f0 % frames / frames * w; d.line([(X, h), (X, h + 150)], fill=(255, 120, 90)); d.text((X + 1, h + 146 + (i % 4) * 10), nm[:14], fill=(230, 230, 230))
    I.save(path, quality=88)
def report(path, name, full, fx, events, info, music=None, extra=None):
    ph = cfilt(full, ('hp', 250), ('hp', 250)); fxon = onset_check(fx, events); fuon = onset_check(full, events)
    rep = dict(file=name, seconds=full.shape[1] / SR, samples=full.shape[1], lufs=round(lufs(full), 2), true_peak_dbtp=round(float(true_peak(full)), 2), effects_lufs=round(lufs(fx), 2), effects_true_peak_dbtp=round(float(true_peak(fx)), 2),
               loop_seam=seam(full), loop_seam_effects=seam(fx), phone_250hz_highpass=dict(lufs=round(lufs(ph), 2), loss_lu=round(lufs(full) - lufs(ph), 2)), bands_db=bands(full),
               mono_loss_db=round(float(10 * np.log10((full ** 2).mean() / (np.mean(full.mean(0) ** 2) + 1e-12))), 2), short_term_lufs_per_second=[round(lufs(full[:, i:i + SR]), 1) for i in range(0, full.shape[1] - SR // 2, SR)], master=info,
               onset_max_error_frames=max(abs(o['error_frames']) for o in fxon), events_effects=fxon, events_in_full_mix=fuon)
    rep.update(extra or {}); json.dump(rep, open(path, 'w'), indent=1); return rep
