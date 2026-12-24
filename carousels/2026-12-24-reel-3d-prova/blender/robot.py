"""Robottino di Scopri AI in Blender 5.2, tutto da codice.

    import robot
    r = robot.build(pose)          # dizionario di oggetti; r["root"] e' il genitore di tutto
    robot.remove(r)                # toglie il robot (le mesh pesanti restano in memoria per la posa dopo)

SPAZIO  piedi a z=0, altezza 2.0 (stivali-pomello), guarda verso -Y. "_l" = SINISTRA DI CHI GUARDA (x<0), "_r" = destra (x>0).
ANGOLI  sempre in gradi. Senza pose si ottiene la posa della foto A0 (guanto sinistro che saluta).

pose = {
  "loc": (x,y,z), "rot_z": gradi,            # tutto il robot (rot_z>0 = si gira verso destra di chi guarda)
  "scale": 1.0,
  "lean": (indietro, lato),                  # >0 = busto indietro (+Y); lato>0 = verso destra di chi guarda
  "hip": (dx, dy, dz),                       # sposta il bacino: le gambe a molla seguono (es. (0,.10,-.03) per tirare col peso)
  "head": (pitch, yaw, roll),                # pitch>0 guarda in su, yaw>0 gira verso destra, roll>0 piega a destra
  "lid": (dx, dz, tilt),                     # rispetto al coperchio appoggiato; "lid": None lo toglie
  "hair": False, "eyes": "open|squint|happy", "look": (dx, dz) da -1 a 1, "mouth": "smile|open|effort",
  "glove_l"/"glove_r": {"pos":(x,y,z), "rot":(x,y,z), "shape":"open|grip|pinch", "world":False, "scale":1.0},
  "boot_l"/"boot_r": {"pos":(x,y), "yaw":gradi},   # yaw>0 = punta verso destra
}
GUANTI  pos/rot sono nello spazio del robot (prima di loc/rot_z), oppure del mondo con "world": True.
  open: pos = polso; con rot (0,0,0) le dita vanno in su (+Z), il palmo guarda -Y (la camera).
  grip: pos = CENTRO DEL MANICO; con rot (0,0,0) il manico e' lungo X, il dorso sta dietro (+Y), il polso sotto (-Z).
  pinch: pos = BORDO di una lastra che va verso -Y; pollice sopra (+Z), dita sotto, polso sotto (-Z).
        manico consigliato: raggio 0.03-0.045, lungo almeno 0.30. Per un asse qualsiasi: grip(pos, axis, wrist).
"""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector, Euler

PRE = "ROB_"
REF_POSE = {
    "loc": (0, 0, 0), "rot_z": 0.0, "scale": 1.0, "lean": (0, 0), "hip": (0, 0, 0), "head": (0, 0, 10), "lid": (0, 0, 0),
    "hair": False, "eyes": "open", "look": (0, 0), "mouth": "smile",
    "glove_l": {"pos": (-0.612, -0.06, 1.235), "rot": (0, -4, 6), "shape": "open"},
    "glove_r": {"pos": (0.600, -0.15, 0.765), "rot": (180, 6, 18), "shape": "open"},
    "boot_l": {"pos": (-0.250, 0.0), "yaw": -50}, "boot_r": {"pos": (0.262, 0.01), "yaw": 47},
}
HIP_Z, NECK_Z = 0.485, 1.29
GRIP_WRIST = Vector((0, 0.04, -0.165))


def grip(pos, axis=(1, 0, 0), wrist=(0, 0.2, -1), world=False):
    """Guanto che stringe un manico: axis = asse del manico, wrist = verso dove va il polso (il gomito)."""
    x = Vector(axis).normalized()
    if x.x < 0: x = -x
    z = -Vector(wrist); z = (z - x * z.dot(x)).normalized()
    y = z.cross(x)
    e = Matrix((x, y, z)).transposed().to_euler()
    return {"pos": tuple(pos), "rot": tuple(math.degrees(a) for a in e), "shape": "grip", "world": world}


# ------------------------------------------------------------------ matematica
def wob(p, f, seed, n=7):
    """rumore morbido (somma di seni), circa -1..1"""
    r = np.random.default_rng(seed); o = np.zeros(p.shape[:-1])
    for _ in range(n):
        k = r.normal(size=3); k *= f * r.uniform(.6, 1.5) / np.linalg.norm(k)
        o += np.sin(p[..., 0] * k[0] + p[..., 1] * k[1] + p[..., 2] * k[2] + r.uniform(0, 6.28))
    return o / math.sqrt(n) / 1.2

def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def ell(p, c, r):
    q = p - np.array(c); r = np.array(r)
    k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)
def cap(p, a, b, r1, r2=None):
    a = np.array(a, float); b = np.array(b, float); r2 = r1 if r2 is None else r2
    h = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(p - a - h[..., None] * (b - a), axis=-1) - (r1 + (r2 - r1) * h)
def rbox(p, h, r):
    q = np.abs(p) - (np.array(h) - np.asarray(r)[..., None])
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r

def nets(fn, lo, hi, h):
    """surface nets: da campo di distanza a quad. Restituisce vertici, facce, curvatura (bordo consumato)."""
    lo = np.array(lo, float); n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1
    ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]
    F = fn(np.stack(np.meshgrid(*ax, indexing="ij"), -1).astype(np.float32)).astype(np.float32)
    s = F < 0
    c = [s[i:n[0]-1+i, j:n[1]-1+j, k:n[2]-1+k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    act = np.logical_or.reduce(c) & ~np.logical_and.reduce(c)
    I = np.argwhere(act); idx = -np.ones(act.shape, np.int64); idx[act] = np.arange(len(I))
    acc = np.zeros((len(I), 3)); cnt = np.zeros(len(I))
    cor = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(cor[a] - cor[b]).sum() != 1: continue
            fa = F[tuple((I + cor[a]).T)]; fb = F[tuple((I + cor[b]).T)]
            m = (fa < 0) != (fb < 0); t = np.where(m, fa / np.where(m, fa - fb, 1), 0)
            acc += m[:, None] * (cor[a] + t[:, None] * (cor[b] - cor[a])); cnt += m
    V = lo + h * (I + acc / cnt[:, None])
    Q = []
    for d in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][d]
        A = [slice(None)] * 3; B = [slice(None)] * 3; A[d] = slice(0, -1); B[d] = slice(1, None)
        sa, sb = s[tuple(A)], s[tuple(B)]
        E = np.argwhere(sa != sb); E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < n[u]-1) & (E[:, v] < n[v]-1)]
        flip = ~sa[tuple(E.T)]
        eu = np.eye(3, dtype=int)[u]; ev = np.eye(3, dtype=int)[v]
        q = np.stack([idx[tuple((E - o).T)] for o in (0*eu, eu, eu + ev, ev)], 1)
        q[flip] = q[flip][:, ::-1]; Q.append(q)
    # curvatura media dal laplaciano (passo 3 celle per non leggere il rumore)
    P = np.clip(np.round((V - lo) / h).astype(int), 3, n - 4); lap = -6 * F[tuple(P.T)]
    for d in range(3):
        for sg in (3, -3):
            q = P.copy(); q[:, d] += sg; lap = lap + F[tuple(q.T)]
    return V, np.concatenate(Q), lap / (3 * h) ** 2

def rev(prof, seg=200):
    """solido di rotazione intorno a Z da un profilo [(r,z)...]"""
    pr = np.array(prof, float); a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    V = np.stack([np.outer(pr[:, 0], np.cos(a)), np.outer(pr[:, 0], np.sin(a)), np.repeat(pr[:, 1:2], seg, 1)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(pr) - 1), np.arange(seg), indexing="ij"); jn = (j + 1) % seg
    return V, np.stack([i*seg + j, i*seg + jn, (i+1)*seg + jn, (i+1)*seg + j], -1).reshape(-1, 4)

def smooth_prof(pts, n=8):
    """Catmull-Rom sul profilo"""
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i-1:i+3]
            o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[-2]); return np.array(o)

def frames(C):
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    u = np.cross(T[0], [0, 1, .01]); u /= np.linalg.norm(u); U = [u]
    for t in T[1:]:
        u = U[-1] - t * (U[-1] @ t); U.append(u / np.linalg.norm(u))
    U = np.array(U); return T, U, np.cross(T, U)

def tube(C, r, k=10):
    """tubo lungo la curva C, r scalare o per punto"""
    r = np.broadcast_to(r, len(C)); _, U, W = frames(C); a = np.linspace(0, 2*math.pi, k, endpoint=False)
    V = (C[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None])).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(C) - 1), np.arange(k), indexing="ij"); jn = (j + 1) % k
    Q = np.stack([i*k + j, i*k + jn, (i+1)*k + jn, (i+1)*k + j], -1).reshape(-1, 4)
    e = (len(C) - 1) * k; caps = [np.array([[0, q + 1, q + 2, min(q + 3, k - 1)] for q in range(0, k - 2, 2)])[:, ::-1]]
    caps.append(caps[0][:, ::-1] + e)
    Q = np.concatenate([Q] + [c for c in caps]); return V, Q

def join(L):
    V, Q, o = [], [], 0
    for v, q in L: V.append(v); Q.append(q + o); o += len(v)
    return np.concatenate(V), np.concatenate(Q)

def resample(C, n):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, C[:, i]) for i in range(3)], 1), s[-1]


# ------------------------------------------------------------------ mesh e peluria
def mesh(name, V, Q, mats, attrs=None, smooth=True):
    me = bpy.data.meshes.new(PRE + name); Q = np.asarray(Q)
    tri = Q[:, 2] == Q[:, 3]
    me.vertices.add(len(V)); me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    n = np.where(tri, 3, 4); st = np.r_[0, np.cumsum(n)[:-1]]
    keep = np.ones(Q.shape, bool); keep[tri, 3] = False
    me.loops.add(int(n.sum())); me.loops.foreach_set("vertex_index", Q[keep].astype(np.int32))
    me.polygons.add(len(Q)); me.polygons.foreach_set("loop_start", st.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(Q), smooth))
    for k, a in (attrs or {}).items():
        me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(a, np.float32))
    me.update(calc_edges=True); me.validate()
    for m in ([mats] if not isinstance(mats, (list, tuple)) else mats): me.materials.append(m)
    return me

def curves(name, P, rad, tint, mat):
    """P: (n, k, 3) fibre; rad: (k,) o (n,k); tint: (n,) 0..1"""
    n, k, _ = P.shape; c = bpy.data.hair_curves.new(PRE + name); c.add_curves([k] * n)
    c.position_data.foreach_set("vector", P.astype(np.float32).ravel())
    c.attributes.new("radius", "FLOAT", "POINT").data.foreach_set("value", np.broadcast_to(rad, (n, k)).astype(np.float32).ravel())
    c.attributes.new("tint", "FLOAT", "POINT").data.foreach_set("value", np.repeat(tint, k).astype(np.float32))
    c.materials.append(mat); return c

def scatter(V, Q, n, rng, keep=None):
    a, b, c, d = (V[Q[:, i]] for i in range(4)); N = np.cross(c - a, d - b); A = np.linalg.norm(N, axis=1)
    w = A.copy()
    if keep is not None: w = w * keep((a + c) / 2, N / np.maximum(A, 1e-12)[:, None])
    f = rng.choice(len(Q), n, p=w / w.sum()); u, v = rng.random((2, n, 1))
    return (a[f]*(1-u) + b[f]*u)*(1-v) + (d[f]*(1-u) + c[f]*u)*v, N[f] / A[f][:, None]

def fuzz(name, V, Q, n, length, stand, mat, seed, r=.0007, dark=.03, keep=None, k=6):
    """peluria corta: quasi sdraiata (stand basso) o dritta (stand alto), con ricciolo"""
    g = np.random.default_rng(seed); p, N = scatter(V, Q, n, g, keep)
    t = g.normal(size=(n, 3)); t -= N * (t * N).sum(1)[:, None]; t /= np.linalg.norm(t, axis=1)[:, None]
    b = np.cross(N, t); L = length * np.minimum(g.gamma(5, .2, (n, 1)), 2.2); st = stand * g.uniform(.2, 1.5, (n, 1)); cu = g.normal(0, .9, (n, 1))
    s = np.linspace(0, 1, k)[None, :, None]; L, st, cu = L[:, None], st[:, None], cu[:, None]*2.1; w = np.where(np.abs(cu) < .05, .05, cu)
    P = p[:, None] - N[:, None]*.0012 + L*(np.sin(w*s)/w*t[:, None] + (1 - np.cos(w*s))/w*b[:, None] + st*(s*(1.7 - s))*N[:, None])   # archi di cerchio
    tint = np.where(g.random(n) < dark, g.uniform(.6, 1, n), g.uniform(0, .3, n))
    return curves(name, P, r * np.linspace(1, .45, k), tint, mat)


def due_peli(name, VQ, strati, m, seed, keep=None):
    """piu' strati di peluria in un solo oggetto: corta, fibre lunghe incrociate, qualche pelo ribelle"""
    P, r, t = [], [], []
    for i, (n, L, st, rad, dark) in enumerate(strati):
        c = fuzz(name + "_tmp", *VQ, n, L, st, m, seed + 31*i, rad, dark, keep); k = 6; a = np.empty(n*k*3, np.float32); c.position_data.foreach_get("vector", a); P.append(a.reshape(n, k, 3))
        b = np.empty(n*k, np.float32); c.attributes["radius"].data.foreach_get("value", b); r.append(b.reshape(n, k)); b = np.empty(n*k, np.float32); c.attributes["tint"].data.foreach_get("value", b); t.append(b.reshape(n, k)[:, 0]); bpy.data.hair_curves.remove(c)
    return curves(name, np.concatenate(P), np.concatenate(r), np.concatenate(t), m)


# ------------------------------------------------------------------ materiali
class M:
    """piccolo costruttore di nodi"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(PRE + name); s.m.use_nodes = True; s.t = s.m.node_tree
        s.p = s.t.nodes["Principled BSDF"]; s.co = s.n("TexCoord").outputs["Object"]
    def n(s, k, **a):
        x = s.t.nodes.new("ShaderNode" + k)
        for q, v in a.items(): setattr(x, q, v)
        return x
    def set(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, tuple) and len(v) == 3 and len(sock.default_value) == 4: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def noise(s, scale, det=3, rough=.5, st=(1, 1, 1), dist=0., off=0.):
        mp = s.n("Mapping"); s.set(mp.inputs["Vector"], s.co); mp.inputs["Scale"].default_value = st; mp.inputs["Location"].default_value = (off, off*1.7, off*.6)
        x = s.n("TexNoise"); s.t.links.new(mp.outputs[0], x.inputs["Vector"])
        for k, v in (("Scale", scale), ("Detail", det), ("Roughness", rough), ("Distortion", dist)): x.inputs[k].default_value = v
        return x.outputs[0]
    def math(s, op, a, b=0., c=0.):
        x = s.n("Math", operation=op)
        for i, v in enumerate((a, b, c)): s.set(x.inputs[i], v)
        return x.outputs[0]
    def step(s, v, a, b, lo=0., hi=1.):
        x = s.n("MapRange", interpolation_type="SMOOTHSTEP"); s.set(x.inputs[0], v)
        for i, q in enumerate((a, b, lo, hi)): s.set(x.inputs[i + 1], q)
        return x.outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=mode); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def fmix(s, f, a, b): return s.math("ADD", s.math("MULTIPLY", s.math("SUBTRACT", 1., f), a), s.math("MULTIPLY", f, b))
    def attr(s, k): x = s.n("Attribute"); x.attribute_name = k; return x.outputs["Fac"]
    def bump(s, *hs):
        """hs: (altezza, distanza)"""
        N = None
        for h, d in hs:
            b = s.n("Bump"); b.inputs["Strength"].default_value = 1; b.inputs["Distance"].default_value = d; s.set(b.inputs["Height"], h)
            if N: s.set(b.inputs["Normal"], N)
            N = b.outputs[0]
        s.set(s.p.inputs["Normal"], N)
    def out(s, **k):
        nm = dict(col="Base Color", rough="Roughness", metal="Metallic", coat="Coat Weight", crough="Coat Roughness", spec="Specular IOR Level",
                  sheen="Sheen Weight", srough="Sheen Roughness", stint="Sheen Tint", ecol="Emission Color", emit="Emission Strength")
        for q, v in k.items(): s.set(s.p.inputs[nm[q]], v)
        return s.m

def _paint():
    m = M("vernice"); e = m.attr("edge"); inn = m.attr("inside")
    # scheggiature: grandi sugli spigoli, puntini sparsi ovunque
    big = m.math("ADD", m.noise(7, 9, .62, (1, 1, .62), .3), m.math("MULTIPLY", e, .13))
    mid = m.math("ADD", m.noise(31, 8, .68, (1, 1, .5), .6, 3), m.math("MULTIPLY", e, .085))
    c1 = m.step(big, .685, .695); c2 = m.step(mid, .632, .642)
    chip = m.math("MULTIPLY", m.math("MAXIMUM", c1, c2), m.math("SUBTRACT", 1., inn))
    halo = m.math("MAXIMUM", m.step(big, .64, .69), m.step(mid, .60, .64))       # vernice assottigliata intorno
    brush = m.noise(42, 7, .68, (1, 1, .22), .9); blot = m.noise(4.5, 4, .6)
    blue = m.mix(m.step(blot, .3, .72), (.004, .050, .41), (.005, .086, .69))
    blue = m.mix(m.math("MULTIPLY", m.step(brush, .55, .75), .35), blue, (.022, .15, .86))
    blue = m.mix(m.math("MULTIPLY", halo, .35), blue, (.03, .12, .50))
    grime = m.step(m.noise(11, 6, .7, off=5), .56, .75); blue = m.mix(m.math("MULTIPLY", grime, .4), blue, (.008, .022, .16))
    grain = m.noise(30, 5, .65, (1.5, 1.5, .08), .6)
    wood = m.mix(grain, (.19, .10, .042), (.56, .37, .19)); wood = m.mix(m.math("MULTIPLY", m.step(mid, .5, .68), .35), wood, (.10, .06, .03))
    col = m.mix(chip, blue, wood); y = m.n("SeparateXYZ"); m.set(y.inputs[0], m.co); col = m.mix(inn, col, m.mix(m.step(y.outputs[1], -.34, -.06), (.006, .034, .24), (.005, .026, .19)))
    ro = m.fmix(chip, m.step(m.noise(14, 5, .6), .3, .7, .22, .42), .78)
    m.bump((m.noise(9, 3, .5, (1, 1, .5)), .010), (brush, .0050), (m.noise(110, 4, .65), .0020), (m.math("SUBTRACT", 1., chip), .0035), (m.math("MULTIPLY", grain, chip), .002))
    return m.out(col=col, rough=ro, spec=.36)

def _felt(name, a, b, fleck):
    m = M(name); f = m.noise(75, 5, .7, (1, 1, 1), 1.6); blot = m.noise(5, 4, .6)
    tr = m.math('MULTIPLY', m.math('ADD', m.noise(48, 3, .6, (.14, 1, 1.5), .6), m.noise(48, 3, .6, (1.5, 1, .14), .6, 7)), .5)      # trama incrociata
    col = m.mix(m.step(m.math('ADD', m.math('MULTIPLY', f, .45), m.math('MULTIPLY', tr, .55)), .36, .62), a, b); col = m.mix(m.math("MULTIPLY", m.step(blot, .5, .75), .45), col, fleck)
    col = m.mix(m.math("MULTIPLY", m.step(m.noise(130, 4, .7, (.5, 1, 1.6), 2, 4), .66, .74), .4), col, tuple(c * .45 for c in fleck))
    if name == "lana_testa":
        z = m.n("SeparateXYZ"); m.set(z.inputs[0], m.co); z = z.outputs[2]; basso = m.math('MAXIMUM', m.step(z, .10, -.01), m.step(z, .40, .47))      # sporco sotto il mento e sotto il coperchio
        sp = m.math('MULTIPLY', m.step(m.math('ADD', m.noise(9, 6, .68, off=3), m.math('MULTIPLY', basso, .10)), .57, .70), .42); col = m.mix(sp, col, tuple(c * .62 for c in fleck))
        inn = m.attr("inside"); col = m.mix(inn, col, m.mix(m.step(m.noise(60, 3), .4, .7), (.006, .004, .004), (.03, .012, .01)))
    m.bump((m.noise(8, 3), .008), (tr, .0045), (f, .0028), (m.noise(220, 3, .7, dist=1), .0012))
    return m.out(col=col, rough=.95, spec=.12, sheen=.25, srough=.5)

def _fibre(name, a, b, ro=.8):
    m = M(name); return m.out(col=m.mix(m.attr("tint"), a, b), rough=ro, spec=.2)

def _enamel():
    m = M("smalto"); e = m.attr("edge"); u = m.attr("under")
    n = m.math("ADD", m.noise(19, 9, .66, (1, 1, 1), .5), m.math("MULTIPLY", e, .088))
    pit = m.math("ADD", m.noise(60, 5, .62, off=2), m.math("MULTIPLY", e, .06))
    chip = m.math("MAXIMUM", m.step(n, .705, .715), m.step(pit, .715, .725)); halo = m.math("MAXIMUM", m.step(n, .655, .71), m.step(pit, .68, .72))
    w = m.mix(m.step(m.noise(3.5, 5, .6), .35, .7), (.70, .665, .57), (.56, .52, .42))
    w = m.mix(m.math("MULTIPLY", m.step(m.noise(17, 7, .7, off=7), .56, .74), .30), w, (.40, .32, .21))
    w = m.mix(m.math("MULTIPLY", halo, .55), w, (.42, .27, .13)); w = m.mix(m.math("MULTIPLY", u, .88), w, (.17, .13, .095))
    rust = m.mix(m.noise(70, 5, .7), (.035, .018, .012), (.20, .085, .035))
    m.bump((m.noise(5, 3, .5), .012), (m.noise(26, 3, .5), .0022), (m.math("SUBTRACT", 1., chip), .004), (m.math("MULTIPLY", m.noise(160, 3), chip), .002))
    return m.out(col=m.mix(chip, w, rust), rough=m.fmix(chip, m.step(m.noise(12, 5, .6), .35, .7, .14, .34), .8), coat=m.fmix(chip, .5, 0.), crough=.08)

def _zinc():
    m = M("zinco"); n = m.noise(32, 6, .65, off=1); s = m.noise(90, 4, .6, (1, .2, .25), .5)
    col = m.mix(m.step(n, .35, .7), (.50, .50, .495), (.64, .64, .625)); col = m.mix(m.math("MULTIPLY", m.step(m.noise(26, 7, .75, off=6), .60, .74), .45), col, (.17, .155, .14))
    m.bump((m.noise(20, 3), .006), (s, .0013), (n, .002)); return m.out(col=col, metal=.92, rough=m.step(s, .3, .7, .32, .44))

def _rubber():
    m = M("molla"); n = m.noise(55, 5, .65); d = m.step(n, .52, .72)
    m.bump((m.noise(180, 3), .0008)); return m.out(col=m.mix(d, (.010, .010, .011), (.050, .044, .040)), rough=m.step(n, .3, .7, .26, .5), spec=.55)

def _leather(name, sole):
    m = M(name); e = m.attr("edge"); n = m.math("ADD", m.noise(16, 9, .7, dist=.5), m.math("MULTIPLY", e, .10)); f = m.math("ADD", m.noise(60, 6, .65, (1, 1, .7), 1, 4), m.math("MULTIPLY", e, .05))
    sc = m.math("MAXIMUM", m.math("MULTIPLY", m.step(n, .53 if not sole else .52, .74), .5 if not sole else .4), m.step(f, .625, .665, 0., .85)); base = m.mix(m.step(m.noise(6, 4), .3, .7), (.007, .0065, .007), (.024, .021, .020))
    if sole: base = m.mix(.25, base, (.03, .024, .019))
    col = m.mix(sc, base, (.21, .165, .125)); w = m.n("TexVoronoi", feature="DISTANCE_TO_EDGE"); m.set(w.inputs["Vector"], m.co); w.inputs["Scale"].default_value = 95
    m.bump((m.noise(13, 4, .6), .010), (m.step(w.outputs[0], 0, .25), .0003), (m.noise(48, 5, .65), .0022), (m.math("SUBTRACT", 1., sc), .0015))
    return m.out(col=col, rough=m.fmix(sc, m.step(m.noise(20, 4), .3, .7, .30, .46), .75) if not sole else .75, spec=.5)

def _eye():
    """bottone nero: la finestra e il pavimento azzurro si vedono solo nel riflesso, con qualunque luce"""
    m = M("occhio"); x = m.n("SeparateXYZ"); m.set(x.inputs[0], m.n("TexCoord").outputs["Reflection"]); X, Y, Z = x.outputs
    lk = m.n("Value"); lk.name = "LOOKX"; lk.outputs[0].default_value = 0
    a = m.math("DIVIDE", X, m.math("MAXIMUM", m.math("MULTIPLY", Y, -1.), .02)); b = m.math("DIVIDE", Z, m.math("MAXIMUM", m.math("MULTIPLY", Y, -1.), .02))
    def box(v, c, w): return m.math("SUBTRACT", 1., m.step(m.math("ABSOLUTE", m.math("SUBTRACT", v, c)), w - .03, w + .03))
    a = m.math("SUBTRACT", m.math("SUBTRACT", a, lk.outputs[0]), -1.05); b = m.math("SUBTRACT", b, 1.25); A = m.math("ADD", a, m.math("MULTIPLY", b, .28)); B = m.math("SUBTRACT", b, m.math("MULTIPLY", a, .28))
    win = m.math("MULTIPLY", box(A, 0., .60), box(B, 0., .84)); win = m.math("MULTIPLY", win, m.step(B, -.9, .7, .55, 1.))      # softbox inclinato
    front = m.step(Y, -.05, -.25); win = m.math("MULTIPLY", win, front)
    flo = m.math("MULTIPLY", m.step(Z, -.08, -.14), m.step(Z, -1., -.1)); flo = m.math("MULTIPLY", flo, .045)
    wn = m.n("Mix", data_type="RGBA"); m.set(wn.inputs[0], win); m.set(wn.inputs[6], (.02, .10, 1.)); m.set(wn.inputs[7], (1., .96, .9))
    m.bump((m.noise(35, 2), .0004))
    return m.out(col=(.004, .004, .005), rough=.05, coat=.6, crough=.02, ecol=wn.outputs[2], emit=m.math("ADD", m.math("MULTIPLY", win, 1.1), flo))

def _simple(name, col, ro, **k):
    m = M(name); n = m.noise(120, 4, .6); m.bump((n, .0015)); return m.out(col=m.mix(m.step(n, .3, .7), tuple(c*.6 for c in col), col), rough=ro, **k)

MATS = {
    "vernice": _paint, "smalto": _enamel, "zinco": _zinc, "molla": _rubber, "occhio": _eye,
    "lana_testa": lambda: _felt("lana_testa", (.62, .495, .385), (.81, .68, .55), (.52, .395, .295)),
    "feltro": lambda: _felt("feltro", (.60, .535, .455), (.80, .735, .645), (.52, .43, .345)),
    "cuoio": lambda: _leather("cuoio", False), "suola": lambda: _leather("suola", True),
    "pelo_testa": lambda: _fibre("pelo_testa", (.83, .715, .60), (.40, .29, .205)),
    "pelo_guanto": lambda: _fibre("pelo_guanto", (.84, .775, .685), (.34, .27, .205)),
    "capelli": lambda: _hair(), "filo": lambda: _simple("filo", (.013, .012, .013), .7, sheen=.15),
    "toppa": lambda: _simple("toppa", (.05, .035, .028), .8),
}
def _hair():
    m = M("capelli"); r = m.n("ValToRGB"); m.set(r.inputs[0], m.attr("tint")); c = r.color_ramp
    c.elements[0].color = (.058, .026, .018, 1); c.elements[1].color = (.62, .30, .085, 1); e = c.elements.new(.5); e.color = (.175, .085, .052, 1)
    return m.out(col=r.outputs[0], rough=.55, spec=.3)
def mat(k):
    return bpy.data.materials.get(PRE + k) or MATS[k]()


# ------------------------------------------------------------------ pezzi
def cached(name, fn):
    return bpy.data.meshes.get(PRE + name) or fn()
def cachedc(name, fn):
    return bpy.data.hair_curves.get(PRE + name) or fn()

# --- testa (origine = collo; il centro della testa e' HC)
HC = np.array([0.0, 0.0, 0.262]); HR = (.398, .335, .283)
def head_sdf(p, mouth=False):
    q = (p - HC).copy(); z = q[..., 2]
    q[..., 0] *= 1 + .10 * np.clip(z / .28, -1, 1) ** 2 * (z > 0); q[..., 1] *= 1 + .06 * (z / .28)
    q[..., 0] += .012 * np.sin(z * 9 + .5)
    nq = 2.75; k = (np.abs(q / np.array(HR)) ** nq).sum(-1) ** (1 / nq)
    g = np.linalg.norm(np.abs(q / np.array(HR)) ** (nq - 1) / np.array(HR), axis=-1) / np.maximum(k, 1e-3) ** (nq - 1)
    d = (k - 1) / np.maximum(g, .3) + .006 * wob(p, 9, 3) + .0022 * wob(p, 28, 4)
    if mouth: d = smax(d, -mouth_sdf(p), .012)
    return d
MOUTH = (.012, .175)
def mouth_sdf(p):
    x = p[..., 0] - MOUTH[0]; z = p[..., 2] - MOUTH[1]
    d = np.maximum(np.sqrt((x / .080) ** 2 + ((z - .022) / .078) ** 2) * .078 - .078, z - .022 - .012 * (x / .08) ** 2)
    return np.maximum(d, p[..., 1] + .235)
def face_y(x, z, lift=0.):
    """y della superficie della faccia nel punto (x,z) della testa"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); a = np.full(x.shape, -.42); b = np.full(x.shape, 0.)
    for _ in range(22):
        m = (a + b) / 2; o = head_sdf(np.stack([x, m, z], -1)) > lift; a = np.where(o, m, a); b = np.where(o, b, m)
    return a
def face_n(x, z):
    e = .02; y = face_y([x-e, x+e, x, x], [z, z, z-e, z+e]); n = np.array([(y[1]-y[0])/(2*e), -1, (y[3]-y[2])/(2*e)]); return n / np.linalg.norm(n)

def make_head(mouth):
    nm = "testa_o" if mouth else "testa"
    def f():
        V, Q, c = nets(lambda p: head_sdf(p, mouth), (-.45, -.39, -.05), (.45, .39, .60), .0065)
        inn = (np.clip(-mouth_sdf(V) / .004 + .9, 0, 1) if mouth else np.zeros(len(V)))
        return mesh(nm, V, Q, mat("lana_testa"), {"inside": inn})
    me = cached(nm, f)
    def fz():
        V, Q = arrays(me); eyes = eye_xz()
        def keep(p, n):
            k = np.ones(len(p))
            for x, z in eyes: k *= (np.hypot(p[:, 0]-x, p[:, 2]-z) > .07) | (p[:, 1] > 0)
            if mouth: k *= mouth_sdf(p) > .002
            return k * np.where(p[:, 2] > .50, .3, 1)
        return due_peli(nm + "_pelo", (V, Q), [(56000, .0118, .13, .00038, .02), (7000, .0150, .11, .00040, .06), (800, .0125, .45, .00030, .02)], mat("pelo_testa"), 5, keep)
    return me, cachedc(nm + "_pelo", fz)

def arrays(me):
    V = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get("co", V)
    n = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", n)
    s = np.empty(len(n), np.int32); me.polygons.foreach_get("loop_start", s)
    l = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", l)
    return V.reshape(-1, 3).astype(float), l[np.stack([s, s+1, s+2, s + np.where(n > 3, 3, 2)], 1)]

def eye_xz(look=(0, 0)):
    return [(-.219 + .016*look[0], .258 + .012*look[1]), (.231 + .016*look[0], .252 + .012*look[1])]

def basis(x, z):
    """matrice con -Y lungo la normale della faccia nel punto (x,z)"""
    n = Vector(face_n(x, z)); y = -n; X = Vector((1, 0, 0)); X = (X - y*X.dot(y)).normalized(); Z = X.cross(y)
    return Matrix.Translation((x, float(face_y(x, z)), z)) @ Matrix((X, y, Z)).transposed().to_4x4()

def make_button():
    def f():
        R = .0685; pr = [(0.0005, .046)] + [(R*.93*math.sin(a), .010 + .036*math.cos(a)) for a in np.linspace(.08, 1.5, 22)] + [(R*.955, .0068), (R*.985, .0055), (R, .001), (R, -.006), (R*.9, -.02)]
        V, Q = rev(pr, 96); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); return mesh("bottone", V, Q, mat("occhio"))
    return cached("bottone", f)

def cord(C, r, stitches, seed, dip=.006):
    """filo ritorto cucito: due capi attorcigliati, che a ogni punto rientrano nel tessuto"""
    g = np.random.default_rng(seed); L = []
    C, ln = resample(np.asarray(C, float), stitches*16 + 1)
    for i in range(stitches):
        c = C[i*16:i*16+17].copy(); s = np.linspace(0, 1, 17); c[:, 1] += dip * (np.abs(2*s - 1) ** 5) + g.normal(0, .0008); c[:, 2] += g.normal(0, .0009); c[:, 0] += g.normal(0, .0009)
        c, l = resample(c, 40); T, U, W = frames(c); a = l / (r * 5.5) * 6.28 * np.linspace(0, 1, 40) + g.uniform(0, 6)
        for h in (0, math.pi): L.append(tube(c + r*.48*(np.cos(a + h)[:, None]*U + np.sin(a + h)[:, None]*W), r*.62, 7))
    return join(L)

def face_line(x, z, lift=.004):
    x = np.asarray(x, float); z = np.asarray(z, float); return np.stack([x, face_y(x, z) - lift, z], 1)

# --- coperchio
LR = .592
def lid_warp(V):
    a = np.arctan2(V[:, 1], V[:, 0]); r = np.hypot(V[:, 0], V[:, 1]) / LR; V = V.copy()
    V[:, 2] += r**2 * (.006*np.sin(2*a + .6) + .0035*np.sin(5*a + 1)) ; V[:, :2] *= (1 + .005*np.sin(3*a + 2))[:, None]; return V
def make_lid():
    def f():
        top = smooth_prof([(.001, .196), (.10, .193), (.20, .178), (.30, .150), (.38, .113), (.435, .074), (.462, .043), (.485, .031), (.53, .024), (.565, .018), (.584, .010), (.592, -.004)], 9)
        lip = smooth_prof([(.592, -.004), (.594, -.026), (.586, -.040), (.572, -.042), (.561, -.034), (.553, -.014), (.52, .001), (.478, .011), (.452, .024), (.424, .058), (.37, .097), (.29, .134), (.19, .162), (.09, .176), (.001, .179)], 7)
        pr = np.vstack([top, lip[1:]]); V, Q = rev(pr, 288); r, z = pr.T
        e = np.where(np.arange(len(pr)) < len(top) + 24, np.clip((r - .556) / .03, 0, 1), 0) + .30*np.exp(-((r - .455)/.018)**2)*(np.arange(len(pr)) < len(top)) + 1.0*np.exp(-((z + .034)/.007)**2)*(r > .57)
        un = (np.arange(len(pr)) > len(top) + 22).astype(float)
        V = lid_warp(V); return mesh("coperchio", V, Q, mat("smalto"), {"edge": np.repeat(e, 288), "under": np.repeat(un, 288)})
    return cached("coperchio", f)
def make_knob():
    def f():
        pr = smooth_prof([(.082, -.012), (.076, .004), (.061, .018), (.055, .032), (.060, .046), (.085, .056), (.109, .066), (.118, .081), (.112, .097), (.090, .109), (.055, .115), (.001, .117)], 7)[::-1]
        V, Q = rev(pr, 128); V += .0025*np.stack([wob(V, 14, i) for i in (1, 2, 3)], 1)
        r, z = np.repeat(pr, 128, 0).T; return mesh("pomello", V, Q, mat("smalto"), {"edge": .55*np.exp(-((r - .115)/.012)**2) + .5*np.exp(-((z)/.012)**2), "under": np.zeros(len(V))})
    return cached("pomello", f)

# --- corpo (origine = anca)
BH = .408; PORT = (.018, .842 - HIP_Z)
def body_w(u):  # semi-larghezza e semi-profondita' lungo l'altezza (u 0..1)
    return np.interp(u, [0, .12, .3, .5, .75, 1], [.372, .396, .404, .396, .362, .322])
def body_sdf(p, hole=True):
    q = p.copy(); z = q[..., 2] - (BH - .015); u = np.clip(z / (2*BH) + .5, 0, 1); w = body_w(u) / .407
    q = np.stack([q[..., 0] / w + .006*np.sin(z*5), q[..., 1] / (w*.55 + .45), z + .010*q[..., 0]], -1)
    c = np.abs(q[..., :2]) - (np.array([.407, .315]) - .165); d2 = np.linalg.norm(np.maximum(c, 0), axis=-1) + np.minimum(c.max(-1), 0) - .165   # spigoli verticali larghi
    r = .115 + .02*np.clip(u*2 - 1, 0, 1); a, b = d2 + r, np.abs(z) - BH + r
    d = np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r
    d += -.016*np.exp(-((q[..., 0]/.33)**2 + (z/.36)**2)*1.2) + .0045*wob(p, 11, 8) + .0016*wob(p, 34, 9)
    if hole: d = smax(d, -port_sdf(p), .004)
    return d
def port_sdf(p): return np.maximum(np.hypot(p[..., 0] - PORT[0], p[..., 2] - PORT[1]) - .205, p[..., 1] - .16)
def make_body():
    def f():
        V, Q, c = nets(body_sdf, (-.46, -.40, -.07), (.46, .40, .85), .0068)
        inn = np.clip(-port_sdf(V) / .004 + .95, 0, 1)*(np.hypot(V[:, 0]-PORT[0], V[:, 2]-PORT[1]) < .210)
        return mesh("corpo", V, Q, mat("vernice"), {"edge": np.clip((c - 5) / 10, 0, 1)*(1 - inn), "inside": inn})
    return cached("corpo", f)
def body_y(x, z):
    a, b = -.45, 0.
    for _ in range(22):
        m = (a + b)/2
        if body_sdf(np.array([x, m, z]), False) > 0: a = m
        else: b = m
    return a
def body_x(s, y, z):
    a, b = .5, 0.
    for _ in range(22):
        m = (a + b)/2
        if body_sdf(np.array([s*m, y, z]), False) > 0: a = m
        else: b = m
    return s*a
def make_ring():
    def f():
        pr = smooth_prof([(.202, -.05), (.202, .008), (.206, .017), (.212, .019), (.232, .0195), (.252, .018), (.259, .014), (.262, .006), (.262, -.02)], 5)
        V, Q = rev(pr, 160); V[:, 2] += .0022*wob(V*np.array([1, 1, 0]), 10, 2); V[:, :2] += .0016*np.stack([wob(V, 13, 3), wob(V, 13, 4)], 1); L = [(V, Q)]
        g = np.random.default_rng(3)
        for i in range(8):
            a = math.pi/2 + i*math.pi/4 + g.normal(0, .025); R = .0125*g.uniform(.92, 1.08)
            v, q = rev([(R*math.sin(t), R*.78*math.cos(t)) for t in np.linspace(.02, 1.45, 10)] + [(R*1.25, .0005), (R*1.3, -.004)], 24)
            L.append((v + np.array([.232*math.cos(a), .232*math.sin(a), .0190]), q))
        V, Q = join(L); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1); return mesh("oblo", V, Q, mat("zinco"))
    return cached("oblo", f)
SHO = {-1: (-.36, 0.0, 1.085 - HIP_Z), 1: (.36, 0.0, 1.095 - HIP_Z)}
def make_patch():
    def f():
        pr = smooth_prof([(.001, .003), (.040, .004), (.047, .010), (.060, .011), (.066, .006), (.067, -.02)], 5); V, Q = rev(pr, 64)
        V = np.stack([V[:, 2], V[:, 0]*.86, V[:, 1]*1.25], 1); V += .002*np.stack([wob(V, 30, i) for i in (1, 2, 3)], 1); return mesh("spalla", V, Q, mat("toppa"))
    return cached("spalla", f)

# --- guanti (forma per x<0: pollice a +X; l'altro e' specchiato)
def glove_open(p):
    z = p[..., 2]
    d = ell(p, (-.004, 0, .222), (.109, .070, .125)); d = smin(d, ell(p, (.004, .004, .085), (.092, .068, .125)), .05)
    d = smax(d, -(z - .004), .016); th = smin(cap(p, (.045, -.006, .095), (.158, -.020, .205), .047, .043), 9, .01)
    d = smin(d, th, .012); d += .0055*np.exp(-((z - .046)/.007)**2)
    d -= .010*np.exp(-((p[..., 0]-.02)/.06)**2 - ((z - .13)/.05)**2)*(p[..., 1] < 0)      # cuscinetto del palmo
    d = smax(d, -np.maximum(np.hypot(p[..., 0]-.004, p[..., 1]-.003) - .046, z - .03), .006)
    return d + .0045*wob(p, 26, 12) + .0018*wob(p, 70, 13)
def slab(p, pts, w, r):
    """lastra morbida (dita di una muffola): linea spezzata nel piano YZ, larga 2w lungo X, spessa 2r"""
    q = p[..., 1:]; P = np.array(pts, float); d = np.full(q.shape[:-1], 9.)
    for a, b in zip(P, P[1:]): h = np.clip(((q - a) @ (b - a))/((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(q - a - h[..., None]*(b - a), axis=-1))
    e = np.maximum(np.abs(p[..., 0]) - (w - r), 0); return np.hypot(e, d) - r
def cuff(p, d):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = smax(d, -(z + .165), .016); d += .0055*np.exp(-((z + .128)/.007)**2)
    return smax(d, -np.maximum(np.hypot(x - .004, y - .042) - .046, z + .14), .006)
def glove_grip(p):
    t = np.radians(np.linspace(-20, 212, 15)); d = slab(p, np.stack([.088*np.cos(t), .088*np.sin(t)], 1), .108, .043)      # dal dorso, sopra il manico, giu' davanti
    d = smin(d, ell(p, (0, .066, -.070), (.094, .058, .110)), .05); d = cuff(p, d)
    th = smin(cap(p, (.050, .050, -.095), (.066, -.030, -.108), .040, .040), cap(p, (.066, -.030, -.108), (.002, -.140, -.052), .040, .037), .012)
    d = smax(d, -(th - .010), .010); d = np.minimum(d, th); return d + .0026*wob(p, 22, 14) + .0014*wob(p, 70, 15)
def glove_pinch(p):
    d = slab(p, [(.085, -.075), (.050, -.066), (-.140, -.066)], .104, .044); d = smin(d, ell(p, (0, .074, -.070), (.092, .056, .105)), .04); d = cuff(p, d)
    th = smin(cap(p, (.030, .080, -.050), (.022, .062, .040), .041, .040), cap(p, (.022, .062, .040), (.004, -.090, .062), .040, .035), .03)
    d = smin(d, th, .012); return d + .0026*wob(p, 22, 14) + .0014*wob(p, 70, 15)
def make_glove(shape, s):
    nm = f"guanto_{shape}_{'l' if s < 0 else 'r'}"
    def f():
        if shape == "open": V, Q, _ = nets(glove_open, (-.14, -.10, -.02), (.23, .10, .37), .0048)
        else: V, Q, _ = nets(glove_grip if shape == "grip" else glove_pinch, (-.14, -.21, -.19), (.15, .16, .16), .0048)
        if s > 0: V = V*np.array([-1, 1, 1]); Q = Q[:, ::-1]; Q = np.where((Q[:, :1] == Q[:, 1:2]), np.roll(Q, -1, 1), Q)
        return mesh(nm, V, Q, mat("feltro"))
    me = cached(nm, f)
    def fz(): return due_peli(nm + "_pelo", arrays(me), [(50000, .0118, .26, .00036, .02), (2200, .020, .50, .00030, .05)] if shape == "open" else [(52000, .0110, .27, .00036, .02), (1500, .019, .5, .00030, .05)], mat("pelo_guanto"), 21 + (s > 0) + 5*(shape != "open"))
    return me, cachedc(nm + "_pelo", fz)

# --- stivali (punta a -Y)
def foot2(x, y): return smin(np.hypot(x, y + .098) - .121, np.hypot(x, y - .056) - .106, .12)      # impronta
def boot_sdf(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    d = ell(p, (0, -.098, .104), (.126, .134, .108)); d = smin(d, ell(p, (0, .055, .085), (.104, .110, .095)), .05)
    r = .103 + .014*np.clip((z - .22)/.12, 0, 1) - .006*np.sin((z-.1)*40)*np.exp(-((z - .2)/.05)**2)
    sh = np.maximum(np.hypot(x, y - .045) - r, np.maximum(z - .348, .06 - z)); d = smin(d, sh, .055)
    d = smin(d, np.hypot(np.hypot(x, y - .045) - .110, z - .338) - .0125, .010)
    d -= .005*np.exp(-((y + .02)/.02)**2)*np.exp(-((z - .17)/.05)**2); d += .0035*np.exp(-((y + .045 + .5*(z-.17))/.018)**2)*np.clip((z - .11)/.04, 0, 1)*np.clip(1 - np.abs(x)/.09, 0, 1)
    d = smin(d, smax(foot2(x, y) + .003, z - .052, .012), .022)      # tomaia che scende dritta sulla suola
    d = smax(d, .022 - z, .006); d = smax(d, -np.maximum(np.hypot(x, y - .045) - .087, .24 - z), .012)
    return d + .0042*wob(p, 16, 30) + .002*wob(p, 45, 31)
def sole_sdf(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    e = foot2(x, y) - .004
    d = smax(e, np.maximum(z - .031, .001 - z), .009); d = np.maximum(d, -np.maximum(np.maximum(z - .009, np.abs(y - .0) - .045), -.05 + 0*x))
    return d + .0022*wob(p, 40, 32)*np.clip(z/.015, 0, 1)
def make_boot():
    def f():
        V, Q, c = nets(boot_sdf, (-.16, -.26, .0), (.16, .20, .385), .0050); return mesh("stivale", V, Q, mat("cuoio"), {"edge": np.clip((c - 14)/45, 0, 1)})
    def g():
        V, Q, c = nets(sole_sdf, (-.16, -.26, -.02), (.16, .20, .06), .0045); V[:, 2] = np.maximum(V[:, 2], 0); return mesh("suola", V, Q, mat("suola"), {"edge": np.clip((c - 20)/60, 0, 1)})
    return cached("stivale", f), cached("suola", g)

# --- molle
def bez(P0, T0, P3, T3, k0, k3, n=160):
    P1 = P0 + T0*k0; P2 = P3 + T3*k3; t = np.linspace(0, 1, n)[:, None]
    return (1-t)**3*P0 + 3*(1-t)**2*t*P1 + 3*(1-t)*t*t*P2 + t**3*P3
def spring(name, C, R, wire, pitch, stretch, giri=None):
    """giri: numero di spire fisso (serve in animazione, se no le spire saltano da una posa all'altra)"""
    C, L = resample(C, 200); turns = giri or max(4, round(L / min(max(L/24, pitch), stretch))); n = turns*22
    C, _ = resample(C, n); T, U, W = frames(C); a = np.linspace(0, turns*2*math.pi, n)
    rr = R*(1 + .035*np.sin(a*.37 + 1)); H = C + rr[:, None]*(np.cos(a)[:, None]*U + np.sin(a)[:, None]*W)
    V, Q = tube(H, wire*(1 + .05*np.sin(a*.21)), 9); co = resample(C, 40)[0]; return mesh(name, *join([(V, Q), tube(co, R*.93, 14)]), mat("molla"))

def avoid(C, bm, rad):
    """spinge la curva del braccio fuori dal busto (le molle non attraversano il legno)"""
    M_ = np.array(bm); Rm, t = M_[:3, :3], M_[:3, 3]; P = (C - t) @ Rm; w = np.clip(np.linspace(0, 1, len(P))*9 - .6, 0, 1); w[-1] = 0; e = .004
    for it in range(60):
        d = body_sdf(P, False) - rad; m = (d < 0) & (w > 0)
        if not m.any(): break
        g = np.stack([body_sdf(P[m] + e*np.eye(3)[i], False) - body_sdf(P[m] - e*np.eye(3)[i], False) for i in range(3)], 1); g[:, 1] -= .9*np.linalg.norm(g, axis=1); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
        P[m] += g*np.minimum(-d[m] + .004, .05)[:, None]*w[m][:, None]
        for _ in range(6): P[1:-1] = P[1:-1]*(1 - .5*w[1:-1, None]) + (P[:-2] + P[2:])*.25*w[1:-1, None]
    return P @ Rm.T + t

# --- capelli di lana
def make_wool():
    def f():
        g = np.random.default_rng(12); crown = np.array([-.02, .03, HC[2] + HR[2]]); P, tint = [], []; V, Q = arrays(bpy.data.meshes[PRE + "testa"]) if bpy.data.meshes.get(PRE + "testa") else nets(head_sdf, (-.45, -.39, -.05), (.45, .39, .60), .012)[:2]
        def top(p, n):   # attaccatura: alta sulla fronte, piu' bassa ai lati e dietro
            line = HC[2] + np.where(p[:, 1] < 0, .200 - .13*np.clip(np.abs(p[:, 0])/.37, 0, 1)**4, .06)
            return (p[:, 2] > line).astype(float)
        N = 170; root, nor = scatter(V, Q, N, g, top); K = 18
        for i in range(N):
            p = root[i].copy(); out = p - crown; out[2] = 0; out /= np.linalg.norm(out) + 1e-6
            # ciocche pettinate di lato, lunghe e ondulate; una su sei si alza dritta e poi si piega
            wild = g.random() < .30 and p[2] > HC[2] + .2; front = p[1] < -.12; ln = g.uniform(.19, .30) if wild else g.uniform(.09, .15) if abs(p[0]) > .27 else g.uniform(.14, .21) if front else g.uniform(.16, .27)
            cb = np.array([out[0]*1.5 + g.normal(0, .55), out[1]*.65 + g.normal(0, .25), -.05]); d = nor[i]*(1.6 if wild else .42) + cb*(.45 if wild else 1.); d /= np.linalg.norm(d)
            G = [p.copy()]; ax = g.normal(0, 1, 3); ph = g.uniform(0, 6); fq = g.uniform(8, 13); stand = g.uniform(.010, .045)
            for j in range(K - 1):
                s = j/(K - 1); h = head_sdf(p[None])[0]; e = 1e-3; gr = np.array([head_sdf((p + e*np.eye(3)[q])[None])[0] - h for q in range(3)]); gr /= np.linalg.norm(gr) + 1e-9
                sd = np.cross(d, gr); d = d + sd*.34*math.sin(ph + s*fq) + np.array([0, 0, -.07 if wild else -.10]) + gr*(.30*max(s - .62, 0)/.38 + .10*math.sin(ph*2 + s*9))
                if h > stand + .03 and not wild and s < .7: d = d - gr*.22
                if p[1] < -.14 and p[2] < HC[2] + .15 and abs(p[0]) < .31: d[2] = max(d[2], .05)      # non copre gli occhi
                if p[2] < HC[2] + .07: d[2] = max(d[2], -.15); d[0] += .25*np.sign(p[0])      # le punte finiscono all'altezza degli occhi
                d /= np.linalg.norm(d); p = p + d*ln/(K - 1); h = head_sdf(p[None])[0]
                if h < stand: p = p + gr*(stand - h)*.6; d = d - gr*min(0, d @ gr)
                G.append(p.copy())
            C = np.array(G); T, U, W = frames(C); n = int(g.uniform(120, 190)); s = np.linspace(0, 1, K); R = g.uniform(.011, .019)
            a = g.uniform(0, 6.28, (n, 1)) + s[None]*g.uniform(5, 11); rr = R*np.sqrt(g.random((n, 1)))*(.85 + .45*np.sin(s*2.6) - .98*s**1.5)[None]
            q = C[None] + rr[..., None]*(np.cos(a)[..., None]*U[None] + np.sin(a)[..., None]*W[None])
            fr = np.cumsum(g.normal(0, .0021, (n, K, 3)), 1); stray = (g.random((n, 1, 1)) < .06)*g.normal(0, .0045, (n, K, 3)).cumsum(1)
            P.append(q + fr + stray); base = g.choice([.12, .25, .42, .85], p=[.24, .34, .24, .18]); tint.append(np.clip(base + g.normal(0, .10, n), 0, 1))
        # strato basso che copre la cute
        n = 9000; p, no = scatter(V, Q, n, g, top); o = p - crown; o[:, 2] = -.1; o -= no*(o*no).sum(1)[:, None]; o /= np.linalg.norm(o, axis=1)[:, None] + 1e-6; o += g.normal(0, .5, (n, 3)); s = np.linspace(0, 1, K)[None, :, None]
        P.append(p[:, None] + .06*s*o[:, None] + no[:, None]*(.002 + .05*s*(1.1 - s))); tint.append(np.clip(g.normal(.2, .12, n), 0, 1))
        P = np.concatenate(P); return curves("capelli", P, .00095*np.linspace(1, .5, K), np.concatenate(tint), mat("capelli"))
    return cachedc("capelli", f)


# ------------------------------------------------------------------ montaggio
def build(pose=None):
    """Consiglio per il render: view_transform 'Standard' (AgX porta il blu del marchio verso il celeste)."""
    ps = dict(REF_POSE); ps.update(pose or {}); sc = bpy.context.scene; R = {}
    col = bpy.data.collections.new(PRE + "robot"); sc.collection.children.link(col); R["collection"] = col
    def add(k, data, parent=None, mtx=None):
        o = bpy.data.objects.new(PRE + k, data); col.objects.link(o)
        if parent: o.parent = parent
        if mtx is not None: o.matrix_basis = mtx
        R[k] = o; return o
    T = Matrix.Translation; rot = lambda e: Euler([math.radians(a) for a in e]).to_matrix().to_4x4()
    root_m = T(ps["loc"]) @ rot((0, 0, ps["rot_z"])) @ Matrix.Scale(ps["scale"], 4); root = add("root", None, None, root_m)
    # corpo
    ln = tuple(ps["lean"]) if isinstance(ps["lean"], (tuple, list)) else (ps["lean"], 0)
    bm = T((0, 0, HIP_Z)) @ T(ps["hip"]) @ rot((-ln[0], ln[1], 0)); body = add("body", make_body(), root, bm)
    n = body_y(PORT[0], PORT[1] + .235), body_y(PORT[0], PORT[1] - .235); tl = math.atan2(n[0] - n[1], .47)
    add("porthole", make_ring(), body, T((PORT[0], sum(n)/2 - .002, PORT[1])) @ Matrix.Rotation(-tl, 4, "X") @ Matrix.Diagonal((.965, 1, .965, 1)))
    # testa
    h = ps["head"]; hj = add("neck", None, body, T((.034, 0, NECK_Z - HIP_Z)) @ rot((-h[0], 0, h[1])) @ rot((0, h[2], 0)))
    neck = tube(np.array([[.0, 0, NECK_Z - HIP_Z - .06], [.01, 0, NECK_Z - HIP_Z - .02], [.02, 0, NECK_Z - HIP_Z + .05]]), .10, 24)
    add("collo", mesh("collo", *neck, mat("toppa")), body)
    op = ps["mouth"] == "open"; hm, hf = make_head(op); add("head", hm, hj); add("head_fuzz", hf, hj)
    lk = ps["look"]; E = eye_xz(lk)
    for k, (x, z), s in (("eye_l", E[0], -1), ("eye_r", E[1], 1)):
        b = basis(x, z)
        if ps["eyes"] == "open": add(k, make_button(), hj, b @ Matrix.Rotation(.05*s, 4, "Y"))
        else:      # occhio chiuso: palpebra di feltro bombata con la piega cucita
            pr = [(.072*math.sin(a), .024*math.cos(a) - .004) for a in np.linspace(.01, 1.72, 26)]; V, Q = rev(pr, 72); V = np.stack([V[:, 0], -V[:, 2], V[:, 1]*.92], 1); V += .0016*np.stack([wob(V, 45, i + 3) for i in range(3)], 1)
            lidm = add(k, mesh(k + "_palpebra", V, Q, mat("lana_testa"), {"inside": np.zeros(len(V))}), hj, b); add(k + "_pelo", fuzz(k + "_pelo", V, Q, 1800, .0125, .12, mat("pelo_testa"), 8, .00055, .04), hj, b)
            t = np.linspace(-1, 1, 41)
            if ps["eyes"] == "squint": u = .062*(1 - 2*np.abs(t)**1.15)*(-s); w = .050*t - .004     # > <
            else: u = .066*t; w = .030*(1 - t*t)*1.5 - .024
            y = -.024*np.sqrt(np.clip(1 - (u/.074)**2 - (w/.070)**2, .02, 1)) - .001; c = np.stack([u, y, w], 1); add(k + "_filo", mesh(k + "_filo", *cord(c, .0088, 2 if ps["eyes"] == "squint" else 3, 4), mat("filo")), hj, b)
    if ps["mouth"] == "smile": t = np.linspace(-1, 1, 60); C = face_line(.004 + .094*t, .174 + .047*np.abs(t)**2.3 + .003*t); add("mouth", mesh("bocca", *cord(C, .0062, 7, 2), mat("filo")), hj)
    elif ps["mouth"] == "effort": t = np.linspace(-1, 1, 90); C = face_line(.004 + .086*t, np.interp(t, [-1, 1], [.168, .176]) + .0105*np.sin(t*6.6 + .5)*(1 - .3*t*t) - .016*t*t); add("mouth", mesh("bocca", *cord(C, .0072, 7, 2, .004), mat("filo")), hj)
    else:
        a = np.linspace(0, 2*math.pi, 260); xx = MOUTH[0] + .080*np.cos(a); zz = np.where(np.sin(a) > 0, MOUTH[1] + .022 + .012*np.cos(a)**2, MOUTH[1] + .022 + .078*np.sin(a)); add("mouth", mesh("bocca", *cord(face_line(xx, zz, .001), .0045, 12, 2, .002), mat("filo")), hj)
    # coperchio
    if ps["lid"] is not None:
        dx, dz, tilt = ps["lid"]; lj = add("lid", make_lid(), hj, T((.005 + dx, .02, .398 + dz + (.055 if ps["hair"] else 0))) @ rot((-2, 5 + tilt, 25)))
        add("knob", make_knob(), lj, T((.010, -.014, .190)) @ rot((3, -4, 0)) @ Matrix.Diagonal((1.03, 1.03, 1.1, 1)))
    if ps["hair"]: add("hair", make_wool(), hj)
    # stivali e gambe
    for k, s in (("l", -1), ("r", 1)):
        b = ps["boot_" + k]; bo, so = make_boot(); m = T((*b["pos"], 0)) @ rot((0, 0, b["yaw"])) @ Matrix.Diagonal((1.0, 1.02, .95, 1)); o = add("boot_" + k, bo, root, m); add("sole_" + k, so, o)
        a = np.array(m @ Vector((0, .045, .27))); hip = bm @ Vector((s*.211 + .005, .0, -.0)); dn = np.array((bm.to_3x3() @ Vector((0, 0, -1)))); L = np.linalg.norm(np.array(hip) - a)
        add("leg_" + k, spring("gamba_" + k, bez(np.array(hip), dn, a, np.array([0, 0, 1.]), L*.4, L*.4), .047, .0102, .0200, .032), root)
    # guanti e braccia
    inv = root_m.inverted()
    for k, s in (("l", -1), ("r", 1)):
        g = ps["glove_" + k]; shp = g.get("shape", "open"); gm = T(g["pos"]) @ rot(g.get("rot", (0, 0, 0)))
        if g.get("world"): gm = inv @ gm; q = gm.to_quaternion(); gm = T(gm.to_translation()) @ q.to_matrix().to_4x4()
        gm = gm @ Matrix.Scale(g.get("scale", 1.0), 4)
        me, fz = make_glove(shp, s); o = add("glove_" + k, me, root, gm); add(f"glove_{k}_fuzz", fz, o)
        w = gm @ (GRIP_WRIST + Vector((0, 0, .015)) if shp != "open" else Vector((.004 * -s, .003, .018))); dz = -np.array(gm.to_3x3().normalized().col[2]); q = SHO[s]; sx = body_x(s, 0., q[2])
        sh = np.array(bm @ Vector((sx - s*.012, 0, q[2]))); t0 = np.array(bm.to_3x3() @ Vector((s, -.10, -.12))); t0 /= np.linalg.norm(t0); L = np.linalg.norm(np.array(w) - sh)
        add("shoulder_" + k, make_patch(), body, T((sx - s*.009, 0, q[2])) @ rot((0, (0 if s > 0 else 180) - 3, 0)))
        add("arm_" + k, spring("braccio_" + k, avoid(bez(sh, t0, np.array(w), dz, min(max(.42*L, .08), .26), min(max(.32*L, .06), .20)), bm, .050), .0425, .0100, .0185, .030), root)
    bpy.context.view_layer.update(); return R


def remove(R):
    for k, o in list(R.items()):
        if k != "collection": bpy.data.objects.remove(o)
    bpy.data.collections.remove(R["collection"])
    for d in (bpy.data.meshes, bpy.data.hair_curves):
        for m in [m for m in d if m.name.startswith(PRE) and m.users == 0 and any(w in m.name for w in ("braccio", "gamba", "collo", "bocca", "palpebra", "filo", "eye_"))]: d.remove(m)

def stats(R):
    f = sum(len(o.data.polygons) for k, o in R.items() if k != "collection" and o.type == "MESH"); h = sum(len(o.data.curves) for k, o in R.items() if k != "collection" and o.type == "CURVES")
    return {"facce": f, "fibre": h}
