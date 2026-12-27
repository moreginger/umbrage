"""The sky over the village: smoke, the tower, and the valley and houses at the back.
Above line SPLIT of the screen the back layer is one bitplane of smoke, shown by both of its planes, so it is colour 3 or clear. The game draws the smoke itself: see sky.h.
Below it are the houses, two bitplanes, and three from line SKY_END + 1 of the screen. The copper changes from one to the other over lines SPLIT-2 to SPLIT+4, where the smoke has faded into the sky and the houses' picture is still empty."""
import math, random
import numpy as np
import forest as W
from forest import noise, BAYER
SPLIT, FIRST = 136, 143                                     # FIRST: the first row of the houses that has anything in it
SKY = W.slide((0, '001'), (36, '012'), (70, '023'), (100, '235'), (124, '446'), (140, '745'), (152, 'b54'), (162, 'd74'), (247, 'd74'))
SMOKE = [W.hx(c) for c in ('124', '235', '447', '657')]
SMOKE = np.array([[int(np.interp(q, (14, 60, 100, 127), [c[k] for c in SMOKE])+(.25, .75)[q >> 1 & 1]) for k in range(3)] for q in range(SPLIT)])
# The valley and the village, from the foot of the hill to the tower. It is as long as the stage, so nothing in it comes twice. There is a history in it: this village cast bells.
# Down to row DEEP it has three colours: haze, walls and roofs. Below, a third bitplane is switched on, and there are seven. The walls and roofs go on in colours 5 and 7 there, which look the same.
WIDE, DEEP, ROWS, DARK = 1280, 173, 112, 149                                   # DARK: above this row the roofs' colour may still be the smoke's, so it isn't used
HAZE, WALL, ROOF, MIST, WALL_, SHADE, ROOF_ = range(1, 8)
def panorama():
    a = np.zeros((248, WIDE), int); y, x = np.mgrid[:248, :WIDE]; r = random.Random(77); step = lambda v, n: np.repeat(v[::n], n)[:WIDE]
    wave = lambda sx, seed: noise(WIDE, 8, sx, 8, seed)[0]
    far = np.interp(np.arange(WIDE), (0, 300, 620, 900, 1100, 1279), (160, 158, 153, 156, 152, 150))+step(7*(wave(90, 1)-.5)+3*(wave(20, 2)-.5), 4); a[y >= far[None, :]] = HAZE
    def wall(X0, X1, Y0, Y1, c=None):                                         # c: None for a wall
        X0, X1, Y0, Y1 = int(X0), int(X1), int(Y0), int(Y1); q = a[Y0:Y1, max(0, X0):X1]; q[:] = c or WALL
    def gable(X, w, eave, peak, base, steps=0, c=WALL, over=2):
        """The end of a house: a pointed or a stepped gable. X: its middle."""
        for i in range(-w//2, w-w//2):
            t = abs(i+.5)/(w/2); top = eave-(eave-peak)*(1-t); top = eave-(eave-peak)*(math.floor((1-t)*steps+.999)/steps) if steps else top; a[int(top):base, X+i] = c
        if not steps and c == WALL:
            for i in range(-w//2-over, w-w//2+over): t = abs(i+.5)/(w/2); top = int(eave-(eave-peak)*(1-t)); a[top-2:top+1, X+i] = ROOF
    def roof(X0, X1, ridge, eave, slant=6, c=ROOF):
        for Y in range(int(ridge), int(eave)): k = int(slant*(Y-ridge)/max(1, eave-ridge)); a[Y, X0+slant-k:X1-slant+k] = c
    def hole(X, Y, w, h, c=HAZE, round_=False):
        for i in range(w): d = 1 if round_ and i in (0, w-1) else 0; a[Y+d:Y+h, X+i] = c
    def line(X0, Y0, X1, Y1, t=2, c=ROOF):
        n = int(max(abs(X1-X0), abs(Y1-Y0)))+1
        for k in range(n): X, Y = X0+(X1-X0)*k/max(1, n-1), Y0+(Y1-Y0)*k/max(1, n-1); a[int(Y):int(Y)+(t if abs(X1-X0) > abs(Y1-Y0) else 1), int(X):int(X)+(t if abs(X1-X0) <= abs(Y1-Y0) else 1)] = c
    def chimney(X, top, foot, w=5): wall(X, X+w, top, foot, ROOF); a[int(top):int(top)+2, X-1:X+w+1] = ROOF
    # ---- far away: only outlines, in the haze
    for X, w, h, kind in ((66, 26, 9, 0), (104, 18, 7, 0), (150, 34, 8, 1), (196, 20, 11, 0), (322, 22, 9, 0), (352, 40, 7, 1), (424, 18, 10, 0), (520, 30, 8, 1), (556, 20, 10, 0), (668, 22, 8, 0), (700, 14, 6, 0), (786, 28, 7, 1), (838, 18, 8, 0), (930, 16, 6, 0), (960, 24, 5, 1), (1010, 14, 5, 0), (1044, 18, 6, 0), (1120, 14, 4, 0), (1150, 26, 4, 1), (1200, 12, 5, 0), (1240, 16, 4, 0)):
        Y = int(far[min(WIDE-1, X)])+3
        if kind: roof(X-w//2, X+w//2, Y-h, Y+2, 5, HAZE)
        else: gable(X, w, Y, Y-h-3, Y+4, 0, HAZE)
        if X % 3: a[max(143, Y-h-5):Y, X+w//4:X+w//4+3] = HAZE
    X = 257; Y = int(far[X]); wall(X-4, X+5, 152, Y+4, HAZE)                    # a steeple, just where the frame of the hoist stands
    for k in range(9): a[143+k, X-k//3:X+k//3+1] = HAZE
    # ---- the village, from the kilns at the foot of the hill to the last roofs below the tower
    for X, w, top, base in ((36, 40, 146, 214), (80, 30, 160, 214)):            # two kilns, shaped like bottles
        for Y in range(top, base): z = (Y-top)/(base-top); k = int(w/2*np.interp(z, (0, .22, .5, .8, 1), (.24, .30, .70, .98, 1))); a[Y, X-k:X+k] = WALL; a[Y, X-k:X-int(k*.25)-(Y//3*5 % 4)] = ROOF
        a[top:top+3, X-w//8-2:X+w//8+2] = ROOF; hole(X-5, 196, 11, 18, ROOF, True)
    gable(126, 40, 186, 168, 214, 4); hole(114, 192, 6, 9); hole(130, 192, 6, 9)                                  # stepped gables, and on the bigger one the soot of a stair that burnt away
    gable(178, 58, 184, 147, 214, 6)
    for k in range(9): wall(153+k*5, 162+k*5, 204-k*5, 214-k*5, ROOF)
    hole(188, 184, 7, 13, HAZE, True); hole(176, 199, 7, 13, HAZE, True); chimney(196, 145, 176)
    line(222, 214, 242, 146, 5); line(296, 214, 276, 146, 5); wall(234, 284, 143, 148, ROOF); line(244, 160, 256, 148, 3); line(274, 160, 262, 148, 3); wall(231, 288, 184, 187, ROOF)          # the frame where a bell was hung to hear how it rang
    for X in (249, 266): wall(X, X+1, 148, 154, ROOF)
    roof(312, 420, 160, 176, 9); chimney(396, 148, 166)                                                                   # the loft where the clay dried: a long roof on thin posts, with the shapes of bells hung up under it
    for X in range(318, 418, 16): wall(X, X+2, 176, 214, ROOF)
    for X in range(325, 410, 16):
        if X != 357:
            for k in range(11): w = int(np.interp(k, (0, 2, 7, 10), (2, 3, 3.6, 6))); a[179+k, X+1-w:X+2+w] = WALL
    # the hall where they poured the bronze. Its roof has fallen in along the ridge
    wall(446, 566, 178, 212); gable(452, 38, 176, 156, 212, 5); roof(462, 566, 162, 178, 4)
    for k, X in enumerate(range(474, 560, 13)): w = (6, 8, 5, 9, 6, 7, 8)[k]; [a.__setitem__((slice(163+j, 164+j), slice(X-j//2, X-j//2+w)), HAZE) for j in range(12)]
    for X in range(476, 560, 15): hole(X, 186, 6, 14, HAZE, True)
    chimney(536, 143, 166, 9); hole(446, 192, 9, 20, ROOF, True)
    # two tracks up which the bells were hauled, to a house that was built over them
    gable(664, 48, 172, 152, 200, 5); roof(676, 704, 160, 176, 3); wall(680, 702, 176, 200); chimney(676, 144, 164); hole(652, 172, 5, 8); hole(667, 172, 5, 8); hole(657, 184, 12, 14, ROOF)
    for X in (596, 610): line(X, 212, X+52, 184, 4); line(X+1, 211, X+53, 183, 1, MIST)
    for k in range(6): X = 606+k*9; wall(X, X+2, 208-k*5, 214, ROOF)
    # poor houses with crooked poles, each with a little bell to call its dead
    for X, w, e, p in ((736, 34, 178, 161), (772, 28, 182, 168), (806, 36, 176, 158)): gable(X, w, e, p, 210); hole(X-7, e+3, 4, 6); hole(X+4, e+3, 4, 6, ROOF)
    for X, Y, d in ((748, 164, 9), (764, 170, -8), (820, 160, 9)): line(X, Y+8, X+d, Y-9, 2); wall(X+d, X+d+1, Y-8, Y-4, ROOF); [a.__setitem__((Y-4+k, slice(X+d-k//2-1, X+d+k//2+2)), ROOF) for k in range(4)]
    # from here on one looks down on the roofs
    for X, w, Y, h in ((868, 44, 168, 8), (904, 30, 174, 7), (944, 50, 172, 8), (980, 28, 178, 6), (1022, 38, 174, 7), (1066, 26, 177, 5), (1092, 34, 173, 6), (1150, 28, 176, 5), (1186, 22, 174, 4), (1236, 30, 177, 5)):
        roof(X-w//2, X+w//2, Y, Y+h, 5); wall(X-w//2+2, X+w//2-2, Y+h, Y+h+8); X % 4 and chimney(X+w//5, Y-6, Y+1, 3)
    wall(906, 916, 152, 176); wall(904, 918, 150, 153, ROOF); hole(909, 156, 4, 7); a[146:150, 905:908] = ROOF; a[147:150, 914:917] = ROOF    # a watchtower with a broken top
    for X, Y, h in ((1000, 172, 20), (1128, 172, 16), (1210, 170, 14)):         # burnt trees
        line(X-1, Y+16, X, Y, 2); line(X, Y, X+2, Y-h, 2); line(X+1, Y-h*.5, X+7, Y-h*.8, 1); line(X+1, Y-h*.6, X-5, Y-h*.95, 1)
    # ---- mist: ribbons of it, with edges in steps, and all of the ground
    m = np.zeros(WIDE); base = np.interp(np.arange(WIDE), (0, 420, 620, 860, 1279), (206, 205, 200, 184, 183)); top = base+step(9*(wave(70, 11)-.5)+5*(wave(17, 12)-.5), 3); a[y >= np.maximum(top, DEEP)[None, :]] = MIST
    for X0, X1, Y, h in ((92, 156, 190, 4), (284, 350, 196, 4), (300, 332, 193, 3), (420, 470, 188, 5), (566, 640, 190, 5), (690, 726, 186, 4), (828, 900, 178, 4), (930, 1010, 181, 3), (1050, 1130, 179, 3), (1160, 1240, 180, 3)):
        for k in range(h): a[Y+k, X0+(k*7 % 5)*3+(k in (0, h-1))*8:X1-(k*5 % 4)*4-(k in (0, h-1))*9] = MIST
    # ---- close behind the street, where that is low: rubble, stakes and a broken fence, in shadow colours
    near = 222-step(9*np.clip(wave(40, 21)-.4, 0, 1)+3*(wave(9, 22)-.5), 2)+np.clip((np.arange(WIDE)-420)/12., 0, 60); a[y >= near[None, :]] = SHADE
    for X in range(6, 430, 13):
        X += r.randrange(-4, 5); L = r.randrange(8, 22); lean = r.uniform(-.25, .25)
        for j in range(L): a[222-j, int(X+lean*j):int(X+lean*j)+(2 if j < L-3 else 1)] = SHADE
    for X in (52, 226, 372): line(X, 212, X+26, 214, 2, SHADE)
    # ---- the bricks and boards of the walls, few enough to pack well
    low = y >= DEEP; a[(a == ROOF) & (y < DARK)] = WALL; w = a == WALL
    a[w & low & (y % 9 == 4) & ((x+(y//9)*7) % 18 < 7)] = SHADE; a[(a == WALL) & low] = WALL_; a[(a == ROOF) & low] = ROOF_; edge = (a == WALL_) & ((np.roll(a, 1, 1) == HAZE) | (np.roll(a, 1, 1) == MIST)); a[edge] = SHADE
    a[y > SKY_END-1] = np.where(a[y > SKY_END-1] == 0, HAZE, a[y > SKY_END-1]); a[:FIRST] = 0; assert not (a[:DEEP] > 3).any(); return a
SKY_END = 164                                                                  # the sky's colour stops here, so there has to be something everywhere from here down
P = [None,
 W.slide((0, '758'), (143, '758'), (160, '769'), (176, '87a'), (196, '98b'), (247, '98b')), W.slide((0, '436'), (143, '436'), (172, '447'), (190, '558'), (247, '558')), W.slide((0, '213'), (160, '213'), (190, '325'), (247, '325')),
 W.slide((0, 'a9c'), (176, 'a9c'), (200, '99b'), (232, '88a'), (247, '88a')), W.slide((0, '447'), (172, '447'), (200, '558'), (247, '558')), W.slide((0, '335'), (180, '335'), (200, '446'), (212, '335'), (247, '224')), W.slide((0, '213'), (172, '214'), (200, '325'), (247, '325'))]
def packed(a):
    """Three bitplanes, stored a column of 16 pixels at a time and one plane after another. In each: a number n and n words, or 128 + n and one word that comes n times."""
    out = b''; at = []
    for X in range(0, WIDE, 16):
        for p in range(3):
            at.append(len(out)//2)
            w = [int(v) for v in ((a[SPLIT:SPLIT+ROWS, X:X+16] >> p & 1) << np.arange(15, -1, -1)).sum(1)]; i = 0; run = []
            def flush():
                nonlocal out, run
                if run: out += len(run).to_bytes(2, 'big')+b''.join(v.to_bytes(2, 'big') for v in run); run = []
            while i < ROWS:
                n = 1
                while i+n < ROWS and w[i+n] == w[i]: n += 1
                if n > 2: flush(); out += (0x8000+n).to_bytes(2, 'big')+w[i].to_bytes(2, 'big')
                else: run += [w[i]]*n
                i += n
            flush()
    return out, at
# The tower: two colours for each line, the shadow and its lighter side. The game chooses how tall and how wide it is
TALL_AT, FOOT = 52, 164
def tower():
    out = []
    for y in range(TALL_AT, FOOT):
        s = SKY[y].astype(float); q = min(1, max(0, (y-52)/106.)); T = np.array([0, 0, 2])*(1-q)+np.array([2, 1, 4])*q; d = .75 if y % 2 else .25
        out += [np.floor(T+d).astype(int), np.floor(T*.72+s*.28+d).clip(0, 15).astype(int)]
    return out
# How far the smoke is moved to the right, for each pair of lines, and how many lines of its picture it is ahead: both are loops of 64
wave = lambda i, n, p: math.sin(2*math.pi*(i*n/64+p))
SWAY = [round(4+2.7*wave(i, 1, 0)+1.1*wave(i, 3, .3)) for i in range(64)]; AHEAD = 3; SINE = [round(127*math.sin(2*math.pi*(i+.5)/64)) for i in range(64)]; STRETCH = [round(AHEAD*wave(i, 1, 0)) for i in range(64)]
def colours():
    """The register and colour for each line of the smoke, then for each row of the picture: one of its seven colours at a time. The third is the smoke's as well."""
    out = [(2, SMOKE[y]) for y in range(SPLIT)]+[(2, SMOKE[-1])]*2; now = [P[1][FIRST], P[2][FIRST], SMOKE[-1]]+[P[k][DEEP] for k in range(4, 8)]; since = [0]*7
    for y in range(SPLIT+2, W.BACK_H):
        want = [P[k][max(y, FIRST if k < 4 else DEEP)] for k in range(1, 8)]
        k = (2, 0, 2, 1)[y % 4] if y < DARK else max(range(7), key=lambda k: (int((np.abs(want[k]-now[k])**2).sum()), y-since[k]))   # the picture can be up to 8 lines higher, so the first ones come more than once
        now[k] = want[k]; since[k] = y; out.append((k, want[k]))
    return out
