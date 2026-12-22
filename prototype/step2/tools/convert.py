#!/usr/bin/env python3
"""Turns the art into data the Amiga program can include.
python3 convert.py OUTDIR      (writes *.bin, assets.h and preview.png)"""
import math, os, struct, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..')
sys.path[:0] = [os.path.join(ROOT, 'art/placeholder'), os.path.join(ROOT, 'art/heroine')]
import draw as d, layers as L, dual as D, heroine as H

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
BRO = dict(d.BRO)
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
table('pal_hero', [rgb4(c) for c in H.PALETTE])                              # colours 13 to 15 are also the flame's
recs = []; blob = b''; left = b''
def sprites(a):
    out = b''
    for s in range(6):                                                       # sprites 0 to 5: two bitplanes each, line by line
        c = a[:, s//2*16:s//2*16+16] >> (2*(s & 1))
        out += np.packbits(np.stack([c & 1, c >> 1 & 1], 1).astype(np.uint8), axis=2).tobytes()
    return out
for _, f in H.FRAMES:
    x0, x1, y0, y1 = H.box(f); assert x1-x0 <= 48
    h = (y1-y0+3)//4*4; a = np.full((h, 48), -1); a[h-(y1-y0):, :x1-x0] = f[y0:y1, x0:x1]                 # padded at the top to a multiple of 4 lines
    recs.append((len(blob), 3, h, x0-H.OX, y1-h-H.OY))
    blob += sprites(H.sunlit(a)+1); left += sprites(H.sunlit(a, True)+1)      # facing left isn't just the mirror image: the sun stays on the right
write('hero', blob); write('hero_left', left)
hdr.append(f'static const struct Frame hero_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
hdr.append(f'static const BYTE hero_point[][2] = {{{",".join("{%d,%d}" % p for p in H.POINT)}}};   // where an arrow or the edge of the sickle is, from her feet')
hdr.append(f'enum {{ HAULS={H.HAULS}, HAUL_HOLD={H.HOLD} }}; static const BYTE hero_path[][2] = {{{",".join("{%d,%d}" % p for p in H.PATH)}}};   // where she is while she hangs, then in each pose of the climb, from the corner of the ledge: across, then up')
hdr.append(f'enum {{ HERO_FRAMES={len(recs)}, HERO_BYTES={len(blob)}, HERO_MAXH={max(r[2] for r in recs)} }};')
hdr.append('// the first frame of each action\nenum { '+', '.join(f'F_{n.upper().replace(" ", "_")}={i}' for n, (i, _) in H.INDEX.items())+' };')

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
arrows = b''; recs = []                                                       # an arrow at 16 angles, starting ahead and turning upwards
for k in range(16):
    a = np.zeros((16, 16), int); dx, dy = math.cos(k*math.pi/8), -math.sin(k*math.pi/8); at = lambda t, u=0: (min(15, max(0, round(7.5+dy*t+dx*u))), min(15, max(0, round(7.5+dx*t-dy*u))))
    for t in np.arange(-7, 7.1, .5): a[at(t)] = light
    for u in (-1, 1): a[at(5, u)] = light; a[at(-6, u)] = light2; a[at(-5, u)] = light2
    recs.append((len(arrows), 1, 16, -8, -8)); arrows += planes(a, 3)
write('arrows', arrows); hdr.append(f'enum {{ ARROW_BYTES={len(arrows)} }};')
light = light2; s = np.zeros((6, 16), int); s[0, 2:5] = dark; s[1, 1:6] = light; s[2:4, 0:7] = light; s[3, 1:7:2] = dark; s[4, 1:6] = dark; s[5, 2:5] = dark
write('small', planes(s, 3))
hdr.append('enum { SMALL_BYTES=36 };')

# ---- forest: 16x16 tiles, map of 60 columns by 16 rows, with a few things to climb -------------------
def tiles(pic):
    uniq = {}; m = []
    for x in range(0, pic.shape[1], 16):
        for y in range(0, pic.shape[0], 16):
            t = planes(pic[y:y+16, x:x+16], 3); m.append(uniq.setdefault(t, len(uniq)))
    return b''.join(uniq), m
F = np.hstack([F, F]); wd, mo, ik, sh, rk, rl = [code[I[k]] for k in ('wood1', 'leaf1', 'ink', 'hide1', 'hide2', 'hide3')]; boxes = []
def log(x0, x1, y0, y1, solid):                                              # a fallen trunk with moss on top. Its pattern repeats every tile
    for x in range(x0, x1):
        for y in range(y0, y1):
            u, v, e = x % 16, y-y0, min(x-x0, x1-1-x); n = y1-y0
            if e < 2 and (v < 2-e or v >= n-2+e): continue
            c = mo if v < 2 or (v < 4 and u % 5 < 3) else ik if v == n-1 or e == 0 else sh if v >= n-4 and (u+v) % 2 or v > n-3 else ik if (v*7+u) % 23 < (5 if v % 6 == 5 else 0) else wd
            F[y, x] = c
    boxes.append((x0, x1, GROUND-y0, GROUND-y1, solid))
def rock(x0, x1, y0):
    w = x1-x0; top = [y0+max(0, 3-(x-x0))+max(0, 3-(x1-1-x))+(1 if (x//5) % 3 == 0 else 0) for x in range(x0, x1)]
    for x in range(x0, x1):
        for y in range(top[x-x0], GROUND):
            v = y-top[x-x0]; e = min(x-x0, x1-1-x); F[y, x] = mo if v < 2 else ik if e == 0 or (x*3+y*5) % 37 == 0 else rl if v < 5 and (x+y) % 2 else sh if v > 14 and (x+y) % 2 or x > x1-6 else rk
    boxes.append((x0, x1, GROUND-y0, 0, 1))
log(64, 144, 192, 204, 0); log(192, 272, 144, 156, 0); log(544, 624, 160, 190, 1); rock(688, 752, 204)
hdr.append(f'// left, right, top and bottom (pixels above the ground), and whether it blocks from below and the sides\nstatic const struct Box {{ WORD x0, x1, top, bottom; UWORD solid; }} boxes[] = {{{",".join("{%d,%d,%d,%d,%d}" % b for b in boxes)}}};')
tb, m = tiles(F); n = len(tb)//96; print('forest tiles', n, 'of 256 allowed'); assert n <= 256
write('tiles', tb); write('map', struct.pack(f'>{len(m)}H', *[v*96 for v in m]))
hdr.append(f'enum {{ TILES={n}, MAP_COLS={F.shape[1]//16}, MAP_ROWS={HGT//16}, GROUND={GROUND} }};')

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
for nm in ('beast', 'brother', 'hero', 'hero_left', 'flame', 'arrows', 'small', 'tiles', 'map', 'back', 'sound', 'font'):
    hdr.append(f'EMBED {nm}_bin[] = {{\n#embed "{os.path.abspath(OUT)}/{nm}.bin"\n}};')
open(os.path.join(OUT, 'assets.h'), 'w').write('\n'.join(hdr)+'\n')
pal = np.vstack([[90, 90, 120], d.RGB[ids]]); im = F
Image.fromarray(pal[im].astype(np.uint8)).save(os.path.join(OUT, 'preview.png'))
