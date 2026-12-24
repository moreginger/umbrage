"""Make her sickle cutting the air, a.wav to f.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                            from the trimmed clips kept here
    python3 -I make.py MULTI SWORD3 SWISH12       cut the clips again first, from the three fetched files (394103, 395264, swish-12)
    python3 -I make.py SWIPES                     cut only the clip of the second round again first (380488)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, high, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.high, roar.shape
CLIPS = [('multi', 0, .87, .23), ('sword', 1, 0, .25), ('stick', 2, 0, .08)]     # name, which file, start, seconds
CLIPS2 = [('swipe', 0, 4.16, .36)]


def cut(paths, clips):
    for name, which, start, secs in clips:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def put(name, speed, peak, L, low=500):     # a clip at another speed, without its rumble, with its loudest moment at a chosen second
    x = eq(roar.slower(clip(name), speed), lambda f: high(f, low, 8))
    k = np.hanning(int(.010 * R)); i = int(np.argmax(np.convolve(x * x, k, 'same'))) - int(peak * R)
    x = x[i:] if i > 0 else np.concatenate([np.zeros(-i), x])
    return unit(np.pad(x, (0, int(L * R)))[:int(L * R)])


def glide(x, path, wide, floor):     # a band that moves: what lies away from the path (seconds, Hz) is turned down to `floor`
    N, H = 256, 64
    w = np.hanning(N + 1)[:N]; f = np.maximum(np.fft.rfftfreq(N, 1 / R), 1)
    p = np.pad(x, N); y = np.zeros(len(p))
    for i in range(0, len(p) - N, H):
        at = np.interp((i - N / 2) / R, *zip(*path))
        g = floor + (1 - floor) * np.exp(-.5 * (np.log2(f / at) / wide) ** 2)
        y[i:i + N] += np.fft.irfft(np.fft.rfft(p[i:i + N] * w) * g, N) / 2
    return y[N:N + len(x)]


def a():     # one recording at its own speed, its centre helped to fall
    L = .18
    x = glide(put('multi', 1.0, .034, L), [(0, 1500), (.03, 2100), (.08, 1450), (L, 1050)], .45, .35)
    return shape(x, (0, 0), (.006, 1), (.12, 1), (L, 0)), 1.3


def b():     # the brightest: a sword movement that is nearly plain hiss, given a centre that falls
    L = .17
    x = glide(put('sword', .95, .034, L, 700), [(0, 2000), (.03, 2900), (.07, 2000), (L, 1300)], .32, .16)
    return shape(x, (0, 0), (.006, 1), (.09, 1), (L, 0)), 1.2


def c():     # made as the beast's swing was, but with one thin edge in place of three claws and a paw
    L = .14
    x = sum(g * put('stick', s, at, L) for s, at, g in ((2.5, .015, .6), (3.3, .024, 1), (2.7, .033, .9), (2.2, .044, .75), (1.8, .057, .5)))     # one stick along an arc: faster, then slower
    hiss = eq(put('stick', .6, .028, L, 300), lambda f: high(f, 1300, 8) * (f / 1000))      # the stick's own faint hiss, brought up
    return shape(unit(x) + .5 * unit(hiss), (0, 0), (.004, 1), (.09, 1), (L, 0)), 1.4


# The second round: longer and lower.

def d():     # one real sword swipe, nothing added: its band falls by itself. Its rumble is taken out, so that it stays a thin blade
    L = .32
    x = put('swipe', .86, .040, L, 500)
    return shape(x, (0, 0), (.006, 1), (.10, 1), (.24, .9), (L, 0)), 1.3


def e():     # a, slowed down like a tape and nothing else, so that the two can be compared
    x, drive = a()
    return roar.slower(x, .70), drive


def f():     # the airy one: b's recording much slower, its band falling further and for longer
    L = .28
    x = roar.even(glide(put('sword', .56, .042, L, 600), [(0, 1200), (.04, 1650), (.12, 1100), (L, 750)], .42, .2), .25, 20)     # and its tail brought up a little
    return shape(x, (0, 0), (.012, .8), (.04, 1), (.12, .9), (.2, .7), (L, 0)), 1.2


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 4: cut(sys.argv[1:], CLIPS)
    if len(sys.argv) == 2: cut(sys.argv[1:], CLIPS2)
    for how in (d,): roar.finish(*how(), how.__name__)
