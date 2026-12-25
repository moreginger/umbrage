#!/usr/bin/env python3
"""Puts the art that step 2 packed into one file for the loader test, and works out what the A500 should end up with.
python3 prepare.py OUTDIR      (needs prototype/step2/build)"""
import os, re, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/../step2/build'; out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
rd = lambda n: open(f'{B}/{n}', 'rb').read(); A = open(B+'/assets.h').read(); val = lambda n: int(re.search(rf'\b{n}=(\d+)', A)[1])
def frames(n): return [tuple(map(int, x.split(','))) for x in re.search(n+r'_frames\[\] = \{(.*?)\};', A).group(1)[1:-1].split('},{')]
def checksum(b):
    s = 0
    for (v,) in struct.iter_unpack('>H', b): s = ((s << 1 | s >> 31)+v) & 0xffffffff
    return s
# The heroine first: she takes longest to rebuild, and the rest can load meanwhile
want = {n: rd(f+'.bin') for n, f in (('right', 'hero'), ('left', 'hero_left'), ('beast', 'beast'), ('tiles', 'tiles'), ('brother', 'brother'), ('back', 'back'), ('map', 'map'))}
blob = b''; h = ''; arr = lambda n, v: f'static const UBYTE {n}[] = {{{",".join(map(str, v))}}};\n'
for n, b in want.items():
    p = rd(f'packed/{n}.zx5'); h += f'#define AT_{n.upper()} {len(blob)}\n#define SUM_{n.upper()} {checksum(b)}UL\n#define OUT_{n.upper()} {len(b)}\n'; blob += p+b'\0'*(len(p) & 1); print(f'{n:8} {len(b):7} {len(p):6}')
hero = frames('hero'); h += f'#define PACKED {len(blob)}\n#define FRAMES {len(hero)}\n#define TALLEST {max(f[2] for f in hero)}\n#define TILES {val("TILES")}\n#define BACK_H {val("BACK_H")}\n#define BACK_W {val("BACK_W")}\n'
h += arr('heights', [f[2] for f in hero])+arr('pairs', [f[1] for f in hero])+'#define PAIRS(f) pairs[f]\n'
for n in ('beast', 'brother'): h += arr(n+'_size', [v for f in frames(n) for v in f[1:3]])+f'#define {n.upper()}S {len(frames(n))}\n'
open(f'{out}/gen.h', 'w').write(h); open(f'{out}/stage.bin', 'wb').write(blob); print('stage file', len(blob), 'bytes, from', sum(map(len, want.values())))
