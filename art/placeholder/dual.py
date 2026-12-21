"""Dithered dual playfield at 320x240: 7-colour front, with a 3-plane or a 2-plane back. Planning aid, not game code.
python3 dual.py"""
import itertools, os
import numpy as np
from PIL import Image, ImageDraw
import draw as d, layers as L

W, H, G, P, I = L.W, L.H, L.G, L.P, d.IDX
BAY = np.array([[0, 2], [3, 1]])                     # 2x2 pattern: 0, 1, 2 or 3 pixels in 4 take the second colour
WT = np.array([3, 4, 2])
def dist(a, b): return ((a.astype(float)-b)**2*WT).sum(-1)

def mixes(ids):
    """For every palette colour, the best plain or dithered match from the colours allowed."""
    c = d.RGB[ids].astype(float); out, err = [], []
    opts = [(i, i, 0) for i in range(len(ids))]+[(i, j, k) for i, j in itertools.permutations(range(len(ids)), 2) for k in (1, 2) if k == 1 or i < j]
    mix = np.array([c[i]+(c[j]-c[i])*k/4 for i, j, k in opts]); rough = np.array([dist(c[i], c[j])*.045 for i, j, k in opts])
    e = dist(mix[:, None], d.RGB.astype(float)[None])+rough[:, None]
    for v, b in enumerate(e.argmin(0)): i, j, k = opts[b]; out.append((ids[i], ids[j], k)); err.append(e[b, v])
    return out, np.array(err)
def choose(counts, n=7, keep=('ink',)):
    """Pick the n colours that best cover what is drawn, by swapping until nothing improves."""
    cur = [I[k] for k in keep]; use = [v for v in range(len(d.NAMES)) if counts[v] > 0]
    score = lambda s: (mixes(s)[1]*counts).sum()
    while len(cur) < n: cur.append(min((v for v in range(len(d.NAMES)) if v not in cur), key=lambda v: score(cur+[v])))
    best = score(cur); moved = True
    while moved:
        moved = False
        for p in range(len(keep), n):
            for v in use:
                if v in cur: continue
                t = cur[:p]+[v]+cur[p+1:]; s = score(t)
                if s < best-1e-6: cur, best, moved = t, s, True
    return cur
def dither(a, ids):
    m, _ = mixes(ids); lut = np.array(m); out = a.copy(); y, x = np.where(a >= 0); v = a[y, x]
    out[y, x] = np.where(BAY[y % 2, x % 2] < lut[v, 2], lut[v, 1], lut[v, 0]); return out
def count(*arrs):
    c = np.zeros(len(d.NAMES))
    for a, w in arrs: c += np.bincount(a[a >= 0], minlength=len(c))*w
    return c
def ramp(*stops):
    """One 12-bit colour per line. Neighbouring steps alternate line by line, which hides the bands."""
    ys = [y for y, _ in stops]; cs = np.array([[int(c, 16) for c in h] for _, h in stops], float)
    g = np.stack([np.interp(np.arange(H), ys, cs[:, i]) for i in range(3)], 1)
    return (np.floor(g+np.where(np.arange(H) % 2, .75, .25)[:, None]).clip(0, 15)*17).astype(np.uint8)

figs = {'bro': L.BR+[d.person('bro', **L.BRO['ward off'])], 'beast': list(L.BEAST.values())}
F = L.F1; y0, y1 = 62, G-5
fig_ids = choose(count(*[(f.a, 1) for f in figs['bro']], *[(f.a, 2.2) for f in figs['beast']], (F[y0:y1], .05)))
BANDS = [(0, y0, choose(count((F[:y0], 1)))), (y0, y1, fig_ids), (y1, H, choose(count((F[y1:], 1))))]
print('figure colours:', [d.NAMES[i] for i in fig_ids])
front = F.copy()
for a, b, ids in BANDS: front[a:b] = dither(F, ids)[a:b]
for group in figs.values():
    for f in group: f.a = dither(f.a, fig_ids)

SKY = ramp((0, '115'), (40, '325'), (75, '637'), (110, 'a47'), (142, 'd66'), (178, 'd85'), (239, 'd85'))
# 2-plane back: three registers, each rewritten by the copper as the picture goes down
NEAR, FAR = ramp((0, '325'), (120, '637'), (160, '647'), (211, '537')), ramp((0, 'ffa'), (74, 'ffa'), (105, 'fd8'), (136, 'fa7'), (137, '436'), (175, '547'), (211, '436'))
TREE = ramp((0, '213'), (110, '325'), (185, '325'), (211, '213'))
def regs2(b):
    """Which of the three copper registers each pixel uses, or -1 for sky."""
    reg = np.full(b.shape, -1); y, x = np.mgrid[:H, :b.shape[1]]
    for names, r in ((('sky2',), 0), (('far', 'fire2', 'skin2'), 1), (('hide1', 'hide0'), 2)):
        for n in names: reg[b == I[n]] = r
    chk = BAY[y % 2, x % 2]
    reg[(b == I['skin2']) & (chk < 1)] = 0                               # shaded side of the moon
    hill = (b == I['sky2']) & (y > 150); reg[hill & (chk < np.clip((y-150)//14, 0, 2))] = 1   # near hills fade into the far ones
    reg[(b == I['hide1']) & (y > 186) & (chk < 1)] = 1                   # lit tops of the bushes
    return reg
def back2(b):
    img = np.zeros((H, b.shape[1], 3), np.uint8); reg = regs2(b); y = np.mgrid[:H, :b.shape[1]][0]
    for r, c in enumerate((NEAR, FAR, TREE)): m = reg == r; img[m] = c[y[m]]
    return reg >= 0, img
def back3(b):
    """Seven registers: same idea, but every shape keeps a colour of its own."""
    y, x = np.mgrid[:H, :b.shape[1]]; chk = BAY[y % 2, x % 2]; img = np.zeros((H, b.shape[1], 3), np.uint8)
    R = {'sky2': NEAR, 'far': ramp((0, '436'), (150, '436'), (180, '547'), (211, '436')), 'hide1': TREE, 'hide0': ramp((0, '213'), (211, '213')),
         'fire2': ramp((0, 'ffb'), (80, 'ffb'), (136, 'fd8')), 'skin2': ramp((0, 'fb8'), (136, 'f96'))}
    for n, c in R.items(): m = b == I[n]; img[m] = c[y[m]]
    hill = (b == I['sky2']) & (y > 150) & (chk < np.clip((y-150)//14, 0, 2)); img[hill] = R['far'][y[hill]]
    m = (b == I['fire2']) & (chk < 1) & (y > 112); img[m] = R['skin2'][y[m]]
    return b >= 0, img
BK = {2: back2(L.B_half), 3: back3(L.B_half)}

def frame(planes, cam, pose):
    f = L.view(front, cam); step = int(cam/8) % 8
    if pose: d.put(f, L.BEAST['recoil'], 246, G+1, True); d.put(f, figs['bro'][8], 158, G+1); d.put(f, d.person('her', **L.HER['aim level']), 58, G+1)
    else: d.put(f, L.BEAST['prowl'], 52, G+1-(step % 4 == 1)*2); d.put(f, L.BR[(step+3) % 8], 168, G+1); d.put(f, L.HR[step], 246, G+1)
    img = np.repeat(SKY[:, None], W, 1).copy(); m, c = BK[planes]; s = -int(cam/2)
    m, c = np.roll(m, s, 1)[:, :W], np.roll(c, s, 1)[:, :W]; img[m] = c[m]
    m = f >= 0; img[m] = d.RGB[f[m]]; return Image.fromarray(img)

if __name__ == '__main__':
    names = {3: 'D. Dithered, back layer of 7 colours (3 planes)', 2: 'E. Dithered, back layer of 3 colours (2 planes)'}
    raw = {k: frame(k, 0, True) for k in (3, 2)}; big = {k: v.resize((W*6, H*7), Image.NEAREST).resize((W*3, H*7//2), Image.BOX) for k, v in raw.items()}
    for k in raw: print(names[k], '| colours on screen:', len(np.unique(np.array(raw[k]).reshape(-1, 3), axis=0)))
    h = H*7//2; s = Image.new('RGB', (W*3, (h+36)*2), (70, 70, 74)); dr = ImageDraw.Draw(s)
    for i, k in enumerate((3, 2)): s.paste(big[k], (0, i*(h+36)+36)); dr.text((8, i*(h+36)+3), names[k], fill='white', font_size=24)
    s.save(os.path.join(d.OUT, 'dual-still.png')); out = []
    for cam in range(0, P, 4):
        s = Image.new('RGB', (W*2, H*4+48), (70, 70, 74)); dr = ImageDraw.Draw(s)
        for i, k in enumerate((3, 2)): s.paste(frame(k, cam, False).resize((W*2, H*2), Image.NEAREST), (0, i*(H*2+24)+24)); dr.text((6, i*(H*2+24)+2), names[k], fill='white', font_size=16)
        out.append(s)
    pal = out[0].quantize(256, dither=Image.Dither.NONE); out = [o.quantize(palette=pal, dither=Image.Dither.NONE) for o in out]
    out[0].save(os.path.join(d.OUT, 'dual-scroll.gif'), save_all=True, append_images=out[1:], duration=30, loop=0)
