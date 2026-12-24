"""Scena del Reel 3D: palazzo-mobile che scorre, argano, pedana, stanza intorno.
API:  h = build(rooms=["novita","scoperte","assurde"], scroll=0.0, doors=False, crank_angle=0)
      set_scroll(h, 0.37)   set_crank(h, 120)   set_doors(h, 1.0)
      camera_consigliata()  luci_prova()        manichino()   (solo per le prove)
rooms[0] e' la stanza intera al centro con scroll=0; scroll sale di 1 = arriva dal basso la stanza dopo (in ciclo).
crank_angle in gradi: 0 = manico in alto, positivo = orario visto dalla camera.
Le luci delle stanze sono dentro la scena; le luci principali le mette chi fa le foto."""
import bpy, bmesh, math, random, json, os
import numpy as np
from mathutils import Vector, Matrix, Euler
pi = math.pi
# ---------------------------------------------------------------- misure (le stesse di contratto.json)
ROBOT = (-1.02, 0, 0)
CC = Vector((-0.08, -0.20, 0.62)); CR = 0.30          # centro manovella, raggio
WROT = -42.0                                           # argano di tre quarti: il manico viene verso la camera e verso il robottino, e si vede di fianco
PED = dict(x=(-1.74, .46), n=9)                         # pedana
FLOOR = -0.22
TX, TY = 0.62, 0.95                                   # centro del mobile, piano davanti
W, H, D, P = 1.85, 2.0, 1.15, 2.2                     # apertura, profondita', passo fra le stanze
Z0 = 0.56                                             # pavimento della stanza intera
MW = 2.2                                              # larghezza modulo
BOARD = dict(x=(-1.72, 1.80), z=(3.08, 4.62), y=0.62) # cartello del titolo
BLUE = (0.0168, 0.0513, 0.90)
CREAM = (0.80, 0.70, 0.54); ENAMEL = (0.90, 0.87, 0.79); INK = (0.012, 0.012, 0.014)
WOOD = (0.36, 0.20, 0.095); WOODL = (0.55, 0.36, 0.19); BRASS = (0.78, 0.50, 0.18); IRON = (0.10, 0.10, 0.11)
COL = None
M = {}
R = random.Random(7)

# ---------------------------------------------------------------- materiali
class Mat:
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.nt = s.m.node_tree; s.b = s.nt.nodes['Principled BSDF']; s._co = None
    def n(s, t, inp=None, **kw):
        o = s.nt.nodes.new('ShaderNode' + t)
        for k, v in kw.items(): setattr(o, k, v)
        for k, v in (inp or {}).items(): s.set(o.inputs[k], v)
        return o
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.nt.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and sock.type == 'RGBA': sock.default_value = (*v[:3], 1)
        else: sock.default_value = v
    def co(s):
        if s._co is None:
            tc = s.n('TexCoord'); oi = s.n('ObjectInfo')
            r = s.n('Math', {0: oi.outputs['Random'], 1: 37.0}, operation='MULTIPLY')
            s._co = s.n('VectorMath', {0: tc.outputs['Object'], 1: r.outputs[0]}, operation='ADD').outputs[0]
        return s._co
    def noise(s, scale, detail=3, stretch=None, rough=.55):
        v = s.co()
        if stretch: v = s.n('VectorMath', {0: v, 1: stretch}, operation='MULTIPLY').outputs[0]
        return s.n('TexNoise', {'Vector': v, 'Scale': scale, 'Detail': detail, 'Roughness': rough}).outputs[0]
    def math(s, op, a, b=0.0, c=None):
        d = {0: a, 1: b}
        if c is not None: d[2] = c
        return s.n('Math', d, operation=op).outputs[0]
    def ramp(s, v, lo, hi, a=0.0, b=1.0):
        return s.n('MapRange', {0: v, 1: lo, 2: hi, 3: a, 4: b}, interpolation_type='SMOOTHSTEP').outputs[0]
    def mix(s, f, a, b, mode='MIX'):
        o = s.n('Mix', data_type='RGBA', blend_type=mode)
        s.set(o.inputs[0], f); s.set(o.inputs[6], a); s.set(o.inputs[7], b); return o.outputs[2]
    def vary(s, col, amt=.2, scale=3):
        f = s.ramp(s.noise(scale, 3), .3, .7)
        return s.mix(f, tuple(c*(1-amt) for c in col), tuple(min(1, c*(1+amt*.7)) for c in col))
    def edge(s, radius=.03):
        g = s.n('NewGeometry'); bv = s.n('Bevel', {'Radius': radius}, samples=4)
        d = s.n('VectorMath', {0: bv.outputs[0], 1: g.outputs['True Normal']}, operation='DOT_PRODUCT')
        return s.math('SUBTRACT', 1.0, d.outputs['Value'])
    def facet(s):
        """1 sugli smussi (normale non allineata agli assi dell'oggetto): netto, non rumoroso come il nodo Bevel"""
        t = s.n('VectorTransform', vector_type='NORMAL', convert_from='WORLD', convert_to='OBJECT'); s.set(t.inputs[0], s.n('NewGeometry').outputs['True Normal'])
        a = s.n('VectorMath', {0: t.outputs[0]}, operation='ABSOLUTE'); q = s.n('SeparateXYZ', {0: a.outputs[0]}).outputs
        return s.math('LESS_THAN', s.math('MAXIMUM', q[0], s.math('MAXIMUM', q[1], q[2])), .975)
    def bump(s, h, strength=.3, dist=.01, prev=None):
        d = {'Height': h, 'Strength': strength, 'Distance': dist}
        if prev is not None: d['Normal'] = prev
        return s.n('Bump', d).outputs[0]
    def done(s, col, rough, normal=None, **kw):
        s.set(s.b.inputs['Base Color'], col); s.set(s.b.inputs['Roughness'], rough)
        if normal is not None: s.set(s.b.inputs['Normal'], normal)
        for k, v in kw.items(): s.set(s.b.inputs[k.replace('_', ' ')], v)
        return s.m

def painted(name, col, under=WOODL, wear=.5, rough=.42, grain=(1, 1, .12), coat=.15, r=.03, chips=.5):
    """vernice a mano su legno: pennellate, spigoli consumati a macchie, puntini scheggiati dove si vede il legno"""
    if name in M: return M[name]
    s = Mat(name); blu = col[2] > 3*max(col[0], col[1])
    if blu: under = (.50, .32, .09)                          # sul blu il legno va tenuto giallo, se no sembra viola
    e = s.math('MULTIPLY', s.facet(), .05+.10*wear)
    n1 = s.noise(24, 7, rough=.72, stretch=tuple(.55 if g < .5 else 1 for g in grain)); big = s.noise(2.1, 3)
    v = s.math('ADD', s.math('ADD', n1, e), s.math('MULTIPLY', s.math('SUBTRACT', big, .5), .40))
    lim = .682-.05*chips; w = s.ramp(v, lim, lim+.008); lip = s.ramp(v, lim-.035, lim)     # lip = orlo scuro della scheggia
    g = s.noise(45, 4, stretch=grain); br = s.noise(11, 5, stretch=tuple(.35*x if x < .5 else 2.2*x for x in grain), rough=.7)
    u = s.mix(s.ramp(g, .35, .65), tuple(c*.55 for c in under), under)
    c = s.vary(col, .20, 1.7); c = s.mix(s.ramp(br, .32, .70, 0, .55), c, tuple(x*(.55 if blu else .8) for x in col))
    if blu: c = s.mix(s.ramp(br, .62, .80, 0, .35), c, (.035, .13, 1.0))
    c = s.mix(s.math('MULTIPLY', lip, .55), c, tuple(x*.35 for x in col)); c = s.mix(w, c, u)
    ro = s.math('ADD', s.math('MULTIPLY', w, .4), s.ramp(br, .3, .7, rough-.10, rough+.16))
    h = s.math('SUBTRACT', s.math('ADD', s.math('MULTIPLY', br, .9), s.math('MULTIPLY', g, .25)), s.math('MULTIPLY', w, .8))
    n = s.bump(h, .5, .007)
    M[name] = s.done(c, ro, n, Coat_Weight=coat, Coat_Roughness=.3); return M[name]

def enamel(name, col, under=(.05, .03, .02), wear=.6, rough=.2):
    """smalto cotto su lamiera: lucido, ondulato, bordi scheggiati scuri con alone di ruggine"""
    if name in M: return M[name]
    s = Mat(name); n1 = s.noise(22, 6, rough=.7); v = s.math('ADD', s.math('MINIMUM', s.math('MULTIPLY', s.edge(.03), 9.0), .26+.24*wear), n1)
    sp = s.math('ADD', s.noise(8.5, 7, rough=.62), s.math('MULTIPLY', s.noise(1.7, 1), .30))   # scheggiature sparse
    v = s.math('MAXIMUM', v, s.math('ADD', sp, .075+.10*min(wear, 1)))
    w = s.ramp(v, .985, 1.0); halo = s.ramp(v, .90, 1.0, 0, .6)
    c = s.mix(s.ramp(s.noise(5, 5), .45, .75, 0, .3), col, tuple(a*b for a, b in zip(col, (.80, .68, .48))))
    c = s.mix(halo, c, tuple(x*.4 for x in col) if col[2] > 2*max(col[0], col[1]) else (.42, .22, .09)); c = s.mix(w, c, under)
    n = s.bump(s.math('SUBTRACT', s.noise(7, 2), s.math('MULTIPLY', w, .5)), .25, .012)
    ro = s.math('ADD', s.ramp(s.noise(14, 5), .35, .7, rough, rough+.18), s.math('MULTIPLY', w, .5))
    M[name] = s.done(c, ro, n, Coat_Weight=.35, Coat_Roughness=.12); return M[name]

def wood(name, a=WOOD, b=WOODL, axis=2, rough=.55, wear=.5, scale=1.0, long=1.0, graffi=False):
    if name in M: return M[name]
    s = Mat(name); st = [14*scale]*3; st[axis] = .9*scale*long
    g = s.noise(1.6, 6, stretch=tuple(st), rough=.62); g2 = s.noise(9, 3, stretch=tuple(st))
    c = s.mix(s.ramp(g, .33, .68), tuple(x*.55 for x in a), b)
    c = s.mix(s.ramp(g2, .58, .68, 0, .6), c, tuple(x*.35 for x in a))
    oi = s.n('ObjectInfo'); c = s.mix(s.math('MULTIPLY', oi.outputs['Random'], .35), c, tuple(x*.5 for x in a))
    w = s.ramp(s.math('ADD', s.math('MULTIPLY', s.edge(.03), 4*wear), s.noise(18, 5)), .8, 1.05, 0, .75)
    c = s.mix(w, c, tuple(min(1, x*1.45) for x in b))
    if graffi:      # calpestato: macchie grandi, graffi chiari in diagonale
        c = s.mix(s.ramp(s.noise(1.3, 5), .48, .72, 0, .55), c, tuple(x*.45 for x in a))
        gr = s.ramp(s.noise(5, 2, stretch=(6, .35, 1)), .735, .75, 0, .5); c = s.mix(gr, c, tuple(min(1, x*1.5) for x in b))
    n = s.bump(s.math('SUBTRACT', g, s.math('MULTIPLY', g2, .6)), .5, .008)
    M[name] = s.done(c, s.ramp(s.noise(8, 4), .3, .7, rough-.1, rough+.18), n); return M[name]

def metal(name, col, rough=.32, grime=(.03, .02, .012), dirt=.6):
    if name in M: return M[name]
    s = Mat(name); n1 = s.noise(12, 7, rough=.68)
    d = s.ramp(s.math('SUBTRACT', n1, s.math('MULTIPLY', s.edge(.02), 2.0)), .50, .66, 0, dirt)
    c = s.mix(d, s.vary(col, .12, 6), grime)
    n = s.bump(s.math('ADD', s.noise(60, 3, stretch=(1, 1, .15)), s.math('MULTIPLY', n1, .8)), .22, .004)
    M[name] = s.done(c, s.math('ADD', s.math('MULTIPLY', d, .4), s.ramp(n1, .3, .7, rough-.06, rough+.16)), n, Metallic=s.math('SUBTRACT', 1.0, s.math('MULTIPLY', d, .7))); return M[name]

def felt(name, col, stripes=None):
    if name in M: return M[name]
    s = Mat(name); c = s.vary(col, .16, 9)
    if stripes:
        tc = s.n('TexCoord'); sp = s.n('SeparateXYZ', {0: tc.outputs['Object']})
        v = s.math('ADD', s.math('MULTIPLY', sp.outputs[2], stripes[1]), s.math('MULTIPLY', s.noise(5, 2), .9))
        v = s.ramp(s.math('SINE', v), .05, .3); c = s.mix(v, c, s.vary(stripes[0], .2, 9))
    n = s.bump(s.math('ADD', s.noise(130, 4), s.math('MULTIPLY', s.noise(25, 3), .8)), .7, .012)
    M[name] = s.done(c, .95, n, Sheen_Weight=.5, Sheen_Roughness=.4); return M[name]

def cloth(name, a, b=None, k=0, axis=0):
    if name in M: return M[name]
    s = Mat(name); c = s.vary(a, .1, 12)
    tc = s.n('TexCoord').outputs['Object']; sp = s.n('SeparateXYZ', {0: tc})
    if b:
        v = s.ramp(s.math('SINE', s.math('MULTIPLY', sp.outputs[axis], k)), -.05, .05); c = s.mix(v, c, s.vary(b, .15, 12))
    wv = s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', sp.outputs[0], 520)), s.math('SINE', s.math('MULTIPLY', sp.outputs[1], 520)))
    M[name] = s.done(c, .85, s.bump(s.math('ADD', wv, s.noise(40, 3)), .35, .004), Sheen_Weight=.25); return M[name]

def image_mat(name, arr, rough=.85, sub=.0):
    if name in M: return M[name]
    h, w = arr.shape[:2]; im = bpy.data.images.new(name, w, h); a = np.ones((h, w, 4), np.float32); a[..., :3] = arr[::-1]
    im.pixels.foreach_set(a.ravel()); im.pack()
    s = Mat(name); uv = s.n('TexCoord').outputs['UV']; t = s.n('TexImage', {0: uv}); t.image = im
    st = s.ramp(s.noise(6, 5), .5, .8, 0, .4); c = s.mix(st, t.outputs[0], (.62, .46, .28), 'MULTIPLY')
    M[name] = s.done(c, rough, s.bump(s.noise(30, 4), .3, .005)); return M[name]

def emit(name, col, k):
    if name in M: return M[name]
    s = Mat(name); M[name] = s.done(col, .4, Emission_Color=col, Emission_Strength=k); return M[name]

def sand_mat():
    if 'sand' in M: return M['sand']
    s = Mat('sand'); g = s.noise(230, 2); c = s.mix(s.ramp(g, .35, .65), (.60, .39, .18), (.93, .72, .43))
    c = s.mix(s.ramp(s.noise(420, 1), .66, .70), c, (.25, .15, .08))
    M['sand'] = s.done(c, .92, s.bump(s.math('ADD', g, s.noise(26, 4)), .8, .008)); return M['sand']

def resin(name, col):
    if name in M: return M[name]
    s = Mat(name); n1 = s.noise(7, 4, stretch=(1, 1, 2.2)); c = s.mix(s.ramp(n1, .35, .7), tuple(x*.62 for x in col), tuple(min(1, x*1.35+.02) for x in col))
    M[name] = s.done(c, .16, s.bump(n1, .5, .02), Coat_Weight=.6, Coat_Roughness=.08); return M[name]

def plaster(name, col):
    if name in M: return M[name]
    s = Mat(name); a = s.noise(2.2, 5, stretch=(1, 1, .5)); br = s.noise(14, 5, stretch=(1, 1, .12), rough=.7)
    c = s.mix(s.ramp(a, .3, .72), tuple(x*.72 for x in col), tuple(min(1, x*1.12) for x in col))
    M[name] = s.done(c, s.ramp(br, .3, .7, .55, .8), s.bump(s.math('ADD', br, s.math('MULTIPLY', a, .8)), .35, .014)); return M[name]

# ---------------------------------------------------------------- forme
def add(name, data, mat, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, data); COL.objects.link(o); o.location = loc; o.rotation_euler = rot
    for m in (mat if isinstance(mat, (list, tuple)) else [mat]):
        if m is not None: data.materials.append(m)
    if parent: o.parent = parent
    return o

def bev(o, w, seg=3):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = True
    o.data.shade_smooth(); return o

def boxes(name, items, mat, bw=.012, seg=3, **kw):
    """items: (sx,sy,sz,(x,y,z)[,rot]) uniti in una sola mesh"""
    V, F = [], []
    for it in items:
        sx, sy, sz, l = it[:4]; m = Euler(it[4]).to_matrix() if len(it) > 4 else None
        k = len(V); j = min(sx, sy, sz)*.03
        for x, y, z in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)):
            v = Vector((x*sx/2+R.uniform(-j, j), y*sy/2+R.uniform(-j, j), z*sz/2+R.uniform(-j, j)))
            if m: v = m @ v
            V.append(v+Vector(l))
        F += [tuple(k+i for i in f) for f in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); o = add(name, me, mat, **kw)
    return bev(o, bw, seg) if bw else o

def box(name, sx, sy, sz, loc, mat, bw=.012, seg=3, **kw):
    return boxes(name, [(sx, sy, sz, (0, 0, 0))], mat, bw, seg, loc=loc, **kw)

def rrect(w, h, r, cx=0, cy=0, n=8):
    p = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n+1):
            a = math.radians(a0+90*i/n); p.append((cx+sx*(w/2-r)+r*math.cos(a), cy+sy*(h/2-r)+r*math.sin(a)))
    return p
def circle(r, cx=0, cy=0, n=28): return [(cx+r*math.cos(2*pi*i/n), cy+r*math.sin(2*pi*i/n)) for i in range(n)]

def prism(name, loops, depth, mat, loc=(0, 0, 0), bw=.01, rot=(pi/2, 0, 0), **kw):
    """sagoma 2D con fori, spessa `depth`, che guarda verso -Y"""
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = max(depth/2-bw, 0); c.bevel_depth = bw; c.bevel_resolution = 2; c.offset = -bw
    for l in loops:
        s = c.splines.new('POLY'); s.points.add(len(l)-1); s.use_cyclic_u = True
        for p, q in zip(s.points, l): p.co = (q[0], q[1], 0, 1)
    return add(name, c, mat, loc, rot, **kw)

def lathe(name, prof, mat, loc=(0, 0, 0), rot=(0, 0, 0), seg=40, ang=35, wob=.0, **kw):
    V, F = [], []
    for r, z in prof:
        for i in range(seg):
            a = 2*pi*i/seg; k = r*(1+wob*math.sin(3*a+z*9)); V.append((k*math.cos(a), k*math.sin(a), z))
    for j in range(len(prof)-1):
        for i in range(seg):
            a, b = j*seg+i, j*seg+(i+1) % seg; F.append((a, b, b+seg, a+seg))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(ang))
    return add(name, me, mat, loc, rot, **kw)

def smooth(pts, n=8):
    p = [Vector(x) for x in pts]; p = [2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; out = []
    for i in range(1, len(p)-2):
        for k in range(n):
            t = k/n; a, b, c, d = p[i-1:i+3]
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[p[-2]]

def tube(name, pts, r, mat, cyc=False, taper=None, res=3, **kw):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = cyc; s.use_smooth = True
    for i, (p, q) in enumerate(zip(s.points, pts)):
        p.co = (*q, 1); p.radius = taper(i/(len(pts)-1)) if taper else 1
    return add(name, c, mat, **kw)

def grid(name, nu, nv, f, mat, thick=0, uv=True, **kw):
    V = [f(i/nu, j/nv) for j in range(nv+1) for i in range(nu+1)]
    F = [(j*(nu+1)+i, j*(nu+1)+i+1, (j+1)*(nu+1)+i+1, (j+1)*(nu+1)+i) for j in range(nv) for i in range(nu)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.shade_smooth()
    if uv:
        l = me.uv_layers.new(); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', idx)
        a = np.stack([(idx % (nu+1))/nu, (idx//(nu+1))/nv], 1).astype(np.float32); l.data.foreach_set('uv', a.ravel())
    o = add(name, me, mat, **kw)
    if thick: m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = thick; m.offset = 0
    return o

def screws(pts, r=.014, mat=None, y=-1):
    """teste di vite con l'intaglio, che guardano -Y"""
    mat = mat or metal('ottone', BRASS)
    for x, yy, z in pts:
        a = R.uniform(0, pi)
        lathe('vite', [(0, .006), (r*.55, .0055), (r*.9, .003), (r, 0), (r, -.004)], mat, (x, yy, z), (pi/2, 0, 0), seg=14)
        box('taglio', r*1.7, .003, r*.28, (x, yy-.0052, z), flat_black(), 0, rot=(0, a, 0))

def flat_black():
    if 'nero' not in M: s = Mat('nero'); M['nero'] = s.done((.01, .009, .008), .7)
    return M['nero']

def fuzz(o, n, length, mat, r=.0012, droop=.3, seed=0):
    """peluria vera: striscioline sottili piantate sulla superficie"""
    dg = bpy.context.evaluated_depsgraph_get(); me = None
    try: me = bpy.data.meshes.new_from_object(o)            # senza modificatori: basta per i nostri usi
    except Exception: return
    me.calc_loop_triangles(); v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    t = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)
    bpy.data.meshes.remove(me); g = np.random.default_rng(seed); a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    nn = np.cross(b-a, c-a); ar = np.linalg.norm(nn, axis=1)+1e-12; i = g.choice(len(t), n, p=ar/ar.sum()); nn = nn[i]/ar[i][:, None]
    q = np.sqrt(g.random(n))[:, None]; w = g.random(n)[:, None]; p = a[i]*(1-q)+b[i]*q*(1-w)+c[i]*q*w
    d = nn+g.normal(0, .55, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; L = length*g.uniform(.35, 1.2, (n, 1))
    s = np.cross(d, g.normal(0, 1, (n, 3))); s /= np.linalg.norm(s, axis=1)[:, None]+1e-9; s *= r
    mid = p+d*L*.55; tip = p+d*L*.9+g.normal(0, .35, (n, 3))*L; tip[:, 2] -= droop*L[:, 0]*.4
    V = np.stack([p-s, p+s, mid+s*.8, mid-s*.8, tip], 1).reshape(-1, 3); k = np.arange(n)[:, None]*5
    F = np.concatenate([k+[[0, 1, 2]], k+[[0, 2, 3]], k+[[3, 2, 4]]]); me = bpy.data.meshes.new('pelo')
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    x = add('pelo', me, mat); x.matrix_world = o.matrix_basis; x.location = o.location; x.rotation_euler = o.rotation_euler; x.parent = o.parent; return x

def light(name, loc, energy, size, col=(1, .66, .36), rot=(0, 0, 0), sy=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = col; l.size = size
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc; o.rotation_euler = rot; return o

# ---------------------------------------------------------------- immagini dipinte
def newsprint():
    g = np.random.default_rng(3); a = np.ones((400, 300, 3), np.float32)*np.array([.84, .79, .68], np.float32); a += g.normal(0, .02, a.shape); ink = np.array([.07, .07, .09])
    def r(x, y, w, h, c=ink, k=.92): a[y:y+h, x:x+w] = a[y:y+h, x:x+w]*(1-k)+np.array(c)*k
    def words(x0, x1, y, hh, lo, hi, k):
        x = x0
        while x < x1-lo: w = min(int(g.integers(lo, hi)), x1-x); r(x, y, w, hh, k=k); x += w+max(3, hh//3)
    words(70, 236, 18, 15, 26, 60, .80); r(16, 42, 268, 2, k=.7); r(16, 47, 268, 1, k=.6)
    words(16, 284, 58, 11, 14, 46, .82); words(16, 220, 76, 11, 12, 40, .82); words(16, 180, 96, 5, 8, 24, .6)
    yy, xx = np.mgrid[0:110, 0:160]; ph = .62-.25*(yy/110); ph[np.hypot((xx-108)/26, (yy-34)/26) < 1] = .80
    ph[yy > 74+10*np.sin(xx/17.)] = .26; ph[yy > 92+6*np.sin(xx/9.+1)] = .15; ph *= .9+.1*((xx+yy) % 4 < 2)      # foto finta: sole e colline a retino
    a[116:226, 16:176] = ph[..., None]*np.array([1, .96, .86])
    for cx, cw, y0 in ((188, 96, 116), (16, 78, 238), (104, 78, 238), (192, 92, 238)):
        y = y0
        while y < (228 if y0 == 116 else 386):
            x = cx
            while x < cx+cw-4:
                l = int(g.integers(5, 17)); l = min(l, cx+cw-x); r(x, y, l, 3, k=.62); x += l+3
            y += 7
    return np.clip(a, 0, 1)**1.6

def starmap():
    g = np.random.default_rng(11); h, w = 440, 560; yy, xx = np.mgrid[:h, :w]; a = np.ones((h, w, 3), np.float32)*np.array([.80, .70, .50], np.float32); a += g.normal(0, .015, a.shape)
    d = np.hypot(xx-280, yy-220); navy = np.array([.03, .08, .30]); cr = np.array([.93, .87, .70])
    a[d < 185] = navy
    for rr, t in ((185, 3), (192, 1.4), (140, 1), (95, 1), (50, 1)): a[abs(d-rr) < t] = cr if rr < 185 else navy
    for k in range(12):
        an = k*pi/6; e = abs((xx-280)*math.sin(an)-(yy-220)*math.cos(an)); a[(e < .7) & (d < 185)] = cr*.55
    def star(x, y, r): a[np.hypot(xx-x, yy-y) < r] = cr
    def line(p, q):
        n = 160
        for t in np.linspace(0, 1, n): x, y = p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t; a[int(y)-1:int(y)+1, int(x)-1:int(x)+1] = cr
    for _ in range(90):
        an, q = g.uniform(0, 2*pi), 175*math.sqrt(g.random()); star(280+q*math.cos(an), 220+q*math.sin(an), g.uniform(1, 2.6))
    for c in (((200, 130), (235, 118), (262, 140), (300, 128), (330, 96)), ((330, 200), (372, 180), (400, 215), (380, 262), (338, 250), (330, 200)), ((180, 250), (215, 272), (212, 320), (250, 345), (300, 330))):
        for p, q in zip(c, c[1:]): line(p, q)
        for p in c: star(*p, 5.5)
    for cx, cy in ((45, 45), (515, 45), (45, 395), (515, 395)):
        q = np.hypot(xx-cx, yy-cy); a[abs(q-26) < 2] = navy; a[q < 13] = navy
    a[(np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy)) > 8) & (np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy)) < 11)] = navy
    return np.clip(a, 0, 1)**1.8

# ---------------------------------------------------------------- pezzi comuni delle stanze (x -W/2..W/2, y 0=davanti..D, z 0..H)
def planks(name, w, d, n, mat, z, y0, along='y', x0=None, t=.05):
    if y0 == 0: y0, d = .102, d-.102                          # non deve bucare il pannello davanti
    x0 = -w/2 if x0 is None else x0
    for i in range(n):
        q = w/n
        box(name, q-.006, d, t, (x0+q*(i+.5), y0+d/2, z-t/2+R.uniform(-.003, .003)), mat, .006, 2, rot=(0, R.uniform(-.006, .006), 0))

def shell(wall, ceil):
    w, h = W+.12, H+.06
    box('fondo', w, .05, h, (0, D+.03, h/2-.03), wall, .004)
    for s in (-1, 1): box('lato', .05, D, h, (s*(w/2+.02), D/2+.02, h/2-.03), wall, .004)
    box('soffitto', w, D, .05, (0, D/2+.02, H+.05), ceil, .004)

def lamp(x, y, z, r=.13, e=5):
    tube('filo', [(x, y, z+.09), (x+.004, y, H+.05)], .005, flat_black())
    lathe('paralume', [(.018, .10), (.03, .095), (.034, .07), (r*.6, .045), (r, -.015), (r+.006, -.02), (r-.004, -.022), (r*.55, .034), (.02, .06)], enamel('smalto', ENAMEL), (x, y, z), (.04, .05, 0), seg=36)
    lathe('lampadina', [(0, -.045), (.02, -.04), (.032, -.018), (.026, .012), (.012, .035)], emit('luce', (1, .72, .40), 14), (x, y, z), seg=18)
    light('L', (x, y, z-.06), e, .10)

def module_front():
    """il pannello blu con l'apertura a schermo di telefono, la cornice di smalto e le viti"""
    paint = painted('blu mobile', BLUE, wear=.75, chips=.55, grain=(.12, 1, 1))
    prism('fronte', [rrect(MW, P-.012, .02, 0, H/2, 2), rrect(W, H, .26, 0, H/2, 12)[::-1]], .10, paint, (0, .05, 0), .012)
    prism('cornice', [rrect(W+.085, H+.085, .30, 0, H/2, 14), rrect(W-.02, H-.02, .25, 0, H/2, 14)[::-1]], .07, enamel('smalto', ENAMEL), (0, .0, 0), .014)
    box('listello', MW-.01, .05, .035, (0, -.01, -(P-H)/2), painted('blu mobile', BLUE), .012)
    screws([(sx*(W/2+.108), -.004, z) for sx in (-1, 1) for z in (.10, .72, 1.34, 1.92)], .017)
    # fessura e tasto, come il bordo di un telefono di latta
    prism('altoparlante', [rrect(.26, .026, .012)], .02, flat_black(), (0, -.005, H+.062), .002)
    lathe('tasto', [(0, .02), (.022, .018), (.028, .008), (.028, -.01)], metal('ottone', BRASS), (0, -.0, -.062+.0), (pi/2, 0, 0), seg=24)

def newspaper(loc, rot, w=.5, h=.4, open_=.05, seed=0):
    g = random.Random(seed); pm = image_mat('giornale', newsprint()); e = bpy.data.objects.new('giornale', None); COL.objects.link(e); e.location = loc; e.rotation_euler = rot
    p1, p2, p3 = g.uniform(0, 6), g.uniform(0, 6), g.uniform(.006, .012)
    for k in range(4):
        gap = .006+k*.007; hh = h-k*.004+g.uniform(-.008, .008)
        def f(u, v, k=k, gap=gap, hh=hh):
            s = v*2-1; a = abs(s); z = hh*a; o = gap*min(1, a*9)**.5+open_*a*a*(1+.25*k)
            y = (1 if s > 0 else -1)*o+p3*math.sin(u*5+p1)*a+.012*math.sin(v*7+u*3+p2)*a
            return ((u-.5)*(w-k*.004)*(1 if s < 0 else 1)+.006*math.sin(z*14+k), y, z)
        o = grid('foglio', 10, 28, f, pm, .003, parent=e)
        uv = o.data.uv_layers[0].data; a = np.empty(len(uv)*2, np.float32); uv.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 1] = np.abs(a[:, 1]*2-1); uv.foreach_set('uv', a.ravel())
    return e

# ---------------------------------------------------------------- stanza 1
def room_novita():
    wd = wood('legno', axis=2); wy = wood('legno y', axis=1); wx = wood('legno x', axis=0)
    shell(plaster('muro cannella', (.50, .235, .105)), plaster('soffitto', (.62, .50, .36)))
    planks('asse', W+.1, D, 9, wy, 0, 0)
    boxes('perline', [(.148, .03, .62, (-.99+.152*i, D-.02, .31)) for i in range(14)], painted('crema perline', (.66, .54, .38), wear=.6), .014)
    box('cimasa', W+.1, .06, .05, (0, D-.03, .64), wd, .014)
    # cassa di legno come tavolo
    boxes('cassa', [(1.24, .035, .105, (0, -.27, .06+.118*i)) for i in range(3)]+[(.06, .05, .37, (s*.56, -.29, .185)) for s in (-1, 1)], wx, .01, loc=(-.13, .66, 0))
    planks('piano', 1.30, .66, 5, wy, .43, .34, x0=-.78, t=.05)
    screws([(-.13+s*.56, .345, z) for s in (-1, 1) for z in (.06, .18, .30)], .013, metal('ferro', IRON, .4))
    # tostapane
    tx, ty, tz = -.13, .64, .43; sm = enamel('smalto toast', ENAMEL, wear=1.0, rough=.26); bl = enamel('smalto blu', BLUE, wear=.6); bk = enamel('bachelite', INK, (.05, .035, .025), .3, .3); st = metal('acciaio', (.62, .60, .57), .24, dirt=.45)
    side = rrect(1.0, .60, .20, 0, .34, 12)
    side = [(x*(1+.05*(.6-y)), max(y, .06)) for x, y in side]
    o = prism('corpo', [side], .46, sm, (tx, ty, tz), .07); o.data.bevel_resolution = 6
    prism('fascia blu', [rrect(1.055, .105, .03, 0, .20)], .475, bl, (tx, ty, tz), .012)
    boxes('filetti', [(1.062, .482, .012, (tx, ty, tz+z)) for z in (.138, .262)], st, .004)
    box('base', 1.04, .47, .075, (tx, ty, tz+.055), bk, .028, 4)
    for sx in (-.42, .42): lathe('piedino', [(0, 0), (.05, 0), (.045, .03), (.04, .04)], bk, (tx+sx, ty-.14, tz), seg=20)
    prism('piastra', [rrect(.80, .34, .05), rrect(.66, .075, .03, 0, .07)[::-1], rrect(.66, .075, .03, 0, -.07)[::-1]], .03, st, (tx, ty, tz+.645), .008, rot=(0, 0, 0))
    boxes('fessure', [(.66, .07, .02, (tx, ty+s*.07, tz+.638)) for s in (-1, 1)], flat_black(), .0)
    boxes('resistenza', [(.62, .008, .010, (tx, ty+s*.07+d, tz+.652)) for s in (-1, 1) for d in (-.02, .02)], emit('resistenza', (1, .22, .04), 5), .002)
    lathe('manopola', [(0, .05), (.05, .048), (.06, .035), (.062, 0)], bk, (tx+.33, ty-.24, tz+.20), (pi/2, 0, 0), seg=30)
    box('indice', .008, .006, .04, (tx+.33, ty-.293, tz+.222), sm, .001)
    lathe('ghiera', [(.082, 0), (.08, .012), (.066, .014)], st, (tx+.33, ty-.237, tz+.20), (pi/2, 0, 0), seg=36)
    prism('guida leva', [rrect(.028, .30, .013, 0, .36)], .02, flat_black(), (tx-.385, ty-.232, tz), .003)
    box('leva', .11, .06, .042, (tx-.385, ty-.262, tz+.27), bk, .018, 4)
    screws([(tx+s*.47, ty-.236, tz+.10) for s in (-1, 1)]+[(tx+s*.40, ty-.236, tz+.52) for s in (-.8, 1)], .014, st)
    # giornali che saltano fuori
    newspaper((tx-.13, ty+.07, tz+.42), (-.04, -.07, .03), .42, .44, .02, 1)          # ancora nella fessura
    newspaper((tx+.14, ty-.07, tz+.60), (.04, .13, -.05), .42, .42, .03, 2)          # mezzo fuori
    newspaper((.50, .52, 1.36), (.30, .62, -.34), .46, .38, .10, 3)                  # vola a destra
    newspaper((-.60, .50, 1.30), (.36, -.50, .34), .48, .40, .15, 4)                 # vola a sinistra, aperto
    th = cloth('filo', (.75, .7, .6))
    for p in ((.72, .50, 1.66), (-.79, .50, 1.63)): tube('spago', [p, (p[0]+.01, p[1], H+.04)], .0028, th)
    # pila legata con lo spago, campanello sopra
    px, py = .70, .52
    for i in range(7): newspaper((px+.02+R.uniform(-.02, .02), py-.20, .032+i*.058), (-pi/2, 0, R.uniform(-.09, .09)), .40, .42, .010, 20+i)
    zt = .032+7*.058
    tw = cloth('spago', (.42, .27, .13))
    tube('spago', [(px-.01, py-.225, 0), (px-.014, py-.235, .2), (px-.01, py-.225, zt+.012), (px-.01, py+.23, zt+.012)], .008, tw)
    tube('spago', [(px-.225, py-.03, 0), (px-.23, py-.03, .2), (px-.222, py-.03, zt+.012), (px+.22, py-.03, zt+.012)], .008, tw)
    boxes('piede campanello', [(.27, .27, .045, (px, py-.02, zt+.030))], wood('legno scuro', (.12, .055, .025), (.24, .12, .06), 0), .014)
    lathe('campana', [(.112, 0), (.118, .004), (.112, .02), (.108, .05), (.092, .088), (.062, .115), (.025, .127), (0, .129)], metal('ottone', BRASS), (px, py-.02, zt+.052), seg=44)
    lathe('bottone', [(.013, .12), (.013, .148), (.026, .15), (.026, .163), (.014, .17), (0, .171)], metal('ottone', BRASS), (px, py-.02, zt+.052), seg=22)
    lamp(.0, .62, 1.86, .14, 8)

# ---------------------------------------------------------------- stanza 2
def star(loc, r=.06):
    prism('stella', [[((r if i % 2 == 0 else r*.45)*math.sin(i*pi/5), (r if i % 2 == 0 else r*.45)*math.cos(i*pi/5)) for i in range(10)]], .022, painted('stella', (.74, .63, .45), wear=.8), loc, .006, rot=(pi/2, 0, R.uniform(-.5, .5)))
    tube('filo', [(loc[0], loc[1], loc[2]+r*.95), (loc[0], loc[1], H+.05)], .0025, cloth('filo', (.75, .7, .6)))

def room_scoperte():
    wy = wood('legno y', axis=1); wd = wood('legno', axis=2); br = metal('ottone', BRASS); dk = wood('legno scuro', (.12, .055, .025), (.24, .12, .06), 0)
    shell(plaster('muro notte', (.022, .062, .20)), plaster('soffitto notte', (.03, .07, .20)))
    planks('asse', W+.1, D, 9, wy, 0, 0)
    boxes('battiscopa', [(W+.1, .03, .13, (0, D-.02, .065))], wood('legno x', axis=0), .012)
    # mappa del cielo appesa
    mw, mh = .98, .77; mx, mz = -.36, 1.33
    grid('mappa', 24, 18, lambda u, v: (mx+(u-.5)*mw, D-.05-.012*math.sin(u*7)-.035*max(0, .16-v)*6*(.4+u), mz+(v-.5)*mh), image_mat('mappa', starmap()), .004)
    for z, k in ((mz+mh/2, 0), (mz-mh/2, .035)):
        tube('bacchetta', [(mx-mw/2-.05, D-.055-k, z), (mx+mw/2+.05, D-.055-k, z)], .017, dk)
        for s in (-1, 1): lathe('pomo', [(0, -.026), (.02, -.018), (.026, 0), (.02, .018), (0, .026)], br, (mx+s*(mw/2+.065), D-.055-k, z), (0, pi/2, 0), seg=18)
    tube('cordino', [(mx-.38, D-.055, mz+mh/2+.01), (mx, D-.04, mz+mh/2+.13), (mx+.38, D-.055, mz+mh/2+.01)], .005, cloth('spago', (.42, .27, .13)))
    # telescopio: asse locale +Z lungo il tubo
    o = Vector((-.34, .50, .85)); d = Vector((.80, -.10, .56)).normalized(); q = d.to_track_quat('Z', 'Y').to_euler()
    e = bpy.data.objects.new('telescopio', None); COL.objects.link(e); e.location = o; e.rotation_euler = q
    ble = painted('blu mobile', BLUE)
    for (r, a, b) in ((.105, -.12, .46), (.078, -.40, -.10), (.055, -.58, -.38)):
        lathe('tubo', [(r*.6, a), (r, a), (r*1.0, a+.01), (r, b-.01), (r, b), (r*.6, b)], br if r != .105 else enamel('smalto', ENAMEL), seg=40, parent=e)
        for z in (a+.02, b-.02): lathe('anello', [(r, -.022), (r*1.10, -.02), (r*1.14, -.008), (r*1.14, .008), (r*1.10, .02), (r, .022)], br, (0, 0, z), seg=40, parent=e)
    lathe('paraluce', [(.108, .44), (.135, .46), (.138, .60), (.146, .61), (.146, .625), (.128, .625), (.12, .56)], br, seg=44, parent=e)
    lathe('lente', [(0, .585), (.06, .58), (.122, .56)], resin('lente', (.05, .12, .3)), seg=40, parent=e)
    lathe('oculare', [(.03, -.56), (.032, -.62), (.055, -.63), (.062, -.665), (.05, -.68), (.02, -.672)], enamel('bachelite', INK, (.05, .035, .025), .3, .3), seg=30, parent=e)
    lathe('rotella', [(0, .05), (.035, .048), (.04, .04), (.04, .02), (.012, .018), (.012, 0)], br, (0, -.078, -.26), (pi/2, 0, 0), seg=20, parent=e)
    tube('cercatore', [(0, -.0, -.05), (0, -.0, .22)], .022, br, parent=e).location = (-.145, 0, .02)
    hub = o+Vector((0, 0, -.17))
    lathe('testa', [(.03, .10), (.05, .09), (.05, .02), (.085, .01), (.085, -.05), (.04, -.07), (0, -.07)], br, hub, seg=30)
    for a in (205, 335, 90):
        f = Vector((o.x+.36*math.cos(math.radians(a)), o.y+.30*math.sin(math.radians(a)), .02)); t = hub+(f-hub)*.10; v = f-t; L = v.length; r = v.to_track_quat('Z', 'Y').to_euler()
        box('gamba', .05, .034, L*.98, (t+f)/2, wd, .008, rot=r)
        lathe('puntale', [(.034, -.03), (.036, .04), (.0, .05)], br, f, r, seg=18)
        lathe('fascetta', [(.038, -.02), (.042, -.015), (.042, .015), (.038, .02)], br, t+v*.45, r, seg=20)
    # pianeta di feltro
    pc = (.46, .52, 1.45); pr = .235
    pm = felt('feltro pianeta', (.70, .24, .085), ((.80, .62, .38), 26)); V = []
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=5, radius=pr); 
    for v in bm.verts: n = v.co.normalized(); v.co *= 1+.018*math.sin(n.x*7+n.z*4)*math.sin(n.y*6+1)
    me = bpy.data.meshes.new('pianeta'); bm.to_mesh(me); bm.free(); me.shade_smooth(); po = add('pianeta', me, pm, pc, (.25, .38, 0)); fuzz(po, 16000, .015, pm, .0008)
    ro = lathe('anello feltro', [(pr*1.30, -.012), (pr*1.32, .012), (pr*1.62, .015), (pr*1.80, .010), (pr*1.82, -.006), (pr*1.6, -.014), (pr*1.30, -.012)], felt('feltro anello', (.80, .68, .48)), pc, (.36, .40, 0), seg=64, ang=60, wob=.006); fuzz(ro, 7000, .010, felt('feltro anello', (.80, .68, .48)))
    tube('filo', [(pc[0], pc[1], pc[2]+pr*.98), (pc[0], pc[1], H+.05)], .004, cloth('filo', (.75, .7, .6)))
    for s in ((.80, .75, 1.72), (.12, .40, 1.74), (.80, .45, 1.02)): star(s, .062)
    # scala a pioli appoggiata al muro
    lw = wood('legno chiaro', WOODL, (.72, .52, .30), 2)
    e = bpy.data.objects.new('scala', None); COL.objects.link(e); e.location = (.62, .66, 0); e.rotation_euler = (-.24, .0, -.06)
    for s in (-1, 1): box('montante', .045, .035, 1.46, (s*.17, 0, .73), lw, .010, parent=e)
    for i in range(6): tube('piolo', [(-.20, 0, .18+i*.225), (.20, 0, .18+i*.225+R.uniform(-.008, .008))], .017, wood('legno x', axis=0), parent=e)
    # libri
    for i, (c, w, t) in enumerate((((.32, .05, .03), .34, .07), (BLUE, .30, .055), ((.55, .42, .25), .26, .06))):
        z = sum((.07, .055, .06)[:i]); a = R.uniform(-.2, .2)
        box('libro', w, .24, t, (.18, .34, z+t/2), painted('libro%d' % i, c, (.6, .5, .35), .8), .008, rot=(0, 0, a)); box('pagine', w-.02, .235, t*.68, (.185, .335, z+t/2), painted('pagine', (.75, .66, .48), wear=.1), .002, rot=(0, 0, a))
    lamp(-.70, .42, 1.78, .12, 6)

# ---------------------------------------------------------------- stanza 3: il frigorifero con la spiaggia
def palm(base, k=1.0):
    trunk = smooth([(0, 0, -.05), (.05, -.01, .22), (.06, -.05, .45), (-.0, -.10, .70)], 10); bk = felt('tronco', (.34, .20, .10))
    e = bpy.data.objects.new('palma', None); COL.objects.link(e); e.location = base; e.scale = (k,)*3
    tube('tronco', trunk, .036, bk, taper=lambda t: 1.25-.5*t, parent=e)
    for i in range(1, len(trunk)-1):
        a = trunk[i]; d = (trunk[i+1]-trunk[i-1]).normalized(); r = .036*(1.25-.5*i/len(trunk))
        lathe('spira', [(r, -.012), (r*1.28, .004), (r*1.2, .012), (r*.9, .012)], bk, a, d.to_track_quat('Z', 'Y').to_euler(), seg=16, wob=.05, parent=e)
    top = trunk[-1]; gs = [felt('foglia a', (.045, .22, .05)), felt('foglia b', (.09, .33, .07))]
    for i in range(11):
        a = i*2*pi/11+R.uniform(-.15, .15); L = R.uniform(.34, .42); up = R.uniform(.08, .20) if i % 2 else R.uniform(-.0, .07); n = 16
        ca, sa = math.cos(a), math.sin(a)
        def f(u, v, ca=ca, sa=sa, L=L, up=up):
            r = L*v*(1-.12*v); z = up*math.sin(v*pi*.62)*1.6-.34*L*v**2.6*2; s = u*2-1
            wd = .062*math.sin(pi*min(1, v*.93+.07)**.75)*(1 if int(round(v*24)) % 2 else .62)+.004
            return (top.x+ca*r-sa*s*wd, top.y+sa*r+ca*s*wd, top.z+z-abs(s)*wd*.55)
        grid('foglia', 4, 24, f, gs[i % 2], .005, parent=e)
        tube('nervo', [f(.5, j/12) for j in range(12)], .004, gs[1], parent=e)
    for dx, dy in ((.035, -.04), (-.04, -.03), (.0, .04)): lathe('cocco', [(0, -.032), (.022, -.024), (.032, 0), (.022, .024), (0, .032)], felt('cocco', (.16, .08, .035)), top+Vector((dx, dy, -.045)), seg=16, parent=e)

def parasol(base, rot, rad=.25, h=.56):
    e = bpy.data.objects.new('ombrellone', None); COL.objects.link(e); e.location = base; e.rotation_euler = rot
    tube('asta', [(0, 0, -.12), (0, 0, h+.03)], .0095, painted('bianco palo', (.80, .74, .62), wear=.4), parent=e)
    n, sub, rows = 8, 6, 8; V, F, mi = [], [], []
    for j in range(rows+1):
        t = j/rows
        for i in range(n*sub):
            q = (i % sub)/sub; sag = math.sin(pi*q); a = 2*pi*i/(n*sub); r = rad*math.sin(t*1.25)/math.sin(1.25)*(1-.055*sag*t); z = rad*.62*(math.cos(t*1.25)-1)/(1-math.cos(1.25))-.018*sag*t*(1 if t < .99 else -.4)
            V.append((r*math.cos(a), r*math.sin(a), h+z))
    for j in range(rows):
        for i in range(n*sub):
            k = (i+1) % (n*sub); F.append((j*n*sub+i, (j+1)*n*sub+i, (j+1)*n*sub+k, j*n*sub+k)); mi.append((i//sub) % 2)
    # mantovana
    b = len(V); rr = rad
    for i in range(n*sub):
        q = (i % sub)/sub; a = 2*pi*i/(n*sub); x, y, z = V[rows*n*sub+i]; V.append((x*1.01, y*1.01, z-.028-.016*math.sin(pi*q)))
    for i in range(n*sub): k = (i+1) % (n*sub); F.append((rows*n*sub+i, b+i, b+k, rows*n*sub+k)); mi.append((i//sub) % 2)
    me = bpy.data.meshes.new('telo'); me.from_pydata(V, [], F); me.shade_smooth(); me.polygons.foreach_set('material_index', mi)
    o = add('telo', me, [cloth('tela bianca', (.88, .85, .77)), cloth('tela blu', BLUE)], parent=e); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .006
    lathe('puntale', [(.012, 0), (.018, .008), (.012, .02), (.016, .032), (0, .048)], painted('bianco palo', (.80, .74, .62)), (0, 0, h), seg=16, parent=e)

def deckchair(loc, rot, k=1.0):
    e = bpy.data.objects.new('sdraio', None); COL.objects.link(e); e.location = loc; e.rotation_euler = rot; e.scale = (k,)*3
    w = wood('legno chiaro', WOODL, (.72, .52, .30), 2, scale=2.5)
    # vista di lato nel piano YZ: schienale verso +Y
    A, B, C, DD = Vector((0, -.17, .11)), Vector((0, .16, .0)), Vector((0, .15, .30)), Vector((0, -.10, .0))
    for s in (-.105, .105):
        for a, b in ((A, B), (C, DD)):
            v = b-a; box('stecca', .018, .022, v.length+.02, (a+b)/2+Vector((s*(1 if a is C else .86), 0, 0)), w, .004, rot=v.to_track_quat('Z', 'Y').to_euler(), parent=e)
    for q in (A, C, B, DD): tube('traversa', [(-.115, q.y, q.z), (.115, q.y, q.z)], .010, w, parent=e)
    def f(u, v):
        p = C.lerp(A, v); sag = -.105*math.sin(pi*v**.85); return ((u-.5)*.175, p.y+sag*.25, p.z+.008+sag)
    grid('tela', 10, 22, f, cloth('tela righe', (.88, .85, .77), BLUE, 2*pi*4/.175, 0), .006, parent=e)

def room_assurde():
    br = metal('ottone', BRASS); st = metal('acciaio', (.62, .60, .57), .24, dirt=.45); sm = enamel('smalto', ENAMEL)
    shell(plaster('stucco', (.42, .42, .40)), plaster('soffitto', (.62, .50, .36)))
    tl = [enamel('piastrella a', (.035, .12, .55), wear=.25), enamel('piastrella b', (.03, .095, .46), wear=.25)]; n = .172
    cells = [(i, j) for i in range(12) for j in range(12)]
    for q in (0, 1): boxes('piastrelle', [(n-.010, .025, n-.010, (-.946+n*i, D-.005+R.uniform(-.003, .003), .10+n*j), (R.uniform(-.012, .012), 0, R.uniform(-.012, .012))) for i, j in cells if R.random() < .5 and (cells.remove((i, j)) if q == 0 and False else True) and ((i*7+j*13+i*j) % 3 == 0) == bool(q)] if False else [(n-.010, .025, n-.010, (-.946+n*i, D-.005+R.uniform(-.003, .003), .10+n*j), (R.uniform(-.012, .012), 0, R.uniform(-.012, .012))) for i, j in cells if ((i*7+j*13+i*j) % 3 == 0) == bool(q)], tl[q], .010)
    for sx in (-1, 1): boxes('piastrelle lato', [(.025, n-.010, n-.010, (sx*(W/2+.045), .09+n*i, .10+n*j)) for i in range(6) for j in range(12)], tl[0], .010)
    t = .23
    for q in (0, 1): boxes('pavimento', [(t-.008, t-.008, .04, (-.92+t*i, .115+t*j, -.02), (R.uniform(-.01, .01), R.uniform(-.008, .008), 0)) for i in range(9) for j in range(5) if (i+j) % 2 == q], enamel('mattonella chiara', (.74, .66, .52), wear=.4, rough=.3) if q else enamel('mattonella scura', (.05, .07, .16), wear=.5, rough=.3), .010)
    # corpo del frigorifero
    fx, fw, fh, y0, y1, zb = .25, .98, 1.74, .56, 1.08, .20
    crem = enamel('frigo', (.84, .78, .64), wear=.7, rough=.18); inn = enamel('frigo dentro', (.72, .82, .86), wear=.2, rough=.25)
    e = bpy.data.objects.new('frigorifero', None); COL.objects.link(e); e.location = (fx, 0, 0)
    ih = fh-zb-.09; iw = fw-.17; cz = zb+ih/2
    o = prism('scocca', [rrect(fw, fh-.05, .17, 0, .05+(fh-.05)/2, 12), rrect(iw, ih, .11, 0, cz, 10)[::-1]], y1-y0, crem, (0, (y0+y1)/2, 0), .028, parent=e); o.data.bevel_resolution = 4
    prism('bordo dentro', [rrect(iw+.028, ih+.028, .12, 0, cz, 10), rrect(iw-.012, ih-.012, .105, 0, cz, 10)[::-1]], .03, st, (0, y0+.008, 0), .006, parent=e)
    prism('parete dentro', [rrect(iw+.02, ih+.02, .11, 0, cz, 10), rrect(iw-.006, ih-.006, .105, 0, cz, 10)[::-1]], y1-y0-.05, inn, (0, (y0+y1)/2+.01, 0), .002, parent=e)
    s = Mat('cielo'); tc = s.n('TexCoord').outputs['Object']; zz = s.n('SeparateXYZ', {0: tc}).outputs[1]
    M['cielo'] = s.done(s.mix(s.ramp(s.math('ADD', zz, s.math('MULTIPLY', s.noise(6, 4, stretch=(1, 4, 1)), .25)), .8, 1.65), (.83, .80, .64), (.16, .50, .86)), .8, s.bump(s.noise(20, 4, stretch=(.2, 1, 1)), .3, .006), Emission_Color=(.45, .70, 1), Emission_Strength=.10)
    prism('cielo', [rrect(iw+.02, ih+.02, .1, 0, cz, 8)], .03, M['cielo'], (0, y1-.02, 0), .002, parent=e)
    for sx in (-.38, .38): lathe('piedino', [(0, 0), (.05, 0), (.042, .05), (.04, .08)], enamel('bachelite', INK, (.05, .035, .025), .3, .3), (sx, y0+.09, 0), seg=22, parent=e)
    boxes('griglia', [(.013, .012, .055, (-.40+.032*i, y0-.004, .115)) for i in range(26)], flat_black(), .003, parent=e)
    boxes('serratura', [(.035, .05, .16, (fw/2-.045, y0-.02, .98)), (.05, .03, .05, (fw/2-.05, y0-.045, .98))], st, .012, parent=e)
    # sopra il frigo: ciabatte da mare
    for s2 in (-1, 1):
        sole = [(.052*math.cos(a)*(1-.18*math.sin(a)), .125*math.sin(a)) for a in np.linspace(0, 2*pi, 26)[:-1]]
        prism('ciabatta', [sole], .028, felt('gomma blu', BLUE), (.17+s2*.068, y0+.17, fh+.016), .008, rot=(0, 0, .25*s2-.4), parent=e)
        q = (.17+s2*.068, y0+.12, fh+.03); tube('infradito', smooth([(q[0]-.045, q[1]+.03, q[2]-.01), (q[0]-.02, q[1]-.01, q[2]+.045), (q[0], q[1]-.055, q[2]), (q[0]+.02, q[1]-.01, q[2]+.045), (q[0]+.045, q[1]+.03, q[2]-.01)], 6), .008, sm, parent=e)
    # nuvola di ovatta e sole di feltro
    cot = felt('ovatta', (.92, .91, .88))
    for cx, cz2, k in ((-.20, 1.46, 1.0), (.27, 1.52, .7)):
        for dx, dz, r in ((-.09, 0, .045), (-.03, .03, .062), (.045, .018, .055), (.10, -.005, .038), (.0, -.01, .05)):
            bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r*k); me = bpy.data.meshes.new('ovatta'); bm.to_mesh(me); bm.free(); me.shade_smooth()
            c = add('ovatta', me, cot, (fx+cx+dx*k, y1-.085+R.uniform(-.01, .01), cz2+dz*k)); c.scale = (1, .6, 1); fuzz(c, 900, .020, cot).scale = (1, .6, 1)
    # mare: onde intagliate, una dietro l'altra, con la schiuma di cotone
    for i, (yy, zt, col) in enumerate(((.98, 1.03, (.012, .075, .52)), (.93, .95, (.015, .13, .62)), (.88, .865, (.02, .22, .66)), (.83, .77, (.05, .38, .68)), (.785, .685, (.16, .55, .70)))):
        ph = i*1.7; amp = .020+.003*i; N = 60; xs = [-iw/2+iw*k/N for k in range(N+1)]
        top = [(x, zt+amp*(abs(math.sin(x*(9-.5*i)+ph))**.7*2-1)) for x in xs]
        prism('onda', [[(iw/2, zb+.0), *top[::-1], (-iw/2, zb+.0)][::-1]], .05, resin('mare%d' % i, col), (fx, yy, 0), .010)
        fo = tube('schiuma', [(fx+x, yy-.012, z-.004) for x, z in top], .009+.0022*i, cot, taper=lambda t, i=i: .75+.45*math.sin(t*47+i*2)**2); fuzz(fo, 1400, .013, cot)
    # sabbia: dal mare al bordo, poi giu' sul pavimento
    lip, ys = .58, y0
    def sz(x, y):
        nn = .010*math.sin(x*23+y*9)+.008*math.sin(x*41-y*31+2)+.012*math.sin(x*7+1+y*13)
        if y >= ys: return lip+.13*(y-ys)/.26+nn+.03*(x/.4)**2
        d = math.hypot((x-.0)*.80 if abs(x) < 9 else x, (ys-y)*1.02); d2 = math.hypot(max(0, abs(x+.03)-.13)*(1.22+.5*max(0, x)), (ys-y)*1.02)
        h = lip+.02-d2*1.30+.10*max(0, d2-.28); tongue = .11-.62*max(0, d2-.36)
        return max(h, tongue if d2 > .3 else -1, -.03)+nn*min(1, max(0, h+.1)*6)
    NX, NY = 150, 130
    def fs(u, v):
        y = ys+.26-(.26+ys-.02)*v**.9; x = (u-.5)*(iw+.01 if y >= ys-.012 else 1.62)
        if y < ys-.012: x = (u-.5)*1.62
        return (x, y, sz(x, y))
    grid('sabbia dentro', 90, 40, lambda u, v: ((u-.5)*(iw+.01), ys+.26-.285*v, sz((u-.5)*(iw+.01), max(ys, ys+.26-.285*v)) if v < .93 else sz((u-.5)*(iw+.01), ys+.26-.285*v)-.005), sand_mat(), uv=False, loc=(fx, 0, 0))
    grid('sabbia fuori', NX, NY, lambda u, v: ((u-.5)*1.56, ys+.012-(ys+.06)*v, sz((u-.5)*1.56, min(ys-1e-4, ys+.012-(ys+.06)*v))), sand_mat(), uv=False, loc=(fx, 0, 0))
    g = np.random.default_rng(5); nG = 5200; x = g.normal(0, .36, nG); y = ys-.02-np.abs(g.normal(0, .26, nG)); keep = (y > .015) & (np.abs(x) < .86); x, y = x[keep], y[keep]; r = g.uniform(.0022, .0062, len(x))*(1+(g.random(len(x)) > .985)*1.6)
    z = np.array([max(0, sz(a, b)) for a, b in zip(x, y)])+r*.5; T = np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)])*.8
    V = (np.stack([x, y, z], 1)[:, None]+(T[None]+g.normal(0, .3, (len(x), 4, 3)))*r[:, None, None]).reshape(-1, 3); k = np.arange(len(x))[:, None]*4
    F = np.concatenate([k+[f] for f in ((0, 1, 2), (0, 3, 1), (0, 2, 3), (1, 3, 2))]); me = bpy.data.meshes.new('granelli'); me.from_pydata(V.tolist(), [], F.tolist()); add('granelli', me, sand_mat(), (fx, 0, 0))
    # vita da spiaggia
    parasol((fx-.21, y0+.02, sz(-.21, y0+.02)), (.40, -.24, .2), .245, .80)
    palm((fx+.27, y0+.10, sz(.27, y0+.1)), 1.0)
    deckchair((fx+.02, y0-.045, sz(.02, y0-.05)-.03), (.0, 0, .55), .98)
    # secchiello e paletta sul mucchio
    bx, by = fx+.33, .24; bz = max(0, sz(.33, .24))
    lathe('secchiello', [(.045, 0), (.05, 0), (.068, .10), (.074, .102), (.074, .11), (.062, .11), (.046, .012), (0, .012)], enamel('smalto blu', BLUE, wear=.6), (bx, by, bz-.01), (.25, -.18, 0), seg=30)
    tube('manico', smooth([(bx-.075, by, bz+.095), (bx-.06, by-.05, bz+.14), (bx+.05, by-.06, bz+.14), (bx+.085, by, bz+.09)]), .004, st)
    prism('stella marina', [[((.075 if i % 2 == 0 else .032)*math.sin(i*pi/5), (.075 if i % 2 == 0 else .032)*math.cos(i*pi/5)) for i in range(10)]], .024, felt('stella marina', (.78, .20, .06)), (fx-.24, .27, max(0, sz(-.24, .27))+.025), .011, rot=(.75, .1, .4))
    # porta aperta, cerniera a sinistra
    p = bpy.data.objects.new('porta', None); COL.objects.link(p); p.location = (fx-fw/2-.005, y0-.02, 0); p.rotation_euler = (0, 0, math.radians(-(180-146)+180+0)) ; 
    p.rotation_euler = (0, 0, -math.radians(146)); dw, dh = fw-.02, fh-.09; zc = .09+dh/2; X = dw/2
    # nel riferimento della porta: chiusa = lungo +X, faccia interna verso +Y
    prism('porta fuori', [rrect(dw, dh, .16, X, zc, 12)], .085, crem, (0, -.045, 0), .026, parent=p).data.bevel_resolution = 4
    prism('guarnizione', [rrect(dw-.07, dh-.07, .13, X, zc, 10), rrect(dw-.115, dh-.115, .11, X, zc, 10)[::-1]], .024, enamel('gomma', (.16, .16, .17), wear=0, rough=.6), (0, .006, 0), .008, parent=p)
    prism('interno porta', [rrect(dw-.12, dh-.12, .11, X, zc, 10), rrect(dw-.20, dh-.20, .08, X, zc, 10)[::-1]], .07, inn, (0, .02, 0), .016, parent=p)
    prism('fondo porta', [rrect(dw-.16, dh-.16, .08, X, zc, 10)], .03, inn, (0, .004, 0), .004, parent=p)
    for z in (.33, .84, 1.27):
        box('mensola', dw-.18, .115, .022, (X, .075, z), sm, .008, parent=p)
        for dz in (.055, .10): tube('ringhiera', smooth([(X-(dw/2-.10), .02, z+dz), (X-(dw/2-.10), .125, z+dz), (X-(dw/2-.13), .135, z+dz), (X+(dw/2-.13), .135, z+dz), (X+(dw/2-.10), .125, z+dz), (X+(dw/2-.10), .02, z+dz)], 5), .006, st, parent=p)
    # sulle mensole: pallone da spiaggia, bottiglie, ghiaccioli
    V, F, mi = [], [], []; n1, n2 = 36, 18; br_ = .135
    for j in range(n2+1):
        for i in range(n1): a, b = 2*pi*i/n1, pi*j/n2; V.append((br_*math.sin(b)*math.cos(a), br_*math.sin(b)*math.sin(a), br_*math.cos(b)))
    for j in range(n2):
        for i in range(n1): k = (i+1) % n1; F.append((j*n1+i, (j+1)*n1+i, (j+1)*n1+k, j*n1+k)); mi.append((i//6) % 2)
    me = bpy.data.meshes.new('pallone'); me.from_pydata(V, [], F); me.shade_smooth(); me.polygons.foreach_set('material_index', mi)
    add('pallone', me, [enamel('smalto', ENAMEL), enamel('smalto blu', BLUE)], (X+.12, .085, .345+br_), (.7, .5, 0), parent=p)
    for i, (dx, c) in enumerate(((-.27, ENAMEL), (-.15, (.05, .38, .55)), (-.02, ENAMEL))):
        lathe('bottiglia', [(0, 0), (.042, 0), (.046, .01), (.046, .12), (.038, .15), (.018, .18), (.018, .215), (.022, .217), (.022, .235), (0, .237)], [enamel('bottiglia%d' % i, c, wear=.2, rough=.12)], (X+dx, .072, .851), seg=26, parent=p)
        lathe('tappo', [(.023, .214), (.024, .24), (.0, .243)], bl_cap(), (X+dx, .072, .851), seg=20, parent=p)
    for i, dx in enumerate((.15, .26)):
        prism('ghiacciolo', [[(-.045, 0), (.045, 0), (.045, .14), (.03, .175), (0, .19), (-.03, .175), (-.045, .14)]], .04, resin('ghiaccio%d' % i, ((.75, .16, .06), (.10, .45, .62))[i]), (X+dx, .075, .885), .012, rot=(pi/2, .12*(1-2*i), 0), parent=p)
    prism('conchiglia', [[(0, 0)]+[(.10*math.cos(a)*(1+.05*math.cos(a*22)), .10*math.sin(a)*(1+.05*math.cos(a*22))) for a in np.linspace(.35, pi-.35, 40)]], .035, enamel('conchiglia', (.86, .62, .46), wear=.2, rough=.35), (X-.18, .085, 1.283), .010, parent=p)
    tube('perno', [(fx-fw/2-.012, y0-.02, 1.52), (fx-fw/2-.012, y0-.02, 1.62)], .022, st); tube('perno', [(fx-fw/2-.012, y0-.02, .18), (fx-fw/2-.012, y0-.02, .28)], .022, st)
    # luci: lampadina del frigo + luce calda della stanza
    lathe('luce frigo', [(0, -.035), (.03, -.025), (.036, 0), (.03, .012)], emit('luce fredda', (1, .92, .74), 9), (fx, .72, fh-.10), seg=20)
    light('L', (fx, y0+.06, fh-.11), 5.5, .55, (1, .90, .72), (-.25, 0, 0), .18)
    lamp(-.60, .60, 1.84, .13, 9); lamp(.84, .40, 1.84, .10, 5)
    light('L', (-.05, .10, H-.03), 11, .9, (1, .72, .44), (.42, 0, 0), .16)

def bl_cap(): return enamel('smalto blu', BLUE, wear=.6)

ROOMS = {'novita': room_novita, 'scoperte': room_scoperte, 'assurde': room_assurde}
ALIAS = {'novità': 'novita', 'cose assurde': 'assurde', 'cose_assurde': 'assurde', 'frigo': 'assurde'}

def room_collection(name):
    global COL
    name = ALIAS.get(name.lower(), name.lower()); c = bpy.data.collections.get('stanza '+name)
    if c: return c
    old, COL = COL, bpy.data.collections.new('stanza '+name); c = COL
    R.seed(len(name)*31); ROOMS[name](); module_front()
    if name != 'assurde': light('L', (0, .10, H-.03), 11, .9, (1, .70, .40), (.30, 0, 0), .16)
    COL = old; return c

# ---------------------------------------------------------------- argano
def winch(h):
    ir = metal('ferro', IRON, .42, dirt=.5); br = metal('ottone', BRASS); bk = painted('ghisa', (.016, .017, .022), (.30, .28, .26), .9, .38, chips=.35)
    prima = set(COL.objects); cx, cy, cz = CC; piv = bpy.data.objects.new('manovella_perno', None); COL.objects.link(piv); piv.location = (cx, 0, cz); h['crank'] = piv
    def side(y, t=.045):
        out = [(-.27, 0), (-.21, 0), (-.13, .10), (.13, .10), (.21, 0), (.27, 0), (.27, .05), (.235, .07), (.075, cz+.03)]
        out += [(.075*math.cos(a), cz+.03+.075*math.sin(a)) for a in np.linspace(.2, pi-.2, 9)]+[(-.075, cz+.03), (-.235, .07), (-.27, .05)]
        hole = [(-.125, .15), (.125, .15), (.045, cz-.09), (-.045, cz-.09)]
        prism('cavalletto', [out, hole[::-1]], t, bk, (cx, y, 0), .010)
        for s in (-1, 1): lathe('bullone', [(0, .03), (.02, .028), (.02, .012), (.032, .01), (.032, 0)], br, (cx+s*.245, y, .05), seg=6, ang=20)
    side(-.045); side(.40)
    for y, L in ((.0, 0),): tube('asse', [(cx, -.24, cz), (cx, .46, cz)], .026, metal('acciaio', (.62, .60, .57), .24, dirt=.45), res=6)
    # ruota dentata
    N = 22; r0, r1 = .325, .385; T = []
    for i in range(N):
        for f, r in ((.0, r0), (.18, r0), (.30, r1), (.56, r1), (.68, r0)): a = 2*pi*(i+f)/N; T.append((r*math.cos(a), r*math.sin(a)))
    holes = []
    for k in range(5):
        a0, a1 = 2*pi*k/5+.19, 2*pi*(k+1)/5-.19; o1 = [(.265*math.cos(a), .265*math.sin(a)) for a in np.linspace(a0, a1, 12)]; i1 = [(.115*math.cos(a), .115*math.sin(a)) for a in np.linspace(a1-.16, a0+.16, 6)]
        holes.append((o1+i1)[::-1])
    prism('ruota dentata', [T]+holes, .06, painted('ruota', CREAM, (.10, .08, .07), .45, .4, chips=.25), (0, .04, 0), .009, parent=piv)
    prism('cerchio', [circle(.30, n=48), circle(.275, n=48)[::-1]], .078, br, (0, .04, 0), .006, parent=piv)
    lathe('mozzo', [(0, .075), (.05, .073), (.062, .06), (.065, 0), (.085, -.005), (.085, -.02)], br, (0, .0, 0), (pi/2, 0, 0), seg=36, parent=piv)
    for k in range(5): a = 2*pi*k/5; lathe('rivetto', [(0, .014), (.012, .011), (.017, 0)], br, (.285*math.cos(a)*.0+.092*math.cos(a), .008, .092*math.sin(a)), (pi/2, 0, 0), seg=14, parent=piv)
    # tamburo di legno
    lathe('tamburo', [(0, -.12), (.27, -.12), (.30, -.115), (.30, -.10), (.245, -.09), (.245, .09), (.30, .10), (.30, .115), (.27, .12), (0, .12)], wood('legno', axis=2), (0, .235, 0), (pi/2, 0, 0), seg=48, parent=piv)
    # braccio + manico
    L = CR; arm = [(.062*math.cos(a), .062*math.sin(a)) for a in np.linspace(pi, 2*pi, 12)]+[(.048*math.cos(a), L+.048*math.sin(a)) for a in np.linspace(0, pi, 12)]
    prism('braccio', [arm], .040, painted('ghisa', INK), (0, -.165, 0), .008, parent=piv)
    lathe('dado', [(0, .035), (.028, .034), (.034, .026), (.034, 0)], br, (0, -.18, 0), (pi/2, 0, 0), seg=6, ang=20, parent=piv)
    # manico tornito: asse locale z -> -Y ; da y=-.18 a y=-.40
    prof = [(0, 0), (.030, 0), (.034, .008), (.034, .022)]; prof2 = [(.030, .02), (.036, .035), (.044, .075), (.046, .11), (.043, .15), (.037, .185), (.041, .20), (.036, .215), (.018, .222), (0, .223)]
    lathe('ghiera manico', prof, br, (0, -.18, L), (pi/2, 0, 0), seg=28, parent=piv)
    s = lathe('manico', prof2, wood('legno manico', (.45, .24, .09), (.86, .60, .30), 2, .34, .7, 2.2), (0, -.18, L), (pi/2, 0, 0), seg=32, parent=piv)
    # arpione che scatta sulla ruota
    prism('arpione', [[(-.02, -.02), (.02, -.03), (.05, .10), (.02, .17), (-.03, .165), (.0, .12)]], .03, br, (cx+.36, -.0, cz-.30), .006); boxes('mensolina', [(.05, .10, .36, (cx+.375, .03, .17))], bk, .012)
    w = bpy.data.objects.new('argano', None)               # tutto l'argano gira intorno alla verticale
    for o in set(COL.objects) - prima:
        if o.parent is None: o.location.x -= cx; o.parent = w
    COL.objects.link(w); w.location = (cx, 0, 0); w.rotation_euler = (0, 0, math.radians(WROT))
    # catena
    me = None; pit = .070; a, b, rr = .030, .056, .0115; nu, nv = 20, 8; V, F = [], []
    for i in range(nu):
        t = 2*pi*i/nu; c = Vector((a*math.cos(t), 0, b*math.copysign(abs(math.sin(t))**.8, math.sin(t)))); n = Vector((math.cos(t)*b, 0, math.sin(t)*a)).normalized()
        for j in range(nv): q = 2*pi*j/nv; V.append(c+n*rr*math.cos(q)+Vector((0, rr*math.sin(q), 0)))
    for i in range(nu):
        for j in range(nv): F.append((i*nv+j, i*nv+(j+1) % nv, ((i+1) % nu)*nv+(j+1) % nv, ((i+1) % nu)*nv+j))
    me = bpy.data.meshes.new('anello catena'); me.from_pydata(V, [], F); me.shade_smooth(); me.materials.append(metal('catena', (.50, .47, .43), .34, dirt=.55)); me.materials[0]
    rd = .272; dy0 = .17; path = [Vector((cx-rd-.02, .78, 3.35))]; st = Vector((cx-rd, dy0, cz))
    for i in range(1, 41): t = i/40; p = path[0].lerp(st, t); path.append(p)
    for i in range(1, 100): an = -pi/2-i*2*pi*1.55/99; path.append(Vector((cx+rd*math.sin(an), dy0+.13*i/99, cz+rd*math.cos(an))))
    for i in range(40, len(path)): path[i] = gira(path[i])
    for i in range(1, 40): path[i] = path[0].lerp(path[40], i/40)
    cum = [0]
    for p, q in zip(path, path[1:]): cum.append(cum[-1]+(q-p).length)
    h['chain'] = dict(path=path, cum=cum, pit=pit, r=rd, objs=[]); 
    for i in range(int(cum[-1]/pit)-2): o = bpy.data.objects.new('catena', me); COL.objects.link(o); h['chain']['objs'].append(o)
    # vaschetta/olio: chiodi e blocco sotto l'argano
    boxes('trave', [(.66, .14, .05, (cx, y, .0)) for y in (-.045, .40)], wood('legno x', axis=0), .012)

def gira(p):
    """dallo spazio dritto dell'argano al mondo"""
    c = Vector((CC.x, 0, 0)); return c+Matrix.Rotation(math.radians(WROT), 3, 'Z') @ (Vector(p)-c)

def set_crank(h, deg):
    h['crank'].rotation_euler = (0, math.radians(deg), 0); c = h['chain']; ph = (-math.radians(deg)*c['r']) % (2*c['pit']); cum, path = c['cum'], c['path']; k = 0
    for i, o in enumerate(c['objs']):
        s = i*c['pit']+ph
        while k < len(cum)-2 and cum[k+1] < s: k += 1
        t = (s-cum[k])/(cum[k+1]-cum[k]); p = path[k].lerp(path[k+1], t); d = path[k+1]-path[k]
        q = d.to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation((pi/4 if i % 2 else -pi/4)+.12*math.sin(i*2.1), 3, 'Z')
        o.matrix_basis = Matrix.Translation(p) @ q.to_4x4()

# ---------------------------------------------------------------- mobile, ambiente, ante
def tower(h):
    bl = painted('blu mobile', BLUE); x0 = MW/2
    for s in (-1, 1):
        box('montante', .13, .22, 6.6, (TX+s*(x0+.075), TY+.05, FLOOR+3.3), bl, .018)
        boxes('guida', [(.028, .012, 6.4, (TX+s*(x0+.075), TY-.066, FLOOR+3.3))], metal('ottone', BRASS), .004)
        box('fianco', .05, D+.1, 6.6, (TX+s*(x0+.10), TY+D/2+.14, FLOOR+3.3), bl, .01)
        screws([(TX+s*(x0+.075), TY-.074, z) for z in np.arange(-.05, 6, .55)], .012, metal('acciaio', (.62, .60, .57), .24, dirt=.45))
    box('zoccolo', MW+.46, .20, .12, (TX, TY-.02, FLOOR+.06), wood('legno x', axis=0), .02)
    box('zoccolo2', MW+.38, .16, .05, (TX, TY-.0, FLOOR+.145), bl, .016)
    # cartello del titolo: pannello calmo con cornice, appeso a due catenelle
    (a, b), (z0, z1), y = BOARD['x'], BOARD['z'], BOARD['y']; cx, w, hh = (a+b)/2, b-a, z1-z0; cal = painted('blu cartello', BLUE, wear=.45, chips=.12, rough=.5, grain=(.10, 1, 1))
    box('cartello', w, .05, hh, (cx, y+.025, (z0+z1)/2), cal, .01)
    prism('cornice cartello', [rrect(w+.05, hh+.05, .10, cx, (z0+z1)/2), rrect(w-.05, hh-.05, .06, cx, (z0+z1)/2)[::-1]], .10, bl, (0, y+.02, 0), .018)
    screws([(cx+s*(w/2-.10), y-.004, z) for s in (-1, 1) for z in (z0+.10, z1-.10)], .024)
    for x in (a+.35, b-.35):
        lathe('occhiello', [(.03, 0), (.034, .02), (.012, .03), (.012, .06)], metal('ottone', BRASS), (x, y+.02, z1+.02), seg=20)
        tube('fune', [(x, y+.02, z1+.05), (x+.01, y+.02, 7)], .018, cloth('spago', (.42, .27, .13)))

def environment():
    wy = wood('pavimento', (.15, .078, .040), (.34, .20, .105), 1, .5, .6, 2.4, .42, graffi=True); fe = metal('ferro', IRON)
    box('sottofondo', 9, 8, .04, (0, -1.6, FLOOR-.09), flat_black(), 0)      # chiude le fughe: sotto passano stanze accese
    for i in range(44):                                  # tavole strette verso la camera, giunte sfalsate, due chiodi per testa
        x = -3.3+.15*i; off = R.uniform(0, 1.6); y = -5.2+off-1.6
        while y < 2.3:
            L = min(R.uniform(1.1, 1.9), 2.35-y)
            if L > .2: box('tavola', .1455, L-.005, .06, (x, y+L/2, FLOOR-.03+R.uniform(-.003, .003)), wy, .006, 2, rot=(0, R.uniform(-.010, .010), 0))
            if L > .4 and abs(x) < 2.2:
                for yy in (y+.05, y+L-.05):
                    for q in (-.042, .042): lathe('chiodo tavola', [(0, .0035), (.0085, .003), (.0105, -.002)], fe, (x+q+R.uniform(-.006, .006), yy+R.uniform(-.008, .008), FLOOR+.0015), seg=10)
            y += max(L, .3)
    box('muro', 9, .1, 9, (0, 2.42, 3.8), plaster('muro blu', (.014, .043, .62)), 0)
    boxes('perlinato', [(.196, .04, 1.30, (-3.3+.20*i, 2.34, FLOOR+.65)) for i in range(32)], wood('perlinato', (.20, .11, .055), (.38, .23, .12), 2, .5, .6), .016)
    box('corrimano', 7, .10, .07, (0, 2.31, FLOOR+1.32), wood('legno x', axis=0), .02)
    box('battiscopa', 7, .07, .18, (0, 2.31, FLOOR+.09), wood('legno x', axis=0), .02)

def oil_can(loc):
    e = bpy.data.objects.new('oliatore', None); COL.objects.link(e); e.location = loc; e.rotation_euler = (0, 0, .5); br = metal('ottone', BRASS); b = enamel('smalto blu', BLUE, wear=.6)
    lathe('corpo', [(0, 0), (.115, 0), (.122, .008), (.122, .05), (.112, .07), (.070, .125), (.035, .15)], enamel('smalto', ENAMEL), seg=40, parent=e)
    lathe('collo', [(.036, .145), (.042, .15), (.042, .175), (.03, .185), (.016, .20)], br, seg=26, parent=e)
    tube('becco', smooth([(0, 0, .18), (.01, 0, .27), (.05, 0, .36), (.13, 0, .43)], 8), .015, br, taper=lambda t: 1.1-.75*t, parent=e)
    lathe('fascia', [(.1235, .012), (.1245, .016), (.1245, .040), (.1235, .044)], b, seg=40, parent=e)
    tube('manico', smooth([(-.03, 0, .165), (-.11, 0, .19), (-.165, 0, .13), (-.115, 0, .05)], 8), .010, br, parent=e)

def platform():
    wx = wood('pedana', (.30, .17, .08), (.60, .40, .21), 1, .5, .8, 1.0, .25); x0, x1 = PED['x']; y0, y1 = -.62, .60; n = PED['n']; q = (x1-x0)/n
    for i in range(n):
        box('asse pedana', q-.007, y1-y0+R.uniform(-.02, .02), .05, (x0+q*(i+.5), (y0+y1)/2, -.025), wx, .010, 3, rot=(R.uniform(-.002, .002), 0, R.uniform(-.004, .004)))
        for y in (y0+.07, y1-.07): lathe('chiodo', [(0, .003), (.010, .002), (.012, -.001)], metal('ferro', IRON), (x0+q*(i+.5)+R.uniform(-.02, .02), y, .0), seg=12)
    fr = painted('blu mobile', BLUE)
    box('fronte pedana', x1-x0-.02, .05, .135, ((x0+x1)/2, y0+.055, -.118), fr, .012); box('fianco pedana', .05, y1-y0-.08, .135, (x1-.04, (y0+y1)/2, -.118), fr, .012); box('fianco pedana', .05, y1-y0-.08, .135, (x0+.04, (y0+y1)/2, -.118), fr, .012)
    for x in (x0+.12, x1-.12): box('piede', .13, .13, .04, (x, y0+.10, FLOOR+.018), wood('legno', axis=2), .010)
    screws([(x, y0+.028, -.115) for x in np.linspace(x0+.12, x1-.12, 5)], .015)

def doors_build(h):
    fr = painted('blu mobile', BLUE); pn = painted('blu cartello', BLUE); w = MW/2+.13; z0, z1 = FLOOR+.19, 3.14; hh = z1-z0; h['doors'] = []
    h['tappo'] = box('tappo', MW+.02, .06, 3.6, (TX, TY-.06, 4.97), pn, .012)
    for s in (-1, 1):
        e = bpy.data.objects.new('anta', None); COL.objects.link(e); e.location = (TX+s*(MW/2+.14), TY-.10, 0); h['doors'].append((e, s)); X = -s*w/2
        loops = [rrect(w+.014, hh, .012, X, (z0+z1)/2, 3)]; hs = []
        for za, zb in ((z0+.14, z0+1.02), (z0+1.16, z1-.14)): hs.append(rrect(w-.28, zb-za, .12, X, (za+zb)/2, 8))
        prism('telaio anta', loops+[q[::-1] for q in hs], .07, fr, (0, 0, 0), .012, parent=e)
        for (za, zb) in ((z0+.14, z0+1.02), (z0+1.16, z1-.14)):
            box('specchio', w-.2, .03, zb-za+.06, (X, .018, (za+zb)/2), pn, .004, parent=e); prism('bugna', [rrect(w-.42, zb-za-.14, .07, X, (za+zb)/2)], .03, pn, (0, -.004, 0), .013, parent=e)
        lathe('pomello', [(.018, -.01), (.018, .03), (.045, .045), (.055, .07), (.045, .095), (.02, .105), (0, .106)], enamel('smalto', ENAMEL), (-s*(w-.075), -.035, 1.02), (pi/2, 0, 0), seg=30, parent=e)
        lathe('rosetta', [(.04, 0), (.038, .008), (.02, .012)], metal('ottone', BRASS), (-s*(w-.075), -.035, 1.02), (pi/2, 0, 0), seg=26, parent=e)
        if s < 0: box('battuta', .12, .02, hh, (w, .075, (z0+z1)/2), flat_black(), 0, parent=e)      # chiude la fessura fra le ante
        for z in (.25, 1.5, 2.8): tube('cerniera', [(0, -.045, z-.07), (0, -.045, z+.07)], .020, metal('ottone', BRASS), parent=e)

def set_doors(h, v):
    """0 = niente ante, 1 = chiuse; in mezzo ruotano sulle cerniere"""
    v = float(v); h['tappo'].hide_render = h['tappo'].hide_viewport = v < 1     # chiuso: niente stanze accese sopra il cartello
    for e, s in h['doors']:
        e.rotation_euler = (0, 0, s*math.radians(105)*(1-v))
        for o in e.children_recursive: o.hide_render = o.hide_viewport = v <= 0

def set_scroll(h, scroll):
    n = len(h['cols']); k0 = math.floor(scroll); f = scroll-k0
    for j, e in enumerate(h['slots']):
        k = j-2; e.location = (TX, TY, Z0+P*(f-k)); e.instance_collection = h['cols'][(k0+k) % n]
        e.hide_render = e.hide_viewport = e.location.z+H+.12 < FLOOR             # tutta sotto il pavimento: spenta

def build(rooms=('novita', 'scoperte', 'assurde'), scroll=0.0, doors=False, crank_angle=0):
    global COL
    M.clear()
    for c in [c for c in bpy.data.collections if c.name.startswith('stanza ') or c.name == 'scena']: bpy.data.collections.remove(c)
    sc = bpy.context.scene; COL = bpy.data.collections.new('scena'); sc.collection.children.link(COL); R.seed(7); h = {}
    rooms = list(rooms) or list(ROOMS); h['cols'] = [room_collection(r) for r in rooms]
    if len(rooms) == 1:                                   # sopra e sotto ci vogliono comunque altre stanze
        h['cols'] += [room_collection(r) for r in ROOMS if r != ALIAS.get(rooms[0].lower(), rooms[0].lower())]
    R.seed(5); environment(); oil_can((1.08, .28, FLOOR)); platform(); winch(h); tower(h); doors_build(h); h['slots'] = []
    for j in range(5):
        e = bpy.data.objects.new('piano %d' % j, None); COL.objects.link(e); e.instance_type = 'COLLECTION'; h['slots'].append(e)
    set_scroll(h, scroll); set_crank(h, crank_angle); set_doors(h, 1.0 if doors is True else float(doors or 0)); h['collection'] = COL
    return h

def handle_pos(deg, y=-.29):
    a = math.radians(deg); return gira((CC.x+CR*math.sin(a), y, CC.z+CR*math.cos(a)))
def handle_axis(): return Matrix.Rotation(math.radians(WROT), 3, 'Z') @ Vector((0, 1, 0))

# ---------------------------------------------------------------- solo per le prove
def camera_consigliata(pos=(0, -13.2, 3.3), target=(0, 0, 1.85), lens=75):
    sc = bpy.context.scene; c = bpy.data.objects.new('camera', bpy.data.cameras.new('camera')); sc.collection.objects.link(c); c.location = pos; c.data.lens = lens
    c.rotation_euler = (Vector(target)-Vector(pos)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = c; return c

def luci_prova(k=1.0):
    global COL
    sc = bpy.context.scene; COL = sc.collection
    def aim(o, t): o.rotation_euler = (Vector(t)-o.location).to_track_quat('-Z', 'Y').to_euler(); return o
    aim(light('chiave', (-4.6, -5.4, 6.6), 620*k, 1.1, (1, .86, .68)), (0, .3, 1.5))
    aim(light('riempimento', (5.5, -7.5, 3.2), 190*k, 4, (.62, .76, 1)), (.2, .5, 1.6))
    aim(light('controluce', (-2.6, 1.9, 4.6), 60*k, .6, (1, .9, .75)), (-1, 0, 1.7))
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .30, .60, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .25

def manichino():
    global COL
    COL = bpy.context.scene.collection
    box('manichino', .95, .70, 1.0, (ROBOT[0], 0, .85), painted('blu mani', BLUE), .16, 6); box('testa', .9, .66, .6, (ROBOT[0], 0, 1.6), felt('testa mani', CREAM), .2, 6)
    lathe('coperchio', [(.62, 0), (.6, .03), (.35, .12), (0, .16)], enamel('smalto', ENAMEL), (ROBOT[0], 0, 1.84), (0, .12, 0)); boxes('gambe', [(.2, .3, .36, (ROBOT[0]+s*.22, 0, .18)) for s in (-1, 1)], flat_black(), .05)
