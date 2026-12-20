"""Compare three ways to use the display at 320x240: 32 colours, 16 colours plus copper, and two layers. Planning aid, not game code.
python3 layers.py"""
import os, random
import numpy as np
from PIL import Image, ImageDraw
import draw as d

W, H, G, P = 320, 240, 212, 480     # screen, ground line, distance before the scenery repeats
I = d.IDX
SKY = ['sky0', 'hide1', 'sky2', 'sky3', 'sky4', 'skin1']
# dual playfield: 7 front colours in each band of the screen (the copper can reload them)
BANDS = [(0, 62, ['ink', 'leaf0', 'leaf1', 'hide0', 'hide2']),
         (62, G-5, ['ink', 'hide1', 'hide3', 'bone1', 'leaf1', 'wood1', 'fire1']),
         (G-5, H, ['ink', 'leaf0', 'leaf1', 'leaf2', 'leaf3', 'wood0', 'wood1'])]

def wob(rng, n, amp, step):
    k = [rng.uniform(-amp, amp) for _ in range(n//step)]; k.append(k[0])
    return [k[i//step]+(k[i//step+1]-k[i//step])*(i % step)/step for i in range(n)]
def trunk(a, rng, X, wd, c, rim):
    l, r = d.wobble(rng, H, 1.6, 14), d.wobble(rng, H, 1.6, 11)
    for Y in range(G+3):
        fl = max(0, (Y-G+26)/26)**2*wd*.45; p, q = int(X-wd/2+l[Y]-fl), int(X+wd/2+r[Y]+fl)
        for i in range(p, q): a[Y, i % a.shape[1]] = I[rim] if i >= q-2 else I[c]
def blobs(a, rng, n, ys, rs, ramp):
    w = a.shape[1]; f = d.Fig(w, H, 0, 0)
    for _ in range(n):
        x, y, r1, r2 = rng.uniform(0, w), rng.uniform(*ys), rng.uniform(*rs), rng.uniform(*rs)*.6
        for k in (-w, 0, w): f.part([('ell', x+k, y, r1, r2)], ramp, 2, bias=-.12, edge=False)
    a[f.a >= 0] = f.a[f.a >= 0]
def back(w, n=1):
    rng = random.Random(5); a = np.full((H, w), -1); y, x = np.mgrid[:H, :w]
    a[(x-170)**2+(y-104)**2 < 900] = I['skin2']; a[((x-170)**2+(y-104)**2 < 900) & ((x-164)**2+(y-99)**2 < 729)] = I['fire2']
    for base, amp, step, c in ((142, 16, 40, 'sky2'), (164, 10, 24, 'far')):
        v = wob(rng, w, amp, step)
        for X in range(w): a[int(base+v[X]):, X] = I[c]
    for X in range(20, w, 48): trunk(a, rng, X+rng.uniform(-9, 9), rng.uniform(5, 8), 'hide1', 'sky2')
    blobs(a, rng, 20, (188, 208), (10, 22), d.R('hide0', 'hide1'))
    return a
def front():
    rng = random.Random(7); a = np.full((H, P), -1)
    for X, w in ((40, 26), (170, 20), (300, 24), (405, 20)): trunk(a, rng, X, w, 'hide0', 'hide2')
    blobs(a, rng, 70, (-10, 22), (16, 32), d.R('ink', 'leaf0', 'leaf0', 'leaf1'))
    top = wob(rng, P, 2, 16)
    for X in range(P):
        g = int(G+top[X]*.6)
        for Y in range(g, H):
            t = Y-g; a[Y, X] = I['leaf2'] if t < 1 else I['leaf1'] if t < 4+(X*7 % 3) else I['leaf0'] if t < 8+(X*5 % 4) else I['wood0']
        if rng.random() < .5:
            for k in range(rng.randint(1, 4)): a[g-k, X] = I['leaf2' if k < 2 else 'leaf3']
    for _ in range(60):
        X, Y = rng.randint(2, P-8), rng.randint(G+13, H-3); a[Y, X:X+rng.randint(2, 5)] = I['wood1']
    return a
def gradient():
    c = np.array([d.RGB[I[n]] for n in SKY], float); t = np.linspace(0, len(SKY)-1.001, 178); lo = t.astype(int)
    g = c[lo]+(c[lo+1]-c[lo])*(t-lo)[:, None]; g = np.vstack([g, np.repeat(g[-1:], H-178, 0)])
    return (np.round(g/17)*17).astype(np.uint8)          # 12-bit colours, one per line
def reduce(a):
    out = a.copy()
    for y0, y1, names in BANDS:
        ids = np.array([I[n] for n in names]); c = d.RGB[ids].astype(int)
        for v in np.unique(a[y0:y1]):
            if v >= 0: m = a[y0:y1] == v; out[y0:y1][m] = ids[((c-d.RGB[v].astype(int))**2*[3, 4, 2]).sum(1).argmin()]
    return out
FIXED = ['ink', 'hide1', 'hide2', 'hide3', 'bone1', 'bone2', 'wood1', 'leaf1', 'leaf2', 'skin1', 'fire1']
def ramp(*stops):
    """One 12-bit colour per line, from (line, colour) stops."""
    ys = [y for y, _ in stops]; cs = np.array([[int(c, 16)*17 for c in h] for _, h in stops], float)
    g = np.stack([np.interp(np.arange(H), ys, cs[:, i]) for i in range(3)], 1); return (np.round(g/17)*17).astype(np.uint8)
# four scenery registers the copper rewrites every line; a register is reused for something else lower down
REG = {'a': ramp((0, '021'), (40, '143'), (62, '132'), (63, 'ffb'), (100, 'fd7'), (136, 'f84'), (152, '84a'), (190, '539'), (207, '427'), (208, '253'), (222, '421'), (239, '210')),
       'b': ramp((0, '637'), (120, '849'), (150, 'a4a'), (190, '637'), (207, '436'), (215, '532'), (239, '321')),
       'c': ramp((0, '214'), (90, '327'), (150, '539'), (185, '436'), (207, '214')),
       'd': ramp((0, '102'), (90, '213'), (150, '325'), (207, '102'))}
USE_F = {'hide0': 'd', 'leaf0': 'a', 'wood0': 'a', 'wood1': 'b'}                    # front scenery
USE_B = {'fire2': 'a', 'skin2': 'a', 'sky2': 'b', 'far': 'a', 'hide1': 'c', 'hide0': 'd'}  # back scenery
def copper_scene(img, a, use):
    for v in np.unique(a[a >= 0]):
        n = d.NAMES[v]; yy, xx = np.where(a == v)
        img[yy, xx] = REG[use[n]][yy] if n in use else near(v, FIXED)
def near(v, names):
    c = np.array([d.RGB[I[n]] for n in names]).astype(int); return c[((c-d.RGB[v].astype(int))**2*[3, 4, 2]).sum(1).argmin()]
def view(layer, cam): return np.roll(layer, -int(cam), 1)[:, :W].copy()

F1, B_full, B_half, SKYG = front(), back(P), np.tile(back(P//2), 2), gradient()
HR = [d.run('her', i) for i in range(8)]; BR = [d.run('bro', i) for i in range(8)]
BEAST = {k: d.beast(k) for k in ('prowl', 'recoil')}; HER = dict(d.HER); BRO = dict(d.BRO)

def frame(mode, cam, pose=None):
    dual = mode == 2; scene = None
    f = view(F1, cam); b = view(B_half, cam/2) if dual else view(B_full, cam)
    step = int(cam/8) % 8
    if mode == 1: scene, f = f, np.full((H, W), -1)
    if pose: d.put(f, BEAST['recoil'], 246, G+1, True); d.put(f, d.person('bro', **BRO['ward off']), 158, G+1)
    else: d.put(f, BEAST['prowl'], 52, G+1-(step % 4 == 1)*2); d.put(f, BR[(step+3) % 8], 168, G+1)
    if dual: f = reduce(f)
    if mode == 1: f = np.where(f >= 0, np.array([I[min(FIXED, key=lambda n: ((d.RGB[I[n]].astype(int)-d.RGB[v].astype(int))**2*[3, 4, 2]).sum())] for v in range(len(d.NAMES))])[f], f)
    d.put(f, d.person('her', **HER['aim level']) if pose else HR[step], 58 if pose else 246, G+1)   # sprites: own colours
    img = np.repeat(SKYG[:, None], W, 1).copy()
    if mode == 1: copper_scene(img, b, USE_B); copper_scene(img, scene, USE_F); b = f
    for a in (b, f): m = a >= 0; img[m] = d.RGB[a[m]]
    return Image.fromarray(img)

if __name__ == '__main__':
    names = ['A. One layer, 32 colours', 'B. One layer, 16 colours + copper (heroine is sprites)', 'C. Two layers, 7 colours front + 8 back (heroine is sprites)']
    raw = [frame(k, 0, True) for k in range(3)]
    for n, im in zip(names, raw): print(n, '| colours on screen:', len(np.unique(np.array(im).reshape(-1, 3), axis=0)))
    ims = [im.resize((W*6, H*7), Image.NEAREST).resize((W*3, H*7//2), Image.BOX) for im in raw]
    s = Image.new('RGB', (W*3, (ims[0].height+36)*3), (70, 70, 74)); dr = ImageDraw.Draw(s)
    for i, im in enumerate(ims): s.paste(im, (0, i*(im.height+36)+36)); dr.text((8, i*(im.height+36)+3), names[i], fill='white', font_size=24)
    s.save(os.path.join(d.OUT, 'layers-still.png'))
    out = []
    for cam in range(0, P, 4):
        s = Image.new('RGB', (W*2, H*4+48), (70, 70, 74)); dr = ImageDraw.Draw(s)
        for i in (0, 1): s.paste(frame(i+1, cam).resize((W*2, H*2), Image.NEAREST), (0, i*(H*2+24)+24)); dr.text((6, i*(H*2+24)+2), names[i+1], fill='white', font_size=16)
        out.append(s)
    pal = out[0].quantize(256, dither=Image.Dither.NONE); out = [o.quantize(palette=pal, dither=Image.Dither.NONE) for o in out]
    out[0].save(os.path.join(d.OUT, 'layers-scroll.gif'), save_all=True, append_images=out[1:], duration=30, loop=0)
    if 'CHECK' in os.environ: out[30].convert('RGB').save(os.environ['CHECK'], 'PNG')
