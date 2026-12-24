"""Make the candidates a.wav, b.wav and c.wav beside this file: the heroine is hit and stunned.

    python3 -I make.py                                    from the trimmed clips kept here
    python3 -I make.py DAMAGED2 GRUNT DAMAGED1 IMPACT     cut the clips again first, from the four fetched files
"""
import os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = 22050                   # the clips
OUT = 3579545 / 428         # the Amiga, 8,363 Hz
CLIPS = [('damaged2', 0, .33), ('grunt', .05, .32), ('damaged1', 0, .40), ('impact', .07, .20)]     # name, start, seconds


def cut(paths):
    for (name, start, secs), path in zip(CLIPS, paths):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', path, '-ac', '1', '-af', 'volume=-3dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def clip(name, start=0):
    with wave.open(f'{HERE}/source-{name}.wav') as f: x = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float)
    return unit(x - x.mean())[int(start * R):]


def unit(x): return x / np.abs(x).max()


def level(x):               # to the same loudness over the loudest 0.08 s
    k = int(.08 * R)
    return x / np.sqrt(np.convolve(x * x, np.ones(k) / k, 'valid').max())


def eq(x, shape):
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / R)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) * shape(np.maximum(f, 1)), 2 * n)[:n]


def faster(x, by):          # tape speeded up: pitch and resonances rise together, so the speaker is younger
    n = 4 * len(x); y = np.fft.irfft(np.fft.rfft(x), n) * 4
    return np.interp(np.arange(0, n - 1, 4 * by), np.arange(n), y)


def fit(x, secs, at=0):
    y = np.zeros(int(secs * R)); i = int(at * R); m = min(len(x), len(y) - i); y[i:i + m] = x[:m]
    return y


def bump(f, centre, wide, gain): return 1 + gain * np.exp(-.5 * (np.log2(f / centre) / wide) ** 2)
def high(f, at, order=4): return 1 / np.sqrt(1 + (at / f) ** order)
def low(f, at, order=4): return 1 / np.sqrt(1 + (f / at) ** order)


def even(x, amount, ms=30):  # bring up the quiet parts
    k = np.hanning(int(ms * R / 1000)); e = np.sqrt(np.convolve(x * x, k / k.sum(), 'same'))
    return x / (e + .05 * e.max()) ** amount


def shape(x, *points): return x * np.interp(np.arange(len(x)) / R, *zip(*points))


def thump(secs):            # a blow on the body: a knock slowed down, with only its dull part kept
    x = eq(faster(clip('impact'), .6), lambda f: high(f, 130) * low(f, 520, 6))
    return shape(fit(level(x), secs), (0, 1), (.05, 1), (.13, 0), (secs, 0))


def finish(x, drive, name):
    x = np.tanh(drive * unit(eq(x, lambda f: high(f, 110))))
    x = eq(x, lambda f: high(f, 80))
    n = int(len(x) * OUT / R) & ~3
    s = np.fft.rfft(x)[:n // 2 + 1]; f = np.arange(len(s)) * R / len(x)
    y = np.fft.irfft(s * np.clip((OUT * .485 - f) / (OUT * .05), 0, 1), n)
    y = unit(y) * np.clip(np.arange(n) / 8, 0, 1) * np.clip((n - 1 - np.arange(n)) / 60, 0, 1)
    b = np.round(unit(y) * 127).astype(np.int16)
    with wave.open(f'{HERE}/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(round(OUT)); w.writeframes((b * 256).astype('<i2').tobytes())
    print(name, n, 'bytes', round(n / OUT, 2), 's')


def a():      # one cry, nothing added: it starts at its highest, falls, and turns to breath
    L = .24
    v = even(faster(clip('damaged2', .022), 1.06), .25)
    return shape(fit(level(v), L), (0, 0), (.004, 1.5), (.04, 1.2), (.08, 1), (.15, .9), (.21, .45), (L, 0)), 1.3


def b():      # another woman's grunt, a steeper fall and rougher, with the blow under its start
    L = .24
    v = even(faster(clip('grunt', .022), 1.10), .2)
    v = shape(fit(level(eq(v, lambda f: bump(f, 2400, .8, 1.2))), L, .012), (0, 0), (.012, 0), (.017, 1.5), (.06, 1.1), (.12, 1), (.2, .7), (L, 0))
    return v + .6 * thump(L), 1.3


def c():      # mostly breath: the blow, then the air driven out of her with a little voice in it
    L = .29
    v = even(faster(clip('damaged1', .055), 1.06), .35)
    v = shape(fit(level(v), L, .02), (0, 0), (.02, 0), (.026, 1.3), (.1, 1), (.2, .8), (.27, .4), (L, 0))
    return v + .8 * thump(L), 1.4


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (c,): finish(*how(), how.__name__)
