"""The sound effects: 21 short sounds, at the rate the drums are played at. Those in CHOSEN come from recordings, and the rest are made by calculation.
Sources and licences of the recordings: research/<sound>/NOTES.md.

Every one is at the drums' rate, so that any of them can be mixed into the drum channel (see tune3.KIT).

Run:  python3 effects.py out-folder     writes effects.bin, effects.h, and a .wav of each, as the Amiga would hold it
"""
import os
import sys
import wave
import numpy as np

PERIOD = 428
RATE = 3579545 / PERIOD
FINE = 4                                               # worked out this much finer, then brought down
R = RATE * FINE
rng = None


def N(s): return int(s * R)
def T(n): return np.arange(n) / R
def noise(n): return rng.normal(size=n)


def filt(x, shape):
    """shape: loudness for each frequency."""
    m = len(x) + 2048
    return np.fft.irfft(np.fft.rfft(x, m) * shape(np.fft.rfftfreq(m, 1 / R)), m)[:len(x)]


def band(x, lo, hi):
    return filt(x, lambda f: 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 6))


def unit(x): return x / max(1e-9, np.abs(x).max())


def curve(n, *points):
    """Straight lines between (part of the whole, value)."""
    return np.interp(np.linspace(0, 1, n), [p[0] for p in points], [p[1] for p in points])


def rings(n, table, at=0):
    """Things that are struck and ring: (frequency, how fast it fades, loudness)."""
    t = T(n) - at
    on = t >= 0
    return sum(a * np.sin(2 * np.pi * f * t + k) * np.exp(-np.maximum(t, 0) * d) for k, (f, d, a) in enumerate(table)) * on


def click(n, fast, lo, hi, at=0):
    t = T(n) - at
    return unit(band(noise(n) * np.exp(-np.maximum(t, 0) * fast) * (t >= 0), lo, hi))


def sweep(n, centre, wide, loud):
    """Rushing air: noise whose middle frequency moves."""
    x, size, out = noise(n + 2048), 512, np.zeros(n + 2048)
    w, f = np.hanning(size), np.fft.rfftfreq(size, 1 / R)
    for a in range(0, n + 1024, size // 4):
        c = centre[min(n - 1, a)]
        out[a:a + size] += w * np.fft.irfft(np.fft.rfft(x[a:a + size] * w, size) * np.exp(-(np.log(np.maximum(f, 20) / c) / wide) ** 2), size)
    return unit(out[256:n + 256]) * loud


def voice(n, pitch, formants, rough=.03, breath=.2, growl=0, tilt=1.0):
    """A throat: pulses, unsteady in time and loudness, through a mouth that changes shape.
    formants: at each of a few moments, (part of the whole, [(frequency, width, loudness), ...])."""
    slow = lambda speed: np.interp(np.arange(n), np.arange(0, n + N(1 / speed), N(1 / speed)), noise(len(np.arange(0, n + N(1 / speed), N(1 / speed)))))
    f = pitch * (1 + rough * slow(60) + rough * .5 * slow(14))
    ph = np.cumsum(f) / R
    turn = ph % 1
    src = np.where(turn < .6, np.sin(np.pi * turn / .6) ** 2, 0)
    src = np.diff(np.append(0, src)) * 40 / tilt
    if growl:                                          # every other pulse, and every third, is weaker: that is what makes a roar rough
        k = np.floor(ph)
        src = src * (1 - growl * .6 * (k % 2)) * (1 - growl * .4 * (k % 3 == 1)) * (1 + growl * .5 * slow(45))
    src = unit(src) + breath * noise(n) * (.35 + np.abs(np.sin(np.pi * ph)))
    size, out = 1024, np.zeros(n + 2048)
    x = np.append(src, np.zeros(2048))
    w, fr = np.hanning(size), np.fft.rfftfreq(size, 1 / R)
    times = [m[0] for m in formants]
    for a in range(-size // 2, n, size // 4):
        at = max(0, a + size // 2) / n
        shape = .02
        for j in range(len(formants[0][1])):
            c, b, g = (np.interp(at, times, [m[1][j][q] for m in formants]) for q in range(3))
            shape = shape + g / np.sqrt(1 + ((fr - c) / (b / 2)) ** 2)
        s, e = max(0, a), a + size
        piece = np.zeros(size)
        piece[s - a:] = x[s:e]
        y = np.fft.irfft(np.fft.rfft(piece * w) * shape, size)
        out[s:e] += y[s - a:]
    return unit(out[:n])


def drive(x, k): return np.tanh(k * unit(x)) / np.tanh(k)
def swell(n, up, down, power=1): return np.minimum(np.clip(T(n) / up, 0, 1), np.clip((n / R - T(n)) / down, 0, 1) ** power)


# her voice: a young woman. The formants are for sounds like "hah" and "uh"
AH = [(850, 130, 1), (1350, 160, .8), (2900, 250, .35)]
UH = [(620, 120, 1), (1200, 150, .6), (2700, 250, .25)]
EH = [(700, 120, 1), (1800, 180, .7), (2850, 250, .4)]
# her brother: a boy
BOY_AH = [(950, 150, 1), (1500, 180, .8), (3200, 300, .35)]
BOY_OH = [(650, 130, 1), (1150, 150, .6), (3000, 300, .2)]
# the beast: a long throat, so everything is lower
WIDE = [(420, 160, 1), (850, 220, .9), (1700, 400, .5), (2700, 600, .25)]
SHUT = [(230, 120, 1), (600, 200, .5), (1500, 400, .2), (2500, 600, .08)]


def jump():
    n = N(.145)
    x = voice(n, curve(n, (0, 235), (.4, 300), (1, 260)), [(0, UH), (1, AH)], breath=.5) * swell(n, .015, .09)
    return .8 * x + .35 * sweep(n, curve(n, (0, 700), (1, 2200)), .5, swell(n, .03, .08))


def land():
    n = N(.12)
    return drive(rings(n, [(92, 30, 1), (141, 42, .5)]) + .55 * click(n, 70, 200, 1600) + .25 * click(n, 45, 900, 3200, .012), 1.8)


def draw():
    n, x = N(.35), 0                                    # wood and string under strain: a row of tiny slips that come closer together
    at, gap = .004, .017
    x = np.zeros(n)
    while at < .32:
        p = at / .35
        x += (.35 + .65 * p) * rng.uniform(.6, 1) * rings(n, [(430 + 260 * p, 190, 1), (980 + 420 * p, 260, .8), (1900 + 300 * p, 380, .5)], at)
        at += gap * (1 - .55 * p) * rng.uniform(.75, 1.25)
    return unit(x) * swell(n, .02, .04) + .12 * sweep(n, curve(n, (0, 900), (1, 1700)), .4, swell(n, .1, .05))


def loose():
    n = N(.2)
    f = 165 * (1 + .25 * np.exp(-T(n) * 60))
    ph = 2 * np.pi * np.cumsum(f) / R
    string = sum(np.sin(k * ph + k) * np.exp(-T(n) * (14 + 9 * k)) / k ** .7 for k in range(1, 12))
    return drive(unit(string) + .8 * click(n, 170, 500, 3600) + .5 * sweep(n, curve(n, (0, 3000), (1, 1100)), .45, swell(n, .01, .17)), 1.5)


def arrow_hit():
    n = N(.145)
    return drive(rings(n, [(118, 32, 1), (205, 50, .5)]) + .9 * click(n, 120, 250, 1900) + .45 * click(n, 90, 600, 2600, .02) + .3 * rings(n, [(720, 80, 1)], .004), 2.2)


def arrow_wood():
    n = N(.145)
    shake = 1 + .5 * np.sin(2 * np.pi * 46 * T(n))      # the shaft shivers
    return drive(rings(n, [(410, 38, 1), (690, 52, .8), (1130, 70, .6), (1890, 110, .4)]) * shake + .7 * click(n, 260, 900, 4000), 1.4)


def swing():
    n = N(.18)
    return sweep(n, curve(n, (0, 900), (.5, 3000), (1, 1300)), .38, curve(n, (0, 0), (.5, 1), (.62, .9), (1, 0)) ** 1.5) + .08 * rings(n, [(2650, 16, 1)], .07)


def sickle_hit():
    n = N(.2)
    return drive(.9 * click(n, 75, 700, 3900) + rings(n, [(135, 28, 1), (228, 40, .5)], .006) + .5 * click(n, 32, 500, 2100, .03) + .22 * rings(n, [(2150, 38, 1), (3270, 45, .7)]), 2.0)


def brambles():
    n = N(.2)
    x = .4 * sweep(n, curve(n, (0, 2400), (1, 1500)), .5, swell(n, .01, .16))
    for at in np.sort(rng.uniform(0, .13, 11)):         # twigs snapping
        f = rng.uniform(1100, 3000)
        x = x + rng.uniform(.4, 1) * (click(n, 420, 900, 4000, at) + .6 * rings(n, [(f, 210, 1), (f * .52, 170, .7)], at))
    return drive(x, 1.5)


def parry():
    n = N(.39)                                          # steel on claw. Overtones that don't belong to one note, in close pairs that beat
    table = [(1180, 9, .8), (1193, 10, .7), (1890, 12, 1), (1911, 11, .8), (2630, 15, .8), (3110, 18, .7), (3140, 17, .5), (3720, 24, .5), (590, 20, .4)]
    return drive(rings(n, table) / 3 + 1.1 * click(n, 220, 1000, 4100), 1.8) * np.clip((n / R - T(n)) / .12, 0, 1)


def stunned():
    n = N(.3)
    x = voice(n, curve(n, (0, 330), (.15, 390), (1, 215)), [(0, AH), (.5, EH), (1, UH)], rough=.05, breath=.3, growl=.25) * curve(n, (0, 0), (.05, 1), (.45, .8), (1, 0))
    return drive(x + .7 * np.append(land_like(N(.1)), np.zeros(n - N(.1))), 1.5)


def land_like(n): return rings(n, [(110, 35, 1), (180, 50, .5)]) + .5 * click(n, 90, 300, 1800)


def falls():
    n = N(.5)
    x = voice(n, curve(n, (0, 370), (.12, 420), (.5, 300), (1, 165)), [(0, AH), (.6, AH), (1, UH)], rough=.035, breath=.3, growl=.1) * curve(n, (0, 0), (.04, 1), (.35, .8), (.72, .3), (.8, .12), (1, 0))
    m = N(.12)
    x[-m:] += .8 * unit(land_like(m)) * np.clip((m - np.arange(m)) / N(.02), 0, 1)
    return drive(x, 1.3)


def wards():
    n = N(.5)                                           # his shout, and the torch roaring as it flares
    v = voice(n, curve(n, (0, 330), (.15, 430), (.5, 400), (1, 300)), [(0, BOY_OH), (.2, BOY_AH), (1, BOY_AH)], rough=.03, breath=.2, growl=.12) * curve(n, (0, 0), (.05, 1), (.4, .85), (.65, 0), (1, 0))
    fire = sweep(n, curve(n, (0, 350), (.25, 1100), (1, 420)), .75, curve(n, (0, 0), (.15, .8), (.35, 1), (1, 0)))
    flap = 1 + .5 * np.interp(T(n), np.arange(0, .6, 1 / 26), rng.uniform(-1, 1, 16))
    return drive(v + .75 * fire * flap, 1.4)


def struck():
    n = N(.4)
    x = voice(n, curve(n, (0, 420), (.1, 520), (.45, 440), (1, 270)), [(0, BOY_AH), (.5, BOY_AH), (1, BOY_OH)], rough=.05, breath=.25, growl=.2) * curve(n, (0, 0), (.04, 1), (.5, .75), (1, 0))
    m = N(.1)
    x[:m] += .7 * unit(land_like(m))
    return drive(x, 1.4)


def beast_swing():
    n = N(.25)                                          # three claws, one just behind the other
    x = sum(a * np.roll(sweep(n, curve(n, (0, 380), (.45, 1500), (1, 520)), .42, curve(n, (0, 0), (.4, 1), (.75, 0), (1, 0)) ** 1.3), N(s)) for a, s in ((1, 0), (.8, .022), (.6, .045)))
    return drive(x + .35 * voice(n, curve(n, (0, 80), (1, 62)), [(0, SHUT), (1, SHUT)], rough=.08, breath=.5, growl=.6) * swell(n, .03, .15), 1.4)


def beast_jump():
    n = N(.3)
    x = voice(n, curve(n, (0, 70), (.35, 118), (1, 84)), [(0, SHUT), (.4, WIDE), (1, SHUT)], rough=.07, breath=.45, growl=.6) * curve(n, (0, 0), (.1, .9), (.4, 1), (1, 0))
    return drive(x + .5 * sweep(n, curve(n, (0, 300), (1, 900)), .6, curve(n, (0, 0), (.3, .3), (.7, 1), (1, 0))), 1.8)


def pain():
    n = N(.7)
    a = voice(n, curve(n, (0, 170), (.12, 265), (.4, 205), (1, 95)), [(0, SHUT), (.1, WIDE), (.6, WIDE), (1, SHUT)], rough=.07, breath=.25, growl=.7)
    b = voice(n, curve(n, (0, 330), (.12, 560), (.35, 420), (1, 200)), [(0, WIDE), (1, WIDE)], rough=.06, breath=.6, growl=.4)
    return drive((a + .5 * b * curve(n, (0, 0), (.08, 1), (.5, .3), (.7, 0), (1, 0))) * curve(n, (0, 0), (.04, 1), (.5, .8), (1, 0)), 2.2)


def roar():
    n = N(1.0)
    low = voice(n, curve(n, (0, 58), (.3, 96), (.6, 88), (1, 52)), [(0, SHUT), (.28, WIDE), (.65, WIDE), (1, SHUT)], rough=.07, breath=.22, growl=.9)
    deep = voice(n, curve(n, (0, 41), (.3, 63), (1, 38)), [(0, SHUT), (.3, WIDE), (1, SHUT)], rough=.12, breath=.2, growl=.6)
    air = sweep(n, curve(n, (0, 500), (.35, 1500), (1, 600)), .7, curve(n, (0, 0), (.3, 1), (.65, .7), (1, 0)))
    return drive((low + .7 * deep + .22 * air) * curve(n, (0, 0), (.12, .55), (.3, 1), (.65, .9), (1, 0)), 2.4)


# name, how to make it, and what it is
EFFECTS = [('jump', jump), ('land', land), ('draw', draw), ('loose', loose), ('arrow_hit', arrow_hit), ('arrow_wood', arrow_wood), ('swing', swing), ('sickle_hit', sickle_hit),
           ('brambles', brambles), ('parry', parry), ('stunned', stunned), ('falls', falls), ('wards', wards), ('struck', struck), ('beast_swing', beast_swing), ('beast_jump', beast_jump),
           ('pain', pain), ('roar', roar)]


# the version that was picked, in research/<sound>/
CHOSEN = dict(roar='c', pain='b', beast_swing='b', beast_jump='e', wards='e', stunned='c', falls='b', sickle_hit='a', brambles='b', parry='c',
              draw='g', loose='a', arrow_hit='b', arrow_wood='a', jump='a', land='a', swing='d', struck='b')
# sounds that have only a recording: research/<sound>/, and the version
ALSO = dict(climb=('jump', 'c'), beast_land=('land', 'c'), shriek=('shriek', 'f'))


def recorded(name, letter, folder=None):
    x = np.frombuffer(wave.open(f'{os.path.dirname(os.path.abspath(__file__))}/research/{folder or name}/{letter}.wav').readframes(10 ** 7), '<i2').astype(float)
    return np.round(unit(x[:len(x) & ~3]) * ROOM * VOLUME[name] / 64).astype(np.int8)


def make(name, how):
    """8 bits, at the drums' rate, starting and ending at nothing."""
    global rng
    if name in CHOSEN: return recorded(name, CHOSEN[name])
    rng = np.random.default_rng(sum(map(ord, name)))    # the same every time, whatever else changes
    x = how()
    x = filt(x, lambda f: 1 / (1 + (f / (RATE * .44)) ** 24) / (1 + (45 / np.maximum(f, 1)) ** 4))
    x = x[::FINE]
    n = len(x) & ~3
    x = unit(x[:n]) * np.clip(np.arange(n) / 6, 0, 1) * np.clip((n - 1 - np.arange(n)) / 40, 0, 1)
    return np.round(x * ROOM * VOLUME[name] / 64).astype(np.int8)


# Effects are added to the drums as they are, so they are stored as loud as they are heard, and fit in the room above the loudest drum, which is
# at half its loudness while an effect is added: 24 + 102 is under 127, with 1 to spare for what the quick way of adding can carry over from the next byte.
ROOM = 102
VOLUME = dict(jump=34, land=34, climb=34, beast_land=60, draw=44, loose=52, arrow_hit=60, arrow_wood=48, swing=46, sickle_hit=60, brambles=56, parry=64, stunned=52, falls=58,
              wards=60, struck=58, beast_swing=56, beast_jump=56, pain=62, roar=64, shriek=64)


def everything(): return {**{name: make(name, how) for name, how in EFFECTS}, **{name: recorded(name, letter, folder) for name, (folder, letter) in ALSO.items()}}


def save(path, x, rate):
    w = wave.open(path, 'wb')
    w.setnchannels(1), w.setsampwidth(2), w.setframerate(int(rate))
    w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    made, blob, rows = everything(), b'\0' * 4, []
    for name, x in made.items():
        if name == 'brambles':                                             # only the forest has any, so it is loaded with the forest
            rows.append((name, 0, len(x))); open(f'{out}/brambles.bin', 'wb').write(x.tobytes())
        else:
            rows.append((name, len(blob), len(x)))
            blob += x.tobytes()
        save(f'{out}/{name}.wav', x / 128, RATE)
        rms = np.sqrt(np.mean((x / 128.) ** 2))
        print(f'{name:12} {len(x):6} bytes {len(x) / RATE:5.2f} s   loudness {rms:.2f}')
    open(f'{out}/effects.bin', 'wb').write(blob)
    open(f'{out}/effects.h', 'w').write('// made by music/effects/effects.py\nenum { ' + ', '.join('X_' + r[0].upper() for r in rows) + ', EFFECTS };\nenum { EFFECT_BYTES = %d, BRAMBLES_BYTES = %d };\n' % (len(blob), len(made['brambles'])) +
        'static const struct { UWORD at, words; } effects[EFFECTS] = { ' + ', '.join('{ %d, %d }' % (r[1] // 2, r[2] // 2) for r in rows) + ' };   // both in words. The brambles are not with the others: see sound_of() in voices.h\n')
    print(len(blob), 'bytes')
