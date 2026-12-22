#!/usr/bin/env python3
"""Turns the art into data for the Amiga: small things for the program to include, and the rest for stage.py to pack.
python3 convert.py OUTDIR      (writes *.bin, assets.h and preview.png)"""
import math, os, struct, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..')
sys.path[:0] = [os.path.join(ROOT, 'art/placeholder'), os.path.join(ROOT, 'art/heroine'), os.path.join(ROOT, 'art/forest')]
import draw as d, dual as D, heroine as H, forest as W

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

# ---- the front layer's 7 colours, in the order forest.py numbers them -----
ids = [I[n] for n in ('ink', 'fire1', 'hide2', 'hide3', 'hide1', 'wood1', 'leaf1')]                # fire1 is kept for the torch
code = np.zeros(len(d.NAMES)+1, int); code[ids] = np.arange(1, 8)           # -1 lands on the last entry: transparent
lines, seen = W.front_lines(); hexes = lambda t: [int(v, 16) for v in t]
hdr.append('// colours 1 to 7 at the top of the picture, then one change for each line of the front layer: which colour register, and the new colour'); table('pal_front', hexes(W.CANOPY[i] for i in range(1, 8)))
table('front_table', [v for r, c in lines for v in (0x180+r*2, int(c, 16))])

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

# ---- forest: 16x16 tiles, and sections of 16 columns by 16 rows that can follow each other in any order --------------
secs = W.sections(); uniq = {}; m = []; boxes = []; first = []
for q in secs:
    for x in range(0, W.SEC, 16):
        for y in range(0, HGT, 16): m.append(uniq.setdefault(planes(q.pic[y:y+16, x:x+16], 3), len(uniq)))
    first.append(len(boxes)); boxes += q.boxes
still = len(uniq); moves = []; starts = []                                    # tiles that move: the row and the tile for each pose, in order of column
for cells in W.cells():
    for x in range(W.SEC//16):
        starts.append(len(moves))
        for c, r, t in cells:
            if c == x: moves.append((r, [uniq.setdefault(planes(np.frombuffer(q, np.uint8).reshape(16, 16), 3), len(uniq))*96 for q in t]))
starts.append(len(moves)); table('move_first', starts)
hdr.append(f'struct Move {{ UWORD row, tile[{W.POSES}]; }}; static const struct Move moves[] = {{{",".join("{%d,{%s}}" % (r, ",".join(map(str, t))) for r, t in moves)}}};')
n = len(uniq); print('forest tiles', still, 'and', n-still, 'more that move, in', len(moves), 'places'); assert n <= 682 and GROUND == W.GROUND
write('tiles', b''.join(uniq)); write('map', struct.pack(f'>{len(m)}H', *[v*96 for v in m]))
hdr.append(f'// left and right from the start of the section, top and bottom above the ground, and what it is: see forest.py\nstruct Box {{ WORD x0, x1, top, bottom; UWORD kind; }}; static const struct Box section_boxes[] = {{{",".join("{%d,%d,%d,%d,%d}" % b for b in boxes)}}};')
table('rises', [e for q in secs for e in q.edges], 'BYTE'); hdr.append(f'enum {{ HIGHEST={max(max(q.edges) for q in secs)} }};   // the ground at the 17 edges of the columns of each section')
table('section_first', first+[len(boxes)], 'UBYTE'); table('section_group', [q.group for q in secs], 'UBYTE')
hdr.append(f'enum {{ LEDGE, SOLID, ROOTS, THORNS }}; enum {{ TILES={n}, SECTIONS={len(secs)}, SECTION_COLS=16, MAP_ROWS={HGT//16}, GROUND={GROUND}, MOST_BOXES={max(len(q.boxes) for q in secs)} }};')

# ---- grass: masked pieces laid over the tiles, at most one in each column. Three words a line, one for each plane --
G = b''; kinds = []
for k in range(len(W.KINDS)):
    at = []
    for pose in range(4):
        if W.poses(k)[pose] != pose: at.append(None); continue
        up, a = W.grass(k, pose); at.append(len(G)); G += b''.join(np.packbits(row >> k & 1).tobytes() for row in a for k in range(3))
    kinds.append((up, len(a), [at[W.poses(k)[i]] for i in range(4)]))
write('grass', G); hdr.append('// how far each kind reaches above the ground, its height, and where each pose is. Then the kind and the top line for each column of each section')
hdr.append(f'struct Kind {{ UWORD up, h, at[4]; }}; static const struct Kind grass_kinds[] = {{{",".join("{%d,%d,{%s}}" % (u, h, ",".join(map(str, a))) for u, h, a in kinds)}}}; enum {{ KINDS={len(kinds)}, GRASS_BYTES={len(G)}, BRAMBLE={W.BRAMBLE} }};')
table('lawns', [(g[1]-kinds[g[0]][0])*256+g[0]+1 if g else 0 for q in secs for g in q.lawn]); print('grass', len(G)*2, 'bytes when it is laid out for the blitter')

# ---- back layer: repeating, 2 bitplanes, three copper colours a line. --
reg = W.back(); write('back', planes(reg, 2)); hdr.append(f'enum {{ BACK_H={W.BACK_H}, BACK_W={W.BACK_W} }};')
table('sky_table', [rgb4(c*17) for c in W.SKY[:240]]); # One of the three changes on each line, whichever is furthest from what it should be, or has waited longest
SKY_ENDS = 165; hdr.append(f'enum {{ SKY_ENDS={SKY_ENDS} }};   // from here down there is no sky, moon or sun'); assert not (reg[SKY_ENDS-1:] == 0).any()
now = [np.array(t[0]) for t in (W.BACK_A, W.BACK_B, W.BACK_C)]; hdr.append('static const UWORD back_top[3] = {%s};' % ','.join(str(rgb4(q*17)) for q in now)); pairs = []; since = [0]*3; off = 0
for y in range(W.BACK_H):
    want = [np.array(t[y]) for t in (W.BACK_A, W.BACK_B, W.BACK_C)]; k = max(range(3), key=lambda k: (int((np.abs(want[k]-now[k])**2).sum()), y-since[k])); now[k] = want[k]; since[k] = y; pairs += [0x192+k*2, rgb4(want[k]*17)]
    far = [int(np.abs(p-q).max()) for p, q in zip(want, now)]; off += sum(far); assert max(far) <= 1
table('back_table', pairs); print('back colours:', off, 'times one step off, in', W.BACK_H*3)

H, _, stars = W.heavens(); hdr.append('// the stars, moon and sun: two copper writes for each line of the screen. Then the stars that can twinkle: the line, and the 16 pixels')
table('heavens_table', [v for q in H for w in q for v in w]); table('stars', [v for q in stars for v in q]); hdr.append(f'enum {{ STARS={len(stars)} }};')

hdr.append('// fog inside the earth, drawn by sprites 0 to 5: for each frame and sprite, three pieces, each with room for the two words that say where the next one goes. See fog.h')
F = []
for f in W.fog():
    for k in range(6):
        for b in range(3):
            p = f[k//3*3+b][:, k%3*16:k%3*16+16]; F += [int(v) for v in np.packbits(np.stack([p & 1, p >> 1], 1).astype(np.uint8), axis=2).reshape(-1, 2).astype(int) @ [256, 1]]+[0, 0]
table('fog_words', F)
hdr.append(f'enum {{ FOG_TOP={W.FOG_TOP-2}, FOG_FRAMES={W.FOG_FRAMES}, FOG_PIECE={len(F)//6//W.FOG_FRAMES} }}; static const UWORD fog_colours[] = {{{",".join("0x"+c for c in W.FOG_COLOURS)}}}; static const UBYTE fog_high[] = {{{",".join(str(h) for q in W.FOG_BANDS for h in q)}}};')

# ---- small font for the results page --------------------------------------
from PIL import ImageDraw, ImageFont
font = ImageFont.load_default_imagefont(); blob = b''
for c in range(32, 128):
    im = Image.new('1', (8, 8)); ImageDraw.Draw(im).text((1, -2), chr(c), fill=1, font=font); blob += np.packbits(np.asarray(im).astype(np.uint8), axis=1).tobytes()
write('font', blob)
for nm in ('flame', 'arrows', 'small', 'font', 'grass'):                                # the rest is loaded from the disk: see stage.py
    hdr.append(f'EMBED {nm}_bin[] = {{\n#embed "{os.path.abspath(OUT)}/{nm}.bin"\n}};')
open(os.path.join(OUT, 'assets.h'), 'w').write('\n'.join(hdr)+'\n')
