#!/usr/bin/env python3
"""Turns step 2's art into one packed file for the loader test, and works out what the A500 should end up with.
python3 prepare.py OUTDIR      (needs prototype/step2/build)"""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '../packing'))
from prepare import *                                                        # the packing test's: the art, the best colour orders and the reordering
from concurrent.futures import ThreadPoolExecutor

def game(pics, order, n): return b''.join(planes(recolour(x, order), n).tobytes() for x in pics)       # as the game wants it: line by line, plane by plane

if __name__ == '__main__':
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); new = [recolour(x, HERO) for x in (bare)]; r = [recolour(x, HERO) for x in right]; l = [recolour(x, HERO) for x in left]
    # The lit pixels are part of the art: one bit for each, for each direction. A table says which colour each colour turns into
    sun = {}; lit = b''
    for b, x, y in zip(new, r, l):
        for a, c in ((b, x), (b[:, ::-1], y)):
            m = a != c; lit += columns([m.astype(int)], (1,), 1)
            for f, t in zip(a[m].tolist(), c[m].tolist()): assert sun.setdefault(f, t) == t, 'a lit pixel does not follow the table of lit colours'
    parts = {'hero': columns(bare, HERO, 4), 'lit': lit, 'beast': columns(beast, FRONT, 3), 'brother': columns(brother, FRONT, 3),
             'tiles': np.stack([planes(recolour(x, FRONT), 3) for x in tiles]).transpose(2, 3, 0, 1).tobytes(), 'back': columns([back], (1, 2, 3), 2), 'map': (np.frombuffer(rd('map'), '>u2')//96).astype(np.uint8).tobytes()}
    want = {'right': b''.join(map(sprites, r)), 'left': b''.join(map(sprites, l)), 'beast': game(beast, FRONT, 3), 'brother': game(brother, FRONT, 3), 'tiles': game(tiles, FRONT, 3), 'back': game([back], (1, 2, 3), 2), 'map': rd('map')}
    def pack(n):
        open(f'{out}/{n}.bin', 'wb').write(parts[n]); subprocess.run([f'{out}/pack', 'z', f'{out}/{n}.bin', f'{out}/{n}.z'], check=True, stdout=subprocess.DEVNULL); return open(f'{out}/{n}.z', 'rb').read()
    with ThreadPoolExecutor() as pool: packed = dict(zip(parts, pool.map(pack, parts)))
    blob = b''; h = ''; arr = lambda t, n, v: f'static const {t} {n}[] = {{{",".join(map(str, v))}}};\n'
    for n in parts:                                                          # the heroine first: she takes longest to rebuild, and the rest can load meanwhile
        h += f'#define AT_{n.upper()} {len(blob)}\n#define SIZE_{n.upper()} {len(parts[n])}\n'; blob += packed[n]+b'\0'*(len(packed[n]) & 1); print(f'{n:8} {len(parts[n]):7} {len(packed[n]):6}')
    h += f'#define PACKED {len(blob)}\n#define FRAMES {len(bare)}\n#define TALLEST {max(len(x) for x in bare)}\n#define TILES {len(tiles)}\n#define BACK_H {back.shape[0]}\n'
    h += arr('UBYTE', 'heights', [f[2] for f in frames('hero')])+arr('UBYTE', 'lit_change', [i ^ sun.get(i, i) for i in range(16)])
    for n in ('beast', 'brother'): h += arr('UBYTE', n+'_size', [v for f in frames(n) for v in (f[1], f[2])])+f'#define {n.upper()}S {len(frames(n))}\n'
    for n, b in want.items(): h += f'#define SUM_{n.upper()} {checksum(b)}UL\n#define OUT_{n.upper()} {len(b)}\n'
    open(f'{out}/gen.h', 'w').write(h); open(f'{out}/stage.bin', 'wb').write(blob); print('stage file', len(blob), 'bytes, from', sum(map(len, want.values())))
