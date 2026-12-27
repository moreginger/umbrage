"""python3 check.py FILE.elf     Stops the build if the compiler has made its known mistake with copying loops.
GCC 15.1 can write "move.w (a0)+,(0,a0,d0.l)". The 68000 moves a0 on before it works out the target, so everything lands one place late."""
import re, subprocess, sys
def read(*part): return [(int(m[1], 16), m[2], l) for l in subprocess.run(['m68k-amiga-elf-objdump', '-d', *part, sys.argv[1]], capture_output=True, text=True, check=True).stdout.splitlines() if (m := re.match(r' *([0-9a-f]+):\t([0-9a-f ]+)', l))]
lines = read()
word = {at+2*i: int(w, 16) for at, ws, _ in lines for i, w in enumerate(ws.split())}
tables = []                                                                    # a switch jumps through a table that is in the middle of the code, and that isn't code
for at, _, l in lines:
    if m := re.search(r'\tjmp \(([0-9a-f]+) <.*,pc,d', l):
        x = start = int(m[1], 16); end = start+0x7fff
        while x < end and x in word: v = word[x]; end = min(end, start+v) if 0 < v < 0x8000 else end; x += 2
        tables.append((start, end))
for start, end in tables: lines = [x for x in lines if not start <= x[0] < end+64]+read(f'--start-address={end}', f'--stop-address={end+64}')   # read on from the end of the table, not from inside its last number
bad = [l for at, _, l in lines if re.search(r'\t\S+ \((a[0-7])\)\+,\(?[^\t]*\b\1\b', l) and 'cmp' not in l]
print('\n'.join(bad)); sys.exit(f'{len(bad)} copies go wrong: see check.py' if bad else 0)
