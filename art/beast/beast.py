#!/usr/bin/env python3
"""Draws the beast: four designs, each as a jointed figure that is modelled, lit and then reduced to the front layer's seven colours.
Colour 2 is the beast's own: the copper gives it a different value on each line of the figure (GLOW)."""
import math, os
import numpy as np
INK, OWN, MID, LIT, DARK, WOOD, LEAF = range(1, 8); SUN = 9                       # SUN: light on an edge that faces up. The sprite makes some of it gold, and the rest is tan
S = 4; W, H, OX, OY = 136, 100, 68, 90
K = 1.; YY, XX = None, None
def size(k):
    """Everything is drawn k times as big, measured from the ground under the figure. Claws, teeth and eyes stay single pixels."""
    global K, XX, YY
    K = k; YY, XX = np.mgrid[0:H*S, 0:W*S].astype(float); XX = ((XX+.5)/S-OX)/k; YY = ((YY+.5)/S-OY)/k
size(1.)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+1/32
L = np.array([.30, -.86, .42]); L /= np.linalg.norm(L)
P = lambda *a: np.array(a, float)
def pol(a, r=1.): a = math.radians(a); return P(math.cos(a)*r, math.sin(a)*r)      # 0 ahead, 90 down
def blur(a, r):
    """Only works on the part that has something in it, which is much faster."""
    y, x = np.flatnonzero(a.any(1)), np.flatnonzero(a.any(0)); n = 4*max(1, int(round(r*S)))+2; out = np.zeros(a.shape)
    if len(y): q = slice(max(0, y[0]-n), y[-1]+n+1), slice(max(0, x[0]-n), x[-1]+n+1); out[q] = _blur(a[q], r)
    return out
def _blur(a, r):
    n = max(1, int(round(r*S)));
    for ax in (0, 1):
        for _ in range(2):
            q = np.pad(a, [(n+1, n) if i == ax else (0, 0) for i in (0, 1)]); c = q.cumsum(ax)
            a = (np.take(c, range(2*n+1, c.shape[ax]), ax)-np.take(c, range(0, c.shape[ax]-2*n-1), ax))/(2*n+1)
    return a
_t = np.random.RandomState(5).rand(256, 256)
def tex(u, v, seed=0):
    """Smooth noise at any place."""
    u = u+seed*37.7; v = v+seed*11.3; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u-iu, v-iv; fu = fu*fu*(3-2*fu); fv = fv*fv*(3-2*fv)
    g = lambda a, b: _t[(iu+a) % 256, (iv+b) % 256]
    return (g(0, 0)*(1-fu)+g(1, 0)*fu)*(1-fv)+(g(0, 1)*(1-fu)+g(1, 1)*fu)*fv
def ik(a, b, l1, l2, bend):
    d = b-a; n = max(1e-6, np.hypot(*d)); m = min(n, l1+l2-.05); m = max(m, abs(l1-l2)+.05); b = a+d/n*m; k = (l1*l1-l2*l2+m*m)/(2*m); h = math.sqrt(max(0, l1*l1-k*k)); u = d/n
    return a+u*k+P(-u[1], u[0])*h*bend, b
def curve(pts, n=5):
    """A smooth line through the points."""
    q = [2*np.array(pts[0])-np.array(pts[1])]+[np.array(p, float) for p in pts]+[2*np.array(pts[-1])-np.array(pts[-2])]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n): t = i/n; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[q[-2]]

COAT = [INK, INK, DARK, DARK, MID, LIT]; FAR = [INK, INK, DARK, DARK]; HORN = [INK, WOOD, WOOD, OWN, OWN]; FARHORN = [INK, INK, WOOD]; BONE = [INK, DARK, MID, LIT, OWN, OWN]; GLOWING = [WOOD, OWN, OWN]
class Pic:
    def __init__(s, k=1.):
        size(k); s.k = k; s.behind = []; s.tone = np.zeros((H*S, W*S)); s.mat = np.zeros((H*S, W*S), int); s.ramps = [None]; s.rim = np.zeros((H*S, W*S), bool); s.dots = []
    def shape(s, chains):
        h = np.full((H*S, W*S), -1.); u = np.zeros_like(h); v = np.zeros_like(h)
        for pts, rad in chains:
            pts = [np.array(p, float) for p in pts]; rad = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(rad)), rad); at = 0
            for p, q, r0, r1 in zip(pts, pts[1:], rad, rad[1:]):
                d = q-p; n = max(1e-6, np.hypot(*d)); R = max(r0, r1)+1; x0, x1 = sorted((p[0], q[0])); y0, y1 = sorted((p[1], q[1]))
                i0, i1 = max(0, int(((x0-R)*K+OX)*S)), int(((x1+R)*K+OX)*S)+1; j0, j1 = max(0, int(((y0-R)*K+OY)*S)), int(((y1+R)*K+OY)*S)+1; X, Y = XX[j0:j1, i0:i1]-p[0], YY[j0:j1, i0:i1]-p[1]
                t = np.clip((X*d[0]+Y*d[1])/(n*n), 0, 1); r = r0+(r1-r0)*t; ex, ey = X-d[0]*t, Y-d[1]*t; g = r*r-ex*ex-ey*ey; z = np.where(g > 0, np.sqrt(np.maximum(g, 0)), -1)
                k = z > h[j0:j1, i0:i1]; h[j0:j1, i0:i1][k] = z[k]; u[j0:j1, i0:i1][k] = (at+t*n)[k]; v[j0:j1, i0:i1][k] = ((X*d[1]-Y*d[0])/n)[k]; at += n
        return h, u, v
    def poly(s, *polys):
        from PIL import Image, ImageDraw
        im = Image.new('L', (W*S, H*S)); g = ImageDraw.Draw(im)
        for p in polys: g.polygon([((q[0]*K+OX)*S, (q[1]*K+OY)*S) for q in p], fill=255)
        return np.asarray(im) > 0
    def lay(s, m, tone, ramp, shadow=.0, rim=False, reach=2.2):
        if shadow: s.tone -= shadow*np.clip(np.roll(blur(m.astype(float), reach), int(1.2*S), 0)*1.6, 0, 1)*(~m)
        if ramp not in s.ramps: s.ramps.append(ramp)
        s.tone[m] = np.broadcast_to(tone, m.shape)[m]; s.tone = np.maximum(s.tone, 0); s.mat[m] = s.ramps.index(ramp); s.rim[m] = rim
        if s.behind: s.behind = [q for q in s.behind if not s.covers(m, q[0])]
    def body(s, chains, ramp=COAT, soft=1.2, bias=0, gain=1., fur=.0, grain=(3.2, .9), slant=.5, seed=0, shadow=.25, rim=True, clip=None):
        """Rounded forms, blended together. fur: how much the hair shows. grain: how long and how wide the locks are."""
        h, u, v = s.shape(chains); m = h >= 0
        if clip is not None: m &= clip
        k = blur((h >= 0).astype(float), soft)+1e-6; z = blur(np.maximum(h, 0), soft)/k; gy, gx = np.gradient(z, 1/S/K); n = np.sqrt(gx*gx+gy*gy+1); lit = (-gx*L[0]-gy*L[1]+L[2])/n
        t = .30+.62*lit+bias
        if fur: a = tex((u+v*slant)/grain[0], (v-u*slant*.3)/grain[1], seed); b = tex(u/7, v/4, seed+3); t = t+fur*(a-.5)*1.5+fur*(b-.5)*.8
        s.lay(m, .42+(t-.42)*gain, ramp, shadow, rim); return m
    def locks(s, roots, ramp=COAT, tone=.3, seed=0, rim=True, shadow=.13, base=2.6, vary=.07):
        """Tufts: (where it grows, direction, length). Each curls a little and ends in a point."""
        r = np.random.RandomState(seed+9)
        for p, a, n in roots:
            b = r.uniform(-14, 22); q = p+pol(a, n*.5); e = q+pol(a+b, n*.5); c = curve([p, q, e], 3); h, u, v = s.shape([(c, [base*.8, base, base*.7, .2])]); m = h >= 0
            s.lay(m, tone+r.uniform(-vary, vary)+.30*(1-u/n)-.12-v*.09, ramp, shadow, rim, 1.4)
    def snap(s): return s.tone.copy(), s.mat.copy(), s.rim.copy()
    def cut(s, m, was=None):
        """A hole: what was there at the time of the snap shows again, or nothing at all."""
        for a, q in zip((s.tone, s.mat, s.rim), was or (0, 0, False)): a[m] = q[m] if was else q
    def dot(s, p, c): s.dots.append((p, c))
    def covers(s, m, p): i, j = int(math.floor(p[0]*s.k+OX))*S, int(math.floor(p[1]*s.k+OY))*S; return m[j:j+S, i:i+S].mean() > .4
    # s.behind: dots that whatever is drawn after them hides, such as the claws of the far hand
    def done(s, rim=1., soft=.75, seed=0):
        f = lambda a: a.reshape(H, S, W, S).mean((1, 3)); on = s.mat > 0; cov = f(on.astype(float)); a = np.zeros((H, W), int); full = cov > .46; t = f(np.where(on, s.tone, 0))/np.maximum(cov, 1e-6)
        votes = np.stack([f((s.mat == k).astype(float)) for k in range(len(s.ramps))]); votes[0] = 0; m = votes.argmax(0); edge = f(s.rim.astype(float)) > .4
        for k, ramp in enumerate(s.ramps):
            if k:
                z = np.clip(t, 0, .999)*len(ramp)-.5; lo = np.floor(z); fr = np.clip((z-lo-.5)/soft+.5, 0, 1); i = np.clip(lo+(fr > np.tile(BAYER, (H//4, W//4))), 0, len(ramp)-1).astype(int); q = full & (m == k); a[q] = np.array(ramp)[i][q]
        up = np.zeros_like(full); up[1:] = full[:-1]; top = full & ~up & edge
        y, x = np.mgrid[0:H, 0:W]; keep = tex(x/3.1, y/9, 7+seed) < rim; a[top & keep] = getattr(s, 'edge', OWN)                      # the light along its upper edges
        q = np.pad(full, 1); side = full & ~(q[2:, 1:-1] & q[1:-1, 2:] & q[1:-1, :-2]) & np.isin(a, (MID, LIT, DARK)) & ~np.isin(m, [k for k, z in enumerate(s.ramps) if z and OWN in z]); a[side] = INK      # dark at the sides and below, to part it from the rocks
        for p, c in s.behind+s.dots:
            i, j = int(math.floor(p[0]*K+OX)), int(math.floor(p[1]*K+OY)); a[j, i] = c if c != INK or a[j, i] else 0            # the dark between the teeth only shows on bone
        if getattr(s, 'edge', OWN) == SUN:                                                              # the sun: on whatever faces up, and two pixels deep where that is nearly level. Not on the far limbs, nor the bone, which is bright enough
            g = blur(np.kron(np.pad(full, 0).astype(float), np.ones((S, S))), 1.6)[S//2::S, S//2::S]; gy, gx = np.gradient(g); up = gy/(np.hypot(gx, gy)+1e-6); a[a == SUN] = MID
            dull = [k for k, z in enumerate(s.ramps) if not z or OWN in z or (len(z) < 5 and LEAF not in z)]; lit = full & ~np.isin(m, dull) & (g > .3)
            q = np.pad(full, 1); open_ = ~q[:-2, 1:-1] | ~q[1:-1, :-2] | ~q[1:-1, 2:]; one = lit & open_ & (up > .34); two = np.zeros_like(one); two[1:] = (one & (up > .7))[:-1]; a[two & lit] = MID; a[one] = SUN
            for p, c in s.dots:                                                                          # claws, eyes and teeth stay on top
                i, j = int(math.floor(p[0]*K+OX)), int(math.floor(p[1]*K+OY)); a[j, i] = c if c != INK or a[j, i] else 0
        return a

def gait(ph, stride, lift, duty=.62):
    """Where a foot is in its step: along, and up."""
    ph %= 1
    if ph < duty: return P(stride*(.5-ph/duty), 0)
    q = (ph-duty)/(1-duty); return P(stride*(-.5+q*q*(3-2*q)), -lift*math.sin(math.pi*q)**.8)

def paw(s, p, ramp, k, ang=0, far=False, claw=OWN, n=3, long=3.0, rim=True):
    d = pol(ang); s.body([([p-d*1.5*k, p+d*3.6*k], [2.8*k, 2.3*k])], ramp, .5, -.05, shadow=.15, rim=False)
    for i in range(n):
        o = p+d*(4.6-i*2.7)*k+pol(ang+90, 1.0*k); c = pol(ang+40, long*k); s.body([([o, o+pol(ang+14, long*.5*k), o+c], [.7, .6, .2])], [WOOD if far else claw], .2, .3, shadow=0, rim=False)

def hindleg(s, hip, foot, D, ramp, k, far):
    a = foot+P(-3.5, -9.5)*D.get('hock', 1); kn, a = ik(hip, a, D['thigh'], D['shin'], -1); g = -.02 if far else .03
    s.body([([hip, kn], [D['ham']*k, 5.0*k, 4.0*k]), ([kn, a], [4.2*k, 2.9*k, 2.3*k]), ([a, foot+P(0, -1.8)], [2.4*k, 2.3*k])], ramp, 1.0, g, fur=D['fur'], seed=2+far, rim=not far)
    if D['shag'] and not far: s.locks([(hip+(kn-hip)*t+P(-4.6+i*4.2, 1+i)*k, 116-i*6, 10) for i, t in ((0, .1), (0, .45), (1, .35), (1, .75), (0, .8))]+[(a+P(-1, -3), 112, 6.5)], ramp, .30, 20)
    paw(s, foot+P(.6, -2.2), ramp, k, 0, far, D['claw'])
def foreleg(s, sh, foot, D, ramp, k, far, ang=0, grab=False, bend=1):
    w = foot-pol(ang+(58 if grab else 82), 6.5); el, w = ik(sh, w, D['upper'], D['fore'], bend); g = -.02 if far else .03
    s.body([([sh, el], [D['arm']*k, 5.6*k, 4.1*k]), ([el, w], [4.3*k, 3.7*k, 2.7*k]), ([w, foot+pol(ang-90, 1.8)], [2.7*k, 2.6*k])], ramp, 1.0, g, fur=D['fur'], seed=4+far, rim=not far, shadow=.35)
    if D['shag'] and not far: s.locks([(el+(w-el)*t+P(-1.8, -2), 110, 9.5-t*4) for t in (.0, .3, .6)], ramp, .30, 30, base=2.3)
    paw(s, foot+pol(ang-90, 2.2), ramp, k*1.06, ang, far, D['claw'], long=D['nails'])

SEE_THROUGH = ()                                                                  # holes in the skull that show what is behind it, and aren't black: 'nose', 'eye'
SQUASH = [1.]                                                                      # how long the face looks: less when the head is turned towards us or away
def place(o, ang, k): c, n, z = math.cos(math.radians(ang)), math.sin(math.radians(ang)), SQUASH[0]; return lambda x, y: o+P((x*z if x > 0 else x)*c-y*n, (x*z if x > 0 else x)*n+y*c)*k
def horn(s, at, shape, rad, ramp, ridges=2.6, own=0., shadow=.3, deep=.30):
    c = curve([at(*p) for p in shape], 6); h, u, v = s.shape([(c, rad)]); m = h >= 0; z = np.maximum(h, 0); gy, gx = np.gradient(z, 1/S/K); n = np.sqrt(gx*gx+gy*gy+1); t = .32+.55*(-gx*L[0]-gy*L[1]+L[2])/n+own
    if ridges: t = t-deep*(np.cos((u+v*.35)*2*math.pi/ridges) > .35)
    s.lay(m, t, ramp, shadow, False)

def eye(s, at, x, y, wide=3):
    """The eye: a slit of its own colour in a dark hollow."""
    a, b = at(x, y), at(x+wide-1, y+.7)
    for d in ((-1, 0), (0, -1), (0, 1), (1, 0), (1, 1), (-1, -1)): s.dot(a+P(*d), INK); s.dot(b+P(*d), INK); s.dot((a+b)/2+P(*d), INK)
    for i in range(wide): s.dot(a+(b-a)*i/max(1, wide-1), OWN)
def fangs(s, pts, a, up, n):
    for q in pts: s.lay(s.poly([q+pol(a, -.85), q+pol(a, .85), q+pol(a+(-90 if up else 90), n)]), .95, [OWN], 0)
FACE = [INK, DARK, DARK, MID, LIT]
def head_goat(s, o, ang, jaw, D, far=False):
    """Bear's jaw, goat's brow: long, heavy and low."""
    k = D['head']; at = place(o, ang, k); j = place(at(-1, 2.6), ang+jaw, k)
    horn(s, lambda x, y: at(x+3.4, y-.4), D['horns'], [2.4, 2.1, 1.5, .4], FARHORN, shadow=.1)
    s.body([([j(1, 1.4), j(7, 2.8), j(14, 1.6)], [3.0, 2.2, 1.4])], FACE, .6, -.10, rim=False)
    s.lay(s.poly([at(1, 2.6), at(15.5, 3.4), j(13.6, .6), j(2, .2)]), 0, [INK], 0)
    fangs(s, [j(12.6, .9), j(8.8, 1.2)], ang+jaw, True, 3.0)
    s.body([([at(-3.4, -1), at(2.6, -.8)], [6.2, 5.4]), ([at(3, -.6), at(9.5, .9), at(15.6, 1.4)], [4.8, 3.6, 2.9])], FACE, .7, .07, fur=.12, grain=(3, .8), seed=8, shadow=.3, rim=False)
    s.body([([at(.5, -4.4), at(4, -3.6), at(7.6, -1.6)], [2.0, 1.8, 1.0])], FACE, .4, .16, shadow=.4, rim=False)              # brow
    s.body([([at(14.4, -.4), at(17, .4)], [1.9, 1.7])], [INK, INK, DARK], .4, 0, shadow=.1, rim=False)                         # nose
    s.lay(s.poly([at(5, 4.1), at(16.6, 3.7), at(16.4, 4.6), at(5, 5.2)]), 0, [INK], 0)
    fangs(s, [at(15, 3.8), at(11.2, 4.1), at(7.6, 4.2)], ang, False, 3.2)
    eye(s, at, 4.2, -.9)
    s.locks([(at(-4, -2), ang+168, 9*k)], FACE, .42, 41, base=1.9)
    s.locks([(at(1-i*3, 3.4), 102+i*9, 9) for i in range(3)], COAT, .30, 42)
    horn(s, at, D['horns'], [3.1, 2.8, 2.1, .5], HORN)
def head_skull(s, o, ang, jaw, D, far=False):
    """The bare skull of a goat, or something worn over the face."""
    k = D['head']; at = place(o, ang, k); j = place(at(-1, 3.2), ang+jaw, k)
    horn(s, lambda x, y: at(x+3, y-.2), D['horns'], [2.4, 2.1, 1.5, .4], FARHORN, 3.0, shadow=.1)
    if not D.get('bare'): s.body([([at(-8, 1), at(-2, 1)], D.get('nape', [6.6, 5.8]))], D.get('coat', COAT), 1, -.02, fur=.25, seed=6, rim=False)
    was = s.snap()
    s.body([([j(0, 1), j(5, 3.2), j(14, 1.6)], [2.8, 2.3, 1.4] if D.get('bare') else [2.2, 1.6, 1.1])], [INK, DARK, MID, LIT, LIT], .4, .0, rim=False)
    if not D.get('bare'): s.cut(s.poly([at(2, 3), at(15.5, 4.2), j(13.4, .6), j(2, .2)]), was)                      # the open mouth, which shows what is behind it
    for x in (12.4, 9.6): s.dot(j(x, .2), LIT)
    s.body([([at(-2.4, -1.6), at(3.4, -1.8)], [5.4, 5.0]), ([at(3, -1.0), at(9.5, .6), at(16.6, 2.6)], [4.6, 3.5, 2.2])], [DARK, MID, LIT, OWN, OWN, OWN], .6, .02, shadow=.4, rim=False)
    for name, hole in (('eye', [at(2.6, -2.8), at(6.6, -2.4), at(7.6, .2), at(5.4, 2.0), at(2.8, 1.0)]), ('nose', [at(12.4, .4), at(17.4, 1.7), at(16.6, 2.9), at(12.8, 1.9)])):
        s.cut(s.poly(hole)) if name in SEE_THROUGH else s.lay(s.poly(hole), 0, [INK], 0)
    for i in range(5): q = at(7.4+i*1.9, 3.9+i*.18); s.dot(q, OWN); s.dot(q+P(0, 1), LIT if i % 2 else INK)
    s.dot(at(4.9, -.6), OWN); s.dot(at(4.9, -.6)+P(1, 0), OWN)
    if not D.get('bare'): s.locks([(at(-3-i*2.5, 1+i*.4), 104+i*9, 11) for i in range(3)], D.get('coat', COAT), .30, 43)
    horn(s, at, D['horns'], [3.0, 2.8, 2.2, .6], HORN, 3.0, deep=.436)

def quad(D, walk=None, pose=None):
    """On four legs. walk: how far through a step, 0 to 1. pose: changes to the settings."""
    D = dict(D, **(pose or {})); s = Pic(); C = COAT; bob = P(0, 0); lift = lambda q: 0; feet = {k: P(*D[k]) for k in ('hn', 'hf', 'fn', 'ff')}; nod = 0
    if walk is not None:
        for k, ph in (('hn', 0), ('fn', .27), ('hf', .5), ('ff', .77)):
            if k[0] == 'f' and D.get('ngrab'): feet[k] = feet[k]+P(5, 1.5)*math.cos(2*math.pi*(walk+(.5 if k == 'fn' else 0))); continue
            feet[k] = P(D[k+'0'], 0)+gait(walk+ph, D['stride'], D['lift'])
        w = 2*math.pi*walk; bob = P(0, .9*math.cos(2*w)); lift = lambda q: 1.1*math.sin(w*2+q); nod = 2.2*math.sin(2*w+.6)
    sh = P(*D['sh'])+bob+P(0, lift(0)); hip = P(*D['hip'])+bob+P(0, lift(2.2)); hd = P(*D['hd'])+bob+P(0, nod*.5+lift(-.5)); g = D['gut']
    hindleg(s, hip+P(4, .5), feet['hf'], D, FAR, .92, True); foreleg(s, sh+P(4, 2), feet['ff'], D, FAR, .92, True, D.get('fa', 0), D.get('fgrab', False))
    mid = (sh+hip)/2+P(-1, D['sag'])
    back = [hip+P(-1, -1), mid, sh+P(-3, 0), sh+P(2, 1)]
    if D['spines']:
        for i in range(D['spines']): t = i/(D['spines']-1); p = hip*(1-t)+(sh+P(2, 0))*t+P(0, D['sag']*math.sin(t*3.1)-g[1]*(1-t)-g[2]*t+2.4); s.body([([p, p+pol(-128, D['spine'][0]+(D['spine'][1]-D['spine'][0])*t)], [2.0, .3])], [INK, DARK, MID], .3, -.1, shadow=0)
    s.body([(curve(back, 5), [g[0], g[1], g[2], g[3]])], C, 2.2, D['tone'], fur=D['fur'], grain=(4.2, 1.0), slant=.7, seed=1)
    if D['ribs']:
        for i in range(D['ribs']): x = hip+(sh-hip)*(.36+i*.115); h, u, v = s.shape([(curve([x+P(1, -4), x+P(3.4, 3), x+P(1.8, 9)], 4), [.5, .75, .4])]); m = (h >= 0) & (s.mat > 0); s.tone[m] -= .30; m2 = np.roll(m, -S, 1) & ~m & (s.mat > 0); s.tone[m2] += .13
    r = np.random.RandomState(3)
    if D['shag']:
        s.locks([(hip+(sh-hip)*t+P(0, D['sag']*math.sin(t*3.1)+g[1]*.55), 104+r.uniform(-10, 14), 10+3*t) for t in np.linspace(.12, .95, 7)], C, .22, 11)
        s.locks([(hip+(sh-hip)*t+P(-1, D['sag']*math.sin(t*3.1)-g[1]*.60), -188+r.uniform(-8, 8), 10) for t in np.linspace(.0, .66, 5)][::-1], C, .46, 12)
    hindleg(s, hip, feet['hn'], D, C, 1, False)
    nk = hd-pol(D['ha']+nod, 4)
    s.body([([sh+P(0, -1), (sh+nk)/2+P(0, -D['arch']), nk], [g[3]*.92, D['neck']+1.5, D['neck']])], C, 1.8, D['tone'], fur=D['fur']*1.2, grain=(4.2, 1.), seed=5, shadow=.2)
    if D['shag']:
        n = D['mane']
        for row, (dy, tn, ln) in enumerate(((.85, .22, 13), (.35, .28, 12.5), (-.15, .36, 12), (-.6, .47, 12))): s.locks([(sh+(nk-sh)*t+P(-1, dy*(g[3]*(1-t)+D['neck']*t)), (108 if row < 2 else 126 if row < 3 else 158)+r.uniform(-9, 9), ln*n) for t in np.linspace(-.3+row*.08, .9, 5)], C, tn, 50+row*7, base=3.0)
    D['face'](s, hd, D['ha']+nod, D['jaw'], D)
    foreleg(s, sh+P(-1, 2), feet['fn'], D, C, 1, False, D.get('na', 0), D.get('ngrab', False))
    if D['shag']: s.locks([(sh+P(-7+i*3.4, 0+abs(i-1.5)), 108, 12) for i in range(4)], C, .40, 81, base=2.9)
    if D.get('cracks'):
        for q in D['cracks']:
            a, b = (hip, sh); pts = [a+(b-a)*x+P(0, y) for x, y in q]; h, u, v = s.shape([(pts, [.35, .8, .35])]); m = (h >= 0) & (s.mat > 0); s.lay(m, .9, [OWN], .22, True, 1.0)
    return s.done(D['rim'])

BASE = dict(sh=(10, -40), hip=(-19, -32), hd=(28, -34), ha=12, jaw=16, gut=(9, 8.8, 12, 13), sag=1.5, arch=2, neck=7.2, thigh=16, shin=14, ham=8.6, upper=17, fore=16, arm=7.6, nails=3.4, fur=.22, shag=True, mane=1., spines=0, spine=(5, 9), ribs=0, tone=-.03, rim=.8, claw=OWN,
 hn=(-20, 0), hf=(-9, 0), fn=(10, 0), ff=(22, 0), hn0=-18, hf0=-14, fn0=13, ff0=17, stride=17, lift=6, head=1.12, face=head_goat, horns=((-1, -4), (-3.5, -10), (-10, -14.5), (-18, -13), (-22, -8)))
DESIGNS = {
 'old goat': dict(BASE),
 'skull': dict(BASE, sh=(9, -44), hip=(-19, -37), hd=(26, -41), ha=26, gut=(6.2, 5.6, 8.0, 9.2), sag=-1.0, ham=6.4, arm=6.0, thigh=17, shin=15, upper=19, fore=18, neck=5.6, arch=3.5, ribs=4, head=1.3, face=head_skull, fur=.18, mane=.95, horns=((-1, -4), (-5, -10), (-12, -11), (-15, -5), (-11, -1.5), (-8, -4)), rim=.35),
 'upright': dict(BASE, sh=(5, -51), hip=(-7, -30), hd=(17, -51), ha=24, jaw=14, gut=(7.5, 7.6, 10, 11.5), sag=0, arch=1, thigh=15, shin=13, upper=18, fore=17, neck=7, nails=5.2, na=38, ngrab=True, fa=20, fgrab=True, fn=(19, -22), ff=(27, -29), hn=(-10, 0), hf=(5, 0), horns=((-1, -4), (-3, -9), (-9, -13), (-16, -11), (-20, -5)),
   hn0=-3, hf0=0, stride=19),
 'burnt': dict(BASE, sh=(9, -38), hip=(-20, -33), hd=(26, -34), ha=8, jaw=14, gut=(8, 7, 10, 12), sag=0, shag=False, spines=7, spine=(4, 9), ribs=4, fur=.12, rim=.25, horns=((-1, -4), (-4, -10), (-10, -13), (-15, -12)),
   cracks=[((.55, -9), (.62, -4), (.56, 1), (.66, 6)), ((.62, -4), (.74, -3), (.80, 2)), ((.2, -7), (.27, -2), (.2, 3)), ((.27, -2), (.38, 0), (.42, 5)), ((.92, -8), (1.02, -3), (.95, 3), (1.06, 8)), ((1.02, -3), (1.14, -2))]),
}
# what the copper gives colour 2 on each line, by height above the ground
GLOW = {
 'old goat': ((-66, 'fc7'), (-52, 'fa5'), (-44, 'f94'), (-34, 'fb5'), (-26, 'd85'), (-20, 'a65'), (-8, 'ba8'), (0, 'dca')),
 'skull': ((-66, 'cba'), (-54, 'dcb'), (-44, 'eed'), (-36, 'ddc'), (-28, 'bba'), (-14, '998'), (0, 'cba')),
 'upright': ((-72, 'fd8'), (-60, 'fb6'), (-50, 'f94'), (-40, 'e74'), (-26, 'b65'), (-8, 'ba8'), (0, 'dca')),
 'burnt': ((-66, 'a75'), (-52, 'c74'), (-46, 'f92'), (-36, 'f71'), (-26, 'e40'), (-14, 'b31'), (0, 'a86')),
}

# an attack: it gathers itself, rears, and brings a paw down. Each pose is what changes, measured from how it stands
ATTACK = [(3, dict(sh=(-4, 3), hd=(-6, 5), ha=8, jaw=-6, hip=(-1, 2))), (5, dict(sh=(-5, -7), hd=(-9, -12), ha=-22, jaw=18, fn=(24, -25), na=-15)), (2, dict(sh=(3, -3), hd=(2, -5), ha=-6, jaw=20, fn=(28, -22), na=20)),
          (5, dict(sh=(5, 3), hd=(5, 4), ha=6, jaw=14, fn=(25, -5), na=45)), (4, dict(sh=(2, 3), hd=(2, 5), ha=8, jaw=0, fn=(16, 0)))]
def strike(D, i):
    q = dict(ATTACK[i][1]); air = i in (1, 2, 3); o = {}
    for k, v in q.items():
        if D.get('ngrab') and k == 'fn': v = ((-8, -30), (18, -14), (14, 10), (6, 4))[i-1]
        if D.get('ngrab') and k == 'sh': v = (v[0], v[1]*.5)
        o[k] = tuple(a+b for a, b in zip(D[k], v)) if isinstance(v, tuple) else D.get(k, 0)+v
    if air: o['ngrab'] = True
    return quad(D, pose=o)
