"""Make the landing, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                                  from the trimmed clips kept here
    python3 -I make.py FOREST TWIGS BODY DIRT       cut the clips again first, from the four fetched files (422751, 320512, 389665, 319224)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('forest', 0, .03, .40, 0), ('twigs', 1, 4.37, .24, 3), ('body', 2, .43, .45, 0), ('dirt', 3, 9.03, .26, 20)]     # name, which file, start, seconds, gain in dB


def cut(paths):
    for name, which, start, secs, gain in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', f'volume={gain}dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def put(name, L, start, speed=1, at=0):     # a clip from `start` (its own seconds) at another speed, placed at a chosen second
    return roar.fit(roar.slower(clip(name)[int(start * R):], speed), L, at)


def grain(x, amount, ms=5):     # deepens the quick ups and downs, so that leaves crackle and don't hiss
    k, w = np.hanning(int(ms * R / 1000)), np.hanning(int(8 * ms * R / 1000))
    e, slow = (np.sqrt(np.convolve(x * x, k / k.sum(), 'same')) for k in (k, w))
    return x * (e / (slow + .02 * slow.max())) ** amount


def a():     # one recording, nothing added: somebody landing among leaves, a little faster for a lighter girl, its leaves brought up beside its thump
    L = .125
    x = even(put('forest', L, .070, 1.25), .35, 20)
    thump = eq(x, lambda f: high(f, 140, 6) * bump(f, 280, .5, .6) * low(f, 600))
    x = thump + 2.2 * grain(eq(x, lambda f: high(f, 600) * low(f, 2400)), .8)
    return shape(x, (0, 0), (.003, 1), (.05, 1), (.085, .6), (L, 0)), 1.5


def b():     # one running step on earth, and twigs that give way under it
    L = .13
    x = unit(eq(even(put('dirt', L, .066, 1.1), .4, 20), lambda f: high(f, 140, 6) * bump(f, 260, .6, .8) * low(f, 1500)))
    y = unit(eq(even(put('twigs', L, .070, 1.25, .012), .7, 12), lambda f: high(f, 700) * low(f, 2600)))
    return shape(x + .9 * y, (0, 0), (.003, 1), (.05, 1), (.09, .6), (L, 0)), 1.7


def c():     # for the beast alone: a whole body hitting the ground, and the leaves of `a` slower under it
    L = .25
    x = unit(eq(put('body', L, .100, 1.05), lambda f: high(f, 120, 6) * bump(f, 450, .8, 2) * low(f, 1100)))
    y = unit(grain(eq(even(put('forest', L, .070, .6), .3), lambda f: high(f, 400) * low(f, 2200)), .8, 8))
    return shape(x + .6 * y, (0, 0), (.003, 1.2), (.06, 1), (.14, .5), (.22, .2), (L, 0)), 1.9


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (a, c): roar.finish(*how(), how.__name__)
