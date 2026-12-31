"""Solid shapes in depth, lit and then reduced to pixels in her 15 colours: her head when she runs, see stamp() in heroine_drawing.py. x is ahead (right on screen), y up, z towards us. One unit is one pixel."""
import math
import numpy as np
import heroine_drawing as H
from PIL import Image
C = H.C; S = 5; W, HH, OX, OY = H.W, H.H, H.OX, H.OY
V = lambda *a: np.array(a, float)
def unit(v): return v/max(1e-9, np.linalg.norm(v))
def Rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])      # + turns her chest to us
def Rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])      # + leans her forwards
def frame(yaw=0, lean=0, roll=0, nod=0): return Rz(lean)@Ry(yaw)@Rx(roll)@Rz(nod)                                         # nod: about her own side axis

# materials: ramps from dark to light
MAT = {'skin': 'dark tan skin skin light', 'hair': 'dark red copper copper flame', 'blue': 'blue0 blue0 blue1 blue2 blue2 blue3', 'skirt': 'ink blue0 blue1 blue1 blue2 blue2 blue3', 'linen': 'linen0 linen1 linen1 white white',
       'boot': 'ink dark dark tan tan', 'cuff': 'dark tan tan skin', 'belt': 'dark dark tan', 'farskin': 'dark dark tan skin skin', 'farlinen': 'tan linen0 linen1 linen1', 'farboot': 'ink ink dark dark tan', 'farcuff': 'ink dark tan', 'bracer': 'dark dark tan tan'}
NAMES = list(MAT); MI = {n: i for i, n in enumerate(NAMES)}; RAMPS = [H.ramp(MAT[n]) for n in NAMES]
LIGHT = AHEAD = unit(V(.50, .74, .52))

class Body:
    def __init__(s): s.groups = []; s.lines = []; s.dots = []; s.paint = None
    def add(s, mat, prims, k=.6, cut=None): s.groups.append((MI[mat], prims, k, cut)); return len(s.groups)-1      # cut: how far each point is outside the cloth's edge
def cone(a, b, r0, r1): return ('c', np.array(a, float), np.array(b, float), r0, r1)
def ball(c, r, R=np.eye(3)): return ('e', np.array(c, float), np.array(r, float), R)
def dist(pr, p):
    if pr[0] == 'c':
        _, a, b, r0, r1 = pr; v = b-a; t = np.clip((p-a)@v/max(1e-9, v@v), 0, 1); return np.linalg.norm(p-a-t[:, None]*v, axis=1)-(r0+(r1-r0)*t)
    _, c, r, R = pr; q = (p-c)@R; k0 = np.linalg.norm(q/r, axis=1); k1 = np.linalg.norm(q/(r*r), axis=1); return k0*(k0-1)/np.maximum(k1, 1e-6)
def group(g, p):
    d = None
    for pr in g[1]:
        e = dist(pr, p)
        if d is None: d = e
        else: h = np.clip(.5+.5*(d-e)/g[2], 0, 1); d = d+(e-d)*h-g[2]*h*(1-h)
    return d if g[3] is None else np.maximum(d, g[3](p))
def field(b, p):
    ds = np.stack([group(g, p) for g in b.groups]); i = ds.argmin(0); return ds[i, np.arange(len(p))], i

def render(b):
    """The nearest surface for S by S points in every pixel: what it is, how light, how near."""
    ys, xs = np.mgrid[0:HH*S, 0:W*S]; X = (xs.ravel()+.5)/S-OX-.5; Y = -((ys.ravel()+.5)/S-OY-.5); n = len(X); z = np.full(n, 26.); hit = np.full(n, -1); act = np.arange(n)
    for _ in range(70):
        p = np.stack([X[act], Y[act], z[act]], 1); d, i = field(b, p); h = d < .03; hit[act[h]] = i[h]; z[act] -= np.maximum(d*.85, .02)*~h; act = act[~h & (z[act] > -26)]
        if not len(act): break
    on = np.where(hit >= 0)[0]; p = np.stack([X[on], Y[on], z[on]], 1); e = .15
    nrm = np.stack([field(b, p+V(*(e if k == a else 0 for k in range(3))))[0]-field(b, p-V(*(e if k == a else 0 for k in range(3))))[0] for a in range(3)], 1); nrm /= np.maximum(1e-9, np.linalg.norm(nrm, axis=1))[:, None]
    mat = np.array([g[0] for g in b.groups])[hit[on]]; extra = np.zeros(len(on))
    if b.paint: mat, nrm, extra = b.paint(p, nrm, mat, hit[on])
    occ = sum(np.clip(h-field(b, p+nrm*h)[0], 0, 9)/h*w for h, w in ((.8, .5), (2.0, .5)))
    sh = np.ones(len(on)); t = np.full(len(on), .5)
    for _ in range(14): d = field(b, p+nrm*.12+LIGHT*t[:, None])[0]; sh = np.minimum(sh, np.clip(.5+d*2.5, 0, 1)); t += np.clip(d, .35, 1.6)
    dif = np.clip(nrm@LIGHT, -.35, 1); lit = .36+.62*dif*(.45+.55*sh)-.34*occ+extra
    M = np.full(HH*S*W*S, -1); L = np.zeros_like(X); G = M.copy(); Z = np.full(n, -99.); M[on] = mat; L[on] = lit; G[on] = hit[on]; Z[on] = z[on]
    f = lambda a: a.reshape(HH, S, W, S).transpose(0, 2, 1, 3).reshape(HH, W, S*S)
    return f(M), f(L), f(G), f(Z)

def pixels(b, cover=.46):
    M, L, G, Z = render(b); a = np.full((HH, W), -1); grp = np.full((HH, W), -1); dep = np.full((HH, W), -99.)
    ishair = MI['hair']; tone = {}
    for y, x in zip(*np.where((M >= 0).mean(2) > cover)):
        m = M[y, x]; k = np.bincount(m[m >= 0]).argmax(); w = m == k; r = RAMPS[k]; l = L[y, x][w].mean(); a[y, x] = r[int(np.clip(l*len(r), 0, len(r)-1))]; g = G[y, x][w]; grp[y, x] = np.bincount(g).argmax(); dep[y, x] = Z[y, x][w].mean()
    f = H.Pic(); f.a = a; f.hair = np.isin(grp, [i for i, g in enumerate(b.groups) if g[0] == ishair])
    # where one part passes in front of another, the one behind darkens by a step
    p = np.pad(dep, 1, constant_values=-99.); q = np.pad(grp, 1, constant_values=-1); near = np.zeros((HH, W), bool)
    for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)): n = p[dy:dy+HH, dx:dx+W]; near |= (n > dep+1.7) & (q[dy:dy+HH, dx:dx+W] != grp)
    k = near & (a >= 0) & ~f.hair; f.a[k] = H.DOWN[f.a[k]]
    f.tidy(); f.dep = dep; f.grp = grp
    s = lambda q: (int(round(q[0]+OX)), int(round(-q[1]+OY)))
    for pts, col, always in b.lines:
        for u, v in zip(pts, pts[1:]):
            n = int(np.abs(u-v)[:2].max()*2)+1
            for i in range(n+1):
                q = u+(v-u)*i/n; x, y = s(q)
                if 0 <= x < W and 0 <= y < HH and (always or q[2] > dep[y, x]-.3): f.a[y, x] = C[col]
    for q, col, slack in b.dots:
        x, y = s(q)
        if f.a[y, x] in H.SKIN and q[2] > dep[y, x]-slack: f.a[y, x] = C[col]
    return f.a
