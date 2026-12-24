"""Make the parry, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                               from the trimmed clips kept here
    python3 -I make.py CLASH CLASH2 KNIVES PLATE   cut the clips again first, from the four fetched files (326841, 326848, 118796, 386113)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('clash', 0, 0, .30), ('clash2', 1, 0, .30), ('knives', 2, .07, .32), ('plate', 3, 0, .40)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def hit(name, L, speed=1, at=.001, part=.25):     # a clip at another speed, its blow starting at a chosen second. part: how loud counts as the start
    x = roar.slower(clip(name), speed)
    i = int(np.argmax(np.abs(x) > part * np.abs(x).max())) - int(at * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return unit(np.pad(x, (0, int(L * R)))[:int(L * R)])


def low(f, at, order=8): return 1 / np.sqrt(1 + (f / at) ** order)


def a():     # one recording, nothing added: two steel spatulas struck together, at half speed, to bring the brightness above 3.7 kHz down to where it is heard
    L = .38
    x = even(eq(hit('clash', L, .5), lambda f: high(f, 500) * bump(f, 1700, .35, .7)), .1, 20)
    return shape(x, (0, 0), (.0005, 1), (.03, 1), (.26, .7), (L, 0)), 1.6


def b():     # two recordings: another clash of the spatulas for the blow, two knives for a clear ring
    L = .40
    x = unit(eq(hit('clash2', L, .6), lambda f: high(f, 500)))
    x = shape(x, (0, 1), (.03, .8), (.12, .25), (.2, 0), (L, 0))
    y = unit(eq(hit('knives', L, .6), lambda f: high(f, 700) * bump(f, 1200, .4, .8)))
    return shape(x + .9 * y, (0, 0), (.0005, 1), (.05, 1), (.2, .75), (L, 0)), 1.7


# pitch, how fast it fades, loudness: spaced like the parts measured in the spatulas and knives, with none a simple multiple of another
RING = [(1063, 11, .7), (1391, 13, .8), (1764, 9, 1), (1783, 10, .7), (2237, 14, .9), (2618, 15, .8), (2641, 17, .6), (3089, 19, .7), (3377, 22, .6)]


def c():     # a hammer on a steel plate for the blow, lower and heavier than the clashes, and a calculated ring
    L = .36
    x = unit(eq(hit('plate', L, .9), lambda f: high(f, 450)))
    x = shape(x, (0, 1), (.06, .9), (.15, .4), (L, 0))
    t = np.arange(int(L * R)) / R
    y = unit(sum(g * np.sin(2 * np.pi * f * t + 2.4 * k) * np.exp(-d * t) for k, (f, d, g) in enumerate(RING)))
    return shape(x + .75 * y, (0, 0), (.0005, 1), (.2, .8), (L, 0)), 1.8


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (c,): roar.finish(*how(), how.__name__)
