#!/usr/bin/env python3
"""The fog under the beast's racing skull, for four sprites side by side: 64 pixels wide, 16 pictures that go round, three shades.
It is a chain of swirls. Each is born under the open jaw, where the fog is highest, curls over, rolls back into the low tail and thins out into dots. After 16 pictures each is where the one before it was, so the loop has no seam, and nothing appears or vanishes at once.
What is seen of the wave is layers of thicker and thinner air that come in at the front. Each point is traced back through the swirls, to see which layer it came from.
python3 fog.py OUT.png      (all the pictures, against stone and water)"""
import math
import numpy as np
PICS, HIGH, WIDE = 16, 44, 64
CREST, PEAK, TAIL, LOW = 51., 21, 30., 6                                     # the column where the fog is highest, and about how high. How soon it falls off behind, and to what height
STEP, TURN = 19., .42                                                         # how far apart the swirls are, which is also how far they roll in one round, and how fast they turn
SIZE, UP, GROWS = 8., 12.5, 7.                                               # of a swirl: how wide, how high its middle is, of 24, and how far it goes until it has its full strength
LAYERS = (0, 5.5, .70), (7.8, 15.5, 1.08), (18.5, 21.5, .42)                  # from, to, and how thick
SHADES = 0x435, 0x879, 0xccd                                                  # thin, thicker, thick
FRONT = 55                                                                   # the column that is 12 pixels ahead of the middle of the skull's picture
FINE = 2; X, Y = np.meshgrid((np.arange(WIDE*FINE)+.5)/FINE, (np.arange(HIGH*FINE)+.5)/FINE)
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])/16+1/32
def coarse(a): return a.reshape(HIGH, FINE, WIDE, FINE).mean((1, 3))
def top(x):
    """How high it is: steep in front, with a long tail."""
    back = np.exp(-np.maximum(0, CREST-x)/TAIL); return np.where(x > CREST, PEAK*np.exp(-((x-CREST)/6.)**2), PEAK*back+LOW*(1-back))+3
def air(k, rounds=3.4, dt=.5):
    """How thick it is at each point of picture k. The sum is done in a space where the top is level, at 24."""
    x, h = X.copy(), Y/top(X)*24
    for i in range(int(rounds*PICS/dt)):
        now = ((k-(i+.5)*dt)/PICS) % 1; u = np.full_like(x, -STEP/PICS); v = np.zeros_like(x)
        for n in range(6):
            age = now+n; cx = CREST+9-STEP*age; w = TURN*(1-math.exp(-(age*STEP/GROWS)**2))/(1+math.exp((5-cx)/3)); r = SIZE*(.75+.25*min(1, age*1.5))
            for up, s in ((UP, 1), (-UP, -1)): dx = x-cx; dh = h-up; f = s*w*np.exp(-(dx*dx+dh*dh)/(r*r)); u -= f*dh; v += f*dx           # each has a mirror image below, which keeps the air out of the ground
        x = x-dt*u; h = h-dt*v
    return coarse(sum(g/(1+np.exp((lo-h)/.95))/(1+np.exp((h-hi)/.95)) for lo, hi, g in LAYERS))
def feather(a):
    b = np.pad(a, 2, mode='edge')
    for axis in (0, 1): b = sum(w/12*np.roll(b, i-2, axis) for i, w in enumerate((1, 3, 4, 3, 1)))
    return a*.55+b[2:-2, 2:-2]*.45
def picture(k):
    """Rows from the ground up. 0 is nothing, then the shades. The skull goes to the right."""
    h, x = np.arange(HIGH)[:, None], np.arange(WIDE); b = BAYER[h % 4, x % 4]; edge = np.minimum(1, np.maximum(0, (CREST+13-x)/6))*np.minimum(1, (x+3)/18)
    a = feather(air(k))*(1-.42*np.clip((x-CREST)/8, 0, 1))                                             # thinner down the front, where a layer would be drawn out into a line
    a = a*(.35+.65*edge)*np.clip(1.3-.35*h/top(x), 0, 1)*(edge > 0); a = np.maximum(a, .10*edge*(h < top(x)*.85))
    q = a+(b-.5)*.26; o = np.select([q > .74, q > .55, q > .38], [3, 2, 1], 0); return np.where((o == 0) & ((a-.05)*1.8 > b), 1, o)
def pictures(): return [picture(k) for k in range(PICS)]
if __name__ == '__main__':
    import sys; from PIL import Image
    im = np.zeros((2*HIGH+2, 8*WIDE+7, 3), np.uint8); im[:] = 20
    for k, a in enumerate(pictures()):
        y, x = k//8*(HIGH+2), k % 8*(WIDE+1); q = im[y:y+HIGH, x:x+WIDE]; q[:, :20] = 17, 0, 34; q[:, 20:] = 102, 85, 102
        for v, c in enumerate(SHADES, 1): q[a[::-1] == v] = [(c >> s & 15)*17 for s in (8, 4, 0)]
    Image.fromarray(im).resize((im.shape[1]*3, im.shape[0]*3), 0).save(sys.argv[1])
