"""Make the heroine's jump, a.wav and b.wav, and her effort when climbing, c.wav, beside this file.
Uses the filters in ../stunned/make.py, so that she stays the same girl.

    python3 -I make.py                              from the trimmed clips kept here
    python3 -I make.py JUMP1 JUMP2 DIRT CLOTH       cut the clips again first, from the four fetched files (Type 2/jump1, Type 2/jump2, 319224, 280205)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('stunned', f'{HERE}/../stunned/make.py')
st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
st.HERE = HERE              # so that it reads and writes here
R, clip, unit, level, eq, faster, fit, bump, high, low, even, shape = (getattr(st, k) for k in 'R clip unit level eq faster fit bump high low even shape'.split())
GIRL = 1.06                 # the speed-up of the chosen stunned/c.wav
CLIPS = [('jump1', 0, .23, 0), ('jump2', 0, .23, 0), ('scuff', 8.70, .16, 25), ('cloth', 2.58, .12, 6)]     # name, start, seconds, gain in dB


def cut(paths):
    for (name, start, secs, gain), path in zip(CLIPS, paths):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', path, '-ac', '1', '-af', f'volume={gain}dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def a():     # her voice alone: a puff of breath with a short, light note in it
    L = .115
    v = even(faster(clip('jump1', .034), GIRL), .25)
    return shape(fit(level(v), L), (0, 0), (.006, 1), (.06, 1), (.09, .7), (L, 0)), 1.1


def b():     # no voice: a foot grinding into earth and leaving it, then one flick of cloth
    L = .13
    x = unit(eq(even(faster(clip('scuff', .052), 1.15), .3), lambda f: high(f, 200) * bump(f, 450, .7, .5) * low(f, 2600)))
    y = unit(eq(faster(clip('cloth', .020), 1.0), lambda f: high(f, 600, 8) * low(f, 2800)))
    x = shape(fit(x, L), (0, 0), (.006, .5), (.04, 1), (.062, 1), (.08, 0), (L, 0))
    return x + .55 * shape(fit(y, L, .068), (0, 1), (.09, 1), (L, 0)), 1.3


def c():     # for climbing and for pulling her brother up, at normal speed: lower and longer, pitch rising as she strains
    L = .15
    v = even(faster(clip('jump2', .030), GIRL), .25)
    return shape(fit(level(v), L), (0, 0), (.012, .8), (.06, 1), (.11, 1), (L, 0)), 1.1


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (a, c): st.finish(*how(), how.__name__)
