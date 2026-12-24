"""Make the beast's leap, a.wav to f.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                                      from the trimmed clips kept here
    python3 -I make.py ATTACK GRUNT3                        cut the clips of a, b, c again first, from the two fetched files
    python3 -I make.py HOG HORSE LEAVES DIRT SOIL           the same for d, e, f: FSD50K 257858, 400702, 422751, 353799, 386007
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('heave', 0, 5.34, .42), ('huff', 0, .10, .36), ('closed', 1, .12, .40)]     # name, which file, start, seconds
CLIPS2 = [('hog', 0, 14.68, .44, -5), ('blow', 1, 17.84, .40, 3), ('leaves', 2, .03, .35, -1), ('dirt', 3, 4.17, .45, 9), ('dirt2', 3, 5.13, .48, 9), ('knock', 4, .635, .15, -1)]     # and gain in dB


def cut(paths, clips):
    for name, which, start, secs, gain in clips:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', f'volume={gain}dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def bend(x, start, L, *points):     # tape whose speed changes: (second in the result, speed)
    speed = np.interp(np.arange(int(L * R)) / R, *zip(*points))
    return np.interp(start * R + np.cumsum(speed) - speed[0], np.arange(len(x)), x, right=0)


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def push(L, at):            # the feet leaving the ground: a dull knock that falls from 190 to 95 Hz, with a little soft noise
    t = np.arange(int(L * R)) / R - at
    f = 95 + 95 * np.exp(-np.maximum(t, 0) / .04)
    tone = np.sin(2 * np.pi * np.cumsum(f) / R)
    dirt = unit(eq(np.random.default_rng(5).standard_normal(len(t)), lambda f: high(f, 150) * low(f, 500)))
    env = np.clip(t / .006, 0, 1) * np.exp(-np.maximum(t, 0) / .06)
    return np.tanh(2 * (tone + .8 * dirt) * env)


def close(x, start, end, at):      # the mouth shuts: everything above `at` fades away between two moments
    t = np.interp(np.arange(len(x)) / R, (start, end), (0, 1))
    return x * (1 - t) + eq(x, lambda f: low(f, at)) * t


def a():     # one clip of the roar's performer, nothing added: a throat straining in slow pulses, let go in a burst, then shut
    L = .34
    v = even(bend(clip('heave'), .10, L, (0, .74), (.10, .78), (L, .60)), .45)
    x = close(eq(v, lambda f: high(f, 120) * bump(f, 350, .7, .6) * low(f, 1300, 2)), .14, .26, 550)
    return shape(x, (0, 0), (.006, .8), (.08, 1.1), (.18, 1.3), (.28, .45), (L, 0)), 2.4


def b():     # a snort of breath by the same performer over the push-off
    L = .32
    v = even(bend(clip('huff'), .03, L, (0, .82), (.1, .78), (L, .62)), .4)
    x = unit(close(eq(v, lambda f: high(f, 150) * bump(f, 450, .7, .5)), .12, .24, 700)) + .28 * push(L, .012)
    return shape(x, (0, 0), (.006, 1), (.14, 1), (.23, .4), (L, 0)), 2.2


def c():     # another performer, mouth closed: a voiced grunt with a clear low note that falls
    L = .30
    v = even(bend(clip('closed'), .06, L, (0, .75), (.06, .85), (L, .55)), .3)
    x = eq(v, lambda f: high(f, 130) * bump(f, 550, .8, 1.5))
    return shape(x, (0, 0), (.006, .9), (.06, 1.1), (.13, .9), (.22, .4), (L, 0)), 2.0


# The second round. a, b and c were pieces cut out of longer growls; these are whole events, from the first moment to the last.

def grain(x, amount, ms=7):     # the opposite of even(): deepens the quick ups and downs, so that lumps and claws stand out of the wash
    k = np.hanning(int(ms * R / 1000)); w = np.hanning(int(8 * ms * R / 1000))
    e, slow = (np.sqrt(np.convolve(x * x, k / k.sum(), 'same')) for k in (k, w))
    return x * (e / (slow + .02 * slow.max())) ** amount


def d():     # one real animal's whole grunt, nothing added: it swells, lets go, and the breath runs out
    L = .37
    v = even(even(bend(clip('hog'), .034, L, (0, .80), (.18, .76), (L, .90)), .4), .35, 18)
    x = eq(v, lambda f: high(f, 140, 6) * bump(f, 600, .8, .8))
    return shape(x, (0, 0), (.004, 1), (.10, 1), (.18, 1.4), (.24, .8), (.31, .4), (L, 0)), 2.6


def ground(L):       # paws dig in and tear away: a knock on real soil, then earth and leaves from real steps, slowed so that the lumps grow
    def at(name, s, speed, start): return roar.fit(roar.slower(clip(name), speed)[int(start * R):], L, s)
    lumps = unit(grain(even(at('dirt2', 0, .62, .04), .4) + .9 * even(at('dirt', .03, .50, .06), .4), .9))
    leaves = unit(grain(at('leaves', .01, .50, .06), .6))
    x = unit(eq(lumps, lambda f: high(f, 170) * bump(f, 700, .9, 1.5) * low(f, 2200, 3))) + .7 * unit(eq(leaves, lambda f: high(f, 300) * low(f, 2600, 3)))
    knock = eq(at('knock', 0, .60, .02), lambda f: high(f, 130) * low(f, 700))
    return unit(x) + .5 * shape(unit(knock), (0, 1), (.05, .6), (.09, 0), (L, 0))


def rush(L, at, before, after, f0, f1):      # the air of a big body going up: noise in a band that rises
    n = int(L * R); t = np.arange(n) / R; r = np.random.default_rng(7).standard_normal(n)
    low_, high_ = (unit(eq(r, lambda f: np.exp(-.5 * (np.log2(f / c) / .45) ** 2))) for c in (f0, f1))
    m = np.clip((t - at + before) / (before + after), 0, 1)
    return (low_ * (1 - m) + high_ * m) * np.exp(-.5 * ((t - at) / np.where(t < at, before, after)) ** 2)


def e():     # no voice: paws dig in and tear away, then the body's air
    L = .38
    x = shape(unit(ground(L)), (0, 0), (.003, 1), (.05, .9), (.12, 1.1), (.17, .4), (.26, .1), (L, 0)) + .38 * rush(L, .20, .045, .075, 280, 700)
    return shape(x, (0, 1), (.32, .8), (L, 0)), 2.2


def f():     # the scrape first, then a real horse's snort: a blast of breath with fluttering nostrils
    L = .40
    s = shape(unit(ground(L)), (0, 0), (.003, 1), (.08, 1), (.12, .2), (.17, 0), (L, 0))
    v = eq(roar.fit(even(roar.slower(clip('blow'), .84), .35)[int(.02 * R):], L, .115), lambda f: high(f, 170) * bump(f, 600, .8, 1) * low(f, 2600, 2))
    v = shape(unit(v), (0, 0), (.115, 0), (.13, 1), (.24, 1), (.32, .5), (L, 0))
    return 1.4 * s + v, 2.2


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 3: cut(sys.argv[1:], [c + (-5,) for c in CLIPS])
    if len(sys.argv) == 6: cut(sys.argv[1:], CLIPS2)
    for how in (e,): roar.finish(*how(), how.__name__)
