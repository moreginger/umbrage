#!/usr/bin/env python3
"""The title picture, for the Amiga's high resolution: 704x240, not interlaced, in 4 colours, from flight-at-dusk.jpg.

python3 title.py [folder]     writes title.png, one pixel for each of the Amiga's, and title-shown.png in the shape a television gives it.

It is a print in two tones. The two colours in between are only for pixels that are partly ink, so that edges are smooth and lines can be thinner than a pixel.
Colour 0 is the paper, so that the display's border continues it to the edges of the screen. An NTSC high resolution pixel is 3/7 as wide as it is high.
The hatching is cut into the full-size picture, before it is made smaller. All coordinates but W, H, FW, FH, FX and FY are those of flight-at-dusk.jpg."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H = 704, 240
FRAME = (22, 28, 1424, 1059)                                                    # the printed part, without the paper round it
FW, FH = 688, 217; FX, FY = (W-FW)//2, (H-FH)//2                                # where it goes: the right shape for 3/7
PAL = [(0xf, 0xd, 0xa), (1, 1, 1), (0xc, 0xb, 8), (9, 8, 6)]; LEVELS = np.array([1, 3, 2, 0])      # the colours by how much paper shows: none, 1/3, 2/3, all. In this order it packs best
KY = (FRAME[3]-FRAME[1])/FH                                                       # how many lines of the full-size picture make one here
# the sky, and what isn't sky inside it
SKY = [(24, 30), (1420, 30), (1420, 822), (500, 822), (500, 760), (600, 700), (420, 600), (60, 600), (24, 700)]
HORN = [(36, 330), (42, 170), (120, 70), (250, 40), (370, 80), (440, 170), (455, 260), (330, 260), (330, 215), (290, 160), (210, 135), (130, 165), (70, 240), (52, 330)]
BEAST = [(24, 1050), (24, 600), (66, 575), (72, 520), (96, 460), (128, 402), (156, 345), (180, 290), (235, 270), (262, 330), (280, 250), (330, 210), (440, 230), (500, 280), (640, 440), (640, 540), (560, 580), (630, 560), (820, 300), (1010, 228), (1050, 245), (1010, 310), (900, 350), (840, 400), (800, 540), (730, 650), (540, 750), (500, 822), (500, 1050)]
SHOULDER = [(186, 628), (385, 640), (400, 660), (350, 745), (418, 760), (418, 850), (380, 930), (150, 930), (186, 740), (150, 690)]

BANDAGE = [((933, 889), (962, 894)), ((928, 904), (952, 914))]                    # on his leg: the lines are too thin to survive, so these are thicker
GRASS = [((370, 934), (375, 940)), ((383, 927), (378, 939)), ((391, 930), (384, 940)), ((415, 946), (421, 953)), ((430, 939), (425, 952)), ((439, 942), (430, 953))]      # by the beast's foot: the same

def blur(a, r):
    n = int(r*3+1); k = np.exp(-np.arange(-n, n+1)**2/(2*r*r)); k /= k.sum(); a = np.asarray(a, np.float32)
    for axis in (0, 1): p = np.pad(a, [(n, n) if i == axis else (0, 0) for i in (0, 1)], 'edge'); a = sum(w*np.take(p, range(i, i+a.shape[axis]), axis) for i, w in enumerate(k))
    return a.astype(np.float32)
def area(shape, *polys):
    im = Image.new('L', (shape[1], shape[0])); d = ImageDraw.Draw(im)
    for p in polys: d.polygon(p, fill=255)
    return np.asarray(im) > 0
def spots(m, least, corners=0):
    """The connected parts of m that are smaller than least. corners: 1 if touching at a corner counts."""
    runs, up, rows = [], [], []
    def root(i):
        while up[i] != i: up[i] = up[up[i]]; i = up[i]
        return i
    for y in range(m.shape[0]):
        e = np.flatnonzero(np.diff(np.concatenate([[0], m[y].astype(np.int8), [0]]))); now = []
        for a, b in zip(e[::2], e[1::2]):
            i = len(runs); runs.append((y, a, b)); up.append(i); now.append(i)
            for j in rows:
                if runs[j][1] < b+corners and runs[j][2] > a-corners: up[root(j)] = root(i)
        rows = now
    size = np.zeros(len(runs), int)
    for i, (y, a, b) in enumerate(runs): size[root(i)] += b-a
    out = np.zeros(m.shape, bool)
    for i, (y, a, b) in enumerate(runs):
        if size[root(i)] < least: out[y, a:b] = 1
    return out
def small(a, resample=Image.BOX): return np.asarray(Image.fromarray(a.astype(np.float32)).resize((FW, FH), resample, box=FRAME))
def full(a, fill): out = np.full((H, W), fill, np.float32); out[FY:FY+FH, FX:FX+FW] = a; return out

def source():
    g = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flight-at-dusk.jpg')).convert('L')).astype(np.float32)
    m = blur(g, 1.3) > 112; dust = spots(m, 110); dust[800:855, 675:765] = 0; m &= ~dust      # but not the thin clouds over the sun
    m |= spots(~m, 40); im = Image.fromarray((m*255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for q in BANDAGE: d.line(q, 0, 4)
    for q in GRASS: d.line(q, 255, 3)
    return np.asarray(im) > 127
def grow(m, r): return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2*r+1))) > 0

def cuts(light, where, angle, apart, length, gap, wide, clear, seed, skip=lambda x, y: 0):
    """Cuts made with a gouge: rows of them, each a little off its line, bent, thicker where the blade goes in, and running out to a point.
    They keep clear of what is already cut. angle in degrees, the rest in pixels; skip: how likely one is left out."""
    r = np.random.RandomState(seed); h, w = light.shape; free = where & ~grow(light, clear); im = Image.new('L', (w*4, h*4)); d = ImageDraw.Draw(im); far = int(np.hypot(w, h)); o = -far
    ok = lambda p: 0 <= p[0] < w and 0 <= p[1] < h and free[int(p[1]), int(p[0])]
    while o < far:
        t = -far+r.uniform(0, 90); wave = r.uniform(0, 6.3)
        while t < far:
            n = float(np.clip(r.lognormal(np.log(length), .42), length*.4, length*2.3)); a = np.radians(angle+r.normal(0, 1.7)); u = np.array([np.cos(a), np.sin(a)]); v = np.array([-u[1], u[0]]); b = np.radians(angle)
            p = np.array([np.cos(b), np.sin(b)])*t+np.array([-np.sin(b), np.cos(b)])*(o+r.normal(0, apart*.15)+apart*.13*np.sin(t/170+wave))
            if not ok(p): t += 7; continue
            m = 0.
            while m < n and ok(p+u*m): m += 3
            if m < length*.38 or r.rand() < skip(*p): t += m+gap*.6; continue
            s = np.linspace(0, 1, 26); bow = r.normal(0, .016)*m; rough = np.convolve(r.normal(0, 1, 34), np.ones(4)/4, 'same')[4:30]; into = r.uniform(.06, .2); out = r.uniform(.35, .7); thick = wide*r.uniform(.72, 1.25)*min(1, .6+m/length*.4)
            half = thick/2*np.minimum(1, (s/into))**.6*np.minimum(1, (1-s)/out)**.75*(1+.22*rough)
            if r.rand() < .3: half = half[::-1]                                                  # some are cut from the other end
            mid = p+u*(s*m)[:, None]+v*(bow*4*s*(1-s)+.45*np.convolve(r.normal(0, 1, 34), np.ones(6)/3, 'same')[4:30])[:, None]
            if angle == 0: k = (mid[:, 1].mean()-FRAME[1])/KY; mid[:, 1] += (np.floor(k)+.5+r.normal(0, .1)-k)*KY      # along the middle of a line, or it would show as two faint ones
            q = np.concatenate([mid+v*half[:, None], (mid-v*half[:, None]*r.uniform(.8, 1.1))[::-1]]); d.polygon([tuple(c*4) for c in q], fill=255); t += m+gap*r.uniform(.5, 1.8)
        o += apart*r.uniform(.78, 1.25)
    return np.asarray(im.resize((w, h), Image.BOX)).astype(np.float32)/255

def convert():
    m = source(); s = m.shape; sky = area(s, SKY) & ~area(s, HORN) & ~area(s, BEAST)
    over = cuts(m, sky, 0, 37, 95, 44, 6.2, 15, 5); slope = cuts(m, area(s, SHOULDER), 128, 33, 62, 30, 5.4, 17, 8, lambda x, y: np.clip((y-740)/300, 0, .6))
    c = small(np.maximum(m, np.maximum(over, slope))); return LEVELS[np.clip(np.floor(full(c, 1.)*3+.5).astype(int), 0, 3)]
def picture(a, pal): p = Image.fromarray(a.astype(np.uint8), 'P'); p.putpalette([c*17 for q in pal for c in q]+[0]*(768-3*len(pal))); return p
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)); a = convert(); p = picture(a, PAL); p.save(os.path.join(out, 'title.png')); p.resize((W*3, H*7), 0).save(os.path.join(out, 'title-shown.png'))
    print(p.size, 'shares of paper, ink, 2/3 and 1/3:', np.round(np.bincount(a.ravel())/a.size, 3))
