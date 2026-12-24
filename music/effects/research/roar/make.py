"""Make the roar candidates a.wav, b.wav and c.wav beside this file.

    python3 -I make.py                      from the trimmed clips kept here
    python3 -I make.py SNARL5 ATTACK TIGER LION    cut the clips again first, from the four fetched files
"""
import os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = 22050                   # the clips
OUT = 3579545 / 428         # the Amiga, 8,363 Hz
CLIPS = [('snarl', 8.92, 1.10), ('attack', 12.86, 1.05), ('tiger', 60.09, .95), ('tiger2', 53.06, 1.10), ('lion', 4.95, 1.10)]     # name, start, seconds


def cut(paths):
    files = dict(snarl=paths[0], attack=paths[1], tiger=paths[2], tiger2=paths[2], lion=paths[3])
    for name, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', files[name], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def clip(name):
    with wave.open(f'{HERE}/source-{name}.wav') as f: x = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float)
    return unit(x)


def unit(x): return x / np.abs(x).max()


def level(x, n=1):          # to the same loudness, not the same peak
    return x / np.sqrt(np.mean(x[:int(.6 * R)] ** 2)) * n


def eq(x, shape):
    n = len(x)
    f = np.fft.rfftfreq(2 * n, 1 / R)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) * shape(np.maximum(f, 1)), 2 * n)[:n]


def slower(x, by):          # tape slowed down: the pitch and the resonances fall together, so the animal grows
    return np.interp(np.arange(0, len(x) - 1, by), np.arange(len(x)), x)


def fit(x, secs, at=0):
    y = np.zeros(int(secs * R)); i = int(at * R); m = min(len(x), len(y) - i); y[i:i + m] = x[:m]
    return y


def bump(f, centre, wide, gain): return 1 + gain * np.exp(-.5 * (np.log2(f / centre) / wide) ** 2)
def high(f, at, order=4): return 1 / np.sqrt(1 + (at / f) ** order)


def even(x, amount, ms=40):   # bring up the quiet parts, so that it starts and holds strongly
    k = np.hanning(int(ms * R / 1000)); e = np.sqrt(np.convolve(x * x, k / k.sum(), 'same'))
    return x / (e + .05 * e.max()) ** amount


def shape(x, *points): return x * np.interp(np.arange(len(x)) / R, *zip(*points))


def finish(x, drive, name):
    x = eq(x, lambda f: high(f, 90))
    x = np.tanh(drive * unit(x))
    x = eq(x, lambda f: high(f, 70))
    # down to the Amiga's rate by cutting the spectrum, with a soft edge below half of it
    n = int(len(x) * OUT / R) & ~3
    s = np.fft.rfft(x)[:n // 2 + 1]; f = np.arange(len(s)) * R / len(x)
    y = np.fft.irfft(s * np.clip((OUT * .485 - f) / (OUT * .05), 0, 1), n)
    y = unit(y) * np.clip(np.arange(n) / 8, 0, 1) * np.clip((n - 1 - np.arange(n)) / 60, 0, 1)
    b = np.round(unit(y) * 127).astype(np.int16)
    with wave.open(f'{HERE}/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(round(OUT)); w.writeframes((b * 256).astype('<i2').tobytes())
    print(name, n, 'bytes', round(n / OUT, 2), 's')


def a():     # one voice in front, a tiger behind it for body and breath
    L = 1.08
    v = even(fit(slower(clip('snarl'), .84), L), .45)
    t = even(fit(slower(clip('tiger'), .80), L, .0), .3)
    x = level(eq(v, lambda f: bump(f, 1500, .8, .9))) + .55 * level(eq(t, lambda f: high(f, 150)))
    return shape(x, (0, 0), (.01, 1.3), (.12, 1.1), (.62, .95), (.85, .5), (L, 0)), 2.8


def b():     # real animals only: the lion's rise and fall, with a tiger for the breath the old lion recording lacks
    L = 1.16
    v = fit(slower(clip('lion'), .74), L)
    t = even(fit(slower(clip('tiger2'), .95), L), .3)
    x = level(eq(v, lambda f: bump(f, 1100, 1.0, 1.6))) + .95 * level(eq(t, lambda f: high(f, 350) * bump(f, 1500, .8, .8)))
    return shape(x, (0, 0), (.01, 1.2), (.15, 1), (.65, .95), (.9, .5), (L, 0)), 1.8


def c():     # one performer, nothing added: a growl that breaks open into the roar
    L = 1.04
    v = even(fit(slower(clip('attack'), .88), L), .35)
    return shape(eq(v, lambda f: bump(f, 700, .8, .4)), (0, 0), (.01, 1.3), (.2, 1), (.7, 1), (.9, .5), (L, 0)), 2.6


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 5: cut(sys.argv[1:])
    for how in (c,): finish(*how(), how.__name__)
