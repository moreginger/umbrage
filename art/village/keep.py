"""The tower, after Tim's picture: great stones, a frieze of a bell procession, the archway, and the lamp on a stone of the building."""
from tall import *
from PIL import Image, ImageDraw
TW = 512; SPRING = 30; CX = 240                                               # the way in is four columns wide, round CX
LEDGE1, PANEL, LEDGE2 = 64, 80, 160                                           # heights: the lower ledge, the frieze on top of it, and the upper ledge
Yy, Xx = np.mgrid[:HGT, :TW]; FINE = np.tile(GRIT, (4, 8)); HERE = os.path.dirname(os.path.abspath(__file__))
def field(sx, sy, seed): return noise(128, 256, sx, sy, seed)[:, np.arange(TW) % 128]
G1, G2, G3, G4 = field(3, 3, 501), field(9, 6, 502), field(24, 15, 503), field(5, 2, 504)
def poly(pts):
    k = 4; im = Image.new('L', (TW*k, HGT*k)); ImageDraw.Draw(im).polygon([(x*k, y*k) for x, y in pts], fill=255); return np.asarray(im.resize((TW, HGT), Image.BOX)) > 127
def shift(m, dx, dy): q = np.zeros_like(m); h, w = m.shape; q[max(0, dy):h+min(0, dy), max(0, dx):w+min(0, dx)] = m[max(0, -dy):h+min(0, -dy), max(0, -dx):w+min(0, -dx)]; return q
BAY = np.tile(BAYER, (HGT//4, TW//4))
def hewn(pic, m, seed, base=.5, roll=0, rub=True):
    """One dressed stone. Its edges are straight and its corners square. The light lies along its top and right in two steps, the shadow along its foot and left, its face darkens towards the lower left in an even dither, and the mason's chisel has left short slanting strokes, in rows."""
    r = random.Random(seed); ys, xs = np.where(m); pic[m] = SLATE
    if not len(ys): return
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); w, h = x1-x0+1, y1-y0+1; inn = [shift(m, *d) for d in ((0, 1), (-1, 0), (0, -1), (1, 0))]; up, right, down, left = [m & ~q for q in inn]
    up2, right2, down2, left2 = [m & ~shift(m, *d) for d in ((0, 2), (-2, 0), (0, -2), (2, 0))]; fx, fy = (Xx-x0)/max(1, w-1), (Yy-y0)/max(1, h-1)
    G = lambda f, a=0: np.roll(f, (seed*13+a, seed*29+roll+a), (0, 1)); g2, g3, g4 = G(G2), G(G3), G(G4, 9); grain = .45*BAY+.55*np.roll(FINE, (seed*7 % 64, (seed*11+roll) % 64), (0, 1)); ax, ay, off = r.uniform(.2, .75), r.uniform(.35, .95), r.uniform(.50, .74)
    dark = ax*(1-fx)+ay*fy-off-(base-.5)*1.3+1.15*(g3-.5)+.45*(g2-.5); pic[m & (dark*1.35 > grain+.06)] = DARK; lit = r.uniform(.5, .9)*fx+.5*(1-fy)-1.10+(base-.5)*1.1+.9*(.5-g3)+.4*(g4-.5); pic[m & (lit*1.7 > grain+.06)] = ASH
    if w > 13 and h > 9:                                                      # where the chisel slipped: a few strokes, each its own length and lean, mostly in one part of the stone
        cx_, cy_ = r.uniform(x0+6, x1-6), r.uniform(y0+5, y1-5)
        for _ in range(r.choice((0, 1, 2, 2, 3, 4)) if w > 20 else r.choice((0, 0, 1, 2))):
            X, Y = int(np.clip(r.gauss(cx_, w*.20), x0+4, x1-6)), int(np.clip(r.gauss(cy_, h*.22), y0+4, y1-4)); L_ = r.choice((1, 2, 2, 3, 5)); step = r.choice((1, 1, 2)); up_ = r.choice((-1, -1, -1, 0, 1))
            for k in range(L_):
                a, b = Y+up_*(k//step), X+k
                if m[a, b] and m[a+1, b]: pic[a, b] = DARK; pic[a+1, b] = ASH if r.random() < .4 else pic[a+1, b]
        if r.random() < .4: X, Y = r.randrange(x0+5, x1-5), r.randrange(y0+4, y1-4); pic[Y, X:X+2] = INK if r.random() < .3 else DARK; pic[Y+1, X+1] = ASH
    run = r.randrange(x0+3, max(x0+4, x1-6)); pic[up2 & ~up] = np.where((Xx > run) & (Xx < run+w*.45) | (Xx > x1-4), ASH, SLATE)[up2 & ~up]; pic[right2 & ~right & (fy < .45)] = ASH
    pic[down2 & ~down & ((fx < .62) | (Xx % 2 == 0) & (fx < .8))] = DARK; pic[left2 & ~left & (fy > .45)] = DARK; pic[left] = DARK; pic[down] = DARK; pic[up] = ASH; pic[right & (fy < .82)] = ASH; pic[right & (fy >= .82)] = SLATE
    if False:                                   # one corner knocked off, cleanly
        c = m & ((x1-Xx)+(Yy-y0) < 4); pic[c] = INK; e = m & ((x1-Xx)+(Yy-y0) == 4); pic[e] = ASH
def box(x0, x1, y0, y1): return (Xx >= x0) & (Xx < x1) & (Yy >= y0) & (Yy < y1)
# three courses, 64 high together, that come again every 192 across. From the bottom: height, and where its stones start. A pair is one stone on top of another
COURSES = ((22, (0, 54, 82, 104, 152, 170)), (20, (18, 66, 94, 140)), (22, (4, 52, 86, 132, 164)))
GAP = 153, 170, g-22                                                          # the narrow stone that is missing by the gate: left, right, top
def ashlar(x0, x1, top):
    """The wall, 64 high, down from line top."""
    q = np.full((HGT, TW), INK); y = top+64
    for n, (h, xs) in enumerate(COURSES):
        for k, X in enumerate(xs):
            w = (xs[k+1] if k+1 < len(xs) else xs[0]+192)-X; sd = 20*n+k+203
            for p in range(-192, TW, 192):
                X0, X1 = X+p, X+p+w
                if X1 <= 0 or X0 >= TW: continue
                b = (.50, .58, .44, .54, .62)[(k*2+n*3) % 5]; roll = p+(top*0)
                parts = [(X0, X1, 0, h)]
                for t, (a, c, u, e) in enumerate(parts): hewn(q, box(a+1, c, y-h+u, y-h+e-1), sd+t*31, b-.05*t, roll)
        y -= h
    out = np.zeros_like(q); m = box(x0, x1, top, top+64); out[m] = q[m]; return out
def ledge(pic, x0, x1, top):
    """A course that stands out, cut with a moulding: a flat band, a groove, a round, and the shadow under it."""
    pic[box(x0, x1, top, top+16)] = INK; u = (Xx-5) % 128; joints = (0, 37, 61, 97)
    for y, c in enumerate((ASH, SLATE, SLATE, SLATE, DARK, INK, ASH, SLATE, SLATE, DARK)): pic[top+1+y, x0:x1] = c
    band = box(x0, x1, top+2, top+5); f = np.roll(G2, 31, 0); f = np.repeat(f[top+3:top+4], HGT, 0); pic[band & ((f-.60)*2 > FINE-(Yy-top-2)*-.15)] = ASH; pic[band & ((.42-f)*3 > FINE-(Yy-top-2)*.22)] = DARK
    low = box(x0, x1, top+8, top+10); pic[low & ((.62-f)*1.6 > FINE)] = DARK
    for a in joints: pic[box(x0, x1, top+1, top+11) & (u == a)] = INK; pic[box(x0, x1, top+2, top+5) & (u == (a-1) % 128)] = ASH; pic[box(x0, x1, top+2, top+10) & (u == a+1)] = DARK
    s = box(x0, x1, top+13, top+16); pic[s] = np.where(.5*BAY+.5*FINE < 1.0-.28*(Yy-top-13), DARK, SLATE)[s]
# ---- the carving, traced from Tim's picture and drawn out a little taller
TRACED = np.load(os.path.join(HERE, 'traced.npz'))['bearer']                   # in the street's colours, and nothing where it is as dark as the wall behind
def bearer(foot):
    """The bearer, once, from Tim's picture, 0 where the wall is. Inside his outline the picture's three tones run into each other in a dither."""
    a = np.zeros((HGT, TW), int); h, w = TRACED.shape; a[foot-h:foot, 100:100+w] = TRACED; q = a.copy(); body = (a == SLATE) | (a == ASH); g_ = .5*FINE+.5*BAY; near = np.zeros(a.shape); dim = np.zeros(a.shape)
    for d in range(1, 5): near = np.maximum(near, (np.roll(a, (0, -d), (0, 1)) == ASH)*(1-d/5.)); near = np.maximum(near, (np.roll(a, (d, 0), (0, 1)) == ASH)*(1-d/4.))
    for d in range(1, 5): p = np.roll(a, d, 1); dim = np.maximum(dim, ((p == INK) | (p == DARK) | (p == 0))*(1-d/5.))
    s_ = a == SLATE; q[s_ & (dim*.85+.25*(G2-.5) > g_)] = DARK; q[s_ & (near*.75+.25*(G2-.5) > g_)] = ASH; l_ = (a == ASH) & (G3 < .42) & (g_ < .35); q[l_] = SLATE; return q
def carving(pic, x0, x1, foot):
    yp = foot-int(round((440-200)/4.1)); man = bearer(foot)
    def pole(a, b):
        pic[yp-1, a:b] = INK
        for k, c in enumerate((ASH, SLATE, SLATE, DARK, INK)): pic[yp+k, a:b] = c
        n = np.roll(G2[yp], 40); w = np.zeros(TW, bool); w[a:b] = 1; pic[yp+1, w & (n > .60) & (Xx[0] % 2 == 0)] = ASH; pic[yp+2, w & (n < .52) & (FINE[yp] < .6)] = DARK
    for X in list(range(CX-32-48, x0-10, -48))+list(range(CX+32, x1, 48)):
        q = np.roll(man, X+10-100, 1); q[:, :max(0, X-4)] = 0; q[:, X+50:] = 0; q[(q == INK) & (Xx < X+17) & (Yy < yp+11)] = 0; m = q > 0; pic[m] = q[m]
    pole(x0, x1)
    for X in list(range(CX-32-48, x0-10, -48))+list(range(CX+32, x1, 48)):
        q = np.roll(man, X+10-100, 1); m = (q > 0) & (Yy >= yp-1) & (Yy < yp+6) & (Xx >= X+27) & (Xx < X+34) & ((q == ASH) | (q == SLATE)) & (Yy >= yp+1); pic[m] = q[m]      # his near shoulder and his hand are in front of it
    pic[box(x0, x1, yp+5, yp+7) & (pic == DARK) & (.5*FINE+.5*BAY < .9-.35*(Yy-yp-5))] = INK
    # the bell: every line of it is level and both sides are the same
    t = yp+13; Y = Yy-t; d = Xx+.5-CX; prof = np.interp(Y, (0, 1, 2, 4, 5, 6, 12, 18, 24, 25, 27, 28, 30, 31, 33, 36), (6, 8, 9, 10, 10, 11, 11.6, 12.5, 14, 15, 15, 16, 16, 17.5, 19, 19)); m = (Y >= 0) & (Y < 37) & (np.abs(d) < prof); u = d/np.maximum(prof, 1); g_ = .45*FINE+.55*BAY
    clap = (np.abs(d) < 3.6-(Y-37)*.5) & (Y >= 37) & (Y < 41); cast = np.zeros_like(m)
    for k in range(1, 4): cast |= shift(m | clap, -k, min(k, 2))
    pic[cast & ~m] = INK; c = np.full(m.shape, SLATE); c[(-u-.28)*1.9 > g_] = DARK; glint = 1-np.abs(u-.46)/.30; c[(glint > g_) & (u > 0)] = ASH; c[(u-.80)*4 > g_] = DARK; pic[m] = c[m]
    for y, tone_ in ((0, ASH), (4, DARK), (5, ASH), (24, DARK), (25, ASH), (27, DARK), (28, ASH), (30, DARK), (31, ASH), (35, DARK), (36, INK)): q = m & (Y == y); pic[q] = np.where((tone_ == ASH) & (u < -.45), SLATE, tone_)[q]
    e = m & ~shift(m, 1, 0); pic[e] = DARK; e = m & ~shift(m, -1, 0) & (Y > 0) & (Y < 35); pic[e] = SLATE; carve(pic, clap)
    strap = box(CX-3, CX+3, yp-3, t+1); pic[shift(strap, -1, 0) | shift(strap, 1, 0) | shift(strap, 0, -1)] = INK; pic[strap] = SLATE; pic[strap & (Xx == CX-3)] = DARK; pic[strap & (Xx == CX-2) & (g_ > .4)] = DARK; pic[strap & ((Xx == CX+2) | (Yy == yp-3))] = ASH; pic[box(CX-3, CX+3, t-1, t)] = DARK
def carve(pic, m): pic[m] = SLATE; pic[m & (~shift(m, 1, 0) | ~shift(m, 0, -1))] = DARK; pic[m & ~shift(m, -1, 0)] = ASH
def cut(pic, m, dark=.5, light=.8, marks=()):
    """A stone cut true, with sharp corners, but lit and marked by hand. dark, light: how far its shadow reaches in from the lower left, and its light from the upper right. marks: chisel strokes from its middle, as (x, y, length, slope), y upwards."""
    wide = shift(m, 1, 0) | m | shift(m, -1, 0); near = wide | shift(wide, 0, 1) | shift(wide, 0, -1); pic[near & ~DONE[0]] = INK; DONE[0] |= m; pic[m] = SLATE; ys, xs = np.where(m); cx, cy, R = xs.mean(), ys.mean(), math.sqrt(len(xs))/2
    s = (.62*(Xx-cx)-.78*(Yy-cy))/R; cool = m & (s < -dark-.35*(G3-.5)); warm = m & (s > light+.3*(G2-.5)); pic[cool] = DARK; pic[warm] = ASH
    a = m & ~cool & (shift(cool, 1, 0) | shift(cool, 0, -1)); b = m & ~cool & ~a & (shift(a, 1, 0) | shift(a, 0, -1)); pic[a & ((Xx+Yy) % 2 == 0) & (G4 > .30)] = DARK; pic[b & ((Xx+Yy) % 2 == 0) & (G4 > .55)] = DARK
    a = m & ~warm & ~cool & (shift(warm, -1, 0) | shift(warm, 0, 1)); pic[a & ((Xx+Yy) % 2 == 1) & (G4 < .6)] = ASH
    for x, y, l, sl in marks:
        for k in range(l):
            X, Y = int(round(cx))+x+k, int(round(cy))-y-int(round(k*sl))
            if m[Y, X]: pic[Y, X] = DARK
            if k == 0 and m[Y+1, X]: pic[Y+1, X] = ASH
    out = [~shift(m, *d) & m for d in ((-1, 0), (1, 0), (0, 1), (0, -1))]; r_, l_, t_, b_ = out                                            # its edges: right, left, top, bottom
    pic[(l_ | b_) & ~(t_ | r_)] = DARK; pic[(t_ | r_) & ~(l_ | b_)] = ASH; pic[t_ & l_] = SLATE; pic[r_ & b_] = SLATE
PARTS = {}                                                                    # the gate by itself, where it shows, and the archway without it
DONE = [np.zeros((HGT, TW), bool)]
LEAN = [(3, 1), (4, 3), (2, 3), (1, 4)]                                       # the joints of the arch, as steps across and up. They are as good as evenly spread, and each is a clean run of pixels
TOUCH = [                                                                     # how each stone is lit and marked, from the foot up: on the left, then on the right
 [(.42, .95, [(-3, 2, 3, 0)]), (.30, .85, [(1, -1, 2, 1), (-4, 3, 2, 0)]), (.40, .75, [(-1, 2, 3, 1)]), (.34, .90, [(2, 1, 2, 0)])],
 [(.62, .85, [(-1, 1, 3, 1), (3, -2, 2, 0)]), (.50, .95, [(0, 2, 2, 0)]), (.66, .80, [(-2, 0, 2, 1), (2, 3, 3, 0)]), (.48, .88, [(0, 1, 2, 1)])]]
FEET = [[(.55, .9, [(2, 1, 3, 0)]), (.40, .8, [(-3, 0, 2, 1)]), (.60, .95, [])], [(.50, .85, []), (.62, .9, [(-1, 1, 3, 1)]), (.45, .8, [(2, 0, 2, 0)])]]
def archway(pic, up):
    cy = g-SPRING; way = (np.abs(Xx+.5-CX) < 32) & (Yy < g) & ((Yy >= cy) | (np.hypot(Xx+.5-CX, Yy+.5-cy) < 32)); rad = np.hypot(Xx+.5-CX, Yy+.5-cy); DONE[0] = np.zeros((HGT, TW), bool)
    A = np.abs(Xx+.5-CX); B = cy-Yy+0.; side = Xx >= CX; ring = (np.hypot(A, B) >= 33) & (np.hypot(A, B) < 47.6) & (A < 47) & (B > 0); joint = np.zeros_like(ring); turn = np.zeros(ring.shape, int); I = np.floor(A)
    for x, y in LEAN: one = (np.round(I*y/x) == B) if x >= y else (np.round(B*x/y) == I); joint |= one | shift(one, 0, 1); turn += B*x > (I+.0)*y
    pic[(rad < 45) & (Yy <= cy) | (A < 34) & (Yy > cy) & (Yy < g)] = INK
    for n in (0, 1):
        for k, (a, b, c) in enumerate(FEET[n]): cut(pic, (side == n) & (A > 33) & (A < 47) & (Yy > cy+10*k) & (Yy < min(g, cy+10*k+10)), a, b, c)
        for k, (a, b, c) in enumerate(TOUCH[n]): cut(pic, ring & ~joint & (turn == k) & (side == n), a, b, c)
    cut(pic, (np.round(B/4) > I) & (B >= 30) & (B < 51), .62, .80, [(-5, 5, 4, 1), (2, 0, 3, 0), (5, 4, 2, 1), (-3, -3, 2, 0)])                      # the keystone goes on along the same joints, above and below the ring
    out = shift(DONE[0], -2, 1) | shift(DONE[0], -3, 2); pic[out & ~DONE[0] & ~way & (Yy < g) & (Xx < CX) & (pic != INK)] = DARK             # its shadow on the wall
    pic[way] = INK; d = np.where(Yy >= cy, 32-A, 32-rad); inside = way & (d < 4.5) & (Xx < CX-8); pic[inside] = DARK; pic[inside & (d < 2)] = SLATE      # the thickness of the wall, on the side that catches the light. Its joints carry on from the ones in front
    pic[inside & joint & (Yy < cy)] = INK; key = way & (A < 8) & (Yy >= cy-32) & (Yy < cy-27); pic[key] = DARK; pic[key & (Yy == cy-31)] = SLATE; pic[(A < 8) & (Yy == cy-32)] = INK
    for y in (cy, cy+10, cy+20): pic[y, CX-32:CX-28] = INK; pic[y+1, CX-32:CX-30] = ASH
    inner = way & (d >= 4.5); a = np.zeros_like(pic); foot = g-3-up
    for y in range(foot-14, 0, -19): a[max(0, y-1):y+5, CX-32:CX+32] = INK; a[y, CX-32:CX+32] = TAN; a[y+1:y+3, CX-32:CX+32] = WOOD; a[y+3, CX-32:CX+32] = DARK; a[y:y+3][(G4[y:y+3] > .70) & (Xx[y:y+3] > CX-32) & (Xx[y:y+3] < CX+32)] = DARK
    for n, x in enumerate((CX-23, CX-9, CX+5, CX+19)):
        a[:foot, x-1:x+6] = INK; a[:foot-3, x] = DARK; a[:foot-3, x+1:x+4] = WOOD; a[:foot-3, x+4] = TAN; m = (Xx >= x+1) & (Xx < x+5) & (Yy < foot-3) & (np.roll(noise(64, 256, 1, 9, 520)[:, np.arange(TW) % 64], n*7, 0) > .70); a[m] = DARK
        for j, (l, r_) in enumerate(((0, 5), (1, 4), (2, 3))): a[foot-3+j, x-1:x+6] = 0; a[foot-3+j, x+l:x+r_] = SLATE if j < 2 else ASH
        for y in range(foot-14, 0, -19): a[y+1, x+2] = ASH; a[y+2, x+2] = INK
    PARTS.update(gate=np.where(a > 0, a, INK), inner=inner, bare=pic.copy())
    pic[inner & (a > 0)] = a[inner & (a > 0)]
def missing(pic, x0, x1, top):
    """One narrow stone is gone from the bottom course: a clean gap, just wide enough for her brother. One sees the thickness of the wall on its left, and its worn sill."""
    m = box(x0, x1, top, g); pic[m] = INK; side = box(x0+1, x0+5, top+2, g) & (Yy-top > (Xx-x0-1)*.8); pic[side] = np.where((Xx+Yy) % 2 == 0, SLATE, DARK)[side]; pic[box(x0+5, x0+6, top+5, g-2)] = DARK
    sill = box(x0+3, x1, g-3, g) & (Xx-x0-3 >= (g-1-Yy)); pic[sill] = np.where(Yy == g-3, SLATE, DARK)[sill]; pic[box(x1-1, x1, top+1, g)] = INK
def corner(pic, x0):
    """The corner of the frieze. One long stone runs through it and out over the road, a second one under it is hollowed out to carry it, and the lamp hangs from the end."""
    Z = lambda h: g-h; pic[box(x0-1, x0+34, Z(LEDGE2), Z(PANEL))] = INK; h1 = 122; Q = lambda a, b, c, d, sd, v: hewn(pic, box(a, b, c, d), sd, v)
    hewn(pic, box(x0, x0+21, Z(160), Z(141)-1), 171, .54); hewn(pic, box(x0+22, x0+32, Z(160), Z(141)-1), 172, .46); hewn(pic, box(x0, x0+12, Z(141), Z(h1)-1), 173, .48); hewn(pic, box(x0+13, x0+32, Z(141), Z(h1)-1), 174, .60)
    arm = poly([(x0-31, Z(h1)+1), (x0-30, Z(h1)), (x0+22, Z(h1)), (x0+22, Z(h1-15)), (x0-28, Z(h1-15)), (x0-31, Z(h1-11))]); near = arm | shift(arm, 1, 0) | shift(arm, -1, 0) | shift(arm, 0, 1) | shift(arm, 0, -1); pic[near] = INK; hewn(pic, arm, 175, .62); worn(pic, arm, Z(h1)); pic[box(x0-29, x0+22, Z(h1)-1, Z(h1))] = ASH; hewn(pic, box(x0+23, x0+32, Z(h1), Z(h1-15)), 176, .5)
    t = Yy-Z(h1-16); under = (Yy >= Z(h1-16)) & (Yy < Z(83)) & (Xx < x0+17) & (Xx+.5 > x0-15+15*np.sqrt(np.clip(1-np.clip(1-t/22., 0, 1)**2, 0, 1))); near = under | shift(under, -1, 0) | shift(under, -1, 1) | shift(under, 0, 1); pic[near] = INK; hewn(pic, under, 177, .50)
    hewn(pic, box(x0+18, x0+32, Z(h1-16), Z(95)-1), 178, .58); hewn(pic, box(x0+18, x0+32, Z(95), Z(PANEL)-1), 179, .48)
    lx = x0-23; y = GLASS; top = Z(h1-15); pic[top-3:top, lx-1:lx+2] = [[INK, SLATE, INK], [SLATE, INK, ASH], [DARK, INK, SLATE]]; a = np.zeros((HGT, WID), int); lamp(a, 24, y, 60); a = a[y-9:y+9, 17:32]; m = a > 0; pic[y-9:y+9, lx-7:lx+8][m] = a[m]
    for q in range(top, y-8): pic[q, lx] = SLATE if q % 2 else INK
WALK = ((36, 197), (283, TW))                                                 # what juts out far enough to walk on, on both sides of the arch
def worn(pic, m, t):
    """The top of a stone that she can walk on. It catches the light: a bright edge, which then breaks up into dots further down."""
    pic[m & (Yy < t+2)] = ASH; d = .5*BAY+.5*FINE; pic[m & (Yy >= t+2) & (Yy < t+6) & (d > .10+.17*(Yy-t-2))] = ASH
def walkway(pic, a, b):
    """Broad flagstones on corbels, in the place of the lower course. Their top is as pale as the street, so that it reads as something to stand on."""
    Z = lambda h: g-h; t = Z(PANEL); q = ashlar(0, TW, Z(LEDGE1)); pic[box(a, b, t-4, t)] = np.where(.5*BAY+.5*FINE < .55, INK, DARK)[box(a, b, t-4, t)]
    s = box(max(a, 39), b, t, t+18); pic[box(a-1, 39, t, t+18)] = 0; pic[box(38, 39, t, t+18)] = INK; pic[s & (pic == ASH)] = SLATE; pic[s & (Yy < t+16)] = INK; dim = s & (Yy >= t+9) & (.45*BAY+.55*FINE > 1.25-(Yy-t-6)*.085); pic[dim] = DARK                       # the shadow under them
    for k, x in enumerate(range(a-(a % 32)-32, b, 32)):
        x += 10
        if x < a+2 or x+13 > b-2: continue
        for u, w, y0, y1, sd in ((0, 13, t+8, t+15, 230), (2, 9, t+15, t+21, 236)):
            m = box(x+u, x+u+w, y0, y1); pic[shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1) | shift(m, 0, -1)] = INK; hewn(pic, m, sd, .55)
        m = box(x+4, x+9, t+21, t+23); pic[shift(m, 1, 0) | shift(m, -1, 0) | shift(m, 0, 1)] = INK; pic[m] = DARK
    cuts = [x for p in range(-64, TW, 64) for x in (p+6, p+43) if a+9 < x < b-9]; ends = [a]+cuts+[b]
    pic[box(a-1, b+1, t-1, t+9)] = INK; pic[box(a, b, t-1, t)] = INK
    for k, (l, r) in enumerate(zip(ends, ends[1:])):
        m = box(l+(k > 0), r, t, t+7); hewn(pic, m, 240+(l % 64), .72); worn(pic, m, t); pic[m & (Yy == t+6)] = DARK
def tower2(up=0, x0=39, x1=TW):
    """x0: its left corner."""
    pic = np.zeros((HGT, TW), int); Z = lambda h: g-h; low = ashlar(x0, x1, Z(LEDGE1)); pic[low > 0] = low[low > 0]; n = Z(LEDGE2+16); high = np.roll(low, -(LEDGE1+LEDGE2+16-64), 0); pic[:n] = 0
    for t in (n-64, n-128): s = slice(max(0, t), max(0, t+64)); src = low[Z(64):g][64-(s.stop-s.start):]; pic[s] = src
    pic[Z(LEDGE2):Z(PANEL), x0:x1] = DARK; p = box(x0, x1, Z(LEDGE2), Z(PANEL)); pic[p & (G1 > .95) & (G2 > .5)] = INK; pic[p & (G1 < .05) & (G2 < .45)] = SLATE; pic[box(x0, x1, Z(LEDGE2), Z(LEDGE2)+3)] = INK; pic[box(x0, x1, Z(LEDGE2)+3, Z(LEDGE2)+6) & (FINE > .45)] = INK
    w = Z(PANEL)-4; pic[w-1, x0:x1] = INK; pic[w, x0:x1] = np.where(G1[w, x0:x1] > .25, ASH, SLATE); pic[w+1:w+3, x0:x1] = SLATE; pic[w+3, x0:x1] = INK; carving(pic, x0+33, x1, w)
    corner(pic, x0)
    for t in (Z(LEDGE2+16), Z(PANEL)): ledge(pic, x0-3, x1, t); pic[t:t+12, x0-4] = INK
    for a, b in WALK: walkway(pic, a, b)
    pic[(Xx == x0) & ((Yy < n) | (Yy >= Z(LEDGE1)))] = INK; archway(pic, up); missing(pic, *GAP); pic[g:] = 0
    pic = np.pad(pic, ((0, 0), (16, 0)))[:, :TW]; return pic
