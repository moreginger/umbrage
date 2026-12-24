"""Make her arrow sticking in wood, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                       from the trimmed clips kept here
    python3 -I make.py KNIFE DOOR KINDLING   cut the clips again first, from the three fetched files (196563, 124431, 320733)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('knife', 0, .25, .20), ('door', 1, 6.12, .34), ('door2', 1, 1.48, .36), ('kindling', 2, .605, .15)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def put(name, L, speed, floor, at=.002, part=.3):     # a clip at another speed, without its low part, its first loud moment at a chosen second
    x = unit(eq(roar.slower(clip(name), speed), lambda f: high(f, floor, 8) * low(f, 3800, 12)))
    i = int(np.argmax(np.abs(x) > part)) - int(at * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return np.pad(x, (0, int(L * R)))[:int(L * R)]


def later(name, L, speed, skip, floor):     # only the quivering part of a clip, brought to one level. The window is longer than a beat, so the beats stay
    x = roar.slower(clip(name)[int(skip * R):], speed)
    x = unit(even(eq(x, lambda f: high(f, floor, 8) * low(f, 3600, 12)), .9, 70))
    return np.pad(x, (0, int(L * R)))[:int(L * R)]


def a():     # a real knife point going into wood, then a real board quivering, both sped up
    L = .24
    x = put('knife', L, 1.4, 700)
    x = shape(eq(x, lambda f: bump(f, 2000, .7, 1.2)), (0, 1), (.012, 1), (.04, .35), (.07, 0), (L, 0))
    y = shape(later('door', L, 1.25, .10, 480), (0, 0), (.012, .3), (.03, 1), (.09, .8), (.19, .3), (L, 0))
    return unit(x) + .36 * y, 2.0


def b():     # one recording, nothing added: a cupboard door slammed and left to quiver, its quiet end brought up
    L = .28
    x = even(put('door2', L, 1.15, 550), .8, 70)
    return shape(eq(x, lambda f: bump(f, 2100, .6, .8)), (0, 1.6), (.012, 1.3), (.03, .6), (.06, .5), (.15, .5), (.22, .3), (L, 0)), 1.8


def c():     # an axe in dry kindling, then a calculated shaft: a rod held at one end, whose higher tones swell twice in each swing. Nothing slides in pitch
    L = .21
    x = put('kindling', L, .85, 600)
    x = shape(x, (0, 1), (.02, 1), (.05, .4), (.08, 0), (L, 0))
    t = np.arange(int(L * R)) / R; swing = 27.
    y = 0
    for times, loud, fade in ((34.4, 1, 14), (56.8, .6, 24), (84.9, .4, 38)):       # the rod's tones, as multiples of its swing
        y = y + loud * np.exp(-fade * t) * np.sin(2 * np.pi * swing * times * t + .35 * times / 34 * np.sin(2 * np.pi * swing * t))
    y = unit(y * (.06 + .94 * np.abs(np.sin(2 * np.pi * swing * t)) ** 1.5))
    return unit(x) + .36 * shape(y, (0, 0), (.006, 1), (.14, 1), (L, 0)), 2.0


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 4: cut(sys.argv[1:])
    for how in (a,): roar.finish(*how(), how.__name__)
