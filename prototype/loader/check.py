"""python3 check.py FILE.elf     Stops the build if the compiler has made its known mistake with copying loops.
GCC 15.1 can write "move.w (a0)+,(0,a0,d0.l)". The 68000 moves a0 on before it works out the target, so everything lands one place late."""
import re, subprocess, sys
code = subprocess.run(['m68k-amiga-elf-objdump', '-d', sys.argv[1]], capture_output=True, text=True, check=True).stdout
bad = [l for l in code.splitlines() if re.search(r'\t\S+ \((a[0-7])\)\+,\(?[^\t]*\b\1\b', l) and 'cmp' not in l]
print('\n'.join(bad)); sys.exit(f'{len(bad)} copies go wrong: see check.py' if bad else 0)
