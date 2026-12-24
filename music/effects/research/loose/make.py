"""Make her bow letting an arrow go, a.wav, b.wav and c.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                                 from the trimmed clips kept here
    python3 -I make.py LOOSE RELEASE FLYBY THROW       cut the clips again first, from the four fetched files (394185, 394178, 394180, 394873)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('loose', 0, .085, .175), ('release', 1, .055, .25), ('flyby', 2, .04, .32), ('throw', 3, .08, .15)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def put(name, L, speed, at, part=.3, floor=110):     # a clip at another speed, without its rumble, its first loud moment at a chosen second
    x = unit(eq(roar.slower(clip(name), speed), lambda f: high(f, floor, 8) * low(f, 3800, 12)))
    i = int(np.argmax(np.abs(x) > part)) - int(at * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return np.pad(x, (0, int(L * R)))[:int(L * R)]


def string(L, f0, die):     # a slack, damped string: a few overtones, each dying faster than the one below
    t = np.arange(int(L * R)) / R
    f = f0 * (1 + .12 * np.exp(-t * 70))                # it starts stretched, so a little sharp
    ph = 2 * np.pi * np.cumsum(f) / R
    return unit(sum(np.sin(k * ph) * np.exp(-t * die * (1 + .35 * k)) / k ** .5 for k in range(1, 7)))


def whip(L, at):            # the arrow leaving: air, its pitch falling
    x = put('throw', L, 2.2, at, .15, 500) + .7 * put('throw', L, 1.6, at + .018, .15, 500)
    return unit(x)


def a():     # a real longbow, a little faster for a small bow, its own string brought up, and the arrow whipping away
    L = .21
    x = unit(eq(even(put('loose', L, 1.12, .003), .35, 25), lambda f: bump(f, 330, .7, .5) * bump(f, 2300, .7, .8) * high(f, 170)))
    x = shape(x, (0, 1.5), (.006, 1.4), (.012, .9), (.03, .9), (.12, .6), (L, 0))
    return shape(x + .48 * string(L, 205, 13) + .30 * whip(L, .022), (0, 0), (.001, 1), (.15, .8), (L, 0)), 2


def b():     # one recording, nothing added: another shot of the same bow, close and dry
    L = .17
    x = even(put('release', L, 1.0, .003), .4, 25)
    return shape(eq(x, lambda f: bump(f, 400, .8, 1.0) * bump(f, 1700, .9, .7)), (0, 0), (.001, 1.3), (.008, 1), (.05, 1), (L, 0)), 2


def c():     # one recording, nothing added: release and arrow passing, with the most tone in it
    L = .23
    x = even(put('flyby', L, 1.15, .003), .3, 25)
    return shape(x, (0, 0), (.001, 1), (.15, .8), (L, 0)), 1.8


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (a,): roar.finish(*how(), how.__name__)
