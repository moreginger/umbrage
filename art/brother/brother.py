#!/usr/bin/env python3
"""Draws her younger brother with the same tools as the heroine, then reduces him to the colours he shares with the beast.
Every pose gives the picture and where the flame of his torch goes. The flame is a sprite. Below it, the same sprite adds cream and gold."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../heroine'))
import heroine as H
from heroine import P, pol, leg, ik, ramp, XX, YY, C, OX, OY
INK, STAGE, TAN, STAGE2, PURPLE, BROWN, STAGE3 = range(1, 8); CREAM, GOLD, ORANGE = 8, 9, 10       # 1 to 7 are the front layer's, and he uses the fixed four. The last three are the sprite's
# he is drawn in the heroine's colours, and each of them becomes one of his
HIS = dict(ink=INK, dark=BROWN, tan=BROWN, skin=TAN, light=GOLD, white=CREAM, red=BROWN, copper=TAN, flame=ORANGE, blue0=INK, blue1=PURPLE, blue2=PURPLE, blue3=BROWN, linen0=BROWN, linen1=GOLD)
MAP = np.array([HIS[n] for n in H.NAMES]+[0])
THIGH, SHIN, UPPER, FORE = 9.3, 9.3, 6.3, 6.2                                 # hers are 10.1, 10.1, 6.9 and 6.7
SKIN, SHIRT, FARSHIRT, FARSKIN = map(ramp, ('dark skin skin', 'linen0 linen1 white', 'dark dark skin', 'dark dark skin'))
CLOTHES = {'brown': dict(tunic='ink dark dark skin', trim='ink', legs='blue0 blue1 blue1', farlegs='blue0 blue0 blue1', boot='ink dark dark', belt='ink'),
           'tan': dict(tunic='dark skin skin', trim='ink', legs='blue0 blue1 blue1', farlegs='blue0 blue0 blue1', boot='ink dark dark', belt='ink'),
           'purple': dict(tunic='blue0 blue1 blue1', trim='dark', legs='dark dark skin', farlegs='ink dark dark', boot='ink ink blue1', belt='skin')}
WEAR = 'brown'
HEADS = {'side': ("""
..rrrr.
.rrccrr
rrrcrrr
krrrrrs
krrtssd
.rrtsss
..rtsl.
..dtt..
""", (3, 4)), 'turned': ("""
..rrrr.
.rrccrr
rrrcrrr
krrrrss
krsdsds
.rsssss
..tssl.
..dtt..
""", (3, 4)), 'down': ("""
..rrrr.
.rrrrrr
rrrccrr
krrrcrr
krrrrrs
.krrssd
..krtsl
....ts.
""", (3, 4)), 'up': ("""
..rrrs.
.rrcrsd
rrcrtss
rrrrtsl
krrdts.
.krdt..
..kd...
""", (3, 3))}
KEY = dict(k='ink', d='dark', t='tan', s='skin', l='light', r='red', c='copper')
def head(f, at, look):
    art, (cx, cy) = HEADS[look]; x0, y0 = int(round(at[0]))-cx, int(round(at[1]))-cy
    for j, row in enumerate(art.split()):
        for i, ch in enumerate(row):
            if ch != '.': f.dot((x0+i, y0+j), KEY[ch])
BASE = dict(hip=(0, 19.6), lean=0, turn=.8, nod=.5, feet=((-4.5, 0), (4.6, 0)), knees=(None, None), toes=(0, 0), near=(-12, 20), far=(38, 92), hands=(None, None), torch=-74, look='turned', hem=0, corner=None, bend=(1, 1))
class Drawn(np.ndarray): full = None                                          # a picture that remembers the heroine's colours he was drawn in, for the sprites she lends him
def draw(**k):
    """hip: across, and up from the ground. feet: each ankle, the nearer leg first, measured to the sole. near, far: the upper arm's angle and how far the elbow bends, or hands: where they are."""
    p = {**BASE, **k}; w = CLOTHES[WEAR]; f = H.Pic(); hip = P(p['hip'][0], -p['hip'][1]); a = math.radians(p['lean']); up = P(math.sin(a), -math.cos(a)); ah = P(-up[1], up[0]); t = p['turn']
    sh, neck = hip+up*12.1, hip+up*13.6; hd = hip+up*13.5+pol(-90+p['lean']*p['nod'], 3.5); legs = []; arms = []
    for i, (x, y) in enumerate(p['feet']):
        root = hip+P((i*2-1)*t*.9, 0); e = P(x, -y-1.6); q = p['knees'][i]
        if q is None: legs.append((root, *ik(root, e, THIGH, SHIN, -1)))
        else: legs.append((root, P(q[0], -q[1]), e))
    roots = [sh-ah*2.5*t-up*.3+P(-.3, .3)*(1-t), sh+ah*2.1*t-up*.4+P(.8, .2)*(1-t)]
    for i, (r, q, g) in enumerate(zip(roots, (p['near'], p['far']), p['hands'])):
        if g is not None: arms.append((r, *ik(r, P(g[0], -g[1]), UPPER, FORE, p['bend'][i])))
        else: e = r+leg(q[0], UPPER); arms.append((r, e, e+leg(q[0]+q[1], FORE)))
    def arm(i, linen, skin):
        r, e, h = arms[i]; f.tube([e, h], [1.1, .85], skin, 'under'); f.tube([r, r+(e-r)*.5, e], [1.35, 1.5, 1.25], linen, 'under', -.02); f.tube([e, e+(h-e)*.3], [1.3, 1.35], linen, None, -.1); f.tube([h, h+(h-e)/8], [1.05, .95], skin, None, .05)
    def shin(i):
        r, k, e = legs[i]; cloth = ramp(w['farlegs' if i else 'legs']); boot = ramp('ink ink dark' if i else w['boot']); v = e-k; to = p['toes'][i]; at = lambda x, y: e+pol(to, x)+pol(to+90, y)
        f.tube([r, k], [2.35, 1.75], cloth, 'soft'); f.tube([k, k+v*.55], [1.7, 1.45], cloth, None)
        if i == 0: f.tube([r+(k-r)*.74, r+(k-r)*.97], [1.9, 1.8], ramp('linen0 linen1 white white'), None, .02)      # the bandage, just above the knee of his bad leg
        foot = f.cover(lambda g, q: g.polygon([q(z) for z in (at(-1.2, -1.2), at(1, -1.2), at(1.5, -.2), at(3.7, .7), at(4, 1.7), at(-1.5, 1.7))], fill=255)) > .45
        f.tube([k+v*.45, e], [1.7, 1.15], boot, 'soft', .04); f.lay(foot, boot[1]); sole = foot.copy(); sole[:-1] &= ~foot[1:]; f.a[sole] = boot[0]
    g = arms[1][2]; tip = g+pol(p['torch'], 8.5); f.line(g-pol(p['torch'], 3), tip, 'dark'); f.line(g+pol(p['torch'], 6), tip, 'skin')
    arm(1, FARSHIRT, FARSKIN); shin(1)
    if p['corner']: q = (XX > p['corner'][0]-.5) & (YY > -p['corner'][1]-1.5); f.a[q] = -1                       # climbing: the far arm and leg are behind the block
    shin(0)
    T = ramp(w['tunic']); wide = .5*t; low = hip+P(0, 0); k = [l[1]-l[0] for l in legs]                       # the tunic: down to the middle of the thighs, pushed out by them
    C0 = f.a < -9
    for q in (1, 0): C0 |= f.tube([hip+P(0, -1), hip+k[q]*.42+P(-p['hem'] if q == 0 else 0, 0)], [2.7+wide, 2.75], T, None, -.10 if q else -.02)
    C0 |= f.tube([hip+up*2.2, hip+up*7, sh-up*.8], [2.2+wide, 2.45+wide, 2.35+wide], T, 'soft', .02)
    f.line(sh+ah*(.9+.5*t)-up*.6, sh+ah*(.9+.5*t)-up*2.6, 'linen1')               # his shirt, open at the neck
    v = (XX-hip[0])*up[0]+(YY-hip[1])*up[1]; u = (XX-hip[0])*ah[0]+(YY-hip[1])*ah[1]; cloth = C0 & np.isin(f.a, T)             # broad patches, as on her dress: a dark back, and light on the chest and the front of the skirt
    f.a[cloth] = T[1]; f.a[cloth & (u < -1.7+.12*v)] = T[1]; f.a[cloth & (v > 6.6) & (v < 11) & (u > .2) & (u < 2.8)] = T[-1]; f.a[cloth & (v < 1.4) & (u > .6-.25*v) & (u < 2.9-.25*v)] = T[-1]
    f.a[cloth & (v > 1.2) & (v < 2.4) & (u < .3)] = T[0]; f.a[cloth & (v < .6) & (abs(u+.4+.12*v) < .5)] = T[0]
    b = 2.1+wide; f.line(hip+up*3-ah*b, hip+up*3+ah*b, w['belt']); f.dot(hip+up*3+ah*(1.2-.6*t), 'light')
    f.tube([sh+ah*.4, neck+up*.6+ah*.4], [1.2, 1.1], SKIN, None, -.2); head(f, hd, p['look']); arm(0, SHIRT, SKIN)
    f.tidy(); f.edges()
    if not p['corner']: f.a[OY+1:] = -1
    a = MAP[f.a].view(Drawn); a.full = f.a.copy(); return a, (tip[0], tip[1])

# ---- the limp: long on his good leg, the far one. The bad one stays stiff, drags low, and is only trusted for a short step, when his body drops over it
STEPS, STRIDE = 10, 4                                                         # pictures, and how far he goes in each: each foot moves back by as much while it is on the ground
def limp(i):
    t = i % STEPS
    good = ((11, 0), (7, 0), (3, 0), (-1, 0), (-5, 0), (-9, 0), (-11, 3.5), (-6, 5.5), (2, 5), (8, 2.4))[t]
    bad = ((-10, 1), (-10, 2.6), (-6, 2.6), (-1, 2), (4, 1.6), (7, 0), (3, 0), (-1, 0), (-5, 0), (-9, 0))[t]
    hip = (18.2, 18.6, 19.0, 19.1, 18.8, 18.2, 17.3, 16.7, 17.0, 17.8)[t]; lean = (9, 6, 4, 4, 7, 12, 19, 23, 20, 14)[t]
    near = ((-22, 34), (-16, 34), (-8, 32), (0, 30), (8, 26), (14, 20), (18, 14), (18, 12), (8, 20), (-10, 30))[t]     # his hand goes to the bad leg as it takes his weight
    far = (34, 36, 38, 40, 42, 42, 36, 31, 29, 31)[t]; toes = ((26, 20, 10, 4, -8, 0, 0, 0, 0, 14)[t], (0, 0, 0, 0, 0, 16, 40, 26, 6, -10)[t])
    return draw(hip=(0, hip), lean=lean, turn=.3, feet=(bad, good), toes=toes, near=near, far=(far, 94), look='down' if t in (6, 7, 8) else 'side', nod=.7, hem=(.8, .6, .4, .2, 0, .3, .8, 1.2, 1.2, 1)[t], torch=-72+(0, 2, 4, 3, 1, -2, -7, -9, -7, -3)[t])
# ---- the crouch, for tunnels: bent double, the torch held out low in front
DUCKS, SHUFFLE = 8, 3.5
def duck(i, still=False):
    t = i % DUCKS; v = 2*math.pi*t/DUCKS
    def foot(t, high):
        t %= 8; return (7-3.5*t, 0) if t < 5 else (-10.5+(t-4.5)*5, high*math.sin(math.pi*(t-4)/4))
    feet = ((-5, 0), (5.5, 0)) if still else (foot(t+4, 1.8), foot(t, 3)); s = 0 if still else 1
    return draw(hip=(-4, 10.4+s*.5*math.cos(2*v)-(.3*math.sin(math.pi*i/2) if still else 0)), lean=64+s*2*math.sin(v), turn=.2, feet=feet, toes=(0, 0), near=(24+s*16*math.sin(v), 40), far=(52, 22), torch=-30, look='side', nod=.12, hem=1.5)

# ---- the pull-up. The table is in heroine.py, as both of them are in it
PULL = H.PULL
LOW = ((-8, -32), (-8, -14), 8, ((-12, -32), (-4, -32)), (None, None), ((.8, 1.6), (-16, 1)), -96, 'up')      # a ledge only 32 high: he starts here, on his feet, with her as in the third pose
def pulled(n, low=False):
    """His pose, and where he stands."""
    _, o, hip, lean, feet, knees, hands, torch, look = (0,)+LOW if low else PULL[n][:9]; o = np.array(o, float); d = lambda q: None if q is None else tuple(np.array(q)-o)
    k = dict(hands=(d(hands[0]), d(hands[1]))) if hands else {}
    a, tip = draw(hip=d(hip), lean=lean, turn=.3, feet=tuple(map(d, feet)), knees=tuple(map(d, knees)), toes=(30 if n in (1, 2, 3, 4, 5) else 0, (0, -60, -60, 0, 0, 0, 0, 0)[n]), torch=torch, look=look, corner=tuple(-o) if n < 6 and not low else None, bend=(1, 1), **k); return a, tip, o
def drop(): return draw(hip=(0, 19), lean=4, turn=.4, feet=((-7, 4.5), (6, 7)), toes=(34, 20), near=(-70, 30), far=(70, 60), torch=-84, look='down', hem=-1)
# getting up again after a fall: down on his hands and knees, then a knee up, and a push off his thigh
DOWN = [(8, dict(hip=(-4, 8.4), lean=74, turn=.25, feet=((-10.5, -.6), (-8, -.6)), knees=((-1, 1.6), (1.6, 1.6)), toes=(62, 62), hands=((10, 1), (13, 3.2)), torch=-18, look='down', nod=.3, hem=1)),
        (14, dict(hip=(-4, 9.4), lean=60, turn=.25, feet=((-11, -.6), (-8.5, -.6)), knees=((-1.4, 1.6), (1.2, 1.6)), toes=(62, 62), hands=((8, 1), (13, 6)), torch=-46, look='down', nod=.6, hem=.6)),
        (12, dict(hip=(-3, 10.8), lean=30, turn=.35, feet=((-11, -.6), (6, 0)), knees=((-2, 1.6), None), toes=(62, 0), hands=((3.4, 11), (12, 17)), torch=-66, look='down', nod=.6)),
        (8, dict(hip=(-2.4, 14.6), lean=32, turn=.4, feet=((-7.5, 0), (6, 0)), near=(16, 20), far=(48, 74), torch=-66, look='down', nod=.6, hem=.6))]
def down(i): return draw(**DOWN[i][1])
def idle(i): return draw(hip=(-.3*i, 19.6-.7*i), lean=1+i, near=(-10-3*i, 22+4*i), far=(37+i, 92))
def ward(): return draw(hip=(-2.5, 17.4), lean=-9, turn=.7, feet=((-10, 0), (6.5, 0)), near=(-36, 30), far=(84, 22), torch=-58, hem=1)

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
SWING = [dict(hip=(-3, 17.6), lean=-16, turn=.9, feet=((-9, 0), (6, 0)), near=(30, 50), far=(196, -52), torch=-128, look='turned', hem=.6),
         dict(hip=(3, 15.6), lean=18, turn=.5, feet=((-11, 0), (10.5, 0)), toes=(24, 0), near=(-60, 20), far=(112, -6), torch=-14, look='side', hem=2),
         dict(hip=(3, 14.6), lean=30, turn=.3, feet=((-11, 0), (10.5, 0)), toes=(30, 0), near=(-72, 14), far=(70, -4), torch=34, look='side', hem=2.6)]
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
def swing(i, late=0):
    if i > 2: a, tip = swing(*((1, 20), (1, 55), (2, 28))[i-3]); return strikes(a, i-3), tip       # 3 to 5: the second and third again, when it meets something
    a, tip = draw(**SWING[i])
    if not i: return a, tip
    p = SWING[i]; l = math.radians(p['lean']); sh = P(p['hip'][0]+math.sin(l)*12, -p['hip'][1]-math.cos(l)*12); d = P(*tip)-sh
    return blaze(a, sh, np.hypot(*d)+(1, -1)[i-1], *((-140+late, -4), (-62+late, 46))[i-1], (5.4, 4.6)[i-1]), NOWHERE

# ---- the low sun is always on the right of the screen, so he is stored once for each way he faces, like the heroine
LIT = {INK: TAN, PURPLE: GOLD, BROWN: GOLD, TAN: GOLD, GOLD: CREAM}
def lit(a, left=False):
    """A warm edge on the side that is to the right once he is turned the way he faces. The picture itself still faces right."""
    on = np.pad(a > 0, 1); ahead, behind = on[1:-1, 2:], on[1:-1, :-2]; edge = (a > 0) & (~behind & ahead if left else ~ahead & behind); out = a.copy()
    for k, v in LIT.items(): out[edge & (a == k)] = v
    return out
# Standing over her, he can have his three sprite colours anywhere, not just 16 pixels wide, as she only needs her own sprites for the lines she lies on
GUARDS = [('WARD', ward), ('SWING', lambda: swing(0)), ('HIT', lambda: swing(3)), ('HIT', lambda: swing(4)), ('HIT', lambda: swing(5))]
# At the winch of the village gate: his near hand goes round with the handle, his weight goes into the push down, and he holds the torch up behind it
AXLE, CRANK, WINDS = (13, 19), 6.2, 6                                         # the middle of the winch, from his feet, how long the handle is, and how many pictures a turn takes
def wind(i):
    q = 2*math.pi*(i+.5)/WINDS; x, y = AXLE[0]+CRANK*math.cos(q), AXLE[1]-CRANK*math.sin(q); low = (AXLE[1]+CRANK-y)/(2*CRANK)
    return draw(hip=(-3+low*1.6, 18.4-2.6*low), lean=14+22*low+4*math.cos(q), turn=.35, feet=((-9, 0), (4.5, 0)), toes=(14*low, 0), hands=((x, y), None), far=(128-16*low, 52), torch=-84+6*low, look='side' if low < .6 else 'down', nod=.6, hem=.8)
# every picture, in the order the game has them
PICTURES = [('LIMP', [limp(i) for i in range(STEPS)]), ('DUCK', [duck(i) for i in range(DUCKS)]), ('LOW', [duck(0, True)]), ('IDLE', [idle(0), idle(1)]), ('WARD', [ward()]), ('DROP', [drop()]), ('DOWN', [down(i) for i in range(len(DOWN))]),
            ('PULL', [pulled(n)[:2] for n in range(len(PULL))]), ('REACH', [pulled(2, True)[:2]]), ('SWING', [swing(i) for i in range(len(SWING)+3)]), ('WIND', [wind(i) for i in range(WINDS)])] if not os.environ.get('NO_PICTURES') else []

if __name__ == '__main__':
    from PIL import Image
    PAL = {0: (90, 90, 110), 1: (17, 0, 17), 2: (68, 68, 119), 3: (187, 136, 85), 4: (136, 153, 187), 5: (51, 34, 85), 6: (102, 68, 34), 7: (187, 34, 34), 8: (255, 238, 204), 9: (238, 187, 102), 10: (255, 85, 17)}
    pics = []
    for i in range(WINDS):
        a, t = wind(i); a = lit(a); a[int(round(t[1]))+OY, int(round(t[0]))+OX] = ORANGE; a[OY-AXLE[1], OX+AXLE[0]] = CREAM; ys, xs = np.where(a > 0); print(xs.max()-xs.min()+1, ys.max()-ys.min()+1, t); pics.append(a[OY-60:OY+4, OX-32:OX+40])
    a = np.concatenate(pics, 1); im = np.zeros(a.shape+(3,), np.uint8)
    for v in np.unique(a): im[a == v] = PAL[int(v)]
    Image.fromarray(im).resize((a.shape[1]*4, a.shape[0]*4), 0).save(sys.argv[1])
