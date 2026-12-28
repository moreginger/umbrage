#!/usr/bin/env python3
"""Draws the forest stage: the front layer's tiles, the sections they are laid out in, and the distance behind them.
python3 forest.py     (writes sections-x2.png, and prints how many tiles it takes)
prototype/step2/tools/convert.py imports sections(), with the boxes she can stand on, back() and the colour tables."""
import math, os, random
import numpy as np
from PIL import Image
OUT = os.path.dirname(os.path.abspath(__file__))
HGT, GROUND, SEC = 256, 228, 256                                             # lines in the front layer, the line she stands on, and the width of a section

# ---- the front layer's seven colours -----------------------------------------------------------------------
INK, FREE, TAN, LIT, DARK, WOOD, LEAF = range(1, 8)
FIXED = {INK: '101', TAN: 'b85', DARK: '325', WOOD: '642'}                    # the same on every stage and every line, because the beast and her brother are drawn with them
# The other three belong to the stage. (line, colour) stops for each on the way down. In between, the colour slides from one to the next
STOPS = {
 FREE: [(0, '475'), (106, '475'), (122, 'a64'), (158, '964'), (178, 'fa2')],  # the leaves' middle green, then light on the bark, then candles, and eyes in the earth
 LIT: [(0, '9b5'), (98, '9b5'), (106, 'b76'), (134, 'e86'), (150, 'b79'), (164, '87a'), (180, '779'), (231, '779'), (233, '853'), (255, '532')],   # the brightest leaves, then the sun on the wood, then stone, then stones in the earth
 LEAF: [(0, '253'), (106, '253')]+[q for t in (116, 132, 148, 164, 180) for q in ((t-5, '364'), (t-4, '8b4'), (t-1, '5a3'), (t+1, '4a4'), (t+3, '374'), (t+6, '364'))]+[(187, '374'), (192, '9d4'), (212, '9d4'), (224, '8b4'), (227, '6a3'), (229, '4a4'), (232, '374'), (236, '253'), (246, '132')],   # the beast's claws have this one too, so it is bright where they hang
}
LINES = HGT                                                                   # how many lines there are colours for. The village sets more, as its street can be higher
def hx(c): return np.array([int(q, 16) for q in c], float)
def wanted():
    """The colour each of the seven would have on every line, if they could all change at once."""
    w = np.zeros((LINES, 8, 3))
    for r in range(1, 8):
        st = STOPS.get(r) or [(0, FIXED[r])]; ys = [s[0] for s in st]; cs = np.array([hx(s[1]) for s in st])
        for k in range(3): w[:, r, k] = np.interp(np.arange(LINES), ys, cs[:, k])
    return w
def front_lines():
    """One change a line: whichever colour is furthest from where it should be. Gives (colour number, colour) for each line, and what is on screen."""
    w = wanted(); now = np.array([hx(FIXED.get(r) or STOPS[r][0][1]) if r else hx('000') for r in range(8)]); out, seen = [], []
    for y in range(LINES):
        goal = np.floor(w[y]+(.75 if y % 2 else .25)); err = ((goal-now)**2*[3, 4, 2]).sum(1); r = int(err[1:].argmax())+1
        now[r] = goal[r].clip(0, 15); out.append((r, ''.join('%x' % int(v) for v in now[r]))); seen.append(now.copy())
    return out, np.array(seen)*17

# ---- helpers -------------------------------------------------------------------------------------------------
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+1/32
def scatter(n=64, wide=.45):
    """Thresholds between 0 and 1 that are spread evenly, but in no pattern. wide: below 1.1, pixels go in short dashes."""
    a = np.random.RandomState(77).rand(n, n)
    for _ in range(12):
        b = sum(np.roll(a, (i, j), (0, 1))*math.exp(-(i*i*1.1+j*j*wide)/2.2) for i in range(-3, 4) for j in range(-4, 5)); a = a-.35*b/b.std(); a = a.argsort(axis=None).argsort().reshape(n, n)/(n*n)
    return a
SCATTER, GRIT = scatter(), scatter(64, 1.1)                                   # for fog, and for stone
def noise(w, h, sx, sy, seed):
    """Smooth noise between 0 and 1 that repeats every w across and h down."""
    r = np.random.RandomState(seed); nx, ny = max(1, w//sx), max(1, h//sy); g = r.rand(ny, nx)
    y, x = np.mgrid[0:h, 0:w]; fx, fy = x*nx/w, y*ny/h; ix, iy = fx.astype(int), fy.astype(int); tx, ty = fx-ix, fy-iy; tx = tx*tx*(3-2*tx); ty = ty*ty*(3-2*ty)
    q = lambda a, b: g[(iy+a) % ny, (ix+b) % nx]
    return (q(0, 0)*(1-tx)+q(0, 1)*tx)*(1-ty)+(q(1, 0)*(1-tx)+q(1, 1)*tx)*ty
def tones(v, ramp, soft=.5):
    """Turns 0..1 into colours. soft: how much of each step is a dithered mix, so that flat patches stay flat."""
    h, w = v.shape; b = np.tile(BAYER, (h//4+1, w//4+1))[:h, :w]; z = np.clip(v, 0, .999)*len(ramp)-.5; lo = np.floor(z); f = z-lo
    k = lo+(np.clip((f-.5)/max(soft, .01)+.5, 0, 1) > b); return np.array(ramp)[np.clip(k, 0, len(ramp)-1).astype(int)]
def stamp(pic, art, x, y):
    """Lays art on the picture. 0 is clear. Wraps round sideways."""
    for j in range(art.shape[0]):
        if 0 <= y+j < pic.shape[0]:
            for i in range(art.shape[1]):
                if art[j, i]: pic[y+j, (x+i) % pic.shape[1]] = art[j, i]

# ---- what moves ---------------------------------------------------------------------------------------------------
# Everything is drawn four times: at rest, and three ways of moving. Only the tiles that come out different are kept.
# Leaves: 1 (and 2, the same) is blown to the right. The grass is a layer of its own: see below.
POSE, POSES = 0, 4
def blown(): return (0, 1.8, 1.8, 0)[POSE]
# ---- leaves overhead -------------------------------------------------------------------------------------------
LEAVES = [((0, 0), (1, 0), (2, 1), (1, 1)), ((0, 1), (1, 0), (1, 1), (2, 0)), ((0, 0), (0, 1), (1, 1), (1, 2)), ((1, 0), (0, 1), (1, 1), (0, 2)), ((0, 0), (1, 0), (2, 0), (1, 1))]
TONES = ((INK, INK), (DARK, INK), (LEAF, DARK), (LEAF, FREE), (FREE, FREE), (LIT, LIT))   # dark to light. Each is a pair, in a checked mix
def leaf(a, x, y, t):
    for dx, dy in LEAVES[int(x*3+y*5) % 5]:
        X, Y = int(x+dx), int(y+dy)
        if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1]: a[Y, X] = TONES[t][(X+Y) % 2] if Y < 104 else (INK if t < 2 else LEAF)
def crown(clumps, seed):
    """Leaves. Each clump of (x, y, half width, half height) is a heap of small puffs of all sizes, laid roughly from the dark side to the light, so that no two parts match."""
    a = np.zeros((HGT, SEC), int); x0, x1 = min(c[0]-c[2] for c in clumps), max(c[0]+c[2] for c in clumps); y0, y1 = min(c[1]-c[3] for c in clumps), max(c[1]+c[3] for c in clumps)
    rng = random.Random(seed*50); puffs = []
    for k, (cx, cy, rx, ry) in enumerate(clumps):
        for i in range(int(rx*ry/17)+3):
            q, m = rng.uniform(0, 2*math.pi), math.sqrt(rng.random()); ex, ey = math.cos(q)*m, math.sin(q)*m; R = rng.choice((3.5, 4.5, 5.5, 7, 9))*(1.15-.4*m)
            puffs.append((k*.55+.8*ex-.5*ey+rng.uniform(-.9, .9), cx+ex*rx, cy+ey*ry, R, .20*ex-.30*ey))
    for _, X, Y, R, side in sorted(puffs):
        base = .39+side+.22*((X-x0)/(x1-x0)-.5)-.12*((Y-y0)/(y1-y0)-.5)+rng.uniform(-.10, .10)
        for _ in range(int(R*R*1.15)):
            q, m = rng.uniform(0, 2*math.pi), math.sqrt(rng.random())*1.08; ex, ey = math.cos(q)*m*1.25, math.sin(q)*m*.85
            leaf(a, X+ex*R, Y+ey*R, int(np.clip((base+.20*ex-.24*ey+rng.uniform(-.11, .11))*6, 0, 5)))
    for cx, cy, rx, ry in clumps:                                             # loose sprigs round the edge, longer underneath
        for _ in range(int(rx/3)):
            q = rng.uniform(0, 2*math.pi); x, y = cx+math.cos(q)*rx, cy+math.sin(q)*ry; dx, dy = math.cos(q)*1.8, math.sin(q)*.8+.7
            for j in range(rng.randint(1, 5 if math.sin(q) > .2 else 3)): leaf(a, x+dx*j+rng.uniform(-1, 1), y+dy*j, rng.choice((1, 2, 3, 3)) if math.cos(q) < .3 else rng.choice((2, 3, 4)))
    return a

# ---- trees -------------------------------------------------------------------------------------------------------
GRAIN = [noise(64, 128, 5, 26, 301), noise(64, 128, 16, 32, 302), noise(64, 128, 9, 9, 303)]
class Bent(tuple): pass                                                       # a line that is finished: curve() leaves it as it is
def gnarl(pts, seed, much=1.0, still=0):
    """The same line grown the hard way: it runs straight for a little, then turns at a knuckle, first to one side and then mostly to the other. much: how sharply. still: how far along it stays as it was."""
    c = curve(pts); q = random.Random(seed*31+7); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]); d = np.gradient(c[:, :2], axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None]+1e-9
    P = [c[0]]; at = max(2, still); side = q.choice((-1, 1)); at += c[0, 2]
    if still: P += [c[np.abs(s-z).argmin()] for z in np.arange(4, still+1, 4)]
    while at < s[-1]-3:
        k = int(np.abs(s-at).argmin()); r = c[k, 2]; off = side*much*(1.1+r*q.uniform(.25, .60)); side = -side if q.random() < .8 else side
        P.append(np.array([c[k, 0]-d[k, 1]*off, c[k, 1]+d[k, 0]*off, r*(1.04+.12*much)])); at += max(5, r*q.uniform(1.5, 2.9))
    P.append(c[-1]); out = []
    for a, b in zip(P, P[1:]):                                                # straight between the knuckles, and thinner there
        n = max(2, int(math.hypot(*(b-a)[:2])/.5)); t = np.arange(n)[:, None]/n; m = a+(b-a)*t; m[:, 2] *= 1-.16*much*np.sin(t[:, 0]*math.pi); out.append(m)
    m = np.concatenate(out+[P[-1][None]]); w = np.ones(5)/5; e = np.pad(m, ((2, 2), (0, 0)), 'edge'); return Bent(map(tuple, np.stack([np.convolve(e[:, k], w, 'valid') for k in range(3)], 1).round(2)))
def curve(pts, step=.5):
    """A smooth line through (x, y, thickness) points."""
    if isinstance(pts, Bent): return np.array(pts, float)
    p = np.array([pts[0]]+list(pts)+[pts[-1]], float); out = []
    for i in range(1, len(p)-2):
        a, b, c, d = p[i-1:i+3]; n = max(2, int(math.hypot(*(c-b)[:2])/step)); t = np.arange(n)[:, None]/n
        out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(out+[p[-1:]])
GROWN = {}
def grow(pic, parts):
    """Trunk and limbs together, each (points, seed, glow, lift). Where they meet, their surfaces run into each other, so a limb swells out of the trunk instead of being laid on it.
    lift: how far towards us a limb comes as it leaves the trunk. Each part is round, lit from the right and a little above, and its bark runs along it."""
    key = repr(parts)
    if key not in GROWN: GROWN[key] = grown(pic.shape, parts)
    a = GROWN[key]; pic[a > 0] = a[a > 0]
def wood(pic, pts, seed=0, glow=0.0): grow(pic, [(pts, seed, glow, 0)])
def grown(shape, parts):
    a = np.zeros(shape, int); cs = [curve(p[0]) for p in parts]
    X0, X1 = int(max(0, min((c[:, 0]-c[:, 2]).min() for c in cs)-4)), int(min(shape[1], max((c[:, 0]+c[:, 2]).max() for c in cs)+4)); Y0, Y1 = int(max(0, min((c[:, 1]-c[:, 2]).min() for c in cs)-4)), int(min(GROUND+4, max((c[:, 1]+c[:, 2]).max() for c in cs)+4))
    if X1 <= X0 or Y1 <= Y0: return a
    y, x = np.mgrid[Y0:Y1, X0:X1]; F = []
    for n, (c, (_, seed, glow, lift)) in enumerate(zip(cs, parts)):
        d = np.gradient(c[:, :2], axis=0); d /= np.hypot(d[:, 0], d[:, 1])[:, None]+1e-9; e = np.pad(d, ((6, 6), (0, 0)), 'edge'); d = np.stack([np.convolve(e[:, q], np.ones(13)/13, 'valid') for q in (0, 1)], 1); d /= np.hypot(d[:, 0], d[:, 1])[:, None]+1e-9
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]); wide = lambda r: np.minimum(34, r*2.6)
        # The bark is one sheet: where a limb sets out, its ridges carry on from the ones of the trunk under it, and go with it from there
        if not n: C0, D0, S0 = c, d, s; at, along, way = 0, seed*17, 1
        else:
            i = np.hypot(C0[:, 0]-c[0, 0], C0[:, 1]-c[0, 1]).argmin(); way = 1 if (D0[i]*d[0]).sum() >= 0 else -1; u = (D0[i, 0]*(c[0, 1]-C0[i, 1])-D0[i, 1]*(c[0, 0]-C0[i, 0]))/C0[i, 2]
            at = (math.asin(max(-1, min(1, u)))/math.pi+.5)*wide(C0[i, 2])-way*.5*wide(c[0, 2]); along = parts[0][1]*17+S0[i]
        best = np.full(x.shape, 1e9); k = np.zeros(x.shape, int)
        for i in range(len(c)): q = np.hypot(x+.5-c[i, 0], y+.5-c[i, 1])/max(.6, c[i, 2]); m = q < best; best[m] = q[m]; k[m] = i
        R = np.maximum(.6, c[k, 2]); nx, ny = (x+.5-c[k, 0])/R, (y+.5-c[k, 1])/R; L = np.maximum(1, np.hypot(nx, ny)); nx, ny = nx/L, ny/L; seed = parts[0][1]
        around = np.arcsin(np.clip(d[k, 0]*ny-d[k, 1]*nx, -1, 1))/math.pi+.5; S = np.floor(along+way*s[k]).astype(int) % 128; A = at+way*around*wide(R)
        fine, slow, knot = GRAIN[0][S, np.floor(A*1.7+seed*7).astype(int) % 64], GRAIN[1][S, np.floor(A+seed*5).astype(int) % 64], GRAIN[2][S, np.floor(A*1.3+seed*3).astype(int) % 64]
        rib = (A/4.6+slow*2.1+seed*.3) % 1; big = np.clip((R-1.7)/1.2, 0, 1)      # ridges and deep cracks that wander along it
        F.append(dict(d=(best-1)*R, up=(best-1)*R-lift*np.clip(s[k]/26, 0, 1), s=s[k], nx=nx, ny=ny, glow=glow*np.clip(s[k]/26, 0, 1), tex=big*(.30*(fine-.5)+.20*(rib-.5)+.16*((rib > .84) & (knot > .4))), crack=1.0*((R > 2.5) & (rib < .20) & (knot > .34)), lift=lift))
    inside = -2.0*np.log(sum(np.exp(np.clip(-f['d']/2.0, -40, 40)) for f in F)) < 0; young = np.full(x.shape, 99.0)
    for f in F[1:]: young = np.where(f['d'] < 5, np.minimum(young, f['s']), young)
    T = 1.5+3.2*np.clip(1-young/30, 0, 1)                                         # near its foot a limb melts into the trunk, and further out it stands clear of it
    w = np.array([np.exp(np.clip(-f['up']/T, -40, 40)) for f in F]); w /= w.sum(0); top = w.argmax(0); mix = lambda n: sum(q*f[n] for q, f in zip(w, F))
    v = .40+mix('glow')+.40*mix('nx')-.16*mix('ny')+sum(q*f['tex'] for q, f in zip(w**3/(w**3).sum(0), F))-.10*(1-w.max(0))*(T < 2.5)
    for i, f in enumerate(F):
        if f['lift'] > 0: sh = np.roll(f['d'], (5, -3), (0, 1)) < 0; v[sh & (top != i) & (np.roll(f['s'], (5, -3), (0, 1)) > 24)] -= .17          # its shadow on the trunk, below and to the left
    v = np.where(sum(q*f['crack'] for q, f in zip(w**3/(w**3).sum(0), F)) > .5, np.minimum(v, .10), v)-.20*np.clip((74-y)/40, 0, 1)-.07*np.clip((y-140)/40, 0, 1); t = v+(GRIT[y % 64, x % 64]-.5)*.27      # darker up among the leaves, and low down where the figures pass
    c = np.array([INK, DARK, WOOD, TAN])[np.digitize(t, [.19, .38, .73])]; sun = np.clip(np.minimum(y-108, 160-y)/16, 0, 1) > BAYER[y % 4, x % 4]      # tan is kept for the brightest edges
    c[sun & (t > .60) & (t <= .72)] = FREE; c[sun & (t > .86)] = LIT                                                                                         # where the sun is low between the trees
    a[Y0:Y1, X0:X1] = np.where(inside, c, 0)
    return a
def twig(pic, x, y, ang, L, w, rng, leaves=.5):
    """A crooked bare twig that forks. ang: 0 is right, and positive is up."""
    pts = [(x, y, w)]; a = ang
    for k in range(4): a += rng.uniform(-.55, .55); x += math.cos(a)*L/4; y -= math.sin(a)*L/4; pts.append((x, y, max(.55, w*(1-(k+1)/4.4))))
    wood(pic, pts, rng.randrange(9), .06)
    for q in pts[2:4]:
        if L > 9 and rng.random() < .8: twig(pic, q[0], q[1], a+rng.choice((-1, 1))*rng.uniform(.6, 1.1), L*.55, w*.6, rng, leaves)
    if rng.random() < leaves:
        for _ in range(5): leaf(pic, x+rng.gauss(0, 2.4), y+rng.gauss(0, 2.0), rng.choice((1, 3, 3, 4)))
def hollow(pic, x, y, w=4.2, h=8):
    """A dark hole in the bark, with a rolled edge."""
    for j in range(int(-h-2), int(h+3)):
        for i in range(-7, 8):
            d = ((i-j*.18)/w)**2+(j/h)**2
            if d < 1.5 and pic[y+j, x+i]: pic[y+j, x+i] = INK if d < .8 else (TAN if i > 0 else DARK) if d > 1.05 else WOOD if i > 0 else INK
CROWNS = {                                                                    # for each tree, two heads of leaves: what is behind the branches, and what is in front
 0: [([(30, 66, 24, 13), (152, 60, 25, 14), (58, 40, 33, 18), (126, 30, 36, 18), (88, 20, 34, 15), (104, 52, 30, 14)], [(18, 82, 16, 9), (50, 70, 17, 9), (122, 62, 17, 8), (150, 78, 22, 11), (174, 66, 11, 7)]),
     ([(24, 58, 22, 12), (48, 34, 28, 16), (90, 26, 38, 19), (134, 44, 32, 17), (166, 66, 20, 11), (78, 52, 22, 10)], [(12, 72, 13, 8), (40, 62, 20, 9), (108, 58, 15, 7), (138, 70, 16, 9), (168, 82, 17, 8)])],
 1: [([(176, 36, 27, 15), (216, 32, 28, 15), (198, 52, 30, 13)], [(194, 64, 15, 7), (164, 70, 18, 10), (230, 72, 17, 11)]),
     ([(184, 26, 26, 14), (222, 44, 25, 15), (168, 52, 21, 11), (204, 46, 20, 10)], [(208, 64, 14, 7), (166, 64, 13, 8), (234, 64, 14, 9), (150, 76, 11, 6)])],
 2: [([(214, 58, 18, 11), (234, 40, 18, 12), (212, 34, 14, 9)], [(206, 72, 15, 8), (239, 68, 13, 9)])]}
TRUNK = {0: gnarl([(42, 232, 17), (39, 204, 14.5), (45, 176, 12.5), (57, 148, 12), (66, 122, 10), (80, 98, 8), (85, 74, 5.5), (99, 54, 3.6), (97, 38, 1.4)], 3, .34, 40),
         1: gnarl([(208, 232, 12), (209, 206, 10), (202, 178, 8.5), (194, 150, 8.5), (190, 122, 7), (199, 96, 5), (194, 70, 3.2), (201, 48, 1.3)], 7, .42, 30),
         2: gnarl([(228, 232, 5.5), (222, 208, 4.6), (231, 178, 4.2), (226, 150, 3.8), (212, 124, 3.2), (216, 94, 2.6), (210, 66, 1.3)], 5, .8, 8)}
def sprout(trunk, y, off, pts, seed, much=1.0, lift=3, glow=0.0):
    """A limb. It sets out inside the trunk and runs up it for a while, so that its bark starts as the trunk's own, then leaves near y and goes its own bent way through pts.
    off: which side of the trunk it runs up, from -1 to 1."""
    c = curve(trunk); r = pts[0][2]
    def base(Y, q): k = np.abs(c[:, 1]-Y).argmin(); return (c[k, 0]+off*max(0, c[k, 2]-r*.9)*q, c[k, 1], r*(.8+.2*q))
    return gnarl([base(y+26, .55), base(y+13, .85), base(y+2, 1)]+pts, seed, much, 20), seed, glow, lift
def tree(pic, kind, limbs=(), head=0):
    """The three trees. Each stands where the sections expect it: 0 is the big one on the left, 1 leans in from the right, and 2 is a young one.
    limbs: boughs to stand on, each (x0, x1, y, side, front)."""
    rng = random.Random(40+kind); back, front = CROWNS[kind][head % len(CROWNS[kind])]; paint(pic, crown(back, 3+kind*2+head*20)); T = TRUNK[kind]; parts = [(T, kind+1, 0, 0)]
    if kind == 0:
        parts += [([(41, 200, 11), (34, 218, 9), (22, 226, 5.5), (6, 231, 2.5)], 11, 0, 0), ([(42, 202, 11), (52, 216, 8), (66, 225, 5), (80, 231, 2.5)], 12, 0, 0), ([(40, 206, 9), (39, 222, 7), (33, 235, 4)], 13, 0, 3)]
        parts += [sprout(T, 146, -.9, [(43, 130, 6.4), (31, 117, 5), (30, 101, 3.8), (18, 87, 2.7), (17, 70, 1.2)], 5, .7), sprout(T, 118, .9, [(86, 107, 6), (101, 101, 5), (112, 86, 3.8), (130, 79, 2.6), (142, 64, 1.2)], 6, .75, 6, .02)]
        parts += [([(33, 103, 2.6), (43, 92, 2), (42, 80, 1.6), (50, 72, .8)], 14, 0, 1), ([(109, 92, 2.6), (106, 78, 2), (116, 68, 1.4), (113, 58, .7)], 15, 0, 1), ([(83, 82, 3.2), (71, 70, 2.4), (72, 58, 1.8), (62, 48, .8)], 16, 0, 1)]
    elif kind == 1:
        parts += [([(208, 208, 8), (202, 219, 6), (192, 226, 4), (180, 231, 2)], 11, 0, 0), ([(209, 208, 8), (217, 220, 5.5), (228, 227, 3.5), (238, 231, 2)], 12, 0, 0)]
        parts += [sprout(T, 152, .9, [(207, 138, 5.6), (217, 124, 4.6), (218, 107, 3.7), (229, 93, 2.7), (228, 70, 1.2)], 8, .75, 5, .02), sprout(T, 126, -.9, [(182, 112, 4.6), (179, 97, 3.7), (168, 85, 2.7), (167, 66, 1.2)], 9, .75)]
        parts += [([(217, 112, 2.4), (208, 100, 1.8), (211, 88, 1.3), (204, 78, .7)], 14, 0, 1), ([(230, 90, 2), (240, 82, 1.5), (238, 72, .7)], 15, 0, 1), ([(181, 100, 2.2), (189, 90, 1.6), (186, 80, .7)], 16, 0, 1)]
    else: parts += [sprout(T, 164, .9, [(236, 152, 2.8), (233, 138, 2.5), (241, 122, 2.1), (234, 104, 1.8), (241, 88, 1.4), (238, 74, .8)], 4, 1.1, 2), ([(224, 216, 4), (232, 226, 2.6), (238, 231, 1.4)], 7, 0, 0), ([(224, 216, 4), (217, 227, 2.6), (212, 231, 1.4)], 7, 0, 0)]
    parts = [(gnarl(p, k, .8) if k in (14, 15, 16) else p, k, g, l) for p, k, g, l in parts]
    for l in limbs: parts += bough(T, *l)
    grow(pic, parts)
    if kind == 0: hollow(pic, 40, 196, 3.6, 7); twig(pic, 34, 170, 2.5, 20, 2.2, rng); twig(pic, 31, 122, 2.9, 16, 1.6, rng)
    elif kind == 1: twig(pic, 206, 172, .7, 22, 1.8, rng, .9); twig(pic, 187, 142, 2.6, 18, 1.6, rng)
    else: twig(pic, 227, 186, .8, 16, 1.3, rng, .9); twig(pic, 221, 130, 2.5, 15, 1.2, rng)
    for l in limbs: dress(pic, *l)
    paint(pic, crown(front, 4+kind*2+head*20))
def paint(pic, a):
    """Leaves go on through here, so that the wind can move them: the lower they hang, the further."""
    for y in range(HGT):
        d = round(blown()*min(1.4, max(0, y-79)/6)); row = np.roll(a[y], d) if d else a[y]; pic[y] = np.where(row > 0, row, pic[y])

def bough(trunk, x0, x1, y, side, front, seed=5):
    """A bough to stand on. side 1: it grows to the right, and she can stand from x0 to x1. -1: to the left. Its top stays within a pixel or two of level.
    front: it starts on the near face of the trunk, and comes round towards us. Otherwise it leaves from the edge."""
    n = x1-x0; X = (lambda q: x0+q) if side > 0 else (lambda q: x1-q); c = curve(trunk); at = lambda Y: c[np.abs(c[:, 1]-Y).argmin(), 0]
    start = [(at(y+34)-side*1.5, y+36, 6), (at(y+22)+side*1.5, y+23, 7.6)] if front else [(at(y+30)+side*3, y+30, 6), (at(y+18)+side*5, y+18, 7)]
    bend = start[-1][0]; mid = [(bend+(X(n*.30)-bend)*.5, y+12, 7.2)]
    return [(gnarl(start+mid+[(X(n*.30), y+7, 6.4), (X(n*.52), y+5.3, 4.9), (X(n*.75), y+3.6, 3.5), (X(n-2), y+3, 2.4), (X(n+7), y-1, 1)], seed+n % 7, .36, 24), seed+n % 7, .08, 13 if front else 2),
            (gnarl([(X(n*.42), y+7, 3.6), (X(n*.55), y+12, 2.7), (X(n*.76), y+14, 1.9), (X(n*.90), y+21, .8)], seed+3, .8, 4), seed+3, 0, 3)]
def dress(pic, x0, x1, y, side, front, seed=5):
    """The twigs and leaves on a bough, and the sun along its top, which shows where she can stand."""
    n = x1-x0; rng = random.Random(seed+n); X = (lambda q: x0+q) if side > 0 else (lambda q: x1-q); base = 0 if side > 0 else math.pi
    twig(pic, X(n*.62), y+4, base+side*.9, 13, 1.4, rng, .9); twig(pic, X(n*.5), y+9, base-side*.8, 12, 1.2, rng, 1); twig(pic, X(n-4), y+4, base-side*.5, 12, 1.2, rng, 1)
    for i in range(int(n*.22), n-2):
        ys = np.where(pic[y-2:y+5, int(X(i))] > 0)[0]
        if len(ys) and (i > n*.4 or (i*7) % 5 < 3): pic[y-2+ys[0], int(X(i))] = TAN if (i*7) % 11 else WOOD
    for c in range(3):                                                        # leaves at the tip, below the line she stands on
        cx = X(n-1-c*8)
        for _ in range(20-c*5):
            x, Y = cx+rng.gauss(0, 4), y+9+abs(rng.gauss(0, 5)); leaf(pic, x+round(blown()*min(1, max(0, Y-y-6)/6)), Y, rng.choice((1, 3, 3)))

def moss(pic, x0, x1, y0, y1, seed, much=.5, deep=6):
    """Moss on whatever is there already. It lies along the top, creeps down unevenly, thins out in stipple, and has a dark edge underneath. much: how much of the top it covers."""
    n, rag, fine = noise(256, 64, 13, 9, seed)[0], noise(256, 64, 4, 8, seed+2)[0], noise(256, 64, 3, 3, seed+1); peak = y0+min(np.where(pic[y0:y1, x0:x1].any(1))[0])
    for i in range(x1-x0):                                                    # counted from x0, so that two of the same thing share their tiles
        X = x0+i; ys = np.where(pic[y0:y1, X] > 0)[0]
        if not len(ys): continue
        top = y0+ys[0]; d = min(deep, (n[i]-1+much)*deep*2.4)*(.35+.9*rag[i])-max(0, top-peak-3)*.45      # none on the steep sides
        for j in range(int(max(0, d))+2):
            Y = top+j
            if d <= 0 or Y >= y1 or not pic[Y, X]: break
            v = (d-j)/3+(fine[Y % 64, i]-.5)*1.8
            if min(v, .85) > .30+BAYER[(Y+1) % 4, X % 4]*.9: pic[Y, X] = LEAF
            elif v > .1: pic[Y, X] = INK if j else DARK
def snapped(pic, x, y, h, seed, hole=0.0):
    """The sawn end of a trunk, facing right. x is its middle. Its rings are off centre and uneven, it has split as it dried, and the bark stands proud of it. hole: how much of it has rotted away."""
    n = noise(64, 64, 6, 6, seed+31)
    for j in range(h):
        for i in range(-8, 9):
            k = (j-h/2+.5)/(h/2-.5); u = i/8.2; d = math.hypot(u, k); q = (n[j % 64, (i+9)*2 % 64]-.5)
            if d > 1.02+.05*math.sin(j*1.7+seed)*(i > 0): continue
            e = math.hypot(u+.12*(1-d), k-.16*(1-d)); ring = (e*4.2+q*.6) % 1; ang = math.atan2(k-.12, u+.10); split = min(abs(ang-2.5)*e, abs(ang+.7)*e+.04)
            light = .60+.20*u-.20*k+q*.35+(BAYER[(y+j) % 4, (x+i) % 4]-.5)*.35; c = TAN if light > .56 else WOOD
            if d > .86: c = INK if i < 0 or k > .75 else WOOD if d < .95 else TAN if k < .4 else WOOD
            elif d > .76: c = TAN if light > .42 else WOOD                    # the pale wood just inside the bark
            elif e < hole or e < .10 or split < .075 and e > .16: c = INK
            elif ring < .36: c = WOOD if light > .62 else DARK
            pic[y+j, x+i] = c
def fallen(pic, x0, x1, y, h=32, seed=9):
    """A fallen trunk, sawn off at the right, and torn off in splinters at the left."""
    whole, pic = pic, np.zeros_like(pic); r = h/2; L = x1-x0
    grow(pic, [([(x0-6, y+r+.5, r-1.2), (x0+18, y+r+.8, r-1), (x0+L*.45, y+r-.2, r-.2), (x1-10, y+r, r)], seed, .02, 0), (gnarl([(x1-50, y+15, 4.5), (x1-39, y+9, 4.4), (x1-31, y+3, 3.4), (x1-31, y-3, 2.6), (x1-27, y-9, 1.4)], 3, .6, 10), 3, .02, 5)])   # with a stub where a branch was
    pic[y:y+h, x1-9:x1+8] = 0; snapped(pic, x1-9, y, h, 0)
    n = noise(64, 64, 5, 5, seed+2)[0]; long = [0, 3, 1, 6, 2, 9, 13, 8, 12, 5, 7, 3, 6, 2, 5, 1]                                                                   # the splinters, two lines each
    for j in range(h):
        z = 9.5-long[j//2 % 16]*.75+n[j]*3-(j % 2)*1.5; pic[y+j, :max(0, int(x0+z))] = 0
        for i in range(3):
            if pic[y+j, int(x0+z)+i]: pic[y+j, int(x0+z)+i] = (TAN if j < 20 else WOOD) if i < 1+(j % 3 == 0) else INK if j % 2 else WOOD
    rng = random.Random(seed); twig(pic, x0+28, y+4, 1.9, 14, 1.8, rng, .5)
    for i in range(x0+6, x1-9):
        ys = np.where(pic[y-1:y+6, i] > 0)[0]
        if len(ys): pic[y-1+ys[0], i] = TAN if (i*5) % 9 else WOOD
    moss(pic, x0+4, x1-44, y-1, y+h, 91, .55, 6)
    whole[pic > 0] = pic[pic > 0]
def hollow_log(pic, x0, x1, seed=21):
    """A hollow log, 35 high, that has rotted to a shell. Its near side is gone, so we see her inside it, under a roof 30 up.
    It was torn out of the ground: its roots stand up at the left end, too high to jump onto."""
    a = np.zeros_like(pic); T = GROUND-35; w = noise(256, 64, 23, 64, seed)[0]; w2 = noise(256, 64, 6, 64, seed+1)[0]; L = x1-x0; bend = lambda X: 1.6*math.sin((X-x0)/L*3.1)
    for X in range(x0, x1):
        q = (X-x0)/L; top = T+1-bend(X)*.6; lip = T+3.3+w[X % 256]*1.6+w2[X % 256]*1.5; low = GROUND-3-w2[(X*2+9) % 256]*2
        for Y in range(int(top), GROUND):
            g = GRAIN[0][X % 128, (Y*2) % 64]; b = BAYER[Y % 4, X % 4]-.5
            if Y < lip:                                                       # the wall seen from outside: a thin strip of bark
                t = (Y-top)/(lip-top); v = .74-.5*t+.45*(g-.5)+b*.22; a[Y, X] = TAN if Y < top+1 else DARK if v < .36 else WOOD if v < .74 else TAN
            elif Y < lip+1: a[Y, X] = WOOD if X % 4 else TAN                # its broken edge
            elif Y >= low: a[Y, X] = TAN if Y < low+1 and X % 3 else WOOD if (X+Y) % 3 else INK
            else:                                                             # the far wall, in long grooves, dark under the roof and lit from both ends
                d = (Y-lip)/(low-lip); y2 = Y+2.0*math.sin(X/31+seed)+1.2*math.sin(X/13); groove = (y2/5.2) % 1; ends = max(0, 1-(x1-X)/30)+.6*max(0, 1-(X-x0-8)/22)
                v = .02+.24*d+.20*min(1, ends)-.16*max(0, 1-(Y-lip)/7)+.22*(g-.5)+(.13 if groove > .74 else -.10 if groove < .2 else 0)+b*.16; a[Y, X] = INK if v < .13 else DARK if v < .36 else WOOD
    for Y in range(T, GROUND):                                                # the sawn-off end at the right: the rim of a thin ring, turned a little towards us
        k = (Y-T-17)/17.6; e = 6*math.sqrt(max(0, 1-k*k))-(0, 0, 1, 3, 4, 2, 0, 1, 2, 0, 0, 1)[Y//2 % 12]*(abs(k) < .9)
        for i in range(int(e)+1): X = x1-3+i; a[Y, X] = TAN if i >= int(e) else WOOD if i >= int(e)-1 else INK if i == int(e)-2 else a[Y, X] or DARK
    for i, h in enumerate((3, 5, 6, 6, 5, 6, 4, 2)):                           # the stub of a branch
        X = x1-27+i
        for j in range(h): a[T-j, X] = INK if i == 0 or (j < 2 and 2 < i < 5) else TAN if j == h-1 or i > 5 else WOOD if i > 3 else WOOD
    moss(a, x0+34, x1-30, T-1, T+5, 95, .60, 4)
    X, Y = x0+8, T+4; r = []                                                  # the roots
    for pts, sd in (([(X+8, Y+3, 5), (X+15, Y-8, 3.6), (X+19, Y-18, 2.4), (X+25, Y-25, 1)], 5), ([(X+5, Y+2, 5), (X+9, Y-14, 3.6), (X+10, Y-25, 2.4), (X+14, Y-33, 1)], 9),
                    ([(X+12, Y+4, 4), (X+22, Y-4, 2.8), (X+30, Y-11, 1.7), (X+34, Y-17, .8)], 13), ([(X, Y+4, 7.5), (X-1, Y-14, 5.4), (X-5, Y-30, 3.6), (X-4, Y-42, 2), (X-7, Y-48, .8)], 2),
                    ([(X-2, Y+2, 4), (X-9, Y-7, 2.6), (X-14, Y-9, 1.6), (X-18, Y-15, .8)], 17)): wood(a, pts, sd, .04)
    for j in range(-6, 9):                                                    # where they meet, with earth still in them
        for i in range(-10, 17):
            d = math.hypot((i-3)/13, j/8.5); v = .42+.02*i-.02*j+(w2[(i*7+j*31) % 256]-.5)*.7
            if d < 1 and BAYER[(Y+j) % 4, (X+i) % 4] > d*1.6-.9 and Y+j < T+8: a[Y+j, X+i] = INK if v < .2 else DARK if v < .34 else WOOD if v < .72 else TAN
    for Y in range(T+6, GROUND):                                               # and the thin rim of the left end below them
        k = (Y-T-17)/17.6; e = 4.5*math.sqrt(max(0, 1-k*k))
        for i in range(3): a[Y, int(x0+4-e)+i] = INK if i == 0 else WOOD if Y % 5 else WOOD
        a[Y, :int(x0+4-e)] = 0
    pic[a > 0] = a[a > 0]
def tunnel(pic, x0, x1, h, seed):
    """A passage under great rocks, cut open so we see her in it. The roof is 30 up."""
    a = np.zeros_like(pic); w1 = (x1-x0)//2
    for X, W1, h1, sd in ((x0+w1-26, 60, h+3, 41), (x0, w1, h, seed), (x1-w1+4, w1-4, h-1, 45)): b = np.zeros_like(pic); rock(b, X, W1, h1, sd, False); a[b > 0] = b[b > 0]
    w = noise(256, 8, 15, 8, seed)[0]; w2 = noise(256, 8, 5, 8, seed+1)[0]; g = noise(64, 64, 7, 6, seed+2); g2 = noise(64, 64, 15, 12, seed+3)
    for X in range(x0-2, x1+2):
        near = min(X-x0, x1-1-X); lip = GROUND-31-w[X % 256]*5-w2[X % 256]*2.5+max(0, 9-near)*.0; low = GROUND-2-w2[(X+77) % 256]*3
        for Y in range(int(lip), GROUND):
            t = (GROUND-Y)/31; gap = 5*t**1.6+2*math.sin(Y*.55+X//200)*t+w2[Y % 256]*3-1
            if near < 0 or near < gap: a[Y, X] = 0; continue                  # the way in: open air, wider at the top
            if near < gap+1.6: a[Y, X] = LIT if X > (x0+x1)/2 else INK; continue
            if Y >= low: a[Y, X] = LIT if Y == int(math.ceil(low)) and X % 5 else DARK; continue
            d = (Y-lip)/(low-lip); ends = max(0, 1-near/26); u = g2[Y % 64, X % 64]; crack = abs(u-.5) < .022 or abs(u-.32) < .015
            v = .06+.16*d+.40*ends**1.5+.42*(g[Y % 64, X % 64]-.5)+(GRIT[Y % 64, X % 64]-.5)*.34; a[Y, X] = INK if v < .15 or crack else DARK if v < .50 else LIT
        if a[int(lip)-1, X] and near >= 3: a[int(lip)-1, X] = LIT if X % 3 else TAN; a[int(lip)-2, X] = LIT if GRIT[7, X % 64] < .4 else DARK
    rng = random.Random(seed)
    for _ in range(6):                                                        # points of rock that hang from the roof
        X = rng.randrange(x0+16, x1-16); n = rng.randint(4, 7)
        for j in range(n):
            for i in range(-(n-j)//3, (n-j)//3+1): Y = GROUND-33+j; a[Y, X+i] = LIT if i == (n-j)//3 else DARK
    pic[a > 0] = a[a > 0]
# ---- ground and rock -----------------------------------------------------------------------------------------------
DEEP = 48                                                                     # how much earth is drawn: the 28 lines below GROUND, and 20 above it for where the ground rises
SHARED = {}
def strip(k):
    """128 pixels of earth, DEEP lines of it. Any strip can follow any other, or itself: they are all alike at the edges, and what is special in each is kept away from them."""
    W = 128; rng = random.Random(40+k); a = np.zeros((DEEP, W), int); n1, n2, n3 = [noise(W, 64, *q, 300+k) for q in ((9, 6), (23, 13), (4, 3))]; e1, e2, e3 = [noise(W, 64, *q, 299) for q in ((9, 6), (23, 13), (4, 3))]
    y, x = np.mgrid[:DEEP, :W]; m = np.clip(np.minimum(x, W-1-x)/12, 0, 1); n = [(p*(1-m)+q*m) for p, q in ((e1[:DEEP], n1[:DEEP]), (e2[:DEEP], n2[:DEEP]), (e3[:DEEP], n3[:DEEP]))]
    seam = 31+3*np.sin(x*2*np.pi/W+1)+np.where(m >= 1, 3*np.sin(x/9+k), 0)*0                 # a darker layer below, with a stony line where it starts
    v = .50+.55*(n[0]-.5)+.45*(n[1]-.5)+.18*(n[2]-.5)-.010*np.maximum(0, y-24)-.10*(y > seam+4*(n[1]-.5))+(GRIT[y, x % 64]-.5)*.24; a = np.where(v < .23, INK, np.where(v < .36, DARK, np.where(v < .74, WOOD, LIT)))
    def blob(cx, cy, rx, ry, turn=0.0, tone=0.0):                             # a stone, lit from the upper right, in a dark socket
        for j in range(-int(max(rx, ry))-2, int(max(rx, ry))+3):
            for i in range(-int(max(rx, ry))-2, int(max(rx, ry))+3):
                u, t = i*math.cos(turn)+j*math.sin(turn), j*math.cos(turn)-i*math.sin(turn); d = (abs(u/rx)**2.5+abs(t/ry)**2.5)**.4; X, Y = int(cx)+i, int(cy)+j
                if not (0 <= Y < DEEP and 3 <= X < W-3): continue
                if d <= 1: q = .50+tone+.34*i/rx-.36*j/ry+(GRIT[Y % 64, X % 64]-.5)*.3; a[Y, X] = INK if q < .16 else DARK if q < .36 else LIT if q < .86 else TAN
                elif d < 1.35 and (i < 0 or j > 0): a[Y, X] = INK
    def root(cx, cy, L, R, down, seed):                                       # a root that wanders along or down, and splits
        z = random.Random(seed); X, Y, q = cx, cy, down
        for i in range(int(L)):
            q += z.uniform(-.28, .28); q = max(down-.7, min(down+.7, q)); X += math.cos(q); Y += math.sin(q); w = R*(1-i/L)
            for j in range(-int(w+.5), int(w+1.5)+1):
                yy, xx = int(Y+j), int(X)
                if 0 <= yy < DEEP and 2 <= xx < W-2: a[yy, xx] = TAN if j == -int(w+.5) and i % 3 and yy < 36 else INK if j > w else LIT if j <= 0 else WOOD
            if z.random() < .06 and L-i > 6: root(X, Y, (L-i)*.6, w*.7, q+z.choice((-.8, .8)), z.randrange(999))
    base = random.Random(70+k % 2); hang = ((20, 1.8, 5), (44, 2.4, 6), (86, 1.6, 9)) if k % 2 == 0 else ((26, 1.5, 12), (70, 1.9, 15), (104, 1.4, 21))
    if k > 1: a[:32] = SHARED[k-2]                                            # the 12 lines below GROUND are the same in strips 0 and 2, and in 1 and 3. That halves the tiles for whatever stands on them
    else:
        for X, R, sd in hang: root(X, 21, 26, R, 1.3+.4*math.sin(X), sd)
        for _ in range(11): X, Y = base.randrange(8, W-8), base.randrange(3, 28); blob(X, Y, base.uniform(1, 2.6), base.uniform(1, 1.9))
        SHARED[k] = a[:32].copy()
    if k == 0:                                                                # great stones, and a root over them
        blob(38, 34, 9, 6, .2); blob(52, 38, 5, 4); blob(24, 40, 4, 3); blob(98, 38, 5, 3.4, -.3); blob(107, 42, 7, 4, .1)
    elif k == 1:                                                              # an old skull and some ribs, with a seam of small stones
        for i, (x0, y0) in enumerate(((84, 37), (88, 36), (92, 35.5), (96, 36))):
            for j in range(8-i): X, Y = int(x0+math.sin(j*.35)*3), int(y0+j); a[Y, X] = TAN if j < 5 else LIT; a[Y, X-1] = INK
        blob(73, 38, 6, 5, 0, .22)
        for i, j in ((71, 38), (72, 38), (71, 39), (72, 39), (75, 38), (76, 38), (75, 39), (76, 39), (74, 41), (72, 43), (74, 43), (76, 43)): a[j, i] = INK
        for X in range(14, 62, 1):
            if rng.random() < .30: blob(X, 37+3*math.sin(X/8)+rng.uniform(-1.5, 1.5), rng.uniform(1.4, 2.8), rng.uniform(1.1, 2))
        blob(112, 38, 5, 4, .5)
    elif k == 2:                                                              # roots, hanging deep
        for X, L, R, sd in ((21, 14, 1.8, 5), (47, 18, 2.2, 6), (84, 26, 1.8, 9), (60, 30, 1.4, 12)): root(X, 31, L, R, .5+.5*math.sin(X), sd)
        blob(112, 41, 6, 4); blob(32, 42, 3, 2)
    else:                                                                     # a dark burrow, and slabs of rock in layers
        for j in range(-6, 7):
            for i in range(-15, 16):
                d = math.hypot(i/14, j/6)
                if d < 1.12: X, Y = 36+i, 40+j; a[Y, X] = INK if d < .86 or j < -3 else (LIT if j > 3 else DARK) if d < 1 else a[Y, X]
        a[39, 32] = a[39, 36] = FREE                                          # something looks out
        for x0, y0, w in ((68, 35, 22), (84, 39, 26), (74, 44, 18), (102, 44, 18)): blob(x0+w/2, y0, w/2, 2.6, .05)
        
    for _ in range(5): X, Y = rng.randrange(8, W-8), rng.randrange(34, DEEP-3); blob(X, Y, rng.uniform(1, 2.2), rng.uniform(1, 1.6)) if a[Y, X] in (WOOD, DARK) else 0
    if k < 2: a[:32] = SHARED[k]
    elif k > 1: a[:32] = SHARED[k-2]
    high = a[:26]; high[high == LIT] = WOOD                                    # up here this is still the colour of stone
    return a
STRIPS = [strip(k) for k in range(4)]
def surface(edges):
    """The height of the ground above GROUND at every pixel, from its height at the 17 edges of the columns."""
    return np.array([edges[x//16]+(edges[x//16+1]-edges[x//16])*(x % 16)//16 for x in range(SEC)])
def ground(pic, which, high):
    """Bare earth, made of two strips. Its top follows the ground up and down, with a pale crust that has been trodden."""
    for X in range(pic.shape[1]):
        top = GROUND-high[X]; foot = pic[top-1, X] > 0; pic[top:, X] = 0; q = STRIPS[which[X//128]][:, X % 128]
        for Y in range(top, HGT): pic[Y, X] = q[Y-HGT+DEEP]
        c = [TAN if (X*7+X//5) % 5 < 3 else WOOD, TAN if (X*5+X//7) % 6 == 0 else WOOD, WOOD]
        if foot: c = [INK, INK if X % 2 else WOOD, WOOD]                      # whatever stands here darkens it
        for j in range(3):
            if j < 2 or pic[top+2, X] == INK and X % 3: pic[top+j, X] = c[j]

# ---- grass ------------------------------------------------------------------------------------------------------------------
# It isn't in the tiles. It is laid over them, up to one piece in each column, so it covers the foot of whatever she can walk past. What blocks her stands on bare earth.
# A piece has two colours, INK and LEAF. Each is drawn in four poses: at rest, blown, and pushed left and right by her feet.
UP, UP_TALL, DOWN = 9, 19, 9                                                  # how far each reaches above the line she stands on, and below
SWAY = (0, .30, -.60, .60)
def blade(a, x, y, L, lean, dark=0.0):
    for m in range(int(L)):
        q = m/max(1, L); X = int(round(x+lean*m*(.35+q))); Y = int(y-m*(1-.3*abs(lean)*q))
        if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1]: a[Y, X] = INK if m < L*dark else LEAF
def mat(a, up, seed, fade=0, thin=0):
    """The turf itself: it hangs over the edge of the earth, ragged and stippled below. fade: 1 thins out to the right, and -1 to the left."""
    h, w = a.shape; n = noise(64, 8, 5, 8, 90)[0]; own = noise(64, 8, 4, 8, seed)[0]
    for x in range(w):
        e = min(1, min(x, w-1-x)/3); d = 3.2+3.6*(n[x % 16]*(1-e)+own[x]*e); t = x/(w-1); keep = (1.25 if thin else 1) if not fade else (1-t if fade > 0 else t)*1.25; keep -= thin*(.5+.5*math.sin(x*math.pi/7.5+seed))
        for j in range(DOWN):
            v = (d-j)/2.4+.5; b = BAYER[j % 4, x % 4]
            if keep < 1 and b > keep: continue
            if v > b: a[up+j, x] = LEAF
            elif v > b-.45: a[up+j, x] = INK
def short(k, sway, fade=0):
    rng = random.Random(500+k); a = np.zeros((UP+DOWN, 16), int); thick, tall, thin = ((10, 5, 0), (15, 8, 0), (5, 4, .9), (18, 9, 0), (7, 7, .7), (12, 6, .3))[k % 6]; mat(a, UP, 600+k, fade, thin)
    for i in range(thick):
        x = rng.uniform(0, 15.9); t = x/15; L = rng.uniform(2, tall)*(1 if not fade else (1-t if fade > 0 else t)); lean = rng.uniform(-.35, .35)
        if L > 1.5: blade(a, x, UP, L, lean+sway*1.2, .3 if i < thick//3 else 0)
    return a
def long(k, sway):
    """Two pieces side by side, of long grass, reeds or fern."""
    rng = random.Random(700+k); a = np.zeros((UP_TALL+DOWN, 32), int); mat(a, UP_TALL, 800+k)
    for i in range(14): blade(a, rng.uniform(0, 31), UP_TALL, rng.uniform(2, 6), rng.uniform(-.3, .3)+sway, 0)
    if k < 2:
        for i in range((40, 26)[k]):
            x = 4+rng.random()*24; L = rng.uniform(9, 19)*(1-.45*abs((x-16)/14)); blade(a, x, UP_TALL+1, L, (x-16)/40+rng.uniform(-.12, .12)+sway, .55 if i < 13 else 0)
            if k == 1 and i % 5 == 0:
                X = int(x+((x-16)/40+sway)*L*1.2)                              # seed heads
                for j in range(3):
                    if 0 <= X < 32: a[max(0, int(UP_TALL-L)+j), X] = LEAF; a[max(0, int(UP_TALL-L)+j), min(31, X+1)] = LEAF if j else INK
    else:
        for q in (-3, 3, -2, 2, -1, 1, 0):
            ang = q*.40+rng.uniform(-.1, .1); px, py = 16, UP_TALL; L = rng.uniform(13, 17)
            for m in range(int(L)):
                px += math.sin(ang)*(.7+m/L*.6)+sway*1.3*(m/L); py -= math.cos(ang)*(1.25-1.7*(m/L)*min(1, abs(ang)*1.1)); X, Y = int(round(px)), int(round(py))
                if 0 <= X < 32 and 1 <= Y < a.shape[0]-1:
                    a[Y, X] = LEAF
                    if 1 < m < L-2: a[Y+1, X] = LEAF if m % 2 else INK; a[Y-1, X] = LEAF if m % 2 == 0 else a[Y-1, X]
    return a
SLOPES = (4, -4, 8, -8)                                                       # how much the ground rises across a column
BRIARS = [                                                                    # the canes, from the back to the front: along, up and how thick. Each comes up out of the grass, arches over and hangs down again
    ((30, -4, 2.0), (27, 16, 1.9), (20, 32, 1.6), (10, 37, 1.2), (3, 30, .7)), ((17, -4, 2.0), (21, 18, 1.9), (29, 36, 1.6), (37, 40, 1.2), (44, 35, .6)),
    ((34, -4, 1.9), (39, 12, 1.7), (42, 24, 1.3), (45, 19, .9), (45, 10, .6)), ((13, -4, 2.0), (8, 10, 1.7), (5, 20, 1.3), (2, 18, .9), (1, 9, .6)),
    ((26, -4, 2.5), (20, 12, 2.3), (13, 25, 1.9), (6, 27, 1.3), (2, 21, .7)), ((21, -4, 2.6), (28, 11, 2.4), (33, 25, 2.0), (40, 29, 1.4), (45, 25, .7))]
def bramble(blows):
    """Three pieces side by side, 48 high: a loose tangle of thorny canes that she can push through. It is rooted in the same turf as the grass beside it. blows: 0 is whole, and anything else is cut to stubs."""
    H, OX = 48, 100; rng = random.Random(5); b = np.zeros((H+DOWN, 48), int); lump = noise(64, 64, 9, 8, 71); fine = noise(64, 64, 4, 4, 73); lim = lambda x: 5.5-(x % 13)*.2 if blows else 99
    def lay(a):
        """Puts a cane on, with a dark line under it and to its left."""
        q = a[GROUND-H:GROUND+DOWN, OX:OX+48]; m = q > 0; e = m.copy(); e[1:] |= m[:-1]; e[:, :-1] |= m[:, 1:]; b[e] = INK; b[m] = q[m]
    def spray(cx, cy, n, spread, light=0.0):
        """Leaves in a cluster: dark ones first, then lit ones at its upper right."""
        spots = sorted(((rng.gauss(0, spread), rng.gauss(0, spread*.6)) for _ in range(n)), key=lambda q: q[0]*.5+q[1]+rng.uniform(-2, 2))
        for dx, dy in spots:
            x, y = cx+dx, cy+dy; bright = (dx*.5+dy)/spread+light+rng.uniform(-.4, .4) > .45; shape = rng.choice(LEAVES)
            if y > lim(x)+1: continue
            for q in ((-1, 1), (0, 0)):
                for i, k in shape:
                    X, Y = int(x)+i+q[0], int(H-y)+k+q[1]
                    if 0 <= X < 48 and 0 <= Y < H: b[Y, X] = INK if q[0] else LEAF if bright or (X+Y*2) % 5 == 0 else DARK
    if not blows:
        for Y in range(H):                                                    # the gloom inside, thick at the foot and thinning out to nothing in ragged stipple
            for X in range(48):
                y = H-Y; u = (X-23)/24; top = 34*(1-abs(u)**2.6)+3*u*(1-u*u)+(lump[Y, X]-.5)*20; v = (top-y)/8+(fine[Y, X]-.5)*.9
                if v > SCATTER[Y, X]*1.1: b[Y, X] = INK if SCATTER[Y+15, X] > .16+.42*y/36+.25*(fine[Y, 47-X]-.5) else DARK
        for x, y, n, r in ((10, 17, 11, 4.5), (37, 19, 12, 4.5), (23, 28, 12, 5), (24, 9, 9, 6)): spray(x, y, n, r, -.35)
    for n, pts in enumerate(BRIARS):
        c = curve(gnarl([(OX+x, GROUND-y, t) for x, y, t in pts], 60+n, .55, 6)); run = []; a = np.zeros((HGT, SEC), int); ends = []
        for x, y, t in c:
            if GROUND-y < lim(x-OX): run.append((x, y, t))
            else: ends = [(x, y, t)]; break
        if len(run) < 6: continue
        wood(a, Bent(run), 60+n, .02+.05*n)
        for k in range(12+n*2, len(run)-3, 15):                                # thorns, hooked back towards the root
            x, y, t = run[k]; dx, dy = run[k+2][0]-run[k-2][0], run[k+2][1]-run[k-2][1]; q = math.hypot(dx, dy) or 1; side = 1 if k//15 % 2 else -1; px, py = -dy/q*side-dx/q*.5, dx/q*side-dy/q*.5
            for m in range(3): a[int(round(y+py*(t+m*.9-.3))), int(round(x+px*(t+m*.9-.3)))] = TAN if m and n > 2 else WOOD
        for x, y, t in ends:                                                  # the cut end, pale
            for i in range(-int(t), int(t)+1): a[int(y), int(x)+i] = TAN
        lay(a)
        if not blows:
            for k in range(len(run)//3, len(run), 17): x, y, _ = run[k]; spray(x-OX, GROUND-y+1, rng.randrange(2, 5), 2.4, .3+.1*(n > 2))     # leaves along it
    if blows:                                                                 # what was cut off lies about
        for (x0, y0, x1, y1), sd in (((3, 2, 19, 6), 81), ((26, 5, 44, 1), 82)): a = np.zeros((HGT, SEC), int); wood(a, [(OX+x0, GROUND-y0, 1.5), (OX+(x0+x1)/2, GROUND-(y0+y1)/2-1.5, 1.4), (OX+x1, GROUND-y1, .7)], sd, .1); lay(a)
        spray(12, 3, 5, 4); spray(35, 4, 5, 4)
    else: spray(8, 8, 8, 3.5, .1); spray(39, 9, 8, 3, .2); spray(28, 21, 7, 3.5, .2)
    turf = np.concatenate([short(q, 0) for q in (1, 5, 3)], 1); m = turf > 0; b[H-UP:][m] = turf[m]                                          # the grass goes on through its feet
    for i in range(9): x = rng.uniform(1, 46); blade(b, x, H, rng.uniform(5, 11), rng.uniform(-.3, .3), .4)
    return b
KINDS = ['short%d' % k for k in range(6)]+['ends', 'starts']+['%s%d' % (n, i) for n in ('long', 'reeds', 'fern') for i in range(2)]+['slope%d' % q for q in SLOPES]+['bramble0', 'bramble1', 'bramble2']
BRAMBLE = KINDS.index('bramble0')
def poses(kind): return (0, 2, 2, 2) if kind >= BRAMBLE else (0, 3, 2, 3) if kind < 8 or kind >= 14 else (0, 1, 2, 3)   # short grass has no room for a gentler lean. A bramble has two: whole, and cut
GRASS_CACHE = {}
def grass(kind, pose):
    """One piece, 16 wide. Gives how far it reaches above the highest ground under it, and the picture."""
    if (kind, pose) in GRASS_CACHE: return GRASS_CACHE[kind, pose]
    s = SWAY[pose]
    if kind < 6: q = UP, short(kind, s)
    elif kind < 8: q = UP, short(3, s, 1 if kind == 6 else -1)
    elif kind < 14: k = kind-8; q = UP_TALL, long(k//2, s)[:, (k % 2)*16:(k % 2)*16+16]
    elif kind < BRAMBLE:
        d = SLOPES[kind-14]; flat = short((1, 3, 1, 3)[kind-14], s); a = np.zeros((UP+DOWN+abs(d), 16), int)
        for x in range(16): y = max(0, d)-d*x//16; a[y:y+UP+DOWN, x] = flat[:, x]
        q = UP, a
    else: q = 48, bramble(min(2, pose))[:, (kind-BRAMBLE)*16:(kind-BRAMBLE)*16+16]
    GRASS_CACHE[kind, pose] = q; return q

# ---- things in the way ----------------------------------------------------------------------------------------------------------
def shade(v, x, y, soft=.50):
    """Stone: near-black, purple and the stage's own stone colour, with tan where the sun just catches it. Each runs into the next in scattered grains, never in a pattern."""
    v += (GRIT[y % 64, x % 64]-.5)*soft; return INK if v < .17 else DARK if v < .53 else LIT if v < 1.04 else TAN
def rock(pic, x0, w, h, seed, green=True):
    """A boulder: a few great rounded faces with worn edges, cracked, and stippled where they turn from the light."""
    rng = random.Random(seed); y0 = GROUND-h; H = h; W = w; g = noise(64, 64, 6, 6, seed+4); g2 = noise(64, 64, 14, 11, seed+5)
    planes = [(rng.uniform(-.5, 1.0), rng.uniform(-1.0, .3), rng.uniform(.55, 1.0)) for _ in range(7)]
    pts = [((i+.5+rng.uniform(-.3, .3))*W/4 if W > 50 else (i+.5+rng.uniform(-.2, .2))*W/3, rng.uniform(.1, .5)*H+(i % 2)*H*.42) for i in range(4 if W > 50 else 3)]+([] if W < 90 else [((i+.5+rng.uniform(-.3, .3))*W/7, rng.uniform(.02, .75)*H) for i in range(7)])+[(W*.25, H*.9), (W*.75, H*.95), (W*.5, 0)]
    chip = [[-abs(rng.gauss(0, .75)) for _ in range(8)] for _ in (0, 1)]; chip[0][7] = chip[1][7] = 0       # flakes have come off its sides
    for i in range(W):
        for j in range(H):
            wob = (g2[j % 64, i % 64]-.5)*7; u = (i+.5-W/2)/(W/2); t = j/H; half = 1-.42*max(0, (1-t*2.6))**2.2-.05*(1-t)+(chip[u > 0][min(7, int(t*8))]*(1-t*8 % 1)+chip[u > 0][min(7, int(t*8)+1)]*(t*8 % 1))*(5/W+.02)
            if abs(u) > half: continue
            d = sorted((math.hypot(i-p[0]+wob, (j-p[1])*1.15+wob*.6), k) for k, p in enumerate(pts))[:2]; k = d[0][1]; px, py = pts[k]; gap = d[1][0]-d[0][0]
            face = .43+.20*(px/W-.5)*2-.26*(py/H-.45)+(planes[k % 7][2]-.78)*.35; v = face+.10*u-.10*t+(g[j % 64, i % 64]-.5)*.26
            if gap < 1.6: v = .08 if (i*3+j) % 7 else v
            elif gap < 3.4 and (i-px) > 0: v += .13                            # a worn edge that catches the light
            if u > half-.05: v = .92
            if u < -half+.06 or t > .95: v = min(v, .12)
            if j < 2: v += .22
            pic[y0+j, x0+i] = shade(v, i, j)
    if green: moss(pic, x0, x0+W*4//5, y0, GROUND, max(range(300, 330), key=lambda q: noise(256, 64, 13, 9, q)[0][W//6:W//2].min()), .46, 3+H//12)

# ---- the distance: two bitplanes, so three colours, and the copper changes all three on every line -----------------------
# It all scrolls at a quarter of the speed. The undergrowth starts at row LOW.
BACK_W, BACK_H, LOW = 384, 248, 193
def slide(*stops):
    """One colour a line, from (line, colour) stops. Neighbouring lines round up and down in turn, which hides the steps."""
    ys = [y for y, _ in stops]; cs = np.array([hx(c) for _, c in stops]); g = np.stack([np.interp(np.arange(BACK_H), ys, cs[:, k]) for k in range(3)], 1)
    return np.floor(g+np.where(np.arange(BACK_H) % 2, .75, .25)[:, None]).clip(0, 15).astype(int)
SKY = slide((0, '102'), (40, '113'), (72, '315'), (98, '625'), (118, 'a35'), (134, 'd54'), (146, 'e73'), (247, 'e73'))
# A: the furthest trees and the hills, then bushes.  B: the trees between, then the mist.  C: the nearest of the far trees, then the undergrowth
BACK_A = slide((0, '103'), (50, '214'), (90, '425'), (120, '634'), (142, '844'), (156, '857'), (170, '668'), (188, '668'), (200, '557'), (212, '446'), (247, '334'))
BACK_B = slide((0, '102'), (50, '113'), (90, '314'), (125, '424'), (140, '534'), (152, '757'), (168, '879'), (184, '89a'), (194, '89a'), (208, '779'), (220, '557'), (247, '446'))
BACK_C = slide((0, '001'), (60, '102'), (110, '213'), (150, '103'), (178, '214'), (196, '325'), (212, '224'), (247, '112'))
EYES = 207; BACK_A[EYES] = SKY[146]                                           # one line where the first colour is the orange of the horizon, for a pair of eyes. No sky shows that low, so the borders can stay black
CROWS = (("..##....", ".####...", "#..###..", "...####.", "...#####", "....####", ".....#.##", ".....#..#"), ("...##..", "#####..", "#..###.", "...####", "....###", ".....#.#", ".....#.#"))
def crows(a, log, fade):
    """Three crows, thin and hunched, in the cold light of the mist. Two are on a dead snag, and one is on the fallen trunk. log: the end of a branch of it. fade: thresholds that thin out the foot of the snag."""
    h, w = a.shape; q = random.Random(5)
    def limb(pts, foot=0):
        for X, Y, R in curve(pts, 1):
            for v in range(int(Y-R+.5), int(Y+R+.5)+1):
                for i in range(int(X-R+.5), int(X+R+.5)+1):
                    if not foot or (v-foot)/9 < fade[v % len(fade), i % w]: a[v, i % w] = 3
    def crow(which, x, y, flip=False):
        """Its claws go on (x, y), and its tail hangs past the perch."""
        P = CROWS[which]
        for j, z in enumerate(P):
            for i, f in enumerate(z):
                if f == '#': a[y-len(P)+j, (x+(5-i if flip else i-5)) % w] = 3
    X = 57; limb([(X+1, 192, 3.2), (X, 186, 2.4), (X+2, 176, 1.8), (X+1, 168, 1.4), (X+1, 163, 1.3)], 183)
    limb([(X+1, 182, 1.2), (X+7, 177, .9), (X+13, 176, .5), (X+22, 176, .4)]); limb([(X+1, 176, 1), (X-6, 173, .6), (X-10, 167, .4)]); limb([(X+1, 186, 1), (X-6, 183, .5), (X-10, 184, .4)]); limb([(X+10, 177, .5), (X+13, 182, .4)])
    crow(0, X+1, 162); crow(1, X+18, 176); crow(0, log[0], log[1])
def back():
    """0 is clear, and 1 to 3 are A, B and C."""
    w, h = BACK_W, BACK_H; rng = random.Random(12); a = np.zeros((h, w), int); y, x = np.mgrid[:h, :w]; b = np.tile(BAYER, (h//4+1, w//4+1))[:h, :w]
    top = noise(w, 8, 64, 8, 3)[0]*8+noise(w, 8, 24, 8, 4)[0]*3; depth = np.zeros((h, w)); deep = [0]
    for X in range(w): a[int(158-top[X]):LOW, X] = 1                      # the horizon
    def dot(v, i, c):
        if 0 <= v < LOW: a[v, i % w] = c; depth[v, i % w] = deep[0]
    def stem(pts, c):
        for X, Y, R in curve(pts, 1):
            for v in range(int(Y-R), int(Y+R)+1):
                k = math.sqrt(max(0, R*R-(v-Y)**2))
                for i in range(int(X-k), int(X+k)+1): dot(v, i, c)
    def far_tree(X, wd, seed, lean, c, leafy):
        """A bent trunk that forks and forks again, up into thin leaves with gaps. How deep it stands in the mist is its own."""
        r = random.Random(seed); f = 186-r.uniform(56, 82); m = X+lean*.55; deep[0] = r.uniform(-8, 8) if c < 3 else (4, -90, 1, 7, -90, -5, -90)[int(X/52) % 7]; b = r.uniform(-5, 5)
        near = deep[0] < -50                                                  # a few stand this side of the mist, with their roots in the brush
        if near: rooted.append((X, wd, r.randrange(999)))
        stem([(X-1, LOW+3, wd*.9), (X+b*.3, LOW-14, wd*.6), (X+lean*.15+b, LOW-36, wd*.5), (m, f, wd*.44)], c)
        if c > 1 and not near:                                                # roots that spread at the foot, where it stands in the mist
            foot = (0, 0, 176, 186)[c]-deep[0]*.6
            for q in (-1, -.5, .6, 1.1): stem([(X+q*wd*.25, foot-wd*1.2, wd*.26), (X+q*wd*.6, foot-wd*.35, wd*.16), (X+q*wd*1.25, foot+1, .5)], c)
        for side in (-1, 1):
            ex, ey = m+side*r.uniform(8, 24)+lean*.4, r.uniform(64, 92); stem([(m, f+3, wd*.36), (m+side*r.uniform(3, 8), f-14, wd*.28), (ex-side*r.uniform(2, 8), (f+ey)/2-4, wd*.2), (ex, ey, .7)], c)
            for _ in range(3): q = r.uniform(.25, .85); bx, by = m+(ex-m)*q, f+(ey-f)*q; d = r.choice((-1, 1)); stem([(bx, by, wd*.12+.3), (bx+d*7, by-r.uniform(1, 6), .8), (bx+d*r.uniform(10, 18), by-r.uniform(6, 18), .5)], c)
            for k in range(leafy):
                cx, cy, rx, ry = ex+r.uniform(-16, 16), ey+r.uniform(-15, 8), r.uniform(6, 15), r.uniform(4, 8)
                for _ in range(int(rx*ry*1.0)):
                    q, z = r.uniform(0, 6.283), math.sqrt(r.random())*1.1
                    for dx, dy in r.choice(LEAVES): dot(max(0, int(cy+math.sin(q)*z*ry+dy)), int(cx+math.cos(q)*z*rx+dx), c)
    rooted = []
    # Three rows of trees, one behind another. Their gaps are uneven, and none is a multiple of another's, so the 384 pixels don't look like a pattern when they come round again
    r = random.Random(77)
    for c, gap, wide, leafy in ((1, 15, (2.0, 3.6), 1), (2, 25, (3.6, 5.6), 2), (3, 52, (6, 10), 3)):
        n = round(w/gap); at = r.uniform(0, gap)
        for i in range(n): far_tree(at+(i+r.uniform(-.38, .38))*w/n, r.uniform(*wide), r.randrange(9999), r.uniform(-24, 24), c, leafy)
    # The mist rises in front of them, stippled: thin and ragged above, solid below. Every tree goes into it at a height of its own, the further ones sooner
    drift = noise(w, LOW, 48, 12, 31)*.6+noise(w, LOW, 16, 7, 32)*.4; b8 = b[:LOW]
    row = np.array([10, 8, -3, -15])[a[:LOW]]; m = (y[:LOW]-161+row+depth[:LOW]+(drift-.5)*np.array([26, 26, 20, 10])[a[:LOW]])/np.array([22, 22, 24, 15])[a[:LOW]]; m = np.where(depth[:LOW] < -50, -1, np.maximum(m, (y[:LOW]-(LOW-7))/5))
    a[:LOW][(m > b8) & (y[:LOW] > 146)] = 2
    veil = noise(w, h, 44, 3, 35)*.7+noise(w, h, 14, 2, 36)*.3                # long thin streaks of mist, which pass in front of whatever is there
    def log(X, Y, L, R, lean, c, seed, haze):
        """A fallen trunk with its roots in the air. haze: how much of it the mist hides, more towards the ground."""
        q = random.Random(seed); t = np.zeros_like(a); jag = [q.uniform(-7, 3) for _ in range(40)]; wide = lambda u: R*(1.2-.55*u)+.45*math.sin(u*23+seed)
        for i in range(L):
            u = i/L; cy = Y-lean*u+.8*math.sin(u*5+seed)
            for v in range(int(cy-wide(u)), int(cy+wide(u))+1):
                if i < L+jag[v % 40]: t[v, (X+i) % w] = c
        def limb(px, py, ang, n, thick):
            for k in range(n):
                ang += q.uniform(-.22, .22); px += math.cos(ang); py -= math.sin(ang); z = max(.5, thick*(1-k/n))
                for v in range(int(py-z), int(py+z)+1):
                    for i in range(int(px-z), int(px+z)+1): t[max(0, min(h-1, v)), i % w] = c
        for k in range(7): limb(X+2, Y+q.uniform(-R, R), 1.0+k*.42, q.randrange(7, 13), 1.4)       # the roots
        for u in (.35, .62, .85): limb(X+L*u, Y-lean*u-R*.6, q.choice((.9, 1.3, 1.9)), q.randrange(8, 15), 1.3)
        for v in range(h):
            for i in range(w):
                if t[v, i] and not (c == 1 and a[v, i] == 3) and (haze+(v-Y)/(R*2.2)+(drift[v % LOW, i]-.5)*.7 < b[v, i]): a[v, i] = 1 if c == 3 and not t[v-1, i] and (i+v) % 5 else c   # its top catches a little light
    log(203, 183, 50, 3.0, 6, 3, 4, .12); log(272, 177, 44, 2.8, -4, 1, 9, 0); log(106, 176, 44, 2.6, 5, 1, 13, 0)            # far off, at the feet of the trees
    crows(a, (251, 167), b)
    # ---- lower down: brush that gets bigger, darker and closer together as it comes nearer, with mist left lying in the gaps. No line divides it from the trees: some of those stand in it
    a[LOW:] = 2
    for X, wd, seed in rooted:
        q = random.Random(seed); foot = 209
        for v in range(LOW-1, foot+4):
            k = wd*(.9+max(0, (v-foot+12)/12)**2*.5)
            for i in range(int(X-1-k), int(X-1+k)+1): a[v, i % w] = 3
        for d in (-1, -.55, .5, 1.05):                                        # roots
            L = wd*q.uniform(1.5, 2.3)
            for k in range(int(L*2)):
                u = k/(L*2); Y = foot-7*(1-u)**2+u*4; z = max(.5, wd*.34*(1-u))
                for v in range(int(Y-z), int(Y+z)+1): a[v, int(X+d*(wd*.5+u*L)) % w] = 3
    r = random.Random(41)
    def bush(cx, cy, rx, ry, c, haze=0.0):
        """haze: how far up the mist in front of it comes."""
        for _ in range(int(rx*ry*2.2)):
            q, m = r.uniform(0, 6.283), math.sqrt(r.random())*1.05; X, Y = cx+math.cos(q)*m*rx, cy+math.sin(q)*m*ry
            for dx, dy in r.choice(LEAVES):
                v, i = min(h-1, int(Y+dy)), int(X+dx) % w
                if haze and (a[v, i] == 3 or (v-cy)/ry*.6+haze > b[v, i]): continue
                a[v, i] = c
    def twigs(cx, base, n, tall, c):
        for q in range(-(n//2), n//2+1):
            ang = q*.3+r.uniform(-.12, .12); px, py = cx+q*.6, base; L = r.uniform(.6, 1)*tall
            for m in range(int(L)):
                px += math.sin(ang); py -= math.cos(ang)*(1.1-m/L*1.3*abs(math.sin(ang))); a[int(py), int(px) % w] = c
                if c == 3 and m % 2: a[int(py)+1, int(px-1) % w] = c
    feet = [22, 97, 153, 190, 266, 328, 378]
    for X in feet+[60, 124, 226, 296, 352]:                                   # far brush, in low clumps round the feet of the trees
        for k in range(3): bush(X+r.uniform(-20, 20), r.uniform(184, 192), r.uniform(6, 13), r.uniform(2.5, 5), 1, .42)
        if r.random() < .6: twigs(X+r.uniform(-14, 14), r.uniform(186, 192), 3, 9, 1)
    for k in range(22): bush(r.uniform(0, w), r.uniform(195, 204), r.uniform(9, 20), r.uniform(4, 8), 1, .22)
    for k in range(16): bush(r.uniform(0, w), r.uniform(206, 213), r.uniform(12, 24), r.uniform(6, 11), 1)
    tall = noise(w, 8, 48, 8, 20)[0]*.7+noise(w, 8, 19, 8, 21)[0]*.3; tall = ((tall-tall.min())/(tall.max()-tall.min()))**1.4       # near brush: thickets in some places, almost nothing in others
    for k in range(60):
        X = r.uniform(0, w); t = tall[int(X)]; bush(X, 222-t*r.uniform(6, 25), r.uniform(5, 13)*(1.25-.5*t), r.uniform(3.5, 7), 3)
    for X in range(w): a[int(223-tall[X]*12):, X] = 3
    for k in range(34): X = r.uniform(0, w); twigs(X, 219-tall[int(X)]*20, 7 if k % 3 else 3, r.uniform(9, 15) if k % 3 else r.uniform(14, 21), 3)
    log(148, 207, 66, 3.8, 8, 3, 15, -.35); log(326, 205, 46, 3.2, -5, 3, 22, -.35)       # nearer, in the undergrowth
    for v in range(174, 206):                                                 # the veil. It is thickest where the trees meet the brush
        for i in range(w):
            if a[v, i] and (veil[v, i]-.64-abs(v-189)*.012)*9 > .12+.88*b[v, i]: a[v, i] = 2
    for X, Y, gap in ((306, EYES, 3),):                                        # one pair of eyes, on the line where the first colour is orange, so nothing else there can use it
        for i in range(-3, gap+4):
            for v in range(-3, 4):
                if math.hypot((i-gap/2)/(gap/2+3), v/3.2) < 1: a[Y+v, (X+i) % w] = 3       # something dark around them
        q = np.where(a[Y] == 1)[0]; a[Y, q] = np.where(a[Y-1, q] != 1, a[Y-1, q], np.where(q % 2, 2, 3))
        for i in (0, gap): a[Y, (X+i) % w] = 1
    return a

# ---- the sky: stars, a new moon and the tip of the sun -------------------------------------------------------------------------
# These are the two spare sprites. They stand still on the screen, behind both layers. Scrolling stops the chipset loading them, so the copper writes them, two words a line.
# Each sprite keeps what it was last given, so a star takes a few words where it starts and stops, and the lines between can be used for other stars.
CUT = 16                                                                      # the game leaves out this many lines at the top, and shows the other 224
MOON_X, MOON_Y, MOON_R = 100, 42, 21                                          # the middle of the moon, and its size. Only its lit edge is drawn
SUN_X, SUN_Y, SUN_R = 248, 155, 15.5                                          # the middle of the sun
SPR = lambda n, what: 0x140+n*8+{'pos': 0, 'low': 4, 'high': 6}[what]         # the high bitplane is DATB in the chip's own names, and the low one is DATA
STAR_LINES = [y for y in range(CUT+2, 112, 3) if not MOON_Y-MOON_R-4 <= y <= MOON_Y+MOON_R+2]
def moon_and_sun():
    """How they should look: 0 is clear, and 1 to 3 are orange, peach and cream. Both are stippled."""
    y, x = np.mgrid[0:240, 0:320]; b = np.tile(BAYER, (60, 80)); t = np.zeros((240, 320), int)
    u, v = x+.5-MOON_X, y+.5-MOON_Y; ang = math.atan2(SUN_Y-MOON_Y, SUN_X-MOON_X)*.8; edge = MOON_R-np.hypot(u, v)   # the light comes from where the sun is, turned up a little so that the foot of the moon isn't too wide
    thick = 6*np.maximum(0, np.cos(np.arctan2(v, u)-ang))**.8; lit = np.where(edge > 0, 1-edge/np.maximum(thick, .01), 0); lit[thick < .7] = 0
    m = lit > 0; t[m] = np.where(lit > .42+(b-.5)*.5, 3, np.where(lit > b*.55, 2, 0))[m]
    left = x < SUN_X; k = (y+left)//2; Y = k*2+1-left; b = BAYER[k % 4, x % 4]           # the sun's two halves change in turn, each every other line
    d = np.hypot(x+.5-SUN_X, Y-SUN_Y)/SUN_R; m = d < 1; t[m] = np.where(d < .74+(b-.5)*.55, 3, np.where(d < .97+(b-.5)*.12, 2, 1))[m]
    return np.array([0, 1, 3, 3])[t]                                                     # the middle colour is the beast's and brother's gold now, so the moon does without it
def fit(goal, sprites, start, lines, free, pos=None):
    """Chooses the copper's writes, at most free[y] of them on each line, so that the sprites come as close to the goal as they can. A sprite shows its last words again on a line
    where it isn't written, and carries them along when it is moved. Tries many ways at once, and keeps the best few hundred."""
    keys = [(n, q) for n in sprites for q in (('pos', 'high', 'low') if pos else ('high', 'low'))]; COST = np.array([[0, 5, 7, 9], [5, 0, 1.5, 3], [7, 1.5, 0, 1.6], [9, 3, 1.6, 0]])
    padded = np.pad(goal, ((0, 1), (32, 32))); bits = lambda row, k: int(sum(0x8000 >> i for i in range(16) if row[i] & k)); memo = {}
    def cost(y, n, st):
        q = (y, n, st)
        if q not in memo:
            X, hi, lo = st; got = np.zeros(padded.shape[1], int); i = np.arange(16); got[X+32:X+48] = (hi >> (15-i) & 1)*2+(lo >> (15-i) & 1)
            row = padded[y] if pos else np.where((np.arange(padded.shape[1]) >= X+32) & (np.arange(padded.shape[1]) < X+48), padded[y], 0); memo[q] = COST[row, got].sum()
        return memo[q]
    beam = {tuple((start[n], 0, 0) for n in sprites): (0, [])}
    for y in lines:
        new = {}
        for st, (c, log) in beam.items():
            options = [[(s, ())] for s in st]
            for k, (X, hi, lo) in enumerate(st):
                for X2 in (range(X-6, X+7, 2) if pos else (X,)):
                    for L in (y, y+1):
                        row = padded[L][X2+32:X2+48]; H, W = bits(row, 2), bits(row, 1)
                        for h in {hi, H}:
                            for w in {lo, W}:
                                o = ((X2, h, w), tuple(q for q, a, b in (('pos', X, X2), ('high', hi, h), ('low', lo, w)) if a != b))
                                if len(o[1]) <= free[y] and o not in options[k]: options[k].append(o)
            combos = [((o[0],), len(o[1]), [(sprites[0], q, o[0]) for q in o[1]]) for o in options[0]]
            for k in range(1, len(st)): combos = [(a+(o[0],), n+len(o[1]), l+[(sprites[k], q, o[0]) for q in o[1]]) for a, n, l in combos for o in options[k] if n+len(o[1]) <= free[y]]
            for s2, n, l in combos:
                c2 = c+sum(cost(y, sprites[k], s2[k]) for k in range(len(s2)))+n*.01
                if s2 not in new or c2 < new[s2][0]: new[s2] = (c2, log+[l])
        beam = dict(sorted(new.items(), key=lambda q: q[1][0])[:250])
    best, log = min(beam.values(), key=lambda q: q[0]); return best, log
SKY_CACHE = []
def heavens():
    """Two copper writes (register, value) for each line of the screen, the picture they make, and for each star that can twinkle its line and its 16 pixels.
    Colours 1 to 3 are the last three of the heroine's: orange, peach and cream."""
    if SKY_CACHE: return SKY_CACHE[0]
    rng = random.Random(23); out = [[] for _ in range(240)]; stars = []; pos = lambda x: (x+128) >> 1; goal = moon_and_sun()
    for k, y in enumerate(STAR_LINES):                                        # a star: placed the line before, drawn, then cleared
        x = 2*rng.randrange(4, 146); bits = 0x8000 >> rng.randrange(16)
        if rng.random() < .3: bits |= 0x8000 >> rng.randrange(16)
        out[y-1].append((SPR(6, 'pos'), pos(x))); out[y] = [(SPR(6, 'high'), bits), (SPR(6, 'low'), bits)]; out[y+1] = [(SPR(6, 'high'), 0), (SPR(6, 'low'), 0)]; stars.append((y, bits))
    top, end = MOON_Y-MOON_R, MOON_Y+MOON_R; rows = goal[top:end]; first = np.where(rows.any(1))[0][0]+top
    # A few faint stars beside the moon. Each takes one of the two writes on three lines
    beside = [(MOON_Y-13, 226), (MOON_Y-6, 34), (MOON_Y, 286), (MOON_Y+6, 172), (MOON_Y+13, 20)]; taken = {}
    for y, x in beside: taken[y-1] = (SPR(6, 'pos'), pos(x)); taken[y] = (SPR(6, 'high'), 0x0100); taken[y+1] = (SPR(6, 'high'), 0)
    only = goal.copy(); only[end+2:] = 0; x0 = int(np.where(only[first])[0].mean())//2*2-8; lines = range(first, end+2); free = {y: 2-(y in taken) for y in lines}
    out[first-1].append((SPR(7, 'pos'), pos(x0))); _, log = fit(only, [7], {7: x0}, lines, free, True)
    for y, l in zip(lines, log): out[y] = [(SPR(n, q), {'pos': pos(st[0]), 'high': st[1], 'low': st[2]}[q]) for n, q, st in l]+([taken[y]] if y in taken else [])
    top = int(SUN_Y-SUN_R); out[top-1] = [(SPR(6, 'pos'), pos(SUN_X-16)), (SPR(7, 'pos'), pos(SUN_X))]; lines = range(top, 164)   # below this the mist always hides it
    only = goal.copy(); only[:top] = 0; _, log = fit(only, [6, 7], {6: SUN_X-16, 7: SUN_X}, lines, {y: 2 for y in lines})
    for y, l in zip(lines, log): out[y] = [(SPR(n, q), {'high': st[1], 'low': st[2]}[q]) for n, q, st in l]
    out[164] = [(SPR(6, 'high'), 0), (SPR(7, 'high'), 0)]; out[165] = [(SPR(6, 'low'), 0), (SPR(7, 'low'), 0)]
    for q in out: q.sort(key=lambda w: (w[0] & 7) == 4)                       # the low word goes last, because it switches the sprite on
    assert all(len(q) <= 2 for q in out); pic = np.zeros((240, 320), int); reg = {}
    for y in range(240):
        out[y] += [(0x1fe, 0)]*(2-len(out[y])); reg.update(out[y])
        for n in (7, 6):
            for i in range(16):
                X = (reg.get(SPR(n, 'pos'), 0) << 1)-128+i; c = (reg.get(SPR(n, 'high'), 0) << i & 0x8000)//0x4000+(reg.get(SPR(n, 'low'), 0) << i & 0x8000)//0x8000
                if c and 0 <= X < 320: pic[y, X] = c
    SKY_CACHE.append((out, pic, stars)); return SKY_CACHE[0]

# ---- woodcutters' things, for the end of the forest --------------------------------------------------------------------------
def stump(pic, x0, w, h, seed):
    """A sawn stump, with its roots still in the ground. A low one she can walk past. A tall one is in her way."""
    c = x0+w/2; y0 = GROUND-h; a = np.zeros_like(pic); tall = h > 20; r = w/2-(8 if tall else 5.5); f = 3.2 if tall else 2.3; g = GROUND; R = r+.6
    limbs = [((-.75, 15, 5.5), (-1.25, 5, 4), (-1.75, -3, 1.6)), ((.8, 13, 5.5), (1.25, 4, 4), (1.7, -3, 1.6)), ((-.25, 12, 5), (-.45, 3, 4.4), (-.7, -4, 2.6)), ((.35, 10, 5), (.5, 2, 4.2), (.8, -4, 2.4))]
    q = 1 if tall else .55
    grow(a, [([(c, g+6, r+1.5), (c-.5, g-h*.4, r+.1), (c, y0+f, r)], seed, .01, 0)]+[([(c+x*r, g-y*q, t*(.62+.38*q)) for x, y, t in p], seed+1+k, (.0, .05, -.03, .04)[k], 2) for k, p in enumerate(limbs)])
    a[:int(y0+f)] = 0; n = noise(64, 64, 5, 5, seed+9)
    for i in range(int(-R)-1, int(R)+2):                                       # under the rim the bark is in shadow, then it catches the light
        for j in range(4):
            Y, X = int(y0+f+f*math.sqrt(max(0, 1-(i/(R+1))**2)))+j, int(c)+i
            if a[Y, X] and j < 2 and (j == 0 or (X+Y) % 2): a[Y, X] = INK if i < R*.4 else DARK
    for Y in range(int(y0+f), g+3):                                            # moss on the side away from the light, thickest low down
        for X in range(int(x0)-4, int(x0+w*.62)):
            if a[Y, X] and n[Y % 64, X % 64]+.34*(Y-y0)/h-.5*max(0, (X-x0)/w-.12) > .92: a[Y, X] = LEAF if BAYER[Y % 4, X % 4] < .6 else DARK
    pic[a > 0] = a[a > 0]
    for i in range(int(-R), int(R)+1):                                        # the cut top, a flat oval with its rings, off centre
        for j in range(int(2*f)+2):
            u, v = (i+.5)/R, (j+.5-f)/f; d = math.hypot(u, v)
            if d > 1.04: continue
            e = math.hypot(u-.16*(1-d), v+.1*(1-d)); ring = (e*(6.2 if tall else 4.4)+.25*(n[(j*5) % 64, (i*2) % 64]-.5)) % 1; B = BAYER[(y0+j) % 4, (int(c)+i) % 4]; light = .56+.26*u-.16*v
            k = TAN if light+(B-.5)*.4 > .50 else WOOD
            if d > .86: k = (TAN if v < -.5 or u > .45 else WOOD) if d < 1 else DARK                 # the bark around it
            elif ring < .34: k = WOOD if light > .5 else DARK
            if e < .13 or (tall and .1 < u < .75 and abs(v-.55*u) < .16) or (-.8 < u < -.25 and abs(v+.3*u) < (.14 if tall else .2)): k = INK if e < .13 or B < .7 else WOOD
            pic[y0+j, int(c)+i] = k
    if tall:
        for k, (X, Y) in enumerate(((int(c+r*.45), g-15), (int(c+r*.62), g-11))):   # two shelves of fungus
            for i in range(-3, 4):
                pic[Y, X+i] = LIT if abs(i) < 3 else DARK
                if abs(i) < 3: pic[Y+1, X+i] = DARK if i < 1 else LIT; pic[Y+2, X+i] = INK if (i+k) % 3 else DARK
        for i in range(17): X, Y = int(c-3-i*.8), int(y0-1-i*.75); pic[Y, X] = TAN if i % 4 else WOOD; pic[Y+1, X] = INK   # an axe, left in it
        for j in range(-4, 4):
            for i in range(-3, 3): pic[y0+j-1, int(c)-1+i-(j < 0)] = LIT if i == 2 else DARK if i > -1 else INK
def wall(pic, x0, x1, h):
    """An old field wall without mortar: great stones at the foot, smaller ones above, and flat slabs along the top. Moss has got into it."""
    y0 = GROUND-h; n1, n2 = noise(128, 64, 9, 7, 61), noise(128, 64, 4, 4, 62); S = []
    for y, high, ws in ((0, 7, (25, 21, 19, 31)), (7, 9, (13, 20, 15, 22, 11, 15)), (16, 16, (24, 9, 31, 13, 19))):
        x = 0
        for i, w in enumerate(ws):
            t = ((i*7+y) % 5-2)*.045; split = y == 16 and w < 14                # a gap that is filled with two small stones
            S += [(x+w/2, y+4.2, w/2, 4.6, t), (x+w/2, y+12.2, w/2, 4.2, -t)] if split else [(x+w/2, y+high/2+(.4 if y and i % 2 else 0), w/2, high/2, t)]; x += w
    for X in range(x1-x0):
        for Y in range(h):
            wx, wy = X+(n1[Y, X]-.5)*3.6, Y+(n1[Y+30, X]-.5)*2.6; D = []
            for k, (cx, cy, rx, ry, t) in enumerate(S): u, v = (wx+.5-cx)/rx, (wy+.5-cy)/ry; D.append(((abs(u)**3.4+abs(v)**3.4)**(1/3.4), k, u, v))
            D.sort(); d, k, u, v = D[0]; slab = k < 4; edge = (1-d)*min(S[k][2], S[k][3])
            if Y == 0 and n1[5, X] > .62 and not slab or (edge < .55 and D[1][0]-d < .5 and (edge > -.35 or (X+Y) % 2)) or (X in (0, x1-x0-1) and Y in (0, 1, h-1)): pic[y0+Y, x0+X] = 0 if Y == 0 and edge < .3 else INK; continue
            q = .47+S[k][4]+.17*u*abs(u)-.24*v*abs(v)-.10*Y/h+(n2[Y, X]-.5)*.40+(n1[Y, X]-.5)*.18
            if edge < 1.7: q += .30 if u-v*1.4 > .7 else -.22 if u-v*1.4 < -.7 else 0        # an edge towards the light, or away from it
            c = shade(q, X, Y)
            if edge <= .55: c = DARK
            if v < -.35 and Y > 5 and n1[(Y//2+17) % 64, (X+40) % 128] > .66 and edge > .55: c = LEAF if v < -.62 or (X+Y) % 2 else c
            pic[y0+Y, x0+X] = c
def fence(pic, x0, x1):
    """Split rails between leaning posts, in the same wood as the trees. One rail has snapped, and hangs to the ground. Passed, not climbed."""
    a = np.zeros_like(pic); g = GROUND; back = np.zeros_like(pic)
    def rail(pts, seed, glow=0.0): wood(a, [(x0+x, g-y, t) for x, y, t in pts], seed, glow)
    def post(X, top, lean, seed):
        b = np.zeros_like(pic); wood(b, [(X-lean*.1, g+3, 4.1), (X+lean*.4, g-top*.5, 3.7), (X+lean, g-top-2, 3.4)], seed, .03)
        for i in range(-6, 7):                                                # its top is split off at a slant
            P = int(X+lean)+i; e = g-top+int((3-i)*.6); b[:e, P] = 0
            if b[e, P]: b[e, P] = TAN; b[e+1, P] = TAN if i > -1 else WOOD
        m = b > 0; sh = np.roll(m, 2, 1) & ~m & (a > 0); a[sh & ((np.indices(a.shape).sum(0) % 2) == 0)] = INK   # its shadow on the rails
        a[m] = b[m]
    rail([(2, 24, 2.6), (14, 23.4, 3), (28, 22.4, 2.8), (42, 23, 2.5)], 31, .05); rail([(37, 22, 2.5), (48, 23.6, 2.9), (62, 26, 2.6)], 37, .05)
    rail([(1, 12, 2.6), (13, 12.6, 3), (27, 11, 2.8), (41, 11.6, 2.5)], 42, .02); rail([(38, 11, 2.7), (48, 6.5, 2.7), (60, 0, 2.1)], 45, .02)
    for X, top, lean, seed in ((x0+10, 33, 1.5, 51), (x0+37, 30, -2.5, 53), (x1-7, 34, 1.5, 56)): post(X, top, lean, seed)
    for x, y in ((2, 24), (1, 12)):                                            # sawn ends
        for j in range(-2, 2): a[g-y+j, x0+x-1] = TAN if j < 1 else WOOD
    a[:, :x0-2] = 0; a[:, x1:] = 0; pic[a > 0] = a[a > 0]
def shrine(pic, x0):
    """A wayside shrine: a box on a post, no taller than she is, with a candle in it, and the first sign of people. x0: a multiple of 16. The candle is all in the middle column, so only that has to be drawn again when it flickers."""
    a = np.zeros_like(pic); g = GROUND; C = x0+24; n = noise(64, 64, 5, 4, 77)
    for X, Y, rx, ry, t in ((C-6, g-1, 5, 3.4, -.06), (C+5, g-1, 5.5, 4, .06)):                                                              # stones around its foot
        for y in range(int(Y-ry), g+2):
            for x in range(int(X-rx), int(X+rx)+1):
                u, v = (x+.5-X)/rx, (y+.5-Y)/ry; d = math.hypot(u, v)
                if d < 1: a[y, x] = shade(.48+t+.24*u-.30*v+(n[(y+9) % 64, x % 64]-.5)*.3-(.3 if d > .8 and u-v < 0 else 0), x, y)
    wood(a, [(C-.5, g-1, 3.4), (C-.5, g-14, 3), (C, g-32, 3)], 71, .03)                                                                      # the post, and two braces
    wood(a, [(C-2, g-22, 1.5), (C-7, g-31, 1.5)], 72, -.04); wood(a, [(C+2, g-22, 1.5), (C+7, g-31, 1.5)], 73, .08)
    T, B, W2 = g-49, g-32, 9                                                                                                                 # the box: its top, its floor, and half its width
    flick = (0, 1, -1, 2)[POSE]; fx, fy = C-.5, B-7; arch = lambda x, y: abs(x+.5-C) < 5.2 and y < B-2 and (y >= B-9 or math.hypot(x+.5-C, y+.5-(B-9)) < 5.3)
    for y in range(T, B+1):
        for x in range(C-W2-2, C+W2+2):
            u = (x+.5-C)/W2; far = math.hypot(x+.5-fx, (y+.5-fy)*.9)
            if y >= B-1:                                                      # the sill, with light on it from above
                if y < B or abs(u) < 1: a[y, x] = FREE if abs(x+.5-fx) < 4 and y < B and (x+y) % 2 else TAN if y < B and u > -.6 else WOOD if y < B else INK
            elif abs(u) >= 1: continue
            elif arch(x, y):                                                  # inside: the light falls away from the flame
                v = 1.12-far/6.6+.05*flick+(BAYER[y % 4, x % 4]-.5)*.5; a[y, x] = FREE if v > .74 else WOOD if v > .34 else DARK if v > .16 else INK
            elif any(arch(x+i, y+j) for i, j in ((1, 0), (-1, 0), (0, 1))): a[y, x] = FREE if (x+y) % 2 and y > T+5 else TAN if u > 0 else WOOD        # its carved edge glows
            else: a[y, x] = INK if u < -.88 else TAN if u > .88 and y % 5 else WOOD if u > .1 or GRIT[y % 64, x % 64] < .45 else DARK
    a[B-5:B-2, C-1:C+1] = [WOOD, TAN]                                          # the candle, and its flame
    for j, (l, w) in enumerate({0: ((-1, 2), (-1, 2), (0, 1)), 1: ((-1, 2), (0, 2), (1, 1)), 2: ((-1, 2), (-2, 2), (-2, 1)), 3: ((-1, 2), (-1, 1))}[POSE]):
        for i in range(-1, w+1): a[B-6-j, C+l+i] = FREE
        for i in range(w): a[B-6-j, C+l+i] = TAN if j < 1 else FREE
    for y in range(T-11, T+4):                                                # the roof: two slopes of split shingles that hang over the sides, light on the right
        for x in range(C-15, C+15):
            u = x+.5-C; d = y-(T-10+abs(u)*.78)
            if not 0 <= d < 5 or abs(u) > 13: continue
            part = (abs(u)+int(d/2.5)*1.9+(u > 0)*1.3) % 4; v = (.62 if u > 0 else .38)+(n[y % 64, (x*2) % 64]-.5)*.4-(.32 if part < .9 else 0)
            a[y, x] = LIT if d < 1 and u > -9 else INK if d >= 4 else shade(v, x, y)
            if d < 2 and u < -3 and n[(y+20) % 64, (x+11) % 64] > .6: a[y, x] = LEAF                                                       # moss
    for k in range(3): a[T-11-k, C+k//2] = TAN; a[T-11-k, C-1-k//2] = WOOD       # the ends of the gable boards cross at the top
    pic[a > 0] = a[a > 0]
# ---- the sections -----------------------------------------------------------------------------------------------------------------
# Each is 256 wide, and starts and ends on open ground at the same height, so any can follow any. SOLID blocks her from every side, and LEDGE only holds her from above.
# ROOTS are solid, but her hands can't catch hold of them. THORNS block nobody: they slow her and her brother down until they are cut. A box is (left, right, top, bottom, kind), in pixels above GROUND.
LEDGE, SOLID, ROOTS, THORNS = 0, 1, 2, 3
class Section:
    def __init__(s, group, name, which, *rises):
        """which: the two strips of earth. rises: (first column, columns up, columns level, columns down, height) for where the ground is higher. It rises 4 or 8 pixels in each column."""
        s.group, s.name, s.pic, s.boxes = group, name, np.zeros((HGT, SEC), int), []; s.tufts = []; s.lawn = [None]*16; s.which = which; s.edges = [0]*17; s.bare = []; s.thorns = []
        for c, up, level, down, h in rises:
            for i in range(up+1): s.edges[c+i] = h*i//up
            for i in range(level+1): s.edges[c+up+i] = h
            for i in range(down+1): s.edges[c+up+level+i] = h*(down-i)//down
        s.high = surface(s.edges)
    def put(s, draw, x0, x1, *boxes):
        """Draws something that stands from x0 to x1, on the lowest ground under it, and adds its boxes."""
        h = int(s.high[x0+4:x1-4].min()); a = np.zeros_like(s.pic); draw(a); a[:HGT-h] = a[h:]; s.pic[a > 0] = a[a > 0]; s.boxes += [(l, r, t+h, b+h, k) for l, r, t, b, k in boxes]
    def tree(s, kind, *limbs, dx=0, head=0):                                  # limbs: (x, height, side, front, length). dx: a multiple of 16, so that trees of one kind share their tiles
        L = []
        for x, h, side, front, *n in limbs: n = n[0] if n else 56; x0, x1 = (x, x+n) if side > 0 else (x-n, x); L.append((x0-dx, x1-dx, GROUND-h, side, front)); s.boxes.append((x0, x1, h, h-8, LEDGE))
        a = np.zeros_like(s.pic); tree(a, kind, L, head); a = np.roll(a, dx, 1); s.pic[a > 0] = a[a > 0]
    def blocks(s, x0, x1): s.bare.append((x0, x1))
    def log(s, x0, x1): s.put(lambda a: fallen(a, x0, x1, GROUND-32), x0, x1, (x0, x1-4, 32, 0, SOLID)); s.blocks(x0, x1)
    def hollow(s, x0, x1): s.put(lambda a: hollow_log(a, x0, x1), x0, x1, (x0+2, x1+2, 35, 30, SOLID), (x0, x0+17, 78, 35, ROOTS)); s.blocks(x0, x1)
    def tunnel(s, x0, x1, h): s.put(lambda a: tunnel(a, x0, x1, h, 47), x0, x1, (x0+4, x1-4, h, 30, SOLID)); s.blocks(x0, x1)
    def rock(s, x0, w, h, seed): s.put(lambda a: rock(a, x0, w, h, seed), x0, x0+w, (x0+3, x0+w-3, h, 0, SOLID)); s.blocks(x0, x0+w)
    def stump(s, x0): s.put(lambda a: stump(a, x0, 32, 16, 61), x0, x0+32, (x0+4, x0+28, 16, 8, LEDGE))
    def tall_stump(s, x0): s.put(lambda a: stump(a, x0, 48, 32, 61), x0, x0+48, (x0+6, x0+42, 32, 0, SOLID)); s.blocks(x0, x0+48)
    def wall(s, x0, x1, h): s.put(lambda a: wall(a, x0, x1, h), x0, x1, (x0, x1, h, 0, SOLID)); s.blocks(x0, x1)
    def bramble(s, x0): h = int(s.high[x0]); s.thorns.append(x0); s.boxes.append((x0+5, x0+43, h+46, h, THORNS))
    def done(s, seed):
        """Lays the grass. It stops where something blocks her, and grows over the foot of everything else."""
        rng = random.Random(seed); bare = [any(x0 < c*16+13 and x1 > c*16+3 for x0, x1 in s.bare) for c in range(16)]; was = -1
        for c in range(16):
            rise = s.edges[c+1]-s.edges[c]; y = GROUND-max(s.edges[c], s.edges[c+1])
            if bare[c]: continue
            left, right = c > 0 and bare[c-1], c < 15 and bare[c+1]; k = rng.choice([q for q in range(6) if q != was]); was = k
            if rise: k = 14+SLOPES.index(rise)
            elif left and right: k = 2
            elif right: k = 6
            elif left: k = 7
            s.lawn[c] = (k, y)
        for x, what in s.tufts:
            c = x//16
            if all(s.lawn[c+i] and s.lawn[c+i][0] < 6 for i in (0, 1)):
                for i in (0, 1): s.lawn[c+i] = (8+what*2+i, s.lawn[c+i][1])
        for x in s.thorns:
            for i in range(3): s.lawn[x//16+i] = (BRAMBLE+i, GROUND-s.edges[x//16])
        ground(s.pic, s.which, s.high); return s
    def dressed(s, how=None):
        """The picture with its grass on, for looking at."""
        a = s.pic.copy()
        for c, g in enumerate(s.lawn):
            if g: up, art = grass(g[0], how[c] if how else 0); y = g[1]-up; q = a[y:y+art.shape[0], c*16:c*16+16]; q[art > 0] = art[art > 0]
        return a
OPENING, MIDDLE, CLOSING, CAVE = 0, 1, 2, 3                                    # the third of the stage they can turn up in. The cave has a place of its own
def sections():
    out = []
    def new(*a): out.append(Section(*a)); return out[-1]
    LONG, REEDS, FERN = 0, 1, 2
    s = new(OPENING, 'a fallen trunk to hop over', (0, 1)); s.tufts = [(64, FERN), (208, LONG)]; s.tree(0); s.tree(2); s.log(112, 192)
    s = new(OPENING, 'two limbs', (0, 3)); s.tufts = [(144, LONG), (16, REEDS)]; s.tree(0, (60, 64, 1, 1)); s.tree(1, (180, 96, -1, 0)); s.bramble(96)
    s = new(OPENING, 'a gentle rise', (2, 1), (2, 4, 5, 4, 16)); s.tufts = [(0, LONG), (224, FERN)]; s.tree(1); s.rock(112, 48, 32, 41)
    s = new(OPENING, 'a hollow log', (0, 3)); s.tufts = [(0, LONG), (64, REEDS), (224, LONG)]; s.tree(0); s.tree(1); s.hollow(80, 192)
    s = new(MIDDLE, 'steps of rock', (2, 3)); s.tufts = [(0, LONG), (192, REEDS), (224, FERN)]; s.tree(2); s.rock(32, 48, 32, 41); s.rock(144, 48, 32, 41); s.rock(77, 70, 64, 43)
    s = new(MIDDLE, 'boulders', (0, 1)); s.tufts = [(0, FERN), (224, LONG)]; s.tree(1, (204, 80, 1, 1, 40)); s.rock(32, 64, 48, 43); s.rock(112, 48, 32, 41)
    s = new(CAVE, 'a cave under two trees', (0, 3)); s.tufts = [(224, FERN)]; s.tree(0, (60, 96, 1, 1, 40)); s.tree(1, (180, 96, -1, 0), (204, 80, 1, 1, 40)); s.tunnel(96, 224, 56)   # where the long fight is, always between 'up in the branches' and 'the last big tree'
    s = new(MIDDLE, 'up in the branches', (2, 1)); s.tufts = [(64, LONG), (224, REEDS)]; s.tree(0, (60, 64, 1, 1)); s.tree(1, (180, 96, -1, 0), (204, 80, 1, 1, 40)); s.bramble(96)
    s = new(CLOSING, 'a felled tree', (0, 1)); s.tufts = [(0, LONG), (96, REEDS), (224, FERN)]; s.tree(2); s.tall_stump(32); s.log(128, 208)
    s = new(CLOSING, 'a wall and a fence', (2, 3)); s.tufts = [(16, REEDS), (224, LONG)]; fence(s.pic, 16, 80); s.tree(2); s.wall(80, 176, 32); s.bramble(192)
    s = new(CLOSING, 'the last big tree', (0, 1), (7, 2, 5, 2, 16)); s.tufts = [(0, LONG), (64, FERN)]; s.tree(0, (112, 64, 1, 1), (92, 80, -1, 0), dx=48); s.tall_stump(160)
    s = new(CLOSING, 'a wayside shrine', (2, 3), (9, 2, 2, 2, 16)); s.tufts = [(0, LONG), (224, REEDS)]; shrine(s.pic, 112); s.stump(176)
    for i, s in enumerate(out): s.done(i); fold(s.pic)
    return out
FOLD, FOLDED = [], {}
def fold(pic):
    """Uses one tile where two are the same but for a pixel or two, which saves about 25 of them. What it keeps is remembered, so that every pose gets the same one."""
    for x in range(0, SEC, 16):
        for y in range(0, HGT, 16):
            t = pic[y:y+16, x:x+16].astype(np.uint8); key = t.tobytes()
            if key not in FOLDED:
                off = (np.array(FOLD) != t).sum((1, 2)) if FOLD else np.array([99]); k = int(off.argmin())
                if off[k] > 2: FOLD.append(t.copy()); k = len(FOLD)-1
                FOLDED[key] = FOLD[k]
            pic[y:y+16, x:x+16] = FOLDED[key]
# ---- fog inside the earth, below the grass: wisps drawn by the heroine's six sprites, which are free down there ----
FOG_TOP, FOG_LINES, FOG_FRAMES, FOG_COLOURS = 234, 22, 4, ('a89', '867', '534')                   # below the lowest that her feet reach
FOG_BANDS = ((7, 6, 7), (4, 10, 6))                                                        # sprites 0 to 2 draw three wisps, one below the other, with an empty line between. So do 3 to 5
def fog():
    """For each frame and wisp, a picture 48 pixels wide: 0 is clear, then the light middle, the body and the thin edge. Their dither has no pattern, because two patterns that slide over each other make moire."""
    out = []
    for f in range(FOG_FRAMES):
        q = f*2*math.pi/FOG_FRAMES; row = []
        for g, hs in enumerate(FOG_BANDS):
            for b, h in enumerate(hs):
                i = g*3+b; a = np.zeros((h, 48), int); n = NOISE[i]; q2 = random.Random(640+i); S = []; N = 3 if h < 9 else 4
                for k in range(N):                                                          # each strand: its height, where it starts and ends, how it curls, and how thick it is
                    x0 = q2.uniform(0, 20); S.append(((k+.5)*h/N+q2.uniform(-.4, .4), x0, min(48, x0+q2.uniform(20, 38)), q2.uniform(.5, 1.5), q2.uniform(.13, .24), q2.uniform(0, 6), q2.uniform(.55, 1.0)))
                for y in range(h):
                    for x in range(48):
                        e = 0
                        for k, (cy, x0, x1, bend, turn, at, thick) in enumerate(S):
                            u = (x+.5-x0)/(x1-x0)+.04*math.sin(q+k)
                            if 0 < u < 1:
                                c = cy+bend*math.sin(x*turn+at+.9*math.sin(q+k*2)); lump = n[(k*17+5) % 64, (x*2+round(6*math.cos(q+k))) % 64]
                                e = max(e, (4*u*(1-u))**.8*(.10+1.35*lump)*max(0, 1-((y+.5-c)/(1.5*thick))**2))
                        t = SCATTER[y+i*9, x]
                        if e > .10+.34*t: a[y, x] = 1 if e > .62+.5*t else 2 if e > .30+.45*t else 3
                row.append(a)
        out.append(row)
    return out
NOISE = [noise(64, 64, 10, 3, 540+i) for i in range(6)]
def fog_picture(f, x0=(0, 150, 290, 80, 215, 20), period=(384, 368, 400, 376, 392, 408)):
    a = np.zeros((FOG_LINES, 420), int); i = 0
    for hs in FOG_BANDS:
        y = 0
        for h in hs: a[y:y+h, x0[i]:x0[i]+48] = np.where(fog()[f][i], fog()[f][i], a[y:y+h, x0[i]:x0[i]+48]); y += h+1; i += 1
    return a[:, :320]
def moving():
    """The sections, drawn in each of the poses."""
    global POSE
    out = []
    for POSE in range(POSES): out.append(sections())
    POSE = 0; return out
def tiles(pic):
    """The picture as 16x16 tiles, column by column."""
    return [pic[y:y+16, x:x+16].astype(np.uint8).tobytes() for x in range(0, pic.shape[1], 16) for y in range(0, pic.shape[0], 16)]
CANDLES = {('a wayside shrine', 8)}                                           # the section and the column with a candle, whose low tiles may move too
def cells():
    """For each section, the tiles that move: (column, row, the tile in each pose). The grass isn't in the tiles, and moves by itself."""
    all = moving(); sections_names = [s.name for s in all[0]]; P = [[tiles(s.pic) for s in p] for p in all]; out = [[(k//16, k % 16, [p[i][k] for p in P]) for k in range(256) if len({p[i][k] for p in P}) > 1] for i in range(len(P[0]))]
    return [[q for q in s if q[1] < 8 or (sections_names[i], q[0]) in CANDLES] for i, s in enumerate(out)]
if __name__ == '__main__':
    S = sections(); seen = {}
    for s in S: n = len(seen); [seen.setdefault(t, len(seen)) for t in tiles(s.pic)]; print(f'{s.name:28} {len(seen)-n:4} new tiles')
    print(len(seen), 'tiles in all'); _, col = front_lines(); rows = []
    b = np.array([SKY, BACK_A, BACK_B, BACK_C])*17; q = np.clip(np.arange(HGT)-8, 0, BACK_H-1); far = b[back()[q][:, 60:60+SEC], q[:, None]]
    for g in range(3):
        img = np.concatenate([np.where(s.dressed()[..., None] > 0, col[np.arange(HGT)[:, None], s.dressed()], far) for s in S if (1 if s.group == CAVE else s.group) == g], 1); rows.append(img)
    Image.fromarray(np.concatenate(rows).astype(np.uint8)).resize((2048, 1536), Image.NEAREST).save(os.path.join(OUT, 'sections-x2.png'))
