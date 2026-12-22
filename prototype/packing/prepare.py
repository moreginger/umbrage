#!/usr/bin/env python3
"""Reorders step 2's art so it packs smaller, and writes what the A500 test needs to rebuild and check it.
python3 prepare.py OUTDIR [search]     (needs prototype/step2/build. "search" looks for the best colour orders again)"""
import itertools, json, multiprocessing as mp, os, re, sys, zlib
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../..'); IN = os.path.join(HERE, '../step2/build')
sys.path[:0] = [os.path.join(ROOT, 'art/heroine'), os.path.join(ROOT, 'art/placeholder')]
import heroine as H
HERO = (1, 2, 3, 6, 7, 5, 11, 9, 8, 10, 4, 12, 13, 15, 14)                   # the new number of each colour. 13 to 15 are shared with the flame, so they stay together
FRONT = (2, 4, 1, 5, 3, 7, 6)

def rd(n): return open(f'{IN}/{n}.bin', 'rb').read()
A = open(f'{IN}/assets.h').read()
def frames(n): return [tuple(map(int, x.split(','))) for x in re.search(n+r'_frames\[\] = \{(.*?)\};', A).group(1)[1:-1].split('},{')]
def pixels(raw, rows, n):
    b = np.frombuffer(raw, np.uint8).reshape(rows, n, -1); return sum(np.unpackbits(b[:, p], axis=1).astype(int) << p for p in range(n))
def planes(x, n): return np.packbits(np.stack([(x >> p) & 1 for p in range(n)], 1).astype(np.uint8), axis=2)
def recolour(x, order): return np.array((0,)+tuple(order))[x]
def columns(pics, order, n):                                                 # down each byte column, plane by plane
    return b''.join(planes(recolour(x, order), n).transpose(2, 1, 0).tobytes() for x in pics)
def figure(name): raw = rd(name); return [pixels(raw[o:o+h*w*6], h, 3) for o, w, h, _, _ in frames(name)]
def sprites(a):                                                              # the heroine's layout in the game
    return b''.join(planes(a[:, s//2*16:s//2*16+16] >> 2*(s & 1) & 3, 2).tobytes() for s in range(6))

base = []                                                                    # the heroine before the sunlight is added
for (_, _, h, _, _), (_, f) in zip(frames('hero'), H.FRAMES):
    x0, x1, y0, y1 = H.box(f); a = np.full((h, 48), -1); a[h-(y1-y0):, :x1-x0] = f[y0:y1, x0:x1]; base.append(a)
right, left = [H.sunlit(a)+1 for a in base], [H.sunlit(a, True)+1 for a in base]; bare = [a+1 for a in base]
assert b''.join(map(sprites, right)) == rd('hero') and b''.join(map(sprites, left)) == rd('hero_left'), 'step 2 was built from different art'
beast, brother = figure('beast'), figure('brother'); t = rd('tiles'); tiles = [pixels(t[i:i+96], 16, 3) for i in range(0, len(t), 96)]
back = pixels(rd('back'), len(rd('back'))//60, 2)

def hero_size(p): return len(zlib.compress(columns(bare, p, 4), 9)), p
def front_size(p): return sum(len(zlib.compress(columns(x, p, 3), 9)) for x in (beast, brother, tiles)), p
def search():
    with mp.Pool() as pool:
        front = min(pool.map(front_size, itertools.permutations(range(1, 8)), 40)); best = hero_size(HERO)
        while True:
            c = []
            for i, j in itertools.combinations(range(15), 2):
                if (i < 12) == (j < 12): q = list(best[1]); q[i], q[j] = q[j], q[i]; c.append(tuple(q))
            b = min(pool.map(hero_size, c, 4))
            if b[0] >= best[0]: return best[1], front[1]
            best = b
def checksum(b):
    s = 0
    for w in np.frombuffer(b, '>u2').tolist(): s = (s*2+(s >> 31)+w) & 0xffffffff
    return s

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    hp, fp = search() if 'search' in sys.argv else (HERO, FRONT); print('heroine colours', hp, 'front colours', fp)
    new = {'hero': columns(bare, hp, 4), 'beast': columns(beast, fp, 3), 'brother': columns(brother, fp, 3), 'back': columns([back], (1, 2, 3), 2),
           'tiles': np.stack([planes(recolour(x, fp), 3) for x in tiles]).transpose(2, 3, 0, 1).tobytes(), 'map': (np.frombuffer(rd('map'), '>u2')//96).astype(np.uint8).tobytes()}
    for n, b in new.items(): open(f'{out}/{n}.bin', 'wb').write(b)
    N = (0,)+hp; sun = list(range(16)); skin = [0]*16                        # the sunlight rule, in the new colour numbers
    for k, v in H.SUN.items(): sun[N[H.C[k]+1]] = N[H.C[v]+1]
    for i in H.SKIN: skin[N[i+1]] = 1
    def arr(n, v): return f'static const UBYTE {n}[] = {{{",".join(map(str, v))}}};\n'
    open(f'{out}/gen.h', 'w').write(arr('heights', [f[2] for f in frames('hero')])+arr('sun', sun)+arr('skin', skin)+f'enum {{ DARK={N[H.C["dark"]+1]}, FRAMES={len(base)} }};\n')
    def game(pics): return b''.join(sprites(recolour(a, hp)) for a in pics)
    json.dump({**{n: checksum(b) for n, b in new.items()}, 'right': checksum(game(right)), 'left': checksum(game(left))}, open(f'{out}/expect.json', 'w'))
