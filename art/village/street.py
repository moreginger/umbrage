"""The main street of the burnt village: the front layer of stage 2, in the same form as art/forest/forest.py gives the forest.
python3 street.py OUT.png      (all the sections side by side, twice their size, over the back layer)
Every piece is drawn once and stands at a multiple of 16, so wherever it comes again it shares its tiles."""
import math, os, random, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '../forest')]
import forest as W
from forest import INK, FREE, TAN, LIT, DARK, WOOD, LEAF, noise, GRIT, BAYER, curve, LEDGE, SOLID
import drawn as K
from drawn import STONE, CLAY
EMBER, ASH, SLATE = LEAF, LIT, FREE                                           # what the stage's own three colours are here
HGT, GROUND, WID, GLASS, MOST_RISE, PAD = 256, 228, 256, 136, 48, 16                                  # GLASS: the line in the middle of a lamp's glass
STOPS = {
 SLATE: [(0, '447'), (110, '447'), (140, '547'), (160, '656'), (226, '656'), (232, '656'), (242, '436'), (303, '325')],            # shaded thatch, then shaded plaster
 ASH: [(0, '89b'), (108, '89b'), (134, '889'), (156, 'a98'), (222, 'a98'), (230, 'a98'), (240, '768'), (262, '657'), (303, '446')],  # ash on the roofs, then plaster, then cobbles
 EMBER: [(0, 'b22'), (126, 'c22'), (131, 'e62'), (142, 'e62'), (148, 'c22'), (228, 'c11'), (255, 'c21'), (303, 'c21')],             # embers and claws. Hanging lamps are where it is orange
}
b8 = np.tile(BAYER, (HGT//4, WID//4)); sq = np.tile(GRIT, (HGT//64, WID//64)); yy, xx = np.mgrid[:HGT, :WID]
N = lambda sx, sy, seed: noise(WID, HGT, sx, sy, seed)
def tone(v, ramp, grain=.9):
    """Values 0 to 1 into colours, mixed in scattered grains."""
    z = np.clip(v, 0, .999)*len(ramp)-.5+(sq-.5)*grain; return np.array(ramp)[np.clip(np.round(z), 0, len(ramp)-1).astype(int)]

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
    ck = np.abs(N(26, 22, seed+9)-.5) < .012; q[ck & ~hole] = DARK; q = K.tidy(np.where(m, q, 0), times=2); pic[m] = q[m]
def dark_inside(pic, m, x, y, r, seed):
    """An opening. It is black in there, with embers still glowing low down."""
    pic[m] = INK; q = np.zeros_like(pic); w = '''
.....e.................
.e...ee....e.....e.....
.ee.ete..e.ee...ee..e..
eete.tee.eetee.eteeeete
#e#de#e#de#te#e#ed#e#d#'''
    K.rows(q, int(x)-11+seed % 3, int(GROUND if y > GROUND-10 else y)-5, w, K.KEY); on = m & (q > 0); pic[on] = q[on]
def bell_hole(pic, X):
    """Where they broke through the front of a house to get a bell out: one can see through it, in the shape of the bell."""
    z = GROUND-1-yy; w = np.interp(z, (0, 5, 9, 18, 34, 41, 45), (28, 26, 19, 14, 12.5, 9, 0))+2.2*(N(4, 5, 461)-.5); d = np.abs(xx+.5-X); m = (z >= 0) & (z < 45); rim = m & (d < w+3) & (d >= w); pic[rim] = np.where(d < w+1.4, INK, np.where((yy//3+xx) % 3 == 0, WOOD, DARK))[rim]; pic[m & (d < w)] = 0
    q = (z >= 0) & (z < 3.5*N(5, 99, 462)+1) & (d < w); pic[q] = np.where(sq > .5, SLATE, DARK)[q]
    beam(pic, (X-23, GROUND-51), (X+25, GROUND-46), 5, .5, 463)
def lamp(pic, X, y, reach):
    """An iron lamp that hangs from an arm on a post. y: the middle of its glass, which has to be on the lines where the ember colour is orange."""
    P = X+reach; a, b = sorted((X-(4 if reach > 0 else -4), P)); K.timber(pic, (P, y-23), (P, GROUND), 5, 141); K.timber(pic, (a, y-16), (b, y-16), 4, 142); K.timber(pic, (P-1, y-4), (P-10 if reach > 0 else P+10, y-14), 3, 143)
    K.rows(pic, P-4, GROUND-6, '..#####..\n.#dsssa#.\n#ddssssa#\n#dsssssa#\n#ddsssss#\n#########', K.KEY)
    pic[y-14:y-8, X] = INK
    for j, w in ((-8, 1), (-7, 2), (-6, 3), (-5, 4), (5, 4), (6, 3)): pic[y+j, X-w:X+w+1] = INK; pic[y+j, X+w-1] = SLATE; pic[y+j, X-w+1] = DARK
    for j in range(-4, 5):
        for i in range(-3, 4): e = math.hypot(i/2.2, (j-.6)/3.6); pic[y+j, X+i] = INK if abs(i) == 3 else TAN if e < .62 else EMBER if e < 1.25 or (i+j) % 2 else WOOD
def barrel(pic, X, h=25, w=20, seed=5):
    """A barrel of nine staves, with iron hoops."""
    for j in range(h):
        z = (j+.5)/h; half = w/2*(1-.17*(2*z-1)**2)
        for i in range(-w//2-1, w//2+2):
            u = (i+.5)/half
            if abs(u) >= 1: continue
            a = math.asin(u)/math.pi+.5; n = a*7; stave = int(n); e = n-stave; v = (1, 1, 2, 2, 2, 3, 2)[stave]
            v = 0 if e < .20 and abs(u) > .08 else v+1 if e > .72 and stave in (3, 4) else v-1 if (stave*5+j//5*3) % 7 == 0 and .3 < e < .6 else v; c = (INK, DARK, WOOD, TAN)[max(0, min(3, v))]
            if j in (4, 5, h-8, h-7): c = (DARK, SLATE, SLATE, SLATE, ASH, ASH, SLATE)[stave] if j in (4, h-8) else (INK, DARK, DARK, SLATE, SLATE, SLATE, DARK)[stave]
            if j in (6, h-6) or abs(u) > .93 or j == h-1: c = INK
            if j == 0: c = TAN if u > -.7 else WOOD
            if j == 1: c = INK if u < .8 else WOOD
            pic[GROUND-h+j, X+i] = c
FLICKER = ((.62, 1.25), (.5, 1.1), (.75, 1.3), (.42, .95))                    # how big the flame in a lamp is, in each of its four pictures
def glass(pic, X, y, pose):
    """Only the glass of a lamp. All of it is in one row of tiles, so little has to be drawn again when it flickers."""
    a, b = FLICKER[pose]
    for j in range(-4, 5):
        for i in range(-2, 3): e = math.hypot((i-(pose == 2)*.4)/2.2, (j-.6)/3.6); pic[y+j, X+i] = TAN if e < a else EMBER if e < b or (i+j) % 2 else WOOD
def cobbles(even=False):
    """The street: worn flagstones with a lit edge, on a wall of rough stones that shows more the higher the ground is. Both come again every 64 pixels, so that whatever stands on them shares its tiles. One stone in four lies a pixel lower, unless they have to be even."""
    P = 128; pic = np.zeros((HGT+MOST_RISE+PAD, P), int); pic[GROUND:] = INK; r = random.Random(3)
    q = K.wall(64, HGT+MOST_RISE-GROUND-9, 33, (10, 12, 11, 9, 13), (10, 19), lambda X, Y: 1.9 if Y < 9 else 1.55 if Y < 40 else 1.35, loop=True)
    for k in (0, 1): K.lay(pic, q, k*64, GROUND+9)
    pic[GROUND+9] = np.where(pic[GROUND+9] == ASH, DARK, pic[GROUND+9]); pic[GROUND+8] = INK                                  # in the shadow of the flagstones
    x = 0
    for w in (17, 13, 20, 14):
        low = r.choice((0, 0, 0, 1)) and not even; s = K.Stone(w, 9-low, r.choice((2, 2, 3)), r.random()).a; s[0, 1:] = 3
        if low: pic[GROUND, x:x+w] = 0
        for j in range(1, 3): s[j, 2:w-1] = np.maximum(s[j, 2:w-1], 2)
        s[-2, 1:] = 1; K.lay(pic, s, x, GROUND+low); x += w
    assert x == 64; pic[GROUND:GROUND+8, 64:] = pic[GROUND:GROUND+8, :64]
    pic[GROUND, (pic[GROUND] == INK)] = DARK
    for X, t in [(X+q, t) for q in (0, 64) for X, t in ((14, '..d.\nd.dd\nddwd'), (46, '.w..\nwwtw'), (29, 'ee'))]: n = t.count('\n')+1; K.rows(pic, X, GROUND-n+(1 if t[0] == 'e' else 0), t, K.KEY)      # burnt weeds and ash in the joints, and here and there a spark
    return np.concatenate([pic, pic], 1)
def vault(kind):
    """An arch of the cellars under the street, 64 wide, as far down as they go. Only the middle 32 pixels differ from one kind to the next, and only from 12 to 44 lines below the street, which is as much as the view shows."""
    a = STREET[:, 64:128].copy(); g = GROUND; cx, spring, floor = 32, g+38, g+43; half, thick = 22, 7
    for Y in range(g+14, floor):
        for X in range(64):
            u = X+.5-cx; v = spring-Y-.5
            if (math.hypot(u, max(0, v)) < half+(thick if v > 0 else 0)): a[Y, X] = INK
    K.ring(a, cx, spring, half, half+thick, 11, 341, lambda t: 1.7+.8*math.cos(t))
    for k, (h, l, w) in enumerate(((6, 7, 10),)):                             # the stones its sides are made of
        Y = spring
        K.lay(a, K.Stone(w, h, 2, 350+k, .6).a, cx-half-w, Y); K.lay(a, K.Stone(w, h, 3 if k == 1 else 2, 360+k, .6).a, cx+half, Y)
    far = K.wall(44, 48, 343, (7, 6, 7, 6), (8, 14), lambda X, Y: 1.9, .4); edge = (31, 33, 32, 30, 29, 31, 27, 26, 28, 25, 24, 22, 23, 20, 19, 21, 18, 17, 15, 16, 13, 12, 12, 11, 10, 8, 9, 7, 6, 7, 5, 4, 4, 3, 2, 2, 2, 2)
    for Y in range(g+16, floor-1):                                            # far inside, the light only reaches some of the back wall
        for X in range(cx-half+1, cx+half-1):
            if math.hypot(X+.5-cx, max(0, spring-Y)) < half-1 and X-cx+half > 40-edge[min(len(edge)-1, floor-2-Y)] and X < cx+half-3 and far[Y-g-14, X-cx+half] > 1: a[Y, X] = DARK
    a[floor-1:floor+1, cx-half:cx+half] = DARK; a[floor-1, cx-half+3:cx+half] = SLATE
    for X in (17, 29, 38, 50): a[floor-1:floor+1, X] = INK
    b = a.copy(); dim = (INK, DARK, DARK, WOOD, TAN); g -= 10
    if kind == 'flooded':                                                     # the water has come up, and something is in it
        top = g+38; b[top:floor, cx-half+1:cx+half-1] = DARK
        for k, runs in enumerate((((11, 53, SLATE), (15, 19, ASH), (36, 47, ASH)), (), ((13, 22, INK), (39, 45, SLATE)), ((41, 50, INK),), ((12, 16, SLATE), (43, 49, SLATE)), ((14, 24, INK), (40, 46, INK)), (), ((41, 47, SLATE), (13, 18, INK)), ((21, 30, INK), (44, 51, INK)), ((14, 18, SLATE),), ((33, 45, INK),), ((12, 21, INK), (46, 50, SLATE)), (), ((24, 38, INK),), ((11, 53, INK),))):
            for x0, x1, c in runs: b[top+k, x0:x1] = c
        for k in range(floor-top):                                            # it fades into the dark at the sides
            l, r = ((3, 2), (0, 1), (4, 5), (1, 2), (2, 0), (5, 4), (1, 3), (3, 1))[k % 8]; b[top+k, 16:18+l] = INK; b[top+k, 46-r:48] = INK
        K.rows(b, 20, top-6, """
.....######........
....#dddddd##......
...#ddssddddd#.....
..#dddddddddddd#...
..#d#aa#ddd#aa##...
..#d#ta#ddd#ta##...
.##dd##ddddd##d##..
.#dddddddddddddd#..
s.##############.ss
.ss.dd.......dd.s..
..#ss..ssssss.ss...
....##..dd...##....
.......taa...ta....""", K.KEY)                                                 # its head, just out of the water, its eyes and what they shine on
    if kind == 'roots':                                                       # a tree has come through the wall
        def root(pts, w0, w1, seed):
            r = random.Random(seed); P = [np.array(p, float) for p in pts]; n = 90
            for k in range(n+1):
                t = k/n*(len(P)-1); i = min(int(t), len(P)-2); u = t-i; p0, p1, p2, p3 = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]
                q = .5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3); w = w0+(w1-w0)*k/n+.35*math.sin(k*.5+seed)
                for yy2 in range(int(q[1]-w-2), int(q[1]+w+3)):
                    for xx2 in range(int(q[0]-w-2), int(q[0]+w+3)):
                        if not (g+27 <= yy2 < floor and cx-half < xx2 < cx+half-1): continue
                        d = math.hypot(xx2-q[0], yy2-q[1]); v = ((xx2-q[0])*.75-(yy2-q[1])*.66)/max(w, .6)
                        if d <= w: b[yy2, xx2] = TAN if v > .45 else WOOD if v > -.35 else DARK
                        elif d <= w+1 and b[yy2, xx2] not in (TAN, WOOD): b[yy2, xx2] = INK
        for q in (([(30, g+24), (24, g+33), (19, g+38), (17, g+46), (12, g+52)], 1.7, .5, 1), ([(37, g+24), (42, g+33), (40, g+41), (46, g+47), (50, g+52)], 1.9, .5, 2), ([(24, g+33), (28, g+39), (25, g+45), (22, g+52)], 1.1, .4, 3),
                  ([(33, g+22), (31, g+31), (35, g+38), (31, g+45), (35, g+49), (41, g+52)], 3.2, .9, 4), ([(35, g+38), (39, g+40), (37, g+46)], 1, .3, 5), ([(32, g+45), (28, g+49), (26, g+52)], 1.3, .5, 6)): root(*q)
        for Y, dark in ((28, {TAN: DARK, WOOD: INK, DARK: INK}), (29, {TAN: DARK, WOOD: DARK, DARK: INK}), (30, {TAN: WOOD, WOOD: DARK, DARK: DARK}), (31, {TAN: WOOD, WOOD: WOOD, DARK: DARK})):      # they come out of the dark under the roof
            for X in range(16, 48): b[g+Y, X] = dark.get(int(b[g+Y, X]), b[g+Y, X])
        K.rows(b, 40, floor-6, '.#####..\n#ssaa##.\n#dsssa#.\n#ddsss#.\n.#####..', K.KEY); K.rows(b, 14, floor-4, '.###.\n#dss#\n#ddd#', K.KEY)             # stones they pushed out
    if kind == 'bones':                                                       # the old dead, stacked up to make room for the new
        b[g+27:floor-1, 17:47] = INK; skull = """
.stttt..
sttaaat.
staaaat.
s##a##t.
d##a##t.
.ta#at..
.d#t#t..
.dtatd.."""
        for n, (X, Y) in enumerate(((18, 44), (25, 44), (32, 44), (39, 44), (21, 36), (28, 36), (35, 36), (25, 28), (32, 28))):
            q = skull if n not in (0, 4, 7) else skull.replace('a', 's').replace('t', 'd') if n == 0 else skull.replace('a', 't').replace('t', 's', 6)
            K.rows(b, X, g+Y, q, K.KEY)
    if kind == 'casks':
        b[g+30:floor-1, 17:47] = INK
        for X, Y in ((23, 47), (39, 47), (31, 36)):
            for j in range(-6, 7):
                for i in range(-7, 7):
                    d = math.hypot((i+.5)/7.2, j/6.3)
                    if d < 1: K.dot(b, X+i, g+Y+j, INK if d > .9 else (TAN if i > 1 and j < 1 else WOOD if i > -4 else DARK) if d > .72 else INK if d > .62 else INK if i % 4 == 2 else DARK if i < -2 else WOOD)
    if kind == 'fire':
        b[g+30:floor-1, 17:47] = INK
        K.rows(b, 17, g+38, '''
.......####################
.....##ss#sssss#sssss#saa##
....#ddd#dddss#dssss#sssaa#.
....#dd################saa#.
...#dd##..............##ss#.
...###......e...........##a#
...#d#.....ee..e...e....#sa#
...#d#..e..ete.ee.ee.e..#ss#
...###.ee.etteettette.e.##s#
...#d#.eteettttettttteee#ss#
...#d#eeteetttttttttette#sa#
...####ddwd#dwwd#wwd#wd####.
...#dd##dd##dddd#ddd#d##ss#.''', K.KEY)
    Y, X = np.mgrid[GROUND+12:GROUND+44, 16:48]; inside = np.where(Y < spring, np.hypot(X+.5-cx, spring-Y-.5) < half-1, True); a[GROUND+12:GROUND+44, 16:48] = np.where(inside, b[GROUND+12:GROUND+44, 16:48], a[GROUND+12:GROUND+44, 16:48]); return a
def cart(pic, x):
    """A handcart that was left behind, tipped on its shafts. 96 wide, and its bed is 30 up."""
    g = GROUND; K.timber(pic, (x+58, g-26), (x+93, g-3), 4, 61); K.timber(pic, (x+9, g-9), (x+9, g-24), 4, 62)
    K.wheel(pic, x+36, g-15, 15, 60, 8, 4, g, .3)
    for k, (Y, b) in enumerate(((-28, 0), (-21, .35))): K.timber(pic, (x+4, g+Y), (x+66, g+Y), 6, 63+k, b)
    for X in (8, 35, 62): K.timber(pic, (x+X, g-32), (x+X, g-17), 4, 66+X)
    K.rows(pic, x+33, g-18, '.###.\n#sas#\n#####', K.KEY); K.rows(pic, x+84, g-9, '##.\n#a#\n.##', K.KEY)
    K.rows(pic, x+42, g-37, '..#####..\n.#wtwtt#.\n#dwwtwtt#\n#wdwwtwtt#\n#wwdwwwtw#', K.KEY)          # a sack is still on it
def frame(pic, x):
    """A house that burnt down to its bones. Only what was stone still stands: the chimney with its hearth, and a corner of the wall. The timbers lean on that, black and split. 128 wide. Its tie beam is 58 up, and she can stand on it."""
    g = GROUND; r = random.Random(83)
    # behind: the far posts, and a rafter that has come to rest against the chimney
    K.timber(pic, (x+100, g-54), (x+96, g), 4, 84, 1, 1); K.timber(pic, (x+22, g-58), (x+50, g-94), 5, 85, .9); K.timber(pic, (x+36, g-76), (x+30, g-86), 3, 90, 1)
    # the chimney: a broad breast with the hearth in it, sloping shoulders, and a stack that has lost its top on one side
    def wide(h): return (44, 90) if h < 50 else (44+(h-50)*.8, 90-(h-50)*.8) if h < 62 else (54, 80)
    a = K.wall(48, 112, 86, (8, 10, 7, 9), (9, 17), lambda X, Y: 1.45+1.1*(X/48)-(.7 if 38 < Y < 66 else 0)+(.25 if Y > 90 else 0))
    for h in range(0, 102):
        l, q = wide(h); top = 101-(0, 0, 1, 3, 3, 4, 7, 7, 8, 11, 11, 12, 12)[max(0, min(12, int((0)*1)))]
        for X in range(int(l), int(q)):
            ragged = 100-[0, 0, 1, 1, 2, 5, 5, 6, 6, 7, 7, 8, 8, 9, 13, 13, 14, 14, 15, 15, 18, 18, 19, 19, 20, 20][min(25, max(0, 79-X))]
            if h > ragged: continue
            v = STONE[a[111-h, X-43]]; e = X in (int(l), int(q)-1) or h == ragged; K.dot(pic, x+X, g-1-h, INK if e and not (X == int(q)-1 and h % 11 > 3) else v if not e else ASH)
    for X in range(43, 91): K.dot(pic, x+X, g-51, INK) if 44 <= X < 90 else None
    K.timber(pic, (x+46, g-31), (x+88, g-31), 6, 87, .35)                   # the beam over the hearth
    for h in range(0, 28):                                                   # the hearth itself, sooty, with a pot that still hangs there
        for X in range(53, 81):
            if h > 23 and (X < 53+(h-23)*2 or X > 80-(h-23)*2): continue
            K.dot(pic, x+X, g-1-h, INK if 54 < X < 78 else DARK)
    for X, h in ((56, 20), (57, 21), (76, 19), (77, 18), (75, 12), (56, 11), (77, 9)): K.dot(pic, x+X, g-h, DARK)
    K.chain(pic, x+67, g-27, g-20); K.rows(pic, x+61, g-20, '''
..#ddss#..
.#ssssaas#
#dddsssaa#
#ddddsssa#
#ddddsssa#
.#ddddds#.
..######..''', K.KEY)
    K.rows(pic, x+57, g-9, '''
......e..............
...e.ee.....e..e.....
..ee.ete...ee.ete....
.eetette.eetettte.e..
#e#tet#te#ete#tet##e#
##d#e##d#e#dd#e##d##d''', K.KEY)
    # the corner of the wall on the left: footing, posts, plaster that has come away from its woven sticks
    q = K.wall(34, 13, 88, (6, 7), (8, 14), lambda X, Y: 1.9+.4*X/34); K.lay(pic, q, x+6, g-13)
    edge = [44, 44, 43, 43, 41, 40, 40, 37, 36, 36, 33, 30, 30, 28, 27, 25, 25, 21, 20, 19, 16, 16, 14, 14, 13]
    for i, top in enumerate(edge):
        for h in range(13, top):
            X = x+17+i; Y = g-1-h; stick = h > top-5-(i*5 % 4) or (i-9)**2/22+(h-26)**2/16 < 1
            if stick: c = (INK, WOOD, DARK, INK)[(h+(i//4 % 2)*2) % 4] if i % 8 else DARK
            else: c = SLATE if (i*3+h) % 23 < 17 or h > 34 else ASH if i > 5 and h < 30 else DARK
            K.dot(pic, X, Y, c)
        K.dot(pic, x+17+i, g-top, INK)
    for X, Y, c in ((24, 17, ASH), (25, 17, ASH), (26, 18, ASH), (31, 16, ASH), (32, 16, ASH), (33, 17, ASH), (30, 22, ASH), (31, 22, ASH), (32, 23, ASH)): K.dot(pic, x+X, g-Y, c)
    K.timber(pic, (x+12, g-60), (x+12, g-8), 7, 91, .75); K.timber(pic, (x+17, g-46), (x+28, g-57), 4, 92, .9)
    K.timber(pic, (x+98, g-58), (x+94, g-1), 6, 93, .9); K.timber(pic, (x+90, g-30), (x+122, g-3), 5, 94, .8)
    K.timber(pic, (x+5, g-56), (x+103, g-56), 6, 95, .7)                    # the tie beam, still in one piece
    K.rows(pic, x+100, g-60, '...ss\n..ssd\n.....\n', K.KEY)
    # what fell: roof and rafters in a heap
    K.heap(pic, x+80, x+125, 12, g, 96, STONE, (6, 12), 1.5); K.heap(pic, x+14, x+50, 6, g, 97, STONE, (5, 9), 1.6)
    K.timber(pic, (x+84, g-8), (x+112, g-14), 4, 98, .9); K.timber(pic, (x+18, g-3), (x+46, g-7), 4, 99, .8)
    for X, Y in ((92, 3), (93, 3), (93, 4), (107, 5), (108, 5), (108, 4), (118, 2), (119, 2), (26, 3), (27, 3)): K.dot(pic, x+X, g-Y, EMBER)
def hay(pic, x):
    """Three sheaves of straw that lean on one another. The one on the left is burnt. 48 wide and 32 high."""
    g = GROUND
    for n, (c, w, burnt) in enumerate(((13, 8.5, 1), (35, 8.5, 0), (24, 10, 0))):
        r = random.Random(110+n); strands = [r.choice((1, 1, 2, 2, 3, 2)) for _ in range(26)]
        for h in range(32):
            half = np.interp(h, (0, 4, 17, 20, 27, 31), (w, w*.96, w*.62, w*.58, w*.92, w*1.02)); lean = (c-24)*-.010*h
            for X in range(int(c-half-2), int(c+half+3)):
                u = (X+.5-c-lean)/half
                if abs(u) >= 1: continue
                k = int((u+1)*6.5+.5*(n == 1)); top = 31-(0, 2, 1, 3, 0, 1, 0, 2, 0, 1, 3, 1, 2, 4)[(k*5+n) % 14]
                if h > top: continue
                v = strands[k]+(1 if u > .45 else 0)-(1 if u < -.35 else 0)-(1 if 15 < h < 18 or h < 2 else 0); v = 0 if abs(u) > .88 or (k*3+n) % 7 == 2 and h < 29 and not 17 < h < 21 else v
                if burnt: v = min(v-1, 1) if h > 9+(k*7 % 5) else v-1
                if 18 <= h < 21: v = 3 if h == 20 and u > -.5 else 2 if h == 19 else 0
                K.dot(pic, x+X, g-1-h, CLAY[max(0, min(3, v))])
    for X, Y, c in ((9, 27, EMBER), (10, 26, EMBER), (15, 23, EMBER)): K.dot(pic, x+X, g-Y, c)
    K.rows(pic, x+3, g-2, '.t..............................t.ww....\ntwtw..............................wtttwt.', K.KEY)
def fence(pic, x):
    """A fence of split rails. One of them has come down at its end. From 16 to 96."""
    g = GROUND
    for a, b, t, s in (((18, 26), (50, 28), 5, 1), ((18, 13), (50, 14), 5, 2), ((46, 28), (80, 31), 5, 3), ((50, 15), (78, 2), 5, 4)): K.timber(pic, (x+a[0], g-a[1]), (x+b[0], g-b[1]), t, 170+s)
    for X, h, d in ((24, 35, 0), (50, 33, 1), (76, 39, -1)):
        K.timber(pic, (x+X+d, g-h), (x+X, g), 7, 175+X, 0, 2, False); K.rows(pic, x+X-4+d, g-h-3, '....##..\n..##wt#.\n.#wwttt#', K.KEY)
    for X, h in ((24, 26), (50, 28), (76, 30), (24, 13), (50, 14)): K.rows(pic, x+X-2, g-h-1, 'ds\n#d', K.KEY)
def again32(a): return a[:, :32][:, xx[0] % 32]                               # the first 32 pixels over and over, so that a wide thing shares its tiles
ROOF, CEILING, UNDER = 76, 54, 30                                              # a building across the way: how high its roof and its ceiling are, and the bottom of the half of its back door that is jammed
def front_door(pic, x, shut=True, bar=True):
    """The door on the left of a building across the way. Shut, one looks along it from inside: its planks are narrow, and a heavy bar lies across them in iron hooks. Open, it has swung back against the wall, and shows its face."""
    g = GROUND; h = CEILING
    K.timber(pic, (x+2, g-h-1), (x+2, g), 5, 131)                             # the post it hangs on
    if shut:
        for X in range(5, 16):                                                # four planks, seen at a slant, so the top falls away and the foot rises a little
            top = h-2-(X-5)//4; p = (0, 1, 2, 0, 1, 2, 0, 1, 2, 1, 3)[X-5]
            for k in range(0, top): K.dot(pic, x+X, g-1-k, INK if p == 0 or k == top-1 or k == 0 else TAN if p == 3 and k % 17 > 2 else DARK if p == 1 and (k*3+X*5) % 13 < 7 else WOOD)
        for v in (45, 9):                                                     # the hinges: straps with a round end
            K.rows(pic, x+4, g-v-3, '''
.##########.
#aassssassa#
#sssd#sssds#
.##########.''', K.KEY)
        K.rows(pic, x+13, g-22, '.#.\n#s#\n#a#\n.#.', K.KEY)                                                                                 # its ring
        if bar:
            K.rows(pic, x+5, g-35, '''
.......##.##..
.......#s#sa#.
#########s#a##
tttwttt#s#tttt
wwdwwwd#s#twwt
wdwwwdw#s#tdwt
dddwddd#s#wwdt
#########s####
.......#ssa#..
........###...''', K.KEY)
        return
    # its face: five boards, held by two ledges and a brace, with iron straps on them
    r = random.Random(135); wides = (7, 6, 7, 6, 6); X0 = x+7; Y0 = g-h+4; tall = h-6; p = X0
    for n, w in enumerate(wides):
        streak = [(r.randrange(1, w-1), r.randrange(0, tall-12), r.randrange(7, 22)) for _ in range(4)]
        for i in range(w):
            for j in range(tall-(r.random() < 0)):
                c = INK if i == 0 else TAN if i == w-1 and (j*7+n*11) % 19 > 3 else DARK if any(i == s and a <= j < a+b for s, a, b in streak) else WOOD
                K.dot(pic, p+i, Y0+j, INK if j in (0, tall-1) else c)
        p += w
    for j in range(tall): K.dot(pic, p, Y0+j, INK)
    K.timber(pic, (X0+2, g-14), (X0+29, g-35), 5, 137)
    for v in (42, 12):
        K.rows(pic, x+5, g-v-3, '''
.##############################.
#ssassssassssassssasssssassss##.
#sd#sssd#sssd#sssd#ssssd#sssaas#
#dddddddddddddddddddddddddddd##.
.##############################.''', K.KEY)
    K.rows(pic, x+32, g-30, '.##.\n#as#\n#..#\n#..s\n.sa.', K.KEY)
    K.timber(pic, (x+14, g-2), (x+40, g-3), 5, 138)                           # the bar is on the ground
def across(pic, x, barn):
    """A building that stands across the way, cut open so that one can see in. 160 wide, from x+8. The front door is on the left. The back door is in two halves: the upper one is jammed, so one has to crawl or slide under it."""
    g = GROUND; x0, x1 = x+8, x+168; room = (xx >= x0) & (xx < x1) & (yy >= g-CEILING) & (yy < g); far = np.minimum(xx-x0, x1-1-xx); R = lambda sx, sy, k: again32(noise(32, HGT, sx, sy, k)[:, xx[0] % 32])
    if barn:                                                                  # boards at the back. Some have shrunk apart, and one can see out between them
        p = xx % 8; q = tone(.34+(R(4, 26, 301)-.5)*.7, [INK, INK, DARK, DARK, WOOD], 0); q[p == 0] = INK; v = xx % 32; q[(((v == 7) | (v == 8)) & (yy > g-47) & (yy < g-9)) | ((v == 16) & (yy > g-38) & (yy < g-14)) | ((v >= 23) & (v < 25) & (yy > g-44) & (yy < g-25))] = 0; q[(xx-x >= 105) & (xx-x < 112) & (yy > g-46-(xx % 3)) & (yy < g-21+(xx*5 % 4))] = 0   # and half of one is gone
    else:                                                                     # plaster, dark with soot
        q = tone(.36+.40*(R(16, 18, 303)-.5)+.34*(R(6, 5, 304)-.5)+.004*(yy-g+30), [INK, DARK, DARK, DARK, DARK], 0); q = K.tidy(q); crack = np.abs(R(16, 14, 302)-.5) < .02; q[crack & (q == DARK)] = INK
    pic[room] = q[room]; low = room & (yy >= g-5); q = np.where((yy == g-1) & (xx % 11 > 2) | (yy == g-3) & (xx % 16 < 7), DARK, INK); pic[low] = q[low]
    for X in (56, 120): beam(pic, (x+X, g-CEILING), (x+X, g), 6, 0, 306)
    for X, a in ((56, -13), (56, 13), (120, -13), (120, 13)): beam(pic, *sorted(((x+X, g-CEILING+15), (x+X+a, g-CEILING+3))), 3.4, 0, 308)
    if barn:
        heap = np.clip(1-((xx-x-84)/29.)**2, 0, 1)**.55*(26+5*(N(4, 99, 311)-.5)); m = room & (yy >= g-heap); stalk = noise(WID, HGT, 1, 9, 312)[yy, np.clip(xx+(yy-g+20)//2, 0, WID-1)]; q = tone(.46+.012*(xx-x-84)+(stalk-.5)*.9, [INK, DARK, WOOD, WOOD, TAN], .4); pic[m] = q[m]
        beam(pic, (x+134, g-38), (x+142, g-1), 2.4, .1, 313)                  # a rake against the wall
        for k in range(-5, 6, 2): pic[g-42:g-37, x+133+k] = WOOD
        pic[g-38, x+127:x+140] = TAN
    else:
        q = K.wall(36, 34, 314, (9, 8), (8, 14), lambda X, Y: 1.7+.8*X/36); K.lay(pic, q, x+66, g-34)                                            # the hearth, not quite out
        for h in range(23): k = 11 if h < 18 else 11-(h-17)*2; pic[g-1-h, x+84-k:x+84+k] = INK
        K.rows(pic, x+73, g-6, '......e..............\n...e.ee.....e..e.....\n..ee.ete...ee.ete....\n.eetette.eetettte.e..\n#e#tet#te#ete#tet##e#\n##d#e##d#e#dd#e##d##d', K.KEY)
        K.timber(pic, (x+63, g-36), (x+105, g-36), 5, 316)
        K.rows(pic, x+67, g-46, '..###...............###..\n.#wwt#...##........#sa#..\n..#w#...#sa#......#dssa#.\n.#dwt#..#ss#.###..#ddss#.\n#ddwwt##sssa##t#.#dddssa#\n#dddwt##dssa#wwt##dddsss#\n#ddwww##dsss#wwt#.#ddss#.\n.#ddw#..#ds#.#w#...####..', K.KEY)
        K.timber(pic, (x+127, g-18), (x+151, g-18), 4, 317); K.timber(pic, (x+131, g-16), (x+130, g), 4, 318); K.timber(pic, (x+147, g-16), (x+148, g), 4, 319); K.rows(pic, x+133, g-25, '.........##.\n........#sa#\n.######.#ss#\n#saassa##ds#\n.######..##.', K.KEY)   # a table, still laid
        K.timber(pic, (x+130, g-6), (x+148, g-6), 3, 320)
    dim = room & (far < 2); pic[dim] = INK
    # the back door: the lower half stands open, outside. The upper half has a fallen beam against it
    K.timber(pic, (x1-3, g-CEILING), (x1-3, g-UNDER), 5, 321); pic[g-CEILING:g-UNDER, x1-11:x1-5] = np.array([INK, DARK, WOOD, TAN, INK, WOOD])[None, :]
    K.rows(pic, x1-12, g-45, '.###########.\n#aassssassaa#\n#sdsssdsssds#\n.###########.', K.KEY); pic[g-UNDER-1, x1-11:x1] = INK
    K.timber(pic, (x1-33, g-CEILING+5), (x1-8, g-UNDER-4), 6, 323, .8)
    for i in range(23):
        for Y in range(g-27, g-1): p = i % 7; pic[Y, x1+1+i] = INK if p == 0 or i == 22 or Y in (g-27, g-2) else TAN if p == 6 and (Y*3+i) % 11 > 2 else DARK if p == 2 and (Y+i*5) % 17 < 8 else WOOD
    K.timber(pic, (x1+3, g-6), (x1+20, g-23), 4, 325); K.rows(pic, x1, g-22, '######################\n#ssassssassssassssaas#\n#dssdddsssddddssddsss#\n######################', K.KEY)
    # the roof: a heavy beam, thatch on it, and a trodden ridge that she can walk along
    top = g-ROOF+1.5*(R(16, 99, 325)-.5); fringe = g-CEILING+1+4*(again32(noise(32, 8, 3, 8, 326)[:, xx[0] % 32])[0]-.4); m = (xx >= x0-3) & (xx < x1+3) & (yy >= top) & (yy < fringe[None, :]); jag = noise(32, 8, 2, 8, 327)[0][xx % 32]; stalk = R(1, 10, 328); big = R(16, 14, 329)
    row = (yy-g+ROOF+5*(jag-.5)) % 11/11; q = tone(.50+.5*(stalk-.5)+.4*(big-.5)+.25*(row-.45), [INK, DARK, DARK, WOOD, SLATE, SLATE, ASH], 0); q[row < .12] = INK; q[(stalk > .74) & (big > .55)] = TAN; q[(yy < top+1.4) & (stalk > .25)] = ASH; q[yy > fringe[None, :]-1.6] = INK; pic[m] = q[m]
    front_door(pic, x0)
TOWER_X, WAY_L, WAY_R = 16, 192, 256                                         # in the section of the gate: where the tower begins, and the way in. That is four whole columns, so its gate needs few tiles
LIFT_X, LIFT_ALL, GAP_X = 203, 56, 150                                                    # the big gate: where people wait for it, and how far it goes up. And the hole in the wall that her brother crawls in through
DITHER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])+.5)/16       # the light fades out in a pattern of dots, as it has only the one colour
GLOW_LINES, GLOW_X = 56, 196
def milestone(pic, x):
    """A stone by the road to the tower, with a bell and three notches cut into it."""
    K.rows(pic, x+3, GROUND-35, '''
......#######.....
....##aaaaaaa##...
...#ssssssaaaaa#..
..#dsssssssssaaa#.
..#dssss##ssssaa#.
..#dsss####ssssa#.
..#dsss####sssaa#.
..#ddss####sssaa#.
..#dss######ssaa#.
..#dssss##ssssaa#.
..#ddsssssssssaa#.
..#ddss####sssaa#.
..#ddsssaaasssaa#.
..#dsss####sssaa#.
..#ddsssaaasssaa#.
..#ddss####sssaa#.
..#ddsssaaassdsa#.
..#dddssssssdssa#.
..#ddsssssssssaa#.
..#ddssssssssssa#.
.#dddsssssssssaa#.
.#ddddssssssssaa#.
.#dddsssdsssssaaa#
.#ddddsdssssssssa#
#ddddddsssssssssa#
#dddddssssssssssa#
##################''', K.KEY)
    pic[GROUND-8:GROUND, x+3:x+21] = pic[GROUND-16:GROUND-8, x+3:x+21]; K.rows(pic, x, GROUND-7, '''
..####.............###...
.#dssa#..........##ssa#..
.#ddssa#........#dsssaa#.
#dddsssa#......#ddsssssa#
#ddddsss#..##..#dddsssss#
#dddddss##dsa###ddddssss#
#########################''', K.KEY)
def mould(pic, x):
    """The clay mould of a bell, broken open in two after the casting. 64 wide. The near half has slumped to 24 high, and the other still stands, 44 high. One can see the shape of the bell inside."""
    g = GROUND
    for X, w, h, k in ((45, 18, 44, 0), (14, 13, 24, 1)):
        for j in range(h):
            z = j/h; out = w*np.interp(z, (0, .10, .5, .85, 1), (1., .98, .88, .76, .62)); d0 = 2 if k == 0 else -2; ins = w*np.interp(z, (0, .05, .16, .30, .60, .76, .87), (.88, .82, .60, .45, .39, .32, 0)) if z < .87 else 0
            jag = (0, 0, 1, 1, 0, 2, 2, 1)[(j//2+k*3) % 8]
            for i in range(-int(out)-1, int(out)+2):
                u = (i+.5)/out
                if abs(u) >= 1: continue
                a = i+.5-(-d0); v = 2 if u > -.25 else 1; v = 3 if u > .62 and u < .92 else v; band = j % 11 in (7, 8)
                if band: v = min(3, v+1) if j % 11 == 8 else 0                # rings of rope that held the clay together
                elif (int(u*7+9)*5+j//4*3) % 11 == 0: v = max(1, v-1)
                if abs(a) < ins+3-jag*.5 and ins: v = 3 if a > 0 and abs(a) > ins+1 else 2 if a > 0 else 0 if abs(a) < ins+1.5 else 1         # the broken edge
                if j >= h-2: v = 3 if u > -.6 else 2
                if abs(u) > 1-1.3/out or j == 0: v = 0
                c = CLAY[v]
                if ins and abs(a) < ins:                                      # inside: smooth, blackened, with the lines that were pressed into the bell
                    e = ins-abs(a); c = SLATE if a < 0 and e < 1.6 and j > 2 else DARK if a < 0 and e < 5-(j % 7 == 3) else INK
                    if int(z*h) in (int(.18*h), int(.70*h)) and a < ins*.4: c = SLATE if a < 0 else DARK
                K.dot(pic, x+X+i, g-1-j, c)
    K.rows(pic, x+24, g-7, '...##...\n..#wt#..\n.#dwwt#.\n#ddwwtt#\n#dddwwt#\n########\n', K.KEY); K.rows(pic, x+57, g-5, '..##..\n.#wt#.\n#dwwt#\n#ddww#\n######', K.KEY); K.rows(pic, x, g-3, '.##..\n#wt#.\n####.', K.KEY)
def road_cart(pic, x):
    """The wagon that was to take the great bell up to the tower. It never got there. 80 wide. Its bed is 46 high, and there is just room to slide under it."""
    g = GROUND
    # its bed: two long beams on two cross ones, with the wheels on the ends of the axles
    K.timber(pic, (x+2, g-34), (x+78, g-34), 7, 208); K.timber(pic, (x+3, g-43), (x+77, g-43), 6, 209, .18); pic[g-40:g-38, x+4:x+77] = INK
    for X in (4, 28, 52, 76): K.timber(pic, (x+X, g-48), (x+X, g-31), 5, 210+X, 0)
    for cx, s in ((16, 206), (64, 207)):
        for Y in range(g-32, g-10):                                           # the block that the axle runs through, bolted up to the bed
            k = int(np.interp(g-Y, (10, 15, 32), (5, 6, 10)))
            for X in range(-k, k+1): K.dot(pic, x+cx+X, Y, INK if abs(X) == k or Y == g-11 else TAN if X == k-1 else DARK if X < -k+3 or (X*5+Y) % 13 < 2 else WOOD)
        K.wheel(pic, x+cx, g-19, 19, s, 8, 4.6, g, .35 if cx < 40 else .1)
        K.rows(pic, x+cx-5, g-24, '...####...\n.##wwtt##.\n.#wwttta#.\n#dw####ta#\n#dw#sa#tt#\n#dw#ds#tt#\n#dw####tt#\n.#dwwwtt#.\n.##ddww##.\n...####...', K.KEY)            # its hub, and the end of the axle with its pin
    # the bell sits flat on the bed, mouth down, with wedges against its lip and ropes over its shoulders. It is far too heavy to hang
    K.bell(pic, x+40, g-47, 39, 26, 203, 0)
    for X, m in ((9, 1), (71, -1)):
        for j in range(7):
            for i in range(j+2): K.dot(pic, x+X+m*(i-j+4)+(m < 0), g-53+j, INK if j in (0, 6) or i in (0, j+1) else TAN if j < 3 else WOOD)
    for X in (5, 75): K.timber(pic, (x+X, g-58), (x+X, g-44), 5, 214+X)
    for l, q in (((6, -55), (27, -72)), ((74, -55), (53, -72))): K.rope(pic, [(x+l[0], g+l[1]), (x+q[0], g+q[1])], 2)
    K.rope(pic, [(x+27, g-72), (x+34, g-70), (x+46, g-70), (x+53, g-72)], 2)
    for X in (3, 73): K.rows(pic, x+X, g-57, '#twt#\n#wtw#\n#twt#', K.KEY)                                                      # tied round the stakes
def grain_store(pic, x):
    """A small barn for grain, on stone feet shaped like mushrooms, which keep the rats out. 96 wide. Its roof is in kit.py. The way under it is 30 high, but the beams under its floor hang down into it and the feet are low and broad."""
    g = GROUND; m = (xx >= x+10) & (xx < x+86) & (yy >= g-30) & (yy < g); pic[m] = INK
    for X, Y, n in ((29, 7, 6), (31, 6, 9), (60, 7, 5), (62, 6, 8), (28, 12, 4), (66, 11, 4)): pic[g-Y, x+X:x+X+n] = DARK
    for X in (17, 48, 79):
        K.rows(pic, x+X-14, g-21, '''
.......#############........
.....##ssssssaaaaaaa##......
...##ddsssssssssaaaaaa##....
..#dddssssssssssssaaaaaa#...
.#ddddddsssssssssssssaaaa#..
.#dddddddddssssssssssssss#..
.##ddddddddddddddddsssss##..
...###################.#....
......#dddddsssssa#.........
......#ddddssssssa#.........
......#dddddsssssaa#........
.....#ddddssssssssa#........
.....#dddddsssssssa#........
.....#ddddsssssssssa#.......
....#dddddssssssssaa#.......
....#################.......
..##ssssssssaaaaaaaa###.....
..#dddsssssssssssssaaa#.....
..#ddddddssssssssssssa#.....
..#dddddddddsssssssssa#.....
..#####################.....''', K.KEY)
    K.timber(pic, (x+8, g-25), (x+88, g-25), 7, 407)
    for X in range(12, 86, 12): K.rows(pic, x+X, g-31, '#wwt#\n#dwt#\n#dww#\n#####', K.KEY)
    K.timber(pic, (x+6, g-33), (x+90, g-33), 6, 406); r = random.Random(410)
    for k in range(4):                                                        # boards, one over the other, each in two or three lengths
        Y = g-62+k*7; X = x+10
        while X < x+86:
            n = min(r.randrange(18, 40), x+86-X)
            for i in range(n):
                for j in range(7): K.dot(pic, X+i, Y+j, INK if j == 6 or i == 0 else TAN if j == 0 and (i*3+k*5) % 11 > 1 else DARK if (j == 4 and (i+k*9) % 21 < 11) or j == 5 or (j == 2 and (i+k*5) % 27 < 6) else WOOD)
            X += n
    for X in (12, 34, 62, 84): K.timber(pic, (x+X, g-63), (x+X, g-35), 5, 408+X)
    pic[g-55:g-35, x+40:x+57] = INK; K.timber(pic, (x+38, g-56), (x+58, g-56), 4, 416); K.rows(pic, x+40, g-40, '....tw..........\n..twttt.........\n.wtttwttt.......\ntttwtttttwt.....\nttttttwttttttw..', K.KEY)            # its hatch is open, and there is a little grain left
def small_door():
    """The barred door for the loading screen's hint, 16 wide and 64 high: shut, and without its bar. She has no dark brown there to draw it with."""
    out = []
    for bar in (True, False): a = np.zeros((HGT, WID), int); front_door(a, 0, True, bar); a = a[GROUND-64:GROUND, :16].copy(); a[a == DARK] = INK; out.append(a)
    return out
FIRES = 8
def falling():
    a = np.zeros((16, 16), int); b = np.zeros((HGT, WID), int); lamp(b, 24, GLASS, 15); glass(b, 24, GLASS, 2); q = b[GLASS-8:GLASS+8, 16:32]; a[:15, 2:14] = q[:15, 2:14]; return a
FLIES = 4                                                                     # how many pictures the thrown torch turns over in
def flying(k):
    """Her brother's torch in the air, 32 by 24: it turns end over end, and its flame is left behind it, up and to both sides."""
    a = np.zeros((24, 32), int); t = 2*math.pi*(k+.35)/FLIES; ux, uy = math.cos(t), -math.sin(t); cx, cy = 16, 14
    for i in range(-14, 15): q = i/2; X, Y = int(round(cx+q*ux)), int(round(cy+q*uy)); K.dot(a, X, Y+1, INK); K.dot(a, X, Y, TAN if i % 6 else WOOD)
    hx, hy = cx+7*ux, cy+7*uy
    for Y in range(24):
        for X in range(32):
            up = hy-Y; lean = 1.4*math.sin(up*.9+k*1.7); w = 4.4*(1-up/9)**.6 if 0 <= up < 9 else math.sqrt(max(0, 16-up*up)) if -4 < up < 0 else 0; d = abs(X+.5-hx-lean*(up > 1))
            if d < w: a[Y, X] = TAN if d < w*.6 and -3 < up < 5 else EMBER
    return a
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
BARRED = -99                                                                  # instead of the bottom of a box: a door that can be opened. The game knows it by this
def pieces():
    P = {
     'lamp': lambda a: (lamp(a, 24, GLASS, 15), glass(a, 24, GLASS, 0)), 'barrel': lambda a: barrel(a, 16), 'cart': lambda a: cart(a, 0), 'frame': lambda a: frame(a, 0), 'hay': lambda a: hay(a, 0),
     'fence': lambda a: fence(a, 0), 'milestone': lambda a: milestone(a, 0), 'road cart': lambda a: road_cart(a, 0), 'mould': lambda a: mould(a, 0)}
    out = {}
    for n, draw in P.items(): a = np.zeros((HGT, WID), int); draw(a); a[GROUND:] = 0; out[n] = a
    return out
STREET = PIECES = None
WIND, OPENS, BREAKS, LIFTS, LIFTS_FULL, LIFTS_LAST, LIGHTS = range(7)                          # what makes a tile change: gusts and flames, a door that is opened, a lamp that is shot down, the big gate as it goes up, and the torchlight in the hole beside it
