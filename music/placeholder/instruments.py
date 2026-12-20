"""Second, more realistic set of instruments for the test piece.

Each sound is simulated from how the real instrument works, then cut down to a
short 8-bit sample. Run:  python3 instruments.py   (builds test-piece-v2.mod)
"""
import os
import numpy as np
import make_test_piece as tp

RATE, DRUM = tp.RATE, tp.DRUM
SIM = RATE * 6                       # the simulation runs finer than the final sample
rng = np.random.default_rng(11)


# -------------------------------------------------------------------- helpers
def lowpass(x, cut, rate):
    n = 255
    t = np.arange(n) - n // 2
    h = np.sinc(2 * cut / rate * t) * np.hanning(n)
    return np.convolve(x, h / h.sum(), 'same')


def pitch_of(x, rate, guess):
    """Cycle length in samples, measured over many cycles for accuracy."""
    period = rate / guess
    x = x - x.mean()
    for many in (1, 8, 40):
        if period * many * 1.15 > len(x) * 0.7:
            break
        lags = np.arange(int(period * many - period * 0.12), int(period * many + period * 0.12) + 2)
        n = len(x) - lags[-1] - 1
        score = np.array([np.dot(x[:n], x[k:k + n]) for k in lags])
        i = int(np.clip(score.argmax(), 1, len(lags) - 2))
        a, b, c = score[i - 1:i + 2]
        period = (lags[i] + 0.5 * (a - c) / (a - 2 * b + c + 1e-12)) / many
    return period


def modes(x, rate, table):
    """Pass a sound through a set of resonances: (frequency, sharpness, loudness)."""
    n = int(rate * 0.12)
    t = np.arange(n) / rate
    h = np.zeros(n)
    for f, q, a in table:
        h += a * np.sin(2 * np.pi * f * t) * np.exp(-np.pi * f / q * t) * f / q
    size = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(h, size), size)[:len(x)]
    return y / np.abs(y).max()


def room(x, rate, seconds, mix, early=()):
    n = int(seconds * rate)
    tail = lowpass(rng.normal(size=n), min(3200, rate * 0.4), rate) * np.exp(-np.arange(n) / n * 6.5)
    tail *= np.clip(np.arange(n) / (0.012 * rate), 0, 1)
    size = len(x) + n
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(tail, size), size)[:len(x)]
    y = x / np.abs(x).max() + mix * wet / np.abs(wet).max()
    for ms, a in early:
        k = int(ms * rate / 1000)
        y[k:] += a * x[:-k] / np.abs(x).max()
    return y


def fade(x, part):
    n = len(x)
    return x * np.clip((n - np.arange(n)) / (n * part), 0, 1)


# ---------------------------------------------------------------- hurdy-gurdy
BOX = [(270, 9, .8), (410, 11, .9), (590, 13, 1.0), (820, 14, .75), (1120, 15, .9), (1480, 16, .8),
       (1930, 17, 1.0), (2450, 18, .95), (3050, 18, .7), (3800, 18, .45)]


def wheel_string(freq, seconds, pressure=0.95, position=0.115, rough=0.05, start=0.035, damping=0.42):
    """A string rubbed by a turning wheel: it sticks, slips and sticks again.
    With light pressure it jumps to the octave, so keep the pressure near 0.95."""
    n = int(seconds * SIM)
    length = SIM / freq - 3.2
    near = max(2, int(round(length * position)))
    far = length - near
    whole, part = int(far), far - int(far)
    a, b = [0.0] * near, [0.0] * (whole + 2)
    ia = ib = 0
    state = 0.0
    slope = 5 - 4 * pressure
    grit = lowpass(rng.normal(size=n), 2600, SIM)
    grit /= np.abs(grit).max()
    turn = 1 + 0.035 * np.sin(2 * np.pi * 1.9 * np.arange(n) / SIM + rng.uniform(0, 6))
    speed = (0.22 * turn * np.clip(np.arange(n) / (start * SIM), 0, 1) ** 0.6 * (1 + rough * grit)).tolist()
    out = [0.0] * n
    size = whole + 2
    for i in range(n):
        va = a[ia]
        vb = b[ib] * part + b[(ib + 1) % size] * (1 - part)
        state = (1 - damping) * va * 0.965 + damping * state
        left, right = -state, -vb
        slip = speed[i] - (left + right)
        grip = (abs(slip * slope) + 0.75) ** -4
        push = slip * (0.98 if grip > 0.98 else 0.01 if grip < 0.01 else grip)
        b[ib] = left + push
        a[ia] = right + push
        ib = (ib + 1) % size
        ia = (ia + 1) % near
        out[i] = va
    return np.array(out)


def tuned_string(freq, cycles, loop, seconds, **how):
    """Simulate a string, then stretch it so exactly `cycles` fit in the loop."""
    x = wheel_string(freq, seconds, **how)
    steady = x[int(0.45 * len(x)):]
    period = pitch_of(steady, SIM, freq)
    step = period * cycles / loop                     # simulation samples per final sample
    x = lowpass(x, 0.43 * SIM / step, SIM)
    return np.interp(np.arange(0, len(x) - 2, step), np.arange(len(x)), x)


def looped(x, attack, loop, blend=0.3):
    """Cut attack + loop. The loop's end melts into what came before its start."""
    y = x[:attack + loop].copy()
    n = min(int(loop * blend), attack)
    w = np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    y[attack + loop - n:] = y[attack + loop - n:] * (1 - w) + x[attack - n:attack] * w
    return y


def key_knock(x, level):
    n = 260
    t = np.arange(n) / RATE
    k = rng.normal(size=n) * np.exp(-t * 260) + np.sin(2 * np.pi * 620 * t) * np.exp(-t * 170)
    x[:n] += level * k
    return x


def hurdy(strings, attack, loop, knock, warmth=0.8, drive=1.5, bright=0.6):
    """strings = [(frequency, cycles per loop, loudness, wheel position)]"""
    need = (attack + loop) / RATE * 1.12 + 0.1
    total = np.zeros(attack + loop)
    for f, cycles, loud, place in strings:
        s = tuned_string(f, cycles, loop, need, position=place)
        total += loud * s[:attack + loop] / np.abs(s[len(s) // 2:]).max()
    edge = np.diff(total, prepend=0)                  # the bright, nasal edge of the bridge
    total = total / np.abs(total).max() + bright * edge / np.abs(edge).max()
    y = 0.8 * modes(total, RATE, BOX) + warmth * total / np.abs(total).max()
    y = np.tanh(drive * y / np.abs(y).max())
    y = looped(y, attack, loop)
    return key_knock(y, knock) if knock else y


def rattle():
    """The loose 'dog' bridge chattering on the soundboard, as the wheel is jerked."""
    n = 3400
    t = np.arange(n) / DRUM
    f = 146.83
    jitter = np.cumsum(1 + 0.02 * lowpass(rng.normal(size=n), 300, DRUM)) / DRUM
    ph = (f * jitter) % 1
    hits = np.exp(-ph * 26) * (1 + 0.5 * rng.normal(size=n))
    hits += 0.6 * np.exp(-((ph + 0.55) % 1) * 30) * rng.normal(size=n)
    x = modes(hits - hits.mean(), DRUM, [(700, 6, .5), (1500, 7, .9), (2300, 8, 1.0), (3300, 9, .8), (4600, 9, .5)])
    return x * np.clip(t * 180, 0, 1) * (np.exp(-t * 11) * (t < 0.11) + np.exp(-0.11 * 11) * np.exp(-(t - 0.11) * 45) * (t >= 0.11))


# ---------------------------------------------------------------------- drums
SKIN = [1.0, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501, 3.600, 4.060, 4.601, 5.132]


def drum(n, rate, low, spot, ring, bend, stick, wet, seconds):
    """A struck skin. spot: 0 = centre (deep), 1 = rim (bright)."""
    t = np.arange(n) / rate
    glide = np.cumsum(1 + bend * np.exp(-t * 22)) / rate
    x = np.zeros(n)
    for k, ratio in enumerate(SKIN):
        f = low * ratio
        if f > rate * 0.45:
            break
        loud = (1 - spot) / (1 + 2.2 * k) + spot * (0.25 if k == 0 else 0.9 / (1 + 0.22 * k))
        decay = ring * (1 + 0.75 * k) * (0.55 if k == 0 else 1)
        x += loud * np.sin(2 * np.pi * f * glide + k * 1.3) * np.exp(-t * decay)
    tap = lowpass(rng.normal(size=n), min(4200, rate * 0.42), rate)
    x += stick * tap / np.abs(tap).max() * (np.exp(-t * 240) + 0.18 * np.exp(-t * 38))
    x *= np.clip(t * 1500, 0, 1)
    x = room(x, rate, seconds, wet, early=((11, .16), (23, .10)))
    return np.tanh(1.25 * x / np.abs(x).max())


def jingles(n, rate, spread):
    """Several small metal discs knocking together, not quite at once."""
    t = np.arange(n) / rate
    x = np.zeros(n)
    for _ in range(9):
        at = abs(rng.normal()) * spread
        k = int(at * rate)
        f = rng.uniform(3000, rate * 0.46, 4)
        s = sum(np.sin(2 * np.pi * g * t + rng.uniform(0, 6)) * np.exp(-t * rng.uniform(22, 60)) for g in f)
        x[k:] += s[:n - k] * rng.uniform(.4, 1)
    hiss = np.diff(rng.normal(size=n + 1)) * np.exp(-t * 60)
    return (x / np.abs(x).max() + 0.3 * hiss) * np.clip(t * 700, 0, 1)


# ------------------------------------------------------------- plucked string
def plucked(n):
    """A pair of wire strings on a wooden box, plucked together."""
    total = np.zeros(int(n / RATE * SIM) + 10)
    for detune, loud in ((1.0, 1.0), (1.0021, 0.75)):
        f = 293.66 * detune
        size = SIM / f - 0.5
        whole, part = int(size), size - int(size)
        line = lowpass(rng.uniform(-1, 1, whole + 1), 5200, SIM)
        spot = int(whole * 0.17)
        line = (line - np.roll(line, spot)).tolist()
        i, m = 0, len(line)
        out = [0.0] * len(total)
        for k in range(len(total)):
            p, q = line[i], line[(i + 1) % m]
            out[k] = p
            line[i] = 0.9988 * (p * (0.5 + part * 0.5 - 0.25) + q * (0.75 - part * 0.5))
            i = (i + 1) % m
        out = np.array(out)
        period = pitch_of(out[2000:], SIM, f)
        pos = np.arange(len(total)) * period / (SIM / f)
        total += loud * np.interp(pos, np.arange(len(out)), out, right=0)
    x = np.interp(np.arange(n) * SIM / RATE, np.arange(len(total)), lowpass(total, RATE * 0.43, SIM))
    x = 0.7 * x / np.abs(x).max() + 0.5 * modes(x, RATE, BOX)
    return fade(room(x, RATE, 0.8, 0.20, early=((17, .12),)), 0.28)


def build():
    loop, att = tp.LOOP, 1100
    long = loop * 3 // 2
    d1, d2, d4 = RATE / loop * 32, RATE / loop * 64, RATE / loop * 256
    drone = hurdy([(d2, 64, 1.0, .18), (d2 * 1.5, 96, .7, .17), (d2 * 2, 128, .55, .16), (d2 * 2.0156, 129, .4, .15)],
                  700, loop, 0, bright=.4)
    lead = hurdy([(d4, 384, 1.0, .115), (d4 * 1.0026, 385, .8, .125)], att, long, .30)
    full = hurdy([(d4, 384, 1.0, .115), (d4 * 1.0026, 385, .75, .125), (d4 * 2, 768, .45, .115), (d4 * .75, 288, .45, .14)],
                 att, long, .30, drive=1.7)
    low = drum(7600, DRUM, 74, .10, 7.5, .55, .55, .10, .35)
    jing = jingles(7600, DRUM, .012)
    tak = drum(3200, DRUM, 290, .98, 26, .08, 1.6, .18, .16)
    buzz = rattle()
    tk = np.zeros(len(buzz))
    tk[:len(tak)] = tak
    great = drum(10400, tp.CLOCK / 428, 46, .06, 3.1, .60, .45, .20, 1.0)
    data = [drone, lead, full, plucked(9600), fade(low, .25), fade(low / np.abs(low).max() + .55 * jing, .25),
            fade(tak, .3), fade(.6 * tk + .75 * buzz / np.abs(buzz).max(), .2), fade(jingles(1700, DRUM, .004), .3),
            fade(great, .3)]
    loops = [700, att, att] + [None] * 7
    return [(old[0], x, old[2], lp) for old, x, lp in zip(tp.SAMPLES, data, loops)]


def balance(new):
    """Keep the mix: adjust written volumes so each new sound is as loud as the old one."""
    power = lambda x, lp: np.sqrt(np.mean(tp.to_bytes(x).astype(float)[lp or 0:][:6000] ** 2))
    factor = {i + 1: power(o[1], o[3]) / power(n[1], n[3]) for i, (o, n) in enumerate(zip(tp.SAMPLES, new))}
    for bar in tp.grid:
        for row in bar:
            for c, (p, s, e, v) in enumerate(row):
                if e == 0xC:
                    k = factor[s or tp.DRONE]
                    row[c] = (p, s, e, int(np.clip(round(v * k), 1, 64)))
    return factor


if __name__ == '__main__':
    new = build()
    factor = balance(new)
    tp.SAMPLES[:] = new
    size, patterns = tp.write_mod(os.path.join(tp.HERE, 'test-piece-v2.mod'))
    print(f'{size} bytes of samples, {patterns} patterns')
    for i, (name, x, _, lp) in enumerate(new):
        print(f'  {name:20} {len(x):6}  volume x{factor[i + 1]:.2f}')
