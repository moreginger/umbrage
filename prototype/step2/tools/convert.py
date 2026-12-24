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

# ---- the front layer's 7 colours, in the order forest.py numbers them -----
ids = [I[n] for n in ('ink', 'fire1', 'hide2', 'hide3', 'hide1', 'wood1', 'leaf1')]                # fire1 is kept for the torch
code = np.zeros(len(d.NAMES)+1, int); code[ids] = np.arange(1, 8)           # -1 lands on the last entry: transparent
lines, seen = W.front_lines(); hexes = lambda t: [int(v, 16) for v in t]
hdr.append('// colours 1 to 7 at the top of the picture, then one change for each line of the front layer: which colour register, and the new colour'); table('pal_front', hexes(W.FIXED.get(i) or W.STOPS[i][0][1] for i in range(1, 8)))
table('front_table', [v for r, c in lines for v in ((0x1fe, 0) if r in W.FIXED else (0x180+r*2, int(c, 16)))])

# The beast and brother: what the blitter draws, and what each one's sprite draws over it, for either way they face. A line of the sprite is three words: high, the register for low, low
sys.path[:0] = [os.path.join(ROOT, 'art/beast'), os.path.join(ROOT, 'art/brother'), os.path.join(ROOT, 'art/heroine'), os.path.dirname(os.path.abspath(__file__))]
import accents as M, spirit as S, brother as RB
hdr.append('struct Accent { WORD dy; UWORD n, odd, at; struct { WORD line, x; } move[12]; };   // where it starts, from the feet, how many lines, whether at an odd place, its words, and where it moves to')
ACCENT_LINES = 70; hdr.append(f'enum {{ ACCENT_LINES={ACCENT_LINES} }};')
def figure2(name, arts, OX=S.OX, OY=S.OY, sides=None):
    """arts: for each picture, what the blitter draws and what the sprite draws. sides: which ways it can face, if not both."""
    recs = []; blob = b''; spr = []; low = 0x17c if name == 'beast' else 0x174
    for k, (b, sp) in enumerate(arts):
        ys, xs = np.where(b > 0); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1; a = b[y0:y1, x0:x1]; w = (x1-x0+15)//16
        a = np.pad(a, ((0, 0), (0, w*16-(x1-x0)))); recs.append((len(blob), w, y1-y0, x0-OX, y0-OY)); blob += planes(a, 3)
        xsr = M.path((sp > 0)*1.); rows = np.where(sp.any(1))[0]; r0, r1 = rows[0], rows[-1]+1
        for left in (0, 1):
            if sides and sides[k] != left: spr.append(None); continue
            out = []
            for y in range(r0, r1):
                X = int(xsr[y]); bits = sp[y, X:X+16]; o = X-OX
                if left: bits = bits[::-1]; o = -o-15
                p = o & 1; out += [int(sum(0x8000 >> i for i in range(16) if bits[i] & 2)), low, int(sum(0x8000 >> i for i in range(16) if bits[i] & 1))]
                if y == r0: mv = []
                if y == r0 or (o-p)//2 != mv[-1][1]: mv.append((y-r0, (o-p)//2))
            if r1-r0 > ACCENT_LINES or len(mv) > 11: print('accent', len(recs)-1, r1-r0, len(mv))
            assert len(mv) <= 11 and r1-r0 <= ACCENT_LINES; spr.append((r0-OY, r1-r0, o & 1, out, mv))
    write(name, blob)
    hdr.append(f'static const struct Frame {name}_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
    hdr.append(f'enum {{ {name.upper()}_FRAMES={len(recs)}, {name.upper()}_BYTES={len(blob)}, {name.upper()}_MAXW={max(r[1] for r in recs)}, {name.upper()}_MAXH={max(r[2] for r in recs)} }};')
    at = 0; rec = []; words = []
    for q in spr:
        if q is None: rec.append((0, 0, 0, 0, '{{999,0}}')); continue
        dy, n, p, out, mv = q; rec.append((dy, n, p, at, '{'+','.join('{%d,%d}' % q for q in mv+[(999, 0)])+'}')); words += [v & 0xffff for v in out]; at += len(out)
    table(name+'_accents', words); hdr.append(f'static const struct Accent {name}_accent[] = {{{",".join("{%d,%d,%d,%d,%s}" % r for r in rec)}}};'); print(name, 'accents', at*2, 'bytes', max(r[1] for r in recs), 'words wide')
FI = S.FINAL
# its pictures: the walk, standing, the strike, being hit, the climb, the leap and the torch. Times are in pictures, which last two updates each
CL = list(S.CLIMB); half = lambda poses: [int(v) for v in np.cumsum([max(1, round(n/2)) for n, _ in poses])]
figure2('beast', [M.split(q) for q in [S.walk(FI, i) for i in range(S.STEPS)]+[S.stand(FI)]+[S.claw(FI, i) for i in range(len(S.CLAW))]+[S.act(FI, S.HURT, i) for i in range(len(S.HURT))]+[S.climb(FI, k) for k in CL]+[S.leap(FI, i) for i in range(len(S.LEAP))]+[S.act(FI, S.FEAR, i) for i in range(len(S.FEAR))]])
at = {'WALK': 0, 'STAND': S.STEPS}; at['CLAW'] = S.STEPS+1; at['HURT'] = at['CLAW']+len(S.CLAW); c0 = at['HURT']+len(S.HURT); at.update({k.upper(): c0+i for i, k in enumerate(CL)}); at['LEAP'] = c0+len(CL); at['FEAR'] = at['LEAP']+len(S.LEAP)
hdr.append(f'enum {{ BEAST_STEPS={S.STEPS}, '+', '.join(f'BF_{k}={v}' for k, v in at.items())+' };'); table('beast_stride', [round(16*S.CYCLE*p/sum(S.PACE)) for p in S.PACE]); table('claw_ends', half(S.CLAW)); table('hurt_ends', half(S.HURT)); table('fear_ends', half(S.FEAR))
UPS = ['high', 'heave', 'low', 'knee', 'push', 'rise']; NEXT = {'high': 1, 'heave': 3, 'low': 3, 'knee': 4, 'push': 5, 'rise': 6}      # the order of a climb: from high up, from lower down, or only a step
hdr.append('enum { CLIMB_HIGH=0, CLIMB_LOW=2, CLIMB_STEP=3, CLIMB_END=6 }; static const UBYTE beast_climb[][4] = {'+','.join('{%d,%d,%d,%d}' % (at[k.upper()], round(S.UNDER[k]*FI['size']), max(1, round(S.CLIMB[k][0]/2)), NEXT[k]) for k in UPS)+'};   // the picture, how far the corner is above the bottom of it, how long, and what comes next')
# her brother: every picture facing right, then every one facing left, as the light stays on the right of the screen
bro = [(k, i, *q) for k, l in RB.PICTURES for i, q in enumerate(l)]
figure2('brother', [M.split_brother(RB.lit(a, left), tip, RB.OY) for left in (0, 1) for _, _, a, tip in bro], RB.OX, RB.OY, [left for left in (0, 1) for _ in bro])
hdr.append(f'static const BYTE torch_tip[][2] = {{{",".join("{%d,%d}" % (round(t[0]), round(t[1])) for *_, t in bro)}}};   // where the flame goes, from his feet')
hdr.append(f'enum {{ BROS={len(bro)}, LIMPS={RB.STEPS}, DUCKS={RB.DUCKS}, PULLS={len(RB.PULL)}, '+', '.join(f'RF_{k}={n}' for n, (k, i, *_) in enumerate(bro) if i == 0)+' };')
table('brother_stride', [round(16*RB.STRIDE), round(16*RB.SHUFFLE)]); table('down_ends', [int(v) for v in np.cumsum([n//2 for n, _ in RB.DOWN])])
hdr.append('// the pull-up, from the corner of the ledge: how many pictures each pose lasts, where he is, and how far along the ledge she is. The last is his start at a low ledge\nstatic const BYTE pull_path[][4] = {'+','.join('{%d,%d,%d,%d}' % (q[0]//2, *q[1], q[9]) for q in RB.PULL)+',{%d,%d,%d,%d}' % (4, *RB.LOW[0], RB.PULL[2][9])+'};')

# ---- the heroine: 48 pixels wide, or 32 where that is enough: two or three pairs of sprites, 15 colours ------
# her last three, colours 13 to 15, are also the beast's and brother's sprites: orange, gold and cream. The orange is the torch flame's, so it is redder than in her own drawing: it is only the brightest of her hair. Gold takes the place of her dullest linen, which is drawn as tan
PH = [rgb4(c) for c in H.PALETTE]; PH[10], PH[12], PH[13] = PH[13], 0xf51, 0xeb6; HMAP = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 2, 11, 12, 10, 14, 13, -1]); table('pal_hero', PH)
CLOTH = [H.NAMES.index(q) for q in ('blue0', 'blue1', 'blue2', 'blue3', 'linen0', 'linen1', 'white')]
def lit(a, left=False): t = H.sunlit(a, left); return np.where((t == H.NAMES.index('light')) & np.isin(a, CLOTH), 15, t)     # the sun is gold on her clothes, and peach on her skin and hair
recs = []; blob = b''; left = b''
def sprites(a):
    out = b''
    for s in range(a.shape[1]//8):                                           # sprites 0 to 3 or 5: two bitplanes each, line by line
        c = a[:, s//2*16:s//2*16+16] >> (2*(s & 1))
        out += np.packbits(np.stack([c & 1, c >> 1 & 1], 1).astype(np.uint8), axis=2).tobytes()
    return out
for _, f in H.FRAMES:
    x0, x1, y0, y1 = H.box(f); assert x1-x0 <= 48
    h = (y1-y0+3)//4*4; a = np.full((h, 48), -1); a[h-(y1-y0):, :x1-x0] = f[y0:y1, x0:x1]                 # padded at the top to a multiple of 4 lines
    w = 2 if x1-x0 <= 32 else 3; recs.append((len(blob), w, h, x0-H.OX, y1-h-H.OY))
    blob += sprites(HMAP[lit(a)[:, :w*16]]+1); left += sprites(HMAP[lit(a, True)[:, 48-w*16:]]+1)      # facing left isn't just the mirror image: the sun stays on the right
write('hero', blob); write('hero_left', left)
hdr.append(f'static const struct Frame hero_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
hdr.append(f'static const BYTE hero_point[][2] = {{{",".join("{%d,%d}" % p for p in H.POINT)}}};   // where an arrow or the edge of the sickle is, from her feet')
hdr.append(f'enum {{ HAULS={H.HAULS}, HAUL_HOLD={H.HOLD} }}; static const BYTE hero_path[][2] = {{{",".join("{%d,%d}" % p for p in H.PATH)}}};   // where she is while she hangs, then in each pose of the climb, from the corner of the ledge: across, then up')
hdr.append(f'enum {{ HERO_FRAMES={len(recs)}, HERO_BYTES={len(blob)}, HERO_MAXH={max(r[2] for r in recs)} }};')
hdr.append('// the first frame of each action\nenum { '+', '.join(f'F_{n.upper().replace(" ", "_")}={i}' for n, (i, _) in H.INDEX.items())+' };')

# ---- flame, arrow and the beast's slash ----------------------------------
light, dark = max((i for i in range(7) if ids[i] != I['fire1']), key=lambda i: d.RGB[ids[i]].sum())+1, code[I['ink']]
def flame(lean, size, k):
    """0 is clear, 1 orange, 2 gold. It is nearly all orange, with a little gold low down, and every other pixel of its edge is left out."""
    a = np.zeros((16, 16), int)
    for y in range(16):
        u = (14.5-y)/(13*size); up = 14.5-y                                  # u: 0 at the foot, 1 at the tip
        if not 0 <= u <= 1: continue
        mid = 7.5+math.tan(math.radians(lean))*up*u*.9+.7*math.sin(u*6+k*1.6)*u; w = size*4.5*min(1, u*4+.35)*(1-u)**.75+.35
        for x in range(16):
            far = abs(x+.5-mid)/w
            if far <= 1.12: a[y, x] = (x+y+k) & 1 if far > .68 or u > .8 else 2 if far < .36 and .12 < u < .42 and ((x+y+k) & 1 or far < .18) else 1
    return a
FL = []                                                                       # the torch flame, laid out like the lines of the other sprites
for burn in (1, .74, .5):                                                     # three sizes, for how much of the torch is left
    for k, (lean, size) in enumerate(((-26, 1.0), (-10, 1.08), (-32, 1.04), (-16, .92))):
        for row in flame(lean, size*burn, k): hi, lo = (int(sum(0x8000 >> i for i in range(16) if row[i] == c)) for c in (2, 1)); FL += [hi, 0x174, lo]
table('flame_lines', FL); hdr.append('enum { FLAME_FRAMES=12 };')
light2, light = light, code[I['fire1']]
arrows = b''; recs = []                                                       # an arrow at 16 angles, starting ahead and turning upwards
for k in range(16):
    a = np.zeros((16, 16), int); dx, dy = math.cos(k*math.pi/8), -math.sin(k*math.pi/8); at = lambda t, u=0: (min(15, max(0, round(7.5+dy*t+dx*u))), min(15, max(0, round(7.5+dx*t-dy*u))))
    for t in np.arange(-7, 7.1, .5): a[at(t)] = light
    for u in (-1, 1): a[at(5, u)] = light; a[at(-6, u)] = light2; a[at(-5, u)] = light2
    recs.append((len(arrows), 1, 16, -8, -8)); arrows += planes(a, 3)
def slash(left):
    """What the beast's swipe sends flying: three blades, one behind the other. Orange, as she can't parry it, then tan, brown and near-black towards the back."""
    a = np.zeros((16, 16), int)
    for n in (2, 1, 0):
        for y in range(16):
            v = (y-7.5)/(8, 6.8, 5)[n]
            if abs(v) > 1: continue
            f = round(15-n*5-5.5*v*v); w = max(1, 3.9*(1-v*v)**.7)
            for i in range(round(w)):
                u = (i+.5)/w
                if f >= i: a[y, f-i] = 2 if u < .42 or not i else 3 if u < .68 else 6 if u < .9 else 1
    return a[:, ::-1] if left else a
for left in (0, 1): arrows += planes(slash(left), 3)
write('arrows', arrows); hdr.append(f'enum {{ ARROW_BYTES={len(arrows)}, SMALLS={len(arrows)//96}, SLASH=16 }};   // 16 angles of the arrow, then the slash: to the right, and to the left')
def wave(k):
    """The wave at the cave: three tall claws, one behind the other, with ragged streaks torn off behind them. It only goes to the right. k: 0 or 1, two pictures that alternate, so the streaks flicker."""
    N = np.random.RandomState(4).rand(4, 64, 64); a = np.zeros((48, 32), int)
    for n in (2, 1, 0):
        y0 = (0, 8, 17)[n]+(k and n != 1); back = (17, 14, 11)[n]; r = (5, 4.6, 4)[n]
        for y in range(y0, 48):
            t = (y-y0)/(47-y0); f = round(31-n*9.5-(back*((.62-t)/.62)**2 if t < .62 else 5*((t-.62)/.38)**2))      # furthest forward a bit above the ground
            w = .9+r*(math.sin(math.pi/2*t/.55) if t < .55 else math.cos(math.pi/2*(t-.55)/.45*.8))**1.1
            far = w+(7*N[k, (y+k*2+n)//2 & 63, n+30]**1.6+2*((y+k) & 1))*min(1, w/3)
            for i in range(round(far)):
                x = f-i
                if not 0 <= x < 32: continue
                if i <= w: a[y, x] = 2 if i/w < .55+.15*((x+y) & 1) else 3
                elif a[y, x] not in (2, 3): a[y, x] = 3 if i < w+2 and (x+y) & 1 else 6 if i < far-1.5 else 5      # never over the claw behind
            if 0 <= f < 32: a[y, f] = 2
    return a
write('wave', b''.join(planes(wave(k), 3) for k in (0, 1))); hdr.append('enum { WAVE_ROWS=48, WAVE_BYTES=576 };')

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
# The sun, drawn by the copper with the colour of the sky. For each line: the register value it waits for, and four colours one after another, the last of them the sky again.
# The copper can't change a colour, wait, and change it again in less than 32 pixels, and the sun is narrower than that at the top. But it can change it again without waiting, 8 or 12 pixels on.
# Which of the two depends on where it starts, because the picture takes one of its turns in every 16 pixels. The places were read from the emulator's record of the bus.
SUN_ROWS = {'none': (232, 0, 0, 0), 'tip': (244, 2, 0, 0), 'cap': (240, 2, 2, 0), 'soft': (232, 1, 2, 1), 'full': (232, 2, 2, 2)}   # where it starts, then 0 for the sky, 1 for half and half, and 2 for the sun. 'tip' is 244 to 256, 'cap' 240 to 260, 'full' 232 to 264
rows = ['none', 'tip', 'tip', 'cap', 'cap', 'cap', 'soft', 'cap']+['full']*17
ys = (140, 150, 158, 166); cs = np.array([W.hx(c) for c in ('fec', 'fda', 'fb7', 'f95')]); suns = []
for y, row in zip(range(139, 164), rows):
    sun = np.array([np.interp(y, ys, cs[:, k]) for k in range(3)]); x, *tones = SUN_ROWS[row]; suns.append(0x3c+(x >> 1) | 1)
    for t in tones+[0]: c = W.SKY[y] if not t else np.floor(W.SKY[y]*.35+sun*.65+.5 if t == 1 else sun+(.75 if y % 2 else .25)).clip(0, 15).astype(int); suns.append(rgb4(c*17))
suns += [0]*5
table('sun_table', suns)
now = [np.array(t[0]) for t in (W.BACK_A, W.BACK_B, W.BACK_C)]; hdr.append('static const UWORD back_top[3] = {%s};' % ','.join(str(rgb4(q*17)) for q in now)); pairs = []; since = [0]*3; off = 0
for y in range(W.BACK_H):
    want = [np.array(t[y]) for t in (W.BACK_A, W.BACK_B, W.BACK_C)]; k = max(range(3), key=lambda k: (int((np.abs(want[k]-now[k])**2).sum()), y-since[k])); now[k] = want[k]; since[k] = y; pairs += [0x192+k*2, rgb4(want[k]*17)]
    far = [int(np.abs(p-q).max()) for p, q in zip(want, now)]; off += sum(far); assert max(far) <= 1
table('back_table', pairs); print('back colours:', off, 'times one step off, in', W.BACK_H*3)

H, _, stars = W.heavens(); hdr.append('// the stars, moon and sun: two copper writes for each line of the screen. Then the stars that can twinkle: the line, and the 16 pixels')
table('heavens_table', [v for q in H for w in q for v in w]); table('stars', [v for q in stars for v in q]); hdr.append(f'enum {{ STARS={len(stars)} }};')

# ---- small font for the results page --------------------------------------
from PIL import ImageDraw, ImageFont
font = ImageFont.load_default_imagefont(); blob = b''
for c in range(32, 128):
    im = Image.new('1', (8, 8)); ImageDraw.Draw(im).text((1, -2), chr(c), fill=1, font=font); blob += np.packbits(np.asarray(im).astype(np.uint8), axis=1).tobytes()
write('font', blob)
for nm in ('arrows', 'wave', 'font', 'grass'):                                # the rest is loaded from the disk: see stage.py
    hdr.append(f'EMBED {nm}_bin[] = {{\n#embed "{os.path.abspath(OUT)}/{nm}.bin"\n}};')
open(os.path.join(OUT, 'assets.h'), 'w').write('\n'.join(hdr)+'\n')
