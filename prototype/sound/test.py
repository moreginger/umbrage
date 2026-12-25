#!/usr/bin/env python3
"""Unpacks test sounds on an emulated A500 and checks every sample. python3 test.py [raw signed 8-bit files to try as well]
Needs KICKSTART, a Kickstart 1.3 file, and the amiga-debug extension for VS Code. The emulator is driven by the loader test's code: ../loader/test.py"""
import glob, os, re, struct, subprocess, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/build'; L = HERE+'/../loader'; os.makedirs(B, exist_ok=True); files = sys.argv[1:]; sys.argv[1:] = []
TOOLS = os.environ.setdefault('TOOLS', (sorted(glob.glob(os.path.expanduser('~/.vscode/extensions/bartmanabyss.amiga-debug-*/bin/linux'))) or [''])[-1]); os.environ['PATH'] = TOOLS+'/opt/bin:'+os.environ['PATH']
sys.path[:0] = [L, HERE]
import sound
from test import Emulator
r = np.random.RandomState(1); t = np.arange(4000); raw = lambda a: np.clip(np.round(a), -128, 127).astype(np.int8).tobytes()
cases = {'shortest': b'\x7f\x80', '62 samples': raw(r.randn(62)*20), '64 samples': raw(r.randn(64)*20), '66 samples': raw(r.randn(66)*20), 'silence': bytes(1000), 'noise': r.bytes(6000), 'loudest square wave': raw(np.where(t//9 & 1, 127, -128)),
         'sine': raw(np.sin(t/7)*127), 'fading noise': raw(r.randn(4000)*90*np.exp(-t/900)), **{os.path.basename(f): open(f, 'rb').read()[:60000] for f in files}}
packed = [sound.pack(b) for b in cases.values()]; at = np.cumsum([0]+[len(p) for p in packed]).tolist(); arr = lambda n, v: f'static const ULONG {n}[] = {{{",".join(map(str, v))}}};\n'
open(B+'/cases.bin', 'wb').write(b''.join(packed)); open(B+'/cases.h', 'w').write(f'enum {{ CASES={len(cases)} }};\n'+arr('at', at[:-1])+arr('samples', map(len, cases.values()))+f'static const UBYTE packed[] __attribute__((aligned(4))) = {{\n#embed "{B}/cases.bin"\n}};\n')
run = lambda *a: subprocess.run(['m68k-amiga-elf-gcc', *'-m68000 -O2 -nostdlib -ffreestanding -Wall -Wextra -fomit-frame-pointer -fno-tree-loop-distribution'.split(), f'-I{L}/../step2/src/support', f'-I{B}', *a], check=True)
run('-c', HERE+'/test/main.c', '-o', B+'/main.o'); run('-c', HERE+'/src/unsound.s', '-o', B+'/unsound.o'); run('-c', L+'/src/start.s', '-o', B+'/start.o'); objs = [f'{B}/{n}.o' for n in ('start', 'main', 'unsound')]; run(f'-Wl,--no-warn-rwx-segments,-T,{L}/src/link.ld', *objs, '-o', B+'/test.elf')
subprocess.run([sys.executable, L+'/check.py', B+'/test.elf'], check=True); run(f'-Wl,--no-warn-rwx-segments,-T,{L}/src/link.ld', '-Wl,--oformat=binary', *objs, '-o', B+'/test.bin'); prog = open(B+'/test.bin', 'rb').read(); size = len(prog)+511 & ~511; assert size < 0x1c000, 'too much to test at once'
run('-Wa,--defsym,SIZE=%d' % size, '-c', L+'/src/boot.s', '-o', B+'/boot.o'); run('-Wl,-Ttext=0,-e,0', '-Wl,--oformat=binary', B+'/boot.o', '-o', B+'/boot.bin')
boot = bytearray(open(B+'/boot.bin', 'rb').read().ljust(1024, b'\0')); struct.pack_into('>I', boot, 4, 0); s = 0
for (v,) in struct.iter_unpack('>I', boot): s += v; s = (s & 0xffffffff)+(s >> 32)
struct.pack_into('>I', boot, 4, ~s & 0xffffffff); d = bytearray(901120); d[:1024] = boot; d[1024:1024+len(prog)] = prog; open(B+'/test.adf', 'wb').write(d)
res = int(re.search(r'^(\w{8}) .* res$', subprocess.run(['m68k-amiga-elf-objdump', '-t', B+'/test.elf'], capture_output=True, text=True).stdout, re.M)[1], 16); e = Emulator(B+'/test.adf', 2891); bad = 0
try:
    for _ in range(40):
        e.run(1); v = struct.unpack(f'>{len(cases)+1}IH', e.read(res, 4*len(cases)+6))
        if v[0] == 0x554d5344 and v[-1]: break
    else: sys.exit('it never finished')
    out = 0xc00000
    for (name, b), p, lines in zip(cases.items(), packed, v[1:]):
        got = b''.join(e.read(out+i, min(4096, len(b)+8-i)) for i in range(0, len(b)+8, 4096)); right = got == b+b'\xa5'*8; bad += not right; out += len(b)+8
        print(f'{name:20} {len(b):6} samples in {len(p):6} bytes, {lines*1000/15734:7.1f} ms   {"every sample right" if right else "WRONG"}')
finally: e.close()
sys.exit(bad)
