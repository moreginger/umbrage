"""The large things in the village's street: the town house that burns, the oak and the small tree. Also the road, with a wall under it whose stones interlock everywhere."""
import sys, os, math, random
import numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')+'/'; sys.path[:0] = [R+'village', R+'forest', R+'heroine', R+'placeholder']
import street as S, forest as W, drawn as K
from street import *
from drawn import STONE, CLAY
import street as S, forest as W, drawn as K
g = GROUND
def blank(): return np.zeros((HGT, WID), int)

# ---- the wall under the street: bands of 16 lines, as high as the steps in the road, so the same stones carry on through every slope
def bands():
    """32 lines and 64 pixels that come again and again. The road steps by 16, so the wall starts on the first line or on the 17th, and either way with a stone of a good height."""
    a = K.wall(64, 32, 61, (10, 13, 9), (13, 23), lambda X, Y: 1.62, loop=True); return np.array(STONE)[a]
BAND = bands(); COB, EVEN = S.cobbles(), S.cobbles(True); LOW_STONE = [x for x in range(64) if not COB[GROUND, x]]      # the columns of the stone that lies a pixel lower
def road(edges, tall=360, top=60, COB=COB):
    """edges: how high the road is at each 16 pixels. Gives the picture with the road's zero level on line GROUND+top."""
    n = (len(edges)-1)*16; x = np.arange(n); e = np.array(edges); high = e[x//16]+(e[x//16+1]-e[x//16])*(x % 16)//16; y = np.arange(tall)[:, None]-top
    at = y+high[None, :]; a = np.where((at >= 0) & (at <= g+9), COB[np.clip(at, 0, g+9), x % 64], 0); a[at < g-6] = 0
    wall = BAND[(y-g-10) % 32, x % 64]; pic = np.where(at >= g+10, wall, np.where(at == g+9, INK, a)); k = 0
    while k < len(e)-1:                                                       # each slope, from where it starts to rise to where it is level again
        if e[k] == e[k+1]: k += 1; continue
        m = k
        while m < len(e)-1 and e[m] != e[m+1]: m += 1
        raked(pic, k*16, m*16, high, top); k = m
    return pic, high
BEDS = (9, 22, 31)                                                            # the lines between the courses of BAND
def raked(pic, x0, x1, high, top):
    """The stones along the top of a slope. Each lies level on a course of the wall, as masons build it, and only its top is cut to the slope. Where there is room for another course below, the next stone starts one higher, at a joint of that course."""
    beds = lambda y: [q for q in range(y, y+40) if (q-g-10) % 32 in BEDS]; face = lambda x: g-int(high[x])                      # the lines that a stone can lie on, and that of its top
    x0 -= next((n for n in (1, 2, 3) if COB[g+3, (x0-n) % 64] == INK), 0)     # from a joint of the level stones, if there is one close by
    cuts = [(x0, beds(face(x0)+9)[0])]
    for x in range(x0+1, x1-8):
        now = cuts[-1][1]; up = beds(face(x)+9)[0]
        if up < now and BAND[(up+3-g-10) % 32, x % 64] == INK and BAND[(up+5-g-10) % 32, x % 64] == INK: cuts.append((x, up))
    stones = []
    for (a, y), b in zip(cuts, [c[0] for c in cuts[1:]]+[x1]):                # long ones are split
        n = max(1, round((b-a)/23)); w = [a+round((b-a)*(i/n+(.03 if i % 2 else 0))) for i in range(n)]+[b]; stones += [(w[i], w[i+1], y) for i in range(n)]
    for i, (a, b, bed) in enumerate(stones):
        r = random.Random(a*3+bed); dull = i % 3 == 1; wear = [r.choice((-1, 0, 0, 1)) for _ in range(9)]; tall = bed-face(b-1)
        for x in range(a, b):
            f = face(x); side = x-a; far = b-1-x
            for y in range(f, bed+1):
                d = y-f; up = bed-y; edge = (2 if dull else 5)+wear[side//4 % 9]+(far < 4)
                c = ASH if d < edge else SLATE if up > (4 if dull else 3)-min(3, side//5) or tall < 12 else DARK   # its worn top, and its face, which darkens towards the lower left
                if side == 1 and d > 1 and c == ASH: c = SLATE                # the light comes from the right
                elif far == 0 and 1 < d < 10 and c == SLATE: c = ASH
                if up in (1, 2) and (up == 1 or (side < 3 or r.random() < .12)): c = DARK
                if up == 0 or side == 0: c = INK if d or side else DARK
                if side == 1 and up == 1 or far == 0 and up == 1: c = INK     # worn corners
                pic[y+top, x] = c
        if b-a > 14:                                                          # a chip and a chisel mark or two
            for _ in range(2):
                x = r.randrange(a+4, b-6); y = face(x)+r.randrange(3, 8); n = r.randrange(2, 5)
                for j in range(n): pic[y+top, x+j] = SLATE if pic[y+top, x+j] == ASH else DARK
    if x1 < pic.shape[1]:                                                     # the last joint, against the level stones, up to the very top
        for y in range(face(x1), stones[-1][2]+1): pic[y+top, x1] = INK if y > face(x1) else DARK

# ---- bits
def slab(pic, x0, x1, y0, y1, c): pic[max(0, y0):y1, x0:x1] = c
def pane(pic, X, y0, w, h, seed, fire=0, bars=2):
    """A window with a frame, a sill, wooden bars, and what burns behind it."""
    r = random.Random(seed); slab(pic, X, X+w, y0, y0+h, INK)
    if fire:
        n = noise(64, 8, 5, 8, seed)[0]; m = noise(64, 8, 2, 8, seed+1)[0]
        for i in range(w):
            t = fire*(.45+.75*n[i]+.35*(m[i]-.5))*h
            for j in range(int(t)): c = TAN if j < t*.42 and m[i] > .35 else EMBER; pic[y0+h-1-j, X+i] = c if j < t-1 or (i % 2) else INK
    for k in range(1, bars+1): q = X+w*k//(bars+1); pic[y0:y0+h, q] = WOOD; pic[y0:y0+h, q-1] = INK
    pic[y0+h//2, X:X+w] = WOOD; pic[y0+h//2+1, X:X+w] = INK
    K.timber(pic, (X-3, y0-2), (X+w+2, y0-2), 4, seed); K.timber(pic, (X-2, y0), (X-2, y0+h), 3, seed+1); K.timber(pic, (X+w+1, y0), (X+w+1, y0+h), 3, seed+2); K.timber(pic, (X-5, y0+h+1), (X+w+5, y0+h+1), 5, seed+3)
def shutter(pic, X, y0, w, h, seed):
    r = random.Random(seed)
    for i in range(w):
        p = i % 5
        for j in range(h): pic[y0+j, X+i] = INK if i in (0, w-1) or j in (0, h-1) or p == 0 else TAN if p == 4 and (j*3+i) % 11 > 2 else DARK if p == 1 and (j+i*5) % 19 < 8 else WOOD
    for y in (y0+3, y0+h-7): slab(pic, X, X+w, y, y+4, INK); slab(pic, X+1, X+w-1, y+1, y+3, SLATE); pic[y+1, X+2:X+w-1] = ASH
def brackets(pic, xs, y, seed):
    for k, X in enumerate(xs): K.timber(pic, (X, y+13), (X, y), 5, seed+k); K.timber(pic, (X-1, y+12), (X+7, y+2), 4, seed+20+k)

def verge(pic, cx, half, apex, foot, seed, thick=12, gone=None):
    """The front edge of a steep thatched roof: two bands that meet at the top, with their ragged lower edges over the wall."""
    n1, n2, n3 = noise(256, 256, 3, 14, seed), noise(256, 256, 9, 20, seed+1), noise(64, 8, 4, 8, seed+2)[0]; s = (foot-apex)/half
    for X in range(int(cx-half-6), int(cx+half+7)):
        if not 0 <= X < WID: continue
        d = abs(X+.5-cx); top = apex+d*s-2*math.sin(min(1, d/half)*math.pi)
        lit = X > cx; T = thick*math.hypot(1, s)
        for Y in range(int(top), int(top+T+4*n3[X % 64])):
            if not 0 <= Y < HGT or Y > foot+13 or gone and gone(X, Y): continue
            k = (Y-top)/T; along = int(d*1.2+Y*.8); a = n1[along % 256, int(k*22+(40 if lit else 0)) % 256]; b = n2[along % 256, int(k*20) % 256]
            v = (.60 if lit else .38)+.55*(a-.5)+.35*(b-.5)-.28*k; c = [INK, DARK, WOOD, WOOD, TAN][int(np.clip(v*5, 0, 4))]
            if Y < top+1.6: c = ASH if lit and (Y < top+.8 or (X+Y) % 2) else SLATE
            elif Y < top+3: c = TAN if lit else WOOD
            if abs(k-.55) < .07 and b > .3: c = INK
            if k > .9: c = INK
            pic[Y, X] = c
def tongues(list_, seed):
    """How hot it is at every pixel, 0 to 1. Each tongue: where it starts, which way it leans, how long and how wide it is. They curl, and narrow to a point."""
    hot = np.zeros((HGT, WID)); n = noise(WID, HGT, 7, 6, seed)-.5; m = noise(WID, HGT, 15, 13, seed+1)-.5
    for k, (x, y, dx, dy, w) in enumerate(list_):
        L = math.hypot(dx, dy); ux, uy = dx/L, dy/L
        for i in range(41):
            t = i/40; c = math.sin(t*math.pi*1.7+k*2.1)*w*.42*t; X = x+dx*t-uy*c; Y = y+dy*t+ux*c; r = w*(1-t)**.62*(.72+.55*math.sin(min(1, t*3.2+.35)*math.pi/2))
            if r > .8: hot = np.maximum(hot, (1-np.hypot(xx+.5-X+5*n+4*m, yy+.5-Y+4*m)/r)*(1-.42*t)+.05)
    return hot
def flames(pic, hot, only=None):
    """Red-orange at the edge, then orange, then yellow. The yellow is the colour of ash on the roofs, that the fire turns golden on its lines."""
    on = hot > .06 if only is None else (hot > .06) & only; dith = (xx+yy) % 2 == 0; c = np.where(hot > .44, ASH, np.where((hot > .33) & dith, ASH, EMBER)); pic[on] = c[on]
def burning(pic, mid, T, B, X1, half, s):
    """The right side of the roof is burning. The flames, the smoke and the black rafters follow Tim's picture, brought down to our size and colours."""
    q = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'traced.npz'))['fire'].astype(float); kx, ky = 655/(2*half+10), 635/176.      # the colours of the picture where each of our pixels falls in it
    X = 27+(xx+.5-(mid-half-5))*kx; Y = 735-(g-yy-.5)*ky; ok = (X > 404) & (X < 735) & (Y > 40) & (Y < 470)
    r_, g_, b_ = q[..., 0], q[..., 1], q[..., 2]
    fire = ok & (r_ > 185) & (r_ > b_+95) & ((g_ < 95) | (r_ > 225)); verge(pic, mid, half+4, T, B+6, 161, 11)
    line = T+np.abs(xx+.5-mid)*s; open_ = ok & (X > 432) & (X < 602) & (Y < 372) & (yy >= line-3) & (yy < B-1); pic[open_ & (yy < line+16)] = 0; pic[open_ & (yy > line+4)] = INK
    smoke = ok & ~fire & (r_ > g_+12) & (b_ > g_+14) & (r_ > 58) & (r_ < 130) & (X > 500) & (yy < line-2); smoke &= (yy-(g-194))/34. > .12+.80*sq+.25*(N(7, 5, 187)-.5)                       # it thins out before it gets to the top of what one can see
    pic[smoke] = np.where(r_+(sq-.5)*10 > 84, SLATE, DARK)[smoke]
    black = ok & (q.sum(2) < 120) & (X > 425) & (X < 640) & (Y > 185) & (yy > line-26) & ~fire & (b_ < 60) & ((yy >= line-3) | ((r_ > b_-4) & (Y < 270) & (X < 535))); pic[black] = INK
    wood = ok & ~fire & ~black & ~smoke & open_ & (r_ > 40); pic[wood] = np.where(r_ > 80, WOOD, DARK)[wood]
    hot = np.where((r_ > 225) & (g_ > 138), ASH, np.where((r_ > 225) & (g_ > 108) & ((xx+yy) % 2 == 0), ASH, EMBER)); on = fire & (yy < B+13); pic[on] = hot[on]
    lone = on & (sum(np.roll(on, d, a) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))) == 0); pic[lone & (yy > line)] = INK
def collapsed(pic, mid, T, A, B, X1, s):
    """The corner next to the fire has come down: the end of the roof is gone, the wall of the upper floor is broken open, and what fell lies at the foot of the house."""
    n = N(6, 5, 191)-.5; n2 = N(13, 11, 192)-.5; e = X1-13+(yy-(B+2))*.62+9*n+9*n2; over = yy < T+np.abs(xx+.5-mid)*s-3; air = (xx > e) & ~over & (yy > T) & (yy < A-9)          # open air
    e2 = X1-34+(yy-(B+4))*.34+10*n+8*n2; room = (xx > e2) & ~air & (yy > B-2) & (yy < A-9) & (xx < X1+2); fell = ~over & (xx > mid+50) & (yy > B-34) & (yy <= B-2) & (xx > mid+54+(yy-(B-30))*.30+8*n)
    hot = pic.copy(); fiery = (pic == EMBER) | (pic == ASH) & (xx < mid+66); pic[fell & ~(fiery & (yy < B-14))] = 0; pic[air] = 0; pic[room] = INK; q = room & (N(5, 5, 193) > .60); pic[q] = DARK
    rim = room & ~np.roll(room, 1, 1); pic[rim] = ASH; rim = np.roll(rim, 1, 1) & room; pic[rim] = SLATE; edge = air & np.roll(room, 1, 1); pic[edge] = 0
    t = tongues([(X1-22, A-8, 4, -30, 8), (X1-10, A-8, 3, -20, 6), (X1-30, A-8, -2, -20, 6)], 195); flames(pic, t, (yy < A-9) & (room | air)); low = (yy > B+6) & (yy < A-9) & (t > .06) & (pic == ASH); pic[low] = TAN
    for a, b, k in (((X1-5, A-9), (X1-6, B+17), 6), ((X1-24, A-9), (X1-25, B-7), 6), ((mid+50, B-30), (X1-12, B+10), 6), ((X1-30, B+4), (X1+1, B+15), 5), ((mid+44, B-14), (X1-24, B-9), 5)):              # studs and rafters that still stand, or hang
        c = blank(); K.timber(c, a, b, k, int(a[0]), 1.0); pic[c > 0] = c[c > 0]
        g2 = (c > 0) & ~np.roll(c > 0, 1, 1) & (N(4, 7, 197) > .60); pic[g2] = EMBER
    for k, X in enumerate((X1-17, X1-9)): pic[A-1:A+3, X:X+7] = pic[A-1:A+3, X:X+7]
    # what fell: thatch, plaster and two rafters, against the foot of the wall
    x0 = X1-28; pile = 17*np.clip(1-((xx-(x0+22))/29.)**2, 0, 1)**.7+5*n; m = (g-yy <= pile) & (yy < g); v = .42+.010*(xx-x0-20)+.8*(noise(WID, HGT, 5, 2, 198)-.5)-.02*(g-yy-10); c = tone(v, [INK, DARK, DARK, WOOD, WOOD, TAN], .6); pic[m] = c[m]; top = m & ~np.roll(m, 1, 0); pic[top] = np.where(sq > .45, TAN, WOOD)[top]; ember = m & (N(4, 3, 199) > .74) & (sq > .3); pic[ember] = EMBER
    for a, b, k in (((x0-2, g-3), (x0+37, g-33), 6), ((x0+20, g-5), (x0+55, g-15), 5), ((x0+8, g-2), (x0+34, g-8), 5)): c = blank(); K.timber(c, a, b, k, int(a[0])+3, .8); c[g:] = 0; pic[c > 0] = c[c > 0]
BEAM = []
def town_house(pic, x=0, fire=True):
    """The tallest house in the street, gable to the front: a stone hall with an arched door, a timbered floor that stands out over it, and a loft with a hoist. 176 wide, 174 high."""
    x0, x1 = x+10, x+166; cx = (x0+x1)//2; r = random.Random(5); A, B, T = g-62, g-112, g-176
    wall = K.wall(x1-x0, 64, 71, (11, 10, 12, 9), (13, 25), lambda X, Y: 1.55+.9*X/(x1-x0)); K.lay(pic, wall, x0, A-1)
    for k in range(6):                                                        # dressed corners
        h = 11; w = 17 if k % 2 else 12; K.lay(pic, K.Stone(w, h, 3, 720+k, .5).a, x1-w, g-h*(k+1)); K.lay(pic, K.Stone(w, h, 2, 740+k, .5).a, x0, g-h*(k+1))
    dx = x+112; K.ring(pic, dx, g-37, 18, 27, 11, 77, lambda t: 2.1+.9*math.cos(t))
    for k in range(3): K.lay(pic, K.Stone(10, 13, 2, 760+k, .5).a, dx-28, g-37+k*13-1); K.lay(pic, K.Stone(10, 13, 3, 770+k, .5).a, dx+18, g-37+k*13-1)
    q = (np.abs(xx+.5-dx) < 18) & (yy < g) & ((yy >= g-37) | (np.hypot(xx+.5-dx, yy+.5-(g-37)) < 18)); pic[q] = INK
    far = noise(WID, HGT, 9, 7, 78); pic[q & (yy > g-30) & (far > .62) & (xx > dx-6)] = DARK
    K.rows(pic, dx-13, g-9, '............e.............\n.....e.....ee....e........\n....ee..e..ete..ee...e....\n..e.ete.ee.ette.ete.ee....\n.eeetteeteettteetteeete...\n.etetttettetttttetttetee..\n#dd##wwd#dwwd##wwd#dd#d#..\n#ddwwd##ddw##dwwd##dd###..\n##dd##ddd#ddd##dd##ddd##..', K.KEY)
    shutter(pic, dx-46, g-51, 17, 50, 79)                                      # the door, thrown back against the wall
    pane(pic, x0+22, g-48, 24, 22, 81, .55, 3); K.timber(pic, (x0+14, g-22), (x0+54, g-22), 5, 84); K.timber(pic, (x0+18, g-19), (x0+21, g-9), 3, 85); K.timber(pic, (x0+50, g-19), (x0+47, g-9), 3, 86)
    # the floor above, that stands 7 further out
    X0, X1 = x0-7, x1+7; m = (xx >= X0+2) & (xx < X1-2) & (yy >= B) & (yy < A-6); plaster(pic, m, X0, X1, B, 83)
    slab(pic, x0, x1, A-1, A+4, INK)                                          # its shadow on the stones
    for k in range(13): X = X0+4+k*13; slab(pic, X, X+8, A-2, A+4, INK); slab(pic, X+1, X+7, A-1, A+3, WOOD); pic[A-1, X+1:X+7] = TAN; pic[A:A+3, X+6] = TAN; pic[A+1, X+2:X+4] = DARK
    brackets(pic, (x0+3, x0+70, x1-10), A+3, 90)
    posts = [X0+4, X0+34, X0+68, X0+102, X0+136, X1-5]
    for a, b, up in ((0, 1, 1), (2, 3, 0), (4, 5, 1)):
        p, q_ = posts[a]+3, posts[b]-3
        if up: K.timber(pic, (p, A-9), (q_, B+5), 5, 100+a)
        else: K.timber(pic, (p, A-9), (q_, B+5), 4, 100+a); K.timber(pic, (p, B+5), (q_, A-9), 4, 103+a)
    pane(pic, posts[1]+6, B+13, 21, 24, 111, .5, 2); pane(pic, posts[3]+6, B+13, 21, 24, 113, 1.0, 2)
    for k, X in enumerate(posts): K.timber(pic, (X, B), (X, A-7), 7, 120+k, .35 if k == 4 else 0)
    K.timber(pic, (X0, A-6), (X1, A-6), 8, 130); BEAM[:] = [int(X0), int(X1), A-10]; m = (yy >= A-10) & (yy < A-8) & (xx > X0) & (xx < X1-1) & (pic != INK); q = N(14, 2, 132); pic[m] = np.where((yy == A-10) | (q > .62), ASH, TAN)[m]      # she can walk along it, so it is lit from end to end
    K.timber(pic, (X0, B+1), (X1, B+1), 7, 131)
    # soot over the window that burns
    soot = (np.abs(xx-(posts[3]+16)-3*(N(9, 7, 133)-.5)) < 13-(B+12-yy)*.18) & (yy < B+10) & (yy > T+20) & (N(6, 5, 134) > .28)
    # the gable
    half = (X1-X0)/2+5; mid = (X0+X1)/2; s = (B+4-T)/half; m = (yy >= T+np.abs(xx+.5-mid)*s+8) & (yy < B-2); b = blank(); plaster(b, m, X0, X1, T+10, 137); pic[m] = b[m]; pic[m & soot] = np.where(sq > .35, INK, DARK)[m & soot]
    hatch = (int(mid)-11, B-34)
    for a, b, t in (((mid, T+12), (mid, B-3), 6), ((X0+34, B-3), (X0+34, B-31), 5), ((X1-34, B-3), (X1-34, B-31), 5), ((X0+36, B-3), (mid-14, B-34), 4), ((X1-36, B-3), (mid+14, B-34), 4), ((mid-38, B-37), (mid+38, B-37), 6)): K.timber(pic, a, b, t, int(t+a[0]))
    pane(pic, hatch[0], hatch[1]+4, 22, 25, 141, 0, 0); shutter(pic, hatch[0]+24, hatch[1]+4, 11, 26, 143)
    if fire: burning(pic, mid, T, B, X1, half, s); collapsed(pic, mid, T, A, B, X1, s)
    else: verge(pic, mid, half+4, T, B+6, 161, 11)
    # the hoist: a beam that sticks out over the hatch, a wheel and a rope
    K.timber(pic, (mid-4, hatch[1]-6), (mid-24, hatch[1]-6), 6, 181); K.rows(pic, int(mid)-25, hatch[1]-3, '.###.\n#wtw#\n#t#t#\n#wtw#\n.###.', K.KEY); K.rope(pic, [(mid-23, hatch[1]+2), (mid-23, B+38)], 1); K.rows(pic, int(mid)-26, B+38, '..#..\n.#s#.\n..#s#\n#..s#\n#ss#.\n.##..', K.KEY)
    # a chimney at the back, on the left
    top = blank(); C0 = int(mid)-52; K.lay(top, K.wall(20, 60, 191, (8, 7, 9), (7, 12), lambda X, Y: 1.4+1.2*X/20), C0, T+2); slab(top, C0-2, C0+22, T-1, T+4, INK); K.lay(top, K.Stone(24, 6, 2, 192, .5).a, C0-2, T-2); far = (top == ASH) & ((xx < C0+11) | (xx < C0+17) & ((xx+yy) % 2 == 0)); top[far] = SLATE
    pic[(pic == 0) & (top > 0) & (yy < B)] = top[(pic == 0) & (top > 0) & (yy < B)]
def stack(pic, X, w, top, seed):
    """A chimney of rough stones against the front of a house, broad at its foot."""
    a = blank(); h = g-top; q = K.wall(w, h, seed, (10, 12, 9, 11), (9, 17), lambda x, y: 1.5+1.1*x/w); K.lay(a, q, X, top)
    n = 46; foot = K.wall(w+16, n, seed+1, (12, 11, 13, 10), (11, 20), lambda x, y: 1.5+1.1*x/w); slab(a, X-9, X+w+9, g-n, g, INK); K.lay(a, foot, X-8, g-n)
    for k in range(8): slab(a, X-8, X-8+(8-k), g-n+k, g-n+k+1, 0); slab(a, X+w+k, X+w+9, g-n+k, g-n+k+1, 0); a[g-n+k, X+w+k-1] = ASH; a[g-n+k, X-k] = SLATE
    slab(a, X-4, X+w+4, top-7, top+2, INK); K.lay(a, K.Stone(w+7, 8, 2, seed+2, .6).a, X-4, top-7); slab(a, X+4, X+w-4, top-9, top-7, INK)
    far = (a == ASH) & (yy < g-n) & ((xx < X+w*.55) | (xx < X+w-3) & ((xx+yy) % 2 == 0)); a[far] = SLATE
    edge = (a > 0) & (np.roll(a, 1, 1) == 0); a[edge] = INK; sh = np.roll(a > 0, -4, 1) & (a == 0) & (pic > 0) & (yy > top+2); pic[sh & (sq > .3)] = INK; pic[a > 0] = a[a > 0]
def framed(pic, x0, x1, eave, posts, braces, seed):
    """Heavy timbers over the front of a house: posts, braces and a sill."""
    y = g-eave
    for a, b in braces: K.timber(pic, (a, g-12), (b, y+9), 5, seed+a)
    for k, X in enumerate(posts): K.timber(pic, (X, y+4), (X, g-9), 7, seed+k)
    K.timber(pic, (x0+9, y+7), (x1-9, y+7), 7, seed+30)
def dormer(pic, X, y, w, h, seed, fire):
    """A window that stands out of the roof under a small gable of its own."""
    slab(pic, X-3, X+w+3, y, y+h+4, INK); pane(pic, X, y+2, w, h, seed, fire, 2)
    for X2 in range(X-11, X+w+11):
        d = abs(X2+.5-X-w/2); t = int(y-15+d*.95); n = 7+((X2*5+seed) % 3)
        pic[t-1, X2] = INK
        for Y in range(t, t+n): pic[Y, X2] = (ASH if X2 > X+w/2 else SLATE) if Y == t else (TAN if (X2*7+Y) % 5 else WOOD) if Y < t+3 and X2 > X+w/2 else WOOD if Y < t+n-2 and (X2*3+Y) % 4 else DARK if Y < t+n-1 else INK
        for Y in range(t+n, y): pic[Y, X2] = DARK if (X2//3+Y//4) % 3 else INK
def great_house(pic):
    house(pic, 6, 246, 68, 140, 11, hole=(58, 36)); framed(pic, 6, 246, 68, (18, 58, 98, 176, 234), ((22, 52), (94, 64), (180, 200)), 300)
    m = (np.abs(xx+.5-120) < 14) & (yy >= g-54) & (yy < g); dark_inside(pic, m, 122, g+1, 20, 30); K.timber(pic, (104, g-56), (104, g), 6, 311); K.timber(pic, (137, g-56), (137, g), 6, 312); K.timber(pic, (97, g-57), (144, g-57), 8, 313); shutter(pic, 80, g-52, 21, 51, 314)
    pane(pic, 202, g-46, 23, 21, 315, .6, 2); dormer(pic, 186, g-104, 20, 20, 317, .8); stack(pic, 147, 22, g-168, 320)
def long_house(pic):
    house(pic, 6, 214, 64, 124, 37); framed(pic, 6, 214, 64, (18, 66, 118, 202), ((22, 60), (198, 178)), 330)
    m = (np.abs(xx+.5-150) < 13) & (yy >= g-53) & (yy < g); dark_inside(pic, m, 152, g+1, 20, 31); K.timber(pic, (135, g-55), (135, g), 6, 331); K.timber(pic, (166, g-55), (166, g), 6, 332); K.timber(pic, (128, g-56), (173, g-56), 8, 333); shutter(pic, 171, g-51, 19, 50, 334)
    pane(pic, 79, g-45, 27, 21, 335, .75, 3); dormer(pic, 60, g-98, 19, 18, 337, .5)
def low_house(pic): house(pic, 8, 136, 58, 100, 42, door=(74, 26, 50))
def big_lamp(pic): lamp(pic, 24, GLASS-16, 15)

# ---- the oak
GOLD = ((INK, INK), (DARK, INK), (WOOD, DARK), (WOOD, WOOD), (TAN, WOOD), (TAN, TAN))
def gold(clumps, seed, tones=GOLD):
    keep, kl = W.TONES, W.leaf
    def leaf(a, x, y, t):
        for dx, dy in W.LEAVES[int(x*3+y*5) % 5]:
            X, Y = int(x+dx), int(y+dy)
            if 0 <= Y < a.shape[0] and 0 <= X < a.shape[1]: a[Y, X] = tones[t][(X+Y) % 2]
    W.leaf = leaf; a = W.crown(clumps, seed); W.leaf = kl; return a
def bark(parts, seed=4, black=None, grain=5):
    """Trunk, roots and limbs as one skin. At every point the bark has one direction, mixed from the parts that meet there, and its ridges are drawn along that. So they part round a limb and run on into it, with no seam."""
    F = []; X, Y = xx+.5, yy+.5
    for pts, _, _, lift in parts:
        c = W.curve(pts); d = np.gradient(c[:, :2], axis=0); e = np.pad(d, ((9, 9), (0, 0)), 'edge'); d = np.stack([np.convolve(e[:, k], np.ones(19)/19, 'valid') for k in (0, 1)], 1); d /= np.hypot(d[:, 0], d[:, 1])[:, None]+1e-9
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))]); best = np.full(xx.shape, 1e9); k = np.zeros(xx.shape, int)
        for i in range(0, len(c), 2): q = np.hypot(X-c[i, 0], Y-c[i, 1])-c[i, 2]; m = q < best; best[m] = q[m]; k[m] = i
        R = np.maximum(.6, c[k, 2]); nx, ny = (X-c[k, 0])/R, (Y-c[k, 1])/R; l = np.maximum(1, np.hypot(nx, ny)); F.append((best, nx/l, ny/l, d[k, 0], d[k, 1], R, s[k], lift))
    D = np.array([f[0] for f in F]); inside = -2.4*np.log(np.exp(np.clip(-D/2.4, -40, 40)).sum(0)) < 0
    up = np.array([f[0]-f[7]*np.clip(f[6]/26, 0, 1) for f in F]); young = np.min([np.where(f[0] < 6, f[6], 99) for f in F[1:]], axis=0); T = 2.0+6.0*np.clip(1-young/40, 0, 1)
    w = np.exp(np.clip(-up/T, -40, 40)); w /= w.sum(0)+1e-12; mix = lambda n: sum(q*f[n] for q, f in zip(w, F)); nx, ny, R = mix(1), mix(2), mix(5)
    cc = sum(q*(f[3]**2-f[4]**2) for q, f in zip(w, F)); ss = sum(q*2*f[3]*f[4] for q, f in zip(w, F)); an = .5*np.arctan2(ss, cc); wav = 1.1*(N(9, 14, 211)-.5)*np.clip((R-3)/8, 0, 1); an = an+wav; dx, dy = np.cos(an), np.sin(an)
    rs = np.random.RandomState(seed)
    def soft(a, n):
        for _ in range(n): a = (a*2+np.roll(a, 1, 0)+np.roll(a, -1, 0)+np.roll(a, 1, 1)+np.roll(a, -1, 1))/6
        return a
    def along(a, n):                                                          # drags the noise along the direction of the bark, both ways
        out = a.copy(); tot = 1.
        for sign in (1, -1):
            px, py = X-.5, Y-.5; lx, ly = dx*sign, dy*sign
            for q in range(n):
                px, py = px+lx, py+ly; ix, iy = np.clip(np.round(px).astype(int), 0, WID-1), np.clip(np.round(py).astype(int), 0, HGT-1); nx_, ny_ = dx[iy, ix], dy[iy, ix]; f = np.where(nx_*lx+ny_*ly < 0, -1, 1); lx, ly = nx_*f, ny_*f; k = 1-q/n; out += a[iy, ix]*k; tot += k
        return out/tot
    def even(a): z = a[inside]; o = np.zeros(a.shape); o[inside] = z.argsort().argsort()/len(z); return o
    deep, fine = even(along(soft(rs.rand(HGT, WID), grain), 22)), even(along(rs.rand(HGT, WID), 9)); big = np.clip((R-2.2)/3.5, 0, 1) if grain > 4 else np.clip((R-1)/2, 0, 1)*1.35
    edge = (deep-np.roll(deep, (1, -1), (0, 1)))                              # a ridge is lit on its right and upper side
    v = .43+.36*nx-.15*ny+big*(.30*(deep-.5)+.75*np.clip(edge, -.3, .3)+.12*(fine-.5))-.10*np.clip((60-yy)/60, 0, 1)
    for n, f in enumerate(F):
        if f[7] >= 4: sh = np.roll(f[0], (6, -4), (0, 1)) < 0; v[sh & (w.argmax(0) != n) & (np.roll(f[6], (6, -4), (0, 1)) > 34)] -= .15      # a limb's shadow on the trunk
    v = np.where((deep < .17*big+.02) & (big > .2), np.minimum(v, .12), v); burnt = np.clip((xx-178)/46.+.9*(deep-.5)+.5*(N(20, 26, 201)-.5), 0, 1)*(yy < g-70)
    if black: burnt = np.maximum(burnt, np.clip((black-yy)/30.+.9*(deep-.5)+.6*(N(20, 26, 202)-.5), 0, 1)*np.clip((xx-98)/14, 0, 1))                       # from here up it is burnt as well
    t = v+(.55*sq+.45*np.tile(BAYER, (HGT//4, WID//4))-.5)*.20-.20*burnt
    a = np.array([INK, DARK, WOOD, TAN, ASH])[np.digitize(t, [.21, .40, .70, .83])]; a[(a == ASH) & (yy > g-88)] = TAN; char = (burnt > sq) & inside; a[char] = np.array([0, INK, SLATE, ASH, ASH, INK, DARK, INK])[a][char]
    return np.where(inside & (yy < g+4), a, 0), char & (burnt > .5)
def oak(pic):
    """An oak older than the village. The left half of its crown still has its leaves, and is about 205 high. The middle and the right have burnt, down to charred limbs that are shorter."""
    T = W.gnarl([(122, g+4, 30), (120, g-22, 24), (116, g-48, 21), (120, g-76, 20), (130, g-104, 17), (134, g-134, 12.5), (127, g-156, 8.5), (136, g-172, 5), (132, g-187, 2)], 3, .40, 30)
    P = [(T, 3, 0, 0), ([(120, g-26, 17), (102, g-12, 13), (82, g-4, 8), (56, g+2, 3)], 11, 0, 0), ([(124, g-26, 17), (144, g-12, 12), (166, g-4, 7), (192, g+2, 3)], 12, 0, 0), ([(118, g-24, 13), (112, g-8, 11), (100, g+5, 6)], 13, 0, 4), ([(126, g-22, 12), (134, g-7, 9), (142, g+5, 5)], 14, 0, 4),
         W.sprout(T, g-74, -.9, [(94, g-98, 13), (72, g-110, 10.5), (52, g-132, 8), (30, g-142, 5.5), (12, g-164, 3)], 5, .8, 5), W.sprout(T, g-96, .9, [(156, g-122, 11), (178, g-128, 9), (198, g-148, 7), (222, g-152, 4.5), (240, g-172, 2.5)], 6, .8, 6),
         W.sprout(T, g-124, -.8, [(110, g-150, 8), (92, g-168, 6.2), (82, g-192, 3.4)], 8, .8, 4)]
    P += [([(66, g-112, 5), (54, g-104, 4), (38, g-108, 2.8), (24, g-100, 1.4)], 21, 0, 2), ([(188, g-138, 5), (196, g-122, 3.8), (214, g-118, 2.6), (228, g-106, 1.2)], 22, 0, 2), ([(52, g-130, 4.6), (58, g-150, 3.4), (50, g-172, 2)], 23, 0, 1), ([(204, g-148, 4.4), (200, g-168, 3), (209, g-182, 1.6)], 24, 0, 1), ([(103, g-158, 4), (113, g-170, 2.6), (110, g-184, 1.2)], 25, 0, 1), ([(131, g-156, 5.4), (146, g-168, 3.6), (150, g-180, 2.4), (160, g-190, 1.1)], 26, 0, 1)]
    P = [(W.gnarl(p, k, .8) if k > 20 else p, k, a, b) for p, k, a, b in P]
    behind = gold([(56, g-186, 32, 15), (28, g-166, 19, 12), (86, g-172, 18, 11), (38, g-146, 17, 8)], 5, ((INK, INK), (INK, INK), (DARK, INK), (DARK, DARK), (WOOD, DARK), (WOOD, DARK))); pic[behind > 0] = behind[behind > 0]
    a, char = bark(P, 4, g-140)
    pic[a > 0] = a[a > 0]; W.hollow(pic, 118, g-58, 6.5, 13)
    rim = char & ~np.roll(char, 2, 1) & (a > 0) & (N(5, 5, 203) > .66) & (N(3, 3, 204) > .45) & (yy < g-70); pic[rim] = EMBER
    K.rows(pic, 114, g-52, '...e...\n.e.ee..\n.eete.e\neettee.', K.KEY)
    front = gold([(33, g-181, 21, 11), (66, g-194, 25, 10), (20, g-157, 11, 8), (84, g-179, 17, 8), (50, g-157, 17, 7), (21, g-106, 11, 5), (36, g-111, 8, 4)], 9); pic[front > 0] = front[front > 0]
    rng = random.Random(4)                                                    # bare on the side that burnt
    for X, Y, an, L in ((200, g-150, .9, 34), (222, g-152, .5, 30), (178, g-130, 1.4, 30), (214, g-118, -.2, 24), (209, g-181, .9, 12), (136, g-172, .9, 20), (132, g-184, 1.9, 13), (150, g-176, .1, 18), (159, g-184, .5, 16), (110, g-181, 1.3, 13)):
        b = blank(); W.twig(b, X, Y, an, L*.9, 2.4, rng, 0); b = np.array([0, INK, SLATE, ASH, ASH, INK, DARK, INK])[b]; pic[(b > 0) & (pic == 0)] = b[(b > 0) & (pic == 0)]
def small_tree(pic):
    """A young tree that grows beside a low house, and leans over its roof. It is 155 high, with its trunk at 72. The trunk is thin and nearly straight, with a narrow foot, and parts into slim limbs under a full crown."""
    T = W.gnarl([(75, g+4, 8.4), (74, g-10, 6.8), (71, g-34, 6.2), (73, g-58, 5.8), (76, g-78, 5), (75, g-98, 3.8), (72, g-118, 2.6), (74, g-134, 1.4)], 5, .25, 14)
    L = W.sprout(T, g-58, -.8, [(60, g-80, 4.2), (46, g-92, 3.3), (37, g-106, 2.3), (24, g-114, 1.3)], 7, .5, 3); Q = W.sprout(T, g-68, .8, [(90, g-90, 4), (103, g-98, 3.2), (112, g-110, 2.3), (126, g-116, 1.3)], 9, .5, 3)
    P = [(T, 3, 0, 0), ([(73, g-7, 5), (65, g-1, 3), (57, g+3, 1.5)], 11, 0, 0), ([(76, g-7, 5), (85, g-1, 3), (94, g+3, 1.5)], 12, 0, 0), L, Q,
         ([(50, g-88, 2.7), (48, g-103, 2), (54, g-117, 1.2)], 21, 0, 1), ([(98, g-95, 2.6), (98, g-112, 1.9), (93, g-126, 1.1)], 22, 0, 1)]
    P = [(W.gnarl(p, k, .5) if k > 20 else p, k, a, b) for p, k, a, b in P]
    behind = gold([(66, g-126, 30, 15), (28, g-110, 19, 11), (118, g-112, 20, 11), (94, g-122, 18, 11), (48, g-108, 16, 8)], 45, ((INK, INK), (INK, INK), (DARK, INK), (DARK, DARK), (WOOD, DARK), (WOOD, DARK))); pic[behind > 0] = behind[behind > 0]
    a, _ = bark(P, 14, None, 2); m = a > 0
    side = m & (yy > g-80) & (a == DARK) & (np.roll(a, 1, 1) == INK) & (N(3, 6, 222) > .42); a[side] = WOOD                      # the ridges on the dark side catch a little light too
    pic[m] = a[m]
    for clumps, seed in (([(24, g-117, 17, 9), (40, g-109, 11, 6)], 61), ([(125, g-119, 17, 9), (109, g-112, 11, 6)], 62), ([(48, g-128, 17, 9)], 63), ([(99, g-133, 17, 9)], 64), ([(74, g-143, 23, 10), (62, g-134, 12, 6), (84, g-131, 11, 5)], 65)):
        a = gold(clumps, seed); edge = (a == 0) & np.roll(a > 0, 1, 0) & (pic > 0) & (sq > .35); pic[edge] = INK; pic[a > 0] = a[a > 0]                            # each head throws a thin shadow on what is behind it
    # one branch leaves the front of the trunk lower down and comes towards us, so it passes over the others, and its leaves hang before the split on the right
    F = [(W.gnarl([(74, g-34, 2.6), (75, g-43, 3.8), (79, g-52, 4.1), (85, g-61, 3.6), (90, g-71, 2.6), (90, g-82, 1.3)], 31, .2), 31, 0, 0), ([(87, g-63, 2.4), (95, g-69, 1.8), (101, g-76, 1.1)], 32, 0, 0)]
    b, _ = bark(F, 17, None, 2); m = b > 0; around = ~m & (np.roll(m, 1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1) | np.roll(m, (1, 1), (0, 1)) | np.roll(m, (2, 1), (0, 1))) & (pic > 0) & (yy < g-50); pic[around] = INK; pic[m] = b[m]
    a = gold([(83, g-78, 9, 5), (103, g-79, 10, 6), (93, g-85, 12, 7), (93, g-75, 9, 4)], 67); shade = (a == 0) & (np.roll(a > 0, 2, 0) | np.roll(a > 0, (3, -1), (0, 1))) & (pic > 0); pic[shade] = INK; pic[a > 0] = a[a > 0]
