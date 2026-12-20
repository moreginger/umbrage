"""Builds the placeholder test piece: test-piece.mod.

Original tune, with every instrument made in code. Three music channels; the
fourth is left empty for sound effects. Run:  python3 make_test_piece.py
"""
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CLOCK = 3546895                      # PAL sound clock
RATE = CLOCK / 381                   # tuned samples are made for note D-2
DRUM = CLOCK / 254                   # drums are made for note A-2
PERIODS = [856, 808, 762, 720, 678, 640, 604, 570, 538, 508, 480, 453]
PERIODS = PERIODS + [428, 404, 381, 360, 339, 320, 302, 285, 269, 254, 240, 226] \
    + [214, 202, 190, 180, 170, 160, 151, 143, 135, 127, 120, 113]
NAMES = {'C': 0, 'C#': 1, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'Bb': 10, 'B': 11}
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- instruments
def to_bytes(x, peak=127):
    x = x / np.abs(x).max() * peak
    x = np.round(x).astype(int)
    if len(x) % 2:
        x = np.append(x, 0)
    return x.astype(np.int8)


def room(x, rate, seconds, mix):
    """A small baked-in reverb."""
    n = int(seconds * rate)
    tail = rng.normal(size=n) * np.exp(-np.arange(n) / n * 5)
    tail = np.convolve(tail, np.ones(4) / 4, 'same')
    wet = np.convolve(x, tail)[:len(x)]
    return x / np.abs(x).max() + mix * wet / np.abs(wet).max()


def body(f):
    """Rough resonances of a wooden body."""
    return 0.35 + sum(a * np.exp(-((f - c) / w) ** 2)
                      for c, w, a in ((480, 220, 1.0), (1150, 350, 0.9), (2300, 700, 0.8)))


def wheel_tone(loop, attack, strings, scratch=0.25):
    """Bowed-by-a-wheel tone. strings = [(cycles in the loop, loudness)].
    Everything repeats exactly once per loop, so the loop has no seam."""
    t = np.arange(-attack, loop)
    x = np.zeros(len(t))
    for cycles, loud in strings:
        h = 1
        while h * cycles / loop < 0.45:
            f = h * cycles / loop * RATE
            x += loud * body(f) / h ** 0.75 * np.sin(2 * np.pi * h * cycles * t / loop + 0.5 * h * h)
            h += 1
    x *= 1 + 0.10 * np.sin(2 * np.pi * 2 * t / loop)          # the wheel's slight unevenness
    x /= np.abs(x).max()
    ramp = np.clip((t + attack) / (0.35 * attack), 0, 1)
    noise = rng.normal(size=len(t)) * scratch * np.clip(-t / attack, 0, 1) ** 2
    return x * ramp + noise * ramp, attack


def pluck():
    n = 9600
    t = np.arange(n) / RATE
    f0 = 293.66
    x = sum(np.sin(2 * np.pi * f0 * h * (1 + 0.0004 * h * h) * t) * np.exp(-t * (2.6 + 1.5 * h))
            / h ** 0.9 * abs(np.sin(h * 0.6)) for h in range(1, 15))
    x = room(x, RATE, 0.8, 0.16)
    return x * np.clip((n - np.arange(n)) / 2500, 0, 1)


def frame_drum(seconds, low, high, decay, rate, wet):
    n = int(seconds * rate)
    t = np.arange(n) / rate
    f = low + (high - low) * np.exp(-t * 28)
    p = 2 * np.pi * np.cumsum(f) / rate
    x = np.sin(p) * np.exp(-t * decay) + 0.35 * np.sin(1.59 * p) * np.exp(-t * decay * 2.2)
    skin = np.convolve(rng.normal(size=n), np.ones(5) / 5, 'same')
    x += 0.8 * skin * np.exp(-t * 70)
    x = room(x, rate, seconds * 0.7, wet)
    return x * np.clip((n - np.arange(n)) / (n * 0.25), 0, 1)


def jingle(n, decay=38):
    t = np.arange(n) / DRUM
    x = np.diff(rng.normal(size=n + 2), 2)
    ring = sum(np.sin(2 * np.pi * f * t) for f in (3900, 4730, 5610))
    return (x / 2 + ring * 0.5) * np.exp(-t * decay) * np.clip(t * 900, 0, 1)


def tak():
    n = 3000
    t = np.arange(n) / DRUM
    x = np.convolve(rng.normal(size=n), [0.5, 0.5], 'same') * np.exp(-t * 75)
    x += 0.7 * (np.sin(2 * np.pi * 345 * t) + 0.6 * np.sin(2 * np.pi * 560 * t)) * np.exp(-t * 48)
    return room(x, DRUM, 0.18, 0.22) * np.clip((n - np.arange(n)) / 900, 0, 1)


def buzz():
    """The hurdy-gurdy's rattling bridge, used as percussion with the tak."""
    n = 3000
    t = np.arange(n) / DRUM
    f0 = 146.83
    x = sum(np.sin(2 * np.pi * f0 * h * t + h * h) * (0.2 + np.exp(-((f0 * h - 2100) / 1100) ** 2))
            for h in range(1, 40))
    x *= np.clip(t * 250, 0, 1) * np.exp(-t * 14)
    return 0.55 * x / np.abs(x).max() + 0.8 * tak()


LOOP = 8116                          # 32 turns of D1; 256 turns of D4
doum = frame_drum(0.50, 58, 125, 8, DRUM, 0.10)
j = np.zeros(len(doum))
j[:2600] = jingle(2600, 24)
drone, d_att = wheel_tone(LOOP, 700, [(64, 1.0), (96, 0.75), (97, 0.25), (128, 0.5), (129, 0.35)], 0.10)
lead, l_att = wheel_tone(LOOP, 620, [(256, 1.0), (257, 0.8)], 0.30)
full, f_att = wheel_tone(LOOP, 620, [(256, 1.0), (257, 0.8), (512, 0.55), (192, 0.4)], 0.35)

# name, data, default volume, loop start (None = plays once)
SAMPLES = [
    ('drone in fifths', drone, 44, d_att),
    ('hurdy-gurdy', lead, 40, l_att),
    ('hurdy-gurdy full', full, 48, f_att),
    ('plucked string', pluck(), 46, None),
    ('low drum', doum, 64, None),
    ('low drum + jingle', doum / np.abs(doum).max() + 0.35 * j / np.abs(j).max(), 64, None),
    ('tak', tak(), 50, None),
    ('tak + buzz', buzz(), 56, None),
    ('jingle', jingle(1500), 26, None),
    ('great drum', frame_drum(1.25, 41, 85, 3.2, CLOCK / 428, 0.16), 64, None),
]
DRONE, LEAD, FULL, PLUCK, DOUM, DOUMJ, TAK, BUZZ, JING, GREAT = range(1, 11)

# ---------------------------------------------------------------------- score
# 16 rows to a bar, 4 rows to a beat, 4 bars to a pattern.
CH_DRUM, CH_TUNE, CH_DRONE = 0, 1, 2          # channel 3 stays empty for effects


def note(name, shift):
    """Sounding pitch such as 'A4' -> tracker note number."""
    return NAMES[name[:-1]] + 12 * int(name[-1]) - shift


TUNED = NAMES['D'] + 12 * 4 - 14              # D4 sounds when D-2 (note 14) is played
BASS = NAMES['D'] + 12 * 2 - 14               # D2 sounds when D-2 is played

# (row in bar, pitch, length in rows)
THEME = [
    [(0, 'A4', 10), (10, 'G4', 2), (12, 'F4', 4)],
    [(0, 'E4', 4), (4, 'F4', 4), (8, 'D4', 8)],
    [(0, 'F4', 6), (6, 'A4', 2), (8, 'D5', 8)],
    [(0, 'C5', 8), (8, 'A4', 4), (12, 'G4', 4)],
    [(0, 'Bb4', 10), (10, 'A4', 2), (12, 'G4', 4)],
    [(0, 'A4', 6), (6, 'F4', 2), (8, 'D4', 8)],
    [(0, 'F4', 4), (4, 'G4', 4), (8, 'F4', 4), (12, 'D4', 4)],
    [(0, 'E4', 13)],
]
ANSWER = [
    [(0, 'D5', 10), (10, 'C5', 2), (12, 'Bb4', 4)],
    [(0, 'A4', 8), (8, 'D4', 4), (12, 'A4', 4)],
    [(0, 'Bb4', 6), (6, 'C5', 2), (8, 'D5', 8)],
    [(0, 'C5', 4), (4, 'A4', 4), (8, 'F4', 8)],
    [(0, 'G4', 6), (6, 'Bb4', 2), (8, 'D5', 6), (14, 'C5', 2)],
    [(0, 'A4', 10), (10, 'F4', 2), (12, 'E4', 4)],
    [(0, 'D4', 6), (6, 'F4', 2), (8, 'Bb4', 8)],
    [(0, 'A4', 4), (4, 'G4', 4), (8, 'E4', 4), (12, 'C#4', 3)],
]
CLIMB = [
    [(0, 'D5', 6), (6, 'E5', 2), (8, 'F5', 8)],
    [(0, 'E5', 6), (6, 'D5', 2), (8, 'C5', 4), (12, 'E5', 4)],
    [(0, 'D5', 6), (6, 'C5', 2), (8, 'Bb4', 4), (12, 'D5', 4)],
    [(0, 'A4', 8), (8, 'C#5', 4), (12, 'E5', 4)],
    [(0, 'F5', 6), (6, 'G5', 2), (8, 'A5', 8)],
    [(0, 'G5', 4), (4, 'E5', 4), (8, 'C5', 4), (12, 'E5', 4)],
    [(0, 'F5', 4), (4, 'D5', 4), (8, 'Bb4', 4), (12, 'D5', 4)],
    [(0, 'E5', 8), (8, 'C#5', 8)],
]
HINT = [                                       # plucked, with written-in echoes
    [],
    [(0, 'A4', 0), (10, 'G4', 0), (12, 'F4', 0)],
    [(0, 'E4', 0), (8, 'D4', 0)],
    [],
    [(0, 'A4', 0), (8, 'D5', 0)],
    [(0, 'C5', 0), (10, 'A4', 0)],
]
CHORDS_OPEN = ['D2', 'D2', 'D2', 'C2', 'D2', 'D2', 'Bb1', 'A1']
CHORDS_THEME = ['D2', 'D2', 'Bb1', 'F2', 'G2', 'D2', 'Bb1', 'A1']
CHORDS_CLIMB = ['D2', 'C2', 'Bb1', 'A1', 'D2', 'C2', 'Bb1', 'A1']

# One letter per row. Upper case is louder.
DRUMS = {
    '-': None, 'G': (GREAT, 12, 64), 'D': (DOUMJ, 21, 64), 'd': (DOUM, 21, 44), 'T': (TAK, 21, 50),
    't': (TAK, 21, 24), 'B': (BUZZ, 21, 58), 'b': (BUZZ, 21, 34), 'j': (JING, 21, 24), 'i': (JING, 21, 13),
    'H': (DOUM, 24, 60), 'M': (DOUM, 19, 62), 'L': (DOUM, 16, 64),
}
OPEN_1 = 'G---------d-----'
OPEN_2 = 'G---i---i-d-i---'
OPEN_3 = 'G---j-i-d-d-j-i-'
MID_1 = 'D-j-T-j-j-D-T-j-'
MID_2 = 'D-j-T-jdj-D-T-ji'
MID_F = 'D-j-T-j-D-H-M-LL'
END_1 = 'DijdBij-DiDdTibi'
END_2 = 'DijdBijdD-DdTtBi'
END_F = 'DijdBi-dH-HM-MLL'

grid = []                                      # grid[bar][row][channel] = (period, sample, effect, value)


def new_bar():
    grid.append([[(0, 0, 0, 0) for _ in range(4)] for _ in range(16)])
    return grid[-1]


def put_drums(bar, text):
    for r, k in enumerate(text):
        if DRUMS[k]:
            s, n, v = DRUMS[k]
            bar[r][CH_DRUM] = (PERIODS[n], s, 0xC, v)


def put_drone(bar, root, volume):
    bar[0][CH_DRONE] = (PERIODS[note(root, BASS)], DRONE, 0xC, volume)
    bar[15][CH_DRONE] = (0, 0, 0xA, 0x03)      # ease off before the next bow stroke


def put_tune(bar, notes, sample, volume):
    for r, name, length in notes:
        p = PERIODS[note(name, TUNED)]
        if r == 0 or length >= 8:
            bar[r][CH_TUNE] = (p, sample, 0xC, volume)
        else:                                  # key change without a new bow stroke
            bar[r][CH_TUNE] = (p, 0, 0x3, 0xFF)
        for k in range(3, length):
            if r + k < 16:
                bar[r + k][CH_TUNE] = (0, 0, 0x4, 0x52 if k == 3 else 0)
        if r + length < 16 and not any(q[0] == r + length for q in notes):
            for k in range(r + length, 16):
                bar[k][CH_TUNE] = (0, 0, 0xA, 0x05)


def put_hint(bars, first):
    cells = [(i * 16 + r, n) for i, b in enumerate(HINT) for r, n, _ in b]
    taken = {r for r, _ in cells}
    for r, name in cells:
        for lag, v in ((0, 46), (3, 22), (6, 11)):
            if r + lag in taken and lag:
                break
            b = bars[first + (r + lag) // 16]
            b[(r + lag) % 16][CH_TUNE] = (PERIODS[note(name, TUNED)], PLUCK, 0xC, v)


# Opening: 8 bars
for i, root in enumerate(CHORDS_OPEN):
    b = new_bar()
    put_drone(b, root, 34 if i else 4)
    if i == 0:
        for r in range(1, 12):
            b[r][CH_DRONE] = (0, 0, 0xA, 0x10 if r % 2 else 0x00)
        b[12][CH_DRONE] = (0, 0, 0xC, 34)
    put_drums(b, [OPEN_1, OPEN_1, OPEN_2, OPEN_2, OPEN_2, OPEN_3, OPEN_3, OPEN_3][i])
put_hint(grid, 0)
for r in range(32):                            # the hurdy-gurdy swells in, under the last two bars
    c = (0, 0, 0xA, 0x10) if r % 2 and r < 20 else (0, 0, 0x4, 0x41)
    grid[6 + r // 16][r % 16][CH_TUNE] = c
grid[6][0][CH_TUNE] = (PERIODS[note('D4', TUNED)], LEAD, 0xC, 3)
grid[7][0][CH_TUNE] = (PERIODS[note('E4', TUNED)], 0, 0x3, 0xFF)
# Middle: 16 bars
for i, (tune, root) in enumerate(zip(THEME + ANSWER, CHORDS_THEME * 2)):
    b = new_bar()
    put_drone(b, root, 42)
    put_tune(b, tune, LEAD, 42)
    put_drums(b, MID_F if i % 8 == 7 else MID_2 if i % 2 else MID_1)
# Closing: 16 bars
for i, (tune, root) in enumerate(zip(CLIMB + THEME, CHORDS_CLIMB + CHORDS_THEME)):
    b = new_bar()
    put_drone(b, root, 46)
    put_tune(b, tune, FULL, 48)
    put_drums(b, END_F if i % 8 == 7 else END_2 if i % 2 else END_1)
grid[0][0][3] = (0, 0, 0xF, 7)                 # 7 ticks a row: about 107 beats a minute

PARTS = {'opening': (0, 2), 'middle': (2, 6), 'closing': (6, 10)}   # pattern ranges


def write_mod(path):
    out = bytearray(b'umbrage test piece'.ljust(20, b'\0'))
    data = []
    for i in range(31):
        if i < len(SAMPLES):
            name, x, vol, loop = SAMPLES[i]
            x = to_bytes(x)
            data.append(x.tobytes())
            start, length = (loop // 2, (len(x) - loop) // 2) if loop is not None else (0, 1)
            if loop is None:
                data[-1] = b'\0\0' + data[-1][2:]         # silent first word: played once, then holds here
        else:
            name, vol, start, length = '', 0, 0, 1
            data.append(b'')
        out += name.encode().ljust(22, b'\0') + (len(data[-1]) // 2).to_bytes(2, 'big')
        out += bytes([0, vol]) + start.to_bytes(2, 'big') + length.to_bytes(2, 'big')
    n = len(grid) // 4
    out += bytes([n, 127]) + bytes(list(range(n)) + [0] * (128 - n)) + b'M.K.'
    for bar in grid:
        for row in bar:
            for p, s, e, v in row:
                out += bytes([(s & 0xF0) | p >> 8, p & 255, (s & 15) << 4 | e, v])
    out += b''.join(data)
    open(path, 'wb').write(out)
    return sum(map(len, data)), n


if __name__ == '__main__':
    size, patterns = write_mod(os.path.join(HERE, 'test-piece.mod'))
    print(f'{size} bytes of samples, {patterns} patterns')
    for name, x, *_ in SAMPLES:
        print(f'  {name:20} {len(x)}')
