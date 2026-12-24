#!/usr/bin/env python3
"""What the beast throws: a stick that spins, which can be parried, and a whirl of leaves and thorns, which can't. Colours are the front layer's: see beast.py."""
import math
import numpy as np
INK, FIRE, MID, LIT, DARK, WOOD, LEAF = range(1, 8)
SPINS, STICK_W, STICK_H = 8, 32, 28
TURNS, WHIRL_W, WHIRL_H = 4, 48, 46
def stick(k):
    """A forked branch, 24 pixels long, thick enough to see coming: light bark above, dark below, an ink outline, and two leaves on the fork. k: eighths of a turn."""
    n = 4; h, w = STICK_H*n, STICK_W*n; y, x = np.mgrid[0:h, 0:w]; x = (x+.5)/n-STICK_W/2; y = (y+.5)/n-STICK_H/2; a = 2*math.pi*k/SPINS; c, s = math.cos(a), math.sin(a); art = np.zeros((h, w), int)
    def rod(p, q, r0, r1):
        P, Q = [np.array((u*c-v*s, u*s+v*c)) for u, v in (p, q)]; d = Q-P; t = np.clip(((x-P[0])*d[0]+(y-P[1])*d[1])/(d@d), 0, 1); r = r0+(r1-r0)*t; return np.hypot(x-P[0]-d[0]*t, y-P[1]-d[1]*t), r, y-P[1]-d[1]*t
    parts = [((-12, 1), (0, -.6), 1.9, 2.1), ((0, -.6), (11.5, .8), 2.1, 1.3), ((3, 0), (8, -4.8), 1.4, .8), ((-6, .5), (-9.5, 4.2), 1.1, .7)]
    for out in (1, 0):
        for p, q, r0, r1 in parts:
            d, r, up = rod(p, q, r0, r1)
            if out: art[d < r+1.0] = INK
            else: art[d < r] = np.where(up < r*.2, MID, WOOD)[d < r]
    for px, py, t in ((9, -6.6, -40), (11, -2.8, 15)):
        px, py = px*c-py*s, px*s+py*c; t = math.radians(t)+a; u = (x-px)*math.cos(t)+(y-py)*math.sin(t); v = -(x-px)*math.sin(t)+(y-py)*math.cos(t); d = (u/3.2)**2+(v/1.7)**2
        art[(d < 1.9) & (art == 0)] = INK; art[d < 1] = LEAF
    out = np.zeros((STICK_H, STICK_W), int)
    for j in range(STICK_H):
        for i in range(STICK_W):
            q = art[j*n:j*n+n, i*n:i*n+n].ravel(); q = q[q > 0]
            if len(q) > n*n*.45: v = np.bincount(q, minlength=8); v[INK] = v[INK]*.8; out[j, i] = v.argmax()
    return out
def whirl(k):
    """A spinning column of leaves, torn grass and thorny stems, narrow at the ground and wide at the top. What is going round the back is dark. The orange stems are the sign that it can't be parried.
    k: quarters of the way to the next of three places round it that are alike, so four pictures are enough."""
    H, W = WHIRL_H, WHIRL_W; a = np.zeros((H, W), int); rng = np.random.RandomState(12); turn = 2*math.pi/3*k/TURNS
    def at(t, ang): r = 5+16.5*t**.8; return W/2+1.5*math.sin(t*4+1)+r*math.cos(ang), (1-t)*(H-7)+3-math.sin(ang)*r*-.17, math.sin(ang)       # t: 0 at the ground, 1 at the top. The last: above 0 is in front
    def dot(x, y, c):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < W and 0 <= y < H: a[y, x] = c
    def leaf(t, ang, n, colours):
        x, y, z = at(t, ang); x2, y2, _ = at(t, ang+.12); d = math.hypot(x2-x, y2-y)+1e-6; ux, uy = (x2-x)/d, (y2-y)/d; uy -= .35; m = max(.4, abs(math.sin(ang)))
        for ring in (1, 0):
            for i in np.arange(-n*m-ring, n*m+ring+.1, .5):
                w = (1.25+ring)*(1-(abs(i)/(n*m+ring+.6))**2)
                for j in np.arange(-w, w+.1, .5): dot(x+ux*i-uy*j, y+uy*i+ux*j, INK if ring else colours[0] if j < .35 else colours[1])
    def stem(t0, t1, a0, a1, front):                                                                    # it winds up round the outside, with thorns
        for i in range(150):
            q = i/149; t = t0+(t1-t0)*q; ang = a0+(a1-a0)*q; x, y, z = at(t, ang)
            if (z > 0) != front: continue
            thin = q < .12 or q > .88
            if front:
                dot(x, y+1, INK); dot(x, y, FIRE); (not thin) and dot(x, y-1, FIRE)
                if i % 15 == 7: dot(x, y-2, FIRE); dot(x+1, y-3, FIRE)
            else: dot(x, y, WOOD if i % 6 else INK); dot(x, y+1, INK)
    leaves = [(rng.uniform(.0, 1)**.75, rng.uniform(0, 2*math.pi/3), rng.uniform(2.0, 3.6), rng.randint(4)) for _ in range(20)]
    everywhere = [(t, (g+turn+i*2*math.pi/3) % (2*math.pi), n, c) for t, g, n, c in leaves for i in range(3)]; stems = [(.10, .62, turn+i*2*math.pi/3, turn+i*2*math.pi/3+2.5) for i in range(3)]+[(.62, .98, turn+1+i*2*math.pi/3, turn+1+i*2*math.pi/3+1.7) for i in range(3)]
    for i in range(3):                                                                                  # torn air: broken dark lines round the back
        for t in (.06, .22, .4, .58, .76, .92):
            for q in range(60):
                ang = turn+i*2*math.pi/3+t*9+q/60*1.5; x, y, z = at(t, ang)
                if z < .3: dot(x, y, DARK); (q % 3) and dot(x, y+1, INK)
    for t, g, n, c in everywhere:
        if math.sin(g) <= 0: leaf(t, g, n*.8, (WOOD, DARK))
    for q in stems: stem(*q, False)
    for t, g, n, c in sorted(everywhere):
        if math.sin(g) > 0: leaf(t, g, n, (LEAF, LEAF) if c < 3 else (LEAF, WOOD))
    for q in stems: stem(*q, True)
    return a
