#!/usr/bin/env python3
"""Reorders and packs the art and music that the game loads from its disk.
python3 stage.py BUILD PACKER      (writes BUILD/stage.bin and stage.h, from the files convert.py and forest.py made)
Packing is slow, so each part is kept in BUILD/packed and only done again when it changes."""
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
B, PACKER = sys.argv[1:]; P = f'{B}/packed'; os.makedirs(P, exist_ok=True)
def rd(n): return open(f'{B}/{n}.bin', 'rb').read()
A = open(f'{B}/assets.h').read()
def frames(n): return [tuple(map(int, x.split(','))) for x in re.search(n+r'_frames\[\] = \{(.*?)\};', A).group(1)[1:-1].split('},{')]

# Bytes are stored down each column, plane by plane, so that similar ones sit together. ../../loader/src/art.h puts them back
def picture(b, w, planes): return b''.join(b[p*w+x::planes*w] for x in range(w) for p in range(planes))
def figures(n): b = rd(n); return b''.join(picture(b[o:o+h*w*6], w*2, 3) for o, w, h, _, _ in frames(n))
def heroine(n):
    b = rd(n); out = b''
    for o, w, h, _, _ in frames('hero'):
        f = b[o:o+h*w*8]
        for c in range(w*2):
            for p in range(4): at = ((c & 6)+(p >> 1))*h*4; out += f[at+(p & 1)*2+(c & 1):at+h*4:4]
    return out
def guards(b): return b[0::4]+b[1::4]+b[2::4]+b[3::4]
def tiles(b): return b''.join(b[p*2+x::6] for p in range(3) for x in range(2))
def differences(b): return bytes((v-w) & 255 for v, w in zip(b, b'\0'+b))     # sound packs better as the change from one sample to the next

# The biggest first, so that the disk is still busy while they are rebuilt, and little is left to do when it finishes
parts = {'samples': differences(rd('samples')+rd('effects')), 'right': heroine('hero'), 'lines': b''.join(rd('lines')[k::4] for k in range(4)), 'guards': guards(rd('guards')), 'left': heroine('hero_left'), 'beast': figures('beast'), 'tiles': tiles(rd('tiles')),
         'brother': figures('brother'), 'back': picture(rd('back'), int(re.search(r'BACK_W=(\d+)', A)[1])//8, 2), 'music': rd('music'), 'map': rd('map')[0::2]+rd('map')[1::2]}
def pack(n):
    raw, z = f'{P}/{n}.bin', f'{P}/{n}.z'
    if not (os.path.exists(raw) and os.path.exists(z) and open(raw, 'rb').read() == parts[n]):
        if os.path.exists(z): os.remove(z)
        open(raw, 'wb').write(parts[n]); subprocess.run([PACKER, 'z', raw, z+'.new'], check=True, stdout=subprocess.DEVNULL); os.rename(z+'.new', z)
    return open(z, 'rb').read()
with ThreadPoolExecutor() as pool: packed = dict(zip(parts, pool.map(pack, parts)))
blob = b''; h = '// made by tools/stage.py: where each part is in the packed file. It is loaded in two goes, and the second starts at a new sector\n'; second = 0
for n in parts:
    if n == 'beast': h += f'#define PACKED_1 {len(blob)}\n'; second = len(blob)+511 & ~511; h += f'#define SECOND_SECTOR {second//512}\n'; whole = blob.ljust(second, b'\0'); blob = b''
    h += f'#define AT_{n.upper()} {len(blob)}\n'; blob += packed[n]+b'\0'*(len(packed[n]) & 1); print(f'{n:8} {len(parts[n]):7} {len(packed[n]):6}')
arr = lambda n, v: f'static const UBYTE {n}[] = {{{",".join(map(str, v))}}};\n'
hero = [f[2] for f in frames('hero')]
h += f'#define PACKED_2 {len(blob)}\n'; blob = whole+blob; h += f'#define FRAMES {len(hero)}\n#define TALLEST {max(hero)}\n'+arr('heights', hero)+arr('pairs', [f[1] for f in frames('hero')])+'#define PAIRS(f) pairs[f]\n'
for n in ('beast', 'brother'): h += arr(n+'_size', [v for f in frames(n) for v in f[1:3]])
open(f'{B}/stage.h', 'w').write(h); open(f'{B}/stage.bin', 'wb').write(blob); print('stage file', len(blob), 'bytes, from', sum(map(len, parts.values())))
