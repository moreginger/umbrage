"""Make the ward candidates a.wav to f.wav beside this file: her brother shouts and thrusts his torch.

    python3 -I make.py                               from the trimmed clips kept here
    python3 -I make.py BOY ATTACK3 WAVING PASS LAUGH YARGH KID       cut the clips again first, from the seven fetched files
"""
import os, subprocess, sys, wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
R = 22050                   # the clips
OUT = 3579545 / 428         # the Amiga, 8,363 Hz
tops = {'c': [3.316459032051715, 2.4445741052937433]}     # how loud c was, before and after: e is set against it
CLIPS = [('boy', 0, 1.00, .47), ('boy2', 0, .17, .37), ('woman', 1, 0, .39), ('waving', 2, 3.52, .75), ('pass', 3, .62, .95),
         ('ha', 4, .85, .35), ('yargh', 5, 1.12, 1.46), ('kid', 6, 0, 1.05)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-3dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


def clip(name):
    with wave.open(f'{HERE}/source-{name}.wav') as f: x = np.frombuffer(f.readframes(f.getnframes()), '<i2').astype(float)
    return unit(x - x.mean())


def unit(x): return x / np.abs(x).max()


def level(x):               # to the same loudness over the loudest 0.15 s
    k = int(.15 * R)
    return x / np.sqrt(np.convolve(x * x, np.ones(k) / k, 'valid').max())


def eq(x, shape):
    n = len(x); f = np.fft.rfftfreq(2 * n, 1 / R)
    return np.fft.irfft(np.fft.rfft(x, 2 * n) * shape(np.maximum(f, 1)), 2 * n)[:n]


def faster(x, by):          # tape speeded up: pitch and resonances rise together, so the speaker shrinks
    n = 4 * len(x); y = np.fft.irfft(np.fft.rfft(x), n) * 4
    return np.interp(np.arange(0, n - 1, 4 * by), np.arange(n), y)


def fit(x, secs, at=0):
    y = np.zeros(int(secs * R)); i = int(at * R); m = min(len(x), len(y) - i); y[i:i + m] = x[:m]
    return y


def bump(f, centre, wide, gain): return 1 + gain * np.exp(-.5 * (np.log2(f / centre) / wide) ** 2)
def high(f, at, order=4): return 1 / np.sqrt(1 + (at / f) ** order)


def even(x, amount, ms=30):  # bring up the quiet parts
    k = np.hanning(int(ms * R / 1000)); e = np.sqrt(np.convolve(x * x, k / k.sum(), 'same'))
    return x / (e + .05 * e.max()) ** amount


def shape(x, *points): return x * np.interp(np.arange(len(x)) / R, *zip(*points))


def flame(name, start, secs, *points):    # a torch swung past: mostly rumble as recorded, so the audible middle is lifted
    x = eq(clip(name)[int(start * R):], lambda f: high(f, 260, 6) * (np.maximum(f, 300) / 600) ** .55)
    return shape(fit(level(x), secs), *points)


def finish(x, drive, name, like=None):       # like: use the gains of that earlier sound and don't set the peak anew
    x = eq(x, lambda f: high(f, 110)); tops[name] = [np.abs(x).max(), 0]
    x = np.tanh(drive * x / tops[like or name][0])
    x = eq(x, lambda f: high(f, 80))
    n = int(len(x) * OUT / R) & ~3
    s = np.fft.rfft(x)[:n // 2 + 1]; f = np.arange(len(s)) * R / len(x)
    y = np.fft.irfft(s * np.clip((OUT * .485 - f) / (OUT * .05), 0, 1), n); top = np.abs(y).max()
    y = (y if like else unit(y)) * np.clip(np.arange(n) / 8, 0, 1) * np.clip((n - 1 - np.arange(n)) / 60, 0, 1)
    if not like: tops[name][1] = top
    b = np.round((np.clip(y / tops[like][1], -1, 1) if like else unit(y)) * 127).astype(np.int16)
    with wave.open(f'{HERE}/{name}.wav', 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(round(OUT)); w.writeframes((b * 256).astype('<i2').tobytes())
    print(name, n, 'bytes', round(n / OUT, 2), 's')


def bright(f): return bump(f, 2400, .7, 1.8)


def a(fire=.5):      # a boy's yell that climbs and then breaks; cut before the word he was shouting ends
    L = .56
    v = even(faster(clip('boy')[int(.02 * R):], 1.12), .2)
    v = shape(fit(level(eq(v, bright)), L), (0, 0), (.006, 2), (.06, 1.8), (.16, 1), (.30, 1), (.375, 0), (L, 0))
    return v + fire * flame('waving', .0, L, (0, 0), (.02, .8), (.2, 1), (.44, 1.3), (L, 0)), 1.2


def b(fire=.5):      # a woman's battle cry, made smaller
    L = .52
    v = even(faster(clip('woman')[int(.035 * R):], 1.13), .25)
    v = shape(fit(level(v), L), (0, 0), (.005, 1.7), (.05, 1.2), (.09, 1), (.26, 1), (.31, 0), (L, 0))
    return v + fire * flame('waving', .0, L, (0, 0), (.02, .8), (.2, 1), (.41, 1.3), (L, 0)), 1.3


def c(fire=.75):      # the same boy's shorter yell first, and the flame answers it
    L = .60
    v = even(faster(clip('boy2')[int(.02 * R):], 1.12), .3)
    v = shape(fit(level(eq(v, bright)), L), (0, 0), (.008, 1), (.22, 1), (.29, 0), (L, 0))
    return v + fire * flame('pass', .18, L, (0, 0), (.08, .35), (.2, .8), (.27, 1), (.42, .8), (L, 0)), 1.5


# Second round: d, e and f put another voice over the flame of c.

def pitch(x, lo, hi, hop=.005):     # one figure every 5 ms, 0 where there is no clear tone
    w = int(.03 * R); win = np.hanning(w); own = np.fft.irfft(np.abs(np.fft.rfft(win, 4 * w)) ** 2); y = np.pad(x, w); out = []
    for t in np.arange(0, len(x) / R, hop):
        i = int(t * R) + w - w // 2; s = y[i:i + w]
        r = np.fft.irfft(np.abs(np.fft.rfft((s - s.mean()) * win, 4 * w)) ** 2); r = r / (r[0] + 1e-9) / (own / own[0] + 1e-3)
        a, b = int(R / hi), int(R / lo); k = a + r[a:b].argmax(); out.append(R / k if r[k] > .5 else 0)
    return np.array(out), hop


def voice(x, lo, hi, warp, up, small):      # cut into single pulses of the voice and lay them out again
    """warp: (time out, time in) points. up: (time out, times the pitch) points. small: times the resonances."""
    f, hop = pitch(x, lo, hi); good = np.flatnonzero(f); f = np.interp(np.arange(len(f)), good, f[good])
    f = np.array([np.median(f[max(0, i - 3):i + 4]) for i in range(len(f))])
    at = lambda i: np.interp(i / R, np.arange(len(f)) * hop, f)
    marks = [int(np.abs(x).argmax())]; sign = np.sign(x[marks[0]])
    for way in (1, -1):             # step a period at a time to the next like-shaped peak
        m = marks[0] if way == 1 else marks[-1]
        while True:
            T = R / at(m); a, b = int(m + way * T - .2 * T), int(m + way * T + .2 * T) + 1
            if a < 0 or b >= len(x): break
            m = a + int((sign * x[a:b] - .3 * np.abs(x).max() * np.abs((np.arange(a, b) - m) / T - way)).argmax()); marks.append(m)
        marks.sort(reverse=way == 1)
    marks = np.array(sorted(marks)); to, ti = np.array(warp).T; y = np.zeros(int((to[-1] + .05) * R)); t = to[0]
    while t < to[-1]:
        m = marks[np.abs(marks - np.interp(t, to, ti) * R).argmin()]; T = R / at(m); half = T / small; c = t * R
        i = np.arange(max(0, int(np.ceil(c - half))), min(len(y), int(c + half) + 1)); u = (i - c) * small
        y[i] += np.interp(m + u, np.arange(len(x)), x, 0, 0) * (.5 + .5 * np.cos(np.pi * u / T))
        t += 1 / (at(m) * np.interp(t, *np.array(up).T))
    return y


def over_flame(v, loud=1):      # the flame of c, untouched; finish() then uses c's own gains, so it stays at the same level
    L = .60; tall = lambda x: np.abs(eq(x, lambda f: high(f, 110))).max()
    flames = .75 * flame('pass', .18, L, (0, 0), (.08, .35), (.2, .8), (.27, 1), (.42, .8), (L, 0))
    return fit(v, L) * loud * tops['c'][0] / tall(v) + flames, 1.5, 'c'


def d():        # a young boy's single "ha!", taken out of a laugh, held a little longer and pushed up a little
    x = clip('ha')
    v = voice(x, 280, 480, [(0, .06), (.03, .085), (.18, .165), (.28, .25)], [(0, 1.05), (.07, 1.2), (.2, 1.1), (.3, .95)], 1.06)
    return over_flame(shape(even(v, .3), (0, 0), (.006, 1.3), (.05, 1.1), (.09, 1), (.2, 1), (.28, 0), (.4, 0)))


def e():        # a man's war cry, "yargh", made a boy's: only its start and its end are kept
    x = clip('yargh')
    v = voice(x, 180, 480, [(0, .055), (.10, .17), (.2, .33), (.32, 1.0)], [(0, 1.2), (.1, 1.3), (.32, 1.25)], 1.36)
    return over_flame(shape(even(v, .35), (0, 0), (.006, 1), (.2, 1), (.32, 0), (.4, 0)), 1.12)


def f():        # a real child's scream, cut down to a yelp: a hard start, a rise, and its own quick fall
    x = clip('kid')
    v = voice(x, 330, 620, [(0, .0), (.07, .09), (.15, .3), (.2, .68), (.31, .88)], [(0, 1), (.31, 1)], 1)
    v = eq(v, lambda f: bump(f, 1600, .3, -.45))        # one overtone near 1,600 Hz stood alone, almost a whistle
    return over_flame(shape(even(v, .3), (0, 0), (.006, 1), (.22, 1), (.31, 0), (.4, 0)), .72)


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 8: cut(sys.argv[1:])
    for how in (e,): x, drive, *like = how(); finish(x, drive, how.__name__, *like)
