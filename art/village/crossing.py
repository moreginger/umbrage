"""The crossing behind the village's street: the river, the bridge and the mill at last light. crossing.png has the picture, 312 by 82 pixels in 7 colours and the sky's.
It stays where it is on the screen, so there is nothing to scroll. Above it the smoke of the fires in the street has the back layer to itself: see sky.h.
The water isn't stored. Each of its lines is a line of the picture, from the bottom up, or one of a few streaks, and the copper picks it and moves it sideways. It has 4 colours at a time, which crossing-4.json chooses for each line and along it: see four.py.
Without arguments this checks everything and shows crossing-view.png. After changing the picture or its colours, run it with 280 800, which works out crossing-4.json again."""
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

# ---- the copper's words, and the picture in 4 colours on each line
# Before each line it has room for two, A and B: a register and what goes into it. Then comes the sky's colour, or another one that takes its place on that line, and along the lines of the picture as many as each stretch of lines has room for. See four.py
NONE = (0x1fe, 0); rgb = lambda c: int(c[0]) << 8 | int(c[1]) << 4 | int(c[2]); reg = lambda k: 0x190+k*2 if k else 0x180
seen = [[rgb(SKY[y]) if k == SKY_C else rgb(want[y, k]) for k in store[shows[y], LEFT:LEFT+312]] if y < WATER else [rgb(SKY[y]) if k == SKY_C else rgb(want[y, k]) for k in store[shows[y]]] for y in range(SPLIT-2, LINES)]
FILE = os.path.join(HERE, os.environ.get('CROSSING', 'crossing-4.json')); slots = [2 if y == SPLIT-1 or SPLIT < y < RIPPLE_FROM else 0 if y >= DARK-1 else 1 for y in range(SPLIT-2, LINES)]
# The lit windows of the houses on the right are a few red pixels each, too few to be worth a change by themselves. So they count for more. And red in the wrong place is seen more than any other colour
WINDOWS, GLOW, STRAY, FIRES = (200, 139), 5, 4, 2
def work_out(price, piece, glow=GLOW, stray=STRAY, fires=FIRES):
    import json, four; first, out = four.solve(seen, [rgb(SKY[y]) for y in range(SPLIT-2, LINES)], slots, [y >= SPLIT and y < WATER for y in range(SPLIT-2, LINES)], price, piece, DARK-1-(SPLIT-2), [[1 if y >= WATER or c != rgb(want[y, FLAME]) else glow if y >= WINDOWS[1] and x >= WINDOWS[0] else fires for x, c in enumerate(q)] for y, q in enumerate(seen, SPLIT-2)], [rgb(want[y, FLAME]) if y < WATER else -99 for y in range(SPLIT-2, LINES)], stray); open(FILE, 'w').write('{"first": '+json.dumps(first)+', "lines": [\n'+',\n'.join(json.dumps(q) for q in out)+']}\n')
if __name__ == '__main__' and len(sys.argv) > 2: work_out(*map(float, sys.argv[1:]))
import json; FOUR = json.load(open(FILE)); four = FOUR['lines']; assert len(four) == LINES-(SPLIT-2)
held = [0]*4
for r, c in FOUR['first']: held[r] = c
for q in four:                                                                 # the colours that are seen: each register as it is at that place on the line
    for r, c in q['load']: held[r] = c
    held[0] = q['sky']; q['row'] = [int(k) for k in q['row']]; q['shows'] = []; ends = [m[0] for m in q['moves']]+[len(q['row'])]
    for x, e, m in zip([0]+ends, ends, q['moves']+[None]):
        q['shows'] += [held[k] for k in q['row'][x:e]]
        if m: held[m[2]] = m[3]
pics = {}; shown = np.zeros(LINES, int)
for i, q in enumerate(four):
    r = np.array(q['row']); r = np.pad(r, (LEFT, WIDE-312-LEFT), 'edge') if len(r) == 312 else r; shown[SPLIT-2+i] = pics.setdefault(tuple(r), len(pics))
store, shows = np.array(list(pics)), shown; ROWS = len(store)
# How the copper waits for each place: worked out in the emulator, with five bitplanes that are read from 0x30
WAITS = {}
for b in range(0, 288, 32): WAITS.update({b+32: 0x4f+b//2, b+36: 0x53+b//2, b+44: 0x55+b//2, b+48: 0x57+b//2, b+52: 0x5b+b//2, b+60: 0x5d+b//2})
def words():
    a, b = [NONE]*LINES, [NONE]*LINES; held = (0x102, 0); along, pairs = [], [0]*LINES      # held: places the game itself fills in
    for y in range(SPLIT-2): a[y], b[y] = (held, (reg(HILL), rgb(SMOKE[y]))) if y % 2 else ((reg(HILL), rgb(SMOKE[y])), NONE)
    for i, q in enumerate(four):
        y = SPLIT-2+i; load = [(reg(r), c) for r, c in q['load']]; mine = [(0x0ee, 0)] if y == SPLIT-2 else [held] if y == SPLIT else []; ripples = RIPPLE_FROM <= y < RIPPLE_FROM+RIPPLES
        if ripples: a[y] = (load or [NONE])[0]; b[y] = held; assert len(load) < 2
        else: a[y], b[y] = (mine+load+[NONE]*2)[:2]; assert len(mine+load) < 3
        n = 0; pairs[y] = q['pairs']
        for x, wait, r, c in q['moves']:
            if wait: along += [('wait', y, WAITS[x])]; n += 1
            along += [(reg(r), c)]; n += 1
        assert n <= q['pairs']; along += [NONE]*(q['pairs']-n)
    return a, b, along, pairs
WORDS_A, WORDS_B, ALONG, PAIRS = words(); first = {r: c for r, c in FOUR['first']}
TOP = [first.get(k, 0) if k != HILL else rgb(SMOKE[0]) for k in range(1, 4)]; assert HILL not in first or first[HILL] == rgb(SMOKE[-1]), first    # the colours at the top of the picture
SKY_WORDS = [rgb(c) for c in SKY[:SPLIT-2]]+[q['sky'] for q in four]

# ---- the smoke
# What burns in the street, high enough for its smoke to be seen: where, from the start of the street, how high over the road, and how wide the smoke is. Each has 64 pixels of the smoke's picture, which is 384 wide and comes round again. So two that are more than 320 and less than 384 apart
# would need the same place while both can be seen. And each is 2 more than a multiple of 16, as the smoke is copied there in whole words. Three start low in the hole of a burnt roof, so the smoke is seen through the rafters. The others are over a lit window, a hearth or a doorway, as near as 16 pixels allow
SOURCES = [(450, 107, 11), (1106, 100, 10), (1426, 103, 14), (1522, 88, 13), (1666, 130, 12), (1826, 100, 10), (2050, 100, 10), (2226, 130, 9), (2290, 90, 13), (2850, 100, 10), (2978, 88, 13), (3090, 130, 12), (3522, 107, 11)]
xs = [q[0] for q in SOURCES]; assert all(x % 16 == 2 for x in xs) and all(b-a >= 64 and not 320 < b-a < 384 for i, b in enumerate(xs) for a in xs[:i])
# How far the smoke is moved to the right, for each pair of lines: 7 is where it belongs. It stays over its fire, and the wind has more of it further up
wave = lambda i, n, p: math.sin(2*math.pi*(i*n/64+p)); BENDS = (SPLIT-2)//2+1
SWAY = [min(15, max(0, round(7+(1-i*2/90)*(5.6*wave(i+t, 1, 0)+2.4*wave(i+t, 3, .3))))) for t in range(64) for i in range(BENDS)]; SINE = [round(127*math.sin(2*math.pi*(i+.5)/64)) for i in range(64)]

def view(t=0, best=False):
    """The picture as the copper makes it, without any smoke. best: with all of its colours."""
    out = np.array([[rgb(SKY[y])]*312 for y in range(LINES)])
    for y in range(SPLIT-2, LINES): q = seen[y-SPLIT+2] if best else four[y-SPLIT+2]['shows']; d = moves[y](t)+4 if moves[y] else LEFT if len(q) > 312 else 0; out[y] = q[d:d+312]
    return np.stack([out >> 8, out >> 4 & 15, out & 15], -1)
if __name__ == '__main__':
    import four as F; a, b = F.lab(view()), F.lab(view(best=True)); e = np.sqrt(((a-b)**2).sum(-1)); print('rows', ROWS, 'bytes', ROWS*WIDE//8*2, 'changes along the lines', sum(len(q['moves']) for q in four), 'pairs', sum(PAIRS), 'most', max(PAIRS), '| changed, clearly changed: picture %.1f%% %.1f%%, water %.1f%% %.1f%%' % tuple(100*z.mean() for z in (e[78:160] > 0, e[78:160] > 8, e[160:198] > 0, e[160:198] > 8)))
    Image.fromarray((view()*17).astype(np.uint8)).resize((936, 784), 0).save(os.environ.get('VIEW', 'crossing-view.png'))
