"""Make the arrow striking the beast, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                              from the trimmed clips kept here
    python3 -I make.py ARROW BLOCK SPLAT DOUGH      cut the clips again first, from the four fetched files (249160, 321810, 360942, 71274)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('arrow', 0, 10.39, .18), ('block', 1, .08, .20), ('splat', 2, 0, .25), ('dough', 3, .08, .22)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def put(name, L, speed=1, at=.002, part=.3, floor=90):     # a clip at another speed, without its rumble, its first loud moment at a chosen second
    x = unit(eq(roar.slower(clip(name), speed), lambda f: high(f, floor, 8) * low(f, 3800, 12)))
    i = int(np.argmax(np.abs(x) > part)) - int(at * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return np.pad(x, (0, int(L * R)))[:int(L * R)]


def a():     # a real arrow for the point, an arm being struck for the body behind it, and a little wet as it goes in
    L = .16
    x = unit(eq(even(put('arrow', L), .35, 20), lambda f: low(f, 2000) * bump(f, 420, .7, .8)))
    y = unit(eq(even(put('block', L, 1.5), .3, 20), lambda f: low(f, 700) * high(f, 150) * bump(f, 300, .6, 1)))
    z = unit(eq(put('splat', L, 1.1, .012), lambda f: high(f, 500) * low(f, 1500)))
    z = shape(z, (0, 0), (.01, .3), (.02, 1), (.05, .7), (.085, 0), (L, 0))
    return shape(x + 1.0 * y + .6 * z, (0, 0), (.001, 1), (.05, .9), (.1, .4), (L, 0)), 2.2


def b():     # one recording, nothing added: a real arrow into a target, its quiet end brought up and its top softened by distance
    L = .13
    x = eq(even(put('arrow', L, .9), .55, 20), lambda f: low(f, 1900) * bump(f, 330, .7, 1.4))
    return shape(x, (0, 0), (.001, 1), (.04, 1), (.08, .45), (L, 0)), 2.0


def c():     # the wet one, no arrow in it: a burst of dough, faster, so that a small speaker can play its low part, then a splat that carries on after it
    L = .20
    x = unit(eq(even(put('dough', L, 1.6), .6, 25), lambda f: high(f, 160) * low(f, 1800) * bump(f, 380, .8, 1.2)))
    x = shape(x, (0, 1), (.03, 1), (.09, .3), (L, 0))
    y = unit(even(eq(put('splat', L, .9, .02), lambda f: high(f, 550) * low(f, 1700)), .4, 15))
    y = shape(y, (0, 0), (.02, .5), (.045, 1), (.09, .7), (.14, .25), (L, 0))
    return shape(x + .42 * y, (0, 0), (.001, 1.2), (.01, 1), (.14, .8), (L, 0)), 1.9


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (b,): roar.finish(*how(), how.__name__)
