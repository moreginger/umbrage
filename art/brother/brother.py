#!/usr/bin/env python3
"""Draws her younger brother with the same tools as the heroine: a village lad in a rolled-up shirt, a jerkin, plum trousers and a plum scarf, with a bandage on his bad leg.
Every pose is drawn twice, lit from ahead and from behind, as the low sun is always on the right of the screen. Each pixel remembers its garment, so everything keeps its colours in both of the ways the game shows him:
shared() is what the blitter draws, in the four colours of the front layer that never change. own() is what a joined pair of his sister's sprites draws on top, in her colours, whenever she can spare one.
Every pose also says where the flame of his torch goes. The flame is a sprite. Below it, the same sprite adds cream and gold while there is no pair for him."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../heroine'))
import heroine as H, heroine_drawing as HD
from heroine import P, pol, leg, ik, ramp, XX, YY, C, OX, OY
INK, STAGE, TAN, STAGE2, PURPLE, BROWN, STAGE3 = range(1, 8); CREAM, GOLD, ORANGE = 8, 9, 10       # 1 to 7 are the front layer's, and he uses the fixed four. The last three are his own sprite's
THIGH, SHIN, UPPER, FORE = 8.5, 8.5, 5.8, 5.7                                 # hers are 10.1, 10.1, 6.9 and 6.7. He stands 39 pixels high
STICK = 7.5                                                                   # how far the torch sticks out of his hand
NO, HAIR, FACE, SHIRT, JERKIN, TROUSERS, BOOT, BANDAGE, SCARF, ARM, BELT, TORCH = range(12)        # what a pixel is part of
HEADS = dict(turned='...rccr. .rrrccrr rrcrrrcr .rrrrsss rrdsdsds .ddtssss ...tsss. ...ts...', side='...rccr. .rrrccrr rrcrrrcr .rrrrrss rrdrrsds .ddrtsss ...ttss. ...ts...',
             down='...rccr. .rrrccrr rrcrrrcr .rrrrrsr rrdrrrss .ddrrtsd ...rtss.')
HEADS['up'] = HEADS['side']; HEADS['lying'] = ' '.join(''.join(row[7-i] for row in HEADS['side'].split()) for i in range(8))     # on his back: turned a quarter
KEY = dict(d='dark', t='tan', s='skin', r='red', c='copper')
BASE = dict(hip=(0, 19.6), lean=0, turn=.8, nod=.5, feet=((-4.5, 0), (4.6, 0)), knees=(None, None), toes=(0, 0), near=(-12, 20), far=(38, 92), hands=(None, None), torch=-74, look='turned', flutter=0, corner=None, bend=(1, 1))
class Drawn(np.ndarray): garment = fire = None                                # a picture in his sister's colours that knows its garments, and the fire of the torch when he swings it
unit = lambda v: v/max(1e-6, np.hypot(*v))
def draw(left=False, **k):
    """hip: across, and up from the ground. feet: each ankle, the nearer leg first, measured to the sole. near, far: the upper arm's angle and how far the elbow bends, or hands: where they are. flutter: the end of his scarf.
    He always faces right here. left: he will be turned round, so the light comes from behind him."""
    p = {**BASE, **k}; sun = -1 if left else 1; HD.light(sun); f = H.Pic(); mat = np.zeros(f.a.shape, int)
    hip = P(p['hip'][0], -p['hip'][1]); a = math.radians(p['lean']); up = P(math.sin(a), -math.cos(a)); ah = P(-up[1], up[0]); t = p['turn']; wide = .5*t
    sh, neck = hip+up*11.3, hip+up*12.7; hd = hip+up*12.6+pol(-90+p['lean']*p['nod'], 3.5); legs = []; arms = []
    for i, (x, y) in enumerate(p['feet']):
        root = hip+P((i*2-1)*t*.9, 0); e = P(x, -y-1.6); q = p['knees'][i]; legs.append((root, *ik(root, e, THIGH, SHIN, -1)) if q is None else (root, P(q[0], -q[1]), e))
    for i, (r, q, g) in enumerate(zip([sh-ah*2.5*t-up*.3+P(-.3, .3)*(1-t), sh+ah*2.1*t-up*.4+P(.8, .2)*(1-t)], (p['near'], p['far']), p['hands'])):
        if g is not None: arms.append((r, *ik(r, P(g[0], -g[1]), UPPER, FORE, p['bend'][i])))
        else: e = r+leg(q[0], UPPER); arms.append((r, e, e+leg(q[0]+q[1], FORE)))
    # the same tools as hers, but they note the garment
    def tube(m, *a): c = f.tube(*a); mat[c] = m; return c
    def dot(m, q, c): f.dot(q, c); mat[int(round(q[1]+OY)), int(round(q[0]+OX))] = m
    def line(m, a, b, c):
        n = int(max(abs(b-a)))+1
        for i in range(n+1): dot(m, a+(b-a)*i/n, c)
    def seam(c, on, over, col):                                               # a dark line round a part, where it lies over another
        n = np.zeros_like(c); n[:, 1:] |= c[:, :-1]; n[:, :-1] |= c[:, 1:]; f.a[n & ~c & np.isin(on, over)] = C[col]
    def arm(i):
        r, e, h = arms[i]; near = i == 0; g = unit(h-e); before = mat.copy()
        c = tube(ARM, [e, h], [1.3, 1.0], ramp('tan skin skin' if near else 'tan tan skin'), None, 0)
        c |= tube(SHIRT, [r, r+(e-r)*.5, e+g*.4], [1.55, 1.75, 1.6], ramp('linen0 linen1 white white' if near else 'linen0 linen0 linen1 white'), None, .03)
        q = e+g*1.2; n = P(-g[1], g[0]); line(SHIRT, q-n*1.3, q+n*1.3, 'linen1' if near else 'linen0'); dot(ARM, h+g*.6, 'skin')      # the rolled cuff, and the fist
        if near: seam(c | (mat != before), before, (JERKIN, TROUSERS, BELT), 'dark')
    def limb(i):
        r, k, e = legs[i]; v = e-k; near = i == 0; to = p['toes'][i]; at = lambda x, y: e+pol(to, x)+pol(to+90, y); cloth = ramp('ink dark dark dark')
        c = tube(TROUSERS, [r, k], [2.4, 1.85], cloth, None, .06); c |= tube(TROUSERS, [k, k+v*.6], [1.8, 1.5], cloth, None, .02 if near else .06)
        if near: seam(c, mat, (TROUSERS,), 'ink')
        boot = ramp('dark tan tan tan' if near else 'dark dark tan tan'); tube(BOOT, [k+v*.52, e], [1.75, 1.35], boot, None, .05)
        foot = f.cover(lambda g, q: g.polygon([q(z) for z in (at(-1.4, -1.3), at(1.1, -1.3), at(1.6, -.2), at(3.7, .6), at(4, 1.7), at(-1.6, 1.7))], fill=255)) > .45
        f.lay(foot, boot[-1]); mat[foot] = BOOT; sole = foot.copy(); sole[:-1] &= ~foot[1:]; f.a[sole] = C['ink']
        n = unit(v); s = P(-n[1], n[0]); q = k+v*.52; line(BOOT, q+n*1.1-s*1.3, q+n*1.1+s*1.3, 'dark'); line(BOOT, q-s*2, q+s*2, 'skin' if near else 'tan')      # the turned-down top of the boot
        d = unit(k-r); s = P(-d[1], d[0]); s = s if s[0]*sun < 0 else -s
        for w, x, y in ((.45, 1.5, 0), (1, 1.2, .2), (1, .4, .4)) if near else ((.8, 1.4, 0), (1, 1.2, .2)):      # folds in the cloth: on the side away from the sun, and across the knee
            q = r+(k-r)*w+s*x+P(0, y); i, j = int(round(q[1]+OY)), int(round(q[0]+OX))
            if mat[i, j] == TROUSERS: f.a[i, j] = C['ink']
        if near: tube(BANDAGE, [r+(k-r)*.62, r+(k-r)*.80], [2.0, 1.95], ramp('linen1 white white'), None, .1)
    g = arms[1][2]; tip = g+pol(p['torch'], STICK); line(TORCH, g-pol(p['torch'], 3), tip, 'tan'); line(TORCH, g+pol(p['torch'], STICK-2.5), tip, 'skin')
    arm(1); limb(1); limb(0); T = ramp('dark tan tan')
    J = tube(JERKIN, [hip+up, hip+up*6.5, sh-up*.8], [2.35+wide, 2.25+wide, 2.45+wide], T, 'soft', .02)
    for q in (1, 0): J |= tube(JERKIN, [hip+up, hip+(legs[q][1]-legs[q][0])*.30], [2.5+wide, 2.55], T, None, 0)
    v = (XX-hip[0])*up[0]+(YY-hip[1])*up[1]; u = ((XX-hip[0])*ah[0]+(YY-hip[1])*ah[1])*sun; J &= mat == JERKIN      # the jerkin in broad patches: dark down its back and along the hem, light on the chest
    f.a[J] = C['tan']; f.a[J & ~np.roll(J, sun, 1)] = C['dark']; f.a[J & (v > 1.2) & (v < 2)] = C['dark']; f.a[J & (v > 6) & (v < 10) & (u > 1) & (u < 2.6)] = C['skin']; f.a[J & ~np.roll(J, -1, 0) & (v < 0)] = C['dark']
    b = 2.1+wide; line(BELT, hip+up*3-ah*b, hip+up*3+ah*b, 'ink'); dot(BELT, hip+up*3+ah*(1.2-.6*t), 'light')
    line(SHIRT, sh+ah*(.7+.6*t)-up*.3, sh+ah*(.9+.5*t)-up*3, 'white'); line(SHIRT, sh+ah*(1.7+.6*t)-up*.3, sh+ah*(1.6+.5*t)-up*1.6, 'linen1')     # his shirt shows where the jerkin is open
    tube(ARM, [sh+ah*.4, neck+up+ah*.4], [1.2, 1.1], ramp('dark skin skin'), None, -.2)
    q = sh+up-ah*1.6; w = p['flutter']                                        # the loose end of the scarf behind him, then the scarf round his neck
    line(SCARF, q, q+P(-2.2, 1+w*.4), 'dark'); line(SCARF, q+P(0, 1), q+P(-2.4, 2.2+w*.4), 'dark'); line(SCARF, q+P(-2.6, 1.6+w*.5), q+P(-5.2, 1.4-w), 'dark'); line(SCARF, q+P(-2.8, 2.6+w*.5), q+P(-5.4, 3-w), 'dark'); dot(SCARF, q+P(-3.6, 2.4+w*.2), 'ink')
    q = sh+up*1.3+ah*.3; w = 1.9+.5*t
    line(SCARF, q-ah*w+up*.5, q+ah*w+up*.5, 'dark'); line(SCARF, q-ah*(w+.3)-up*.6, q+ah*(w+.3)-up*.6, 'dark'); line(SCARF, q-ah*w-up*1.7, q+ah*(w-.4)-up*1.7, 'dark'); dot(SCARF, q-ah*w-up*.6, 'ink'); dot(SCARF, q+ah*.6-up*1.7, 'ink')
    x0, y0 = int(round(hd[0]))-4, int(round(hd[1]))-4
    for j, row in enumerate(HEADS[p['look']].split()[:7]):                      # the scarf hides the rest of his neck
        for i, ch in enumerate(row):
            if ch == '.': continue
            if left: ch = {'c': 'r', 'r': 'c'}[ch] if ch in 'cr' and i < 3 else 'r' if ch == 'c' and i > 4 else ch       # the light on his hair changes sides
            dot(HAIR if ch in 'rc' or (ch == 'd' and i < 3) else FACE, P(x0+i, y0+j), KEY[ch])
    arm(0); f.tidy(); keep = f.a.copy(); f.edges(); calm = np.isin(mat, (TROUSERS, SCARF, BOOT, BANDAGE, JERKIN, SHIRT)); f.a[calm] = keep[calm]; f.a[(mat == TROUSERS) & (f.a > 1)] = C['dark']; f.a[f.a < 0] = -1
    if not p['corner']: f.a[OY+1:] = -1
    HD.light(1); a = f.a.copy().view(Drawn); a.garment = mat; return a, (tip[0], tip[1])

# ---- the two ways the game shows him, each with a warm edge on the side of the sun. Both still face right
def lit(a, left):
    """The edge, in his sister's colours. On plum it is 'red' for now, as neither way has a colour for it, and the scarf has none."""
    t = H.sunlit(np.asarray(a), left); t = t[:, ::-1] if left else t; t = t.copy(); m, edge = a.garment, t != np.asarray(a)
    t[edge & (m == TROUSERS)] = C['red']; k = edge & (m == SCARF); t[k] = np.asarray(a)[k]; t[(m == BOOT) & (t == C['light'])] = C['skin']; return t, m
def shared(a, left=False):
    """In the four colours he shares with the beast, and the three of his own sprite. Where that sprite can't be, cream and gold become tan: see accents.py."""
    t, m = lit(a, left); on = lambda *q: np.isin(t, [C[x] for x in q]); plum = (m == TROUSERS) | (m == SCARF); o = np.where(t >= 0, BROWN, 0)
    o[on('ink')] = INK; o[on('dark')] = PURPLE; o[on('skin')] = TAN; o[on('light')] = GOLD; o[on('white', 'linen1')] = CREAM
    o[np.isin(m, (FACE, BOOT)) & on('dark')] = INK; o[plum & on('red')] = TAN; o[(m == JERKIN) & on('skin')] = BROWN
    return o if a.fire is None else np.where(a.fire > 0, a.fire, o)
def own(a, left=False):
    """In his sister's colours, by their numbers in heroine.py. 15 is the gold of the sun, and -1 is clear. She has no plum, so the sprites stay clear there, and the blitter's shows. The second result is his hair, which matters most."""
    t, m = lit(a, left); plum = (m == TROUSERS) | (m == SCARF); t[t == C['light']] = 15; k = plum & (t == C['red']); t[plum & (t == C['dark'])] = -1; t[k] = C['skin']
    if a.fire is not None:
        for v, n in ((CREAM, C['white']), (GOLD, 15), (ORANGE, C['flame'])): t[a.fire == v] = n
    return t, m == HAIR

# ---- standing, and the limp: long on his good leg, the far one. The bad one stays stiff, drags low, and is only trusted for a short step, when his body drops over it
FLAP = (0, .6, 1, .6, 0, -.4, -.8, -.4, 0, .3)                                # the scarf as he moves
def idle(i, left): return draw(left, hip=(-.3*i, 18.2-.7*i), lean=1+i, feet=((-3.8, 0), (4, 0)), near=(-18-2*i, 30+4*i), far=(70, 72), torch=-84)
STEPS, STRIDE = 10, 4                                                         # pictures, and how far he goes in each: each foot moves back by as much while it is on the ground
def limp(t, left):
    good = ((11, 0), (7, 0), (3, 0), (-1, 0), (-5, 0), (-9, 0), (-11, 3.5), (-6, 5.5), (2, 5), (8, 2.4))[t]
    bad = ((-10, 1), (-10, 2.6), (-6, 2.6), (-1, 2), (4, 1.6), (7, 0), (3, 0), (-1, 0), (-5, 0), (-9, 0))[t]
    hip = (18.2, 18.6, 19.0, 19.1, 18.8, 18.2, 17.3, 16.7, 17.0, 17.8)[t]; lean = (9, 6, 4, 4, 7, 12, 19, 23, 20, 14)[t]
    near = ((-22, 34), (-16, 34), (-8, 32), (0, 30), (8, 26), (14, 20), (18, 14), (18, 12), (8, 20), (-10, 30))[t]     # his hand goes to the bad leg as it takes his weight
    far = (34, 36, 38, 40, 42, 42, 36, 31, 29, 31)[t]; toes = ((26, 20, 10, 4, -8, 0, 0, 0, 0, 14)[t], (0, 0, 0, 0, 0, 16, 40, 26, 6, -10)[t])
    return draw(left, hip=(0, hip), lean=lean, turn=.3, feet=(bad, good), toes=toes, near=near, far=(far, 94), look='down' if t in (6, 7, 8) else 'side', nod=.7, flutter=FLAP[t], torch=-72+(0, 2, 4, 3, 1, -2, -7, -9, -7, -3)[t])
def ward(left): return draw(left, hip=(-2.5, 16.2), lean=-9, turn=.7, feet=((-9.4, 0), (6, 0)), near=(-36, 30), far=(84, 22), torch=-58)
def drop(left): return draw(left, hip=(0, 18), lean=4, turn=.4, feet=((-6.4, 4.5), (5.6, 7)), toes=(34, 20), near=(-70, 30), far=(70, 60), torch=-84, look='down')
# ---- the low walk, for tunnels: his knees bent deep, his back at an angle, the torch in front. He waits on one knee
DUCKS, SHUFFLE = 8, 3.5
def duck(i, left):
    v = 2*math.pi*i/DUCKS
    def foot(t, high): t %= 8; return (7-3.5*t, 0) if t < 5 else (-10.5+(t-4.5)*5, high*math.sin(math.pi*(t-4)/4))
    return draw(left, hip=(-3.6, 8.6+.5*math.cos(2*v)), lean=32+2*math.sin(v), turn=.3, feet=(foot(i+4, 1.8), foot(i, 3)), near=(4+14*math.sin(v), 58), far=(58, 24), torch=-58, look='side', nod=.25, flutter=FLAP[i])
def kneel(left): return draw(left, hip=(-3, 8), lean=24, turn=.35, feet=((-10, -.6), (4, 0)), knees=((-2, 1.6), None), toes=(58, 0), near=(24, 40), far=(40, 70), torch=-70, look='down', nod=.6)
# ---- falling on his back, away from what hit him, and sitting up again: how many updates each picture lasts, how far back he goes in it, and the pose. None is the kneeling one from above
DOWN = [(4, 7, dict(hip=(-3, 14.5), lean=-42, turn=.6, feet=((4, 4), (11, 7)), toes=(-24, -34), near=(64, 22), far=(104, 16), torch=-62, look='up', nod=.8)),
        (4, 8, dict(hip=(-3, 9.5), lean=-62, turn=.5, feet=((7, 9), (11, 13)), toes=(-50, -60), near=(96, 18), far=(140, 14), torch=-92, look='up')),
        (4, 5, dict(hip=(-2, 3.4), lean=-84, turn=.45, feet=((7, 13), (9, 17)), toes=(-60, -74), near=(112, 20), far=(206, 14), torch=-160, look='lying', nod=1)),
        (10, 3, dict(hip=(-2, 2.8), lean=-90, turn=.45, feet=((14, .6), (8, 0)), toes=(-70, 0), hands=((.5, 4.6), None), far=(268, 2), torch=180, look='lying', nod=1)),
        (8, 0, dict(hip=(-2, 3), lean=-58, turn=.45, feet=((14, .6), (7, 0)), toes=(-70, 0), hands=((-14, 1), (1, 9)), torch=-20, look='side', nod=.4)),
        (6, 0, dict(hip=(-2, 3.4), lean=-24, turn=.4, feet=((13, .6), (6.5, 0)), toes=(-60, 0), hands=((-9, 1), (7, 12)), torch=-50, look='side', nod=.4)),
        (8, 0, None),
        (6, 0, dict(hip=(-2.4, 13.4), lean=30, turn=.4, feet=((-6.5, 0), (5, 0)), near=(16, 20), far=(48, 74), torch=-74, look='down', nod=.6))]
LANDS = 2                                                                     # after a fall from a height he starts here

# ---- the pull-up. The table is in heroine.py, as both of them are in it
PULL = H.PULL
LOW = ((-8, -32), (-8, -14), 8, ((-12, -32), (-4, -32)), (None, None), ((.8, 1.6), (-16, 1)), -96, 'up')      # a ledge only 32 high: he starts here, on his feet, with her as in the third pose
LIFT = {0: (.8, 2), 3: (.6, .4)}                                              # his arms are short: he is a little nearer to her than the table says
def pulled(n, left, low=False):
    o, hip, lean, feet, knees, hands, torch, look = LOW if low else PULL[n][1:9]; o = np.array(o, float); u = np.array((0, 0) if low else LIFT.get(n, (0, 0)), float); d = lambda q, u=0: None if q is None else tuple(np.array(q)-o+u)
    k = dict(hands=(d(hands[0]), d(hands[1]))) if hands else {}
    return draw(left, hip=d(hip, u), lean=lean, turn=.3, feet=tuple(d(q, u if n < 3 else 0) for q in feet), knees=tuple(map(d, knees)), toes=(30 if n in (1, 2, 3, 4, 5) else 0, (0, -60, -60, 0, 0, 0, 0, 0)[n]), torch=torch, look=look, corner=tuple(-o) if n < 6 and not low else None, **k)

# ---- the torch, swung at the beast: drawn back over his shoulder, then right round in front of him with his weight behind it. It leaves an arc of fire, which his sprite draws in place of the flame
NOWHERE = (0, -99)                                                            # no flame of its own
def blaze(a, sh, r, t0, t1, wide):
    """Fire along part of a circle, from t0 to t1 (0 ahead, 90 down): a ragged tail that thins out, and a bright head."""
    n = np.random.RandomState(3).rand(64); x, y = XX-sh[0], YY-sh[1]; q = np.hypot(x, y); t = (np.degrees(np.arctan2(y, x))-t0+720) % 360/((t1-t0) % 360)
    for j, i in zip(*np.where((t <= 1) & (a == 0))):
        u = t[j, i]; lick = (u*7+n[7]) % 1; w = wide*min(1, (1-u)*9+.3)*u**.7+.4; o = (q[j, i]-r)/w; far = 1.25-.75*lick if o > 0 else .8      # tongues of flame along the outside, bent back by the speed
        if abs(o) > far: continue
        core = abs(o+.15)/far; even = (i+j) % 2
        if u > .5 and core < .75 or even: a[j, i] = CREAM if u > .84 and core < .4 else GOLD if u > .5 and core < .5*(u-.2) and (even or u > .8) else ORANGE
    return a
SWING = [dict(hip=(-3, 16.4), lean=-16, turn=.9, feet=((-9, 0), (6, 0)), near=(30, 50), far=(196, -52), torch=-128, look='turned'),
         dict(hip=(3, 14.4), lean=18, turn=.5, feet=((-11, 0), (10.5, 0)), toes=(24, 0), near=(-60, 20), far=(112, -6), torch=-14, look='side'),
         dict(hip=(3, 13.4), lean=30, turn=.3, feet=((-11, 0), (10.5, 0)), toes=(30, 0), near=(-72, 14), far=(70, -4), torch=34, look='side')]
def strikes(a, age):
    """Where the torch meets the beast's arm, sparks burst out of the wood: they fly up and back from it, slow down, fall and go out, none like the next. The trail behind the torch is shorter here, so that they show."""
    r = np.random.RandomState(5); body = (a > 0) & (a < CREAM); t = (1.05, 2, 3.4)[age]
    def put(x, y, c):
        i, j = int(round(x+OX)), int(round(y+OY))
        if x <= SPARKS_END and y < -2 and not body[j, i]: a[j, i] = c
    for n in range(30):
        q = math.radians(-178+(n*.618 % 1)*(235 if n % 4 else 120)+r.normal()*7); v = 5+7.5*r.rand(); life = 1.9+4*r.rand(); long = (.7, .36, .24)[age]*(.35+.9*r.rand()); old = t/life
        if t > life or not age and n % 5 > 2: continue
        for u in np.arange(t-long, t+.01, .03):
            u = max(u, .42); go = v*(1-math.exp(-.42*u))/.42; put(HITS_AT[0]+math.cos(q)*go, HITS_AT[1]+math.sin(q)*go+.55*u*u, CREAM if old < .5 and u > t-long*.35 else GOLD if old < .8 and u > t-long*.75 else ORANGE)
    if not age:                                                               # the hot spot itself, ragged and soon gone
        for x, y, c in (0, 0, CREAM), (1, 0, CREAM), (0, -1, CREAM), (1, -1, CREAM), (-1, 0, CREAM), (2, 0, CREAM), (0, 1, CREAM), (1, -2, GOLD), (-1, -1, GOLD), (2, -1, GOLD), (-2, 0, GOLD), (1, 1, GOLD), (-1, 1, ORANGE), (3, 0, ORANGE), (0, 2, ORANGE): put(HITS_AT[0]+x, HITS_AT[1]+y, c)
    return a
HITS_AT = (26, -35)                                                           # from his feet: as high as the beast's arm
SPARKS_END = 34                                                               # no spark goes further ahead of him, or the picture is too wide
def swing(i, left):
    late = 0; age = i-3
    if age >= 0: i, late = ((1, 20), (1, 55), (2, 28))[age]                       # 3 to 5: the second and third again, when it meets something
    p = SWING[i]; a, tip = draw(left, **p)
    if not i: return a, tip
    b = np.where(np.asarray(a) >= 0, BROWN, 0); l = math.radians(p['lean']); sh = P(p['hip'][0]+math.sin(l)*11.3, -p['hip'][1]-math.cos(l)*11.3); d = P(*tip)-sh
    b = blaze(b, sh, np.hypot(*d)+(1, -1)[i-1], *((-140+late, -4), (-62+late, 46))[i-1], (5.4, 4.6)[i-1]); b = strikes(b, age) if age >= 0 else b; a.fire = np.where(b > BROWN, b, 0); return a, NOWHERE

# Standing over her, he can have his three sprite colours anywhere, not just 16 pixels wide, as she only needs her own sprites for the lines she lies on
GUARDS = [('WARD', ward), ('SWING', lambda left: swing(0, left)), ('HIT', lambda left: swing(3, left)), ('HIT', lambda left: swing(4, left)), ('HIT', lambda left: swing(5, left))]
# every picture, in the order the game has them, for each way he faces
def pictures(left):
    return [('LIMP', [limp(i, left) for i in range(STEPS)]), ('DUCK', [duck(i, left) for i in range(DUCKS)]), ('LOW', [kneel(left)]), ('IDLE', [idle(i, left) for i in (0, 1)]), ('WARD', [ward(left)]), ('DROP', [drop(left)]), ('DOWN', [draw(left, **k) for _, _, k in DOWN if k]),
            ('PULL', [pulled(n, left) for n in range(len(PULL))]), ('REACH', [pulled(2, left, True)]), ('SWING', [swing(i, left) for i in range(len(SWING)+3)])]
PICTURES = [pictures(False), pictures(True)]
