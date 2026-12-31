#!/usr/bin/env python3
"""How the heroine is drawn: a skeleton, her body, clothes, hair, head and weapons, and the older half of her poses, ANIMS. heroine_poses.py has the newer poses, and heroine.py the finished frames.
 Used by heroine.py; her brother uses the same tools. She always faces right here."""
import math, os
import numpy as np
from PIL import Image, ImageDraw
OUT = os.path.dirname(os.path.abspath(__file__)); S = 8                      # S: drawn this much larger, then reduced

PAL = {  # 12-bit Amiga colours. The last three are also the torch flame's
 'ink': '102', 'dark': '412', 'tan': '854', 'skin': 'c75', 'red': '812', 'copper': 'c32',
 'blue0': '123', 'blue1': '245', 'blue2': '378', 'blue3': '7ab', 'linen0': '867', 'linen1': 'ca9',
 'flame': 'f84', 'light': 'fb8', 'white': 'fec'}
NAMES = list(PAL); C = {n: i for i, n in enumerate(NAMES)}; assert len(NAMES) == 15
PALETTE = np.array([[int(c, 16)*17 for c in PAL[n]] for n in NAMES], np.uint8)
def ramp(s): return [C[n] for n in s.split()]
SKIN, HAIR, BLUE, LINEN, LEATHER = map(ramp, ('tan skin light', 'dark red copper flame', 'blue0 blue1 blue2 blue3', 'linen0 linen1 white', 'dark tan'))
FARLINEN, FARSKIN = ramp('tan linen0 linen1'), ramp('dark tan skin')
# one step into shadow, and one into light: this is what gives her edges, instead of a drawn outline
CHAINS = [ramp(q) for q in ('ink dark red copper flame light', 'ink dark tan skin light white', 'ink blue0 blue1 blue2 blue3', 'dark linen0 linen1 white')]
DOWN, UP = np.arange(16), np.arange(16)
for q in CHAINS:
    for a, b in zip(q, q[1:]): DOWN[b] = a; UP[a] = b
DOWN[C['light']] = C['skin']; DOWN[C['white']] = C['linen1']; UP[C['dark']] = C['tan']; UP[C['ink']] = C['dark']; UP[C['light']] = C['light']; DOWN[15] = UP[15] = -1
LIGHT = AHEAD = np.array([.42, -.74, .52])/np.linalg.norm([.42, -.74, .52]); SUN_AT = 1
def light(sun):
    """Where the light is for the next picture: 1 ahead of her, -1 behind her, just as strong. It is always on the right of the screen, so it is behind her when she faces left."""
    global LIGHT, SUN_AT
    SUN_AT = sun; LIGHT = AHEAD*[sun, 1, 1]
W, H, OX, OY = 96, 84, 46, 70                                               # the canvas, and where her feet are on it

def rad(a): return a*math.pi/180
def pol(a, r): return np.array([math.cos(rad(a))*r, math.sin(rad(a))*r])     # 0 is ahead, -90 is up
def leg(a, r): return np.array([math.sin(rad(a))*r, math.cos(rad(a))*r])     # 0 is down, positive is ahead
P = lambda *a: np.array(a, float)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+.03
YY, XX = np.mgrid[0:H, 0:W].astype(float); XX -= OX; YY -= OY

def ik(a, b, l1, l2, bend):
    """The joint between a and b, and b pulled in if it is out of reach."""
    d = b-a; n = max(1e-6, np.hypot(*d)); m = min(n, l1+l2-.05); b = a+d/n*m; k = (l1*l1-l2*l2+m*m)/(2*m); h = math.sqrt(max(0, l1*l1-k*k))
    u = d/n; return a+u*k+P(-u[1], u[0])*h*bend, b

class Pic:
    def __init__(s): s.a = np.full((H, W), -1, int); s.hair = np.zeros((H, W), bool); s.thin = np.zeros((H, W), bool)
    def cover(s, draw):
        im = Image.new('L', (W*S, H*S)); draw(ImageDraw.Draw(im), lambda p: ((p[0]+OX+.5)*S, (p[1]+OY+.5)*S))
        return np.asarray(im, float).reshape(H, S, W, S).mean((1, 3))/255
    def lay(s, cov, col, seam=None):
        """col: a colour for each pixel. seam: darkens what is already there, all round."""
        if seam == 'under':
            g = np.zeros_like(cov); g[1:] |= cov[:-1]; k = g & ~cov & (s.a >= 0) & ~s.thin; s.a[k] = DOWN[s.a[k]]
        elif seam is not None:
            g = np.zeros_like(cov); g[1:] |= cov[:-1]; g[:-1] |= cov[1:]; g[:, 1:] |= cov[:, :-1]; g[:, :-1] |= cov[:, 1:]
            k = g & ~cov & (s.a >= 0); s.a[k] = DOWN[DOWN[s.a[k]]] if seam == 'deep' else DOWN[s.a[k]]
        s.a[cov] = np.broadcast_to(col, cov.shape)[cov]; s.hair[cov] = False; s.thin[cov] = False
    def tube(s, pts, radii, ramp, seam=None, bias=0, clip=None):
        """A limb: round, tapering, lit from above and ahead."""
        def d(g, at):
            for p, q, r0, r1 in zip(pts, pts[1:], radii, radii[1:]):
                n = max(2, int(np.hypot(*(q-p))*3))
                for i in range(n+1): t = i/n; x, y = at(p+(q-p)*t); r = (r0+(r1-r0)*t)*S; g.ellipse([x-r, y-r, x+r, y+r], fill=255)
        cov = s.cover(d) > .47; best = np.full((H, W), 9e9); nx = np.zeros((H, W)); ny = nx.copy()
        for p, q, r0, r1 in zip(pts, pts[1:], radii, radii[1:]):
            v = q-p; t = np.clip(((XX-p[0])*v[0]+(YY-p[1])*v[1])/max(1e-6, v@v), 0, 1); r = np.maximum(r0+(r1-r0)*t, .6)
            ex, ey = (XX-p[0]-v[0]*t)/r, (YY-p[1]-v[1]*t)/r; m = np.hypot(ex, ey); k = m < best; best[k] = m[k]; nx[k] = ex[k]; ny[k] = ey[k]
        nz = np.sqrt(np.clip(1-nx*nx-ny*ny, 0, 1)); lit = nx*LIGHT[0]+ny*LIGHT[1]+nz*LIGHT[2]
        if clip is not None: cov &= clip
        s.lay(cov, np.array(ramp)[np.clip(((lit*.62+.40+bias)*len(ramp)).astype(int), 0, len(ramp)-1)], seam); return cov
    def strand(s, pts, radii, ramp, clip=None, start=.3, bias=.04, edge=.52):
        """Hair: solid where it grows, then mixed with clear pixels towards the tip and the edges."""
        was, wh = s.a.copy(), s.hair.copy(); cov = s.tube(pts, radii, ramp, None, bias, clip); n = len(pts)-1
        for y, x in zip(*np.where(cov)):
            best = (9e9, 0, 1)
            for i, (p, q) in enumerate(zip(pts, pts[1:])):
                v = q-p; t = min(1, max(0, ((x-OX-p[0])*v[0]+(y-OY-p[1])*v[1])/max(1e-6, v@v))); best = min(best, (math.hypot(x-OX-p[0]-v[0]*t, y-OY-p[1]-v[1]*t), (i+t)/n, radii[i]))
            far = max(0, (best[1]-start)/(1-start)); s.hair[y, x] = True
            if far*(.12+edge*min(1, best[0]/max(.7, best[2]))) > BAYER[y % 4, x % 4]: s.a[y, x] = was[y, x]; s.hair[y, x] = wh[y, x]
    def dot(s, p, c):
        x, y = int(round(p[0]+OX)), int(round(p[1]+OY))
        if 0 <= x < W and 0 <= y < H: s.a[y, x] = C[c]; s.hair[y, x] = False; s.thin[y, x] = True
    def line(s, p, q, c):
        n = int(max(abs(q-p)))+1
        for i in range(n+1): s.dot(p+(q-p)*i/n, c)
    def tidy(s):
        """Stray single pixels join the patch beside them, as they would if this were drawn by hand. Hair, thin lines and dots are left alone."""
        for _ in range(2):
            q = np.pad(s.a, 1, constant_values=-1); out = s.a.copy()
            for y, x in zip(*np.where((s.a >= 0) & ~s.hair & ~s.thin)):
                v = s.a[y, x]; four = [q[y, x+1], q[y+2, x+1], q[y+1, x], q[y+1, x+2]]
                if v in four: continue
                kin = [c for c in four if c >= 0 and any(v in k and c in k for k in CHAINS)]
                if len(kin) > 1: out[y, x] = max(kin, key=lambda c: (kin.count(c), -abs(int(c)-int(v))))
            s.a = out
    def edges(s):
        """No outline. The underside and the front of the shadow fall away, the top and the back catch the low sun."""
        a = s.a >= 0; pad = np.pad(a, 1); up, dn, bk, fr = pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]
        solid = a & ~s.hair & ~s.thin; low = solid & ~dn & up; rim = solid & (~up | ~bk) & dn & fr & ~low
        out = s.a.copy(); out[low] = DOWN[s.a[low]]; out[rim] = UP[s.a[rim]]; s.a = out

# ---- her head, drawn pixel by pixel ---------------------------------------
# k ink, d dark, t tan, s skin, l light, r red, c copper, f flame. + marks the centre of the head
HEADS = {
'dip': ("""
..ccff..
.rcccff.
rrcccff.
rrcrrct.
rrrrtsl.
.rrdts..
..rdt...
""", (4, 4)),
'level': ("""
..ccff..
.rcccff.
rrccrcf.
rrcrtsd.
rrrrtsl.
.rrdts..
..rdt...
""", (4, 4)),
'up': ("""
..rcff..
.rcccfl.
rrccrsd.
rrcrtsl.
.rrrdts.
..rrdt..
""", (4, 3)),
'down': ("""
..rcff..
.rcccff.
rrccrcf.
rrcrrcf.
.rrrtsd.
..rdtsl.
...dts..
""", (4, 4)),
'level q': ("""
...ccf..
..rcfff.
.rrcfcfc
.rcrcslc
rrcrdsdr
rrcrtsl.
rccrdts.
rcr..d..
""", (4, 4)),
'up q': ("""
...cff..
..rcffc.
.rcrcslc
.rcrdsdr
rrcrtsl.
rrcrdts.
rccr.d..
""", (4, 4)),
'down q': ("""
...ccf..
..rcfff.
.rrccffc
.rcrcfcc
rrcrtclr
rrcrdsdr
rccr.ts.
rcr..d..
""", (4, 4)),
'side': ("""
...cff..
..rccff.
.rrcccff
rrccrslf
rrcrtsdl
rrcrtssl
rrrrdtl.
.rrrrts.
..rrdt..
""", (4, 4)),
'side dip': ("""
...ccff.
..rcccff
.rrcccff
rrccrrcf
rrcrtsdl
rrrrtssl
.rrrrtsl
..rrdts.
...rdt..
""", (4, 4)),
'away': ("""
...cff..
..rccff.
.rrcccff
.rrccccf
rrrccccf
rrrcrccf
.rrrrcc.
..rrrr..
""", (4, 4)),
'lost': ("""
...cff..
..rccff.
.rrcccff
.rrcccfc
rrrccrsl
rrrcrrts
.rrrcrts
..rrrrt.
""", (4, 4)),
'chop': ("""
...cfff..
..rccfff.
.rrcccfff
rrccrccff
rrcrrslf.
rrcrsskl.
.rrrsssll
.rrrdstl.
..rrrdt..
...rrd...
""", (4, 4)),
'one dip': ("""
...cff..
..rcfff.
.rrccffc
.rcrccfc
rrcrrslf
rrcrtdlc
rrcrsssl
rcr.tst.
rc..dt..
""", (4, 4)),
'side up': ("""
..rcff..
.rccffl.
rrccssl.
rrcrsdl.
rrcrtssl
.rrrtsl.
..rrdt..
..rdt...
""", (4, 4)),
'low': ("""
...cff..
.rrccffc
.rcrrslf
rrcrtdlc
rrcrsssl
rrcrsts.
rc..dt..
""", (4, 3)),
'one': ("""
...cff..
..rcfff.
.rrccffc
.rcrrslf
rrcrtdlc
rrcrsssl
rrcrsts.
rcr.tss.
rc..dt..
""", (4, 4)),
'flat': ("""
..sllsl
.ccdsss
ccrrsst
fcrrrtd
fccrrd.
.ffccr.
""", (3, 3))}
KEY = dict(k='ink', d='dark', t='tan', s='skin', l='light', r='red', c='copper', f='flame')

def head(pic, at, look, back=False):
    art, (cx, cy) = HEADS[look]; n = len(art.split()[0])-1; cx = n-cx if back else cx; x0, y0 = int(round(at[0]))-cx, int(round(at[1]))-cy
    for j, row in enumerate(art.strip('\n').split('\n')):
        for i, ch in enumerate(row):
            if ch != '.': pic.dot((x0+(n-i if back else i), y0+j), KEY[ch])

# ---- one pose -------------------------------------------------------------
BASE = dict(thigh=(7, -7), flex=(5, 5), lean=3, near=(-3, 11), far=(5, 10), look='level', lift=0, hip=None, hx=0, wind=(0, 0), hem=0, flare=0,
            weapon='slung', aim=0, pull=0, loose=False, toes=(None, None), fold=0, turn=0, arms=None, wave=0, out=False, swing=None, feet=None, knees=None, hands=None, stream=.5, nod=.5, spin=None, whip=None, reach=1, over=False, climb=None, grip=None, corner=None, palms=False, back=False, sunk=False)
def swing(t, tilt, r, over=False):
    """A point on the sickle's path: a circle round her, seen almost edge on. 180 is behind her, 90 towards us, 0 ahead. over: a full circle, over her head."""
    x, y = math.cos(rad(t))*r, math.sin(rad(t))*r*(1 if over else .46)+(0 if over else 2); c, z = math.cos(rad(tilt)), math.sin(rad(tilt)); return P(x*c-y*z, x*z+y*c)
def skeleton(p):
    """Every joint of a pose. Hands are given from the shoulder: ahead, then down."""
    if p.get('solid'): return solid(p)
    j = {}; legs = []
    for t, x in zip(p['thigh'], p['flex']): k = leg(t, 10.1); legs.append((k, k+leg(t-x, 10.1)))
    hy = -max(max(f[1], k[1]-1) for k, f in legs)-1.6-p['lift'] if p['hip'] is None else -p['hip']
    j['hip'] = hip = P(p['hx'], hy); w = p['turn']; j['legs'] = [(hip+k+P(o*w*.8, 0), hip+f+P(o*w*1.3, 0)) for (k, f), o in zip(legs, (-1, 1))]
    if p['feet']:                                                             # planted: the ankles stay where they are, and the knees give. The nearer knee bends towards us
        a, b = (P(x, -1.6) for x in p['feet']); j['legs'] = [((hip+a)/2+P(-w*.4, 0), a) if p['hip'] > 19 else ik(hip-P(w*.8, 0), a, 10.1, 10.1, -1), ik(hip+P(w*.8, 0), b, 10.1, 10.1, -1)]
    if p['climb']: j['legs'] = [tuple(P(x, -y) for x, y in l) for l in p['climb']]   # climbing: each knee and ankle is put where it belongs
    if p['knees']: j['legs'] = [(hip+P(x, p['hip']-1.6-l), hip+P(x-9.6, p['hip']-2.0-l*1.3)) for x, l in p['knees']]   # on her knees, shins flat behind
    up = P(math.sin(rad(p['lean'])), -math.cos(rad(p['lean']))); j['up'] = up
    j['waist'] = hip+up*3.7; j['chest'] = hip+up*9.8; j['sh'] = sh = hip+up*13.2; j['neck'] = hip+up*14.8
    j['head'] = hip+up*14.7+pol(-90+p['lean']*p['nod'], 3.4)-P(.7*w, 0)
    a = p['aim']; d = pol(a, 1)
    if p['weapon'] == 'bow':
        hands = [sh+d*(10.5-11.5*p['pull']+(3.5 if a > 20 else 0))+P(0, -1.0 if a <= 20 else .5), sh+d*13.0]
    else: hands = [sh+P(*p['near']), sh+P(*p['far'])]
    ah = P(-up[1], up[0]); j['ah'] = ah; j['from'] = [sh+P(-.4, .4)*(1-abs(w))-ah*2.7*w-up*.3*w, sh+P(.8, .2)*(1-abs(w))+ah*2.3*w-up*.4*w]; j['arms'] = []
    if p['hands']: hands = [hands[i] if q is None else P(j['from'][i][0]+q[0], -.9-q[1]) for i, q in enumerate(p['hands'])]   # palms on the ground
    if p['grip']: hands = [P(x, -y) for x, y in p['grip']]                    # climbing: both hands on the ledge
    for i, h in enumerate(hands):
        if p['arms'] and p['arms'][i]:                                                             # the upper arm's angle, and how far the elbow is bent
            t, x = p['arms'][i]; m = 1 if i else p['reach']; e = j['from'][i]+leg(t, 6.6*m); h = e+leg(t+x, 6.4*m)
        elif i == 0 and p['weapon'] == 'bow' and p['pull'] > .8: e = j['from'][0]+P(-5.3, {-90: 2.6, -45: 2.4, 0: -.2, 45: .3, 90: 1.0}[a])
        else: e, h = ik(j['from'][i], h, 6.9, 6.7, p.get('bend', (1, 1))[i])
        j['arms'].append((e, h))
    return j

UP3, THIGH, SHIN, UPPER, FORE = 4.5, 10.5, 10.2, 6.4, 6.4                       # hip joint to belt, and the lengths of her limbs
def solid(p):
    """The joints of a pose given in depth, as we see them. Turns: how far to us, then forwards. Limbs: the angle from hanging down, then how far towards us."""
    def way(a, o=0): return np.array([math.sin(rad(a))*math.cos(rad(o)), math.cos(rad(a))*math.cos(rad(o)), math.sin(rad(o))])
    def frame(yaw, lean): c, s, a, b = math.cos(rad(yaw)), math.sin(rad(yaw)), math.cos(rad(lean)), math.sin(rad(lean)); return np.array([[c*a, b, -s*a], [c*b, -a, -s*b], [s, 0, c]])    # columns: her front, up, her right
    q = p['solid']
    if q.get('same'):                                                         # an older pose: her hips, feet and hands stay where they are, and she gets the new body between them
        o = skeleton({**p, 'solid': None}); yaw = q.get('yaw', 10+48*p['turn']); lean = p['lean']; B, T = frame(yaw*.85, lean), frame(yaw, lean); hip = np.array([*o['hip'], 0.]); f2 = lambda v: v[:2].copy()
        waist = hip+B[:, 1]*UP3; sh = hip+T[:, 1]*13.3; up = o['up']; j = {'hip': f2(hip), 'waist': f2(waist), 'sh': f2(sh), 'neck': f2(sh+T[:, 1]*1.5), 'chest': f2(waist+T[:, 1]*5.4), 'up': up, 'ah': P(-up[1], up[0]), 'belt': up, 'legs': o['legs'], 'from': [], 'arms': []}
        for i, sg in enumerate((1, -1)):
            s0 = f2(sh+T[:, 2]*3.3*sg-T[:, 1]*.55); e, h = o['arms'][i]; j['from'].append(s0); j['arms'].append((e+(s0-o['from'][i])*.5, h))
        j['head'] = o['head']+up*.2; return j
    if 'at' not in q: q = {**q, 'at': (q.get('x', 0), max(math.cos(rad(t[0]))*math.cos(rad(t[1]))*THIGH+max(-1, math.cos(rad(z[0]))*math.cos(rad(z[1]))*SHIN) for t, z in q['legs'])+1.6+q.get('lift', 0))}
    B, T = frame(*q['pelvis']), frame(*q['chest']); hip = np.array([q['at'][0], -q['at'][1], 0.]); j = {'hip': hip[:2]}
    waist = hip+B[:, 1]*UP3; sh = waist+(B[:, 1]*.3+T[:, 1]*.7)*2.6+T[:, 1]*6.2; f2 = lambda v: v[:2].copy()
    j['waist'], j['sh'], j['neck'], j['chest'] = f2(waist), f2(sh), f2(sh+T[:, 1]*1.4), f2(waist+T[:, 1]*5.4); up = f2(T[:, 1]); j['up'] = up/np.hypot(*up); j['ah'] = P(-j['up'][1], j['up'][0]); j['legs'] = []; j['from'] = []; j['arms'] = []; j['z'] = []
    j['belt'] = f2(B[:, 1])/np.hypot(*B[:2, 1])
    for i, (sg, L) in enumerate(zip((1, -1), q['legs'])):
        a = hip+B[:, 2]*1.7*sg
        if len(L) == 2 and not hasattr(L[0], '__len__'): b = np.array([L[0], -L[1]]); k, b = ik(a[:2], b, THIGH, SHIN, -1); j['legs'].append((k, b))
        else: k = a+way(*L[0])*THIGH; j['legs'].append((f2(k), f2(k+way(*L[1])*SHIN)))
    for i, (sg, A) in enumerate(zip((1, -1), q['arms'])):
        s0 = sh+T[:, 2]*3.35*sg-T[:, 1]*.55+np.array([*(A[2] if len(A) > 2 else (0, 0)), 0]); e = s0+way(*A[0])*UPPER; h = e+way(*A[1])*FORE; j['from'].append(f2(s0)); j['arms'].append((f2(e), f2(h)))
    yaw, lean = q['head']; h3 = frame(yaw, lean); j['head'] = f2(sh+T[:, 1]*1.5+h3[:, 1]*3.3+h3[:, 0]*.35); return j
def stamp(f, hd, turn):
    """Her head as a solid with a jaw, a chin and a nose, turned the way she looks and lit like the rest."""
    import heroine_body as B
    B.LIGHT = B.AHEAD*[SUN_AT, 1, 1]
    b = B.Body(); Q = B.frame(*turn); c = np.array([hd[0], -hd[1], 0.]); h = lambda *v: c+Q@np.array(v, float)
    b.add('hair', [B.ball(h(-.65, .95, 0), (2.7, 2.65, 2.4), Q), B.cone(h(.9, 2.6, .9), h(2.0, 1.6, 1.3), 1.0, .6), B.cone(h(.9, 2.6, -.6), h(2.3, 1.6, -.6), 1.0, .5), B.cone(h(-.7, .8, 1.8), h(-.7, -1.9, 1.7), .9, .6), B.cone(h(-1.2, .8, -1.7), h(-1.2, -1.8, -1.5), .9, .7)], .6)
    face = b.add('skin', [B.ball(h(-.2, .5, 0), (2.5, 2.6, 2.05), Q), B.cone(h(.9, -.6, 0), h(1.45, -2.3, 0), 1.5, .72), B.cone(h(2.2, .1, 0), h(2.6, -.75, 0), .3, .42)], .5)
    def paint(x, nrm, mat, g): u = (x-c)@Q; return mat, nrm, np.where(g == face, .14-.16*((u[:, 1] < 1.1) & (u[:, 1] > .2) & (abs(u[:, 2]) > .4))+.3*(u[:, 0] > 2.15), .06)
    b.paint = paint; b.dots = [(h(1.75, -.1, z), 'dark', .6) for z in (1.05,)]
    a = B.pixels(b); k = a >= 0; f.a[k] = a[k]; f.hair[k] = ~np.isin(a[k], SKIN); f.thin[k] = True
    ex, ey = h(1.75, -.1, 1.0)[:2]; f.dot(P(ex, -ey), 'dark')                 # her nearer eye, under the fringe
def face_for(p, w):
    """Which drawing of her head: turned to us or side on, and where she looks. They are all about the same size."""
    look = p['look']; near = w > .4 or look.endswith('q'); k = look.split()[0]
    if p['knees']: return 'low'
    return {'level': 'one', 'dip': 'one dip', 'down': 'one dip', 'up': 'up q'}.get(k, k) if near else {'level': 'side', 'dip': 'side dip', 'down': 'side dip', 'up': 'side up'}.get(k, k)
def draw(p, hair):
    j = skeleton(p); f = Pic(); hip, waist, sh, hd = j['sh']-j['up']*13.2, j['waist'], j['sh'], j['head']; aim = p['aim']; d = pol(aim, 1); across = pol(aim+90, 1)
    def arm(i, linen, skin, seam):
        s0 = j['from'][i]; e, h = j['arms'][i]; q = p.get('solid') or {}; long = q.get('sleeve', (0, 0))[i]
        if q.get('same') and q.get('hands', ('', ''))[i] == 'open': h = h-(h-e)/max(1e-6, np.hypot(*(h-e)))*1.6   # the older poses were made for a closed hand: the fingers end where that did
        v, w = e-s0, h-e; f.tube([s0+v*.6, e, e+w*.3, h], [1.15, 1.0, 1.15, .75], ramp('skin skin skin') if i else skin, None if i else 'under', -.06 if i else -.10)
        if i and np.hypot(*w) > 3: f.tube([e+w*.80, e+w*.90], [1.05, 1.0], ramp('dark dark dark'))   # the brace: a short band at the wrist. Nothing else on this arm is that dark, or it looks longer than it is
        hand(i, h, w, skin)
        f.tube([s0, s0+v*(.35+long*.5), s0+v*(.62+long)], [1.4, 1.55, 1.4], linen, 'under', -.02); f.tube([s0+v*(.62+long), s0+v*(.76+long)], [1.6, 1.55], linen, 'under', -.16)
        if p['palms']: f.tube([h+P(.3, .3), h+P(.5, -1.8)], [.7, .6], skin, None, .04)   # flat against a wall, fingers up

    def hand(i, h, w, skin):
        """Open: a palm, two fingers apart and a thumb. Loose: fingers curled a little, the thumb ahead. Fist: a block with a shadow under the fingers."""
        q = p.get('solid') or {}; how = q.get('hands', ('fist', 'fist'))[i]; d = w/max(1e-6, np.hypot(*w)); t = q.get('fingers', (None, None))[i]; d = d if t is None else P(math.sin(rad(t)), math.cos(rad(t))); n = P(-d[1], d[0]); n = n if n[1] < 0 or (abs(n[1]) < .3 and n[0] > 0) else -n   # n: the upper side, or ahead when the arm hangs
        lo, md, hi = ('tan', 'skin', 'light') if i == 0 else ('tan', 'tan', 'skin'); skin = skin if i == 0 else ramp('skin skin skin')
        if how == 'open':
            f.tube([h, h+d*1.1], [.8, .85], skin, None, .12); f.dot(h+d*2.1, md); f.dot(h+d*3.1, hi); f.dot(h+d*2.5+n*1.1, hi); f.dot(h+d*3.2-n*1.0, md); f.dot(h+d*.9-n*1.6, md)
        elif how == 'small': f.tube([h, h+d*.9], [.85, .8], skin, None, .06); f.dot(h+d*1.9+n*.2, hi); f.dot(h+d*.8-n*1.2, lo); f.dot(h+d*1.7-n*.9, md)
        elif how == 'loose': f.tube([h, h+d*1.4], [.85, .75], skin, None, .06); f.dot(h+d*2.4+n*.3, md); f.dot(h+d*1.0+n*1.2, hi); f.dot(h+d*1.7-n*.6, lo)
        else:                                                                 # closed round something: a block wider than the wrist, light knuckles, and the shadow of the curled fingers under them
            f.dot(h-d*1.2, lo); f.dot(h-d*1.2+n, md); m = h+d*.5
            for x, y, c in ((-.5, 1.0, hi), (.5, 1.0, hi), (1.5, .6, md), (-.5, 0, md), (.5, 0, md), (1.5, -.4, lo), (-.5, -1.0, lo), (.5, -1.0, lo)): f.dot(m+d*x+n*y, c)
    def near_hand():
        """The details of her nearer hand, pixel by pixel, after the tidying, which would take them away: a shadow at the wrist, a light thumb, and fingers."""
        q = p.get('solid') or {}; how = q.get('hands', ('fist', 'fist'))[0]; e, h = j['arms'][0]; w = h-e; d = w/max(1e-6, np.hypot(*w))
        if q.get('same') and how == 'open': h = h-d*1.6
        t = q.get('fingers', (None, None))[0]; d = d if t is None else P(math.sin(rad(t)), math.cos(rad(t))); n = P(-d[1], d[0]); n = n if n[1] < 0 or (abs(n[1]) < .3 and n[0] > 0) else -n
        if abs(d[0]) > abs(d[1]): d, n = P(np.sign(d[0]), d[1]/abs(d[0])*.8), P(0, -1)      # on the grid, or the pixels fall together
        else: d, n = P(d[0]/abs(d[1])*.8, np.sign(d[1])), P(1 if n[0] >= 0 else -1, 0)
        g = P(*np.round(h)); put = lambda x, y, c: f.dot(g+d*x+n*y, c)
        if how == 'fist': rows = ((-1, 0, 'tan'), (-1, 1, 'tan'), (0, 1, 'light'), (1, 1, 'light'), (2, 1, 'skin'), (0, 0, 'skin'), (1, 0, 'tan'), (2, 0, 'skin'), (0, -1, 'tan'), (1, -1, 'dark'), (2, -1, 'tan'))
        elif how == 'open': rows = ((0, 0, 'skin'), (1, 0, 'skin'))
        else: rows = ((-1, 0, 'tan'), (-1, 1, 'skin'), (0, 0, 'skin'), (0, 1, 'light'), (1, 0, 'skin'), (1, 1, 'skin'), (1, 2, 'light'), (2, 0, 'tan'), (2, 1, 'light'), (3, 1, 'skin'))
        for x, y, c in rows: put(x, y, c)
    def shin(i, boot, cuff):
        k, a = j['legs'][i]; t = p['toes'][i]; v = a-k; s = math.degrees(math.atan2(v[0], v[1])); t = 40*min(1, max(0, (-s-14)/50)) if t is None else t; out = i == 0 and (p['out'] or (p['feet'] and t > 0))   # out: flat on the ground, turned to the side
        f.tube([k, k+v*.3], [1.6, 1.5], ramp('ink dark dark') if i == 0 else ramp('ink ink dark'), 'soft'); turn = lambda x, y: a+pol(t, x)+pol(t+90, y)
        if out: t = 0
        shape = [turn(-1.2, -1.2), turn(1.0, -1.2), turn(1.5, -.1), turn(3.9, .8), turn(4.2, 1.7), turn(-1.5, 1.7)]
        if out: shape = [turn(-1.3, -1.4), turn(1.2, -1.4), turn(2.1, 1.0), turn(1.7, 2.3), turn(-1.2, 2.3), turn(-1.6, 1.0)]
        foot = f.cover(lambda g, at: g.polygon([at(q) for q in shape], fill=255)) > .45
        f.tube([k+v*.3, k+v*.6, a+(a-k)*.02], [1.75, 1.55, 1.15], boot, 'soft', .02); f.lay(foot, boot[-2]); f.tube([k+v*.28, k+v*.4], [1.95, 2.0], cuff, 'under', .05)
        sole = foot.copy(); sole[:-1] &= ~foot[1:]; f.a[sole] = boot[0]
        if out: f.dot(turn(.4, .6), 'tan'); f.dot(turn(.4, -.4), 'tan')
        elif i == 0: f.dot(turn(2.6, .2), 'tan'); f.dot(turn(1.6, -.4), 'tan')
    def bow(string=False):
        h, d, across = j['arms'][1][1], pol(aim, 1), pol(aim+90, 1); full = p['pull'] if p['weapon'] == 'bow' and not p['loose'] else 0; pts = []
        for i in range(-12, 13):
            u = i/12; pts.append(h+d*(1.8-(4.6+3.2*full)*u*u+(1.3*max(0, abs(u)-.8)*5))+across*(11.2-1.6*full)*u)
        nock = j['arms'][0][1]+d*.6 if full > 0 else None
        if string or nock is None:
            for e in (pts[0], pts[-1]): f.line(e, nock if nock is not None else (pts[0]+pts[-1])/2, 'linen1')
        if string: return
        for a, b in zip(pts, pts[1:]): f.line(a, b, 'skin')
        for a, b in zip(pts[3:9], pts[4:10]): f.line(a, b, 'light')
        for a, b in zip(pts[1:-2], pts[2:-1]): f.line(a-d*1.0, b-d*1.0, 'tan')
        for q in pts[9:16]: f.dot(q, 'dark')
    def worn():
        """Where the bow on her back runs. From the side it bends away from her. From the front or the back it is almost straight."""
        t = p['turn']; up, ah = j['up'], j['ah']; c = j['chest']-up*1.0-ah*3.4*max(0, 1-abs(t)*1.05); slope = 41*t-6*(1-abs(t))+(22 if p['back'] else 0); a = up*math.cos(rad(slope))-ah*math.sin(rad(slope)); b = P(a[1], -a[0])
        b = b if b@ah < 0 else -b; return [c+a*10.6*u+b*(1-1.0*u*u)*3.0*(1-abs(t)*.8) for u in np.linspace(1, -1.06, 27)]
    def stave():
        pts = worn(); b = -j['ah']; w = abs(p['turn'])
        if p.get('hide'): return
        if p['turn'] > .4: pts = pts[:17]                                     # facing us, the lower end is behind her hip
        if w <= .4: pts = [q-b*1.2 for q in pts]                              # side on it lies against her back, dark, or it looks like a thin arm
        for q, z in zip(pts, pts[1:]): f.line(q+b*.9, z+b*.9, 'dark')
        for q, z in zip(pts, pts[1:]): f.line(q, z, 'dark')
        if w <= .4:                                                           # the sun catches it in three places, not all along
            for m, n in ((4, 7), (12, 14), (19, 20)):
                for q in pts[m:n+1]: f.dot(q, 'tan')
    def chest_string():
        """Over her right shoulder and down across her chest. Seen from behind, it is hidden."""
        t = max(0, p['turn']); up, ah = j['up'], j['ah']
        if p['turn'] < -.2: return
        top = sh-ah*(2.9*t-.5*(1-t))+up*(.6-.3*t); end = hip+up*(8.2-3.9*t)+ah*(2.6-.3*t); f.line(top, end, 'dark')   # dark, so that it shows on the sleeve and the dress
    def arrow():
        n = j['arms'][0][1]+d*.4; f.line(n, n+d*18, 'linen1'); f.line(n+d*17, n+d*19, 'white'); f.dot(n+d*1-across, 'copper'); f.dot(n+d*2-across, 'copper')
    def sickle():
        """Held across her fist: a wooden handle, then a blade that first bends away from the hook, and then sweeps round to a point.
        hold: which way the handle points, and how wide open we see the hook: 1 clockwise of the handle, 0 edge on, -1 the other way round."""
        g = j['arms'][0][1]; way, open_ = p.get('hold') or ((aim-50, 1) if p['over'] else (-78, 1)); deep = isinstance(way, tuple)
        if deep:                                                              # in depth: which way the handle and the hook point, each as an angle round her (0 ahead, 90 to us, 180 behind) and a height. We look down on it a little
            v3 = lambda q: np.array([math.cos(rad(q[1]))*math.cos(rad(q[0])), math.sin(rad(q[1])), math.cos(rad(q[1]))*math.sin(rad(q[0]))]); a3 = v3(way); b3 = v3(open_); b3 = b3-a3*(a3@b3); b3 /= np.linalg.norm(b3)
            u, n = (P(q[0], -q[1]+.36*q[2]) for q in (a3, b3)); open_ = 1
        else: u, n = pol(way, 1), pol(way+90, 1)*open_
        g = g+(g-j['arms'][0][0])/6.4*.6
        at = lambda k: g+u*k[0]+n*k[1]; pts = [P(*q) for q in ((2.6, 0), (4.4, -.9), (6.6, -1.5), (8.6, -1.2), (10.3, .2), (11.4, 2.2), (11.8, 4.5), (11.4, 6.8), (10.2, 9.0), (8.6, 10.6))]
        if p.get('swish'):                                                    # the light it leaves: one long, broad crescent of dots along the blade's path, from where it was a moment ago to where it is. The dots are closest at the blade, and there are fewer at the old end
            a, c, z, fat = p['swish']; a, c, z = (P(x+OX, OY-y) for x, y in (a, c, z)); m = 260
            for i in range(m):
                t = i/(m-1); q = a*(1-t)**2+c*2*t*(1-t)+z*t*t; d = (c-a)*(1-t)+(z-c)*t; d = d/max(.01, np.hypot(*d)); e = P(-d[1], d[0]); wide = fat*math.sin(math.pi*min(1, t*.62+.03))**.8
                for o in np.arange(-wide/2, wide/2+.01, .35):
                    x, y = q+e*o; X, Y = int(round(x)), int(round(y)); v = (x-OX-g[0])*n[0]+(y-OY-g[1])*n[1]
                    if not (0 <= X < W and 0 <= Y < H) or (not deep and v/max(.5, abs(open_)) > -.4 and np.hypot(x-OX-g[0], y-OY-g[1]) < 17): continue      # never inside the hook: the blade leads, and the light follows
                    if (X+Y) % 2 if t > .3 else X % 2 == 0 and Y % 2 == (X//2) % 2: f.dot((X-OX, Y-OY), 'white' if t > .55 and abs(o) < wide*.3 else 'linen1' if t > .3 else 'linen0')
                    else: f.thin[Y, X] = True                                      # so that what shows between the dots isn't tidied away
        elif p['swing']:                                                        # a smear along the blade's path, in front of her where it passes between her and us
            t0, t1, tilt = p['swing']; steps = 160; over = p['over']; edge = at((9.6, -1.6))-sh-swing(t1, tilt, SWEEP, over)   # it starts at the blade
            for i in range(steps):
                t = i/steps; q = t1+(t0-t1)*t; wide = (3.6+2.2*max(0, math.sin(rad(q)))+(2.2 if p.get('bright') else 0))*(1-t)**.7
                for o in np.arange(-wide, .5, .4):
                    x, y = sh+swing(q, tilt, SWEEP+o, over)+edge*(1-t)-P(2.6*min(1, 4*t) if over and t1 > 0 else 0, 0); X, Y = int(round(x+OX)), int(round(y+OY))
                    if not deep and ((x-g[0])*n[0]+(y-g[1])*n[1])/max(.5, abs(open_)) > -.4 and np.hypot(x-g[0], y-g[1]) < 17: continue
                    if 0 <= X < W and 0 <= Y < H and (f.a[Y, X] < 0 or over or math.sin(rad(q)) > .12) and ((p.get('bright') and t < .34 and o > -wide*.62) or ((X+Y) % 2 if t < (.7 if p.get('bright') else .5) else (X % 2 == 0 and Y % 2 == (X//2) % 2))): f.dot((x, y), 'white' if p.get('bright') and o > -wide*.4 and t < .3 else 'linen1' if o > -wide*(.8 if p.get('bright') else .45) and t < .6 else 'linen0')
        f.line(at((-3.4, 0)), at((2.4, 0)), 'dark'); m = P(-u[1], u[0]); m = m if m[1] < 0 or (abs(m[1]) < .1 and m[0] < 0) else -m; f.line(at((-3.4, 0))+m, at((2.4, 0))+m, 'tan')
        for i in range(len(pts)*6-6):                                         # broad in the middle, and narrow at both ends. Its outer edge is bright, the hollow side in shadow
            k, z = divmod(i, 6); q = pts[k]+(pts[k+1]-pts[k])*z/6; l = pts[k+1]-pts[k]; l = l/np.hypot(*l); e = P(-l[1], l[0]); t = i/(len(pts)*6-6); fat = 2.3*math.sin(math.pi*min(1, .22+t*.80))**.7
            for o in np.arange(0, fat, .45): f.dot(at(q+e*o), 'linen1' if o < .8 and t < .3 else 'white' if o < 1 else 'linen0' if o > 1.7 or t < .45 else 'linen1')
    w = p['weapon']
    low = w == 'bow' and aim > 20                                            # aiming down, the bow and the arm that holds it are in front of her
    def holding(): arm(1, FARLINEN, FARSKIN, 'under'); bow(); f.tube([j['arms'][1][1]-across*.6, j['arms'][1][1]+across*.6], [1.3, 1.3], FARSKIN)
    if w == 'bow':
        if not low: holding()
    else:
        if p['turn'] > -.2 and not p['sunk']: stave()
        arm(1, FARLINEN, FARSKIN, 'under')
    if w != 'sickle' and not p['sunk']:                                                         # the sickle, through the back of her belt on the far side: only the blade shows
        up, ah = j['up'], j['ah']; b = waist-ah*(1.2+.5*abs(p['turn']))-up*.4
        for q in range(20, 150, 10): f.dot(b-ah*4.2*math.sin(rad(q))-up*3.4*(1-math.cos(rad(q))), 'linen1' if 90 < q < 125 else 'linen0')
    shin(1, ramp('ink dark dark'), ramp('dark dark tan'))
    if p['corner']:                                                           # climbing: her far hand and leg are behind the block
        k = (XX > p['corner'][0]-.5) & (YY > -p['corner'][1]-1.5); f.a[k] = -1; f.hair[k] = f.thin[k] = False
    # the hair: strands from the simulation, the darkest at the back
    m = P(-1 if p['back'] else 1, 1)                                          # looking back, her head and hair are the other way round
    hair = [([q*m for q in pts], r0, tone, (at[0]*m[0], at[1])) for pts, r0, tone, at in hair]
    def lock(k, clip=None):
        pts, r0, tone, at = hair[k]; q = [hd+P(*at)]+[hd+P(*at)+v for v in pts]; n = len(q)
        f.strand(q, [max(.5, r0*(1.18 if p['whip'] else 1)*.85*(.75+.25*min(1, i/2))*(1-(i/(n-.4))**2)) for i in range(n)], ramp(tone), clip, .5 if p['whip'] else .3)
    lock(0); lock(2)
    if p['back']:                                                             # looking back, only the crown is pulled round: the rest passes behind her neck and still trails behind her
        for k, wide in ((1, 1), (2, .7)): pts = hair[k][0][:5]; n = len(pts)+1; f.strand([hd+P(1.2, .5)]+[hd+P(.6, 1.6+k)+v for v in pts], [2.3*wide*(1-(i/(n-.4))**2.2)+.4 for i in range(n)], HAIR, None, .4, -.02, .85)
    shin(0, ramp('ink dark dark tan'), ramp('dark tan tan'))
    skirt(f, p, j)
    # bodice, neckline, belt
    up = j['up']; ah = P(-up[1], up[0])
    w1 = p['turn']; wa = abs(w1); f.tube([waist, hip+up*7.5, sh-up*1.2+ah*.2], [1.9+.4*wa, 2.35+.5*wa, 2.1+.6*wa], BLUE, 'soft', -.06)
    # one plain light patch over the bust, and the blouse only as a shaded collar
    if w1 < -.2: f.tube([hip+up*8.6-ah*1.3, sh-up*2.4-ah*1.3], [1.2, 1.4], BLUE, None, .12); f.line(hip+up*5.2+ah*.3, sh-up*2+ah*.3, 'blue1')   # her back, with the line of the spine
    if p.get('under_arm'): f.tube([hip+up*10.6+ah*1.6, hip+up*9.7+ah*3.0, hip+up*6.6+ah*.9], [1.9, 1.9, 1.4], BLUE, None, .05)   # turned half away: her bust shows under the raised arm
    if w1 < -.2: pass
    elif w1 <= .4: f.tube([hip+up*9.0+ah*2.35, hip+up*10.3+ah*1.8], [2.1, 1.55], BLUE, 'under', -.02 if SUN_AT < 0 else .10)
    else:                                                                     # facing us: light and shadow both run right across
        f.tube([hip+up*9.4-ah*1.5, hip+up*9.4+ah*2.35], [1.85, 1.95], BLUE, None, 0)
        v = (XX-hip[0])*up[0]+(YY-hip[1])*up[1]; u = ((XX-hip[0])*ah[0]+(YY-hip[1])*ah[1])*SUN_AT; cloth = np.isin(f.a, BLUE) & (v > 4.4) & (v < 12.6) & (abs(u) < 4.8)
        f.a[cloth] = C['blue2']; f.a[cloth & (u < -1.9)] = C['blue1']
        f.a[cloth & (v > 9.1) & (v < 11.2) & (u > -1.4) & (u < 2.8)] = C['blue3']
        f.a[cloth & (v > 7.1) & (v <= 8.1) & (u > -2.6) & (u < 3.2)] = C['blue1']
        side = cloth & ~np.roll(cloth, -1, 1) & (v < 11.2) & (SUN_AT > 0)     # her far side turns away from the light
        f.a[side] = C['blue1']; f.a[side & (v > 5.4) & (v <= 8.1)] = C['blue0']; f.a[np.roll(side, -1, 1) & cloth & (v > 5.4) & (v <= 7.1)] = C['blue1']
    if w1 > .4: f.tube([sh-ah*1.5*w1-up*.1, sh+ah*1.7*w1-up*.2], [.95, .95], ramp('linen0 linen1'), None, -.1)
    f.tube([sh-up*.8*max(0, w1)+ah*(.3+.3*w1), j['neck']+up*.6+ah*.4], [1.15, 1.0], SKIN, None, -.12)
    bw = 1.9+.5*wa; bu = j.get('belt', up); ba = P(-bu[1], bu[0]); f.line(waist-ba*bw, waist+ba*bw, 'dark'); f.line(waist-ba*bw-bu, waist+ba*bw-bu, 'tan'); f.dot(waist+ba*(1.4-.8*w1)-bu*.6, 'skin')
    if w1 < -.2: stave()
    if p.get('solid') and p['solid'].get('face'): head(f, hd, p['solid']['face'])
    elif p.get('solid') and not p['solid'].get('same'): stamp(f, hd, p['solid']['head'])
    else: head(f, hd, face_for(p, w1), p['back'])
    def tresses(over=False):
        pts = hair[1][0]; at = P(*hair[1][3]); side = w1 <= .4 and not p['look'].endswith('q'); q = [hd+P(*v)*m for v in ((.4, -1.5), (-1.7, -1.3))]+[hd+at+v for v in pts[1:]] if side else [hd+P(-1.6, -1.8)*m]+[hd+at+v for v in pts]; n = len(q)
        face = np.isin(f.a, SKIN) & (np.hypot(XX-hd[0], YY-hd[1]) < 5); clip = ((XX-hd[0])*m[0] < (1.2 if side else -1.4)) & ~face & (YY < hd[1]+(5 if p['back'] else 99))
        if p.get('around'): clip = ~face & ((YY-hd[1] > 1) | (XX < hd[0]-1) | (XX > hd[0]+4.2) | (p['solid']['face'] == 'away'))       # her hair swings round past her face
        full = 1; f.strand(q, [(1.9, 2.15*full, 2.1*full)[min(i, 2)]*(1-(i/(n-.5))**(2.6 if p['knees'] else 1.7))+.35 for i in range(n)], HAIR, clip, .34, -.04 if SUN_AT < 0 else -.11, .85)
        g = max(3, int(n*.6)); shine = [q[0]+P(0, -1.2)]                         # one long glint from the crown along the lock, on whichever side is up
        for i in range(1, g+1): t = q[min(n-1, i+1)]-q[i-1]; t = t/max(1e-6, np.hypot(*t)); o = P(-t[1], t[0]); o = o if o[1] < 0 else -o; shine.append(q[i]+o*(1.0+.5*abs(o[1])))
        was = f.hair.copy(); lit = f.tube(shine, [.72]*len(shine), ramp('flame'), clip=clip); f.hair |= was | lit
    tresses()
    if p.get('solid') and p['solid'].get('clear'): head(f, hd, p['solid']['face'])
    if p['look'] == 'flat': head(f, hd, 'flat')                               # her face, clear of the hair it lies in
    if low: holding()
    if w == 'bow' and not p['loose']: bow(True); arrow()
    def strap(o, a, b, c): f.line(sh+ah*o[0]+up*a, sh+ah*o[1]+up*b, c)
    inner = (-1.5, -1.2) if w1 > .4 else (1.3, 1.1) if w1 < -.2 else (.6, -.1)
    if w1 > .4: strap((1.7, 1.5), -2.6, .1, 'blue2')
    strap(inner, -2.8, .3, 'blue2'); 
    if w == 'sickle': sickle()
    arm(0, LINEN, SKIN, 'under')
    if p.get('around'): tresses(True); (p['solid'].get('face') in ('lost', 'side') and head(f, hd, p['solid']['face']))   # the hair that has swung round is nearer than her arms
    mid = hip+up*8.0; near = np.hypot(XX-mid[0], (YY-mid[1])*.8) < 4.4; tone = {c: i for i, c in enumerate(BLUE)}
    for _ in range(2):
        for y, x in zip(*np.where(near & np.isin(f.a, BLUE))):
            n = [tone[c] for c in (f.a[y-1, x], f.a[y+1, x], f.a[y, x-1], f.a[y, x+1]) if c in tone]
            if len(n) > 1: t = tone[f.a[y, x]]; f.a[y, x] = BLUE[max(1, min(n)) if t < min(n) else max(n) if t > max(n) else max(1, t) if len(n) > 3 else t]
    strap(inner, -.9, .5, 'blue2'); f.dot(sh+ah*inner[0]-up*1.9, 'blue3')      # the strap goes over the sleeve, so the arm comes out from under the dress
    if w != 'bow' and not p['sunk']: chest_string()
    if p.get('bust'):                                                         # leaning back, the light on her bust and the shadow under it go on last, and the string passes behind the light, close to her arm
        v = (XX-hip[0])*up[0]+(YY-hip[1])*up[1]; u = (XX-hip[0])*ah[0]+(YY-hip[1])*ah[1]; on = np.isin(f.a, BLUE+ramp('dark')) & (abs(u) < 4.8) & (v > 4.6) & (v < 12.8)
        f.a[on] = C['blue2']; f.a[on & (v <= 8.4)] = C['blue1']; f.a[on & (v > 8.4) & (v < 11.0) & (u > -.4)] = C['blue3']
        a, z = p.get('string', ((-1.7, 13.4), (1.6, 5.0))); f.line(hip+ah*a[0]+up*a[1], hip+ah*z[0]+up*z[1], 'dark')
        f.a[on & (v > 8.4) & (v < 11.0) & (u > .4)] = C['blue3']
    if p.get('under_arm'):                                                    # her back is in shade; the light catches the front of the dress, from her bust to the belt
        v = (XX-hip[0])*up[0]+(YY-hip[1])*up[1]; u = (XX-hip[0])*ah[0]+(YY-hip[1])*ah[1]; on = np.isin(f.a, BLUE) & (v > 4.2) & (v < 13.5) & (abs(u) < 6)
        for y in np.where(on.any(1))[0]:
            xs = np.where(on[y])[0]; n = len(xs); lit = (1 if n < 5 else 2)+(n > 6)
            for k, x in enumerate(xs[::-SUN_AT]): f.a[y, x] = C['blue3' if k < lit and v[y, x] < 11 else 'blue2' if k < lit+(2 if n > 6 else 1) else 'blue1']
    if p['knees']: tresses()                                                  # on hands and knees, her hair arcs back from the crown, then falls past the near shoulder, in front of the arm
    f.tidy(); f.edges(); near_hand(); below = np.where(f.a >= 0)[0].max()-OY                          # nothing goes into the ground
    if p['climb']: pass
    elif below > 0 and (p['feet'] or p['sunk']): f.a[OY+1:] = -1                # her feet are planted, so it is a knee or the hem: it rests on the ground. Sunk: she lies on it, and what she carries is under her
    elif below > 0: f.a = np.vstack([f.a[below:], np.full((below, W), -1)])
    return f.a, j

def curve(pts, n=6):
    """A smooth closed line through points."""
    q = np.array(pts, float); m = len(q); out = []
    for i in range(m):
        a, b, c, d = q[i-1], q[i], q[(i+1) % m], q[(i+2) % m]
        for k in range(n): u = k/n; out.append(b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a))))
    return out
FLUTTER = .55, .75                                                          # how far the skirt waves as she falls, and how strong the light and shade of its waves are. 1, 1 looked violent beside her other actions
def flying(f, p, j):
    """A skirt as she falls, in a wind from below and ahead. It is pressed against the raised thigh in front, and streams up and back behind her like a flag.
    The folds are waves that go the way the wind does, up and back: slanting crests, faint in front, where the cloth hangs in folds from the belt that stay still, and strong behind. Along the hem in front nothing travels, or the skirt would seem to turn."""
    w = j['waist']; ph, knee = p['flying']; far, deep = FLUTTER; stream, side, wind, long = P(-.86, -.51), P(-.45, .89), P(9, 17), 8.5
    def back(x, y): return np.clip((x*stream[0]+y*stream[1]+5)/12, 0, 1.1)     # 0 in front, 1 at the loose end
    def wave(x, y, late=0): return np.sin(2*math.pi*np.hypot(x-wind[0], y-wind[1])/long-ph-late)     # they spread from a point below and ahead of her
    def blow(q): return q+side*(-2.3*far*back(*q)**1.4*wave(*q))
    top = [P(-3.0, -.2), P(-5.2, .9), P(-7.8, 2.1), P(-10.2, 2.9)]; under = curve_open([(-10.2, 2.9), (-9.6, 5.8), (-7.2, 8.6), (-3.8, 10.7), (0, 12.0), (3.6, 12.2), (7.0+.4*knee, 10.8), (8.8+knee, 8.0-.5*knee)]); front = [P(7.4+.7*knee, 4.6-.3*knee), P(5.2+.3*knee, 1.8), P(3.1, -.2)]
    m = len(under); hem, low = [], []
    for i, q in enumerate(under):
        s = i/(m-1); d = q-P(0, 1); d = d/np.hypot(*d); a = math.sin(math.pi*min(1, s*1.02))**.6; u = back(*q); still = .8*math.sin(2*math.pi*2.3*s+.9); go = -1.5*far*min(1, 1.6*u)*wave(*q); q = blow(q); hem.append(q+d*a*(still*(1-min(1, u))+go)); low.append(q+d*a*(max(still, 0)+1.0+.7*u))
    front = [q+P(.5, -.3)*far*-wave(*q) for q in front[:2]]+front[2:]; top = [blow(q) for q in top]; area = lambda pts: f.cover(lambda g, at: g.polygon([at(w+q) for q in pts], fill=255)) > .47
    k = area([P(-2, 3)]+low+[P(3, 3)]); f.lay(k, np.where((YY-w[1]) > 8.0+.35*(XX-w[0]), C['ink'], C['blue0'])); cov = area(top+hem+front); x, y = XX-w[0], YY-w[1]
    u = back(x, y); c = wave(x, y); c = -c-.3*np.sin(2*(2*math.pi*np.hypot(x-wind[0], y-wind[1])/long-ph)+.6)                                               # steeper on the side that meets the wind
    v = np.clip((u-.12)/.42, 0, 1); v = v*v*(3-2*v); c = c*deep; ang = np.degrees(np.arctan2(x, y+4))
    lit = .47+.11*SUN_AT*np.clip(x/8, -1, 1)*(1-v)+c*(.075+.245*v)*np.clip((y+2)/4, .3, 1)+.20*(1-v)*np.cos(np.radians((ang-24)*8.5))*np.clip((y+.5)/6, .25, 1)-.16*(y < 1.2)*(x > -3); f.lay(cov, np.array(ramp('ink blue0 blue1 blue2 blue3'))[np.clip((lit*4.6+.55).astype(int), 0, 4)], 'deep')
def curve_open(pts, n=7):
    q = np.array(pts, float); q = np.vstack([2*q[0]-q[1], q, 2*q[-1]-q[-2]]); out = []
    for i in range(1, len(q)-2):
        a, b, c, d = q[i-1:i+3]
        for k in range(n): u = k/n; out.append(b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a))))
    return out+[q[-2]]
def cloth(f, p, j):
    """A skirt that flies: its outline and what shows of the inside are given from the belt. The folds run from the belt to each low or high point of the hem."""
    w = j['waist']; outer, inner, ridges = p['cloth']; area = lambda pts: f.cover(lambda g, at: g.polygon([at(w+P(*q)) for q in curve(pts)], fill=255)) > .47
    for pts in inner: k = area(pts); f.lay(k, np.where((YY-w[1]) > 9.5+.25*(XX-w[0]), C['ink'], C['blue0']))
    cov = area(outer); x, y = XX-w[0], YY-w[1]; ang = np.degrees(np.arctan2(x, y+5)); lit = .50+.0035*SUN_AT*ang
    for a, wide, up in ridges: lit += up*np.exp(-((ang-a)/wide)**2)*np.clip((y-.5)/4, .1, 1)
    lit -= .20*(y < 1.2); f.lay(cov, np.array(ramp('ink blue0 blue1 blue2 blue3'))[np.clip((lit*4.6+.55).astype(int), 0, 4)], 'deep')
def skirt(f, p, j):
    """A cone of cloth hung from the waist and pushed out by the knees, with folds that run from the belt to the hem."""
    if p.get('flying'): return flying(f, p, j)
    if p.get('cloth'): return cloth(f, p, j)
    hip, waist = j['hip'], j['waist']; up = j['up']; tw = abs(p['turn']); pts = [waist+P(-1.9-.5*tw, 0), waist+P(1.9+.5*tw, 0), hip+P(-3.4-.3*tw, .3), hip+P(2.9+.8*tw, .3)]; lows = []
    for k, a in j['legs']:
        m = k+(a-k)*p.get('length', .36)
        for q, r in ((k, 2.4), (m, 2.9)): pts += [q+P(-r, 0), q+P(r, 0)]
        lows.append(m)
    low = max(m[1] for m in lows); left = min(q[0] for q in pts); right = max(q[0] for q in pts); fl = p['flare']
    pts += [P(left-p['hem']-fl, low-1.2-p['hem']*.5), P(right+fl, (lows[0][1]+1.2 if p['climb'] else low-.6))]   # climbing, the front of the hem lifts with the nearer knee
    if p['back']: pts = [P(min(q[0], p['corner'][0]-.6), q[1]) for q in pts]     # pressed flat against what she leans on
    def hull(ps):
        ps = sorted(map(tuple, ps)); out = []
        for seq in (ps, ps[::-1]):
            h = []
            for q in seq:
                while len(h) > 1 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1])-(h[-1][1]-h[-2][1])*(q[0]-h[-2][0]) <= 0: h.pop()
                h.append(q)
            out += h[:-1]
        return out
    poly = hull(pts); cov = f.cover(lambda g, at: g.polygon([at(q) for q in poly], fill=255)) > .47
    # how far across the cloth, and how far down it, each pixel is
    axis = P((left+right)/2-waist[0]-p['hem']*.4, low-waist[1]); n = np.hypot(*axis); ax = axis/n; side = P(ax[1], -ax[0])
    v = np.clip(((XX-waist[0])*ax[0]+(YY-waist[1])*ax[1])/n, 0, 1.2); u = (XX-waist[0])*side[0]+(YY-waist[1])*side[1]
    lo, hi = np.full(H, 0.), np.full(H, 1.)
    for y in range(H):
        xs = np.where(cov[y])[0]
        if len(xs): lo[y], hi[y] = xs[0], xs[-1]+1
    s = (np.arange(W)[None]+.5-lo[:, None])/np.maximum(1, hi-lo)[:, None]     # 0 at the back, 1 at the front
    ph = (s*2.5+p['fold']+.22*v) % 1                          # each fold: a lit edge, a long slope, then a deep crease
    fold = np.where(ph < .24, .27, np.where(ph < .72, .03, -.27))*np.clip(v*1.7-.12, 0, 1)
    g = 1-s if SUN_AT < 0 else s                                              # 0 on the side away from the sun
    if SUN_AT < 0: fold = np.where(ph > .76, .27, np.where(ph > .28, .03, -.27))*np.clip(v*1.7-.12, 0, 1)
    lit = .40+.24*np.sin((g-.22)*math.pi*.95)-.12*(g < .2)-.16*v+fold
    for k, a in [(min if SUN_AT < 0 else max)(j['legs'], key=lambda q: q[0][0])]: lit += .26*np.exp(-((XX-k[0]-SUN_AT)**2+(YY-k[1]+2)**2)/11)   # the thigh nearest the sun pushes the cloth into the light
    lit -= .22*(v < .10)                                                      # shadow under the belt
    tear = v+.045*np.sin(s*15+p['fold']*6)+.05*np.sin(s*7+2) > 1.03
    cov &= ~(tear & (YY > hip[1]+5)); bil = p.get('billow', 0); inside = np.zeros_like(cov)
    if bil:
        wave = bil*(.5+.5*np.sin(s*7.6+p['fold']*6)); d = (v-(1-wave*.16)); inside = cov & (d > 0) & (d < .10+.05*bil) & (s > .12); cov &= ~(cov & (d >= .10+.05*bil))
    tone = np.clip((lit*4.6+.55).astype(int), 0, 4); q = np.pad(tone, 1, mode='edge'); near = np.stack([q[:-2, 1:-1], q[2:, 1:-1], q[1:-1, :-2], q[1:-1, 2:], tone])
    f.lay(cov, np.array(ramp('ink blue0 blue1 blue2 blue3'))[np.median(near, 0).astype(int)], 'deep'); f.a[inside & cov] = C['ink']

# ---- hair: chains of points that trail behind her --------------------------
# points, thickness, colours, how far it strays from the others, where it starts
STRANDS = ((6, 1.6, 'dark dark red', -1.0, (-2.4, .6)), (7, 1.7, 'dark red copper', 0, (-1.8, -1.6)), (7, 1.15, 'red copper flame', .8, (-.6, -2.6)))
WAVE, BEND = 11.0, 2.4                                                       # length of the wave, and how far it bends the tips, in pixels
def hair_for(poses, loop):
    """All the strands follow one wave. As she moves, the wave runs back along the hair and starts at the scalp."""
    out = []
    for k, p in enumerate(poses):
        ph = 2*math.pi*(k/len(poses)*p.get('waves', 1) if loop else p['wave']); wx, wy = p['wind']; now = []; fast = min(1, .5+math.hypot(wx, wy)/9)
        base = math.degrees(math.atan2(2.6+wy, min(-.5, wx*.62))) % 360      # which way it lies: 90 hangs, 180 streams back
        for n, r, tone, spread, at in STRANDS:
            at = (at[0]-1.1*p['turn'], at[1]+.6*p['turn']); q = P(0, 0); pts = []
            for i in range(n):
                u = (i+1)/n; a = 100+(base-100)*min(1, p['stream']+u*.8)+spread*5*u; bend = BEND*fast*min(1, .35+.9*u); step = 2.0
                if p['whip']: t = u*2; i0 = min(1, int(t)); t -= i0; w0, w1 = p['whip'][i0:i0+2]; a = w0+(w1-w0)*t+spread*(4+11*u)*p.get('tight', 1); bend = .7; step = 2.25*p.get('long', 1)   # thrown: the angle at the scalp, half way and at the tip
                q = q+pol(a, step)
                c0 = q+pol(a+90, bend*(.62+.38*u)*math.sin(2*math.pi*(i+1)*2.0/WAVE-ph+spread*.25))+P(*at); m = np.hypot(*c0)
                if m < 3.3: c0 = c0/max(m, 1e-6)*3.3 if c0[0] < 0 else P(-3.3, c0[1]) if not p['whip'] else c0/max(m, 1e-6)*3.3
                pts.append(c0-P(*at))
            now.append((pts, r, tone, at))
        out.append(now)
    return out

# ---- every pose -------------------------------------------------------------
def pose(**k): return {**BASE, **k}
RUN = ((42, 8), (22, 36), (-6, 26), (-34, 6), (-52, 26), (-26, 104), (34, 126), (66, 78))    # thigh and knee of one leg through a stride
ARM = ((-78, 70), (-62, 62), (-24, 72), (24, 96), (50, 100), (40, 100), (4, 86), (-46, 74))     # upper arm, elbow
RUNS = 14                                                                    # one pose for every update at full speed
def through(keys, t):
    """A smooth way through a ring of key poses."""
    keys = np.array(keys, float); n = len(keys); t = t % n; i = int(t); u = t-i; a, b, c, d = (keys[(i+k) % n] for k in (-1, 0, 1, 2))
    return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*(b-c)+d-a)))
def runs():
    out = []
    for i in range(RUNS):
        t = 8*i/RUNS; a, b, n, m = through(RUN, t), through(RUN, t+4), through(ARM, t), through(ARM, t+4); v = 2*math.pi*i/RUNS
        lean, lift = through(((36, 1), (38, 0), (33, 2), (32, 5)), t % 4)
        out.append(pose(thigh=(a[0], b[0]), flex=(max(2, a[1]), max(2, b[1])), lean=lean, arms=(tuple(n), (m[0]*.95, m[1])), nod=.85, length=.08, lift=max(0, lift), look='dip' if t % 4 < 1.6 else 'level',
                        wind=(-8, -2.9), stream=.9, hem=6+2*math.sin(2*v-.8), fold=i/RUNS))
    return out
def idles():
    """Weight rolls from one leg to the other, the chest lifts, and the free arm and the bow follow a little late."""
    out = []
    for i in range(12):
        v = 2*math.pi*i/12; a, b, c = math.sin(v), math.sin(v-.9), .5-.5*math.cos(v)
        out.append(pose(feet=(-5.6, 5.0), hip=20.9-1.1*c, out=True, hx=-1.1*a, lean=-1.5+1.5*b, arms=((-30-9*b, 46+14*b), (16+7*b, 26+8*b)), look='level',
                        wind=(-4.2+1.2*b, 1.6+.5*b), hem=.8+.8*b, flare=.3+.3*c, fold=.05*a))
    return out
CRAWLS = 12
def crawls():
    """Hands and knees. Each hand moves with the opposite knee, and stays put on the ground for half the cycle. The bow is on her back."""
    out = []
    def limb(t, reach, high):
        t %= 1; return (reach*(1-4*t), 0) if t < .5 else (-reach*math.cos(2*math.pi*(t-.5)), high*math.sin(2*math.pi*(t-.5)))
    for i in range(CRAWLS):
        t = i/CRAWLS; v = 2*math.pi*t
        out.append(pose(knees=(limb(t, 6, 1.0), limb(t+.5, 6, 1.0)), hands=(limb(t+.5, 6, 2.6), limb(t, 6, 2.6)), hip=11.2+.4*math.cos(2*v), lean=79+2*math.sin(v),
                        whip=(214+5*math.sin(v), 104+7*math.sin(v-.8), 114+12*math.sin(v-1.6)), hem=.6+.4*math.sin(2*v), fold=t, length=.3, look='level q', toes=(158, 158)))
    return out
CROUCH = dict(feet=(-7, 5.5), hip=7.4, hx=-5, length=.3, flare=2.2, hem=1, look='level', whip=(196, 118, 104))     # as low as she can get, her arms over her head
AIMS = (('up', -90, -8, 'up'), ('rise', -45, -9, 'up'), ('level', 0, -3, 'level'), ('fall', 45, 5, 'down'), ('down', 90, 10, 'down'))
STAND = dict(thigh=(-15, 21), flex=(3, 10), out=True); AIR = dict(thigh=(2, 60), flex=(62, 84), lift=6, hem=1, flare=.8)
ANIMS = [  # name, whether it repeats, its poses
 ('idle', 1, idles()),
 ('run', 1, runs()),
 ('skid', 0, [pose(feet=(-13, 12), hip=13.0, lean=-13, arms=((-88, 14), (98, 16)), whip=(-172, -128, -52), hem=-1, flare=2.6, fold=.3, toes=(0, -6)),
              pose(feet=(-11.5, 10.5), hip=15.4, lean=-9, arms=((-70, 24), (80, 24)), whip=(-190, -176, -122), hem=-.5, flare=1.8, fold=.42, toes=(0, None)),
              pose(feet=(-7.5, 7), hip=19.2, lean=-4, arms=((-42, 36), (44, 34)), whip=(128, 142, 176), hem=.6, flare=.8, fold=.5)]),
 ('turn', 0, [pose(feet=(-13, 11), hip=13.6, lean=-16, arms=((-60, 10), (104, 14)), whip=(-134, -62, 8), hem=-2.5, flare=2.4, fold=.2, toes=(0, -8), look='down', spin=.95),    # sliding back, already facing the new way. The hair is still going the old way, over her head
              pose(feet=(-13.5, 11.5), hip=12.4, lean=-12, arms=((-84, 12), (92, 18)), whip=(-176, -122, -38), hem=-1, flare=3.2, fold=.34, toes=(0, None), spin=.8),
              pose(feet=(-13.5, 11), hip=12.4, lean=-2, arms=((-96, 14), (64, 34)), whip=(-190, -164, -92), hem=1, flare=3.4, fold=.5, toes=(0, None), spin=.6),
              pose(feet=(-13, 9.5), hip=13.6, lean=12, arms=((-74, 34), (40, 60)), whip=(-190, -206, -146), hem=3, flare=2.4, fold=.66, spin=.4),
              pose(feet=(-13, 7.5), hip=15.6, lean=24, arms=((-40, 60), (30, 84)), whip=(-184, -216, -172), hem=4.5, flare=1, fold=.82, spin=.25)]),
 ('leap', 0, [pose(thigh=(-42, 84), flex=(4, 96), lean=6, arms=((-68, 16), (128, 14)), lift=5, wind=(-3, 4.5), hem=4, look='up', length=.2, toes=(62, None)),
              pose(thigh=(-28, 78), flex=(36, 106), lean=2, arms=((-84, 20), (112, 20)), lift=7, wind=(-3, 3), hem=3, flare=.8, look='up', length=.24)]),
 ('apex', 0, [pose(thigh=(-6, 66), flex=(86, 102), lean=-3, arms=((-100, 14), (100, 18)), lift=8, wind=(-3.4, -1.4), hem=1, flare=2.6, fold=.1)]),
 ('drop', 1, [pose(thigh=(-30+3*i, 34-3*i), flex=(76+8*i, 12), lean=-8, arms=((-126-8*i, 20), (122+8*i, 18)), lift=5, wind=(-3.0+.5*i, -5.2+.7*i), hem=2.5, flare=5.0+1.0*i, length=.18, fold=.16*i, look='down', toes=(None, 30)) for i in range(3)]),
 ('land', 0, [pose(thigh=(30, 78), flex=(122, 116), lean=18, arms=((-96, 22), (40, 10)), wind=(-3.4, -4.6), flare=4, hem=2.5, hx=-1, look='down', length=.4),
              pose(thigh=(12, 58), flex=(72, 88), lean=8, arms=((-52, 36), (48, 40)), wind=(-2.6, -1), flare=2, hem=1.5, hx=-1, look='down')]),
 ('crouch', 1, [pose(arms=((208+3*math.sin(i*math.pi/2), -100), (106+3*math.sin(i*math.pi/2), 100)), nod=1.0, lean=36+1.6*math.sin(i*math.pi/2), fold=.02*i, **CROUCH) for i in range(4)]),
 ('lower', 0, [pose(knees=((-1, 0), (4.5, 1.5)), hands=((3, 1.5), (7, 0)), hip=11.6, hx=-2, lean=52, whip=(204, 116, 112), hem=.8, length=.3, look='level q', toes=(120, 120))]),
 ('crawl', 1, crawls()),
 ('slide', 1, [pose(thigh=(86, 80), flex=(4+2*i, 150), hip=6.8, lean=-47, hands=((-4-i, 0), None), arms=(None, (96+8*i, 26)), hx=-3, nod=.15, wind=(-2.8, -.4+.8*i), stream=.5, hem=2+i, fold=.2*i, length=.42, toes=(-34, None)) for i in range(2)]),
 ('rise', 0, [pose(thigh=(2, 78), flex=(86, 84), hip=13.5, lean=20, hands=((-2, 2), None), arms=((-30, 20), (56, 44)), wind=(-5, -.6), hem=3, look='level', length=.25, toes=(50, None))]),
]
# hanging from a ledge and hauling herself up. Everything is measured from the corner of the ledge: across, then up
HAUL = (  # where she stands (as the game sees it), her hips, her lean and turn, her hands (nearer first), her nearer knee and ankle, her far knee and ankle, her hair, where she looks
 ((-8, -47), (-6.5, -26), 2, .2, ((1.4, .4), (2.6, -.4)), None, (-8, -45.4), None, (-5, -44), (112, 98, 92), 'up'),
 ((-8, -39), (-6.8, -17.5), 4, .3, ((1.4, .5), (2.6, -.4)), None, (-6, -32), None, (-8, -36.5), (146, 108, 94), 'up'),               # she pulls, and the nearer knee starts to rise
 ((-7, -30), (-6.4, -9), 6, .45, ((2, .7), (3, -.4)), (3.4, -2), (3.6, -11), None, (-7, -28), (160, 118, 96), 'up'),                # knee high, her chest at the edge
 ((-5, -21), (-4.6, -.6), 24, .45, ((3.4, .8), (6, -.2)), (5.2, 7.6), (10.4, 1.7), None, (-7, -19), (184, 122, 98), 'level'),                 # that foot is planted on top
 ((0, -11), (-.4, 5.6), 44, .3, ((6, 1), (13.5, .4)), (10, 10.2), (10.4, 1.7), None, (-8.5, -9), (200, 128, 100), 'dip'),               # her weight goes over it
 ((4, -4), (3.4, 10.4), 42, .3, ((13, 9), (15, 6)), (12, 10.6), (10.4, 1.7), (3.4, .8), (-5, 4), (192, 138, 110), 'dip'),                      # the other leg follows
 ((8, 0), (6.6, 16.2), 20, .3, ((9, 9), (15, 11)), None, (10.4, 1.7), None, (3, 1.7), (170, 140, 128), 'level'))
HAULS, HOLD = len(HAUL)-1, 3                                                 # poses, and how many updates each is shown for. She stays still for all of them, so her hands don't slide
def hauled(n, sway=0):
    """One pose of the haul: 0 is hanging, the last is on her feet."""
    o, hip, lean, turn, hands, *legs, hair, look = HAUL[n]; o, hip, hair = (np.array(v, float) for v in (o, hip, hair)); out = []
    for i in (0, 1):
        k, a = legs[2*i:2*i+2]
        if k is None: q, e = ik(P(hip[0]+(i*2-1)*turn*.8, -hip[1]), P(a[0], -a[1]), 10.1, 10.1, -1); k, a = (q[0], -q[1]), (e[0], -e[1])
        out.append((tuple(k-o+(sway*(.8, .5)[i], 0)), tuple(a-o+(sway*(1.6, 1)[i], 0))))
    hip = hip-o+(sway*.5, 0)
    return tuple(int(v) for v in o), pose(hip=hip[1], hx=hip[0], lean=lean+sway, spin=turn, grip=[tuple(q-o) for q in np.array(hands)], climb=out, corner=tuple(-o), whip=tuple(hair+(0, 3*sway, 6*sway)), look=look,
        length=(.3, .3, .08, .06, .06, .2, .3)[n], hem=.8, flare=.6, toes=((42, 40, 20, 0, 0, 0, None)[n], None if n == HAULS else 48), fold=.06*n)
CLIMB = [hauled(n) for n in range(1, HAULS+1)]
PATH = [hauled(0)[0]]+[o for o, _ in CLIMB]                                  # where she is while she hangs, then in each pose, for the game
ANIMS += [('hang', 1, [hauled(0, math.sin(i*math.pi/2))[1] for i in range(4)]), ('haul', 0, [p for _, p in CLIMB])]
def aimed(tag, legs, wind, pulls):
    for name, a, lean, look in AIMS:
        ps = [pose(**{**legs, 'weapon': 'bow', 'aim': a, 'pull': q, 'loose': q > 1, 'lean': lean, 'look': look, 'wind': wind, 'bend': (1, 1)}) for q in pulls]
        ANIMS.append((f'{tag} {name}', 0, ps))
aimed('bow', STAND, (-1.5, 0), (.35, 1, 1.2)); aimed('air bow', AIR, (-2.5, -1), (1, 1.2))
# the sickle: wound up, then swept from behind her, between her and us, to beyond her far side. Her body turns with it, from facing us to showing her back
SWEEP = 23.5                                                                 # how far out the tip travels
#  each pose: where the blade is on its path, how far her body is turned, her lean, her other arm, her hair, and her legs
MID = ((190, .95, -17, (100, 6), (120, 100, 70), dict(feet=(-10, 8), hip=17.4, hem=-1)),
       (136, .75, -9, (82, 16), (140, 150, 150), dict(feet=(-11, 9), hip=16.4, hem=-1)),
       (52, .1, 13, (-14, 24), (184, 176, 160), dict(feet=(-13, 11), hip=14.4, hem=2, flare=1.6)),
       (0, -.55, 25, (-84, 8), (200, 196, 176), dict(feet=(-13.5, 13), hip=12.6, hem=4, flare=2.6)),
       (-38, -.95, 21, (-104, 14), (186, 214, 286), dict(feet=(-9, 14), hip=13.6, hem=-1, flare=4.4)))
def swiped(name, path, tilt, looks):
    ps = []
    for k, (t, spin, lean, far, whip, legs) in enumerate(path):
        u = swing(t, tilt, 1)-swing(t, tilt, 0); g = swing(t, tilt, 13.2)-swing(t, tilt, 0)*.4      # the arm is always straight: it only looks shorter as it points at us
        ps.append(pose(**{'weapon': 'sickle', 'aim': math.degrees(math.atan2(u[1], u[0])), 'arms': ((math.degrees(math.atan2(g[0], g[1])), 5 if t > 90 else -4), far), 'reach': max(.62, np.hypot(*g)/13), 'short': np.hypot(*u), 'spin': spin, 'lean': lean, 'look': looks[k],
                          'whip': whip, 'fold': .13*k, 'side': 1 if t > 90 else -1, 'swing': None if not k else (path[k-1][0] if k < 4 else 24, t, tilt), **legs}))
    ANIMS.append((name, 0, ps))
swiped('sickle level', MID, 0, ['level']*5)
# in the air: over her head and down, her whole body snapping shut behind it
CHOP = ((-138, .8, -24, (112, 8), (100, 60, 20), dict(thigh=(-34, 18), flex=(84, 88), hem=-1, flare=1.4)),
        (-96, .7, -12, (118, 12), (120, 138, 160), dict(thigh=(-22, 30), flex=(92, 92), hem=0, flare=2)),
        (-34, .35, 14, (40, 30), (190, 210, 220), dict(thigh=(-30, 36), flex=(66, 92), hem=2, flare=2.4)),
        (34, .1, 38, (-60, 14), (222, 246, 222), dict(thigh=(-34, 28), flex=(60, 84), hem=4, flare=2.4)),
        (72, .15, 46, (-112, 14), (204, 236, 296), dict(thigh=(-32, 38), flex=(66, 94), hem=2, flare=3)))
ANIMS.append(('air sickle', 0, [pose(weapon='sickle', over=True, aim=t+(12 if k > 1 else -8), hold=(t+(-38, -58, -38, -12, -30)[k], 1), arms=((90-t, -5), far), reach=1.03, spin=spin, lean=lean, look=('up', 'up', 'level', 'chop', 'chop')[k], whip=whip, lift=7, length=.2, fold=.13*k, side=1,
                                     swing=None if not k else (CHOP[k-1][0] if k < 4 else 40, t, 0), **legs) for k, (t, spin, lean, far, whip, legs) in enumerate(CHOP)]))
ANIMS.append(('parry', 0, [pose(weapon='sickle', aim=-62, near=(6.5, -1), arms=(None, (36, 84)), lean=-12, feet=(-12, 8), hip=16.6, wind=(-1, 0), side=1, flare=1),
                           pose(weapon='sickle', aim=-84, near=(11, -6), arms=(None, (-40, 50)), lean=4, feet=(-13, 11), hip=16.0, wind=(-4, -1), hem=2, side=1, flare=1.6, swing=(-75, -28, -30))]))
# stopped by an obstacle: she leans on it to rest, her far arm behind it, breathing hard and looking back over her shoulder
def leant(s, h): return pose(feet=(-12, 0.5), hip=16.8+.5*s, hx=-2.8, lean=18-3*s, grip=((2.6, 25.6+.6*s), (12, 27)), corner=(6, 30), back=True, whip=(60, 24-5*h, 40-9*h), hem=.4+.3*h, flare=1.1, fold=.3+.03*h, look='level' if s > -.5 else 'down', nod=.5, spin=.7, toes=(0, None))
ANIMS.append(('brace', 0, [leant(math.sin(i*math.pi/2), math.sin(i*math.pi/2-1.1)) for i in range(4)]))
# being hit. She always turns to face it, so the blow comes from ahead: she folds round it, is thrown back, then catches herself
ANIMS += [('hit', 0, [
  pose(feet=(-11, 6), hip=16.6, hx=-5.5, lean=30, arms=((64, 8), (84, 4)), whip=(-112, -22, 34), hem=-3.5, flare=1.4, fold=.2, toes=(None, -16), look='down', spin=.5),
  pose(feet=(-13, 8), hip=15.4, hx=-4.5, lean=-32, nod=1.3, arms=((-74, 24), (112, 26)), whip=(-168, -138, -84), hem=-1.5, flare=2.2, fold=.4, toes=(0, -34), look='up', spin=.8),
  pose(feet=(-12.5, 7), hip=13.8, hx=-3, lean=20, arms=((-6, 104), (66, 30)), whip=(196, 142, 98), hem=1, flare=1.8, fold=.55, toes=(0, None), look='dip', spin=.4)]),
 ('air hit', 0, [
  pose(thigh=(62, 78), flex=(18, 30), lean=38, arms=((70, 6), (88, 4)), lift=8, whip=(-112, -22, 34), hem=-2, flare=1.2, length=.3, fold=.2, look='down', spin=.5, toes=(-20, -20)),
  pose(thigh=(28, 58), flex=(66, 34), lean=-42, nod=1.2, arms=((-104, 18), (134, 18)), lift=8, whip=(-176, -148, -96), hem=0, flare=2.6, length=.3, fold=.4, look='up', spin=.85, toes=(None, 10))])]

# knocked flat by the last blow: her feet leave the ground, she lands on her back with her legs in the air, and lies there. Then up on an elbow, and over onto her hands and knees (lower)
def lies(s): return pose(thigh=(133+1.5*s, 106), flex=(104+3*s, 52), hip=1.9, hx=6, lean=-82+2*s, nod=1, arms=((92-3*s, 6), (-112, 26)), whip=(186, 112, 60), sunk=True, hem=.5, flare=1, length=.2, fold=.3+.02*s, look='flat', spin=.15, toes=(0, -30))
ANIMS.append(('fall', 0, [
  pose(thigh=(50, 74), flex=(26, 40), hip=15.5, hx=1, lean=-46, nod=1.1, arms=((-112, 14), (128, 16)), whip=(-150, -118, -70), hem=-1, flare=2.6, length=.3, fold=.4, look='up', spin=.6, toes=(-30, -40)),
  pose(thigh=(134, 110), flex=(56, 34), hip=3.6, hx=4, lean=-76, nod=1.1, arms=((-150, 20), (150, 20)), whip=(-140, -100, -60), sunk=True, hem=-1.5, flare=2, length=.25, fold=.5, look='flat', spin=.4, toes=(-60, -70)),
  lies(0), lies(1),
  pose(thigh=(122, 98), flex=(96, 34), hip=2.2, hx=6, lean=-46, nod=.5, arms=((-30, 6), (34, 40)), whip=(170, 112, 96), sunk=True, hem=.6, flare=1, length=.2, fold=.35, look='level', spin=.4, toes=(0, -30))]))

# ---- the pull-up, with both of them. Everything is measured from the corner of the ledge: across (she is on the right), then up
PULL = (  # updates | his: where he stands, hips, lean, feet (bad, good), knees, hands (nearer, torch), torch, look | her: where she stands, hips, lean, hands, knees, ankles, hair, look
 (8, (-8, -48), (-8, -28.4), 3, ((-9.5, -48), (-5, -47)), (None, None), ((-2.4, -5.5), (-15, -17)), -96, 'up', 12, (15, 7.2), 97, ((-1.6, -4.6), (-1, -3)), ((8.6, 1.4), (11, 1.4)), ((18.5, 1.6), (21, 1.6)), (214, 112, 98), 'down'),
 (6, (-8, -44), (-7.6, -25.6), 6, ((-7, -43), (-1.8, -37)), (None, None), ((-1.6, -4.6), (-15, -14)), -100, 'up', 12, (15.4, 7.6), 95, ((-1.6, -4.6), (-1, -3.2)), ((8.8, 1.4), (11.2, 1.4)), ((18.7, 1.6), (21.2, 1.6)), (214, 118, 100), 'down'),
 (6, (-7, -36), (-7.2, -18.4), 8, ((-7.5, -35.5), (-1.8, -27)), (None, None), ((.8, 1.6), (-13, -4)), -92, 'up', 14, (19.4, 8), 72, ((.8, 1.6), (1.8, 2.4)), ((12, 1.4), (14.2, 1.4)), ((22, 1.6), (24.2, 1.6)), (204, 124, 100), 'down'),
 (4, (-5, -26), (-5, -8.6), 24, ((-8, -25), (3.4, 0)), (None, (1.4, 5.4)), ((8.2, 9), (-13, 5)), -98, 'side', 18, (22.4, 9.4), 36, ((8.2, 9), (9.2, 9.4)), (None, (24.5, 1.4)), ((13.2, 0), (33.5, 1.6)), (190, 132, 104), 'level'),
 (4, (-2, -18.5), (-2.2, -1.4), 34, ((-7.8, -17.4), (6.4, 0)), (None, (4.4, 9.4)), ((12.8, 10.6), (-8.4, 9)), -101, 'side', 21, (23.8, 8.8), 12, ((12.8, 10.6), (13.8, 11)), (None, None), ((15.4, 0), (33, 1)), (172, 120, 100), 'level'),
 (4, (1, -11), (.2, 5.4), 42, ((-7.4, -9.6), (9.8, 0)), (None, None), ((17.3, 12), (-3.5, 13)), -104, 'side', 24, (25, 9.6), -13, ((17.3, 12), (18.2, 12.6)), (None, None), ((17, 0), (32, 0)), (150, 112, 96), 'level'),
 (6, (6, 0), (6, 12), 30, ((-1, 3.4), (10, 0)), (None, None), ((21, 18.6), (.5, 19)), -100, 'side', 28, (30, 16.8), 8, ((21, 18.6), (22, 18)), (None, None), ((23, 0), (36, 0)), (166, 122, 98), 'level'),
 (6, (9, 0), (9, 18), 10, ((3, 0), (14, 0)), (None, None), None, -72, 'turned', 36, (36, 19.4), -1, None, (None, None), ((30.6, 0), (41, 0)), (120, 100, 92), 'level'))
def pulling(n):
    """Her pose, and how far she is from the corner. She faces him, so ahead is towards him."""
    o, hip, lean, hands, knees, ankles, hair, look = PULL[n][9:]; d = lambda q: (o-q[0], q[1]); legs = []
    for i, (k, a) in enumerate(zip(knees, ankles)):
        a = d((a[0], a[1]+(1.7 if a[1] == 0 else 0))); q = (ik(P(d(hip)[0]+(i*2-1)*.3, -hip[1]), P(a[0], -a[1]), 10.1, 10.1, -1)[0]*(1, -1)) if k is None else d(k); legs.append((tuple(q), a))
    return pose(hip=hip[1], hx=o-hip[0], lean=lean, spin=.3, climb=legs, whip=hair, look=look, toes=(120 if n < 3 else 0, 120 if n < 5 else 0), hem=.6, flare=1, length=.3, fold=.1*n, nod=.3 if lean > 60 else .5, wave=.15*n, **(dict(grip=[(d(q)[0], q[1]) for q in hands]) if hands else dict(arms=((-26, 40), (14, 30))))), o
ANIMS.append(('lift', 0, [pulling(n)[0] for n in range(len(PULL))]))

# how far she turns to the camera. The run stays side on
TURN = {'idle': .95, 'run': .12, 'skid': .6, 'leap': .7, 'apex': .8, 'drop': .85, 'land': .7, 'crouch': .7, 'crawl': .2, 'slide': .5, 'rise': .45, 'bow': .9, 'air': .85, 'lower': .4, 'sickle': .85, 'parry': .9, 'hang': .2, 'haul': .2, 'brace': .35, 'lift': .3, 'fall': .4}
for name, loop, poses in ANIMS:
    for k, p in enumerate(poses):
        p['turn'] = TURN[name.split()[0]] if p['spin'] is None else p['spin']
        if not loop: p['wave'] = .15+.3*k
SUN = {'ink': 'tan', 'dark': 'tan', 'tan': 'light', 'skin': 'light', 'red': 'copper', 'copper': 'flame', 'blue0': 'skin', 'blue1': 'skin', 'blue2': 'light', 'blue3': 'light', 'linen0': 'light', 'linen1': 'white'}
def sunlit(a, left=False):
    """A finished frame, turned the way she faces, with a warm edge on the side of the low sun: always the right of the screen."""
    a = a[:, ::-1] if left else a; g = np.pad(a >= 0, 1); edge = (a >= 0) & ~g[1:-1, 2:] & g[1:-1, :-2]; out = a.copy()
    eye = (a == C['dark']) & np.isin(np.roll(a, 1, 1), SKIN)                 # her eye is at the front of her face, and must stay dark
    for k, v in SUN.items(): out[edge & ~eye & (a == C[k])] = C[v]
    return out
def box(a): ys, xs = np.where(a >= 0); return xs.min(), xs.max()+1, ys.min(), ys.max()+1

def picture(a, scale=1, back=(74, 58, 92)):
    rgb = np.vstack([PALETTE, [back]]).astype(np.uint8)[a]; return Image.fromarray(rgb).resize((a.shape[1]*scale, a.shape[0]*scale), Image.NEAREST)
def crop(a): return a[4:76, 14:82]
def in_game(a):
    """A finished frame as RGB in the colours it has in the game, which convert.py in prototype step 2 gives it: an orange nearer red, gold sun on her clothes, and tan for the dullest linen."""
    cloth = np.isin(a, [C[n] for n in ('blue0', 'blue1', 'blue2', 'blue3', 'linen0', 'linen1', 'white')]); t = sunlit(a); gold = (t == C['light']) & cloth
    t = np.where(t == C['linen0'], C['tan'], t); pal = np.vstack([PALETTE, [(74, 58, 92)]]).astype(np.uint8); pal[C['flame']] = 255, 85, 17; out = pal[t]; out[gold] = 238, 187, 102
    return out
