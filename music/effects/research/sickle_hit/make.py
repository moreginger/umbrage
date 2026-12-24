"""Make the sickle biting into the beast, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                     from the trimmed clips kept here
    python3 -I make.py MEAT MELON SLASH    cut the clips again first, from the three fetched files (101733, 411743, 35213)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('chop', 0, 2.20, .30), ('chop2', 0, 3.38, .30), ('melon', 1, .46, .24), ('slash', 2, 0, .30)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def hit(name, L, speed=1, at=.002, part=.25):     # a clip at another speed, its blow starting at a chosen second. part: how loud counts as the start
    x = roar.slower(clip(name), speed)
    i = int(np.argmax(np.abs(x) > part * np.abs(x).max())) - int(at * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return unit(np.pad(x, (0, int(L * R)))[:int(L * R)])


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def a():     # two real cuts at the same instant: a knife chopping meat for the weight, a knife into a melon for the edge and the wet
    L = .20
    x = unit(eq(hit('chop', L), lambda f: low(f, 1100) * bump(f, 260, .5, .4) * high(f, 140)))
    y = unit(even(eq(hit('melon', L), lambda f: high(f, 900)), .75, 12))
    y = shape(y, (0, 1), (.03, .8), (.075, .55), (.105, 0), (L, 0))         # stops before the knife's own ring near 2.6 kHz
    return shape(x + 1.6 * y, (0, 0), (.001, 1), (.07, .9), (.13, .4), (L, 0)), 2.4


def b():     # one recording, nothing added: the knife chopping meat, with its upper half brought up
    L = .20
    x = eq(hit('chop2', L, .94), lambda f: 1 + 2.2 * high(f, 1000))
    return shape(x, (0, 0), (.001, 1), (.06, .9), (.12, .4), (L, 0)), 1.6


def c():     # the blow, then the blade drawn through: foley of a slash in flesh, slowed so that it stays below 3.7 kHz
    L = .27
    x = unit(eq(hit('chop', L, .92), lambda f: low(f, 1500) * bump(f, 230, .5, .5)))
    x = shape(x, (0, 1), (.05, .9), (.11, .3), (L, 0))
    y = unit(even(eq(hit('slash', L, .72, .004, .5), lambda f: high(f, 700) * low(f, 2600)), .4, 20))
    y = shape(y, (0, .5), (.03, .45), (.075, 1), (.13, .8), (.2, .3), (L, 0))
    return shape(x + 1.15 * y, (0, 0), (.001, 1), (.2, 1), (L, 0)), 1.7


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 4: cut(sys.argv[1:])
    for how in (a,): roar.finish(*how(), how.__name__)
