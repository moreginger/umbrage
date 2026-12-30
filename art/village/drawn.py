"""Stone, timber, shingles and bronze for the village, built up the way one would draw them: each stone or board is a thing of its own, with a flat tone, a lit edge, a shaded one and a few marks. No grain is scattered over them.
The light comes from the right and a little from above, everywhere in the village."""
import math, random
import numpy as np
from forest import INK, FREE, TAN, LIT, DARK, WOOD, LEAF
EMBER, ASH, SLATE = LEAF, LIT, FREE
STONE = (INK, DARK, SLATE, ASH, ASH)                                          # from dark to light
CLAY = (INK, DARK, WOOD, TAN, TAN)
def dot(pic, x, y, c):
    if 0 <= y < pic.shape[0] and 0 <= x < pic.shape[1]: pic[y, x] = c
def rows(pic, x, y, text, key):
    """Pixels typed in by hand. key: which colour each letter is. A space or a dot leaves what is there."""
    for j, line in enumerate(text.strip('\n').split('\n')):
        for i, ch in enumerate(line):
            if ch in key: dot(pic, x+i, y+j, key[ch])
KEY = {'#': INK, 'd': DARK, 'w': WOOD, 't': TAN, 's': SLATE, 'a': ASH, 'e': EMBER}

class Stone:
    """One stone, w by h with its joints: they are its left column and its bottom row. at(i, j) gives how light it is, 0 to 4, i from the left and j from the top."""
    def __init__(s, w, h, tone, seed, worn=1.0):
        r = random.Random(seed); s.a = a = np.full((h, w), tone); up, down = min(4, tone+1), max(1, tone-1); s.w, s.h = w, h
        X0, X1, Y0, Y1 = 1, w-1, 0, h-2                                      # the stone's own first and last column and row
        a[Y1, X0:X1+1] = down                                                 # its underside, and the shadow that climbs its left side in steps
        n = r.choice((1, 2, 2, 3)) if w > 7 else 1
        for k in range(n): a[max(Y0, Y1-2-k*2):Y1+1, X0+(k > 1)] = down; a[Y1-(k > 0), X0:X0+2+2*(n-k)] = down
        a[Y0, X0+1:X1+1] = up; a[Y0+1:max(Y0+2, int(h*r.uniform(.35, .7))), X1] = up   # the light along its top and down its right side, broken where it is worn
        if w > 8: g = r.randrange(X0+2, X1-2); a[Y0, g:g+r.choice((1, 2, 3))] = tone
        if w > 11 and r.random() < .55*worn: k = r.randrange(3, 6); a[Y0+1, X1-k:X1] = up; a[Y0+2, X1-k+2:X1] = up if r.random() < .5 else tone     # a light corner
        if w > 9 and h > 6:                                                   # marks: a pit, a crack, a flake that has come off
            for _ in range(r.choice((0, 1, 1, 2)) if worn else 0):
                x, y = r.randrange(X0+3, X1-2), r.randrange(Y0+2, max(Y0+3, Y1-1)); kind = r.random()
                if kind < .45: a[y, x:x+2] = down; a[min(Y1, y+1), x+1:x+3] = up if tone < 3 else tone
                elif kind < .7:
                    for k in range(r.randrange(3, 6)): a[min(Y1, y), min(X1, x)] = down; x += r.choice((0, 1, 1)); y += r.choice((0, 1))
                else: a[Y0:Y0+2, x:x+3] = down; a[Y0, x:x+2] = 0
        a[:, 0] = 0; a[h-1] = 0                                               # joints, and rounded corners
        for i, j in ((X0, Y0), (X1, Y0), (X0, Y1), (X1, Y1)):
            if r.random() < .8*worn+.1: a[j, i] = 0
        if w > 12 and r.random() < .3*worn: a[Y0, X0+1] = 0; a[Y0+1, X0] = 0
def tidy(a, order=(0, INK, DARK, SLATE, ASH), times=2):
    """Takes out single pixels and checks: a pixel with hardly any like it around it becomes the most common of its neighbours."""
    for _ in range(times):
        n = np.zeros((9,)+a.shape, int)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dx or dy:
                    b = np.roll(a, (dy, dx), (0, 1))
                    for c in range(9): n[c] += b == c
        same = np.take_along_axis(n, a[None], 0)[0]; straight = sum((np.roll(a, q, (0, 1)) == a).astype(int) for q in ((0, 1), (1, 0), (0, -1), (-1, 0))); n[0] = 0; new = n.argmax(0); a = np.where((a > 0) & ((straight == 0) | (same < 2)) & (n.max(0) > 0), new, a)
    return a
def tone_of(want, r, seed, k):
    """How light a stone is: near what is wanted, but no two neighbours the same by plan."""
    return int(np.clip(round(want+r.uniform(-.75, .75)), 1, 3))
def wall(w, h, seed, high=(9, 12, 10, 14), wide=(11, 26), light=lambda x, y: 2, worn=1.0, first=0, ends=True, loop=False):
    """Coursed stones on a canvas w by h, as light levels. light(x, y): how light it should be there. y goes down. loop: it carries on from its right edge to its left one."""
    out = np.zeros((h, w), int); r = random.Random(seed); y = 0; k = 0; was = []
    while y < h:
        t = high[k % len(high)]; x = 0 if ends or loop else -r.randrange(2, wide[0]); cuts = []; off = r.randrange(w) if loop else 0
        while x < w:
            n = r.randint(*wide)
            for _ in range(9):                                                # joints don't stand above one another
                if all(abs((x+n+off) % w-c % w) > 2 if loop else abs(x+n-c) > 2 for c in was): break
                n = r.randint(*wide)
            if w-x-n < wide[0]*.6: n = w-x if ends or loop else n
            s = Stone(n, t, tone_of(light(x+n/2, y+t/2), r, seed, k), r.random(), worn).a
            for j in range(min(t, h-y)):
                for i in range(n):
                    if 0 <= x+i < w: out[y+j, (x+i+off) % w] = s[j, i]
            x += n; cuts.append(x+off)
        was = cuts; y += t; k += 1
    return out
def lay(pic, a, x, y, ramp=STONE, m=None):
    """Puts light levels on the picture as colours. m: only there."""
    for j in range(a.shape[0]):
        for i in range(a.shape[1]):
            if a[j, i] >= 0 and 0 <= y+j < pic.shape[0] and 0 <= x+i < pic.shape[1] and (m is None or m[y+j, x+i]): pic[y+j, x+i] = ramp[a[j, i]]
def ring(pic, cx, cy, r0, r1, n, seed, light=lambda a: 2, a0=0.0, a1=math.pi, ramp=STONE, squash=1.0, key=True, point=0.0):
    """The wedge-shaped stones of an arch, from angle a0 to a1. 0 is right, and up is positive. squash: how much wider it is than high. point: how pointed it is, as two circles that far apart."""
    r = random.Random(seed); edges = [a0+(a1-a0)*k/n for k in range(n+1)]; mid = (r0+r1)/2; t = int(round(r1-r0)); stones = []
    for k in range(n): w = max(4, int(round((edges[k+1]-edges[k])*mid))); stones.append(Stone(w, t+1, int(np.clip(round(light((edges[k]+edges[k+1])/2)+r.uniform(-.6, .6)), 1, 3)), r.random(), .6).a)
    for Y in range(int(cy-(r1+2)/squash-4), int(cy+3)):
        for X in range(int(cx-r1-point-2), int(cx+r1+point+3)):
            u = X+.5-cx; v = (cy-Y-.5)*squash; u += point if u > 0 else -point; d = math.hypot(u, v)
            if v < 0 or not r0 <= d < r1: continue
            a = math.atan2(v, u)
            if not a0 <= a < a1: continue
            k = min(n-1, int((a-a0)/(a1-a0)*n)); s = stones[k]; i = s.shape[1]-1-int((a-edges[k])/(edges[k+1]-edges[k])*s.shape[1]); j = int(r1-d); dot(pic, X, Y, ramp[s[min(j, s.shape[0]-1), max(0, min(i, s.shape[1]-1))]])

def timber(pic, a, b, t, seed=0, burnt=0.0, lit=2, cap=True):
    """A hewn beam from a to b, t thick: a lit arris that is broken here and there, a face with a few long lines of grain, and a dark underside. burnt: how much of it is char, and char has plates with cracks between them.
    lit: 2 in the light, 1 in the shade, 0 far inside."""
    (x0, y0), (x1, y1) = a, b
    if abs(x1-x0) >= abs(y1-y0): flat = True; (x0, y0), (x1, y1) = sorted(((x0, y0), (x1, y1)))
    else: flat = False; (x0, y0), (x1, y1) = sorted(((x0, y0), (x1, y1)), key=lambda p: p[1])
    L = int(round(max(abs(x1-x0), abs(y1-y0)))); T = max(2, int(round(t))); r = random.Random(seed*7+T*31+L); q = np.full((T, L+1), 2)
    q[0] = 3; q[-1] = 0 if T > 2 else 1
    if T > 4: q[-2] = 1
    p = 0
    while p < L:                                                              # where the lit arris is worn away
        p += r.randrange(7, 19); n = r.randrange(1, 5); q[0, p:p+n] = 2
    for row in range(1, T-1):                                                 # grain
        p = r.randrange(-6, 9)
        while p < L: n = r.randrange(4, 12); q[row, max(0, p):max(0, p+n)] = 1; p += n+r.randrange(6, 20)
    if T > 4 and L > 24:
        for _ in range(L//40+1): p = r.randrange(5, L-5); m = T//2; q[m, p-1:p+2] = 1; q[m, p] = 0; q[max(1, m-1), p-1:p+2] = 3 if r.random() < .5 else 2         # a knot
    col = np.array([INK, DARK, WOOD, TAN])[np.maximum(0, q-(2-lit)*(q > 0)).clip(0)] if lit < 2 else np.array([INK, DARK, WOOD, TAN])[q]
    if cap and lit == 2: col[1:-1, -1 if flat else -1] = TAN
    if burnt:                                                                 # char: black, with a dull shine in long broken runs along its lit side, and cracks that go only part of the way through
        c = np.full_like(col, INK); c[1:max(2, T-2)] = DARK; p = r.randrange(0, 4)
        while p < L: n = r.randrange(6, 19); c[0, p:p+n] = SLATE; c[0, p+n:p+n+3] = DARK; n > 12 and T > 4 and c.__setitem__((1, slice(p+3, p+8)), SLATE); p += n+r.randrange(3, 8)
        p = r.randrange(4, 9)
        while p < L and T > 2: d = r.choice((1, 1, 2)); k = r.randrange(0, 2); c[k:k+max(2, T-2), p] = INK; T > 4 and c.__setitem__((T//2, slice(p, p+r.randrange(1, 4))), INK); p += r.randrange(6, 15)
        if T > 3 and r.random() < .6: p = r.randrange(4, max(5, L-4)); c[1:T-1, p] = EMBER; c[T-2, p:p+2] = EMBER
        edge = burnt*(L+1); start = r.random() < .5                           # it burnt from one end, and the edge between is ragged
        for j in range(T):
            e = edge+r.randrange(-4, 5) if burnt < 1 else L+1; q_ = np.arange(L+1) < e if start else np.arange(L+1) > L-e; col[j, q_] = c[j, q_]
    for k in range(L+1):
        f = k/max(1, L); X, Y = x0+(x1-x0)*f, y0+(y1-y0)*f
        for j in range(T):
            if flat: dot(pic, int(round(X)), int(math.floor(Y-T/2+.5))+j, col[j, k])
            else: dot(pic, int(math.floor(X+T/2-.5))-j, int(round(Y)), col[j, k])                                             # its lit side is on the right
def shingles(pic, ridge, eave, y0, y1, seed, tall=5, ramp=CLAY, tone=2.0, gone=None):
    """Split wood in rows, each row hanging over the next. ridge and eave: (left, right) at the top line and the bottom one. gone(x, y): is that one missing?"""
    r = random.Random(seed); n = max(1, round((y1-y0)/tall))
    for k in reversed(range(n)):
        Y = y0+int(round((y1-y0)*k/n)); B = y0+int(round((y1-y0)*(k+1)/n)); f = (B-y0)/(y1-y0); l = ridge[0]+(eave[0]-ridge[0])*f; h = ridge[1]+(eave[1]-ridge[1])*f; x = l-r.randrange(0, 3)
        while x < h:
            w = r.choice((4, 5, 5, 6, 7)); c = int(np.clip(round(tone+.55*((x-l)/(h-l)-.5)*2+r.uniform(-.62, .62)), 1, 3)); drop = r.choice((0, 0, 0, 1)); X0 = int(x)
            if not (gone and gone(x+w/2, (Y+B)/2)):
                for i in range(w):
                    X = X0+i; edge = l*(1-0)+0 if 0 else l
                    for j in range(Y, B+1+drop):
                        g = (j-y0)/(y1-y0); lo, hi = ridge[0]+(eave[0]-ridge[0])*min(1, g), ridge[1]+(eave[1]-ridge[1])*min(1, g)
                        if not lo <= X < hi: continue
                        v = c
                        if i == 0: v = 0 if j > Y+1 else 1
                        elif j >= B+drop: v = 0
                        elif j == B+drop-1: v = min(3, c+1)
                        elif j <= Y+1 and k: v = max(0, c-1)
                        elif i == w-1: v = min(3, c+1) if j % 3 else c
                        elif i == 2 and w > 5 and j < B-1: v = max(1, c-1)
                        dot(pic, X, j, ramp[v])
            x += w
def wheel(pic, cx, cy, R, seed, spokes=8, rim=4, ground=None, turn=.2):
    """A cart wheel: an iron tyre, a thick wooden rim in sections, spokes that taper, and a turned hub."""
    for Y in range(int(cy-R)-1, int(cy+R)+2):
        for X in range(int(cx-R)-1, int(cx+R)+2):
            u, v = X+.5-cx, Y+.5-cy; d = math.hypot(u, v); a = math.atan2(v, u); lit = (u*.75-v*.66)/max(d, .1)
            if d > R or (ground is not None and Y >= ground): continue
            c = None
            if d > R-1.15: c = SLATE if lit > .35 else INK
            elif d > R-rim:
                s = (a-turn+math.pi/spokes)/(2*math.pi)*spokes/2 % 1; k = d-(R-rim)
                c = INK if s < .035 else (TAN if (lit > .2) == (k > rim-2.4) and abs(lit) > .2 else WOOD if lit > -.45 or k > rim-2.4 else DARK)
                if k < 1: c = INK if lit > -.2 else DARK
            elif d < R*.24: c = TAN if d > R*.13 and lit > .35 else WOOD if d > R*.13 and lit > -.5 else DARK if d > R*.13 else INK if d > R*.06 else SLATE
            elif d < R*.31: c = INK
            else:
                q = (a-turn)/(2*math.pi)*spokes; k = q-round(q); off = k*2*math.pi/spokes*d; half = 1.35 if R > 15 else 1.1
                if abs(off) <= half: up = off*(1 if math.cos(a) > 0 else -1); c = TAN if up < -.35 and lit > -.3 else WOOD if up < .6 else DARK
                elif abs(off) <= half+.75 and off*(1 if math.cos(a) > 0 else -1) > 0: c = INK
            if c is not None: dot(pic, X, Y, c)
def bell(pic, cx, foot, tall, wide, seed=0, mouth=3, ramp=(INK, DARK, WOOD, TAN, ASH), light=0.0, dither=0.0):
    """A bronze bell. foot: the line of its lip. wide: half of its width there. mouth: how far one sees up into it. dither: how far one shade reaches into the next, in shades."""
    grit = ((0, 8, 2, 10), (12, 4, 14, 6), (3, 11, 1, 9), (15, 7, 13, 5))
    prof = lambda z: wide*np.interp(z, (0, .05, .11, .20, .34, .55, .74, .86, .94, 1), (1, .985, .90, .78, .685, .61, .565, .52, .40, .20))
    top = foot-tall
    for Y in range(top, foot+1):
        z = (foot-Y)/tall; w = prof(z); W = int(round(w))
        for i in range(-W, W):
            u = (i+.5)/w; k = np.interp(u, (-1, -.84, -.62, -.38, -.10, .12, .30, .40, .54, .66, .84, 1), (.4, .9, 1.2, 1.6, 2.05, 2.5, 3.0, 3.9, 3.9, 3.0, 2.1, 1.3))+light
            if z > .86: k -= .5*(1-u)
            k += dither*((grit[Y % 4][(cx+i) % 4]+.5)/16-.5)
            v = int(round(k))
            for at in (.155, .24, .69, .80):                                  # raised lines around it: light above, dark below
                d = (z-at)*tall
                if -.5 <= d < .5: v = min(4, v+1)
                elif -1.5 <= d < -.5: v = max(0, v-1)
            if .285 < z < .285+3.2/tall+.02 and (i+99) % 5 < 3 and abs(u) < .86: v = max(1, v-1) if (i+99) % 5 != 1 else min(4, v+1)          # the founder's words
            if i in (-W, W-1): v = 0 if u < 0 or z < .06 else 1
            dot(pic, cx+i, Y, ramp[max(0, min(4, v))])
    for j in range(mouth+1):                                                  # its mouth, from a little below
        half = wide*math.sqrt(max(0, 1-(j/(mouth+.6))**2))
        for i in range(-int(half), int(half)): dot(pic, cx+i, foot+j, INK if abs(i+.5) < half-2 or j == mouth else ramp[1] if i < 0 else ramp[3 if j < mouth-1 else 2])
    for i, j, c in [(k, -1, INK) for k in range(-4, 4)]+[(-3, -2, 1), (-2, -2, INK), (1, -2, INK), (2, -2, 3), (-3, -3, 1), (2, -3, 3), (-3, -4, INK), (-2, -4, 2), (-1, -4, 2), (0, -4, 3), (1, -4, 3), (2, -4, INK)]: dot(pic, cx+i, top+j, INK if c == INK else ramp[c])
def rope(pic, pts, thick=2):
    """A twisted rope along straight stretches."""
    n = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = max(1, int(max(abs(x1-x0), abs(y1-y0))))
        for k in range(L):
            X, Y = int(round(x0+(x1-x0)*k/L)), int(round(y0+(y1-y0)*k/L)); n += 1
            if thick == 1: dot(pic, X, Y, TAN if n % 3 else WOOD); continue
            c = (TAN, TAN, WOOD, DARK)[n % 4], (WOOD, TAN, TAN, WOOD)[n % 4]
            for t in range(2): dot(pic, X+(t if abs(x1-x0) <= abs(y1-y0) else 0), Y+(t if abs(x1-x0) > abs(y1-y0) else 0), c[1-t] if abs(x1-x0) <= abs(y1-y0) else c[t])
def chain(pic, x, y0, y1):
    for k, Y in enumerate(range(y0, y1)):
        if k % 4 in (0, 1): dot(pic, x-1, Y, DARK); dot(pic, x+1, Y, SLATE)
        elif k % 4 == 2: dot(pic, x, Y, ASH)
        else: dot(pic, x, Y, INK)
def heap(pic, x0, x1, tall, base, seed, ramp=STONE, size=(4, 9), tone=2, shape=None):
    """Broken pieces that lie on one another, the ones at the back first."""
    r = random.Random(seed); shape = shape or (lambda u: math.sqrt(max(0, 1-u*u))); mid = (x0+x1)/2; half = (x1-x0)/2; todo = []
    for _ in range(int((x1-x0)*tall/14)):
        x = r.uniform(x0, x1); h = shape((x-mid)/half)*tall; todo.append((r.uniform(0, max(0, h-2)), x, r.randint(*size)))
    for up, x, w in sorted(todo, reverse=True):
        h = max(3, int(w*r.uniform(.45, .7))); a = Stone(w+1, h+1, int(np.clip(round(tone+r.uniform(-.9, .9)+(x-mid)/half*.4), 1, 3)), r.random(), 1).a; lean = r.choice((-1, 0, 0, 1))
        for j in range(h+1):
            for i in range(w+1):
                X, Y = int(x-w/2)+i, int(base-up)-h+j+(lean*i)//4
                if Y < base and not (i == 0 and j == 0): dot(pic, X, Y, ramp[a[j, i]])
