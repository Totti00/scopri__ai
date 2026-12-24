"""Il film in ciclo: 228 pose, 15 al secondo (15,2 secondi). I tempi e le pose chiave stanno TUTTI in tempi.json; qui c'e' solo come si muovono i pezzi.

    flock .../render.lock venv/bin/python film.py CARTELLA --k .3333 --s 14 [--da 0 --a 228] [--passo 1] [--rifai] [--leggero]
    venv/bin/python film.py controlla            # numeri: guanto-manico, urti, bordi (senza render)
    venv/bin/python film.py filma CARTELLA video.mp4 foglio.jpg

La scena si costruisce una volta sola; per ogni posa si aggiorna quello che si muove. Le pose gia' fatte si saltano.
CANALI di tempi.json (ogni chiave: {"t": posa, canale: valore}; "e" = come ci si arriva: io morbido, o parte forte, i parte piano, l dritto, h scatta)
  base [x, y, giro]  bacino [x, y, z]  schiena [indietro, lato]  testa [su, giro, lato]  sguardo [x, z]  palpebre 1=aperte .1=chiuse
  mano [x, y, z, rx, ry, rz] guanto libero, nello spazio del busto   aggrappa 0..1 = guanto sul bordo del coperchio
  presa [punto sul manico, verso del polso x y z]   piede_l / piede_r [x, y, z, giro, punta in su] nel mondo
  coperchio [x, z, storto]  schiaccia  segui 0..1 = quanto il corpo segue la manovella  sedere 0..1  tremito  respiro  ciuffo
  a scatto: occhi, bocca, forma, capelli
"""
import sys, os, math, time, json
sys.dont_write_bytecode = True
ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np
import foto as F
import bpy, robot
from foto import S
from mathutils import Vector, Matrix, Euler
QUI = os.path.dirname(os.path.abspath(__file__)); TP = json.load(open(QUI + '/tempi.json')); N = TP['pose']; EV = TP['eventi']
T, RX = Matrix.Translation, lambda a, k: Matrix.Rotation(math.radians(a), 4, k)
rot = lambda e: Euler([math.radians(a) for a in e]).to_matrix().to_4x4()
SC, HZ = F.SC, robot.HIP_Z; TX, TY, Z0, P, H = S.TX, S.TY, S.Z0, S.P, S.H

# ---------------------------------------------------------------- tempi
EASE = {'l': lambda x: x, 'io': lambda x: x*x*(3 - 2*x), 'o': lambda x: 1 - (1 - x)**2.4, 'i': lambda x: x**2.2, 'h': lambda x: float(x >= 1)}
SCATTO = ('occhi', 'bocca', 'forma', 'capelli')
def _canali():
    C = {}
    for k in sorted(TP['chiavi'], key=lambda k: k['t']):
        for c, v in k.items():
            if c not in ('t', 'e', 'nota'): C.setdefault(c, []).append((k['t'], v, k.get('e', 'io')))
    return C
CAN = _canali()
def val(c, t):
    K = CAN[c]; K = [(K[-1][0] - N, *K[-1][1:])] + K + [(K[0][0] + N, *K[0][1:])]
    for a, b in zip(K, K[1:]):
        if a[0] <= t < b[0]:
            if c in SCATTO: return a[1]
            x = EASE[b[2]]((t - a[0])/(b[0] - a[0])); va, vb = np.array(a[1], float), np.array(b[1], float); return va + (vb - va)*x
    raise ValueError((c, t))
def pchip(K, t):
    """curva monotona fra le chiavi (niente gobbe): per la manovella"""
    x, y = np.array(K, float).T; h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x)-1):
        if d[i-1]*d[i] > 0: w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/d[i-1]+w2/d[i])
    i = int(np.clip(np.searchsorted(x, t, 'right')-1, 0, len(h)-1)); s = (t-x[i])/h[i]
    return y[i]*(1+2*s)*(1-s)**2+h[i]*m[i]*s*(1-s)**2+y[i+1]*s*s*(3-2*s)+h[i]*m[i+1]*s*s*(s-1)
GK = [(t, v) for t, v in TP['giro']]; DG = GK[-1][1] - GK[0][1]
GK = [(t - N, v - DG) for t, v in GK[-4:-1]] + GK + [(t + N, v + DG) for t, v in GK[1:4]]
def giro(t):
    """giri di manovella. Un giro = una stanza"""
    return pchip(GK, t)
def palazzo(t): return giro(t) + (EV['salto_dietro_le_ante'][1] if t >= EV['salto_dietro_le_ante'][0] else 0)
def tetha(t): return TP['manovella_a_riposo'] - 360*giro(t)
def tabella(K, t):
    """[(posa, valore)...] con arrivo morbido; fuori resta il valore estremo"""
    if t <= K[0][0]: return K[0][1]
    for a, b in zip(K, K[1:]):
        if a[0] <= t < b[0]: return a[1] + (b[1]-a[1])*EASE[b[2] if len(b) > 2 else 'l']((t-a[0])/(b[0]-a[0]))
    return K[-1][1]

# ---------------------------------------------------------------- il pupazzo
VAR = {}
class Pupazzo:
    """costruito una volta con tutte le facce e le mani; posa() muove solo le matrici e rifa' le quattro molle"""
    def __init__(s):
        b = dict(scale=1.0); r = robot.build(b); r2 = robot.build(dict(b, eyes='squint', mouth='effort')); r3 = robot.build(dict(b, eyes='happy', mouth='open', hair=True))
        s.r = r; col = r['collection']; nk = r['neck']; s.occhi = {'open': [r['eye_l'], r['eye_r']]}
        def ruba(rr, k):
            o = rr.pop(k); rr['collection'].objects.unlink(o); col.objects.link(o); m = o.matrix_basis.copy(); o.parent = nk; o.matrix_basis = m; return o
        s.occhi['squint'] = [ruba(r2, k) for k in ('eye_l', 'eye_l_pelo', 'eye_l_filo', 'eye_r', 'eye_r_pelo', 'eye_r_filo')]; s.occhi['happy'] = [ruba(r3, k) for k in ('eye_l', 'eye_l_pelo', 'eye_l_filo', 'eye_r', 'eye_r_pelo', 'eye_r_filo')]
        s.bocca = {'smile': [r['mouth'], r['head'], r['head_fuzz']], 'effort': [ruba(r2, 'mouth'), r['head'], r['head_fuzz']], 'open': [ruba(r3, 'mouth'), ruba(r3, 'head'), ruba(r3, 'head_fuzz')]}
        s.cap = ruba(r3, 'hair'); robot.remove(r2); robot.remove(r3); s.guanti = {}
        for lato, sg in (('l', -1), ('r', 1)):
            for f in (('open', 'pinch') if sg < 0 else ('grip',)):
                me, fz = robot.make_glove(f, sg); o = bpy.data.objects.new('ROB_g_'+lato+f, me); col.objects.link(o); z = bpy.data.objects.new('ROB_gf_'+lato+f, fz); col.objects.link(z); z.parent = o; s.guanti[lato, f] = (o, z)
        for k in ('glove_l', 'glove_r', 'glove_l_fuzz', 'glove_r_fuzz'): bpy.data.objects.remove(r.pop(k))
        for k in ('arm_l', 'arm_r', 'leg_l', 'leg_r', 'boot_l', 'boot_r'): r[k].parent = None; r[k].matrix_basis = Matrix.Identity(4)
        s.b0 = r['body'].matrix_basis.copy(); r['body'].parent = None; r['root'].hide_render = True
        s.peli = [r['head_fuzz'], s.bocca['open'][2], *[z for _, z in s.guanti.values()], *[o for k in ('squint', 'happy') for o in s.occhi[k] if 'pelo' in o.name]]
        def nuvola(me, n, taglio=None): v = robot.arrays(me)[0]; v = v if taglio is None else v[taglio(v)]; return np.c_[v[::max(1, len(v)//n)], np.ones(len(v[::max(1, len(v)//n)]))]
        s.nb = nuvola(r['body'].data, 1500, lambda v: v[:, 2] < .16); s.ns = np.vstack([nuvola(r['boot_l'].data, 900), nuvola(r['sole_l'].data, 900)])
    def visibile(s, gruppi, k):
        on = set(gruppi[k])
        for g in gruppi.values():
            for o in g: o.hide_render = o not in on

def boil(t, k, a=.30):
    g = np.random.default_rng(int(t)*17 + k); return g.uniform(-a, a, 3)*TP['tremolio_stopmotion']/.30

def calcola(t, cop=(0, 0, 0)):
    """tutte le matrici del pupazzo alla posa t (niente Blender qui): serve al film, alle molle del coperchio e ai controlli"""
    t = t % N; c = {k: val(k, t) for k in CAN}; q = {}; th = math.radians(tetha(t)); r0 = math.radians(TP['manovella_a_riposo']); w = float(c['segui']); sx, cz = (math.sin(th) - math.sin(r0))*w, (math.cos(th) - math.cos(r0))*w; A = TP['segue_la_manovella']
    tr = float(c['tremito'])*(1 if int(t) % 2 else -1); re = float(c['respiro'])*math.sin(2*math.pi*t/TP['respiro_ogni_pose'])
    bx, by, rz = c['base']; h = c['bacino'] + np.array([A['bacino_x']*sx, 0, A['bacino_z']*cz + .012*re]); lb, ls = c['schiena'] + np.array([A['schiena_dietro']*cz + tr*.9, A['schiena_lato']*sx + tr*1.1])
    hd = c['testa'] + np.array([-.6*A['schiena_dietro']*cz + 1.6*re, 0, -.7*A['schiena_lato']*sx - tr*1.8]); j = boil(t, 1); hd = hd + boil(t, 2)
    root = T((bx, by, 0)) @ RX(rz, 'Z') @ Matrix.Scale(SC, 4)
    busto = root @ T((0, 0, HZ)) @ T(h) @ rot((-lb + j[0], ls + j[1], j[2]*.5)); k = float(c['schiaccia']); sq = Matrix.Diagonal((1 + k*.5, 1 + k*.5, 1 - k, 1)); body = busto @ sq
    p = _nb @ np.array(body).T; giu = p[:, 2].min()
    if giu < .004: d = T((0, 0, .004 - giu)); busto = d @ busto; body = d @ body
    q.update(c=c, busto=busto, body=body); neck = body @ T((.034, 0, robot.NECK_Z - HZ)) @ rot((-hd[0], 0, hd[1])) @ rot((0, hd[2], 0)); q['neck'] = neck
    dx, dz, ti = c['coperchio']; q['lidL'] = T((.005 + dx, .02 + cop[2]*.02, .398 + dz + max(0, cop[1]) + (0 if c['capelli'] else .0016*abs(cop[0]) + .0060*max(0, abs(cop[0] + ti) - 7)))) @ rot((-2 + cop[2], 5 + ti + cop[0], 25)); lid = neck @ q['lidL']; q['lid'] = lid
    for l in 'lr':
        x, y, z, yaw, pi_ = c['piede_'+l]; m = T((x, y, z)) @ RX(yaw, 'Z') @ RX(-pi_, 'X') @ Matrix.Diagonal((SC, 1.02*SC, .95*SC, 1)); g = (_ns @ np.array(m).T)[:, 2].min(); q['boot_'+l] = T((0, 0, .003 - g + max(0, z))) @ m
    # guanto destro: sempre sul manico, a ogni angolo
    gy, wx, wy, wz = c['presa']; a = tetha(t); g = robot.grip(tuple(S.handle_pos(a, gy)), tuple(S.handle_axis()), (wx, wy, wz), world=True); q['gr'] = T(g['pos']) @ rot(g['rot']) @ Matrix.Scale(SC, 4)
    # guanto sinistro: nello spazio del busto, oppure sul bordo del coperchio
    m = c['mano'].copy(); m[:3] += np.array([-.02, .11, .05])*np.array([sx, sx, cz])*1.0; m[3:] += boil(t, 3); G = busto @ T(m[:3]) @ rot(m[3:]) @ Matrix.Scale(float(TP['scala_guanto']), 4)
    ag = float(c['aggrappa']); a = math.radians(F.q_bordo[0] - 25); R3 = lid.to_3x3().normalized(); fu, su = Vector((math.cos(a), math.sin(a), 0)), Vector((0, 0, 1)); B = (R3 @ Matrix((fu.cross(su), fu, su)).transposed()).to_4x4(); B = T(lid @ Vector((.572*math.cos(a), .572*math.sin(a), -.012))) @ B @ Matrix.Scale(SC, 4)
    if ag > 0:
        la, qa, sa = G.decompose(); lb_, qb, sb = B.decompose(); G = B if ag >= 1 else T(la.lerp(lb_, ag)) @ qa.slerp(qb, ag).to_matrix().to_4x4() @ Matrix.Scale(sa[0]*(1-ag)+sb[0]*ag, 4)
    q['gl'] = G; return q

def molla_coperchio():
    """il coperchio arriva per ultimo: una molla smorzata mossa dall'accelerazione della testa. Due giri del ciclo, si tiene il secondo"""
    A = TP['molla_coperchio']; X = np.array([calcola(i)['neck'] @ Vector((0, 0, .45)) for i in range(N)]); acc = np.roll(X, -1, 0) - 2*X + np.roll(X, 1, 0); q = np.zeros(3); v = np.zeros(3); out = np.zeros((N, 3)); urti = {u[0]: u[1:] for u in TP['colpi_al_coperchio']}
    for g in range(2):
        for i in range(N):
            if i in urti: v += np.array(urti[i], float)
            f = np.array([-acc[i, 0]*A['spinta'], max(-acc[i, 2], 0)*A['salto'], acc[i, 1]*A['spinta']])
            for _ in range(4): v += (f*[1, 1, 1] - np.array([A['rigida'], A['rigida']*.8, A['rigida']])*q - A['smorza']*v)/4; q = q + v/4
            if q[1] < 0: q[1] = 0; v[1] = abs(v[1])*.3
            q[0], q[2] = np.clip(q[0], -16, 16), np.clip(q[2], -9, 3); out[i] = q
    w = np.array([1 - float(val('aggrappa', i)) for i in range(N)]); return out*w[:, None]

def molle(pu, q):
    """braccia e gambe: curve di foto.py/robot.py, con un numero di spire fisso"""
    c = q['c']; r = pu.r; bm = q['busto']; b3 = np.array(q['body'].to_3x3())/SC; vec = lambda m, v: np.array(m @ Vector(v)); lp = lambda a, b, x: np.array(a, float)*(1 - x) + np.array(b, float)*x; nz = lambda v: v/np.linalg.norm(v)
    inv = Matrix.Scale(1/SC, 4); se = float(c['sedere']); ag = float(c['aggrappa']); bmu = inv @ q['body']      # le molle si calcolano a scala 1 e poi si ingrandiscono
    def metti(k, C, giri):
        o = r[k]; vecchia = o.data; o.data = robot.spring(k, C, .0425 if 'arm' in k else .047, *((.0100, .0185, .030) if 'arm' in k else (.0102, .0200, .032)), giri=giri); o.matrix_basis = Matrix.Scale(SC, 4); bpy.data.meshes.remove(vecchia)
    for k, s in (('l', -1), ('r', 1)):
        m = inv @ q['boot_'+k]; A = vec(m, (0, .045, .27)); up = nz(np.array(m.to_3x3() @ Vector((0, 0, 1)))); Hh = vec(bmu, lp((s*.211 + .005, 0, 0), (s*.22, -.20, .085), se)); d0 = nz(b3 @ lp((0, 0, -1), (s*.15, -1, .10), se)); L = np.linalg.norm(Hh - A); kk = L*(.40 + .05*se)
        metti('leg_'+k, robot.bez(Hh, d0, A, up, kk, kk), 18)
        gm = inv @ (q['gl'] if s < 0 else q['gr']); gr = s > 0 or q['forma'] != 'open'; g3 = np.array(gm.to_3x3().normalized()); w = vec(gm, robot.GRIP_WRIST + Vector((0, 0, .015)) if gr else Vector((.004*-s, .003, .018))); dz = -g3[:, 2]; Q = robot.SHO[s]; sx = _bx[s]; a = ag if s < 0 else 0
        sh = vec(bmu, (sx - s*(.012 + .004*a), 0, Q[2])); t0 = nz(b3 @ lp((s, -.10, -.12), (s, -.15, .10), a)); L = np.linalg.norm(w - sh); k0, k3 = lp((min(max(.42*L, .08), .26), min(max(.32*L, .06), .20)), (.34, .30), a)
        metti('arm_'+k, robot.avoid(robot.bez(sh, t0, w, dz, k0, k3), bmu, .050), 28)

def posa_pupazzo(pu, t, cop):
    q = calcola(t, cop[int(t) % N]); c = q['c']; r = pu.r; q['forma'] = c['forma']; r['body'].matrix_basis = q['body']; r['neck'].matrix_basis = q['body'].inverted() @ q['neck']; r['lid'].matrix_basis = q['lidL']
    for l in 'lr': r['boot_'+l].matrix_basis = q['boot_'+l]
    for (l, f), (o, z) in pu.guanti.items(): o.matrix_basis = q['g'+l]; o.hide_render = z.hide_render = l == 'l' and f != c['forma']
    pu.visibile(pu.occhi, c['occhi']); pu.visibile(pu.bocca, c['bocca'])
    lk = c['sguardo']; ap = float(c['palpebre']); E = robot.eye_xz((lk[0]*TP['ampiezza_sguardo'], lk[1]*TP['ampiezza_sguardo']))
    for o, (x, z), s in zip(pu.occhi['open'], E, (-1, 1)): o.matrix_basis = robot.basis(x, z) @ RX(math.degrees(.05*s), 'Y') @ Matrix.Diagonal((1 + (1 - min(ap, 1))*.12 + max(ap - 1, 0), 1, max(ap, .1), 1))
    pu.cap.hide_render = not c['capelli']; k = float(c['ciuffo']); m = Vector((0, 0, .40)); pu.cap.matrix_basis = T(m) @ Matrix.Diagonal((1 + (1-k)*.3, 1 + (1-k)*.3, k, 1)) @ T(-m); molle(pu, q); return q

# ---------------------------------------------------------------- cartelli
def impernia(objs, loc):
    e = bpy.data.objects.new('perno', None); bpy.context.scene.collection.objects.link(e); e.location = loc; bpy.context.view_layer.update()
    for o in objs:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = T(loc).inverted()
    return e
def nuovi(fn):
    prima = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in prima]
def cartello(z0, z1):
    """lo stesso cartello di scena.tower, ma su un perno: gira sull'asse orizzontale"""
    (a, b), y = S.BOARD['x'], S.BOARD['y']; cx, w, hh = (a+b)/2, b-a, z1-z0; bl = S.painted('blu mobile', S.BLUE)
    S.box('cartello', w, .05, hh, (cx, y+.025, (z0+z1)/2), S.painted('blu cartello', S.BLUE), .01)
    S.prism('cornice cartello', [S.rrect(w+.05, hh+.05, .10, cx, (z0+z1)/2), S.rrect(w-.05, hh-.05, .06, cx, (z0+z1)/2)[::-1]], .10, bl, (0, y+.02, 0), .018)
    S.screws([(cx+s*(w/2-.10), y-.004, z) for s in (-1, 1) for z in (z0+.10, z1-.10)], .024)
    for x in (a+.35, b-.35): S.lathe('occhiello', [(.03, 0), (.034, .02), (.012, .03), (.012, .06)], S.metal('ottone', S.BRASS), (x, y+.02, z1+.02), seg=20)
def riga(testo, parola, y=.62, zc=3.53, largo=2.50):
    """titolo su una riga: «Le [novita']." """
    s = .46; tot = lambda s: F.largo(testo, s) + .22*s + F.largo(parola, s) + .40*s + .04*s + F.largo('.', s); s *= min(1, largo/tot(s)); x = F.CAMX - tot(s)/2; z = zc - F.CAP*s/2; b = F.M_bianco()
    F.scritta(testo, x, z, y, s, b); W = F.targa(parola, x + F.largo(testo, s) + .22*s, z, y, s); W = F.largo(parola, s) + .40*s; F.scritta('.', x + F.largo(testo, s) + .26*s + W, z, y, s, b)

def righe(sopra, sotto, parola, y=.62):
    """titolo su due righe, come «Le cose / [assurde].»: una riga sopra, poi sotto + [parola] + punto"""
    b = F.M_bianco(); cx = F.CAMX; s = .43; F.scritta(sopra, cx - F.largo(sopra, s)/2, 3.65, y, s, b)
    s = .48; a = F.largo(sotto, s) + .06*s; W = F.largo(parola, s) + .40*s; x = cx - (a + W + .04*s + F.largo('.', s))/2
    F.scritta(sotto, x, 3.165, y, s, b); F.targa(parola, x + a, 3.165, y, s); F.scritta('.', x + a + W + .04*s, 3.165, y, s, b)

class Cartelli:
    def __init__(s, h):
        for o in list(h['collection'].objects):
            if o.name.split('.')[0] in ('cartello', 'cornice cartello', 'occhiello', 'fune'): o.hide_render = True
            if o.name.split('.')[0] in ('vite', 'taglio') and abs(o.location.y - (S.BOARD['y'] - .004)) < .02 and o.location.z > 2.9: o.hide_render = True
        S.COL = bpy.data.collections.new('cartelli'); bpy.context.scene.collection.children.link(S.COL); CX = F.CAMX; s.f = {}
        grande, logo = nuovi(lambda: cartello(3.0, 4.06)), nuovi(lambda: cartello(3.17, 4.06)); pg, pl = impernia(grande, (CX, .645, 3.53)), impernia(logo, (CX, .645, 3.615))
        F.titoli('S1'); s.f['A'] = (pg, grande, S.COL.objects[:]); S.COL = bpy.data.collections['cartelli']
        s.f['B'] = (pg, grande, nuovi(lambda: righe('Le novità', 'sull’', 'AI'))); s.f['C'] = (pg, grande, nuovi(lambda: riga('Le', 'scoperte')))
        F.titoli('S2'); s.f['D'] = (pg, grande, S.COL.objects[:]); S.COL = bpy.data.collections['cartelli']
        s.f['E'] = (pl, logo, nuovi(lambda: F.logo(CX, 3.615, .62, 1.80, F.M_bianco(), .075))); ins = nuovi(F.insegna); s.ins = ins; s.pi = impernia(ins, (F.INSEGNA_X, .625, 3.095)); s.spago = [o for o in ins if o.name.startswith('spago insegna')]
        for p, _, t in s.f.values(): impernia_in(t, p)
        (a, b), y = S.BOARD['x'], .645
        for x in (a+.35, b-.35): S.tube('fune film', [(x, y, 3.55), (x+.008, y, 7)], .018, S.cloth('spago', (.42, .27, .13)))      # arriva al perno, dentro lo spessore del legno
        s.corda = [S.tube('fune insegna', [(cx, .64, 3.09), (cx, .64, 8)], .014, S.cloth('spago', (.42, .27, .13))) for cx in (F.INSEGNA_X - .60, F.INSEGNA_X + .60)]
        for o in s.corda: o.parent = s.pi; o.matrix_parent_inverse = T(s.pi.location).inverted()
    def posa(s, t):
        cur, ang = 'A', 0.; G = TP['ribalta']
        for i, (t0, nome) in enumerate(G):
            prima = G[i-1][1]
            for tt in (t, t + N, t - N):
                k = tt - t0
                if 0 <= k < len(TP['curva_ribalta']): a = TP['curva_ribalta'][int(k)]; cur, ang = (prima, a) if a < 90 else (nome, a - 180); break
            else:
                if t >= t0: cur, ang = nome, 0.
                continue
            break
        s.cur = cur; pp = s.f[cur][0]; zc = 3.615 if cur == 'E' else 3.53
        for k, (p, tav, tit) in s.f.items():
            for o in tit: o.hide_render = k != cur
        for tav, on in ((s.f['A'][1], cur != 'E'), (s.f['E'][1], cur == 'E')):
            for o in tav: o.hide_render = not on
        b = boil(t, 9, .10); pp.matrix_basis = T((F.CAMX, .645 - .37*abs(math.sin(math.radians(ang))), zc)) @ RX(ang, 'X')
        dz, dy, ox = (tabella(TP['insegna'][k], t) for k in ('alto', 'avanti', 'dondola')); on = dz < 2.95
        for o in s.ins + s.corda: o.hide_render = not on
        for o in s.spago: o.hide_render = not on or abs(dy) > .02
        for o in s.corda: o.hide_render = not on or abs(dy) <= .02
        s.pi.matrix_basis = T((F.INSEGNA_X, .625 - dy, 3.095 + dz)) @ RX(ox, 'X')
def impernia_in(objs, e):
    for o in objs:
        if o.parent is None: o.parent = e; o.matrix_parent_inverse = T(e.location).inverted()

# ---------------------------------------------------------------- il palazzo e le cose dentro le stanze
def figlio(o, loc, col):
    e = bpy.data.objects.new('appeso', None); col.objects.link(e); e.location = loc; return e
class Stanze:
    def __init__(s, h):
        s.h = h; c = bpy.data.collections; nv, sc, fr = c['stanza novita'], c['stanza scoperte'], c['stanza assurde']; nome = lambda o: o.name.split('.')[0]; S.COL = bpy.context.scene.collection
        # giornali e tostapane
        G = [o for o in nv.objects if nome(o) == 'giornale' and o.location.z > .8]; vicino = lambda x, z: min(G, key=lambda o: math.hypot(o.location.x - x, o.location.z - z)); s.gio = [vicino(-.26, .85), vicino(.01, 1.03), vicino(.50, 1.36), vicino(-.60, 1.30)]; s.gio0 = [o.matrix_basis.copy() for o in s.gio]
        s.fili = [o for o in nv.objects if nome(o) == 'spago' and o.data.splines[0].points[0].co.z > 1.6]; s.leva = next(o for o in nv.objects if nome(o) == 'leva'); s.leva0 = s.leva.location.z
        s.vola = nuovi(lambda: S.newspaper((0, 0, 0), (0, 0, 0), .54, .25, .33, 7)); s.v = next(o for o in s.vola if o.type == 'EMPTY')
        # telescopio a sezioni, pianeta e stelle appesi
        s.tel = next(o for o in sc.objects if nome(o) == 'telescopio'); s.tel0 = s.tel.matrix_basis.copy(); s.sez = []
        for o in s.tel.children:
            z = o.location.z + (min(v.co.z for v in o.data.vertices) if o.type == 'MESH' else 0); n = nome(o)
            if n in ('oculare',) or (n in ('tubo', 'anello') and z < -.375 - .05) or (n == 'anello' and -.44 < o.location.z < -.385): s.sez.append((o, o.location.z, .235))
            elif (n == 'tubo' and z < -.2) or n == 'rotella' or (n == 'anello' and o.location.z < -.11): s.sez.append((o, o.location.z, .15))
        s.appesi = []; pc = (.46, .52)
        ap = [(o, o.data.splines[0].points[0].co) for o in sc.objects if nome(o) == 'filo']
        for st in [o for o in sc.objects if nome(o) == 'stella']: s.appesi.append((figlio(st, (st.location.x, st.location.y, H + .05), sc), [st] + [o for o, p in ap if abs(p.x - st.location.x) < .01], 11 + 3*len(s.appesi), .8 + .5*len(s.appesi)))
        s.appesi.append((figlio(None, (*pc, H + .05), sc), [o for o in sc.objects if nome(o) in ('pianeta', 'anello feltro', 'pelo')] + [o for o, p in ap if abs(p.x - pc[0]) < .01], 16, 0.))
        for e, L, _, _ in s.appesi: impernia_in(L, e)
        # frigorifero
        g = lambda n, col=fr: next(o for o in col.objects if nome(o) == n); s.porta, s.palma, s.omb, s.sdr = g('porta'), g('palma'), g('ombrellone'), g('sdraio'); s.sab = [g('sabbia fuori'), g('granelli')]; s.giu = [g('secchiello'), g('manico'), g('stella marina')]
        s.p0 = {o: (o.location.copy(), o.scale.copy(), o.rotation_euler.copy()) for o in [s.palma, s.omb, s.sdr] + s.sab + s.giu}; s.palR = next(o for o in s.porta.children if nome(o) == 'pallone')
        s.pal = bpy.data.objects.new('pallone film', s.palR.data.copy()); S.COL.objects.link(s.pal)
        for i, c in enumerate(((.92, .88, .78, 1), (.012, .085, .95, 1))):
            m = s.pal.data.materials[i].copy(); s.pal.data.materials[i] = m
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Emission Color'].default_value = c; n.inputs['Emission Strength'].default_value = .30
        s.fuori_porta(fr)
    def fuori_porta(s, fr):
        """la faccia esterna del frigo chiuso: maniglia, calamite e una cartolina del mare (prima era una lastra bianca vuota)"""
        S.COL = fr; p = s.porta; y = -.0885; st = S.metal('acciaio', (.62, .60, .57), .24, dirt=.45); X = .86
        S.tube('maniglia', S.smooth([(X, y + .01, .74), (X, y - .055, .76), (X, y - .068, .82), (X, y - .068, 1.10), (X, y - .055, 1.16), (X, y + .01, 1.18)], 6), .021, st, parent=p)
        for z in (.74, 1.18): S.lathe('piastrina', [(0, 0), (.042, 0), (.040, .012), (0, .014)], st, (X, y + .004, z), (math.pi/2, 0, 0), seg=24, parent=p)
        car = S.enamel('cartolina', (.86, .82, .72), wear=.25, rough=.55); R_ = lambda w, h_, x, z, a, yy, m, d=.006, r=.008: S.prism('cartolina', [S.rrect(w, h_, r)], d, m, (x, yy, z), .002, rot=(math.pi/2, a, 0), parent=p)
        def foglio(x, z, a, w, h_, strisce):
            ca, sa = math.cos(a), math.sin(a); R_(w, h_, x, z, a, y - .004, car)
            for dz, hh, m in strisce: R_(w - .034, hh, x + sa*dz, z + ca*dz, a, y - .009, m, .004, .002)
        cielo, mare, sabbia = S.resin('cartolina cielo', (.22, .55, .85)), S.resin('cartolina mare', (.012, .10, .60)), S.enamel('cartolina sabbia', (.80, .60, .34), wear=.1, rough=.6)
        foglio(.40, 1.16, -.10, .34, .26, [(.066, .094, cielo), (-.014, .066, mare), (-.078, .062, sabbia)])
        riga_ = S.enamel('cartolina righe', S.INK, wear=.1, rough=.6); foglio(.30, .66, .08, .23, .30, [(.10, .018, riga_), (.055, .010, riga_), (.022, .010, riga_), (-.011, .010, riga_), (-.044, .010, riga_)])
        for x, z, c in ((.385, 1.275, (.80, .20, .05)), (.31, .795, S.BLUE), (.60, .62, S.BLUE), (.66, 1.34, (.05, .40, .55))):
            S.lathe('calamita', [(0, 0), (.036, 0), (.036, .018), (.030, .024), (0, .025)], S.enamel('calamita %.2f' % x, c, wear=.3), (x, y - .006, z), (math.pi/2, 0, 0), seg=26, parent=p)
        S.COL = bpy.context.scene.collection
    def posa(s, t, q):
        h = s.h; sc = palazzo(t); h['cols'] = [bpy.data.collections['stanza '+n] for n in TP['stanze']]; S.set_scroll(h, sc); S.set_crank(h, tetha(t))
        # --- novita'
        E = EV; k = t - E['tostapane']; A = t < E['cambio_giornali_nascosto'] or t >= EV['salto_dietro_le_ante'][0]; g1, g2, g3, g4 = s.gio; b = s.gio0
        for o in s.fili: o.hide_render = not A
        if A:
            for o, m in zip(s.gio, b): o.matrix_basis = m
        elif k < 0:
            for o, m, z in zip(s.gio, b, (.735, .745, .70, .70)): o.matrix_basis = T((-.13, m.translation.y if o in (g1, g2) else .71, z))
        else:
            g1.matrix_basis = T((b[0].translation.x, b[0].translation.y, .735 + tabella([(0, .0), (1, .17), (2, .27), (3, .30), (4, .25), (5, .15), (6, .09), (7, .10), (8, .115)], k))) @ rot((-2, -4*min(k/4, 1), 2)); g2.matrix_basis = b[1]
            for o, a, f, gr, kf in ((g3, (.0, .66, .95), (.70, .20, .30), 330, 11), (g4, (-.20, .66, .95), (-.78, .22, .12), -300, 12)):      # su veloci, poi planano
                x = min(k/kf, 1); y = 1 - (1-x)**1.7; z = a[2] + (f[2]-a[2])*x + 2.35*x*(1-x)**1.25; fl = math.sin(k*1.7 + gr)*(1-x); z = min(z, 1.62)
                o.matrix_basis = T((a[0] + (f[0]-a[0])*y, a[1] + (f[1]-a[1])*y, z)) @ rot((-20*x + 14*fl - 52*max(0, x-.6)/.4, gr/11*x + 18*fl, gr*.10*x + 10*fl))
        g2.hide_render = k >= 0 and not A
        for o in g2.children: o.hide_render = k >= 0 and not A
        s.leva.location.z = s.leva0 - (0 if A or k >= 1 else .12)
        s.giornale(t, q)
        # --- scoperte: sta chiuso e guarda altrove, poi si allunga e punta il pianeta
        x = tabella(TP['telescopio'], t); m = s.tel0; s.tel.matrix_basis = T(m.translation) @ RX(-62*(1-x), 'Z') @ T(-m.translation) @ m @ RX(24*(1-x), 'Y'); y = tabella(TP['telescopio_si_allunga'], t)
        for o, z, d in s.sez: o.location.z = z + d*(1-y)
        for e, _, T0, f in s.appesi:
            v = 0; 
            for t0, a in TP['scossoni']: d = t - t0; v += a*math.exp(-d/16)*math.sin(2*math.pi*d/T0) if 0 <= d < 70 else 0
            e.rotation_euler = (math.radians(v*.35), math.radians(v), math.radians(v*1.5))
        # --- frigorifero
        k = t - E['frigo_si_apre']; ch = k < 0 or t >= EV['salto_dietro_le_ante'][0]; a = 0 if ch else tabella(TP['porta_frigo'], k); s.porta.rotation_euler = (0, 0, -math.radians(a)); su = lambda d, n=5: 0 if ch or k <= d else tabella([(0, 0), (n*.5, .8), (n, 1.12), (n*1.4, .95), (n*1.8, 1.0)], k - d)
        for o, d in ((s.palma, .5), (s.omb, 1.)):
            u = su(d); z = s.p0[o][1]; o.scale = (max(u, .02),)*3 if o is s.palma else (max(u, .05), max(u, .05), max(.55 + .45*u, .05)); s.nas(o, u <= .02)
        for o in s.sab: u = 0 if ch else tabella([(0, .30), (1, .66), (2, .84), (4, 1.03), (6, 1.0)], k); o.location = s.p0[o][0] + Vector((0, .56*(1-u), 0)); o.scale = (1, max(u, .02), 1); o.location.x = s.p0[o][0].x; s.nas(o, u <= .02)
        for o, d in zip([s.sdr] + s.giu, (1, 2, 2, 3)):
            u = 0 if ch else tabella([(0, 0), (3, .85, 'o'), (6, 1, 'io')], k - d); l = s.p0[o][0]; o.location = l + Vector((0, .30*(1-u), .22*(1-u) if o is s.sdr else .30*(1-u)+.10*math.sin(math.pi*min(u, 1)))); s.nas(o, u < .2)
        s.pallone(t)
        # --- ante scorrevoli: ognuna arriva dal suo lato, il tappo scende dall'alto
        x = tabella(TP['ante'], t); on = x < .995; h['tappo'].hide_render = not on; h['tappo'].location.z = 4.97 + 2.0*x
        for e, sg in h['doors']:
            e.rotation_euler = (0, 0, 0); e.location.x = TX + sg*(S.MW/2 + .14) + (2.30*x if sg > 0 else -2.30*x)
            for o in e.children_recursive: o.hide_render = not on or o.name.startswith('cerniera')
    def nas(s, o, via):
        o.hide_render = via
        for c in o.children_recursive: c.hide_render = via
    def giornale(s, t, q):
        """vola fuori dal tostapane, passa davanti alla catena, atterra sul pomello e si chiude a tettuccio (le pagine poggiano sulla cupola, non la bucano); poi scivola via"""
        G = TP['giornale_in_testa']; a, b, c, d = G['parte'], G['atterra'], G['scivola'], G['sparisce']; on = a <= t < d
        for o in s.vola: o.hide_render = not on
        if not on: return
        def sul(lid, x, dx=0., su=0., ti=0.):       # x: 0 aperto come vola, 1 tettuccio. La pagina resta lunga uguale: si stringe e si alza
            y = .33*(1 - .56*x); z = math.sqrt(.414**2 - y*y); r = min(math.hypot(1.2*y, dx), .6); zr = max(.392, .20*(1 - (r/.60)**2) + .034 + z) + su
            return lid @ T((dx, -.01, zr)) @ RX(ti, 'Y') @ RX(-14, 'Z') @ RX(180, 'X'), Matrix.Diagonal((1, y/.33, z/.25, 1))
        if t < b:
            m, _ = sul(q['lid'], 0); x = (t-a)/(b-a); K = [Vector(k) for k in G['strada']]; K = [Vector((TX + K[0].x, TY + K[0].y, Z0 + K[0].z))] + K[1:] + [m.translation]; n = len(K)-1; y = tabella(G['ritmo'], x); i = min(int(y*n), n-1); f = y*n - i; p = [K[max(i-1, 0)], K[i], K[i+1], K[min(i+2, n)]]
            pos = .5*((2*p[1]) + (p[2]-p[0])*f + (2*p[0]-5*p[1]+4*p[2]-p[3])*f*f + (3*p[1]-p[0]-3*p[2]+p[3])*f**3); e0 = Euler((0, 0, 0)).to_quaternion(); e1 = Euler([math.radians(v) for v in G['giro_a_meta']]).to_quaternion(); q2 = m.to_quaternion(); r = e0.slerp(e1, min(x*2, 1)) if x < .5 else e1.slerp(q2, x*2-1); s.v.matrix_basis = T(pos) @ r.to_matrix().to_4x4()
        elif t < c:
            k = t-b; m, g = sul(q['lid'], tabella([(0, .10), (1, .55), (2, 1.10), (3, .92), (4, 1.0)], k)); s.v.matrix_basis = m @ RX(3.5*math.sin(k*2.0)*math.exp(-k/4), 'X') @ g
        else:
            k = t-c; h = min(k, 2); m, g = sul(q['lid'] if k <= 2 else calcola(c+2, COP[c+2])['lid'], 1.0, (-.03, -.15, -.36)[h], .03*h, (-3, -9, -18)[h]); k = max(0, k-2)      # due pose attaccato al coperchio, poi vola via a sinistra
            v = m.translation; s.v.matrix_basis = T((-.36*k - .02*k*k, -.07*k, .07*k - .075*k*k)) @ T(v) @ RX(-22*k, 'Y') @ RX(9*math.sin(k*2.), 'X') @ T(-v) @ m @ g
    def pallone(s, t):
        B = TP['pallone']; a, d = B['parte'], B['sparisce']; on = a <= t < d; s.pal.hide_render = not on; s.palR.hide_render = EV['frigo_si_apre'] <= t < EV['salto_dietro_le_ante'][0]      # mai sulla mensola: il pallone deve arrivare dalla spiaggia
        if on: p, g = palla(t); s.pal.matrix_basis = T(p) @ RX(g, 'Y') @ RX(g*.6, 'X') @ Matrix.Diagonal((*[v*(1 + (B['ingrandisce'] - 1)*min(1, (t - a)/2)) for v in schiaccia_palla(t)], 1))
COP = None      # le oscillazioni del coperchio, posa per posa
def palla(t):
    """archi veri (parabole con la stessa gravita') fra un rimbalzo e l'altro"""
    B = TP['pallone']; R = B['rimbalzi']
    for (t0, *p0), (t1, *p1) in zip(R, R[1:]):
        if t0 <= t <= t1: T_ = t1-t0; x = (t-t0)/T_; z = p0[2] + (p1[2]-p0[2])*x + .5*B['gravita']*T_*T_*x*(1-x); return Vector((p0[0]+(p1[0]-p0[0])*x, p0[1]+(p1[1]-p0[1])*x, z)), 33*(t-R[0][0])
    return Vector(R[-1][1:]), 0
def schiaccia_palla(t):
    v = min(abs(t - r[0]) for r in TP['pallone']['rimbalzi'][1:-1]); return (1.10, 1.10, .80) if v < .5 else (.95, .95, 1.08) if v < 1.5 else (1, 1, 1)

class Vapore:
    """i bioccoli di ovatta di S3: escono da sotto il coperchio, salgono, si assottigliano. Sempre gli stessi cinque, riusati"""
    def __init__(s):
        from types import SimpleNamespace as X
        s.o = [o for o in nuovi(lambda: F.vapore({'head': X(matrix_world=Matrix.Identity(4))})) if o.name.startswith('sbuffo')]; s.rz = [o.rotation_euler.y for o in s.o]
    def posa(s, t, q):
        for i, (o, (x, y, z, d)) in enumerate(zip(s.o, F.SBUFFI)):
            on = False
            for t0, k, vita in TP['sbuffi']:
                a = t - t0 - i*TP['sbuffo_ritardo'] - (2.5 if i else 0)      # il primo esce di lato; gli altri nascono sopra il coperchio, senza bucarlo
               
                if 0 <= a < vita and t < TP['sbuffi_fine']:
                    f = 1 - math.exp(-a/2.6); on = True; g = min(1, .35 + a/3)*(1 - max(0, a - vita*.62)/(vita*.38))**.8*k*(1 - max(0, t - TP['sbuffi_fine'] + 3)/3); h = Vector(TP['sbuffo_da']); f0 = Vector((-.30, .05, .50)) if i == 0 else Vector((.0, .30, 1.10))
                    o.matrix_basis = T(h + f0 + (Vector((x, y, z)) - f0)*f + Vector((.012*math.sin(a*.7 + i), 0, .016*a))) @ RX(math.degrees(s.rz[i]) + a*3*(1 if i % 2 else -1), 'Y') @ Matrix.Scale(max(g, .02), 4)
            o.hide_render = not on

# ---------------------------------------------------------------- film
_nb = _ns = None; _bx = {s: robot.body_x(s, 0., robot.SHO[s][2]) for s in (-1, 1)}
class Film:
    def __init__(s, leggero=False):
        global _nb, _ns; bpy.ops.wm.read_factory_settings(use_empty=True); S.BLUE = (.0030, .034, .80); S.BOARD['z'] = (3.0, 4.06); s.h = h = S.build(rooms=F.STANZE, scroll=0, doors=True, crank_angle=0)
        for o in bpy.data.objects:
            if o.name.startswith(('ciabatta', 'infradito')): o.hide_render = True
        for o in h['crank'].children:
            if o.name.startswith('manico'): o.scale.z = 2.05; s.manico = o
        h['tappo'].hide_viewport = False; F.pedana_fonda(h); F.catena_dietro(h, 0); s.pu = Pupazzo(); _nb, _ns = s.pu.nb, s.pu.ns; F.luci('sole', TP['luce']['da'], TP['luce']['forza'])
        s.st, s.ca, s.va = Stanze(h), Cartelli(h), Vapore(); F.camera(); s.cop = molla_coperchio(); global COP; COP = s.cop
        if leggero:
            for o in s.pu.peli: o.data = o.data.copy() if False else o.data; o.hide_viewport = True
        s.leggero = leggero
    def posa(s, t):
        for o in s.st.h['slots'] + s.h['chain']['objs']: o.animation_data_clear()
        q = posa_pupazzo(s.pu, t, s.cop); s.st.posa(t, q); s.ca.posa(t); s.va.posa(t, q)
        if s.leggero:
            for o in s.pu.peli: o.hide_render = True
        s.mosso(t); bpy.context.view_layer.update(); return q
    def mosso(s, t):
        """mosso vero solo su palazzo e catena"""
        sc = bpy.context.scene; v = (giro((t + .5)) - giro(t - .5)); sc.render.use_motion_blur = bool(abs(v) > .012)
        if not sc.render.use_motion_blur: return
        k = TP['mosso']; mossi = [(o, v*P*k) for o in s.h['slots']] + [(o, -v*2*math.pi*s.h['chain']['r']*k) for o in s.h['chain']['objs'] if o.location.y > .60 and o.location.z > 1.15]; sc.frame_set(1)
        for o, dz in mossi:
            z = o.location.z
            for f, g in ((0, -1), (2, 1)): o.location.z = z + g*dz; o.keyframe_insert('location', index=2, frame=f)
            for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for p in c.keyframe_points: p.interpolation = 'LINEAR'
        sc.frame_set(1); sc.render.motion_blur_shutter = 1.0; sc.render.motion_blur_position = 'CENTER'

def prepara(k, s):
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = s; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3
    c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False; r.resolution_x, r.resolution_y = round(1080*k), round(1920*k); r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.use_persistent_data = True

def rendi_posa(f, t, out):
    from PIL import Image
    f.posa(t); bpy.context.scene.cycles.seed = 7; exr = out[:-4] + '.exr'; bpy.context.scene.render.filepath = exr; bpy.ops.render.render(write_still=True); F.sviluppa(F.leggi_exr(exr), out + '.tmp.png', seme=100 + t); os.remove(exr); os.replace(out + '.tmp.png', out)

if __name__ == '__main__' and ARG and ARG[0] not in ('controlla', 'filma'):
    import argparse; p = argparse.ArgumentParser(); p.add_argument('cartella'); p.add_argument('--k', type=float, default=1/3); p.add_argument('--s', type=int, default=14); p.add_argument('--da', type=int, default=0); p.add_argument('--a', type=int, default=N); p.add_argument('--passo', type=int, default=1); p.add_argument('--pose', default=''); p.add_argument('--rifai', action='store_true'); p.add_argument('--leggero', action='store_true')
    a = p.parse_args(ARG); os.makedirs(a.cartella, exist_ok=True); L = [int(v) for v in a.pose.split(',')] if a.pose else list(range(a.da, a.a, a.passo)); fa = lambda t: a.rifai or not os.path.exists('%s/%03d.png' % (a.cartella, t))
    if any(map(fa, L)):
        t0 = time.time(); f = Film(a.leggero); prepara(a.k, a.s); print('MONTATO %.1f' % (time.time()-t0), flush=True)
        for t in L:
            if fa(t): t1 = time.time(); rendi_posa(f, t, '%s/%03d.png' % (a.cartella, t)); print('POSA', t, '%.1f s' % (time.time()-t1), flush=True)

# ---------------------------------------------------------------- controlli in numeri
def controlla():
    """per ogni posa: guanto-manico, profondita' degli urti (cm finti: 1 = un centesimo di unita'), bordi dell'inquadratura"""
    f = Film(True); pu = f.pu; nuv = lambda o, n: (lambda v: np.c_[v[::max(1, len(v)//n)], np.ones(len(v[::max(1, len(v)//n)]))])(robot.arrays(o.data)[0]); r = pu.r
    C = {'corpo': nuv(r['body'], 2500), 'testa': nuv(r['head'], 2000), 'cop': nuv(r['lid'], 3000), 'gr': nuv(pu.guanti['r', 'grip'][0], 1200), 'gl': nuv(pu.guanti['l', 'open'][0], 1200), 'glp': nuv(pu.guanti['l', 'pinch'][0], 1200), 'st': _ns}
    Wi = (T((S.CC.x, 0, 0)) @ RX(S.WROT, 'Z')).inverted(); mondo = lambda k, m: (C[k] @ np.array(m).T)[:, :3]; dentro = lambda P_, m: (np.c_[P_, np.ones(len(P_))] @ np.array(m.inverted()).T)[:, :3]
    def argano(P_):
        q = (np.c_[P_, np.ones(len(P_))] @ np.array(Wi).T)[:, :3]; x, y, z = q[:, 0], q[:, 1], q[:, 2]; rr = np.hypot(x, z - S.CC.z); cil = lambda R_, a, b: np.minimum(R_ - rr, np.minimum(y - a, b - y)); d = np.maximum(cil(.385, .01, .08), cil(.30, .115, .355))
        lg = .27 - .20*np.clip(z/.65, 0, 1); st = np.minimum(np.minimum(lg - np.abs(x), .0225 - np.abs(y + .045)), .70 - z); return float(np.maximum(d, st).max())
    out = []; G = []
    for t in range(N):
        q = f.posa(t); c = q['c']; b = {}; al = t; m = f.manico.matrix_world; p0 = m.translation; ax = (m.to_3x3() @ Vector((0, 0, 1))).normalized(); v = q['gr'].translation - p0; G.append((v - ax*v.dot(ax)).length); lungo = v.dot(ax)
        sdc = lambda P_: robot.body_sdf(dentro(P_, q['body']), False)*SC; sdt = lambda P_: robot.head_sdf(dentro(P_, q['neck']))*SC; gl = mondo('glp' if c['forma'] == 'pinch' else 'gl', q['gl']); gr = mondo('gr', q['gr']); cop = mondo('cop', q['lid']); co = mondo('corpo', q['body']); te = mondo('testa', q['neck'])
        b['gr-corpo'] = -sdc(gr).min(); b['gr-testa'] = -sdt(gr).min(); b['gl-corpo'] = -sdc(gl).min(); b['gl-testa'] = -sdt(gl).min(); s1, s2 = mondo('st', q['boot_l']), mondo('st', q['boot_r']); b['st-corpo'] = -min(sdc(s1).min(), sdc(s2).min()); b['corpo-argano'] = argano(co); b['testa-argano'] = argano(te); b['cop-argano'] = argano(cop); b['st-argano'] = max(argano(s1), argano(s2)); b['gr-argano'] = argano(gr)
        L = dentro(gl, q['lid']); rr = np.hypot(L[:, 0], L[:, 1]); 
        if c['forma'] == 'open': b['gl-cop'] = float(np.minimum(.592 - rr, np.minimum(L[:, 2] + .03, .20*(1 - (rr/.60)**2) + .02 - L[:, 2])).max())
        b['stivali'] = .17 - float(np.hypot(s1[:, None, 0].mean() - s2[:, 0].mean(), s1[:, 1].mean() - s2[:, 1].mean())); X_, Y_, Z_ = cop.T; b['cop-mobile'] = float(np.minimum(Y_ - (.775 if tabella(TP['ante'], t) < .6 else .88), X_ + .63).max()); b['cop-catena'] = .045 - float(np.hypot(X_ + .17, Y_ - .755).min())
        px = lambda P_: 540 + (P_[:, 0] - F.CAMX)/(10.6 + P_[:, 1])*70/36*1920; b['bordo cop'] = (4 - px(cop).min())/100; b['bordo gl'] = (4 - px(gl).min())/100
        if EV['frigo_si_apre'] <= t < TP['pallone']['sparisce'] and not f.st.pal.hide_render: p = np.array([palla(t)[0]]); b['palla'] = .20 - min(sdc(p).min(), sdt(p).min()); b['palla-argano'] = argano(p + np.array([[0, 0, 0]])) + .20 if argano(p) > -.20 else 0
        b['braccio r lungo'] = ((q['gr'] @ robot.GRIP_WRIST) - (q['body'] @ Vector((.36, 0, .60)))).length - .85
        male = {k: round(v*100, 1) for k, v in b.items() if v > .015}
        if male: out.append((t, male))
    print('guanto-manico: distanza massima %.4f' % max(G)); K = sorted({k for _, m in out for k in m})
    for k in K: print(k, ' '.join('%d:%.0f' % (t, m[k]) for t, m in out if k in m))
if __name__ == '__main__' and ARG and ARG[0] == 'controlla': controlla()

# ---------------------------------------------------------------- montaggio
def filma(d, mp4, fog):
    """dalle pose al video (ogni posa tenuta 2 fotogrammi) e al foglio con 24 pose chiave; stampa i controlli su pose nere, doppie e sul ciclo"""
    from PIL import Image, ImageDraw, ImageFont; import subprocess; TTF_ = (F.font() and F.TTF)
    F_=[Image.open('%s/%03d.png'%(d,t)).convert('RGB') for t in range(N)]; print({f.size for f in F_})
    A=np.stack([np.asarray(f.resize((90,160),3),float) for f in F_]); print('luce min/max',A.mean((1,2,3)).min().round(1),A.mean((1,2,3)).max().round(1))
    df=np.abs(np.roll(A,-1,0)-A).mean((1,2,3)); print('differenza fra pose: min %.2f alla %d, max %.2f alla %d; ultima->0 %.2f, penultima->ultima %.2f, 0->1 %.2f'%(df.min(),df.argmin(),df.max(),df.argmax(),df[N-1],df[N-2],df[0]))
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%F_[0].size,'-r','30','-i','-','-c:v','libx264','-preset','slow','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart',mp4],stdin=subprocess.PIPE)
    for f in F_: b=np.asarray(f).tobytes(); p.stdin.write(b); p.stdin.write(b)
    p.stdin.close(); print('ffmpeg',p.wait())
    L=[0,6,12,20,30,40,47,54,58,66,77,88,98,116,124,128,135,139,145,149,158,177,195,208]; w,h=300,533
    ft=ImageFont.truetype(TTF_,22); S=Image.new('RGB',(8*(w+8)+8,3*(h+38)+8),(18,18,22))
    for i,t in enumerate(L): x,y=8+i%8*(w+8),8+i//8*(h+38); S.paste(F_[t].resize((w,h),3),(x,y)); ImageDraw.Draw(S).text((x+4,y+h+4),('%.1f s · posa %d'%(t/15,t)).replace('.',','),font=ft,fill=(235,235,235))
    S.save(fog,quality=90)
if __name__ == '__main__' and ARG and ARG[0] == 'filma': filma(*ARG[1:4])
