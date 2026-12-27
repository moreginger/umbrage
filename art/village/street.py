"""The main street of the burnt village: the front layer of stage 2, in the same form as art/forest/forest.py gives the forest.
python3 street.py OUT.png      (all the sections side by side, twice their size, over the back layer)
Every piece is drawn once and stands at a multiple of 16, so wherever it comes again it shares its tiles."""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../forest')]
import forest as W
from forest import INK, FREE, TAN, LIT, DARK, WOOD, LEAF, noise, GRIT, BAYER, curve, LEDGE, SOLID
EMBER, ASH, SLATE = LEAF, LIT, FREE                                           # what the stage's own three colours are here
HGT, GROUND, WID, GLASS, MOST_RISE = 256, 228, 256, 136, 48                                  # GLASS: the line in the middle of a lamp's glass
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
def bell_hole(pic, X):
    """Where they broke through the front of a house to get a bell out: one can see through it, in the shape of the bell."""
    z = GROUND-1-yy; w = np.interp(z, (0, 5, 9, 18, 34, 41, 45), (28, 26, 19, 14, 12.5, 9, 0))+2.2*(N(4, 5, 461)-.5); d = np.abs(xx+.5-X); m = (z >= 0) & (z < 45); rim = m & (d < w+3) & (d >= w); pic[rim] = np.where(d < w+1.4, INK, np.where((yy//3+xx) % 3 == 0, WOOD, DARK))[rim]; pic[m & (d < w)] = 0
    q = (z >= 0) & (z < 3.5*N(5, 99, 462)+1) & (d < w); pic[q] = np.where(sq > .5, SLATE, DARK)[q]
    beam(pic, (X-23, GROUND-51), (X+25, GROUND-46), 5, .5, 463)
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
    """The street: worn round stones, bigger and darker towards the bottom, with ash between them. It comes again every 128 pixels. Where the ground is higher, more of them show: the lowest 16 lines again and again, each time further along."""
    P = 128; pic = np.zeros((HGT+MOST_RISE, P), int); pic[GROUND:] = INK; r = random.Random(3)
    for y, h, w0, w1 in ((GROUND+20, 8, 12, 20), (GROUND+12, 8, 10, 17), (GROUND+6, 6, 8, 14), (GROUND, 6, 7, 13)):
        ws = []
        while sum(ws) < P: ws.append(r.randrange(w0, w1))
        while sum(ws) > P: k = max(range(len(ws)), key=lambda k: ws[k]); ws[k] -= 1
        x = r.randrange(8)
        for w in ws:
            dip = r.choice((0, 0, 0, 1)); tn = r.uniform(-.12, .12)-.10*(y-GROUND)/20
            for i in range(-1, w+1):
                for j in range(-1, h+2):
                    u, v = (i+.5-w/2)/(w/2), (j+.5-h/2)/(h/2); e = (abs(u)**2.6+abs(v)**2.6)**(1/2.6); Y, X = y+dip+j, (x+i) % P
                    if not GROUND <= Y < HGT: continue
                    if e < 1: q = .52+tn+.22*u-.46*v+(GRIT[Y % 64, X % 64]-.5)*.35; pic[Y, X] = INK if q < .14 else DARK if q < .40 else SLATE if q < .66 else ASH
                    elif e < 1.45: pic[Y, X] = INK
            x += w
    for _ in range(22):                                                       # burnt straw, ash, and a few embers
        x = r.randrange(P); c = r.choice((ASH, SLATE, INK, INK, TAN)); n = r.randrange(2, 6); y = GROUND-r.choice((0, 1))
        for i in range(n): pic[y-(i == n-1 and r.random() < .4), (x+i) % P] = c
    for _ in range(7): pic[GROUND+r.randrange(0, 4), r.randrange(P)] = EMBER
    for k in range(1, MOST_RISE//16+1): pic[GROUND+12+16*k:][:16] = np.roll(pic[GROUND+12:GROUND+28], 48*k, 1)[:HGT+MOST_RISE-GROUND-12-16*k]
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

def masonry(pic, m, seed, tall=6, wide=13, light=0.0, dark=None):
    """Rough stones in rows, over the whole of m. dark: how much darker each pixel is, if some are."""
    row = (GROUND-1-yy)//tall; sx = xx+row*8+(N(20, 9, seed)*5).astype(int); u, v = (sx % wide)/wide-.5, ((GROUND-1-yy) % tall)/tall-.5; each = noise(64, 64, 1, 1, seed+3)[row % 64, (sx//wide) % 64]
    q = tone(.46+light+.26*u+.34*v+(N(5, 4, seed+1)-.5)*.6+(each-.5)*.34+(N(34, 26, seed+2)-.5)*.4-(0 if dark is None else dark), [INK, DARK, SLATE, SLATE, ASH, ASH], .7); q[(sx % wide == 0) | ((GROUND-1-yy) % tall == 0)] = INK; pic[m] = q[m]
def stone_wall(pic, x, w=64, h=34):
    """A field wall of stones without mortar, with flat ones along the top. Its ends have crumbled."""
    top = GROUND-h+3+(N(9, 99, 121)*3).astype(int); end = np.minimum(xx-x, x+w-1-xx); m = (yy >= top+np.clip(3-end//2, 0, 9)) & (yy < GROUND) & (end >= 0); masonry(pic, m, 122, 6, 11)
    cap = (yy >= GROUND-h) & (yy < GROUND-h+5) & (end >= 1); q = tone(.72-(yy-GROUND+h)*.12+(N(6, 4, 125)-.5)*.5, [INK, DARK, SLATE, ASH, ASH], .6); q[((xx-x)*7+3) % 101 < 7] = INK; q[(yy == GROUND-h+4)] = INK; pic[cap] = q[cap]
def again32(a): return a[:, :32][:, xx[0] % 32]                               # the first 32 pixels over and over, so that a wide thing shares its tiles
ROOF, CEILING, UNDER = 76, 54, 30                                              # a building across the way: how high its roof and its ceiling are, and the bottom of the half of its back door that is jammed
def front_door(pic, x, shut=True):
    """The door on the left of a building across the way. Shut, it is seen from its end, with the bar behind it on the right. Open, it has swung back against the wall, and shows its face."""
    g = GROUND; h = CEILING
    if shut:
        for k, X in enumerate((2, 7)): beam(pic, (x+X, g-h), (x+X, g), 6, .25, 131+k, k == 1)
        for v in (12, 42): pic[g-v-2:g-v+2, x:x+11] = SLATE; pic[g-v+2, x:x+11] = INK; pic[g-v-2, x+1:x+10:2] = ASH                         # iron bands
        beam(pic, (x+10, g-29), (x+18, g-29), 7, .1, 134); pic[g-35:g-23, x+16:x+18] = SLATE; pic[g-35:g-23, x+18] = INK; pic[g-23, x+11:x+19] = INK   # the end of the bar, in its iron hook
        return
    m = (xx >= x+8) & (xx < x+40) & (yy >= g-h+4) & (yy < g-1); p = (xx-x-8) % 8; q = tone(.42+(N(3, 22, 135)-.5)*.8-(xx-x-8)*.004, [INK, DARK, DARK, WOOD, WOOD], .5); q[p == 0] = INK; q[(p == 7) & (N(4, 8, 136) > .55)] = TAN; q[xx == x+39] = INK; pic[m] = q[m]
    for v in (12, 42): pic[g-v-2:g-v+2, x+7:x+39] = SLATE; pic[g-v+2, x+7:x+39] = INK; pic[g-v-2, x+8:x+38:3] = ASH
    beam(pic, (x+11, g-17), (x+36, g-38), 4, .2, 137); beam(pic, (x+11, g-2), (x+38, g-2), 4, .1, 138)                                       # the bar is on the ground
def across(pic, x, barn):
    """A building that stands across the way, cut open so that one can see in. 160 wide, from x+8. The front door is on the left. The back door is in two halves: the upper one is jammed, so one has to crawl or slide under it."""
    g = GROUND; x0, x1 = x+8, x+168; room = (xx >= x0) & (xx < x1) & (yy >= g-CEILING) & (yy < g); far = np.minimum(xx-x0, x1-1-xx); R = lambda sx, sy, k: again32(noise(32, HGT, sx, sy, k)[:, xx[0] % 32]); grit = again32(sq)
    if barn:                                                                  # boards at the back. Some have shrunk apart, and one can see out between them
        p = xx % 8; q = tone(.34+(R(4, 26, 301)-.5)*.7, [INK, INK, DARK, DARK, WOOD], 0); q[p == 0] = INK; v = xx % 32; q[(((v == 7) | (v == 8)) & (yy > g-47) & (yy < g-9)) | ((v == 16) & (yy > g-38) & (yy < g-14)) | ((v >= 23) & (v < 25) & (yy > g-44) & (yy < g-25))] = 0; q[(xx-x >= 105) & (xx-x < 112) & (yy > g-46-(xx % 3)) & (yy < g-21+(xx*5 % 4))] = 0   # and half of one is gone
    else:                                                                     # plaster, dark with soot
        q = tone(.36+.40*(R(16, 18, 303)-.5)+.34*(R(6, 5, 304)-.5)+.004*(yy-g+30), [INK, DARK, DARK, SLATE, SLATE], 0); q[(q == SLATE) & (grit < .35)] = DARK
    pic[room] = q[room]; low = room & (yy >= g-5); q = np.where((R(5, 4, 305) > .5) & (grit > .3), DARK, INK); pic[low] = q[low]
    for X in (56, 120): beam(pic, (x+X, g-CEILING), (x+X, g), 6, 0, 306)
    for X, a in ((56, -13), (56, 13), (120, -13), (120, 13)): beam(pic, *sorted(((x+X, g-CEILING+15), (x+X+a, g-CEILING+3))), 3.4, 0, 308)
    if barn:
        heap = np.clip(1-((xx-x-84)/25.)**2, 0, 1)**.6*(19+5*(N(4, 99, 311)-.5)); m = room & (yy >= g-heap); stalk = noise(WID, HGT, 1, 9, 312)[yy, np.clip(xx+(yy-g+20)//2, 0, WID-1)]; q = tone(.46+.012*(xx-x-84)+(stalk-.5)*.9, [INK, DARK, WOOD, WOOD, TAN], .4); pic[m] = q[m]
        beam(pic, (x+134, g-38), (x+142, g-1), 2.4, .1, 313)                  # a rake against the wall
        for k in range(-5, 6, 2): pic[g-42:g-37, x+133+k] = WOOD
        pic[g-38, x+127:x+140] = TAN
    else:
        h = room & (np.abs(xx-x-84) < 17) & (yy >= g-34); masonry(pic, h, 314, 6, 11, -.08); dark_inside(pic, room & (np.abs(xx-x-84) < 10) & (yy >= g-21), x+84, g, 13, 315)                              # the hearth, not quite out
        beam(pic, (x+64, g-36), (x+104, g-36), 5, .2, 316)
        for X, h, w in ((71, 7, 3), (80, 5, 2), (95, 8, 3)): pic[g-38-h:g-38, x+X-w:x+X+w] = WOOD; pic[g-38-h:g-38, x+X+w-1] = TAN; pic[g-38-h:g-38, x+X-w] = INK
        beam(pic, (x+128, g-17), (x+150, g-17), 4, .1, 317); beam(pic, (x+131, g-16), (x+130, g), 3, .1, 318); beam(pic, (x+146, g-16), (x+148, g), 3, .1, 319); pic[g-22:g-19, x+136:x+142] = SLATE; pic[g-22, x+136:x+142] = ASH   # a table, still laid
    dim = room & (far < 6) & (sq > far/7.); pic[dim] = INK
    # the back door: the lower half stands open, outside. The upper half has a fallen beam against it
    for k, X in enumerate((3, 8)): beam(pic, (x1-10+X, g-CEILING), (x1-10+X, g-UNDER), 6, .25, 321+k, k == 1)
    pic[g-44:g-40, x1-11:x1] = SLATE; pic[g-40, x1-11:x1] = INK; pic[g-UNDER-1, x1-11:x1] = INK
    beam(pic, (x1-31, g-CEILING+4), (x1-9, g-UNDER-5), 5, .85, 323)
    m = (xx >= x1+1) & (xx < x1+23) & (yy >= g-27) & (yy < g-1); p = (xx-x1-1) % 7; q = tone(.46+(N(3, 22, 324)-.5)*.8, [INK, DARK, WOOD, WOOD], .5); q[p == 0] = INK; q[(yy < g-26) | (yy > g-3)] = INK; pic[m] = q[m]; pic[g-20:g-17, x1+1:x1+21] = SLATE; pic[g-17, x1+1:x1+21] = INK
    # the roof: a heavy beam, thatch on it, and a trodden ridge that she can walk along
    top = g-ROOF+1.5*(R(16, 99, 325)-.5); fringe = g-CEILING+1+4*(again32(noise(32, 8, 3, 8, 326)[:, xx[0] % 32])[0]-.4); m = (xx >= x0-3) & (xx < x1+3) & (yy >= top) & (yy < fringe[None, :]); jag = noise(32, 8, 2, 8, 327)[0][xx % 32]; stalk = R(1, 10, 328); big = R(16, 14, 329)
    row = (yy-g+ROOF+5*(jag-.5)) % 11/11; q = tone(.50+.5*(stalk-.5)+.4*(big-.5)+.25*(row-.45), [INK, DARK, DARK, WOOD, SLATE, SLATE, ASH], 0); q[row < .12] = INK; q[(stalk > .74) & (big > .55)] = TAN; q[(yy < top+1.4) & (stalk > .25)] = ASH; q[yy > fringe[None, :]-1.6] = INK; pic[m] = q[m]
    front_door(pic, x0)
def winch(pic, x):
    """The wheel that winds up the village gate, on its post. x: its axle. He stands to the left of it."""
    g = GROUND; cx, cy = x, g-19; beam(pic, (x, g-19), (x-6, g), 4, .3, 161, False); beam(pic, (x, g-19), (x+7, g), 4, .3, 162)
    for Y in range(cy-10, cy+11):
        for X in range(cx-10, cx+11):
            u, v = X-cx, Y-cy; d = math.hypot(u, v); a = math.atan2(v, u); lit_ = u*.7-v*.7
            if d > 9.6: continue
            c = (TAN if lit_ > 2 else WOOD) if d > 7.6 else INK if d > 6.8 else (SLATE if lit_ > 0 else DARK) if d < 2.6 else (WOOD if lit_ > -2 else DARK) if abs(math.sin(a*3))*d < 1.3 else None
            if c is not None: pic[Y, X] = c
    n = 80                                                                    # the rope, up to a hole in the wall
    for i in range(n): t = i/n; X, Y = int(cx+4+(14*t)), int(cy-9-45*t); pic[Y, X] = TAN if i % 3 else WOOD; pic[Y+1, X] = INK
# The tower is square, and we see it at an angle: its corner is nearest to us. There is no vanishing point. Everything level runs down from the corner, 1 pixel in 4 on its left side and 1 in 8 on its right one, as if we looked up at it.
CORNER, LEFT, WAY_L, WAY_R = 256, 64, 200, 246                                # in the section of the gate: the corner, how wide the left side is, and the way in
LIFT_X, LIFT_TOP, LIFT_ALL = 203, 56, 56                                      # the big gate: where it stops people, how high the way through is, and how far the gate goes up
def tower(pic, x, up=None):
    """The foot of the tower, with its corner at x. The wall goes on up, out of the picture, where it comes again every 64 lines. up: how far the gate is up. None leaves it out."""
    g = GROUND; h = g-1-yy; west = xx < x; s = np.where(west, x-1-xx, xx-x); H = h+np.where(west, s//4, s//8); on = (yy < g) & (s < np.where(west, LEFT, 999)); wall = H >= 0; P = H % 64
    F = lambda sx, sy, k: noise(256, 64, sx, sy, k)[(63-P) % 64, (s+np.where(west, 128, 0)) % 256]; grain = sq[(63-P) % 64, s % 64]
    def shade(v, ramp, amount=.5): z = np.clip(v, 0, .999)*len(ramp)-.5+(grain-.5)*amount; return np.array(ramp)[np.clip(np.round(z), 0, len(ramp)-1).astype(int)]
    # the blocks: 16 high, and narrower on the left side, which turns further away. At the corner long and short ones take turns
    row = H//16; r4 = row % 4; r = random.Random(17); cuts = {}
    for q in range(4):
        a = [14 if q % 2 else 8]; b = [10 if q % 2 else 18]
        while a[-1] < 64: a.append(a[-1]+r.choice((13, 16, 19, 23)))
        while b[-1] < 256: b.append(b[-1]+r.choice((20, 26, 31, 37)))
        cuts[q] = a, b
    joint = np.zeros_like(on); n = np.zeros_like(xx)
    for q in range(4):
        for side, m in ((0, west), (1, ~west)):
            c = np.array(cuts[q][side]); k = np.searchsorted(c, s, side='right'); z = m & (r4 == q); n[z] = (k+side*20)[z]; joint |= z & np.isin(s, c)
    each = noise(64, 64, 1, 1, 361)[r4*7, n % 64]; edge = H % 16 == 0
    light = np.where(west, .66-.0022*s, .36-.0007*s)+(F(9, 5, 362)-.5)*.40+(F(32, 16, 363)-.5)*.30+(each-.5)*.24+.10*((H % 16)/16-.5)
    c = shade(light, [INK, DARK, DARK, SLATE, SLATE, ASH]); top = (H % 16 == 15) & ~joint; c[top & (light+F(5, 2, 364)*.3 > .60)] = ASH; c[(H % 16 == 1) & (light < .60)] = INK; c[(F(3, 3, 365) > .87) & (light < .62)] = INK; c[joint | edge] = INK
    pic[on] = c[on]
    q = on & (s < 2); pic[q] = np.where(edge, DARK, np.where(west, ASH, SLATE))[q]; pic[on & west & (s == LEFT-1)] = SLATE; pic[on & west & (s == LEFT-1) & (F(4, 8, 366) > .6)] = TAN     # the corner, and the last light on the far edge
    # a ledge all the way round, held up by blocks that stick out
    B = 96; k = H-B; q = on & (k >= -9) & (k < 8); z = np.where(west, s % 10, s % 14); w = np.where(west, 5, 8); hold = (z < w) & (k > -9+np.where(z == w-1, 3, 0)); v = np.where(k >= 6, ASH, np.where(k >= 3, SLATE, np.where(k >= 1, DARK, INK))); v = np.where(~west & (k >= 3), np.where(k >= 7, SLATE, DARK), v)
    v = np.where(k < 0, np.where(hold, np.where(z == w-1, INK, np.where(west, SLATE, DARK)), INK), v); q &= (k >= 0) | hold | (k > -4); pic[q] = v[q]
    for side, X, Y in ((True, 32, 128), (False, 34, 150)):                    # slits to shoot through
        m = on & (west == side); d = np.abs(s-X); y = H-Y; pic[m & (d < 4) & (y >= -3) & (y < 25)] = DARK if side else INK; pic[m & (d < 4) & (y >= -3) & (y < 0)] = ASH if side else SLATE; pic[m & (d < 2) & (y >= 0) & (y < 23)] = INK
    # the way in, through the left side: a pointed arch
    a, b = x-1-(WAY_R-1), x-1-WAY_L; mid = (a+b)/2; half = (b-a+1)/2; arch = lambda o: 46+(28+o)*np.sqrt(np.clip(1-((s-mid)/(half+o))**2, 0, 1)); inside = lambda o: west & (np.abs(s-mid) < half+o) & (H < arch(o))
    ring = on & inside(7) & ~inside(0); t = np.where(H > 46, np.arctan2(H-46, (s-mid)*1.2)*5.4, H/9.); c = shade(.62+.10*np.cos(np.floor(t)*2.4)+(F(6, 5, 372)-.5)*.5, [DARK, SLATE, ASH, ASH]); c[(t % 1 < .13) | ~inside(6)] = INK; pic[ring] = c[ring]
    way = on & inside(0); pic[way] = INK; pic[way & ~inside(-2) & (s > mid)] = DARK                                                          # the thickness of the wall
    if up is not None:                                                        # the gate: thick bars shod with iron, with points at their feet. What is drawn on it goes up with it
        z = H-up; b8_ = (s-a) % 8; e = z >= np.array([5, 1, 0, 1, 5, 99, 99, 99])[b8_]; m = way & e & (b8_ < 5); v = np.array([INK, TAN, WOOD, DARK, INK, 0, 0, 0])[b8_]; v = np.where(z < 7, np.array([INK, ASH, SLATE, DARK, INK, 0, 0, 0])[b8_], v); pic[m] = v[m]
        cross = way & (z >= 8) & ((z-8) % 16 < 5); y = (z-8) % 16; v = np.where(y == 4, TAN, np.where(y == 0, INK, np.where(b8_ == 2, ASH, np.where(y == 3, WOOD, DARK)))); pic[cross] = v[cross]
    pic[on & west & (np.abs(s-(LEFT-7)) < 2) & (np.abs(H-88) < 3)] = INK        # where the rope goes in
def pic_ends(pic, x):
    """Nothing from here on is ever in view, so it needs no tiles of its own."""
    pic[:, x:] = 0
def dead_tree(pic, x):
    """Burnt down to its bones. 96 wide."""
    g = GROUND
    for k, (a, b, t) in enumerate((((50, 0), (46, 46), 11), ((46, 44), (54, 78), 8), ((53, 76), (48, 99), 4), ((46, 40), (24, 66), 5.5), ((25, 65), (10, 72), 3.4), ((26, 66), (24, 88), 3), ((54, 70), (76, 92), 4.5), ((75, 91), (90, 94), 2.6), ((75, 91), (77, 99), 2.4))): beam(pic, *[(x+q[0], g-q[1]) for q in ((b, a) if a[1] < b[1] else (a, b))], t, .8, 181+k)
    for a, b in ((40, 34), (60, 68)): beam(pic, (x+a, g-1), (x+50, g-12), 5, .8, 193+a) if a < 50 else beam(pic, (x+50, g-12), (x+a, g-1), 5, .8, 193)
def milestone(pic, x):
    m = ((xx-x-12)/9.)**2+np.clip((GROUND-24-yy)/8., 0, 9)**2 < 1; m &= (yy >= GROUND-32) & (yy < GROUND); q = tone(.55+.022*(xx-x-12)+(N(5, 4, 201)-.5)*.6, [INK, DARK, SLATE, ASH, ASH], .6); q[(np.abs(xx-x-12) < 2) & (yy > GROUND-24) & (yy < GROUND-12) & (yy % 3 > 0)] = INK; pic[m] = q[m]; e = m & ~(np.roll(m, 1, 1) & np.roll(m, -1, 1)); pic[e] = INK
def bell(pic, x, y, tall, wide):
    """A bronze bell, tied down with ropes. x: its middle. y: where its mouth is. wide: half of that."""
    z = (y-yy)/tall; r = wide*np.interp(z, (0, .06, .16, .36, .62, .80, .92, 1), (1., .98, .80, .64, .56, .50, .34, .12)); d = xx+.5-x; m = (z > 0) & (z <= 1) & (np.abs(d) < r); v = d/np.maximum(r, 1)
    q = tone(.46+.30*v+.16*np.cos((v-.35)*5)+(N(5, 6, 431)-.5)*.45, [INK, DARK, WOOD, SLATE, ASH, ASH], .5)
    for k in (.10, .22, .70): q[np.abs(z-k) < .5/tall+.001] = INK
    q[(np.abs(z-.16) < .5/tall+.001) & (v > -.5)] = TAN; q[np.abs(d) > r-1.1] = INK; pic[m] = q[m]; a = np.hypot(d, (yy-y+tall+2)); pic[(a < 3.6) & (a > 1.4)] = INK; pic[(a < 3) & (a > 1.8)] = SLATE
    for e in (-1, 1):
        for k in range(tall-6): X = int(x+e*(3+(wide+3)*(k/(tall-6))**.8)); Y = y-tall+7+k; pic[Y, X:X+2] = TAN if k % 3 else WOOD
def mould(pic, x):
    """The clay mould of a bell, broken open in two after the casting. 64 wide. The near half has slumped to 24 high, and the other still stands, 44 high. One can see the shape of the bell inside."""
    g = GROUND
    for X, w, h, k in ((45, 18, 44, 0), (14, 13, 24, 1)):
        z = (g-1-yy)/h; d = xx+.5-x-X; out = w*np.interp(z, (0, .12, .5, .85, 1), (1., .97, .86, .74, .60)); m = (z >= 0) & (z < 1) & (np.abs(d) < out); q = tone(.52+.30*d/w+(N(8, 6, 441+k)-.5)*.7-(0 if k else .05), [INK, DARK, WOOD, WOOD, TAN], .6)
        q[(np.abs(N(15, 11, 443+k)-.5) < .025)] = INK; q[(z > 1-2.2/h) & (np.abs(d) < out-1)] = TAN; q[np.abs(d) > out-1.2] = INK; pic[m] = q[m]
        inside = w*np.interp(z, (0, .10, .22, .55, .78, .90), (.80, .74, .56, .42, .36, .0)); a = d+(-3 if k else 2); hole = (z >= 0) & (z < .9) & (np.abs(a) < inside); pic[hole] = INK; pic[hole & (np.abs(a) > inside-1.4) & (a < 0)] = SLATE; pic[hole & (np.abs(a) > inside-1.4) & (a > 0)] = DARK
        for ring in (.24, .52): pic[hole & (np.abs(z-ring) < .6/h+.004) & (sq > .3)] = DARK
    for X, w, h in ((28, 5, 5), (61, 3, 4), (3, 3, 4)): b = ((xx-x-X)/w)**2+((yy-g+1)/h)**2; pic[(b < 1) & (yy < g)] = WOOD; pic[(b < 1) & (b > .55) & (yy < g)] = INK
def clappers(pic, x):
    """A field wall with three bell clappers left against it."""
    stone_wall(pic, x); g = GROUND
    for X, L, lean in ((14, 38, 7), (27, 44, 10), (45, 34, -8)):
        for k in range(L): a = int(x+X+lean*k/L); Y = g-4-k; pic[Y, a:a+2] = (ASH, SLATE) if k % 9 else (INK, INK); pic[Y, a+2] = INK; pic[Y, a-1] = INK
        b = np.hypot(xx-x-X-.5, yy-g+6); pic[(b < 5.6) & (yy < g)] = INK; q = b < 4.6; pic[q] = np.where(xx-x-X-yy+g-6 > 2, ASH, np.where(xx-x-X-yy+g-6 > -3, SLATE, DARK))[q]
def bars(pic, x):
    """A frame with bronze bars in it, each a little shorter than the last: what the founders tuned their bells by. Some are gone. 64 wide and 62 high."""
    g = GROUND; beam(pic, (x+6, g-62), (x+6, g), 5, .2, 451); beam(pic, (x+58, g-46), (x+58, g), 5, .3, 452); beam(pic, (x+3, g-57), (x+62, g-42), 4, .2, 453); beam(pic, (x+2, g-9), (x+62, g-9), 5, .4, 454)
    for k in range(7):
        if k in (3, 5): continue
        X = x+12+k*6; Y = int(g-54+(k*6+10)*.254); n = 34-k*3; pic[Y:Y+4, X+1:X+3] = INK; pic[Y+3:Y+3+n, X:X+4] = np.array([INK, WOOD, TAN, WOOD])[None, :]; pic[Y+3:Y+7, X+2] = ASH; pic[Y+3+n, X:X+4] = INK
def road_cart(pic, x):
    """A tall wagon that was left across the road, with a bell on it that never got to the tower. 80 wide and 46 high, and there is just room to slide under it."""
    g = GROUND
    bell(pic, x+40, g-46, 34, 19)
    for cx in (15, 64):
        for Y in range(-17, 18):
            for X in range(-17, 18):
                d = math.hypot(X, Y); a = math.atan2(Y, X); lit_ = X*.7-Y*.7
                if d > 17 or not (d > 13.6 or d < 3.4 or abs(math.sin(a*4))*d < 1.5) or g-17+Y >= g: continue
                pic[g-17+Y, x+cx+X] = INK if 13.6 < d < 14.4 or 2.4 < d < 3.4 else TAN if lit_ > 6 else WOOD if lit_ > -6 else DARK
    for k in range(3): beam(pic, (x+4, g-33-k*5), (x+76, g-33-k*5), 5.6, (.2, .6, .1)[k], 212+k)
    for X in (7, 40, 73): beam(pic, (x+X, g-47), (x+X, g-30), 5, .3, 216+X)
# ---- small things: a lamp on its way down, and the oil that burns where it lands. The game keeps them with what the beast throws
def grain_store(pic, x):
    """A small barn for grain, on stone feet shaped like mushrooms, which keep the rats out. 96 wide. The way under it is 30 high, but the beams under its floor hang down into it and the feet are low and broad."""
    g = GROUND; m = (xx >= x+10) & (xx < x+86) & (yy >= g-30) & (yy < g); q = np.where((N(9, 5, 401) > .60) & (yy > g-7), DARK, INK); q[(yy < g-12) & (sq > .80)] = DARK; pic[m] = q[m]                                # shade under the floor
    for k, X in enumerate((17, 48, 79)):
        d = xx-x-X; h = g-1-yy; a = np.abs(d+.5)
        foot = (h >= 0) & (h < 6) & (a < 10.5); stem = (h >= 6) & (h < 14) & (a < 8.2-(h-6)*.16); cap = (h >= 14) & (h < 21) & (((d+.5)/13.5)**2+((h-14)/7.2)**2 < 1)
        for z, v in ((foot, .50), (stem, .44), (cap, .62)):
            q = tone(v-.028*d+(N(5, 4, 403+k)-.5)*.5, [INK, DARK, SLATE, ASH, ASH], .5); pic[z] = q[z]; e = z & ~(np.roll(z, 1, 1) & np.roll(z, -1, 1) & np.roll(z, 1, 0)); pic[e] = INK
        pic[cap & (h == 14)] = INK; pic[foot & (h == 5) & (a < 9.5)] = ASH; pic[stem & (h > 11)] = INK
    beam(pic, (x+8, g-25), (x+88, g-25), 7, .1, 407)                          # a heavy beam lies on the feet, and hides their tops
    for X in range(12, 86, 12): pic[g-30:g-27, x+X:x+X+6] = DARK; pic[g-30:g-27, x+X+4] = WOOD
    beam(pic, (x+6, g-32), (x+90, g-32), 6, .1, 406)                          # the floor
    m = (xx >= x+10) & (xx < x+86) & (yy >= g-62) & (yy < g-35); p = (yy-g+35) % 7; q = tone(.50+(noise(WID, HGT, 13, 1, 407)-.5)*.8+.03*(p-3)-.012*np.clip(yy*-1+g-50, 0, 12), [INK, DARK, WOOD, WOOD, TAN], .5); q[p == 0] = INK; pic[m] = q[m]                    # boards, one over the other
    for X in (12, 34, 62, 84): beam(pic, (x+X, g-62), (x+X, g-35), 5, .15, 408+X)
    m = (xx >= x+40) & (xx < x+56) & (yy >= g-55) & (yy < g-35); pic[m] = INK; pic[g-56, x+39:x+57] = TAN; pic[g-37:g-35, x+42:x+54] = TAN; pic[g-39:g-37, x+44:x+51] = WOOD                                          # its hatch is open, and there is a little grain left
    u = np.abs(xx-x-48); top = g-88+np.clip(u-30, 0, 99)*1.5+2.5*(N(22, 99, 411)-.5); fringe = g-56+3*(N(3, 99, 412)-.5); m = (yy >= top) & (yy < fringe) & (u < 48)
    lean = np.clip(xx+(yy-g+88)*np.where(xx > x+48, -1, 1)//3, 0, WID-1).astype(int); stalk = noise(WID, HGT, 1, 9, 413)[yy, lean]; big = N(20, 12, 414); row = ((yy-top+4*N(6, 99, 415)) % 10)/10
    q = tone(.54+.5*(stalk-.5)+.4*(big-.5)+.25*(row-.45)-.003*(xx-x-48), [INK, DARK, DARK, WOOD, SLATE, ASH], .3); q[row < .12] = INK; q[(stalk > .75) & (big > .52)] = TAN; q[yy < top+1.4] = ASH; q[yy > fringe-1.6] = INK; pic[m] = q[m]
def small_door():
    """The barred door for the loading screen's hint, 16 wide and 64 high: shut, and without its bar. She has no dark brown there to draw it with."""
    a = np.zeros((HGT, WID), int); front_door(a, 0); a = a[GROUND-64:GROUND, :16].copy(); a[a == DARK] = INK; b = a.copy(); b[24:44, 11:] = 0; return a, b
FIRES = 8
def falling():
    a = np.zeros((16, 16), int); b = np.zeros((HGT, WID), int); lamp(b, 24, GLASS, 15); glass(b, 24, GLASS, 2); q = b[GLASS-8:GLASS+8, 16:32]; a[:15, 2:14] = q[:15, 2:14]; return a
def fire(k):
    """32 wide and 24 high: tongues of flame of different heights, pale at the heart. Each sways as if a wave ran up it, and once in the loop its tip breaks off, rises and goes out."""
    a = np.zeros((24, 32), int); now = k/FIRES; turn = 2*math.pi
    for n, (x, h, w) in enumerate(((5, 8, 3.2), (10, 14, 4), (16, 18, 4.6), (22, 13, 4), (27, 9, 3.2), (13, 10, 4), (19, 9, 4))):
        t = (now+n*.37) % 1; tall = h*(.80+.38*min(1, t/.6) if t < .6 else 1.18-.38*(t-.6)/.4)
        for y in range(24):
            up = 23-y; u = up/tall; mid = x+1.9*u*math.sin(turn*(u*.8-now+n*.29)); wide = w*max(0, 1-u)**.7*(.75+.5*u)
            for X in range(32):
                f = abs(X+.5-mid)/max(wide, .1)
                if u < 1 and f < 1: a[y, X] = max(a[y, X], 3 if f < .45 and u < .55 else 2 if f < .8 and u < .8 else 1)
        if t > .55 and h > 9:                                                 # what broke off
            q = (t-.55)/.45; Y = 23-h*1.1-q*(23-h*1.1-1); r = 2.1*(1-q)+.5
            for y in range(24):
                for X in range(32):
                    if ((X+.5-x-1.5*math.sin(turn*q+n))/r)**2+((y-Y)/(r*1.4))**2 < 1: a[y, X] = max(a[y, X], 1)
    return np.array([0, EMBER, EMBER, TAN])[a]
# ---- the pieces: how to draw each, its width, how far it reaches out on the left, and what she can stand on: (left, right, height) ------------------------------------------------
H, S = {}, {}
BARRED, LIFTED = -99, -98                                                     # instead of the bottom of a box: a door that can be opened, and the big gate that is wound up. The game knows them by these
def pieces():
    solid = lambda l, r, h, b=0: (l, r, h, b, SOLID)
    ACROSS = [solid(8, 168, ROOF, CEILING), solid(8, 18, CEILING, BARRED), solid(158, 168, CEILING, UNDER)]     # the roof comes first: the beast climbs whatever it finds first
    P = {
     'house': (lambda a: house(a, 8, 168, 62, 104, 11, door=(92, 22, 44), window=(134, 14, 16), hole=(44, 26)), [(82, 154, 101)]),
     'house2': (lambda a: (house(a, 8, 160, 58, 98, 24, hole=(118, 24)), bell_hole(a, 66)), [(22, 86, 95)]),
     'long': (lambda a: house(a, 8, 184, 52, 92, 37, door=(136, 20, 42), window=(68, 14, 14)), [(20, 172, 89)]),
     'shed': (lambda a: house(a, 8, 104, 38, 62, 42, door=(56, 20, 32)), [(18, 94, 60)]),
     'lamp': (lambda a: (lamp(a, 24, GLASS, 15), glass(a, 24, GLASS, 0)), []), 'barrel': (lambda a: barrel(a, 16), [(8, 24, 24)]), 'cart': (lambda a: cart(a, 0), [(4, 66, 30)]),
     'well': (lambda a: well(a, 0), [(2, 62, 27)]), 'frame': (lambda a: frame(a, 0), [(6, 102, 59)]), 'hay': (lambda a: hay(a, 0), [(8, 40, 31)]), 'fence': (lambda a: W.fence(a, 16, 80), []),
     'wall': (lambda a: stone_wall(a, 0), [solid(2, 62, 34)]), 'barn': (lambda a: across(a, 0, True), ACROSS), 'home': (lambda a: across(a, 0, False), ACROSS),
     'winch': (lambda a: winch(a, 20), []), 'gatehouse': (lambda a: tower(a, CORNER, 0), [solid(LIFT_X, 256, 220, LIFT_TOP), solid(LIFT_X, LIFT_X+10, 220, LIFTED), solid(WAY_R, 256, 220)]),
     'tree': (lambda a: dead_tree(a, 0), []), 'milestone': (lambda a: milestone(a, 0), []), 'road cart': (lambda a: road_cart(a, 0), [solid(4, 76, 46, UNDER)]), 'store': (lambda a: grain_store(a, 0), [solid(10, 86, 82, UNDER)]), 'wall of the tower': (lambda a: (tower(a, 0), pic_ends(a, 112)), [solid(0, 256, 220)]), 'bench': (lambda a: bars(a, 0), []), 'mould': (lambda a: mould(a, 0), [solid(2, 28, 24), solid(28, 62, 44)]), 'clappers': (lambda a: clappers(a, 0), [solid(2, 62, 34)])}
    out = {}
    for n, (draw, tops) in P.items(): a = np.zeros((HGT, WID), int); draw(a); a[GROUND:] = 0; out[n] = a, tops
    return out
class Section:
    lawn = [None]*16
    def __init__(s, group, name, *what, level=0, rises=()):
        """what: (piece, column it starts at), from the back to the front. level: how high the ground is where the section starts. rises: (first column, columns, how much), where it goes up. Both in steps of 16, so that what stands on it keeps its tiles."""
        s.group, s.name, s.boxes, s.lamps, s.what = group, name, [], [], what; s.edges = [level]*17
        for c, n, up in rises:
            for i in range(17): s.edges[i] += up*min(max(i-c, 0), n)//n
        s.level = level; s.lamp_y = None; s.pic = s.draw()
        for n, c in what:
            x = c*16; e = s.under(n, c)
            for l, r, h, *more in PIECES[n][1]:
                b, kind = more or (h-8, LEDGE); s.boxes.append((l+x, r+x, h+e, b if b in (BARRED, LIFTED) else b+e if b or kind == LEDGE else 0, kind))
            if n == 'lamp': s.lamps.append(x+24); s.lamp_y = GLASS-e; assert len(s.lamps) == 1
    def under(s, n, c):
        """How high the ground is under a piece. It has to be level there."""
        x = np.where(PIECES[n][0].any(0))[0]; e = {s.edges[i] for i in range(max(0, c+x[0]//16), min(16, c+x[-1]//16+1)+1)}; assert len(e) == 1 or n == 'fence', (s.name, n, e); return min(e)
    def draw(s, name=None, other=None):
        """The picture. other: draws the piece called name in another way."""
        front = np.zeros((HGT, WID), int); high = np.array([s.edges[x//16]+(s.edges[x//16+1]-s.edges[x//16])*(x % 16)//16 for x in range(WID)]); y = np.arange(HGT)[:, None]+high[None, :]; pic = STREET[y, np.arange(WID)[None, :]]
        for n, c in s.what:
            a = PIECES[n][0]
            if n == name: a = np.zeros((HGT, WID), int); other(a); a[GROUND:] = 0
            e = s.under(n, c); b = np.zeros_like(a); b[:HGT-e] = a[e:]; assert not a[:e].any() or 'tower' in n or n == 'gatehouse', n; front_put(front, b, c*16)
        pic[front > 0] = front[front > 0]; return pic
def front_put(front, a, x):
    b = np.zeros_like(front)
    if x >= 0: b[:, x:] = a[:, :WID-x]
    else: b[:, :WID+x] = a[:, -x:]
    front[b > 0] = b[b > 0]
STREET = PIECES = None
KEEP = []
FIELDS, MAIN, FIXED, DEMO = range(4)                                          # where in the village a section can turn up. The fixed ones each have a place of their own: see order_up_to() in sections.h
def sections():
    """The street climbs: the fields are at the foot of the hill, most of the village is 32 higher, and the tower is 48 up."""
    global STREET, PIECES
    if KEEP: return KEEP
    STREET, PIECES = cobbles(), pieces(); Q = Section; UP, TOP = 32, 48
    KEEP.extend([Q(DEMO, 'the edge of the village, again', ('fence', 0), ('frame', 5), ('hay', 13), level=UP),   # the first five are the ones in the demo, all at the same height
            Q(MAIN, 'a shed against a house', ('barrel', 0), ('house', 5), ('shed', 1), level=UP),
            Q(MAIN, 'the well', ('lamp', 0), ('well', 5), ('cart', 10), level=UP),
            Q(MAIN, 'a long house', ('lamp', 0), ('long', 3), ('hay', 13), level=UP),
            Q(MAIN, 'where a bell was dragged out', ('house2', 0), ('shed', 9), ('barrel', 14), level=UP),
            Q(FIELDS, 'a field wall', ('fence', 0), ('clappers', 7), ('hay', 12)),
            Q(FIELDS, 'a farm', ('shed', 1), ('fence', 8), ('wall', 12)),
            Q(FIXED, 'a barn across the way', ('fence', 0), ('barn', 3)),
            Q(FIXED, 'up into the village', ('mould', 6), rises=((2, 4, 16), (10, 4, 16))),
            Q(FIXED, 'a house across the street', ('barrel', 1), ('home', 3), ('lamp', 13), level=UP),
            Q(FIXED, 'the square', ('well', 0), ('house2', 6), ('lamp', 13), level=UP),
            Q(FIXED, 'the gate of the tower', ('shed', 3), ('lamp', 1), ('gatehouse', 0), ('winch', 10), level=TOP),
            Q(FIXED, 'up to the tower', ('bench', 3), ('milestone', 14), level=UP, rises=((10, 4, 16),)),
            Q(FIXED, 'a dead tree', ('tree', 3), ('fence', 9), level=TOP),
            Q(FIXED, 'a wagon across the road', ('fence', 1), ('road cart', 8), level=UP),
            Q(FIXED, 'the tower', ('wall of the tower', 0), level=TOP),
            Q(FIXED, 'a grain store', ('fence', 0), ('store', 5), ('hay', 13)),
            Q(FIELDS, 'the edge of the village', ('fence', 0), ('frame', 5), ('hay', 13))]); return KEEP
WIND, OPENS, BREAKS, LIFTS, LIFTS_FULL, LIFTS_LAST = range(6)                             # what makes a tile change: gusts and flames, a door that is opened, a lamp that is shot down, and the big gate as it goes up
def cells():
    """The tiles that change, as in forest.py: (column, row and what changes it, the tile for each pose)."""
    out = []
    for s in sections():
        q = []
        def differ(pics, why):
            for x in range(16):
                for y in range(16):
                    t = [a[y*16:y*16+16, x*16:x*16+16].astype(np.uint8).tobytes() for a in pics]
                    if len(set(t)) > 1: q.append((x, y+why*256, t+[t[-1]]*(4-len(t))))
        for X in s.lamps:
            y = s.lamp_y; pics = []
            for k in range(4): a = s.pic.copy(); glass(a, X, y, k); pics.append(a)
            differ(pics, WIND)
            def bare(b): lamp(b, 24, GLASS, 15); b[GLASS-13:GLASS+8, 16:33] = np.where(np.isin(PIECES['lamp'][0][GLASS-13:GLASS+8, 16:33], (INK, SLATE, TAN, EMBER, WOOD)) & (np.abs(xx[GLASS-13:GLASS+8, 16:33]-24) < 8) & (yy[GLASS-13:GLASS+8, 16:33] > GLASS-12), 0, b[GLASS-13:GLASS+8, 16:33])
            differ([s.pic, s.draw('lamp', bare)], BREAKS)
        for n in ('barn', 'home'):
            if any(m == n for m, _ in s.what):
                def opened(b, n=n):
                    global front_door
                    keep = front_door; front_door = lambda pic, x: keep(pic, x, False); across(b, 0, n == 'barn'); front_door = keep
                differ([s.pic, s.draw(n, opened)], OPENS)
        if any(n == 'gatehouse' for n, _ in s.what):                          # the lower end of the gate runs down 4 in each column. in_: how far down in a tile it is on the right of it. See changes() in sections.h
            at = {u: s.draw('gatehouse', lambda b, u=u: tower(b, CORNER, u)) for u in range(-48, 113, 4)}; base = GROUND-s.level
            for c in range(WAY_L//16, WAY_R//16+1):
                for y in range((base-80)//16, base//16+1):
                    t = lambda in_: at[max(-48, min(112, base+(15-c)*4-y*16-in_))][y*16:y*16+16, c*16:c*16+16].astype(np.uint8).tobytes()
                    assert t(24) == t(40) and t(-8) == t(-24)
                    if len({t(k) for k in range(-8, 40, 4)}) > 1: q += [(c, y+LIFTS*256, [t(k) for k in (0, 4, 8, 12)]), (c, y+LIFTS_FULL*256, [t(k) for k in (32, 36, 24, 28)]), (c, y+LIFTS_LAST*256, [t(-8), t(-4), t(16), t(20)])]
        out.append(sorted(q, key=lambda c: c[0]))
    return out
LATE = {11, 12, 13, 15}; BETWEEN = {10, 14}                                     # the sections that are only met after the square and the wagon, and those two
def use():
    """Puts the village where the tools look for the forest."""
    done = cells(); W.STOPS, W.sections, W.cells = STOPS, sections, lambda: done
if __name__ == '__main__':
    from PIL import Image
    import village as V
    use(); q = sections(); _, col = W.front_lines(); pic = np.concatenate([s.pic for s in q], 1); high = np.concatenate([[s.edges[x//16] for x in range(256)] for s in q]); back = V.panorama(); y = np.arange(240)[:, None]; b = back[:240][:, np.arange(pic.shape[1]) % V.WIDE]; pal = np.array([V.SKY]+V.P[1:])*17
    img = pal[b, y]; f = pic[8:248]; img = np.where(f[..., None] > 0, col[np.clip(y+8+high[None, :], 0, 255), f], img).astype(np.uint8); Image.fromarray(img).save(sys.argv[1])
    print(len({t for s in q for t in W.tiles(s.pic)}), 'tiles', [len(c) for c in W.cells()])
