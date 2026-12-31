#!/usr/bin/env python3
"""Turns the art into data for the Amiga: small things for the program to include, and the rest for stage.py to pack.
python3 convert.py OUTDIR      (writes *.bin, assets.h and preview.png)"""
import subprocess, math, os, struct, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../..')
sys.path[:0] = [os.path.join(ROOT, 'art/placeholder'), os.path.join(ROOT, 'art/heroine'), os.path.join(ROOT, 'art/forest'), os.path.join(ROOT, 'art/village')]
import draw as d, dual as D, heroine as H, forest as W, street
from order import FRONT, HEROINE

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
HGT = 256; GROUND = HGT-28; PAD = 16; tall = lambda q: getattr(q, 'tall', None) if getattr(q, 'tall', None) is not None else np.pad(q.pic, ((PAD, PAD), (0, 0))); hdr = []; I = d.IDX   # PAD: the map has a row of tiles more at the top and at the bottom than the forest needs, as the village climbs
def road_glow():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../art/village')); import road; return road.glow()
def write(name, data): open(os.path.join(OUT, name+'.bin'), 'wb').write(data); print(f'{name:10} {len(data):7} bytes')
def rgb4(c): return (int(c[0])//17) << 8 | (int(c[1])//17) << 4 | int(c[2])//17
def table(name, vals, ctype='UWORD'): hdr.append(f'static const {ctype} {name}[] = {{{",".join(map(str, vals))}}};')
def planes(a, n):
    """Rows of interleaved bitplanes. a holds colour numbers and its width is a multiple of 16."""
    return np.packbits(np.stack([(a >> p) & 1 for p in range(n)], 1).astype(np.uint8), axis=2).tobytes()

FRONT = np.array([0]+FRONT); HEROINE = np.array([0]+HEROINE)                    # the numbers that colours have on the Amiga: see order.py
def front(a): return planes(FRONT[a], 3)
def renumber(pal, order): return [pal[list(order[1:]).index(i)] for i in range(1, len(pal)+1)]

# ---- figures -------------------------------------------------------------
tip = []
d.flame = lambda f, p, *a, **k: tip.append(p)               # the flame is a sprite, so only note where it goes

# ---- the front layer's 7 colours, in the order forest.py numbers them -----
ids = [I[n] for n in ('ink', 'fire1', 'hide2', 'hide3', 'hide1', 'wood1', 'leaf1')]                # fire1 is kept for the torch
code = np.zeros(len(d.NAMES)+1, int); code[ids] = np.arange(1, 8)           # -1 lands on the last entry: transparent
hdr.append('// the numbers of those colours\nenum { '+', '.join(f'C_{n}={FRONT[i]}' for i, n in enumerate(('INK', 'FIRE', 'TAN', 'PALE', 'BROWN', 'WOOD', 'LEAF'), 1))+' };')

# The beast and brother: what the blitter draws, and what each one's sprite draws over it, for either way they face. A line of the sprite is three words: high, the register for low, low
sys.path[:0] = [os.path.join(ROOT, 'art/beast'), os.path.join(ROOT, 'art/brother'), os.path.join(ROOT, 'art/heroine'), os.path.dirname(os.path.abspath(__file__))]
import fog, lend, accents as M, spirit as S, thrown as T, brother as RB
hdr.append('struct Accent { WORD dy; UWORD n, odd, at; struct { WORD line, x; } move[12]; };   // her brother\'s sprite: where it starts, from the feet, how many lines, whether at an odd place, its words, and where it moves to')
hdr.append('struct Bone { UWORD at; UWORD moves; BYTE dy; UBYTE n; };   // one of the beast\'s sprites, facing right: its lines, its moves, where it starts, from the feet, and how many lines')
LINES = {}; ACCENT_LINES = 74; hdr.append(f'enum {{ ACCENT_LINES={ACCENT_LINES} }};')
BONES, MOVES = [], []
def bone(sp):
    """One of the beast's sprites. The game turns the lines round itself when it faces left."""
    if not (sp > 0).any(): return 0, 0, 0, 0
    rows = np.where(sp.any(1))[0]; r0, r1 = rows[0], rows[-1]+1; at, first, was = len(BONES)//3, len(MOVES), None
    for y in range(r0, r1):
        c = np.where(sp[y] > 0)[0]
        if len(c) and (was is None or c[0] < was or c[-1] > was+15):              # it only moves when it has to: as far as it can stay
            lo, hi, y2 = c[0], c[-1], y
            while y2 < r1:
                q = np.where(sp[y2] > 0)[0]
                if len(q):
                    if max(hi, q[-1])-min(lo, q[0]) > 14+(min(lo, q[0]) % 2 == 0): break
                    lo, hi = min(lo, q[0]), max(hi, q[-1])
                y2 += 1
            was = lo & ~1; MOVES.append((y-r0, (was-S.OX-(-S.OX & 1))//2))
        bits = sp[y, was:was+16]; BONES.extend((int(sum(0x8000 >> i for i in range(16) if bits[i] & 2)), 0, int(sum(0x8000 >> i for i in range(16) if bits[i] & 1))))
    MOVES.append((255, 0)); assert r1-r0 <= ACCENT_LINES, r1-r0; return at, first, r0-S.OY, r1-r0
def figure2(name, arts, OX=S.OX, OY=S.OY, sides=None, only={}):
    """arts: for each picture, what the blitter draws and what the sprite draws. sides: which ways it can face, if not both.
    only: the pictures that one stage needs, for each stage. They go in a file of their own, and in memory right before the others, so where they are counts back from those."""
    recs = []; blob = b''; more = dict.fromkeys(only, b''); whose = {k: n for n, l in only.items() for k in l}; spr = []; low = 0x174
    bones = []
    for k, (b, *sp) in enumerate(arts):
        if name != 'beast': sp = sp[0]
        ys, xs = np.where(b > 0); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1; a = b[y0:y1, x0:x1]; w = (x1-x0+15)//16
        a = np.pad(a, ((0, 0), (0, w*16-(x1-x0)))); recs.append((len(more[whose[k]]) if k in whose else len(blob), w, y1-y0, x0-OX, y0-OY))
        if sides and sides[k]: a = a[:, ::-1]                                 # it can only face left, so it is stored as it is drawn
        if k in whose: more[whose[k]] += front(a)
        else: blob += front(a)
        if name == 'beast': bones += [bone(q) for q in sp]; continue
        if not (sp > 0).any(): spr += [None, None]; continue                  # nothing for a sprite to do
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
    write(name, blob); recs = [(r[0]-len(more[whose[k]]), *r[1:]) if k in whose else r for k, r in enumerate(recs)]
    for n, b in more.items(): write(f'{name}_{n}', b); hdr.append(f'enum {{ {name.upper()}_{n.upper()}_BYTES={len(b)} }};   // only for the {n}: {" ".join(map(str, sorted(only[n])))}')
    hdr.append(f'static const struct Frame {name}_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
    hdr.append(f'enum {{ {name.upper()}_FRAMES={len(recs)}, {name.upper()}_BYTES={len(blob)}, {name.upper()}_MAXW={max(r[1] for r in recs)}, {name.upper()}_MAXH={max(r[2] for r in recs)} }};')
    if name == 'beast':
        hdr.append(f'enum {{ BONE_ODD={(-S.OX) & 1} }}; static const struct Bone beast_bones[] = {{{",".join("{%d,%d,%d,%d}" % r for r in bones)}}}; static const struct Move2 {{ UBYTE line; BYTE x; }} bone_moves[] = {{{",".join("{%d,%d}" % r for r in MOVES)}}};   // the two for each picture. A move: from which line, and the place, in twos of a pixel')
        LINES[name] = BONES; print('beast: sprite lines', len(BONES)//3*4, 'bytes, moves', len(MOVES)*2, 'bytes,', max(r[1] for r in recs), 'words wide'); return
    at = 0; rec = []; words = []
    for q in spr:
        if q is None: rec.append((0, 0, 0, 0, '{{999,0}}')); continue
        dy, n, p, out, mv = q; rec.append((dy, n, p, at, '{'+','.join('{%d,%d}' % q for q in mv+[(999, 0)])+'}')); words += [v & 0xffff for v in out]; at += len(out)//3*2   # two words a line in memory: the register is put in between them later
    LINES[name] = words; hdr.append(f'static const struct Accent {name}_accent[] = {{{",".join("{%d,%d,%d,%d,%s}" % r for r in rec)}}};'); print(name, 'accents', at*2, 'bytes', max(r[1] for r in recs), 'words wide')
FI = S.FINAL
# its pictures: the walk, standing, the strike, being hit, the climb, the leap, the torch, the roar and standing over her. Times are in pictures, which last two updates each
CL = list(S.CLIMB); half = lambda poses: [int(v) for v in np.cumsum([max(1, round(n/2)) for n, _ in poses])]
def on_canvas(a):
    """What it throws is packed with it, standing on the ground line."""
    q = np.zeros((S.H, S.W), int); y = S.OY-a.shape[0]+1; x = S.OX-a.shape[1]//2; q[y:y+a.shape[0], x:x+a.shape[1]] = a; return q, q*0, q*0
THROWN = [on_canvas(q) for q in [T.stick(i) for i in range(T.WAYS)]+[T.whirl(i) for i in range(T.TURNS)]+[street.flying(i) for i in range(street.FLIES)]]
SETS = [('WALK', [S.walk(FI, i) for i in S.LURCH]), ('TURNED', [S.turned(FI, *q) for q in S.TURNED]), ('CLAW', [S.claw(FI, i) for i in range(len(S.CLAW))]), ('HURT', [S.act(FI, S.HURT, i) for i in range(len(S.HURT))])]
SETS += [(k.upper(), [S.climb(FI, k)]) for k in CL]+[('LEAP', [S.leap(FI, i) for i in range(len(S.LEAP))]), ('ROAR', [S.act(FI, S.ROAR, i) for i in range(len(S.ROAR))])]
SETS += [(n, [S.held(FI, q) for q in l]) for n, l in (('LEAN', S.LEAN_OVER), ('AIR', S.AIR), ('HURL', S.HURL), ('STIR', S.STIR), ('SKIM', S.SKIM), ('DIVE', S.DIVE), ('KICK', S.KICK), ('OVER', S.OVER))]+[('GHOST', S.ghosts(FI)), ('SKULL', S.skulls(FI))]
at = {}; arts = []
for n, l in SETS: at[n] = len(arts); arts += [M.split(q) for q in l]
at['STAND'] = at['WALK']+2; at['STICK'] = len(arts); at['WHIRL'] = at['STICK']+T.WAYS; at['FLY'] = at['WHIRL']+T.TURNS
figure2('beast', arts+THROWN, only={'forest': [*range(at['STIR'], at['SKIM']), *range(at['WHIRL'], at['FLY'])],      # the whirl, and how it winds up for it
    'village': [*range(at['SKIM'], at['DIVE']), *range(at['OVER'], at['STICK']), *range(at['FLY'], len(arts)+len(THROWN))]})   # the low throw, the blow from above and the racing skull. Then the brother's torch
hdr.append(f'enum {{ FLIES={street.FLIES}, BARRED={street.BARRED}, LIFT_ALL={street.LIFT_ALL}, GATE_X={street.LIFT_X}, GAP_X=145 }};   // the last three are the big gate of the village: how high it goes, where it is in its section, and where the hole in the wall next to it is'); hdr.append(f'enum {{ STICK_WAYS={T.WAYS}, STICK_MIDDLE={T.STICK_H//2}, WHIRL_TURNS={T.TURNS}, WHIRL_WORDS={T.WHIRL_W//16}, WHIRL_ROWS={T.WHIRL_H} }};'); hdr.append(f'enum {{ LURCHES={len(S.LURCH)}, '+', '.join(f'BF_{k}={v}' for k, v in at.items())+' };'); STEP = [S.CYCLE*((S.PHASE[b]-S.PHASE[a]) % 1) for a, b in zip((S.LURCH[-1],)+S.LURCH, S.LURCH)]; table('lurch', [round(16*v) for v in STEP]); table('claw_ends', half(S.CLAW)); table('hurt_ends', half(S.HURT))
UPS = ['high', 'heave', 'low', 'knee', 'push', 'rise']; NEXT = {'high': 1, 'heave': 3, 'low': 3, 'knee': 4, 'push': 5, 'rise': 6}      # the order of a climb: from high up, from lower down, or only a step
hdr.append('enum { CLIMB_HIGH=0, CLIMB_LOW=2, CLIMB_STEP=3, CLIMB_END=6 }; static const UBYTE beast_climb[][4] = {'+','.join('{%d,%d,%d,%d}' % (at[k.upper()], round(S.UNDER[k]*FI['size']), max(1, round(S.CLIMB[k][0]/2)), NEXT[k]) for k in UPS)+'};   // the picture, how far the corner is above the bottom of it, how long, and what comes next')
# the fog under its racing skull. Four sprites side by side: first the lines of the two at the front, then those of the two behind, which are lower. Each line is the low bits of the shade, then the high ones
z = b''; LOW = 17; FOG = [a[::-1] for a in fog.pictures()]; TALL = max(int(np.where(a[::-1].any(1))[0].max()) for a in FOG)+1; assert not any(a[:-LOW, :32].any() for a in FOG)
for a in FOG:
    for x, n in ((32, TALL), (48, TALL), (0, LOW), (16, LOW)): z += np.packbits(np.stack([a[-n:, x:x+16] & 1, a[-n:, x:x+16] >> 1], 1).astype(np.uint8), axis=2).tobytes()
write('village_fog', b''.join(z[k::4] for k in range(4))); hdr.append(f'enum {{ FOG_PICS={fog.PICS}, FOG_TALL={TALL}, FOG_LOW={LOW}, FOG_ALL={len(z)//4//fog.PICS}, FOG_AHEAD={fog.WIDE-fog.FRONT+12} }}; static const UWORD fog_shades[] = {{{",".join(map(str, fog.SHADES))}}};   // FOG_ALL: lines in a picture. FOG_AHEAD: how far it reaches in front of the middle of the skull\'s')
# her brother: every picture facing right, then every one facing left, as the light stays on the right of the screen
sides = [[(k, i, *q) for k, l in side for i, q in enumerate(l)] for side in RB.PICTURES]; bro = sides[0]; assert bro[-1][0] == 'SWING'   # main.c counts on the swing being the last
figure2('brother', [M.split_brother(RB.shared(a, left), tip, RB.OY) for left in (0, 1) for _, _, a, tip in sides[left]], RB.OX, RB.OY, [left for left in (0, 1) for _ in bro])
hdr.append(f'static const BYTE torch_tip[][2] = {{{",".join("{%d,%d}" % (round(t[0]), round(t[1])) for *_, t in bro)}}};   // where the flame goes, from his feet')
hdr.append(f'enum {{ BROS={len(bro)}, LIMPS={RB.STEPS}, DUCKS={RB.DUCKS}, PULLS={len(RB.PULL)}, '+', '.join(f'RF_{k}={n}' for n, (k, i, *_) in enumerate(bro) if i == 0)+' };')
table('brother_stride', [round(16*RB.STRIDE), round(16*RB.SHUFFLE)]); table('down_ends', [int(v) for v in np.cumsum([n//2 for n, *_ in RB.DOWN])]); table('down_back', [q[1] for q in RB.DOWN])
hdr.append(f'enum {{ DOWNS={len(RB.DOWN)}, DOWN_LANDS={RB.LANDS}, DOWN_LIES={RB.LANDS+1}, DOWN_KNEELS={[q[2] for q in RB.DOWN].index(None)} }};   // falling on his back and sitting up: how many pictures, the one a fall from a height starts with, the one he stays in if he does not get up, and the one that is RF_LOW')
hdr.append('// the pull-up, from the corner of the ledge: how many pictures each pose lasts, where he is, and how far along the ledge she is. The last is his start at a low ledge\nstatic const BYTE pull_path[][4] = {'+','.join('{%d,%d,%d,%d}' % (q[0]//2, *q[1], q[9]) for q in RB.PULL)+',{%d,%d,%d,%d}' % (4, *RB.LOW[0], RB.PULL[2][9])+'};')

# ---- the heroine: 48 pixels wide, or 32 where that is enough: two or three pairs of sprites, 15 colours ------
# her last three, colours 13 to 15, are also the beast's and brother's sprites: orange, gold and cream. The orange is the torch flame's, so it is redder than in her own drawing: it is only the brightest of her hair. Gold takes the place of her dullest linen, which is drawn as tan
PH = [rgb4(c) for c in H.PALETTE]; PH[10], PH[12], PH[13] = PH[13], 0xf51, 0xeb6; HMAP = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 2, 11, 12, 10, 14, 13, -1]); table('pal_hero', renumber(PH, HEROINE))
CLOTH = [H.NAMES.index(q) for q in ('blue0', 'blue1', 'blue2', 'blue3', 'linen0', 'linen1', 'white')]
def lit(a, left=False): t = H.sunlit(a, left); return np.where((t == H.NAMES.index('light')) & np.isin(a[:, ::-1] if left else a, CLOTH), 15, t)     # the sun is gold on her clothes, and peach on her skin and hair
recs = []; blob = b''; left = b''
def sprites(a):
    out = b''
    for s in range(a.shape[1]//8):                                           # sprites 0 to 3 or 5: two bitplanes each, line by line
        c = a[:, s//2*16:s//2*16+16] >> (2*(s & 1))
        out += np.packbits(np.stack([c & 1, c >> 1 & 1], 1).astype(np.uint8), axis=2).tobytes()
    return out
ways = [0]*(2*len(H.FRAMES)); moves = [(0, 0, 0, 0)]                             # how two pairs show a frame that is wider than both: see lend.py
def listed(runs): moves.extend((a, b, x, i < len(runs)-1) for i, (a, b, x) in enumerate(runs))
for fn, (_, f) in enumerate(H.FRAMES):
    x0, x1, y0, y1 = H.box(f); assert x1-x0 <= 48
    h = (y1-y0+3)//4*4; a = np.full((h, 48), -1); a[h-(y1-y0):, :x1-x0] = f[y0:y1, x0:x1]                 # padded at the top to a multiple of 4 lines
    behind = np.full_like(a, -1); behind[h-(y1-y0):, :x1-x0] = H.LEFT[fn][1][y0:y1, x0:x1]      # the same pose for when she faces left, with the sun behind her
    w = 2 if x1-x0 <= 32 else 3; recs.append((len(blob), w, h, x0-H.OX, y1-h-H.OY))
    r = lend.two(a) if w == 3 and not 0 <= fn-H.INDEX['fall'][0] < H.INDEX['fall'][1] else None      # as she lies there, her brother needs all three pairs: see "guard" in main.c
    if r:
        w = 2; recs[-1] = (len(blob), 2, h, *recs[-1][3:]); in0 = np.zeros((h, 48), bool)
        for q0, q1, x in r[0]: in0[q0:q1, x:x+16] = 1
        for side in (0, 1):
            t = HEROINE[HMAP[lit(behind if side else a, bool(side))]+1]; t = t[:, ::-1] if side else t; out = np.zeros((h, 32), int)          # in the places of the one facing right
            for i, runs in enumerate(r):
                for q0, q1, x in runs: out[q0:q1, i*16:i*16+16] = np.where(in0[q0:q1, x:x+16] & (i == 1), 0, t[q0:q1, x:x+16])
            ways[2*fn+side] = len(moves)
            if side: listed([(q0, q1, 16-x) for q0, q1, x in r[1]]); listed([(q0, q1, 16-x) for q0, q1, x in r[0]]); left += sprites(out[:, ::-1])
            else: listed(r[0]); listed(r[1]); blob += sprites(out)
        continue
    blob += sprites(HEROINE[HMAP[lit(a)[:, :w*16]]+1]); left += sprites(HEROINE[HMAP[lit(behind, True)[:, 48-w*16:]]+1])      # facing left isn't just the mirror image: the sun stays on the right
write('hero', blob); write('hero_left', left)
hdr.append(f'static const struct Frame hero_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
assert len(moves) < 256; print('frames that two pairs share out', sum(w > 0 for w in ways[::2]), 'still with three', [i for i, q in enumerate(recs) if q[1] == 3], 'runs', len(moves))
hdr.append('struct Run { UBYTE from, to; BYTE x; UBYTE more; };         // a pair of sprites: its first line, the line it ends before, where it is, and whether it moves after that')
hdr.append(f'static const struct Run hero_runs[] = {{{",".join("{%d,%d,%d,%d}" % q for q in moves)}}}; static const UBYTE hero_way[] = {{{",".join(map(str, ways))}}};')
hdr.append(f'static const BYTE hero_point[][2] = {{{",".join("{%d,%d}" % p for p in H.POINT)}}};   // where an arrow or the edge of the sickle is, from her feet')
hdr.append(f'enum {{ HAULS={H.HAULS}, HAUL_HOLD={H.HOLD} }}; static const BYTE hero_path[][2] = {{{",".join("{%d,%d}" % p for p in H.PATH)}}};   // where she is while she hangs, then in each pose of the climb, from the corner of the ledge: across, then up')
hdr.append(f'enum {{ HERO_FRAMES={len(recs)}, HERO_BYTES={len(blob)}, HERO_MAXH={max(r[2] for r in recs)}, SPR_BYTES={max(r[1]*2*(r[2]*4+8) for r in recs)} }};   // the last is what the biggest takes in its sprites')
hdr.append('// the first frame of each action\nenum { '+', '.join(f'F_{n.upper().replace(" ", "_")}={i}' for n, (i, _) in H.INDEX.items())+' };')

# the three colours of her brother's sprite, wherever he has them, for her sprites to draw when he stands over her, down to just above her as she lies there: see "guard" in main.c
lies = min(q[4] for q in recs[H.INDEX['fall'][0]+2:][:3]); recs = []; blob = b''
for left in (False, True):
    for _, how in RB.GUARDS:
        q = RB.shared(how(left)[0], left)[:lies-1+RB.OY]; p = np.select([q == RB.CREAM, q == RB.GOLD, q == RB.ORANGE], [15, 14, 13], 0); ys, xs = np.where(p); x0, x1, y0, y1 = xs.min(), xs.max()+1, ys.min(), ys.max()+1; w = 2 if x1-x0 <= 32 else 3; assert x1-x0 <= 48
        a = np.zeros((y1-y0, w*16), int); a[:, :x1-x0] = p[y0:y1, x0:x1]; recs.append((len(blob), w, y1-y0, x0-RB.OX, y0-RB.OY)); q = sprites(a[:, ::-1] if left else a); n = len(q)//w//2; blob += b''.join(q[2*i*n:(2*i+1)*n] for i in range(w))   # all three have both of the high bits, so the second sprite of each pair can be worked out from the first
write('guards', blob); hdr.append(f'static const struct Frame guard_frames[] = {{{",".join("{%d,%d,%d,%d,%d}" % r for r in recs)}}};')
hdr.append(f'enum {{ GUARD_PICS={len(RB.GUARDS)}, GUARD_BYTES={len(blob)}, GUARD_MAXH={max(r[2] for r in recs)}, '+', '.join(f'GF_{k}={i}' for i, (k, _) in enumerate(RB.GUARDS) if k not in [q for q, _ in RB.GUARDS[:i]])+' };'); print('guards', len(blob), 'bytes')

# what a spare pair of hers shows of her brother: the colours he was drawn in, where they make the most difference
OWN = [tuple(int(v)*17 for v in (q >> 8, q >> 4 & 15, q & 15)) for q in PH]; SEEN = {**{v: d.RGB[ids[v-1]] for v in range(1, 8)}}
def oklab(c):
    c = np.asarray(c, float)/255; c = np.where(c > .04045, ((c+.055)/1.055)**2.4, c/12.92); l = np.cbrt(c@np.array([[.4122, .5363, .0514], [.2119, .6807, .1074], [.0883, .2817, .6300]]).T); return l@np.array([[.2105, .7936, -.0041], [1.978, -2.4286, .4506], [.0259, .7828, -.8087]]).T*100
recs = []; words = []; runs = []
for left in (False, True):
    for *_, a, tip in sides[left]:
        t, hair = RB.own(a, left); b, sp = M.split_brother(RB.shared(a, left), tip, RB.OY); on = (t >= 0) & (b > 0); now = np.zeros(b.shape+(3,))
        for v, c in SEEN.items(): now[b == v] = c
        for v in (1, 2, 3): now[(sp == v) & (tip[1] < -90)] = OWN[PH.index([0, 0xf51, 0xeb6, 0xfec][v])]      # in the swing his own sprite has the fire. Otherwise it may be the beast's just then
        want = HMAP[t]; true = np.array(OWN+[(0, 0, 0)], float)[want]; worth = np.where(on, np.sqrt(((oklab(true)-oklab(now))**2).sum(-1))/8, 0)*np.where(hair, 3, 1)
        ys = np.where(worth.any(1))[0]; y0, y1 = ys[0], ys[-1]+1; r = lend.one(worth[y0:y1], 6.); out = np.zeros((y1-y0, 16), int); col = np.where(on, HEROINE[want+1], 0)[y0:y1]
        recs.append((len(words), y1-y0, y0-RB.OY, len(runs))); q = [(p0, p1, (1-(x-RB.OX)-16 if left else x-RB.OX)) for p0, p1, x in r]; runs += [(*v, i < len(q)-1) for i, v in enumerate(q)]
        for p0, p1, x in r: out[p0:p1] = col[p0:p1, x:x+16]
        z = sprites(out[:, ::-1] if left else out); words += [z[i:i+4] for i in range(0, len(z), 4)]
assert len(runs) < 256
z = b''.join(words); write('lent', b''.join(z[k::4] for k in range(4)))
hdr.append(f'static const struct Lent {{ UWORD at; UBYTE n; BYTE dy; UBYTE run; }} lent[] = {{{",".join("{%d,%d,%d,%d}" % q for q in recs)}}}; static const struct Run lent_runs[] = {{{",".join("{%d,%d,%d,%d}" % q for q in runs)}}};')
hdr.append(f'enum {{ LENT_BYTES={len(z)}, LENT_MAXH={max(q[1] for q in recs)} }};'); print('lent', len(z), 'bytes, highest', max(q[1] for q in recs))

# ---- flame and arrow ------------------------------------------------------
light, dark = max((i for i in range(7) if ids[i] != I['fire1']), key=lambda i: d.RGB[ids[i]].sum())+1, code[I['ink']]
FLAMES = 8                                                                    # pictures in its loop
def flame(size, k):
    """0 is clear, 1 orange, 2 gold. The flame climbs: a bend and two licks travel up it, one on each side, and each lick breaks off at the tip. Its foot stays put. Nearly all orange, with gold low down, and every other pixel of its edge is left out."""
    a = np.zeros((16, 16), int); turn = 2*math.pi; now = k/FLAMES; tall = 13.6*size*(1+.07*math.sin(turn*now))
    for y in range(16):
        up = 15-y; u = up/tall                                               # u: 0 at the foot, 1 at the tip
        if u > 1.12: continue
        mid = 7.5+1.9*size**.5*min(1, u*1.4)*math.sin(turn*(u*.85-now)); w = size*(.9+3.7*math.sin(math.pi*min(1, u*1.25+.08)))*(1-min(1, u)**2.4)+.2
        for x in range(16):
            d = x-mid; far = abs(d)/w; even = (x+y) & 1; q = 0
            if far <= 1.1: q = even if far > .74 or u > .86 else 2 if far < .42 and .1 < u < .4 and (even or far < .2) else 1
            for side, late in ((-1, 0), (1, .5)):                             # the licks
                v = (now+late) % 1; h = .28+.95*v; off = side*(2.4+1.8*math.sin(math.pi*v))*size; e = math.hypot((d-off)/(1.5*size**.5), (u-h)/.17)
                if v < .85 and e < 1 and not q: q = even if e > .6 or v > .6 else 1
            a[y, x] = max(a[y, x], q)
    return a
FL = []                                                                       # the torch flame, laid out like the lines of the other sprites
for burn in (1.08, .8, .56):                                                  # three sizes, for how much of the torch is left
    for k in range(FLAMES):
        for row in flame(burn, k): hi, lo = (int(sum(0x8000 >> i for i in range(16) if row[i] == c)) for c in (2, 1)); FL += [hi, 0x174, lo]
LINES['flame'] = FL; hdr.append(f'enum {{ FLAMES={FLAMES}, FLAME_FRAMES={len(FL)//48} }};')
# all the lines of those sprites go on the disk, without the register, which main.c puts back
hdr.append(f'enum {{ SHINE_LINES={street.GLOW_LINES}, SHINE_X={street.GLOW_X} }};   // the torchlight inside the gate, which has only one colour\nstatic const UWORD shine_art[] = {{'+','.join(str(int(sum(0x8000 >> i for i in range(16) if row[i]))) for row in road_glow())+'};')
ALL = np.array(sum(LINES.values(), []), int).reshape(-1, 3); write('lines', (ALL[:, ::2] & 0xffff).astype('>u2').tobytes())
hdr.append('// how many lines of sprites 6 and 7 are loaded from the disk, one after another\nenum { '+', '.join(f'{k.upper()}_LINES={len(v)//3}' for k, v in LINES.items())+f', ALL_LINES={len(ALL)} }};')
light2, light = light, code[I['fire1']]
arrows = b''; recs = []                                                       # an arrow at 16 angles, starting ahead and turning upwards
for k in range(16):
    a = np.zeros((16, 16), int); dx, dy = math.cos(k*math.pi/8), -math.sin(k*math.pi/8); at = lambda t, u=0: (min(15, max(0, round(7.5+dy*t+dx*u))), min(15, max(0, round(7.5+dx*t-dy*u))))
    for t in np.arange(-7, 7.1, .5): a[at(t)] = light
    for u in (-1, 1): a[at(5, u)] = light; a[at(-6, u)] = light2; a[at(-5, u)] = light2
    recs.append((len(arrows), 1, 16, -8, -8)); arrows += front(a)
write('arrows', arrows); hdr.append(f'enum {{ ARROW_BYTES={len(arrows)}, SMALLS={len(arrows)//96} }};   // 16 angles of the arrow')

# ---- the loading screen's hints, and the credits: see hints.py ---------------
import hints as Q
def her_picture(name, i, left=False):                                         # facing left, the light still comes from the right
    f = (H.LEFT if left else H.FRAMES)[H.INDEX[name][0]+i][1]; x0, x1, y0, y1 = H.box(f); w = 32 if x1-x0 <= 32 else 48; a = np.full((y1-y0, w), -1); a[:, :x1-x0] = f[y0:y1, x0:x1]; return HEROINE[HMAP[lit(a, left)]+1], x0-H.OX, y0-H.OY
far = lambda a, b: sum((3, 6, 1)[k]*((a >> 8-4*k & 15)-(b >> 8-4*k & 15))**2 for k in range(3))   # the eye sees green best
shade = np.array([0]+[1+min(range(15), key=lambda k: far(renumber(PH, HEROINE)[k], int(W.FIXED.get(i) or W.STOPS[i][0][1], 16))) for i in range(1, 8)])       # her colour nearest to each of the front layer's
pages = Q.hints(sprites, her_picture, shade, T.stick(4), [(q[0]//2, q[9]) for q in RB.PULL], street.small_door())
for i, q in enumerate(pages): write(f'hint{i}', q)
write('credits', Q.CREDITS.lstrip('\n').encode()+b'\0'); hdr.append(f'enum {{ HINTS={len(pages)}, HINT_BYTES={max(map(len, pages))}, SURFACE={Q.SURFACE} }};   // the most that one takes, unpacked')

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../art/village'))
# ---- the stages --------------------------------------------------------------
# What belongs to one stage is loaded with it: its tiles, back layer and map, and a block of tables. The tables of both stages have the same layout, "struct Tables", so the program finds them in the same place.
hexes = lambda t: [int(v, 16) for v in t]
OUTPUT = OUT; FOOT = 12; TILE = 48                                                        # a map holds half of where each tile starts, so its 16 bits reach 128 KB
def front_layer(name, tower=None):
    """16x16 tiles, and sections of 16 columns by 18 rows. Gives the tables.
    tower: (the first column of the tower, the gate's pictures: see gate() in road.py). The tiles that are only seen from there on are kept packed, and take the place of the street's oldest tiles on the way: see tower.h"""
    lines, _ = W.front_lines(); secs = W.sections(); allcells = W.cells(); boxes = []; first = []
    grid = [[[front(tall(q)[y:y+16, x:x+16]) for y in range(0, HGT+2*PAD, 16)] for x in range(0, W.SEC, 16)] for q in secs]; made = {}
    def own(q): return made.setdefault(q, front(np.frombuffer(q, np.uint8).reshape(16, 16)))
    uniq = {}; there = {}                                                      # uniq: which number each tile has. there: the same for those of the tower
    if tower:
        col0, way, (bare, mask, art) = tower; last = {}; seen = {}
        for i, q in enumerate(grid):
            at = -1 if i == len(grid)-1 else i*16                              # the last section is the one behind the start
            for x in range(16):
                for y, t in enumerate(q[x]):
                    c = max(0, at+x)
                    if c >= way and c < way+4 and FOOT-4 <= y < FOOT: continue     # the gate has tiles of its own
                    to = seen if c >= col0 else last; to[t] = max(c, to.get(t, 0))
            for x, r, ts in allcells[i]:
                for t in ts: c = max(0, at+x); to = seen if c >= col0 else last; to[own(t)] = max(c, to.get(own(t), 0))
        empty = bytes(96); last[empty] = 9999; last.update((t, 9999) for t in seen if t in last); new = [t for t in seen if t not in last]
        lay = lambda a: [front(a[y:y+16, x:x+16]) for x in range(0, 64, 16) for y in range(0, a.shape[0], 16)]     # down each column, so that each can be drawn in one go
        m = np.packbits(mask, axis=1); gone = [b''.join(m[y+k, x//8:x//8+2].tobytes()*3 for k in range(16)) for x in range(0, 64, 16) for y in range(0, 64, 16)]
        solid = FRONT[bare]; solid[mask] = 0; bared = [planes(solid[y:y+16, x:x+16], 3) for x in range(0, 64, 16) for y in range(0, 64, 16)]
        closed = lay(np.where(mask, art[:64], bare)); more = closed+bared+gone+lay(art); gate = len(new); block = new+more
        still = sorted(last, key=lambda t: last[t]); still.remove(empty); over = len(block); limit = max(last[t] for t in still[:over])
        for t in still[:over]+[t for t in last if t not in set(still[:over])]: uniq[t] = len(uniq)
        for k, t in enumerate(new): there[t] = k
        z = os.path.join(OUTPUT, 'tower'); open(z, 'wb').write(b''.join(block)); subprocess.run([os.path.join(OUTPUT, 'zx5'), z, z+'.zx5'], check=True, stdout=subprocess.DEVNULL); packed = open(z+'.zx5', 'rb').read(); street = len(uniq)
        print(name, 'street', street, 'tiles; tower', len(new), 'and', len(more), 'for the gate, over the', over, 'tiles last used before', limit*16+16, 'packed', len(packed)); assert limit*16+16 < 2300
        packed += bytes(-len(packed) % 96); extra = [packed[k:k+96] for k in range(0, len(packed), 96)]
        hdr.append(f'enum {{ TOWER_TILES={over}, TOWER_PACKED={street}, GATE_TILES={gate}, TOWER_FROM={col0*16}, STREET_GONE={limit*16+16}, WAY_COL={way} }};   // the tower: how many tiles it takes, where they are packed among the others, the first of those for its gate, where it is first seen, and up to where the street lost its tiles to it. From the start of the first section')
    find = lambda t, c: there[t]*TILE if tower and c >= col0 and t in there else uniq.setdefault(t, len(uniq))*TILE
    m = []
    for i, q in enumerate(secs):
        for x in range(16):
            for y, t in enumerate(grid[i][x]):
                c = i*16+x if i < len(secs)-1 or not tower else 0
                m.append((gate+(c-way)*4+y-FOOT+4)*TILE if tower and way <= c < way+4 and FOOT-4 <= y < FOOT else find(t, c))
        first.append(len(boxes)); boxes += q.boxes
    moves = []; starts = []                                                   # tiles that move: the row and the tile for each pose, in order of column
    for i, cells in enumerate(allcells):
        for x in range(W.SEC//16):
            starts.append(len(moves))
            for c, r, t in cells:
                if c == x: moves.append((r+PAD//16, [find(own(q), i*16+x if i < len(secs)-1 or not tower else 0) for q in t]))
    starts.append(len(moves)); every = list(uniq)+(extra if tower else []); n = len(every); print(name, 'tiles', n, 'with', len(moves), 'places that change'); assert n*TILE < 65536 and GROUND == W.GROUND
    write(name+'_tiles', b''.join(every)); write(name+'_map', struct.pack(f'>{len(m)}H', *m)); hdr.append(f'enum {{ {name.upper()}_TILES={n}, {name.upper()}_SECTIONS={len(secs)} }};')
    return {'pal_front': renumber(hexes(W.FIXED.get(i) or W.STOPS[i][0][1] for i in range(1, 8)), FRONT), 'front_table': [v for r, c in lines for v in ((0x1fe, 0) if r in W.FIXED else (0x180+FRONT[r]*2, int(c, 16)))],
            'section_boxes': [v for b in boxes for v in b], 'move_first': starts, 'tile_moves': [v & 0xffff for r, t in moves for v in (r, *t)], 'rises': [e for q in secs for e in q.edges], 'section_first': first+[len(boxes)], 'section_group': [q.group for q in secs]}, secs
forest, secs = front_layer('forest'); most = [max(len(q.boxes) for q in secs)]; high = [max(max(q.edges) for q in secs)]

# grass: masked pieces laid over the tiles, at most one in each column. Three words a line, one for each plane. Only the forest has it
G = b''; kinds = []
for k in range(len(W.KINDS)):
    at = []
    for pose in range(4):
        if W.poses(k)[pose] != pose: at.append(None); continue
        up, a = W.grass(k, pose); at.append(len(G)); G += front(a)
    kinds.append((up, len(a), [at[W.poses(k)[i]] for i in range(4)]))
hdr.append(f'enum {{ KINDS={len(kinds)}, GRASS_BYTES={len(G)}, BRAMBLE={W.BRAMBLE} }};'); print('grass', len(G)*2, 'bytes when it is laid out for the blitter')
forest['lawns'] = [(g[1]+PAD-kinds[g[0]][0])*256+g[0]+1 if g else 0 for q in secs for g in q.lawn]; forest['grass_kinds'] = [v for u, h, a in kinds for v in (u, h, *a)]; forest['grass_art_bin'] = list(struct.unpack(f'>{len(G)//2}H', G))

# the forest's back layer: repeating, 2 bitplanes, three copper colours a line
CUT = W.CUT; reg = W.back(); write('forest_back', planes(reg, 2)); SKY_ENDS = 165; assert not (reg[SKY_ENDS-1:] == 0).any()
hdr.append(f'enum {{ FOREST_BACK_H={W.BACK_H}, BACK_W={W.BACK_W}, SKY_ENDS={SKY_ENDS-CUT}, ABOVE={CUT}, PIC_LINES={240-CUT}, EYES={W.EYES} }};   // the picture is PIC_LINES lines, without the ABOVE lines above it that the art has. From SKY_ENDS down there is no sky, moon or sun. EYES: the back layer\'s line with the orange of the eyes')
forest['sky_table'] = [rgb4(c*17) for c in W.SKY[CUT:240]]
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
forest['sun_table'] = suns
# One of the three back colours changes on each line, whichever is furthest from what it should be, or has waited longest
now = [np.array(t[0]) for t in (W.BACK_A, W.BACK_B, W.BACK_C)]; forest['back_top'] = [rgb4(q*17) for q in now]; pairs = []; since = [0]*3; off = 0
for y in range(W.BACK_H):
    want = [np.array(t[y]) for t in (W.BACK_A, W.BACK_B, W.BACK_C)]; k = max(range(3), key=lambda k: (int((np.abs(want[k]-now[k])**2).sum()), y-since[k])); now[k] = want[k]; since[k] = y; pairs += [0x192+k*2, rgb4(want[k]*17)]
    far = [int(np.abs(p-q).max()) for p, q in zip(want, now)]; off += sum(far); assert max(far) <= 1
forest['back_table'] = pairs; print('back colours:', off, 'times one step off, in', W.BACK_H*3)
# the stars, moon and sun: two copper writes for each line of the screen. Then the stars that can twinkle: the line, and the 16 pixels
heavens, _, stars = W.heavens(); forest['heavens_table'] = [v for q in heavens[CUT:] for w in q for v in w]; forest['stars'] = [v for y, b in stars for v in (y-CUT, b)]; assert len(stars) % 11; hdr.append(f'enum {{ STARS={len(stars)} }};')

# the village's front layer, then its sky and back layer: see art/village
import road
road.use(); hdr.append(f'enum {{ EMBER_REG={0x180+FRONT[street.EMBER]*2}, ASH_REG={0x180+FRONT[street.ASH]*2}, GATE_AT_X={road.GATE_AT}, STREET_SECTIONS={road.LONG} }};   // the colour of the embers in the village, and of what the light falls on. Where the gate is, from the start of the first section'); village, secs = front_layer('village', (3744//16, road.WAY//16, road.gate())); village['lawns'] = [0]*(len(secs)*16); most.append(max(len(q.boxes) for q in secs)); high.append(max(max(q.edges) for q in secs))
colder = [int(c, 16) for c in road.cold()]; village['moonlit'] = [v for i, c in enumerate(colder) if village['front_table'][i*2] in (0x180+FRONT[street.EMBER]*2, 0x180+FRONT[street.ASH]*2) and village['front_table'][i*2+1] != c for v in (i, c)]; hdr.append(f"enum {{ MOONLIT={len(village['moonlit'])//2} }};"); village['moon_top'] = [int(street.STOPS[k][0][1], 16) for k in (street.ASH, street.EMBER)]
forest['front_table'] += [0x1fe, 0]*((len(village['front_table'])-len(forest['front_table']))//2)   # the village has colours for more lines, as its street can be higher
import crossing as V
village['crossing'] = list(struct.unpack(f'>{V.ROWS*V.WIDE//16*2}H', planes(V.store, 2))); assert V.LINES == 240-CUT; print('village background', len(village['crossing'])*2, 'bytes')
hdr.append(f'enum {{ PIC_ROWS={V.ROWS}, VILLAGE_BACK_H={-(-(V.ROWS*V.WIDE//8*2+16)//184)}, SPLIT={V.SPLIT}, EXTRA_PAIRS={sum(V.PAIRS)}, WATER_AT={V.RIPPLE_FROM}, WATER_LINES={V.RIPPLES}, BENDS={V.BENDS}, SOURCES={len(V.SOURCES)} }};')
village['strip_top'] = V.TOP; village['sky_table'] = V.SKY_WORDS; village['line_pairs'] = V.PAIRS; village['line_extra'] = [v for q in V.ALONG for v in ((q[1] << 8 | q[2], 0xfffe) if q[0] == 'wait' else q)]; village['back_table'] = [*V.NONE]*CUT+[v for q in V.WORDS_A for v in q]; village['words_b'] = [v for q in V.WORDS_B for v in q]
village['row_mod'] = [int((V.shows[y+1]-V.shows[y])*V.WIDE//8*2-42) & 0xffff for y in range(V.SPLIT-2, V.DARK)]; village['ripple'] = V.RIPPLE; village['smoke_from'] = [v for q in V.SOURCES for v in q]
village['smoke_sway'], village['smoke_sine'] = V.SWAY, V.SINE; village['ember_swing'] = [round(a*math.sin(2*math.pi*i/64)) for a in (2, 3, 5, 7) for i in range(64)]

hdr.append(f"""enum {{ LEDGE, SOLID, ROOTS, THORNS }}; enum {{ SECTION_COLS=16, MAP_ROWS={(HGT+2*PAD)//16}, GROUND={GROUND+PAD}, MAP_PAD={PAD}, MOST_BOXES={max(most)}, HIGHEST={max(high)} }};   // HIGHEST: how far the ground rises
struct Box {{ WORD x0, x1, top, bottom; UWORD kind; }};              // left and right from the start of the section, top and bottom above the ground, and what it is: see forest.py
struct Move {{ UBYTE why, row; UWORD tile[{W.POSES}]; }};
enum {{ BY_WIND, BY_OPENING, BY_LIFTING, BY_LIFTING_FULL, BY_LIFTING_LAST, BY_LIGHTING }};   // why a tile changes: gusts and flames, a gate that is opened, the big gate as it goes up, and torchlight in the hole beside it
struct Source {{ UWORD x, up, size; }};                             // where it is in the street, how high over the road, and how wide its smoke is
struct Kind {{ UWORD up, h, at[4]; }};                               // a kind of grass: how far it reaches above the ground, its height, and where each pose is""")
EVERY = [('UWORD', 'pal_front', 'colours 1 to 7 at the top of the picture'), ('UWORD', 'front_table', 'then one change for each line of the front layer: which colour register, and the new colour'), ('UWORD', 'back_table', 'the same for the back layer'), ('UWORD', 'sky_table', 'the sky, for each line of the screen'),
         ('struct Box', 'section_boxes', 'what can be stood on, and what is in the way'), ('UWORD', 'move_first', 'the first tile that moves in each column'), ('struct Move', 'tile_moves', 'its row, and the tile for each pose'), ('UWORD', 'lawns', 'the kind of grass and its top line for each column of each section'),
         ('BYTE', 'rises', 'the ground at the 17 edges of the columns of each section'), ('UBYTE', 'section_first', 'the first box of each section'), ('UBYTE', 'section_group', 'which part of the stage it is for')]
OWN = [[('UWORD', 'back_top', 'the three back colours at the top'), ('UWORD', 'heavens_table', 'two copper writes for each line'), ('UWORD', 'sun_table', ''), ('UWORD', 'stars', 'the line and the 16 pixels of each that can twinkle'), ('struct Kind', 'grass_kinds', ''), ('UWORD', 'grass_art_bin', 'the pictures, without their masks')],
       [('UWORD', 'moonlit', 'the street is golden from the fires, but not by the tower: the lines whose colour is another one there, and which'), ('UWORD', 'moon_top', 'the same for the ash and the embers at the top of the picture'), ('UWORD', 'strip_top', 'the colours of the back layer at the top'), ('UWORD', 'crossing', 'the picture behind the street, and the streaks of the water: see crossing.py'), ('UWORD', 'words_b', 'the second word the copper has for each line'), ('UBYTE', 'line_pairs', 'how many more it has for changes along the line'), ('UWORD', 'line_extra', 'and those'), ('UWORD', 'row_mod', 'from line SPLIT - 2 on, the modulo that leads to the next line'), ('UWORD', 'ripple', 'the scroll of each line of the water, in 16 steps'), ('struct Source', 'smoke_from', 'what burns, and smokes'), ('BYTE', 'smoke_sway', ''), ('BYTE', 'smoke_sine', ''), ('BYTE', 'ember_swing', '')]]
SIZE = {'UWORD': (1, 'H'), 'BYTE': (1, 'b'), 'UBYTE': (1, 'B'), 'struct Box': (5, 'h'), 'struct Move': (1+W.POSES, 'H'), 'struct Kind': (6, 'H'), 'struct Source': (3, 'H')}
def after(top, first, table, n):
    "The colours at the top of the picture: as they are after the lines that it leaves out"
    q = list(top)
    for r, c in zip(table[:n*2:2], table[1:n*2:2]):
        if r != 0x1fe: q[(r-first)//2] = c
    return q
for q in (forest, village): q['pal_front'] = after(q['pal_front'], 0x182, q['front_table'], CUT+8)
forest['back_top'] = after(forest['back_top'], 0x192, forest['back_table'], CUT+4); village['strip_top'] = after(village['strip_top'], 0x192, village['back_table'], CUT)
def member(t, n, note, *stages):
    each, code = SIZE[t]; most = max(len(q[n]) for q in stages); most += most & 1 if code in 'bB' else 0; assert not most % each
    return f'{t} {n}[{most//each}];'+(f'   // {note}' if note else ''), [struct.pack(f'>{most}{code}', *q[n], *[0]*(most-len(q[n]))) for q in stages]
text = 'struct Tables {\n'; blobs = [b'', b'']
for q in EVERY: line, data = member(*q, forest, village); text += f'    {line}\n'; blobs = [a+b for a, b in zip(blobs, data)]
text += '    union {\n'
for i, (q, own) in enumerate(zip((forest, village), OWN)):
    text += '        struct {\n'
    for t in own: line, data = member(*t, q); text += f'            {line}\n'; blobs[i] += data[0]
    text += '        };\n'
hdr.append(text+'    };\n};\n'+'\n'.join(f'#define {n} tables.{n}' for _, n, _ in EVERY+OWN[0]+OWN[1])+f'\nenum {{ TABLE_BYTES={max(map(len, blobs))} }};')
for n, q in zip(('forest', 'village'), blobs): write(n+'_tables', q)

# ---- the title's picture: see art/title/title.py. Two bitplanes, high resolution, stored down each column ----
im = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../art/title/title.png')); a = np.asarray(im); pal = np.array(im.getpalette()[:12]).reshape(4, 3)//17; assert a.shape == (240, 704) and a.max() < 4
write('title', b''.join(np.packbits(a >> k & 1, axis=1).T.tobytes() for k in (0, 1))); hdr.append('static const UWORD pal_title[4] = {'+','.join(f'0x{r:x}{g:x}{b:x}' for r, g, b in pal)+'};')

# ---- small font for the results page --------------------------------------
from PIL import ImageDraw, ImageFont
font = ImageFont.load_default_imagefont(); blob = b''
for c in range(32, 128):
    im = Image.new('1', (8, 8)); ImageDraw.Draw(im).text((1, -2), chr(c), fill=1, font=font); blob += np.packbits(np.asarray(im).astype(np.uint8), axis=1).tobytes()
write('font', blob)
for nm in ('arrows', 'font'):                                 # the rest is loaded from the disk: see stage.py
    hdr.append(f'EMBED {nm}_bin[] = {{\n#embed "{os.path.abspath(OUT)}/{nm}.bin"\n}};')
open(os.path.join(OUT, 'assets.h'), 'w').write('\n'.join(hdr)+'\n')
