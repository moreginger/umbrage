"""The main street of the burnt village: the front layer of stage 2, in the same form as art/forest/forest.py gives the forest.
python3 street.py OUT.png      (all the sections side by side, twice their size, over the back layer)
Every piece is drawn once and stands at a multiple of 16, so wherever it comes again it shares its tiles."""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../forest')]
import forest as W
from forest import INK, FREE, TAN, LIT, DARK, WOOD, LEAF, noise, GRIT, BAYER, curve, LEDGE, SOLID
EMBER, ASH, SLATE = LEAF, LIT, FREE                                           # what the stage's own three colours are here
HGT, GROUND, WID, GLASS = 256, 228, 256, 136                                  # GLASS: the line in the middle of a lamp's glass
STOPS = {
 SLATE: [(0, '447'), (110, '447'), (140, '547'), (160, '656'), (226, '656'), (236, '433'), (255, '322')],            # shaded thatch, then shaded plaster
 ASH: [(0, '89b'), (108, '89b'), (134, '889'), (156, 'a98'), (222, 'a98'), (232, '876'), (244, '654'), (255, '432')],  # ash on the roofs, then plaster, then cobbles
 EMBER: [(0, 'b22'), (126, 'c22'), (131, 'e62'), (142, 'e62'), (148, 'c22'), (228, 'c11'), (255, '811')],             # embers and claws. Hanging lamps are where it is orange
}
b8 = np.tile(BAYER, (HGT//4, WID//4)); sq = np.tile(GRIT, (HGT//64, WID//64)); yy, xx = np.mgrid[:HGT, :WID]
N = lambda sx, sy, seed: noise(WID, HGT, sx, sy, seed)
def tone(v, ramp, grain=.9):
    """Values 0 to 1 into colours, mixed in scattered grains."""
    z = np.clip(v, 0, .999)*len(ramp)-.5+(sq-.5)*grain; return np.array(ramp)[np.clip(np.round(z), 0, len(ramp)-1).astype(int)]
def put(pic, m, c): pic[m] = c[m] if isinstance(c, np.ndarray) else c

def beam(pic, a, b, t, burnt=0.0, seed=0, lit=True):
    """A squared timber from a to b, t thick. burnt: how charred, 0 to 1. Charred wood is black and cracked into scales, with a little red in the cracks."""
    (x0, y0), (x1, y1) = a, b; L = math.hypot(x1-x0, y1-y0); ux, uy = (x1-x0)/L, (y1-y0)/L; s = (xx+.5-x0)*ux+(yy+.5-y0)*uy; k = (yy+.5-y0)*ux-(xx+.5-x0)*uy
    if ux < 0 or (ux == 0 and uy < 0): k = -k
    m = (np.abs(k) <= t/2) & (s >= 0) & (s <= L); q = noise(128, 64, 11, 5, 900+seed); g = q[(np.floor(k*2.2).astype(int)+seed) % 64, np.floor(s).astype(int) % 128]
    side = -k if abs(ux) > abs(uy) else -k                                    # the lit side: above, or to the right
    if abs(uy) > abs(ux): side = np.where(uy > 0, -k, k)
    v = .52+.40*side/t+(g-.5)*.55; c = tone(v, [INK, DARK, WOOD, WOOD], .5); c[(side > t/2-1.05) & (g > .32)] = TAN if lit else WOOD; c[side < -t/2+1.0] = INK
    if burnt:
        chars = N(14, 14, 31+seed) < burnt*1.05; h = tone(v-.12, [INK, INK, DARK, DARK], .5); scale = ((np.floor(s/3.2)+np.floor(k/2.6)) % 2 == 0) & (g > .56); h[scale] = SLATE; h[(side > t/2-1.05) & (g > .55)] = SLATE
        c = np.where(chars, h, c); c[chars & (g < .17) & (N(9, 9, 77) > .62)] = EMBER
    pic[m] = c[m]
def plaster(pic, m, x0, x1, y0, seed):
    """Wattle and daub. Soot has run up it, it has cracked, and here and there it has fallen off the woven sticks."""
    a, b, c = N(22, 18, seed), N(6, 5, seed+1), N(40, 9, seed+2); u = (xx-x0)/(x1-x0); down = (yy-y0)/(GROUND-y0)
    v = .60+.20*(u-.5)+.30*(a-.5)+.26*(b-.5)-.55*np.exp(-(yy-y0)/11.)-.30*np.clip(down-.78, 0, 1)/.22+.10*(c-.5)
    q = tone(v, [INK, DARK, SLATE, SLATE, ASH, ASH], .8); bare = N(17, 13, seed+5)+.25*(b-.5); hole = bare > .80
    weave = np.where(((yy+(xx//4 % 2)*2) % 4) == 0, INK, np.where(((yy+(xx//4 % 2)*2) % 4) == 1, WOOD, DARK)); weave[(xx % 9 == 0)] = INK
    q[hole] = weave[hole]; rim = hole & ~np.roll(hole, -1, 0); q[rim] = INK; rim = ~hole & np.roll(hole, 1, 0); q[rim] = ASH
    ck = np.abs(N(26, 22, seed+9)-.5) < .012; q[ck & ~hole] = DARK; pic[m] = q[m]
def dark_inside(pic, m, x, y, r, seed):
    """An opening. It is black in there, with embers still glowing low down."""
    far = np.hypot((xx-x)/r, (yy-y)/(r*.55)); q = np.where((1.05-far+(N(5, 4, seed)-.5)*.9) > b8*.9+.25, EMBER, INK); q[(far > .9) & (q == INK) & (sq > .86)] = DARK; pic[m] = q[m]

def house(pic, x0, x1, eave, ridge, seed, door=None, window=None, hole=None):
    """A long low house seen from the street. eave, ridge: heights above the ground. hole: (middle, half width) of what has burnt out of the roof."""
    r = random.Random(seed); ye, yr = GROUND-eave, GROUND-ridge; wx0, wx1 = x0+9, x1-9
    m = (xx >= wx0) & (xx < wx1) & (yy >= ye-2) & (yy < GROUND); plaster(pic, m, wx0, wx1, ye, seed)
    foot = (xx >= wx0-2) & (xx < wx1+2) & (yy >= GROUND-9-(N(16, 16, seed+20)*3).astype(int)) & (yy < GROUND)                                     # stones under the walls
    row = (GROUND-1-yy)//5; sx = xx+row*7+(N(20, 9, seed+21)*6).astype(int); w = 12; u, v = (sx % w)/w-.5, ((GROUND-1-yy) % 5)/5-.5; q = tone(.46+.35*u+.40*v+(N(5, 4, seed+22)-.5)*.7, [INK, DARK, DARK, SLATE, ASH], .6); q[(sx % w == 0) | ((GROUND-1-yy) % 5 == 0)] = INK; pic[foot] = q[foot]
    if door:
        dx, dw, dh = door; m = (np.abs(xx+.5-dx) < dw/2) & (yy >= GROUND-dh) & (yy < GROUND); dark_inside(pic, m, dx+2, GROUND+1, dw*.75, seed+30)
        beam(pic, (dx-dw/2-1, GROUND-dh-3), (dx-dw/2-1, GROUND), 5, .25, seed+1); beam(pic, (dx+dw/2+1, GROUND-dh-3), (dx+dw/2+1, GROUND), 5, .35, seed+2); beam(pic, (dx-dw/2-5, GROUND-dh-2), (dx+dw/2+6, GROUND-dh-1), 6, .5, seed+3)
        X0 = int(dx-dw/2-13)                                                  # the door hangs open, against the wall
        for y in range(GROUND-dh+2, GROUND-1):
            for x in range(X0, X0+11): p = (x-X0) % 4; pic[y, x] = INK if p == 0 else TAN if p == 3 and (y*5+x) % 7 < 3 else WOOD if GRIT[y % 64, x % 64] > .35 else DARK
        for y in (GROUND-dh+8, GROUND-12): pic[y:y+2, X0:X0+11] = SLATE; pic[y+2, X0:X0+11] = INK
    posts = [wx0+3, wx1-3]+[wx0+3+(wx1-wx0-6)*k/3 for k in (1, 2)]
    for i, X in enumerate(posts):
        if door and abs(X-door[0]) < door[1]/2+9: continue
        beam(pic, (X, ye-2), (X, GROUND-7), 6, .3 if not hole or abs(X-hole[0]) > hole[1]+14 else .95, seed+i+4)
    mid = GROUND-int(eave*.52)
    for a, b in zip(sorted(posts), sorted(posts)[1:]):
        if door and a < door[0] < b: continue
        if window and a < window[0] < b:
            X, ww, wh = window; m = (np.abs(xx+.5-X) < ww/2) & (yy >= mid-wh) & (yy < mid-2); dark_inside(pic, m, X, mid-1, ww*.7, seed+40); beam(pic, (X-ww/2-3, mid), (X+ww/2+4, mid), 4, .2, seed+41); beam(pic, (X-ww/2-1, mid-wh-1), (X-ww/2-1, mid-1), 3, .3, seed+42); beam(pic, (X+ww/2+1, mid-wh-1), (X+ww/2+1, mid-1), 3, .3, seed+43); beam(pic, (X, mid-wh), (X, mid-2), 2, .6, seed+44); beam(pic, (X-ww/2-2, mid-wh-1), (X+ww/2+2, mid-wh-1), 3, .4, seed+45)
        else: beam(pic, (a+3, GROUND-10), (b-3, mid-(eave-(GROUND-mid))+8 if seed % 2 else ye+6), 4.5, .3, seed+46)
    beam(pic, (wx0, ye+1), (wx1, ye+1), 5, .4, seed+50)
    # ---- the roof
    t = (xx-x0)/(x1-x0); sag = 3.2*np.sin(np.clip(t, 0, 1)*math.pi)+2.2*(N(40, 999, seed+60)-.5); top = yr+sag; slant = np.clip((yy-top)/(ye-yr), 0, 1.2); left, right = x0+13*(1-slant), x1-13*(1-slant)
    fringe = ye+6+3.4*(noise(WID, 8, 3, 8, seed+61)[0]-.4)+2.6*(noise(WID, 8, 17, 8, seed+62)[0]-.5); m = (yy >= top) & (yy < fringe[None, :]) & (xx >= left+2*(N(5, 4, seed+63)-.5)) & (xx < right+2*(N(5, 4, seed+64)-.5))
    slip = np.clip(xx+((t-.5)*(yy-yr)*-.30).astype(int), -999, 9999) % WID; stalk = noise(WID, HGT, 1, 10, seed+65)[yy, slip]; tuft = noise(WID, HGT, 4, 16, seed+66)[yy, slip]; big = N(34, 22, seed+67)
    jag = noise(WID, 8, 2, 8, seed+68)[0][slip]; deep_ = (yy-top)+7*(jag-.5)+3*np.sin(xx/19.+seed); course = (deep_ % 15)/15; first = yy-top < 7      # laid in rows. The ragged foot of each hangs over the next
    v = .50+.20*(t-.5)+.52*(stalk-.5)+.26*(tuft-.5)+.50*(big-.5)-.16*slant+.20*(course-.45); v = np.where(course < .10, .10+.3*stalk, v); v = np.where(first, .74+.45*(stalk-.5)-.05*(yy-top), v)
    burn = np.zeros_like(v)
    if hole: hx_, hw = hole; far = np.hypot((xx-hx_)/hw, (yy-(yr+ye)/2+4)/((ye-yr)*.62)); edge = far+.55*(N(12, 9, seed+70)-.5)+.25*(N(4, 4, seed+71)-.5); burn = np.clip(1.9-edge, 0, 1); v = v-.55*burn
    q = tone(v, [INK, DARK, DARK, WOOD, SLATE, SLATE, ASH], .30); q[(yy < top+1.2) & (burn < .5) & (stalk > .3)] = ASH; q[(yy-top >= 7) & (yy-top < 8.2+2*jag)] = INK; q[(yy > fringe[None, :]-1.6)] = INK
    late = (stalk > .74) & (big > .52) & (burn < .2) & ~first & (course > .3); q[late] = TAN                                                              # straw that never burnt
    pic[m] = q[m]
    under = (yy >= fringe[None, :]) & (yy < fringe[None, :]+6) & (xx > wx0) & (xx < wx1) & (sq > (yy-fringe[None, :])/6.5); pic[under] = INK                       # its shadow on the wall
    if hole:
        gone = m & (edge < 1); inner = gone & (yy > (yr+ye)/2+4); pic[gone] = 0
        q = np.where(sq > .80, DARK, INK); low = gone & (yy > ye-11-6*(N(14, 9, seed+72)-.5)); pic[low] = q[low]                                   # what is left of the loft
        glow = low & (N(8, 5, seed+73) > .60) & (sq > .45); pic[glow] = EMBER
        old = pic.copy()
        for X in np.arange(hx_-hw*1.25, hx_+hw*1.3, 13): dx = r.uniform(-2, 2); up = r.choice((0, 0, .28, .5)); beam(pic, (X+dx, yr+3+(ye-yr)*up), (X+dx*2.5, ye+1), 3.4, .95, seed+int(X), False)
        beam(pic, (hx_-hw*1.35, yr+5), (hx_+hw*.35, yr+7), 4, .9, seed+81, False); beam(pic, (hx_-hw*1.3, (yr+ye)/2+2), (hx_+hw*1.3, (yr+ye)/2+4), 3, .95, seed+82, False)
        keep = ~(gone); pic[keep] = old[keep]
        rim = m & (edge >= 1) & (edge < 1.13); pic[rim] = INK; pic[rim & (edge < 1.08) & (N(9, 7, seed+74) > .52) & (sq > .25)] = EMBER
def lamp(pic, X, y, reach):
    """An iron lamp that hangs from an arm on a post. y: the middle of its glass, which has to be on the lines where the ember colour is orange."""
    P = X+reach; beam(pic, (P, y-22), (P, GROUND+1), 5, .45, X); a, b = sorted((X-(3 if reach > 0 else -3), P)); beam(pic, (a, y-16), (b, y-16), 4, .3, X+1); beam(pic, *sorted(((P, y-2), (P-reach*.6, y-15))), 2.6, .3, X+2)
    pic[y-14:y-8, X] = INK
    for j, w in ((-8, 1), (-7, 2), (-6, 3), (-5, 4), (5, 4), (6, 3)): pic[y+j, X-w:X+w+1] = INK; pic[y+j, X+w-1] = SLATE
    for j in range(-4, 5):
        for i in range(-3, 4): e = math.hypot(i/2.2, (j-.6)/3.6); pic[y+j, X+i] = INK if abs(i) == 3 else TAN if e < .62 else EMBER if e < 1.25 or (i+j) % 2 else WOOD
def barrel(pic, X, h=25, w=20, seed=5):
    g = noise(64, 64, 3, 12, seed)
    for j in range(h):
        z = (j+.5)/h; half = w/2*(1-.20*(2*z-1)**2)
        for i in range(-w//2-1, w//2+2):
            u = (i+.5)/half
            if abs(u) >= 1: continue
            a = math.asin(u)/1.571; p = (a*4.5+20) % 1; v = .46+.40*a-.10*abs(u)+(g[j, i % 64]-.5)*.5; c = [INK, DARK, WOOD, WOOD, TAN][int(np.clip(v*5+(GRIT[j, i % 64]-.5)*.8, 0, 4))]; c = INK if p < .13 else c
            if j in (4, 5, h-7, h-6): c = INK if v < .3 else SLATE if v < .72 else ASH
            if j == 6 or j == h-5: c = INK
            if j < 2: c = TAN if j == 0 and u > -.6 else WOOD
            pic[GROUND-h+j, X+i] = c
FLICKER = ((.62, 1.25), (.5, 1.1), (.75, 1.3), (.42, .95))                    # how big the flame in a lamp is, in each of its four pictures
def glass(pic, X, y, pose):
    """Only the glass of a lamp. All of it is in one row of tiles, so little has to be drawn again when it flickers."""
    a, b = FLICKER[pose]
    for j in range(-4, 5):
        for i in range(-2, 3): e = math.hypot((i-(pose == 2)*.4)/2.2, (j-.6)/3.6); pic[y+j, X+i] = TAN if e < a else EMBER if e < b or (i+j) % 2 else WOOD
def cobbles():
    """The street: worn round stones, sunk in dirt and ash. It comes again every 128 pixels."""
    P = 128; pic = np.zeros((HGT, P), int); q = W.STRIPS[1].copy(); q[q == FREE] = INK; pic[GROUND:] = q[-(HGT-GROUND):]; r = random.Random(3)
    for y, h, w0, w1 in ((GROUND+10, 5, 9, 15), (GROUND+5, 6, 8, 14), (GROUND, 6, 7, 13)):
        ws = []
        while sum(ws) < P: ws.append(r.randrange(w0, w1))
        while sum(ws) > P: k = max(range(len(ws)), key=lambda k: ws[k]); ws[k] -= 1
        x = r.randrange(8)
        for w in ws:
            dip = r.choice((0, 0, 0, 1)); tn = r.uniform(-.12, .12); gone = y > GROUND+8 and r.random() < .35
            for i in range(-1, w+1):
                for j in range(-1, h+2):
                    u, v = (i+.5-w/2)/(w/2), (j+.5-h/2)/(h/2); e = (abs(u)**2.6+abs(v)**2.6)**(1/2.6); Y, X = y+dip+j, (x+i) % P
                    if gone or not GROUND <= Y < HGT: continue
                    if e < 1: q = .52+tn+.22*u-.46*v+(GRIT[Y % 64, X % 64]-.5)*.35; pic[Y, X] = INK if q < .14 else DARK if q < .40 else SLATE if q < .66 else ASH
                    elif e < 1.45: pic[Y, X] = INK
            x += w
    for _ in range(22):                                                       # burnt straw, ash, and a few embers
        x = r.randrange(P); c = r.choice((ASH, SLATE, INK, INK, TAN)); n = r.randrange(2, 6); y = GROUND-r.choice((0, 1))
        for i in range(n): pic[y-(i == n-1 and r.random() < .4), (x+i) % P] = c
    for _ in range(7): pic[GROUND+r.randrange(0, 4), r.randrange(P)] = EMBER
    return np.concatenate([pic, pic], 1)
def cart(pic, x):
    """A handcart that was left behind, tipped on its shafts. 96 wide, and its bed is 30 up."""
    g = GROUND; beam(pic, (x+58, g-27), (x+92, g-3), 3.6, .2, 61); beam(pic, (x+8, g-9), (x+8, g-25), 4, .5, 62)
    for k in range(3): beam(pic, (x+4, g-28+k*5.5), (x+66, g-27+k*5.5), 5.4, (.15, .3, .75)[k], 63+k)
    for X in (8, 34, 62): beam(pic, (x+X, g-32), (x+X, g-13), 4, .35, 66+X)
    cx, cy, R = x+36, g-14, 14.5
    for Y in range(int(cy-R)-1, g+1):
        for X in range(int(cx-R)-1, int(cx+R)+2):
            u, v = X+.5-cx, Y+.5-cy; d = math.hypot(u, v); ang = math.atan2(v, u)
            if d > R: continue
            spoke = abs(math.sin(ang*4+.5))*d < 4.6 and d > 3; lit_ = u*.7-v*.7
            if d > R-3.6: c = INK if d < R-3 or abs(math.sin(ang*4)) < .10 else TAN if lit_ > 7 and d > R-1.6 else WOOD if lit_ > -5 else DARK
            elif d < 3.4: c = TAN if lit_ > .8 else INK if d > 2.6 else WOOD
            elif spoke: c = WOOD if lit_ > -3 else DARK
            else: c = INK if (X+Y) % 2 and d > R-5.5 else None
            if c is not None: pic[Y, X] = c
def well(pic, x):
    """The village well: a ring of stones, two posts and a little roof of split wood. 64 wide. The stones are 24 high."""
    g = GROUND; beam(pic, (x+13, g-66), (x+13, g-18), 5, .35, 71); beam(pic, (x+51, g-66), (x+51, g-18), 5, .8, 72); beam(pic, (x+12, g-46), (x+53, g-46), 4, .3, 73)
    for Y in range(g-46, g-24): pic[Y, x+30] = TAN if Y % 3 else WOOD
    for j in range(8):                                                        # the bucket
        for i in range(-4, 5): pic[g-31+j, x+30+i] = INK if abs(i) == 4 or j == 7 else SLATE if j in (1, 5) else WOOD if i < 1 else TAN
    m = (xx >= x+5) & (xx < x+59) & (yy >= g-24) & (yy < g); row = (g-1-yy)//6; sx = xx-x+row*8+(N(20, 9, 74)*5).astype(int); u, v = (sx % 13)/13-.5, ((g-1-yy) % 6)/6-.5
    q = tone(.50+.30*u+.36*v+.26*((xx-x-32)/27.)+(N(5, 4, 75)-.5)*.6, [INK, DARK, SLATE, SLATE, ASH, ASH], .7); q[(sx % 13 == 0) | ((g-1-yy) % 6 == 0)] = INK; pic[m] = q[m]
    rim = (xx >= x+2) & (xx < x+62) & (yy >= g-28) & (yy < g-23); q = tone(.62+.25*((xx-x-32)/30.)-(yy-g+28)*.10+(N(7, 4, 76)-.5)*.5, [INK, DARK, SLATE, ASH, ASH], .6); q[(xx-x) % 15 == 0] = INK; pic[rim] = q[rim]
    for Y in range(g-84, g-60):                                               # the roof: overlapping boards, with one side burnt through
        t = (Y-(g-84))/24; half = 6+t*27
        for X in range(int(x+32-half), int(x+32+half)+1):
            u = X-(x+32); part = (abs(u)+Y//6*5) % 9; burnt = u > 12 and N(9, 7, 77)[Y, X] > .52
            if burnt and N(6, 5, 78)[Y, X] > .45: continue
            v = (.62 if u > 0 else .42)+(N(4, 9, 79)[Y, X]-.5)*.5-(.35 if part < 1 or Y % 6 == 5 else 0)-(.3 if burnt else 0); pic[Y, X] = [INK, DARK, WOOD, TAN][int(np.clip(v*4+(GRIT[Y % 64, X % 64]-.5), 0, 3))]
        if t < .1: pic[Y, int(x+32-half):int(x+32+half)+1] = ASH
def frame(pic, x):
    """What is left of a house that burnt down: charred posts, a few rafters, and a heap at the foot. 128 wide. Its tie beam is 58 up, and she can stand on it."""
    g = GROUND
    for k, (a, b, t) in enumerate((((30, 57), (62, 102), 4.5), ((98, 57), (64, 102), 4.5), ((62, 104), (62, 58), 4.5), ((46, 57), (62, 82), 3.4), ((80, 57), (64, 80), 3.4), ((99, 60), (108, 34), 3.2))): beam(pic, (x+a[0], g-a[1]), (x+b[0], g-b[1]), t, .95, 81+k, False)
    for k, (X, h) in enumerate(((14, 57), (46, 57), (82, 57), (112, 40))): beam(pic, (x+X, g-h), (x+X, g), 6, .9, 90+k, k == 2)
    beam(pic, (x+16, g-38), (x+44, g-6), 4.5, .9, 95, False); beam(pic, (x+84, g-24), (x+112, g-24), 4, .9, 96, False); beam(pic, (x+6, g-56), (x+102, g-56), 6, .8, 97)
    n = N(13, 9, 98); m = (yy > g-3-12*np.clip(1.15-((xx-x-62)/56.)**2, 0, 1)*(.45+n)) & (yy < g) & (xx >= x+4) & (xx < x+124); q = tone(.40+(N(5, 4, 99)-.5)*.9+(g-yy)*.02, [INK, INK, DARK, SLATE, ASH], .9); q[(N(6, 4, 100) > .72) & (sq > .4)] = EMBER; pic[m] = q[m]
    for a, b, k in (((30, 2), (58, 13), 101), ((66, 14), (96, 3), 102)): beam(pic, (x+a[0], g-a[1]), (x+b[0], g-b[1]), 4, .9, k)
def hay(pic, x):
    """A low rick of straw that has slumped, burnt on one side. 48 wide and 32 high."""
    g = GROUND; u = (xx-x-23)/23.; top = g-32+29*np.clip((np.abs(u)-.30)/.72, 0, 9)**1.35+3.4*(N(3, 99, 111)-.5); m = (yy >= top) & (yy < g) & (np.abs(u) < 1.02); fall = np.clip(xx+(u*(yy-g+32)*-.5).astype(int), 0, WID-1); stalk = noise(WID, HGT, 1, 9, 113)[yy, fall]
    v = .52+.30*u-.010*(yy-g+32)+(stalk-.5)*.85+(N(11, 8, 114)-.5)*.35; b = np.clip(.62-(u+1)*.9+(N(9, 7, 115)-.5)*1.1, 0, 1); q = tone(v-.9*b, [INK, DARK, WOOD, WOOD, TAN, TAN], .4); q[(b > .45) & (N(6, 5, 116) > .74) & (sq > .3)] = EMBER; pic[m] = q[m]

# ---- the pieces: how to draw each, its width, how far it reaches out on the left, and what she can stand on: (left, right, height) ------------------------------------------------
H, S = {}, {}
def pieces():
    P = {
     'house': (lambda a: house(a, 8, 168, 62, 104, 11, door=(92, 22, 44), window=(134, 14, 16), hole=(44, 26)), [(82, 154, 101)]),
     'house2': (lambda a: house(a, 8, 160, 58, 98, 24, door=(66, 22, 44), hole=(118, 24)), [(22, 86, 95)]),
     'long': (lambda a: house(a, 8, 184, 52, 92, 37, door=(136, 20, 42), window=(68, 14, 14)), [(20, 172, 89)]),
     'shed': (lambda a: house(a, 8, 104, 38, 62, 42, door=(56, 20, 32)), [(18, 94, 60)]),
     'lamp': (lambda a: (lamp(a, 24, GLASS, 15), glass(a, 24, GLASS, 0)), []), 'barrel': (lambda a: barrel(a, 16), [(8, 24, 24)]), 'cart': (lambda a: cart(a, 0), [(4, 66, 30)]),
     'well': (lambda a: well(a, 0), [(2, 62, 27)]), 'frame': (lambda a: frame(a, 0), [(6, 102, 59)]), 'hay': (lambda a: hay(a, 0), [(8, 40, 31)]), 'fence': (lambda a: W.fence(a, 16, 80), [])}
    out = {}
    for n, (draw, tops) in P.items(): a = np.zeros((HGT, WID), int); draw(a); a[GROUND:] = 0; out[n] = a, tops
    return out
class Section:
    group = 0; edges = [0]*17; lawn = [None]*16
    def __init__(s, name, *what):
        """what: (piece, column it starts at), from the back to the front."""
        s.name, s.boxes, s.lamps, s.group = name, [], [], 0; s.pic = STREET.copy(); front = np.zeros((HGT, WID), int)
        for n, c in what:
            a, tops = PIECES[n]; x = c*16; b = np.zeros_like(front)
            if x >= 0: b[:, x:] = a[:, :WID-x]
            else: b[:, :WID+x] = a[:, -x:]
            front[b > 0] = b[b > 0]; s.boxes += [(l+x, r+x, h, h-8, LEDGE) for l, r, h in tops]
            if n == 'lamp': s.lamps.append(x+24)
        s.pic[front > 0] = front[front > 0]
STREET = PIECES = None
KEEP = []
def sections():
    global STREET, PIECES
    if KEEP: return KEEP
    STREET, PIECES = cobbles(), pieces()
    five = [Section('the edge of the village', ('fence', 0), ('frame', 5), ('hay', 13)),
            Section('a shed against a house', ('barrel', 0), ('house', 5), ('shed', 1)),
            Section('the well', ('lamp', 0), ('well', 5), ('cart', 10)),
            Section('a long house', ('lamp', 0), ('long', 3), ('hay', 13)),
            Section('a burnt roof', ('house2', 0), ('shed', 9), ('barrel', 14))]
    KEEP.extend(five); return KEEP
def cells():
    """The tiles that move, as in forest.py: the glass of the lamps."""
    out = []
    for s in sections():
        q = []
        for X in s.lamps:
            pics = []
            for k in range(4): a = s.pic.copy(); glass(a, X, GLASS, k); pics.append(a)
            y = (GLASS-4)//16
            for x in range(X//16-1, X//16+2):
                t = [a[y*16:y*16+16, x*16:x*16+16].astype(np.uint8).tobytes() for a in pics] if 0 <= x < 16 else []
                if len(set(t)) > 1: q.append((x, y, t))
        out.append(q)
    return out
def use():
    """Puts the village where the tools look for the forest."""
    W.STOPS, W.sections, W.cells = STOPS, sections, cells
if __name__ == '__main__':
    from PIL import Image
    import village as V
    use(); q = sections(); _, col = W.front_lines(); pic = np.concatenate([s.pic for s in q], 1); back = V.distance(); y = np.arange(240)[:, None]; b = back[:240][:, np.arange(pic.shape[1]) % V.BW].copy(); pal = np.array([V.SKY, V.A, V.B, V.C])*17
    img = pal[b, y]; f = pic[8:248]; img = np.where(f[..., None] > 0, col[y+8, f], img).astype(np.uint8); Image.fromarray(img).save(sys.argv[1])
    print(len({t for s in q for t in W.tiles(s.pic)}), 'tiles', [len(c) for c in cells()])
