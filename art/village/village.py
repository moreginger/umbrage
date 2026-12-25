"""The sky over the village: smoke, the tower, and the houses at the back.
Above line SPLIT of the screen the back layer is one bitplane of smoke, shown by both of its planes, so it is colour 3 or clear. The game draws the smoke itself: see sky.h.
Below it are the houses, two bitplanes. The copper changes from one to the other over lines SPLIT-2 to SPLIT+4, where the smoke has faded into the sky and the houses' picture is still empty."""
import math, random
import numpy as np
import forest as W
from forest import noise, BAYER
SPLIT, FIRST, BW = 136, 143, 384                                     # FIRST: the first row of the houses that has anything in it
SKY = W.slide((0, '001'), (36, '012'), (70, '023'), (100, '235'), (124, '446'), (140, '745'), (152, 'b54'), (162, 'd74'), (247, 'd74'))
A = W.slide((0, '123'), (50, '234'), (90, '346'), (120, '457'), (140, '658'), (158, '668'), (247, '557'))                 # the hill
B = W.slide((0, '012'), (90, '224'), (124, '335'), (146, '436'), (160, '557'), (176, '779'), (196, '88a'), (214, '779'), (247, '557'))   # the houses at the back, then the smoke that lies in the street
C = W.slide((0, '001'), (100, '112'), (150, '113'), (176, '214'), (200, '224'), (247, '112'))                             # the nearer ruins
SMOKE = [W.hx(c) for c in ('124', '235', '447', '657')]
SMOKE = np.array([[int(np.interp(q, (14, 60, 100, 127), [c[k] for c in SMOKE])+(.25, .75)[q >> 1 & 1]) for k in range(3)] for q in range(SPLIT)])
def distance():
    """The lower part of the back layer: a long ridge, houses, and smoke that lies in the street. Above SPLIT there is only smoke, which is a picture of its own."""
    h, w = 248, BW; a = np.zeros((h, w), int); y, x = np.mgrid[:h, :w]; b = np.tile(BAYER, (62, w//4)); SC = np.tile(W.SCATTER, (5, 6))[:h, :w]
    hill = 143+7*(noise(w, 8, 96, 8, 521)[0]-.5)+5*(noise(w, 8, 24, 8, 522)[0]-.5); a[y > hill] = 1
    # houses at the back of the street, some burnt down to the frame
    def gable(X, wd, wall, peak, c, burnt, seed):
        r = random.Random(seed); yb = 206; ye = yb-wall; yp = ye-peak; roof = lambda i: ye-(1-abs(i)/(wd/2+4))*peak
        for i in range(-int(wd/2)-4, int(wd/2)+5):
            for v in range(max(0, int(yp)), yb):
                X_ = (X+i) % w; inside = abs(i) <= wd/2 and v >= ye; up = v >= roof(i) and v < ye+2
                if burnt and up and not inside: solid = v < roof(i)+2.4 or (i % 8) in (0, 1) or abs(v-(ye-1)) < 1.3 or abs(v-(ye-peak*.45)) < 1
                elif burnt and inside: solid = (i % 11) in (0, 1) or v > yb-wall*(.45+.25*math.sin(i*.5+seed)) or v < ye+2
                else: solid = inside or up
                if solid: a[v, X_] = c
        if not burnt:
            for wx, wy in ((-wd*.22, ye+wall*.32), (wd*.2, ye+wall*.32), (0, ye-peak*.32)):
                if r.random() < .75:
                    for v in range(int(wy), int(wy)+5):
                        for i in range(4):
                            if i != 2 or v % 3: a[v, (X+int(wx)+i) % w] = 0 if v < 149 else a[v, (X+int(wx)+i) % w]        # the sky's red shows through
        ch = X+int(wd*.28)
        a[int(yp)-3:int(ye), ch:ch+4] = np.where(a[int(yp)-3:int(ye), ch:ch+4] >= 0, c, c)
    for X, wd, wall, peak, bu, sd in ((14, 40, 44, 26, 0, 1), (62, 34, 40, 24, 1, 2), (112, 42, 46, 28, 0, 3), (160, 36, 40, 22, 1, 4), (206, 40, 42, 26, 0, 5), (256, 38, 46, 26, 1, 7), (305, 38, 40, 25, 1, 6), (350, 40, 44, 26, 0, 8)): gable(X, wd, wall, peak, 2, bu, sd)
    for X, wd, wall, peak, bu, sd in ((88, 30, 34, 24, 1, 12), (196, 30, 40, 24, 1, 13), (282, 32, 38, 24, 0, 14), (330, 30, 34, 22, 1, 15)): gable(X, wd, wall, peak, 3, bu, sd)
    # smoke that lies in the street
    n = noise(w, h, 46, 9, 530)*.62+noise(w, h, 15, 5, 531)*.38; row = np.array([6, 6, 0, -14])[a]; m = (y-178+row+(n-.5)*30)/20; a[(m > SC) & (y > 156)] = 2
    veil = (noise(w, h, 52, 4, 533)*.7+noise(w, h, 13, 2, 534)*.3-.60-np.abs(y-186)*.010)*8; a[(veil > b) & (y > 160)] = 2
    r2 = random.Random(9)                                                     # rubble and stakes, close behind the street
    for X in range(w): t = 214-9*max(0, noise(w, 8, 26, 8, 540)[0, X]-.45)*2; a[int(t):, X] = 3
    for X in range(5, w, 17):
        X += r2.randrange(-4, 5); L = r2.randrange(10, 24); s = r2.uniform(-.25, .25)
        for j in range(L): a[217-j, int(X+s*j) % w] = 3; a[217-j, int(X+s*j+1) % w] = 3 if j < L-3 else a[217-j, int(X+s*j+1) % w]
    down = FIRST-int(np.argmax((a > 0).any(1))); a = np.roll(a, down, 0); a[:FIRST] = 0; a[-abs(down):] = 3   # the highest roof is at FIRST, which is right below the smoke's lowest line when she is on the ground
    return a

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
    """The register and colour for each line of the smoke, then for each row of the houses: one of the three colours at a time."""
    out = [(2, SMOKE[y]) for y in range(SPLIT)]+[(2, SMOKE[-1])]*2; now = [A[FIRST], B[FIRST], SMOKE[-1]]; since = [0]*3
    for y in range(SPLIT+2, W.BACK_H):
        r = max(y, FIRST); want = [t[r] for t in (A, B, C)]                   # the picture can be up to 8 lines higher, so the first two come more than once. Until line 149 the third is the smoke
        k = y & 1 if y < 149 else 2 if y == 149 else max(range(3), key=lambda k: (int((np.abs(want[k]-now[k])**2).sum()), y-since[k]))
        now[k] = want[k]; since[k] = y; out.append((k, want[k]))
    return out
