#!/usr/bin/env python3
"""Her younger brother, in the five colours that he and the beast share on every stage. The flame is left out: it is a sprite."""
from spirit import *
TAN = MID; SHIRT = [WOOD, TAN, OWN, OWN]; FARSHIRT = [WOOD, WOOD, TAN]; VEST = [INK, DARK, DARK, WOOD]; LEGS = [INK, WOOD, WOOD, TAN]; FARLEGS = [INK, INK, WOOD]; BOOT = [INK, INK, DARK]
HEAD = """
..wwwww..
.wwwtwww.
wwwwwtww.
wwwwttttw
kwwtttttt
kwwttktt.
.wdtttttt
..ddtttt.
...dtdd..
""".strip().split('\n')
KEY = {'w': WOOD, 't': TAN, 'k': INK, 'd': DARK, 'o': OWN}
def swing(o, a, b, l1, l2): j = o+P(math.sin(math.radians(a))*l1, math.cos(math.radians(a))*l1); return j, j+P(math.sin(math.radians(b))*l2, math.cos(math.radians(b))*l2)
def lad(thigh=(8, -8), flex=(5, 5), lean=3, near=(-12, 12), far=(48, 108), drop=0, tail=0):
    """Angles: 0 is straight down, ahead is positive. The torch is in the far hand. Gives the picture and where the flame goes."""
    s = Pic(); ls = [swing(P(0, 0), t, t-f, 10.2, 10.2) for t, f in zip(thigh, flex)]; hip = P(0, -max(l[1][1] for l in ls)-1.6-drop); up = lambda n: hip+P(math.sin(math.radians(lean))*n, -math.cos(math.radians(lean))*n)
    sh, neck = up(12.6), up(15); hd = up(18.6)+P(.6+lean*.03, 0); D = dict(fur=.1)
    e, h = swing(sh+P(1.4, .3), *far, 7, 6.6); tip = h+pol(-68, 8.5); s.body([([h+pol(112, 3.5), tip], [.8, .9])], [WOOD, WOOD, TAN], .2, 0, rim=False); s.body([([sh+P(1.4, .3), e], [2.1, 1.7])], FARSHIRT, .5, 0, rim=False); s.body([([e, h], [1.7, 1.3])], FARSHIRT, .5, .1, rim=False); s.body([([h, h+P(.6, 0)], [1.4, 1.3])], [WOOD, TAN], .3, .1, rim=False)
    for i in (1, 0):
        k, f = hip+ls[i][0], hip+ls[i][1]; R = LEGS if i == 0 else FARLEGS; s.body([([hip+P(.4 if i else -.4, 0), k, f], [3.0, 2.3, 1.6])], R, .6, .04, rim=False, shadow=.2); s.body([([k+(f-k)*.55, f], [1.9, 1.7]), ([f+P(-.6, .4), f+P(2.8, .7)], [1.6, 1.1])], BOOT, .4, .1, rim=False, shadow=0)
    s.body([([hip+P(0, 1.5), hip+P(-.6-tail, 4.2)], [3.3, 2.9])], SHIRT[:3], .6, -.1, rim=False)                 # the shirt hangs out below his vest
    s.body([([hip+P(0, -.5), up(6), sh], [2.8, 2.9, 3.3])], VEST, .8, .06, rim=False); s.body([([hip+P(-2.6, .2), hip+P(2.6, .2)], [.75, .75])], [WOOD], .2, 0, shadow=0, rim=False)
    s.body([([sh+P(1.6, -1.2), up(8)+P(2.4, 0)], [.9, .5])], [TAN, OWN], .2, .2, shadow=0, rim=False); s.body([([sh, neck], [1.7, 1.6])], [WOOD, TAN], .3, 0, rim=False)
    x0, y0 = hd+P(-4, -5); [s.dots.append((P(x0+i, y0+j), KEY[c])) for j, row in enumerate(HEAD) for i, c in enumerate(row) if c != '.']
    e, h = swing(sh+P(-1, .5), *near, 7, 6.6); s.body([([sh+P(-1, .5), e], [2.3, 1.8])], SHIRT, .5, .05, rim=False, shadow=.35); s.body([([e, h], [1.8, 1.4])], SHIRT, .5, .05, rim=False, shadow=.2); s.body([([h, h+P(.4, .6)], [1.4, 1.3])], [WOOD, TAN, TAN], .3, .15, rim=False)
    return s.done(0), tip
def run(i, n=8):
    ph = 2*math.pi*i/n; w = math.sin(ph); th = [40*math.sin(ph+o)+10 for o in (0, math.pi)]; fx = [14+76*max(0, math.cos(ph+o)) for o in (0, math.pi)]
    return lad(th, fx, 15, (-44*w-6, -44*w+58), (66+9*w, 122), 1.6*abs(math.cos(ph)), 1.4)
POSES = {'idle': dict(), 'ward': dict(thigh=(30, -32), flex=(34, 8), lean=-8, near=(-34, 4), far=(86, 100)), 'cower': dict(thigh=(40, -10), flex=(62, 40), lean=14, near=(30, 110), far=(70, 130))}
