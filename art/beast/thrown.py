#!/usr/bin/env python3
"""What the beast throws: three shards of wood, which can be parried, and a whirl of wind, leaves and thorns, which can't. Shaded like the beast, with no outlines. Colours are the front layer's: see beast.py."""
import math
import numpy as np
from beast import Pic, P, tex, BAYER, S, W, H, OX, OY
INK, FIRE, MID, LIT, DARK, WOOD, LEAF = range(1, 8)
WAYS, STICK_W, STICK_H = 6, 32, 32; PITCH = (27, 0, -27)                                   # rising, level and falling, and then the same going left. Most throws are level or at about 16 degrees, and a few at 40 or more
TURNS, WHIRL_W, WHIRL_H = 4, 48, 46
def pick(tone, ramp, x, y, soft):
    """A stipple between the colours of a ramp."""
    z = np.clip(tone, 0, .999)*len(ramp)-.5; lo = np.floor(z); fr = np.clip((z-lo-.5)/soft+.5, 0, 1); return np.array(ramp)[np.clip(lo+(fr > BAYER[y % 4, x % 4]), 0, len(ramp)-1).astype(int)]
def shards(s, at, ang, size=1., spread=1., ramp=(INK, DARK, WOOD, WOOD, MID, MID)):
    """Three thin points close together, in a Pic. ang: how far up they point. The beast holds them like this too."""
    c, n = math.cos(math.radians(ang)), math.sin(math.radians(ang)); turn = lambda x, y: at+P(x*c+y*n, -x*n+y*c)*size
    for x, y, l, r, seed in ((-4, -5.6, 11, 2.0, 3), (-6, 5.4, 9.5, 1.9, 4), (2, 0, 13.8, 2.5, 6)):
        y *= spread; s.body([([turn(x-l, y+.5), turn(x-l*.4, y), turn(x+l, y*.75)], [.7*size, r*size, .25])], list(ramp), .45, .03, fur=.5, grain=(8, .8), seed=seed, shadow=.1)
def stick(k):
    """The shards in the air. Light along whatever faces up."""
    s = Pic(1.); shards(s, P(0, -40), PITCH[k % 3]); f = lambda a: a.reshape(H, S, W, S).mean((1, 3)); y, x = np.mgrid[0:H, 0:W]
    on = s.mat > 0; cov = f(on.astype(float)); full = cov > .42; t = f(np.where(on, s.tone, 0))/np.maximum(cov, 1e-6); a = np.where(full, pick(t, s.ramps[1], x, y, .8), 0)
    up = np.zeros_like(full); up[1:] = full[:-1]; a[full & ~up & (tex(x/3.1, y/5, 7) < .8)] = MID
    a = a[OY-40-STICK_H//2:OY-40+STICK_H//2, OX-STICK_W//2:OX+STICK_W//2]; return a[:, ::-1] if k > 2 else a

_noise = np.random.RandomState(21).rand(64, 64)
def ring(q, v, n):
    """Smooth noise that joins up: q goes from 0 to 1 round a third of the whirl, in n steps."""
    q = (q % 1)*n; v = v+9.7; i, j = np.floor(q).astype(int), np.floor(v).astype(int); f, g = q-i, v-j; f = f*f*(3-2*f); g = g*g*(3-2*g); at = lambda a, b: _noise[(i+a) % n+9, (j+b) % 64]
    return (at(0, 0)*(1-f)+at(1, 0)*f)*(1-g)+(at(0, 1)*(1-f)+at(1, 1)*f)*g
class Sheet:
    """Shapes with a tone and a material, drawn four times as big. Later ones cover earlier ones."""
    def __init__(s): s.y, s.x = (np.mgrid[0:WHIRL_H*4, 0:WHIRL_W*4]+.5)/4; s.tone = np.zeros(s.x.shape); s.mat = np.zeros(s.x.shape, int)
    def leaf(s, x, y, ux, uy, n, wide, tone, mat):
        X, Y = s.x-x, s.y-y; e = (X*ux+Y*uy)/n; w = (-X*uy+Y*ux)*(1 if ux >= 0 else -1)/wide; q = (abs(e) < 1) & (abs(w) < 1-abs(e)**1.6); s.tone[q] = (tone-.22*w)[q]; s.mat[q] = mat
    def rod(s, p, q, r, tone, mat, shade=0):
        X, Y = s.x-p[0], s.y-p[1]; dx, dy = q[0]-p[0], q[1]-p[1]; t = np.clip((X*dx+Y*dy)/(dx*dx+dy*dy+1e-6), 0, 1); ex, ey = X-dx*t, Y-dy*t; d = np.hypot(ex, ey); m = d < r
        if shade: s.tone[(d < r+1.1) & (ey > 0) & ~m] -= shade
        s.tone[m] = (tone-.30*ey/r)[m]; s.mat[m] = mat
    def thorn(s, x, y, ux, uy, n, tone, mat): X, Y = s.x-x, s.y-y; e = X*ux+Y*uy; q = (e > -.3) & (e < n) & (abs(-X*uy+Y*ux) < .75*(1-e/n)+.2); s.tone[q] = tone; s.mat[q] = mat
    def done(s, ramps, favour):
        f = lambda a: a.reshape(WHIRL_H, 4, WHIRL_W, 4).mean((1, 3)); on = s.mat > 0; cov = f(on*1.); t = f(np.where(on, s.tone, 0))/np.maximum(cov, 1e-6); y, x = np.mgrid[0:WHIRL_H, 0:WHIRL_W]; a = np.zeros((WHIRL_H, WHIRL_W), int)
        m = np.stack([f((s.mat == j)*(1.6 if j == favour else 1. if j else 0.)) for j in range(len(ramps)+1)]).argmax(0)
        for j, r in enumerate(ramps): q = (cov > .42) & (m == j+1); a[q] = pick(t, r, x, y, .7)[q]
        return a
GLOOM, LEAVES, BEHIND, WIND, THORNS = range(1, 6)
def whirl(k):
    """A cold wind with leaves in it, narrow at the ground and wide at the top. Bright at the front and right, brown to the left, purple and black round the back. The orange stems are the sign that it can't be parried.
    k: quarters of the way to the next of three places round it that are alike, so four pictures are enough."""
    s = Sheet(); rng = np.random.RandomState(12); third = 2*math.pi/3; turn = third*k/TURNS
    R = lambda t: 4.5+16.5*t**.8; C = lambda t: WHIRL_W/2+1.5*math.sin(t*4+1)
    def at(t, g): return C(t)+R(t)*math.cos(g), (1-t)*(WHIRL_H-7)+3.5+math.sin(g)*R(t)*.17, math.sin(g)      # t: 0 at the ground, 1 at the top. The last: above 0 is in front
    def wind(t0, rise, g0, long, n): return [[at(t0+rise*j/n, g0+turn+i*third+long*j/n) for j in range(n+1)] for i in range(3)]
    T = np.clip(1-(s.y-3)/(WHIRL_H-6), 0, 1); q = (s.x-(WHIRL_W/2+1.5*np.sin(T*4+1)))/R(T); band = ring((np.arccos(np.clip(q, -1, 1))-turn+T*5)/third, s.y/2.2, 5)
    core = (abs(q) < .86) & (s.y > 3) & (band-.45*abs(q)**3 > .34); s.tone[core] = (.30+.22*q+.6*(band-.5))[core]; s.mat[core] = GLOOM
    leaves = [(rng.uniform(0, 1)**.7, rng.uniform(0, third), rng.uniform(2.2, 4.), rng.uniform(1., 1.6), rng.uniform(-.13, .13), rng.uniform(.88, 1.16)) for _ in range(13)]
    leaves = sorted([(t, (g+turn+i*third) % (2*math.pi), *z) for t, g, *z in leaves for i in range(3)], key=lambda q: q[1]*7 % 1); under = len(leaves)*2//3
    air = [(rng.uniform(.05, .95), rng.uniform(0, third), rng.uniform(.8, 1.7), rng.uniform(.5, .9)) for _ in range(13)]
    def blow(some, back):
        for t, g, n, wide, tilt, out in some:
            x, y, z = at(t, g)
            if (z <= 0) != back: continue
            x2, y2, _ = at(t, g+.1); l = math.hypot(x2-x, y2-y)+1e-6; ux, uy = (x2-x)/l, (y2-y)/l-.38+tilt; l = math.hypot(ux, uy); right = math.cos(g)
            s.leaf(C(t)+(x-C(t))*out, y, ux/l, uy/l, n*(.55+.45*abs(z)), wide, .12+.1*right if back else .42+.26*z+.22*right+tilt, BEHIND if back else LEAVES)
    for back in (True, False):
        for t, g, long, wide in air:
            for p in wind(t, .05, g, long, 12):
                for j, (u, v) in enumerate(zip(p, p[1:])):
                    if (u[2] <= 0) == back: s.rod(u[:2], v[:2], wide*(.3+math.sin(math.pi*(j+.5)/12)), .25 if back else .50+.25*u[2]+.2*(u[0]-C(t))/R(t), WIND)
        blow(leaves[:under], back)
        for t, rise, g, long in ((.06, .50, .2, 2.6), (.50, .42, 1.3, 2.2)):                              # the stems, with thorns along the top
            for p in wind(t, rise, g, long, 22):
                for j, (u, v) in enumerate(zip(p, p[1:])):
                    if (u[2] <= 0) != back: continue
                    s.rod(u[:2], v[:2], .95*(.45+.6*math.sin(math.pi*(j+.5)/22)), .2 if back else .40+.45*u[2], BEHIND if back else THORNS, .2)
                    if not back and j % 4 == 2 and u[2] > .15: s.thorn(u[0], u[1]-.5, .45, -.9, 2.8, .8, THORNS)
        blow(leaves[under:], back)
    return s.done([[INK, DARK, DARK, LIT], [INK, DARK, WOOD, LEAF, LEAF, LEAF], [INK, DARK, WOOD], [DARK, DARK, LIT, LIT], [WOOD, WOOD, FIRE, FIRE]], THORNS)
