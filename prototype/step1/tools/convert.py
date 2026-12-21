#!/usr/bin/env python3
"""Turns the placeholder art into data the Amiga program can include.
python3 convert.py OUTDIR      (writes *.bin, assets.h and preview.png)"""
import os, struct, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..')
sys.path.insert(0, os.path.join(ROOT, 'art/placeholder'))
import draw as d, layers as L, dual as D

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HGT = 256; GROUND = HGT-28; hdr = []; I = d.IDX
def write(name, data): open(os.path.join(OUT, name+'.bin'), 'wb').write(data); print(f'{name:10} {len(data):7} bytes')
def rgb4(c): return (int(c[0])//17) << 8 | (int(c[1])//17) << 4 | int(c[2])//17
def table(name, vals, ctype='UWORD'): hdr.append(f'static const {ctype} {name}[] = {{{",".join(map(str, vals))}}};')
def planes(a, n):
    """Rows of interleaved bitplanes. a holds colour numbers and its width is a multiple of 16."""
    return np.packbits(np.stack([(a >> p) & 1 for p in range(n)], 1).astype(np.uint8), axis=2).tobytes()

# ---- figures -------------------------------------------------------------
tip = []
d.flame = lambda f, p, *a, **k: tip.append(p)               # the flame is a sprite, so only note where it goes
def torch(f): t = tip[-1] if tip else (0, 0); tip.clear(); return f, t
HER = dict(d.HER); BRO = dict(d.BRO)
hero = [d.run('her', i) for i in range(8)]+[d.person('her', **HER[k]) for k in ('idle', 'jump', 'slide', 'aim level', 'aim up', 'strike', 'parry')]
bro = [torch(d.run('bro', i)) for i in range(8)]+[torch(d.person('bro', **BRO[k])) for k in ('idle', 'throw', 'ward off')]
beast = [d.beast('prowl', walk=i/8) for i in range(8)]+[d.beast(p) for p in ('prowl', 'swipe', 'recoil')]

# ---- one 7-colour palette for everything on the front layer --------------
L.H, L.G = HGT, GROUND
front = L.front()
front[-1:] = np.where(front[-1:] < 0, I['wood0'], front[-1:])
ids = D.choose(D.count(*[(f.a, 1) for f, _ in bro], *[(f.a, 1.6) for f in beast], (front, .06)), 7, ('ink', 'fire1'))    # fire1 is kept for the torch
print('front colours:', [d.NAMES[i] for i in ids])
code = np.zeros(len(d.NAMES)+1, int); code[ids] = np.arange(1, 8)           # -1 lands on the last entry: transparent
F = code[D.dither(front, ids)]
hdr.append('// colours 1 to 7: front layer'); table('pal_front', [rgb4(d.RGB[i]) for i in ids])

def figure(name, figs, keep=0):
    recs = []; blob = b''
    for f in figs:
        ys, xs = np.where(f.a >= 0); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1
        a = code[D.dither(f.a, ids)][y0:y1, x0:x1]; w = (x1-x0+15)//16
        a = np.pad(a, ((0, 0), (0, w*16-(x1-x0)))); recs.append((len(blob), w, y1-y0, x0-f.ox, y0-f.oy)); blob += planes(a, 3)
    write(name, blob); hdr.append(f'// offset, words wide, lines, left and top from the feet')
    hdr.append(f'static const struct Frame {name}_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
    hdr.append(f'enum {{ {name.upper()}_FRAMES={len(recs)}, {name.upper()}_BYTES={len(blob)}, {name.upper()}_MAXW={max(r[1] for r in recs)}, {name.upper()}_MAXH={max(r[2] for r in recs)} }};')
    return recs
figure('beast', beast); figure('brother', [f for f, _ in bro])
hdr.append(f'static const BYTE torch_tip[][2] = {{{",".join("{%d,%d}" % (round(t[0]), round(t[1])) for _, t in bro)}}};')

# ---- the heroine: 48 pixels wide, three pairs of sprites, 15 colours ------
used = np.unique([f.a for f in hero]); used = [v for v in used if v >= 0]; assert len(used) <= 15, len(used)
last = [I['hair2'], I['skin1'], I['bone2']]                                  # colours 13 to 15 are also the flame's
order = [v for v in used if v not in last]; order += [order[0]]*(12-len(order))+last
hc = np.zeros(len(d.NAMES)+1, int)
for i, v in reversed(list(enumerate(order))): hc[v] = i+1
table('pal_hero', [rgb4(d.RGB[i]) for i in order])
recs = []; blob = b''
for f in hero:
    ys, xs = np.where(f.a >= 0); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1; assert x1-x0 <= 48
    h = (y1-y0+3)//4*4; a = np.zeros((h, 48), int); a[h-(y1-y0):, :x1-x0] = hc[f.a[y0:y1, x0:x1]]      # padded at the top to a multiple of 4 lines
    recs.append((len(blob), 3, h, x0-f.ox, y1-h-f.oy))
    for s in range(6):                                                       # sprites 0 to 5: two bitplanes each, line by line
        c = a[:, s//2*16:s//2*16+16] >> (2*(s & 1))
        blob += np.packbits(np.stack([c & 1, c >> 1 & 1], 1).astype(np.uint8), axis=2).tobytes()
write('hero', blob)
hdr.append(f'static const struct Frame hero_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
hdr.append(f'enum {{ HERO_FRAMES={len(recs)}, HERO_BYTES={len(blob)}, HERO_MAXH={max(r[2] for r in recs)} }};')

# ---- flame, arrow and stone ----------------------------------------------
import importlib
draw2 = importlib.reload(d)                                                  # get the real flame() back
light, dark = max((i for i in range(7) if ids[i] != I['fire1']), key=lambda i: d.RGB[ids[i]].sum())+1, code[I['ink']]
blob = b''; FH = 16; recs = []
for lean, size in ((-30, 1.1), (-12, 1.3), (-34, 1.25), (-18, 1.0)):         # drawn into the front layer: see the README for why not a sprite
    f = draw2.Fig(16, FH, 7, 12); draw2.flame(f, (0, 0), size*1.15, lean)
    a = np.zeros((FH, 16), int); a[f.a >= 0] = code[I['fire1']]
    recs.append((len(blob), 1, FH, -7, -12)); blob += planes(a, 3)
write('flame', blob); hdr.append(f'static const struct Frame flame_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};'); hdr.append(f'enum {{ FLAME_FRAMES=4, FLAME_BYTES={len(blob)} }};')
light2, light = light, code[I['fire1']]
a = np.zeros((5, 32), int); a[2, 2:28] = light; a[1:4, 26] = light; a[2, 29] = light; a[1, 1:4] = light; a[3, 1:4] = light; a[1, 4:27:1] = 0
light = light2; s = np.zeros((6, 16), int); s[0, 2:5] = dark; s[1, 1:6] = light; s[2:4, 0:7] = light; s[3, 1:7:2] = dark; s[4, 1:6] = dark; s[5, 2:5] = dark
write('small', planes(a, 3)+planes(s, 3))
hdr.append(f'static const struct Frame small_frames[] = {{{{0,2,5,-16,-2}},{{{60},1,6,-3,-3}}}}; enum {{ SMALL_BYTES={96} }};')

# ---- forest: 16x16 tiles, map of 30 columns by 16 rows -------------------
def tiles(pic):
    uniq = {}; m = []
    for x in range(0, pic.shape[1], 16):
        for y in range(0, pic.shape[0], 16):
            t = planes(pic[y:y+16, x:x+16], 3); m.append(uniq.setdefault(t, len(uniq)))
    return b''.join(uniq), m
tb, m = tiles(F); n = len(tb)//96; print('forest tiles', n, 'of 256 allowed'); assert n <= 256
write('tiles', tb); write('map', struct.pack(f'>{len(m)}H', *[v*96 for v in m]))
hdr.append(f'enum {{ TILES={n}, MAP_COLS={F.shape[1]//16}, MAP_ROWS={HGT//16}, GROUND={GROUND} }};')

# ---- tower: ledges and walls, map of 22 columns by 30 rows ---------------
rng = np.random.default_rng(3); TW, TH = 352, 480; T = np.zeros((TH, TW), int)
cA, cB, cC = [code[I[k]] if code[I[k]] else 1 for k in ('ink', 'hide1', 'hide3')]
for y in range(0, TH, 16):                                                  # stone walls either side, 64 pixels wide, with dithered shading
    for x in range(-8 if y//16 % 2 else 0, TW, 32):
        for X in range(max(0, x), min(TW, x+32)):
            if not (X < 64 or X >= TW-64): continue
            for Y in range(y, y+16):
                edge = Y == y+15 or X == x+31; lit = Y == y or X == x
                T[Y, X] = cA if edge else cC if lit or ((X+Y) % 2 == 0 and Y < y+5) else cB
for k, y in enumerate(range(48, TH, 96)):                                   # a ledge every six tiles, on alternating sides
    x0, x1 = (64, 208) if k % 2 else (144, TW-64)
    T[y:y+12, x0:x1] = cB; T[y, x0:x1] = cC; T[y+1, x0:x1:2] = cC; T[y+11, x0:x1] = cA; T[y+2:y+11, x0:x1:16] = cA
T2 = T
tb, m = tiles(T2); print('tower tiles', len(tb)//96)
write('ttiles', tb); write('tmap', struct.pack(f'>{len(m)}H', *[v*96 for v in m]))
hdr.append(f'enum {{ TTILES={len(tb)//96}, TMAP_COLS={TW//16}, TMAP_ROWS={TH//16} }};')

# ---- back layer: 240 pixels wide and repeating, 2 bitplanes, three copper colours a line --
L.H, L.G = D.H, 212
b = L.back(240); reg = D.regs2(b)+1; reg = np.vstack([reg, np.repeat(reg[-2:], 8, 0)])
write('back', planes(reg, 2)); hdr.append(f'enum {{ BACK_H={reg.shape[0]} }};')
pad = lambda r: np.vstack([r, np.repeat(r[-1:], BH-240, 0)]); BH = reg.shape[0]
table('sky_table', [rgb4(c) for c in D.SKY])
cols = [pad(r) for r in (D.NEAR, D.FAR, D.TREE)]
table('back_table', [rgb4(cols[r][y]) for y in range(BH) for r in range(3)])

# ---- sounds: loops from the test piece -----------------------------------
mod = open(os.path.join(ROOT, 'music/placeholder/test-piece-v5.mod'), 'rb').read(); pos = 1084+1024*(max(mod[952:1080])+1); snd = b''; recs = []
want = {1: (428, 14), 4: (320, 10), 7: (508, 6), 12: (320, 12)}
for i in range(31):
    n, _, vol, rs, rl = struct.unpack('>HBBHH', mod[42+i*30:50+i*30]); body = mod[pos:pos+n*2]; pos += n*2
    if i+1 in want: recs.append((len(snd), n, *want[i+1])); snd += body
write('sound', snd); hdr.append(f'static const UWORD sounds[4][4] = {{{",".join("{%d,%d,%d,%d}" % r for r in recs)}}};')

# ---- small font for the results page --------------------------------------
from PIL import ImageDraw, ImageFont
font = ImageFont.load_default_imagefont(); blob = b''
for c in range(32, 128):
    im = Image.new('1', (8, 8)); ImageDraw.Draw(im).text((1, -2), chr(c), fill=1, font=font); blob += np.packbits(np.asarray(im).astype(np.uint8), axis=1).tobytes()
write('font', blob)
for nm in ('beast', 'brother', 'hero', 'flame', 'small', 'tiles', 'map', 'ttiles', 'tmap', 'back', 'sound', 'font'):
    hdr.append(f'EMBED {nm}_bin[] = {{\n#embed "{os.path.abspath(OUT)}/{nm}.bin"\n}};')
open(os.path.join(OUT, 'assets.h'), 'w').write('\n'.join(hdr)+'\n')
pal = np.vstack([[90, 90, 120], d.RGB[ids]]); im = np.vstack([np.pad(F, ((0, 0), (0, 0))), np.pad(T2, ((0, 0), (0, F.shape[1]-TW)))])
Image.fromarray(pal[im].astype(np.uint8)).save(os.path.join(OUT, 'preview.png'))
