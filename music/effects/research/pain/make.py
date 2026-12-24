"""Make the pain roar candidates a.wav to f.wav beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                          from the trimmed clips kept here
    python3 -I make.py ATTACK SNARL5 LION SCREAM    cut the clips of round 1 again first, from the four fetched files
    python3 -I make.py ATTACK LIONS COW             the same for round 2: monster-snarl-attack, 69571 and 365134
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('bark', 0, 3.38, .80), ('snarl', 1, 8.92, 1.10), ('lion', 2, .82, 1.10), ('scream', 3, 0, .73)]     # name, which file, start, seconds

CLIPS2 = [('open', 0, 12.86, 1.05), ('burst', 1, 12.55, .75), ('cow', 2, 1.30, .72)]     # round 2


def cut(paths, clips):
    for name, which, start, secs in clips:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def bend(x, secs, *points):     # tape whose speed changes: (second in the result, speed). Pitch and resonances move together
    speed = np.interp(np.arange(int(secs * R)) / R, *zip(*points))
    at = np.cumsum(speed) - speed[0]
    return np.interp(at, np.arange(len(x)), x, right=0)


def level(x, n=1): return x / np.sqrt(np.mean(x[:int(.4 * R)] ** 2)) * n


def a():     # the roar's own performer, in a short bark, with a lion's voice breaking upwards on top
    L = .76
    v = even(bend(clip('bark')[int(.06 * R):], L, (0, 1.05), (.10, 1.2), (.30, .95), (L, .72)), .4)
    t = bend(clip('lion'), L, (0, .85), (.06, 1.35), (.14, 1.35), (.34, 1.0), (L, .75))
    x = level(eq(v, lambda f: bump(f, 1300, .8, .6))) + .8 * level(eq(t, lambda f: high(f, 200) * bump(f, 1300, .9, 1.2)))
    return shape(x, (0, 0), (.008, 1.3), (.25, 1.1), (.45, .7), (L, 0)), 2.2


def b():     # one real animal: the lion's voice breaks upwards and falls back. A little bark for the breath the old recording lacks
    L = .84
    t = bend(clip('lion'), L, (0, .8), (.06, 1.2), (.14, 1.2), (.37, 1.0), (L, .62))
    v = even(bend(clip('bark')[int(.06 * R):], L, (0, .95), (.3, .9), (L, .7)), .4)
    x = level(eq(t, lambda f: bump(f, 1300, 1.0, 1.8))) + .3 * level(eq(v, lambda f: high(f, 700)))
    return shape(x, (0, 0), (.008, 1.2), (.3, 1.1), (.55, .7), (L, 0)), 1.8


def c():     # the very snarl of roar a, bent from high to low, with a creature's scream for the tone
    L = .70
    v = even(bend(clip('snarl')[int(.03 * R):], L, (0, 1.2), (.08, 1.55), (.3, 1.1), (L, .7)), .4)
    t = bend(clip('scream'), L, (0, .75), (.07, 1.15), (.3, .8), (L, .5))
    x = .7 * level(v) + 1.3 * level(eq(t, lambda f: high(f, 250) * bump(f, 550, .5, 3)))
    return shape(x, (0, 0), (.008, 1.3), (.25, 1.1), (.45, .7), (L, 0)), 2.4


def d():     # b, with less howl: shorter, its middle broken up by the snarl of roar c, and gone sooner
    L = .68
    t = bend(clip('lion'), L, (0, .85), (.04, 1.2), (.12, 1.2), (.32, .95), (L, .6))
    v = even(bend(clip('open')[int(.27 * R):], L, (0, 1.15), (.06, 1.3), (.3, 1.0), (L, .72)), .35)
    x = .75 * level(eq(t, lambda f: bump(f, 1300, 1.0, 1.8))) + .75 * level(eq(v, lambda f: high(f, 250)))
    return shape(x, (0, 0), (.006, 1.4), (.2, 1.1), (.42, .6), (L, 0)), 2.0


def e():     # b, with weight: a second lion's short burst under the same breaking voice, and b's bark for the top
    L = .66
    t = bend(clip('lion'), L, (0, .85), (.04, 1.2), (.12, 1.2), (.32, .95), (L, .6))
    v = even(bend(clip('burst')[int(.045 * R):], L, (0, 1.1), (.05, 1.3), (.3, 1.0), (L, .75)), .4)
    k = even(bend(clip('bark')[int(.06 * R):], L, (0, 1.0), (.3, .9), (L, .7)), .4)
    x = .65 * level(eq(t, lambda f: bump(f, 1300, 1.0, 1.8))) + .9 * level(eq(v, lambda f: high(f, 120) * bump(f, 1500, .9, 1.2))) + .35 * level(eq(k, lambda f: high(f, 1000)))
    return shape(x, (0, 0), (.006, 1.4), (.2, 1.1), (.42, .65), (L, 0)), 1.8


def f():     # a cow screaming, slowed: a clean voice that breaks, bent as b was, with the snarl of roar c for the throat
    L = .70
    t = even(bend(clip('cow')[int(.06 * R):], L, (0, .75), (.06, 1.1), (.14, 1.1), (.36, .8), (L, .5)), .6)
    v = even(bend(clip('open')[int(.27 * R):], L, (0, 1.1), (.06, 1.25), (.3, .95), (L, .7)), .35)
    x = .9 * level(t) + .55 * level(eq(v, lambda f: high(f, 300)))
    return shape(x, (0, 0), (.006, 1.4), (.2, 1.1), (.42, .6), (L, 0)), 1.9


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:], CLIPS)
    if len(sys.argv) == 4: cut(sys.argv[1:], CLIPS2)
    for how in (b,): roar.finish(*how(), how.__name__)
