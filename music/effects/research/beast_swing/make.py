"""Make the beast's swipe, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                          from the trimmed clips kept here
    python3 -I make.py SWISH9 SWISH11 ATTACK    cut the clips again first, from the three fetched files
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('stick', 0, 0, .20), ('thin', 1, 0, .10), ('grunt', 2, 7.00, .42), ('huff', 2, .12, .36)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def put(name, speed, peak, L, ms=12):     # a clip at another speed, with its loudest moment at a chosen second
    x = roar.slower(clip(name), speed)
    k = np.hanning(int(ms * R / 1000)); i = int(np.argmax(np.convolve(x * x, k, 'same'))) - int(peak * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return unit(np.pad(x, (0, max(0, int(L * R) - len(x))))[:int(L * R)])


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def body(L, at):            # the paw: a swung stick slowed down, so that it is thicker. Three speeds, so that it isn't one note
    return unit(.8 * put('stick', .68, at, L) + put('thin', .60, at - .005, L) + .5 * put('stick', 1.0, at + .03, L))


def claws(L, at, gap=.024): # three thin edges one behind the other, each lower and softer than the last
    x = sum(g * put('thin', s, at + i * gap, L, 6) for i, (s, g) in enumerate(((2.9, 1), (2.45, .85), (2.05, .7))))
    air = eq(put('stick', .62, at + .02, L), lambda f: high(f, 900, 8) * (f / 1000))     # the stick's own faint hiss, brought up
    return unit(unit(x) + .9 * unit(air))


def a():     # paw, claws, and a short grunt from the performer of the roar
    L = .30
    v = even(put('grunt', .80, .05, L), .35)
    x = body(L, .058) + .75 * claws(L, .048) + .6 * unit(eq(v, lambda f: high(f, 170) * bump(f, 700, .8, .6)))
    return shape(x, (0, 0), (.005, 1), (.15, 1), (.24, .4), (L, 0)), 2.2


def b():     # no voice: only air and claws
    L = .24
    x = body(L, .062) + .95 * claws(L, .046, .03)
    return shape(x, (0, 0), (.005, 1), (.18, 1), (L, 0)), 2.4


def c():     # the voice is the whoosh: a huff of breath swept up and down like a swing, over the paw
    L = .32
    v = even(put('huff', .78, .07, L), .5)
    t = np.arange(len(v)) / R
    chest, throat, hiss = (unit(eq(v, s)) for s in (lambda f: low(f, 450) * high(f, 150), lambda f: np.exp(-.5 * (np.log2(f / 850) / .5) ** 2), lambda f: high(f, 1300, 8)))
    env = lambda at, before, after: np.exp(-.5 * ((t - at) / np.where(t < at, before, after)) ** 2)
    x = .8 * chest * env(.07, .06, .09) + throat * env(.065, .03, .05) + .8 * hiss * env(.06, .025, .035) + .4 * body(L, .07)
    return shape(x, (0, 0), (.008, 1), (.22, .7), (L, 0)), 2.0


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 4: cut(sys.argv[1:])
    for how in (b,): roar.finish(*how(), how.__name__)
