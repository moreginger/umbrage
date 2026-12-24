"""Make her sickle cutting through brambles, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                                      from the trimmed clips kept here
    python3 -I make.py REED BRANCH TWIGS PAPER LEAVES       cut the clips again first, from the five fetched files (329359, 378292, 354103, 424381, 422751)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('reed', 0, 0, .20), ('branch', 1, 1.04, .28), ('branch2', 1, .70, .20), ('twigs', 2, 1.07, .10), ('paper', 3, 1.16, .16), ('leaves', 4, .03, .27)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def put(name, L, speed, at, part=.3):     # a clip at another speed, without its rumble, its first loud moment at a chosen second
    x = unit(eq(roar.slower(clip(name), speed), lambda f: high(f, 250, 8) * low(f, 3800, 12)))
    i = int(np.argmax(np.abs(x) > part)) - int(at * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return np.pad(x, (0, int(L * R)))[:int(L * R)]


def fall(L, at, speed):     # the cut ends dropping through leaves: loose, thin, dying away
    x = unit(even(put('leaves', L, speed, at, .12), .5, 12))
    return shape(x, (0, 0), (at, 0), (at + .03, 1), (at + .07, .6), (L, 0))


def a():     # a blade cutting cane, five times over at five sizes: five stems, one stroke
    L = .26
    x = sum(g * put('reed', L, s, t) for s, t, g in ((.92, .003, .85), (1.15, .020, .7), (.78, .036, 1), (1.05, .056, .75), (.88, .080, .6)))
    x = eq(x, lambda f: bump(f, 1500, .8, .5))
    ends = sum(g * put('twigs', L, s, t) for s, t, g in ((1.0, .125, .22), (.8, .168, .13)))
    return shape(x + ends + .26 * fall(L, .075, .85), (0, 0), (.001, 1), (.2, .8), (L, 0)), 2.2


def b():     # one recording, nothing added: four quick snaps in a branch broken by hand, slowed, its own rustle brought up
    L = .20
    x = unit(even(put('branch', L, .66, .003), .45, 14))
    return shape(eq(x, lambda f: bump(f, 1300, .8, 1.2)), (0, 0), (.001, 1), (.08, .8), (.14, .4), (L, 0)), 3.2


def c():     # the slice: a blade drawn through paper, snaps standing out of it, closed by one firm cut through cane
    L = .22
    x = eq(put('paper', L, .8, .001, .25), lambda f: high(f, 700) * bump(f, 1800, .6, .8))
    x = shape(unit(even(x, .5, 15)), (0, .6), (.03, .7), (.06, 1), (.075, .3), (.1, 0), (L, 0))
    snaps = .8 * put('reed', L, 1.3, .003) + .7 * put('branch2', L, .7, .033) + 1.1 * put('reed', L, .8, .066)
    return shape(.3 * x + snaps + .1 * fall(L, .09, 1), (0, 0), (.001, 1), (.16, .8), (L, 0)), 2


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 6: cut(sys.argv[1:])
    for how in (b,): roar.finish(*how(), how.__name__)
