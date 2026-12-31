#!/usr/bin/env python3
"""Reorders and packs the art and music that the game loads from its disk.
python3 stage.py BUILD PACKER      (writes BUILD/stage.bin and stage.h, from the files convert.py and music/build.py made)
Packing is slow, so each part is kept in BUILD/packed and only done again when it changes."""
import os, re, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../sound'))
import sound
B, PACKER = sys.argv[1:]; P = f'{B}/packed'; os.makedirs(P, exist_ok=True)
def rd(n): return open(f'{B}/{n}.bin', 'rb').read()
A = open(f'{B}/assets.h').read()
def frames(n): return [tuple(map(int, x.split(','))) for x in re.search(n+r'_frames\[\] = \{(.*?)\};', A).group(1)[1:-1].split('},{')]

# Bytes are stored down each column, plane by plane, so that similar ones sit together. ../../loader/src/art.h puts them back
def picture(b, w, planes): return b''.join(b[p*w+x::planes*w] for x in range(w) for p in range(planes))
def only(n, stage): return [frames(n)[int(k)] for k in re.search(rf'{n}_{stage}_BYTES=.*: ([\d ]+)', A, re.I)[1].split()]
def figures(n, stage=None):
    """stage: only the pictures that this stage needs, which are counted back from the others."""
    b = rd(f'{n}_{stage}' if stage else n); return b''.join(picture(b[o:o+h*w*6], w*2, 3) for o, w, h in [(o+len(b)*(o < 0), w, h) for o, w, h, _, _ in (only(n, stage) if stage else [f for f in frames(n) if f[0] >= 0])])
def heroine(n):
    b = rd(n); out = b''
    for o, w, h, _, _ in frames('hero'):
        f = b[o:o+h*w*8]
        for c in range(w*2):
            for p in range(4): at = ((c & 6)+(p >> 1))*h*4; out += f[at+(p & 1)*2+(c & 1):at+h*4:4]
    return out
def guards(b): return b[0::4]+b[1::4]+b[2::4]+b[3::4]
def tiles(b): return b''.join(b[p*2+x::6] for p in range(3) for x in range(2))
def mirrored(b):
    """What the heroine's pictures would be if she were only the mirror image of these."""
    b = np.frombuffer(b, np.uint8); out = []; at = 0
    for _, w, h, _, _ in frames('hero'): out.append(BACKWARDS[b[at:at+8*w*h].reshape(w*2, -1)[::-1]].tobytes()); at += 8*w*h
    return b''.join(out)
BACKWARDS = np.array([int(f'{i:08b}'[::-1], 2) for i in range(256)], np.uint8)
def changes(b, c): return (np.frombuffer(b, np.uint8) ^ np.frombuffer(c, np.uint8)).tobytes()

# The biggest first, so that the disk is still busy while they are rebuilt, and little is left to do when it finishes.
# Both of the heroine's directions are drawn on their own. The left one is stored as its changes from the mirrored right one, which are few
right = heroine('hero')
parts = {'samples': rd('samples')+rd('effects'), 'right': right, 'lines': b''.join(rd('lines')[k::4] for k in range(4)), 'guards': guards(rd('guards')), 'lent': rd('lent'), 'left': changes(heroine('hero_left'), mirrored(right)), 'beast': figures('beast'),
         'brother': figures('brother')}
parts['forest_more'] = figures('beast', 'forest'); parts['village_more'] = figures('beast', 'village'); parts['forest_sound'] = rd('brambles'); parts['village_fog'] = rd('village_fog')
STAGES = 'forest', 'village'                                                   # then what belongs to one stage
for n in STAGES: parts.update({n+'_music': rd(n+'_music'), n+'_voice': rd(n+'_voice'), n+'_tiles': tiles(rd(n+'_tiles')) if n == 'forest' else rd(n+'_tiles'), **({n+'_back': picture(rd(n+'_back'), int(re.search(r'BACK_W=(\d+)', A)[1])//8, 2)} if n == 'forest' else {}), n+'_tables': rd(n+'_tables'), n+'_map': rd(n+'_map')[0::2]+rd(n+'_map')[1::2]})
def pack(n):
    f = f'{P}/{n}'; b = parts[n]; kind, tool = ('.sound', sound.__file__) if n == 'samples' else ('.zx5', PACKER)      # sound has a packer of its own: ../../sound
    if not (os.path.exists(f+kind) and os.path.getmtime(f+kind) > os.path.getmtime(tool) and os.path.exists(f+'.bin') and open(f+'.bin', 'rb').read() == b):
        open(f+'.bin', 'wb').write(b)
        if n == 'samples': p = sound.pack(b); open(f+kind, 'wb').write(p)
        else: subprocess.run([PACKER, f+'.bin', f+kind], check=True, stdout=subprocess.DEVNULL)
    return open(f+kind, 'rb').read()
first = [f'hint{i}' for i in range(int(re.search(r'HINTS=(\d+)', A)[1]))]+['credits', 'title']; parts.update((n, rd(n)) for n in first)    # these load before the stage: see src/title.h
with ThreadPoolExecutor() as pool: packed = dict(zip(parts, pool.map(pack, parts)))
h = '// made by tools/stage.py: where each part is in the packed file. It is loaded in goes, and each starts at a new sector: 1 and 2 are what all the stages share\n'
pages = b''; at = []
for n in first[:-1]: at.append(len(pages)); pages += packed[n]; print(f'{n:8} {len(parts.pop(n)):7} {len(packed[n]):6}')
h += f'#define PACKED_HINTS {len(pages)}\n#define AT_CREDITS {at.pop()}\nstatic const UWORD hint_at[] = {{{",".join(map(str, at))}}};\n'; pages += bytes(-len(pages) % 512); h += f'#define HINT_SECTORS {len(pages)//512}\n'
n = 'title'; print(f'{n:8} {len(parts.pop(n)):7} {len(packed[n]):6}'); pages += packed[n]; h += f'#define PACKED_TITLE {len(packed[n])}\n#define TITLE_SECTORS {-(-len(packed[n])//512)}\n'; pages += bytes(-len(pages) % 512)      # the picture comes after them
goes = {'1': ['samples', 'right', 'lines', 'guards', 'lent', 'left'], '2': ['beast', 'brother']}; goes.update((n.upper(), [k for k in parts if k.startswith(n+'_')]) for n in STAGES); blob = b''
for go, names in goes.items():
    blob += bytes(-len(blob) % 512); start = len(blob); h += f'#define SECTOR_{go} {start//512}\n'
    for n in names: h += f'#define AT_{n.upper()} {len(blob)-start}\n'; blob += packed[n]+b'\0'*(len(packed[n]) & 1); print(f'{n:14} {len(parts[n]):7} {len(packed[n]):6}')
    h += f'#define PACKED_{go} {len(blob)-start}\n'
arr = lambda n, v: f'static const UBYTE {n}[] = {{{",".join(map(str, v))}}};\n'
hero = [f[2] for f in frames('hero')]
h += f'#define FRAMES {len(hero)}\n#define TALLEST {max(hero)}\n'+arr('heights', hero)+arr('pairs', [f[1] for f in frames('hero')])+'#define PAIRS(f) pairs[f]\n'
for n in ('beast', 'brother'): h += arr(n+'_size', [v for f in frames(n) if f[0] >= 0 for v in f[1:3]])
for n in STAGES: h += arr(n+'_more_size', [v for f in only('beast', n) for v in f[1:3]])
open(f'{B}/stage.h', 'w').write(h); open(f'{B}/stage.bin', 'wb').write(pages+blob); print('stage file', len(blob), 'bytes, from', sum(map(len, parts.values())))
