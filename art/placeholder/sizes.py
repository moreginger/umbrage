"""Mock screens at several NTSC sizes, shown as on a TV. Planning aid, not game code.
Run after any change to draw.py:  python3 sizes.py"""
import inspect, os, random
import numpy as np
from PIL import Image, ImageDraw
import draw as d

TVW, TVH = 368, 241            # largest picture the hardware can show (NTSC)
PX, PY = 6, 7                  # an NTSC low-res pixel is about 6/7 as wide as it is tall
BELOW = 28                     # lines of earth under the ground line
SIZES = [(320, 200), (320, 224), (336, 224), (352, 240)]

def world():
    """draw.mock() redrawn at full TV size, without the canopy."""
    G = TVH - BELOW
    s = inspect.getsource(d.mock)
    for old, new in (('W,H,G=320,256,210', f'W,H,G={TVW},{TVH},{G}'),
                     ("blobs(rng,a,50,(-10,W+10),(-8,30),(16,34),R('ink','leaf0','leaf0','leaf1'))", 'pass'),
                     ('(34,88,141,176,262,306)', '(10,58,112,165,200,286,330)'),
                     ('((6,26),(112,20),(292,24))', '((30,26),(136,20),(316,24))'),
                     ('x-232', 'x-256'), ('x-226', 'x-250'), ('y-92', 'y-108'), ('y-87', 'y-103'),
                     (',246,G+1,True)', ',270,G+1,True)'), ('bro,158,', 'bro,182,'), ('her,58,', 'her,82,'),
                     ('a[173,108+i]', 'a[176,132+i]'), ('a[172:175,108]', 'a[175:178,132]'), ('a[173,124]', 'a[176,148]')):
        assert old in s, old
        s = s.replace(old, new)
    ns = dict(vars(d)); ns['blobs'] = blobs
    exec(s, ns); return ns['mock']()

def blobs(rng, a, n, xs, ys, rs, ramp):
    f = d.Fig(a.shape[1], a.shape[0], 0, 0)
    for _ in range(n):
        f.part([('ell', rng.uniform(*xs), rng.uniform(*ys), rng.uniform(*rs), rng.uniform(*rs)*.6)], ramp, 2, bias=-.12, edge=False)
    a[f.a >= 0] = f.a[f.a >= 0]

def screen(base, W, H):
    x, y = (TVW-W)//2, TVH-H
    a = base[y:, x:x+W].copy()
    top = np.zeros((TVH, TVW), int) - 1
    blobs(random.Random(11), top, 56, (-10, TVW+10), (-14, 20), (16, 32), d.R('ink', 'leaf0', 'leaf0', 'leaf1'))
    t = top[:H, x:x+W]; a[t >= 0] = t[t >= 0]
    return a

def tv(a, W, H):
    im = Image.new('RGB', (TVW*PX, TVH*PY), (0, 0, 0))
    p = Image.fromarray(d.RGB[a]).resize((W*PX, H*PY), Image.NEAREST)
    im.paste(p, ((TVW-W)//2*PX, (TVH-H)//2*PY))
    return im.resize((TVW*PX//2, TVH*PY//2), Image.BOX)

if __name__ == '__main__':
    base = world(); shots = []
    for W, H in SIZES:
        im = tv(screen(base, W, H), W, H)
        im.save(os.path.join(d.OUT, f'screen-{W}x{H}.png')); shots.append(im)
    w, h = shots[0].size; sheet = Image.new('RGB', (w*2+30, (h+46)*2), (70, 70, 74)); dr = ImageDraw.Draw(sheet)
    for i, (im, (W, H)) in enumerate(zip(shots, SIZES)):
        X, Y = i % 2*(w+30), i//2*(h+46); sheet.paste(im, (X, Y+36)); dr.text((X+8, Y+4), f'{W} x {H}', fill='white', font_size=26)
    sheet.save(os.path.join(d.OUT, 'screen-sizes.png'))
    # how the approved art looks on each system
    pair = d.row([d.person('her'), d.person('bro'), d.beast('prowl')])
    pim = d.image(pair).convert('RGB')
    a1 = pim.resize((pim.width*6, pim.height*6), Image.NEAREST); a2 = pim.resize((pim.width*6, pim.height*7), Image.NEAREST)
    s2 = Image.new('RGB', (a1.width, a1.height+a2.height+80), (70, 70, 74)); dr = ImageDraw.Draw(s2)
    dr.text((8, 4), 'As drawn and approved (square pixels)', fill='white', font_size=26); s2.paste(a1, (0, 40))
    dr.text((8, a1.height+44), 'Same art on an NTSC TV', fill='white', font_size=26); s2.paste(a2, (0, a1.height+80))
    s2.save(os.path.join(d.OUT, 'ntsc-shape.png'))
