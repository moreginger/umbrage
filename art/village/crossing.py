"""The crossing behind the village's street: the river, the bridge and the mill at last light. crossing.png has the picture, 312 by 82 pixels in 7 colours and the sky's.
It stays where it is on the screen, so there is nothing to scroll. Above it the smoke of the fires in the street has the back layer to itself: see sky.h.
The water isn't stored. Each of its lines is a line of the picture, from the bottom up, or one of a few streaks, and the copper picks it and moves it sideways. Without arguments this checks everything and shows crossing-view.png."""
import os, sys, math, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); hx = lambda s: np.array([int(c, 16) for c in s])
SKY_C, INK, DUSK, HILL, STONE, THATCH, GOLD, FLAME = range(8)
A = np.array(Image.open(os.path.join(HERE, 'crossing.png'))).astype(int); assert A.shape == (82, 312) and A.max() < 8
A[:14] = INK                                                                   # the tips of a few clouds. This is the same dark as the sky there, so the smoke can come down that far. It has to: when she is up on a roof, the low houses are further down the screen
# The lines of the screen
LINES, PIC, WATER, DARK = 224, 78, 160, 198                                    # where the picture starts, the water, and where the water is one plain dark. From there on the hearts need the copper, and black is the colour of the sky
SPLIT, KEEP = 92, 12                                                           # above SPLIT - 2 there is smoke, and KEEP is the first line of the picture that is stored
assert SPLIT-2 == PIC+KEEP and (A[KEEP:14] == INK).all()

# ---- the colours, for each line of the screen
def sky(stops, n):                                                             # from each shade to the next: more and more lines of the new one, on alternate lines
    v = []
    for (y0, a), (y1, b) in zip(stops, stops[1:]+[(n, stops[-1][1])]):
        for y in range(y0, y1): u = (y-y0)/max(1, y1-y0); v.append(hx(b if (u > .38 and y % 2) or u >= .8 else a))
    return np.array(v[:n])
UP = 110; ALL = sky([(0, '001'), (16, '002'), (38, '102'), (56, '103'), (78, '213'), (UP+5, '213'), (UP+6, '324'), (UP+10, '325'), (UP+16, '425'), (UP+22, '436'), (UP+29, '536'), (UP+36, '646'), (UP+43, '746'), (UP+49, '856'), (UP+55, '965'), (UP+62, 'a65'), (UP+70, 'b75')], UP+82)
SKY = np.zeros((LINES, 3), int); SKY[:WATER] = ALL[UP-PIC:]; SKY[PIC:92] = hx('213')
AIR = [None, [(0, '213')], [(0, '324')], [(0, '324'), (12, '325'), (37, '426'), (46, '537')], [(0, '757')], [(0, '744')], [(0, 'c74'), (54, 'c85')], [(0, 'f63'), (61, 'e42')]]
WET = ['324', '102', '102', '213', '324', '422', '964', 'd42']; STEPS = [(8, 4, '213'), (11, 0, '213'), (14, 5, '312'), (17, 6, '753'), (20, 7, 'b32'), (24, 0, '203'), (28, 6, '533'), (32, 7, '822'), (34, 3, '203'), (35, 5, '202')]
want = np.zeros((LINES, 8, 3), int)                                            # want[line][colour]
for k in range(1, 8):
    for y, s in AIR[k]: want[PIC+y:, k] = hx(s)
want[WATER:] = [hx(s) for s in WET]
for y, k, s in STEPS: want[WATER+y:, k] = hx(s)
SKY[WATER:DARK-1] = want[WATER:DARK-1, 0]                                      # and black from the last of those lines
SMOKE = []                                                                     # its colour is a little lighter than the sky, and the same at both ends, so that it is never cut off
for y in range(SPLIT-2): amount = min(1, (SPLIT-y)/10, (y+2)/12); SMOKE.append(np.floor(SKY[y]+np.array([2.2, 2.0, 2.8])*amount+(.75 if y % 2 else .25)).astype(int))

# ---- which line of the picture each line shows
r = np.random.RandomState(5); STREAKS = np.full((6, 328), INK)
for q in STREAKS:
    x = r.randint(0, 30)
    while x < 328: n = r.randint(8, 26); q[x:x+n] = HILL; x += n+r.randint(16, 58)
LEFT, WIDE = 12, 336                                                           # the lines are stored wider than the screen, so that they can move by up to 15 pixels
# The sky, the clouds and the smoke of the distant fires only need colours 0 to 3, which are two bitplanes. Leaving out the third down to line THIRD gives the blitter and the processor more time
THIRD = PIC+int(np.argmax((A > 3).any(1)))-1
# With six bitplanes the copper sets the sky's colour 4 pixels into the line, and until then it is black. So the picture has another of its colours there, the nearest one
for y in range(KEEP, 82):
    c = np.array([1e9]+[((want[PIC+y, k]-SKY[PIC+y])**2).sum() for k in range(1, 8 if PIC+y >= THIRD else 4)]); A[y, :4][A[y, :4] == SKY_C] = c.argmin()
store = np.concatenate([np.pad(A[KEEP:], ((0, 0), (LEFT, WIDE-312-LEFT)), 'edge'), np.pad(STREAKS, ((0, 0), (4, 4)), 'edge')]); ROWS = len(store); FIRST_STREAK = ROWS-6
shows = np.zeros(LINES, int); shows[PIC+KEEP:WATER] = range(WATER-PIC-KEEP)      # 0 is all INK
row, j = 80., 0; moves = [None]*LINES; swell = [0, 1, 3, 4, 5, 4, 3, 1, 0, -1, -3, -4, -5, -4, -3, -1]
for y in range(2, DARK-WATER-1):
    row -= 1+.018*y
    if y % 3 == 1 or y > 20 and y % 2 or y > 34: shows[WATER+y] = FIRST_STREAK+(y*5//3+j) % 6; j += 1; moves[WATER+y] = lambda t, y=y: (y*7+t) % 16
    else: shows[WATER+y] = max(0, int(row)-KEEP); moves[WATER+y] = lambda t, y=y: 8+round(swell[(y*3+t) % 16]*(.35+.65*min(1, y/26)))*(1 if y % 2 else -1)
RIPPLE_FROM, RIPPLES = WATER+2, DARK-WATER-3                                   # the lines that move. The scroll takes a line to the right, so it is 15 less the pixels that are left out on the left
RIPPLE = [(15-moves[RIPPLE_FROM+i](t)) << 4 for t in range(16) for i in range(RIPPLES)]
assert all(0 <= v < 256 for v in RIPPLE) and not (store[shows[DARK-1:]] == SKY_C).any()

# ---- the copper's words. It has room for two on each line, A and B, besides the sky's: a register and what goes into it
NONE = (0x1fe, 0); rgb = lambda c: int(c[0]) << 8 | int(c[1]) << 4 | int(c[2]); reg = lambda k: 0x190+k*2
def words():
    a, b = [None]*LINES, [None]*LINES; held = (0x102, 0)                       # held: places the game itself fills in
    for y in range(SPLIT-2): a[y], b[y] = (held, (reg(HILL), rgb(SMOKE[y]))) if y % 2 else ((reg(HILL), rgb(SMOKE[y])), NONE)
    a[SPLIT-2], a[SPLIT], b[THIRD] = (0x0ee, 0), held, (0x100, 0x6600)          # the second plane goes to the picture, the picture is put in its place, and further down the third plane starts
    for y in range(RIPPLE_FROM, RIPPLE_FROM+RIPPLES): b[y] = held
    for y in range(DARK-1, LINES): b[y] = NONE
    uses = [[(store[shows[y]] == k).any() if y >= SPLIT-2 else k == HILL for y in range(LINES)] for k in range(8)]; jobs = []
    for k in range(1, 8):
        for y in range(1, LINES):
            old = want[y-1, k] if y-1 >= SPLIT-2 or k != HILL else np.array([-1]*3)
            if y < SPLIT-2 or (y > SPLIT-2 or k != HILL) and (want[y, k] == want[y-1, k]).all(): continue
            if y == SPLIT-2 and k != HILL: continue
            first = y
            while first > SPLIT-2 and not uses[k][first-1] and (want[first-1, k] == old).all(): first -= 1
            last = y
            while last < LINES-1 and not uses[k][last] and (want[last+1, k] == want[y, k]).all(): last += 1
            jobs.append((last, first, k, rgb(want[y, k])))
    late = 0
    for last, first, k, c in sorted(jobs):                                     # each as early as it can be
        for y in range(first, LINES):
            if a[y] is None: a[y] = (reg(k), c); break
            if b[y] is None: b[y] = (reg(k), c); break
        late = max(late, y-last)
        assert y <= last+1, (y, last, k)                                        # a line late is hardly seen. More would be
    return [q or NONE for q in a], [q or NONE for q in b], late
WORDS_A, WORDS_B, LATE = words()
TOP = [rgb(SMOKE[0] if k == HILL else want[PIC, k]) for k in range(1, 8)]       # the colours at the top of the picture

# ---- the smoke
# What burns in the street, high enough for its smoke to be seen: where, from the start of the street, how high over the road, and how wide the smoke is. Each has 64 pixels of the smoke's picture, which is 384 wide and comes round again. So two that are more than 320 and less than 384 apart
# would need the same place while both can be seen. And each is 2 more than a multiple of 16, as the smoke is copied there in whole words. Three start low in the hole of a burnt roof, so the smoke is seen through the rafters. The others are over a lit window, a hearth or a doorway, as near as 16 pixels allow
SOURCES = [(450, 107, 11), (1106, 100, 10), (1426, 103, 14), (1522, 88, 13), (1666, 130, 12), (1826, 100, 10), (2050, 100, 10), (2226, 130, 9), (2290, 90, 13), (2850, 100, 10), (2978, 88, 13), (3090, 130, 12), (3522, 107, 11)]
xs = [q[0] for q in SOURCES]; assert all(x % 16 == 2 for x in xs) and all(b-a >= 64 and not 320 < b-a < 384 for i, b in enumerate(xs) for a in xs[:i])
# How far the smoke is moved to the right, for each pair of lines: 7 is where it belongs. It stays over its fire, and the wind has more of it further up
wave = lambda i, n, p: math.sin(2*math.pi*(i*n/64+p)); BENDS = (SPLIT-2)//2+1
SWAY = [min(15, max(0, round(7+(1-i*2/90)*(5.6*wave(i+t, 1, 0)+2.4*wave(i+t, 3, .3))))) for t in range(64) for i in range(BENDS)]; SINE = [round(127*math.sin(2*math.pi*(i+.5)/64)) for i in range(64)]

def view(t=0):
    """The picture as the copper makes it, without any smoke."""
    now = np.array([[0]*3]+[[c >> 8, c >> 4 & 15, c & 15] for c in TOP]); out = np.zeros((LINES, 312, 3), int)
    for y in range(LINES):
        for g, v in (WORDS_A[y], WORDS_B[y]):
            if 0x190 <= g < 0x1a0: now[(g-0x190)//2] = (v >> 8, v >> 4 & 15, v & 15)
        now[0] = SKY[y]; d = (moves[y](t)+4 if moves[y] else LEFT) if y >= SPLIT-2 else 0; out[y] = now[store[shows[y], d:d+312]] if y >= SPLIT-2 else SKY[y]
    return out
if __name__ == '__main__':
    print('third plane from line', THIRD, 'rows', ROWS, 'bytes', ROWS*WIDE//8*3, 'latest colour', LATE); Image.fromarray((view()*17).astype(np.uint8)).resize((936, 784), 0).save(sys.argv[1] if len(sys.argv) > 1 else 'crossing-view.png')
