"""Le tre immagini della prova 3D: pose, luci, lettere vere, camera e sviluppo.

    flock .../render.lock venv/bin/python foto.py S1 out.jpg [--k 0.5] [--s 24] [--luce sole|finestra|lampada] [--titolo 0]
    venv/bin/python foto.py sviluppa file.exr out.jpg      # rifa' solo colore e grana, senza render

Il render esce in EXR lineare (accanto al jpg) e lo "sviluppo" (curva, vignettatura, grana) e' fatto qui sotto:
cosi' il blu del marchio resta blu (AgX lo porta verso il celeste, Standard brucia i bianchi).
Librerie: numpy, scipy, pillow, fonttools, skia-pathops, contourpy (cartella LIB o ambiente Python).
"""
import sys, os, math, time
sys.dont_write_bytecode = True
QUI = os.path.dirname(os.path.abspath(__file__)); RADICE = os.path.abspath(QUI + '/../../..')
TMP = os.environ.get('FOTO_TMP', '/tmp/claude-0/s/338458521755/scratchpad/tre-d/foto'); LIB = TMP + '/pylib'
sys.path[:0] = [QUI, LIB]
import numpy as np

# ---------------------------------------------------------------- sviluppo
def sviluppa(px, out, ev=0.0, grana=.007, vign=.20, contrasto=.10, seme=3):
    """px: HxWx3 lineare (Rec.709). Curva morbida per canale: lineare fino a .55, poi spalla."""
    from PIL import Image; from scipy.ndimage import gaussian_filter
    h, w, _ = px.shape; x = np.maximum(px, 0) * 2 ** ev
    alte = np.maximum(x - 1.1, 0).clip(0, 4)                          # alone leggero dei punti bruciati, come in un obiettivo vero
    x = x + .05 * np.stack([gaussian_filter(alte[..., c], w * .010) for c in range(3)], -1)
    yy, xx = np.mgrid[0:h, 0:w]; r2 = ((xx / w - .5) / .75) ** 2 + ((yy / h - .52) / .75) ** 2
    x = x * (1 - vign * np.clip(r2, 0, 1) ** 1.3)[..., None]
    q = np.clip((yy / h - .895) / .095, 0, 1); x = x * (1 - .55 * q * q * (3 - 2 * q))[..., None]      # il pavimento in fondo sfuma nel buio
    a = .50; x = np.where(x < a, x, a + (1 - a) * np.tanh((x - a) / (1 - a)))
    s = np.where(x <= .0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-6) ** (1 / 2.4) - .055)
    s = s + contrasto * (s - .5) * s * (1 - s) * 2                   # un filo di contrasto
    g = np.random.default_rng(int(seme)).normal(size=(h, w)); g = gaussian_filter(g, .55); g /= g.std()
    s = s + grana * g[..., None] * (.35 + .65 * (1 - np.abs(2 * s.mean(-1, keepdims=True) - 1)))
    Image.fromarray((s.clip(0, 1) * 255 + .5).astype(np.uint8)).save(out, quality=95, subsampling=0)

def leggi_exr(p):
    import bpy
    i = bpy.data.images.load(p); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i)
    return a.reshape(h, w, 4)[::-1, :, :3]

if len(sys.argv) > 1 and sys.argv[1] == 'sviluppa':
    kw = dict(a.split('=') for a in sys.argv[4:]); sviluppa(leggi_exr(sys.argv[2]), sys.argv[3], **{k: float(v) for k, v in kw.items()}); sys.exit()

import bpy
from mathutils import Vector, Matrix
import scena as S, robot

# ---------------------------------------------------------------- lettere vere
FONT_WOFF = RADICE + '/carousels/2026-12-23-reel-motion-scopri/fonts/gsf-latin.woff2'; TTF = TMP + '/gsf-800.ttf'
LOGO = RADICE + '/brand/logo/ufficiale/logo-bianco.png'; CAP = 1432 / 2000
_F = {}
def font():
    if _F: return _F
    from fontTools.ttLib import TTFont; from PIL import ImageFont
    if not os.path.exists(TTF):
        from fontTools.varLib import instancer
        f = TTFont(FONT_WOFF); ax = {a.axisTag: a.defaultValue for a in f['fvar'].axes}; ax.update(wght=800, opsz=72)
        g = instancer.instantiateVariableFont(f, ax, overlap=instancer.OverlapMode.REMOVE); g.flavor = None; g.save(TTF)
    t = TTFont(TTF); _F.update(t=t, gs=t.getGlyphSet(), cm=t.getBestCmap(), pil=ImageFont.truetype(TTF, 1000)); return _F

def contorni(ch, n=7):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    F = font(); p = DecomposingRecordingPen(F['gs']); F['gs'][F['cm'][ord(ch)]].draw(p); L, cur = [], None
    for op, a in p.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            off = list(a[:-1]); end = a[-1]; p0 = cur[-1]
            for i, c in enumerate(off):
                e = end if i == len(off) - 1 else ((c[0] + off[i+1][0]) / 2, (c[1] + off[i+1][1]) / 2)
                cur += [((1-t)**2*p0[0] + 2*t*(1-t)*c[0] + t*t*e[0], (1-t)**2*p0[1] + 2*t*(1-t)*c[1] + t*t*e[1]) for t in np.linspace(0, 1, n + 1)[1:]]; p0 = e
        elif op == 'curveTo':
            p0 = cur[-1]; b, c, e = a; cur += [tuple((1-t)**3*p0[k] + 3*t*(1-t)**2*b[k] + 3*t*t*(1-t)*c[k] + t**3*e[k] for k in (0, 1)) for t in np.linspace(0, 1, 2*n)[1:]]
        elif op in ('closePath', 'endPath'):
            q = [cur[0]]
            for v in cur[1:]:
                if math.dist(v, q[-1]) > 3: q.append(v)
            if math.dist(q[0], q[-1]) <= 3: q.pop()
            L.append([(x / 2000, y / 2000) for x, y in q])
    return L

def largo(t, s, tr=0): return font()['pil'].getlength(t) / 1000 * s + tr * s * (len(t) - 1)

def scritta(t, x, z, y, s, mat, d=.10, bw=.012, tr=-.004, parent=None, storto=.7, seed=0):
    """una lettera = un pezzo di legno; x = bordo sinistro, z = linea di base, y = parete su cui e' avvitata"""
    F = font(); r = np.random.default_rng(seed + len(t)); O = []
    for i, ch in enumerate(t):
        if ch == ' ': continue
        cx = x + (F['pil'].getlength(t[:i+1]) - F['pil'].getlength(ch)) / 1000 * s + tr * s * i
        L = contorni(ch); xs = [p[0] for l in L for p in l]; zs = [p[1] for l in L for p in l]; mx, mz = (min(xs)+max(xs))/2, (min(zs)+max(zs))/2
        L = [[((a-mx)*s, (b-mz)*s) for a, b in l] for l in L]; k = storto if ch not in ".,'’" else 0; dd = d * r.uniform(.94, 1.06)
        o = S.prism('lettera', L, dd, mat, (cx + mx*s, y - dd/2 - .004, z + mz*s + r.normal()*.0015*k), bw, (math.pi/2, math.radians(r.normal()*.55*k), 0), parent=parent); O.append(o)
    return O

def targa(t, x, z, y, s, parent=None, d=.055, px=.20, pz=.17, storto=-1.0, seed=0, viti=True):
    giu = .16*s if any(c in t for c in 'gjpqy') else 0
    """parola chiave: targa di smalto bianco, lettere blu in rilievo. Restituisce la larghezza totale."""
    w = largo(t, s); W, Hh = w + 2*px*s, (CAP + 2*pz) * s; e = bpy.data.objects.new('targa', None); S.COL.objects.link(e); e.parent = parent
    e.location = (x + W/2, y, z + CAP*s/2); e.rotation_euler = (0, math.radians(storto), 0)
    S.prism('targa', [S.rrect(W, Hh + giu, .085*s, 0, -giu/2, 8)], d, M_targa(), (0, -d/2 - .012, 0), .012, parent=e)
    if viti:
        prima = set(S.COL.objects); S.screws([(a*(W/2 - .085*s), -d - .013, b*(Hh/2 - .085*s) - (giu if b < 0 else 0)) for a in (-1, 1) for b in (-1, 1)], .032*s, S.metal('acciaio', (.62, .60, .57), .24, dirt=.45))
        for o in set(S.COL.objects) - prima: o.parent = e
    scritta(t, -w/2, -CAP*s/2, -d - .010, s, M_blu(), .045, .008, parent=e, storto=.4, seed=seed); return W

def M_bianco(): return S.painted('bianco lettere', (.93, .91, .86), S.WOODL, .55, .38, (1, 1, .12), .25, .012, .28)
def M_targa(): return S.enamel('smalto targa', (.93, .91, .86), wear=.55, rough=.24)
def M_blu(): return S.painted('blu lettere', (.0040, .036, .82), S.WOODL, .25, .45, (1, 1, .12), .10, .010, .10)

def logo(cx, cz, y, larg, mat, d=.09):
    """logo ufficiale ritagliato: il contorno viene dall'immagine vera, non e' ridisegnato"""
    from PIL import Image; import contourpy; from scipy.ndimage import gaussian_filter
    a = Image.open(LOGO).convert('RGBA').getchannel('A'); a = np.pad(np.asarray(a.resize((a.width*2, a.height*2), Image.LANCZOS), float) / 255, 12); a = gaussian_filter(a, 1.0)
    k = larg / (a.shape[1] - 24); L = []
    for c in contourpy.contour_generator(z=a).lines(.5):
        c = c[:-1]; q = [c[0]]
        for v in c[1:]:
            if np.linalg.norm(v - q[-1]) > 4: q.append(v)
        A = .5*sum(p[0]*r[1] - r[0]*p[1] for p, r in zip(q, q[1:] + q[:1]))
        if abs(A) > 60: L.append([((p[0] - a.shape[1]/2)*k, -(p[1] - a.shape[0]/2)*k) for p in q])
    return S.prism('logo', L, d, mat, (cx, y - d/2 - .004, cz), .010)

# ---------------------------------------------------------------- luci
def punta(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler(); return o
def luci(tipo, L=(-6.8, -6.6, 6.9), forza=1.0):
    S.COL = bpy.context.scene.collection; A = lambda n, l, e, s, c, t, sy=None: punta(S.light(n, l, e, s, c, sy=sy), t)
    for m in bpy.data.materials:                        # blu meno lucido: il riflesso del bianco lo sbiadiva
        if m.name.startswith(('blu mobile', 'blu cartello', 'muro blu')) and m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED': n.inputs['Specular IOR Level'].default_value = .28; n.inputs['Coat Weight'].default_value *= .3
    for l in bpy.data.lights: l.energy *= 1.05          # le stanze restano accese anche col sole forte
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.24, .34, .62, 1); b.inputs[1].default_value = .16
    if tipo == 'sole':        # sole basso e caldo da sinistra, che entra da una finestra: macchia di luce sul robottino, resto in penombra
        A('chiave', L, 2500*forza, .42, (1, .925, .80), (0, .1, 1.4)); A('riempimento', (5.0, -8, 2.6), 135, 4, (.60, .75, 1), (.2, .5, 1.4))
        finestra(L)
    elif tipo == 'finestra':  # finestra grande e morbida, a 45 gradi da sinistra
        A('chiave', (-4.6, -5.6, 5.0), 720, 3.2, (1, .93, .82), (0, .2, 1.5), 2.6); A('riempimento', (5.5, -7.5, 3.0), 120, 4, (.62, .76, 1), (.2, .5, 1.6))
    else:                     # una lampada dura dall'alto, da teatro
        A('chiave', (-2.6, -4.0, 8.2), 1150, .35, (1, .88, .70), (-.4, .1, 1.2)); A('riempimento', (5.5, -7.5, 3.0), 130, 4, (.62, .76, 1), (.2, .5, 1.6))
    A('controluce', (-2.45, 1.75, 3.0), 95, .5, (1, .94, .86), (-.75, 0, 1.45))
    A('filo destro', (1.0, 1.2, 2.55), 38, .35, (1, .97, .93), (-.62, 0, 1.15))          # bordo chiaro neutro su corpo e coperchio, da dietro a destra

def finestra(L, k=.62):
    """sagoma di cartone davanti alla lampada, come sul set: il buco e' disegnato sul piano y=0 (x, z)"""
    L = Vector(L); buco = [(-2.6, -40), (.30, -40), (.62, .2), (1.05, 2.6), (2.9, 3.3), (2.9, 6), (-2.55, 6), (-2.45, 3.0), (-2.05, 2.4)]; fuori = [(-14, -50), (16, -50), (16, 16), (-14, 16)]
    P = lambda q: L + (Vector((q[0], 0, q[1])) - L) * k
    V = [P(q) for q in fuori + buco]; me = bpy.data.meshes.new('sagoma'); import mathutils.geometry as G
    F = [tuple(t) for t in G.tessellate_polygon([[Vector((x, z, 0)) for x, z in fuori], [Vector((x, z, 0)) for x, z in buco]])]
    n = len(V); V += [L + (Vector((x, 0, z)) - L)*.30 for x, z in ((-60, -3.9), (60, -3.9), (60, -90), (-60, -90))]; F.append((n, n+1, n+2, n+3))      # il pavimento davanti resta in ombra, senza righe dritte
    me.from_pydata(V, [], F); o = S.add('sagoma', me, S.flat_black()); o.visible_camera = o.visible_glossy = o.visible_diffuse = False

# ---------------------------------------------------------------- pose
R0 = (-.755, -.03, 0); SC = 1.05; CAMX = .02
S.CC.x = .20; S.PED.update(x=(-1.64, .78), n=10); S.BOARD.update(x=(-1.37, 1.41), z=(3.0, 4.06))
def mano(a, y=-.40, wrist=(-.45, 0, -1)): return robot.grip(tuple(S.handle_pos(a, y)), tuple(S.handle_axis()), wrist, world=True)
STANZE = ['novita', 'scoperte', 'assurde']
SCATTI = {
 'S1': dict(rooms=STANZE, scroll=.20, crank=340, mosso=.055, robot=dict(rot_z=6, lean=(-3, 5), hip=(-.02, .03, 0), head=(4, -6, 9), look=(0, .1), mouth='smile',
      glove_l=dict(pos=(-.525, -.30, 1.30), rot=(3, -3, 4), shape='open', scale=1.10), glove_r=mano(340))),
 'S2': dict(rooms=['assurde', 'novita', 'scoperte'], scroll=.12, crank=38, robot=dict(loc=(-.42, -.19, 0), rot_z=34, lean=(20, -7), hip=(0, .14, -.07), head=(6, -28, -7), lid=(-.03, .02, 9), eyes='squint', mouth='effort',
      glove_l=dict(pos=(-1.09, -.50, .70), rot=(0, -50, 0), shape='open', world=True), glove_r=mano(38, -.42, (-1, 0, -.1)), boot_l=dict(pos=(-.27, 0), yaw=-20), boot_r=dict(pos=(.20, -.27), yaw=10))),
 'S3': dict(rooms=['assurde', 'novita', 'scoperte'], scroll=0, crank=340, doors=True, seduto=True, sole=(-4.9, -6.6, 7.0), forza=.60, robot=dict(loc=(-.88, -.08, 0), rot_z=8, lean=(9, 4), head=(5, -10, 6), eyes='happy', mouth='open', hair=True, lid=(-.13, .27, 14),
      glove_r=mano(340))),
}

def titoli(nome, y=.62):
    S.COL = bpy.data.collections.new('titoli'); bpy.context.scene.collection.children.link(S.COL); b = M_bianco(); cx = CAMX
    if nome == 'S1':
        s = .322; t = 'Riposa il pollice.'; w = largo(t, s); scritta(t, cx - w/2, 3.685, y, s, b)
        s = .47; t = 'Scorro'; w = largo(t, s); g = .15*s; W = largo('io', s) + .40*s; p = largo('.', s); x = cx - (w + g + W + .04*s + p)/2
        scritta(t, x, 3.17, y, s, b); targa('io', x + w + g, 3.17, y, s); scritta('.', x + w + g + W + .04*s, 3.17, y, s, b)
    elif nome == 'S2':
        s = .43; t = 'Le cose'; w = largo(t, s); scritta(t, cx - w/2, 3.65, y, s, b)
        s = .48; W = largo('assurde', s) + .40*s; p = largo('.', s); x = cx - (W + .04*s + p)/2; targa('assurde', x, 3.165, y, s); scritta('.', x + W + .04*s, 3.165, y, s, b)
    else: logo(cx, 3.615, y, 1.80, b, .075); insegna()

INSEGNA_X = .535      # centro del cartello «Segui»: le scritte finiscono a x 953 su 1080, fuori dalla colonna dei pulsanti di Instagram
def insegna(x=(INSEGNA_X - .865, INSEGNA_X + .865), z=(1.635, 3.095), y=.60):
    """cartello appeso sotto quello del logo: [Segui] e la riga. Lo spazio per i testi finisce a y 990 (zona sicura)"""
    W, cx, zc, h = x[1] - x[0], (x[0] + x[1])/2, (z[0] + z[1])/2, z[1] - z[0]; b = M_bianco()
    S.box('insegna', W, .05, h, (cx, y + .025, zc), S.painted('blu cartello', S.BLUE), .012)
    S.prism('cornice insegna', [S.rrect(W + .04, h + .04, .08, cx, zc), S.rrect(W - .045, h - .045, .05, cx, zc)[::-1]], .08, S.painted('blu mobile', S.BLUE), (0, y + .02, 0), .015)
    for sx in (-1, 1): S.tube('spago insegna', [(cx + sx*.60, y + .03, z[1]), (cx + sx*.60, .66, z[1] + .12), (cx + sx*.60, .66, 3.5)], .014, S.cloth('spago', (.42, .27, .13)))
    s = .42; targa('Segui', cx - (largo('Segui', s) + .40*s)/2, 2.675, y, s, storto=-1.4)
    s = .262
    for i, t in enumerate(('Ogni giorno', 'scorriamo', 'noi per te.')): scritta(t, cx - largo(t, s, -.018)/2, 2.262 - i*.250, y, s, b, d=.07, tr=-.018, seed=i)

def pedana_fonda(h, k=.24):
    """pedana piu' profonda verso la camera: ci stanno i piedi puntati e il robottino seduto"""
    for o in list(h['collection'].objects):
        n = o.name.split('.')[0]
        if n in ('asse pedana', 'fianco pedana'): o.scale.y = 1 + k/1.2; o.location.y -= k/2
        elif n in ('fronte pedana', 'piede') or (n == 'chiodo' and o.location.y < 0 and abs(o.location.z) < .02) or (n in ('vite', 'taglio') and abs(o.location.z + .115) < .02 and o.location.y < -.5): o.location.y -= k

def catena_dietro(h, gradi, y=.755, z0=1.02, x=-.17):
    """la catena di scena.py saliva in diagonale e passava dentro il coperchio: qui va subito dietro, su una carrucola, e poi sale dritta lungo il mobile"""
    c = h['chain']; P = c['path']; st = P[40].copy(); su = [Vector((x, y, z)) for z in np.linspace(3.35, z0, 28)]
    giu = [Vector((x + (st.x - x)*t*t*(3 - 2*t), y + (st.y - y)*t*t*(3 - 2*t), z0 + (st.z - z0)*t)) for t in np.linspace(0, 1, 14)[1:]]; P[:41] = su + giu; cum = [0]
    for a, b in zip(P, P[1:]): cum.append(cum[-1] + (b - a).length)
    c['cum'] = cum
    while len(c['objs']) > int(cum[-1]/c['pit']) - 2: bpy.data.objects.remove(c['objs'].pop())
    S.set_crank(h, gradi); S.COL = h['collection']
    S.lathe('carrucola', [(0, -.03), (.075, -.03), (.08, -.024), (.05, -.012), (.05, .012), (.08, .024), (.075, .03), (0, .03)], S.metal('ottone', S.BRASS), (x, y + .085, z0 - .02), (0, math.pi/2, 0), seg=32)
    S.boxes('staffa', [(.02, .16, .05, (x + q*.045, y + .13, z0 - .02)) for q in (-1, 1)], S.metal('ferro', S.IRON), .005)

def seduto(p):
    """finito: seduto sulla pedana, stivali in avanti, una mano ancora sul manico, l'altra solleva il coperchio per il bordo"""
    def mondo(o): v = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', v); m = np.array(o.matrix_world); return v.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    p = dict(p, hip=(0, .10, -robot.HIP_Z)); r = robot.build(p); z = mondo(r['body'])[:, 2].min(); p['hip'] = (0, .10, -robot.HIP_Z - (z - .004)/p['scale'])
    bordo = r['lid'].matrix_world.copy(); robot.remove(r); a = math.radians(q_bordo[0] - 25); c = Vector((.572*math.cos(a), .572*math.sin(a), -.012)); 
    R3 = bordo.to_3x3().normalized(); dz = Matrix.Translation((0, 0, p['scale']*(p['hip'][2] + robot.HIP_Z))); P = dz @ bordo @ c
    fuori = Vector((math.cos(a), math.sin(a), 0)); su = Vector((0, 0, 1)); G = R3 @ Matrix((fuori.cross(su), fuori, su)).transposed()
    G = G @ Matrix.Rotation(math.radians(q_bordo[1]), 3, 'X'); p['glove_l'] = dict(pos=tuple(P), rot=tuple(math.degrees(v) for v in G.to_euler()), shape='pinch', world=True); r = robot.build(p); root = r['root']; inv = root.matrix_world.inverted().copy(); bm = inv @ r['body'].matrix_world
    for k, s, x, yaw, su in (('l', -1, -.33, -24, 62), ('r', 1, .27, 16, 55)):
        o = r['boot_' + k]; m = Matrix.Translation((x, -.62, .5)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(-su), 4, 'X') @ Matrix.Diagonal((1.0, 1.02, .95, 1)); o.matrix_basis = m; bpy.context.view_layer.update()
        zz = min(mondo(o)[:, 2].min(), mondo(r['sole_' + k])[:, 2].min()); m = Matrix.Translation((0, 0, (.003 - zz)/p['scale'])) @ m; o.matrix_basis = m
        A = np.array(m @ Vector((0, .045, .27))); su3 = np.array((m.to_3x3() @ Vector((0, 0, 1))).normalized()); H = np.array(bm @ Vector((s*.22, -.20, .085))); d0 = np.array((bm.to_3x3() @ Vector((s*.15, -1, .10))).normalized()); L = np.linalg.norm(H - A)
        old = r['leg_' + k]; old.data = robot.spring('gamba_' + k, robot.bez(H, d0, A, su3, L*.45, L*.45), .047, .0102, .0200, .032)
    # braccio alzato: la molla esce dritta dalla spalla e poi sale (la curva standard faceva un nodo)
    gm = r['glove_l'].matrix_basis; w = np.array(gm @ (robot.GRIP_WRIST + Vector((0, 0, .015)))); dz = -np.array(gm.to_3x3().col[2]); q = robot.SHO[-1]; sx = robot.body_x(-1, 0., q[2])
    sh = np.array(bm @ Vector((sx + .016, 0, q[2]))); t0 = np.array(bm.to_3x3() @ Vector((-1, -.15, .10))); t0 /= np.linalg.norm(t0)
    r['arm_l'].data = robot.spring('braccio_l', robot.avoid(robot.bez(sh, t0, w, dz, .34, .30), bm, .050), .0425, .0100, .0185, .030)
    bpy.context.view_layer.update(); vapore(r); return r
q_bordo = (222, 0)      # angolo del bordo afferrato, quanto si piega il polso

def vapore(r):
    """lo sbuffo e' ovatta, come si fa nella stop-motion: bioccoli staccati di fibre arricciate, sottili ai bordi"""
    g = np.random.default_rng(5); S.COL = bpy.context.scene.collection; s = S.Mat('ovatta'); m = s.done((.95, .945, .94), .95, None, Emission_Color=(1, .98, .96), Emission_Strength=.05); h = r['head'].matrix_world.to_translation(); m.node_tree.nodes
    for i, (x, y, z, d) in enumerate(SBUFFI):
        n = int(11000*(d/.19)**1.6) + 1500; K = 14; lob = np.concatenate([np.zeros((1, 3)), g.normal(0, .42, (5, 3))]); rl = np.r_[.62, g.uniform(.30, .50, 5)]; w = rl**3/(rl**3).sum()
        j = g.choice(6, n, p=w); u = g.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; p = lob[j] + u*(rl[j]*g.random(n)**.42)[:, None]
        # ciuffi: ogni fibra segue una guida vicina e si arriccia
        gd = g.normal(size=(70, 3)); gd /= np.linalg.norm(gd, axis=1)[:, None]; gp = lob[g.integers(0, 6, 70)] + gd*.4; k = np.argmin(((p[:, None] - gp[None])**2).sum(-1), 1); t = gd[k] + g.normal(0, .55, (n, 3)); t /= np.linalg.norm(t, axis=1)[:, None]
        ax = g.normal(size=(n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; L = g.uniform(.25, .70, n); Q = [p]
        for q in range(K - 1):
            c = np.cross(ax, t); t = t + c*(9.0/K)*g.uniform(.4, 1.4, (n, 1)) + g.normal(0, .10, (n, 3)) - .5*np.maximum(np.linalg.norm(p, axis=1) - .7, 0)[:, None]*p; t /= np.linalg.norm(t, axis=1)[:, None]; p = p + t*(L/K)[:, None]; Q.append(p)
        P = np.stack(Q, 1)*d*np.array([1.05, .8, .86]); c = robot.curves('ovatta', P, .00062*np.linspace(1, .6, K), g.random(n), m); o = bpy.data.objects.new('sbuffo', c); S.COL.objects.link(o); o.location = h + Vector((x, y, z)); o.rotation_euler = (0, g.uniform(-.5, .5), 0)
SBUFFI = ((-.56, .06, .52, .095), (.03, .28, 1.25, .20), (-.17, .28, 1.52, .13), (.05, .28, 1.70, .080), (-.09, .28, 1.86, .050))     # x, y, z dal collo, raggio

def camera(z=1.70, x=CAMX, d=10.6, lens=70, centro=1.80, f=.55, fuoco=10.25):
    """camera all'altezza del pupazzo, verticali dritte (decentramento), fondo appena morbido"""
    sc = bpy.context.scene; c = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); sc.collection.objects.link(c); c.location = (x, -d, z); c.rotation_euler = (math.pi/2, 0, 0)
    c.data.lens = lens; c.data.shift_y = (centro - z) / (d * 36 / lens); c.data.dof.use_dof = True; c.data.dof.focus_distance = fuoco; c.data.dof.aperture_fstop = f; sc.camera = c; return c

def scorre(h, dz):
    """il palazzo e la catena si muovono davvero durante lo scatto (dz unita' con l'otturatore aperto): robottino, argano e cartello restano nitidi"""
    sc = bpy.context.scene; sc.frame_set(1); mossi = list(h['slots']) + [o for o in h['chain']['objs'] if o.location.y > .60 and o.location.z > 1.15]
    for o in mossi:
        z = o.location.z
        for f, s in ((0, -1), (2, 1)): o.location.z = z + s*dz; o.keyframe_insert('location', index=2, frame=f)
        a = o.animation_data.action
        for c in a.layers[0].strips[0].channelbags[0].fcurves:
            for k in c.keyframe_points: k.interpolation = 'LINEAR'
    sc.frame_set(1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 1.0; sc.render.motion_blur_position = 'CENTER'

def monta(nome, luce='sole', titolo=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); q = SCATTI[nome]; S.BLUE = (.0030, .034, .80)      # sotto il sole forte da' a schermo il #2340FF
    S.BOARD['z'] = (3.17, 4.06) if q.get('doors') else (3.0, 4.06)
    h = S.build(rooms=q['rooms'], scroll=q['scroll'], doors=q.get('doors', False), crank_angle=q['crank'])
    for o in bpy.data.objects:                          # le ciabatte sul frigo, viste in piccolo, sembravano una M famosa: via
        if o.name.startswith(('ciabatta', 'infradito')): o.hide_render = True
    for o in h['crank'].children:                      # manico piu' lungo: ci stanno due guanti (scena.py non si tocca)
        if o.name.startswith('manico'): o.scale.z = q.get('manico', 2.05)
    pedana_fonda(h); catena_dietro(h, q['crank']); p = {'loc': R0, 'scale': SC, **q['robot']}; r = seduto(p) if q.get('seduto') else robot.build(p); luci(luce, q.get('sole', (-6.8, -6.6, 6.9)), q.get('forza', .82))
    if titolo: titoli(nome)
    camera()
    if q.get('mosso'): scorre(h, q['mosso'])
    return h, r

def rendi(out, k=.5, s=24, crop=None):
    sc = bpy.context.scene;
    if crop: sc.render.use_border = sc.render.use_crop_to_border = True; sc.render.border_min_x, sc.render.border_max_x = crop[0]/1080, crop[2]/1080; sc.render.border_min_y, sc.render.border_max_y = 1-crop[3]/1920, 1-crop[1]/1920
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = s; c.use_adaptive_sampling = True; c.adaptive_threshold = .02 if s > 64 else .04
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 3; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = round(1080*k), round(1920*k); sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
    exr = os.path.splitext(out)[0] + '.exr' if out.startswith(TMP) else TMP + '/' + os.path.basename(out)[:-4] + '.exr'; sc.render.filepath = exr; t = time.time(); bpy.ops.render.render(write_still=True); print('RENDER', round(time.time() - t, 1), flush=True)
    sviluppa(leggi_exr(exr), out)

if __name__ == '__main__':
    import argparse; p = argparse.ArgumentParser(); p.add_argument('nome'); p.add_argument('out'); p.add_argument('--k', type=float, default=.5); p.add_argument('--s', type=int, default=24); p.add_argument('--luce', default='sole'); p.add_argument('--titolo', type=int, default=1); p.add_argument('--crop', default='')
    a = p.parse_args(); t = time.time(); monta(a.nome, a.luce, a.titolo); print('MONTATO', round(time.time() - t, 1), flush=True); rendi(a.out, a.k, a.s, [float(v) for v in a.crop.split(',')] if a.crop else None)
