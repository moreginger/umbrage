"""A better simulated hurdy-gurdy, and an echo on the fourth channel.

The string is simulated at three pitches, all through the same wooden body, so
the body's tone stays put while the tune moves. Tried on the second tune in hooks.py.
Run:  python3 gurdy.py   (builds hook-2-gurdy.mod and hook-2-gurdy-echo.mod)
"""
import os
import numpy as np
import hooks
import instruments as ins
import make_test_piece as tp

RATE = tp.RATE
BASES = ['C4', 'F4', 'A4']           # the pitch each sample is made at
FIRST = 11                           # sample number of the first one
HOME = 14                            # tracker note at which a sample plays at its own pitch
ATTACK = 1024                        # also the "skip the attack" offset: 4 x 256
# Average loudness of each harmonic, in dB. An even fall, but with some edge left.
TONE = [-7, -5, -8, -10, -12, -15, -20, -20, -23, -23, -24, -27, -30, -33, -36, -39]
LEAD_VOLUME, ECHO, DELAY = 46, 0.18, 3       # the echo's loudness, and how many rows late
ACCENT = 2                           # a small accent skips this much of the attack (x 256)
STRINGS = (0, 1.0, .115), (1, .30, .13), (-2, .20, .10)   # turns more in the loop than the note, loudness, and where the wheel rubs
RELEASE = 4                          # how fast a note dies away after it ends (per tick)


def freq(name):
    return 440 * 2 ** ((tp.note(name, 0) - 57) / 12)


def best_loop(f, low=5600, high=6400):
    """An even loop length that holds a whole number of turns almost exactly."""
    def miss(n):
        turns = f * n / RATE
        return abs(1200 * np.log2(round(turns) / turns))
    n = min(range(low, high, 2), key=miss)
    return n, round(f * n / RATE), miss(n)


def wheel_note(f, loop, turns):
    need = (ATTACK + loop) / RATE * 1.12 + 0.1
    total = np.zeros(ATTACK + loop)
    for extra, loud, place in STRINGS:
        s = ins.tuned_string(f * (turns + extra) / turns, turns + extra, loop, need, position=place, rough=.07)
        total += loud * s[:ATTACK + loop] / np.abs(s[len(s) // 2:]).max()
    edge = np.diff(total, prepend=0)
    total = total / np.abs(total).max() + .6 * edge / np.abs(edge).max()
    y = ins.modes(total, RATE, ins.BOX) + .8 * total / np.abs(total).max()
    # One turn of the wheel per loop: a slight swell in loudness and in edge.
    turn = 2 * np.pi * (np.arange(len(y)) - ATTACK) / loop
    soft = ins.lowpass(y, 1300, RATE)
    y = (soft + (y - soft) * (1 + .18 * np.sin(turn + 1))) * (1 + .07 * np.sin(turn))
    return ins.looped(y, ATTACK, loop)


def levels(y, loop, turns):
    S = np.abs(np.fft.rfft(y[-loop:])) ** 2
    h = np.round(np.arange(len(S)) / turns).astype(int)
    n = min(len(TONE), int(loop / 2 / turns))
    e = np.array([S[h == k].sum() for k in range(1, n + 1)])
    return 10 * np.log10(e / e.sum())


def even_tone(notes):
    """One filter for all three samples, so the body still colours each note differently."""
    for _ in range(3):
        at, gap = [], []
        for y, f, loop, turns in notes:
            got = levels(y, loop, turns)
            at += [f * k for k in range(1, len(got) + 1)]
            gap += list(np.array(TONE[:len(got)]) - got)
        at, gap = np.log2(at), np.array(gap)
        size = 256
        grid = np.log2(np.maximum(np.fft.rfftfreq(size) * RATE, 120))
        w = np.exp(-((grid[:, None] - at[None, :]) / .3) ** 2 / 2)
        curve = np.clip((w * gap).sum(1) / (w.sum(1) + 1e-9), -14, 10)
        h = np.roll(np.fft.irfft(10 ** (curve / 20), size), size // 2) * np.hanning(size)
        for n in notes:
            y = n[0]
            z = np.concatenate([np.zeros(size), y, y[ATTACK:ATTACK + size]])
            n[0] = np.convolve(z, h, 'full')[size + size // 2:][:len(y)]
    return notes


def even_string(notes):
    """The simulated string's 7th harmonic is far too strong at every pitch, and clashes
    with the note. Correct whatever is wrong with a harmonic in all three samples alike."""
    got = [levels(y, loop, turns) for y, _, loop, turns in notes]
    n = max(map(len, got))
    common = []
    for k in range(n):                                     # ignore what the sample rate cuts off
        seen = [TONE[k] - g[k] for g, note in zip(got, notes) if len(g) > k and note[1] * (k + 1) < 3800]
        common.append(np.mean(seen) if seen else common[-1])
    size = 256
    for note in notes:
        y, _, loop, turns = note
        curve = np.clip(np.interp(np.fft.rfftfreq(size) * loop / turns, np.arange(1, n + 1), common), -16, 10)
        h = np.roll(np.fft.irfft(10 ** (curve / 20), size), size // 2) * np.hanning(size)
        z = np.concatenate([np.zeros(size), y, y[ATTACK:ATTACK + size]])
        note[0] = np.convolve(z, h, 'full')[size + size // 2:][:len(y)]
    return notes


def cap(y, loop, turns, over=4):
    """Hold down any single harmonic that still sticks out of its own sample."""
    got = levels(y, loop, turns)
    curve = np.minimum(0, np.array(TONE[:len(got)]) + over - got)
    size = 256
    c = np.interp(np.fft.rfftfreq(size) * loop / turns, np.arange(1, len(got) + 1), curve)
    h = np.roll(np.fft.irfft(10 ** (c / 20), size), size // 2) * np.hanning(size)
    z = np.concatenate([np.zeros(size), y, y[ATTACK:ATTACK + size]])
    return np.convolve(z, h, 'full')[size + size // 2:][:len(y)]


def samples():
    notes = []
    for name in BASES:
        f = freq(name)
        loop, turns, miss = best_loop(f)
        notes.append([wheel_note(f, loop, turns), f, loop, turns])
    out = []
    for name, (y, f, loop, turns) in zip(BASES, even_string(even_string(even_string(even_tone(notes))))):
        y = cap(cap(y, loop, turns), loop, turns)
        y = y * np.clip(np.arange(len(y)) / 300, 0, 1)
        y = ins.key_knock(np.tanh(1.2 * y / np.abs(y).max()), .12)
        got = levels(y, loop, turns)
        print(f'  {name}: {len(y)} bytes, harmonics dB {np.round(got).astype(int)}')
        out.append([f'hurdy-gurdy {name}', y, 0, ATTACK])
    power = [np.sqrt(np.mean(tp.to_bytes(s[1]).astype(float)[ATTACK:] ** 2)) for s in out]
    for s, p in zip(out, power):
        s[2] = int(round(LEAD_VOLUME * min(power) / p))
    return [tuple(s) for s in out]


def choose(name):
    """Which sample suits a note, and the tracker note to play it at."""
    n = tp.note(name, 0)
    i = min(range(len(BASES)), key=lambda k: abs(n - tp.note(BASES[k], 0)))
    return FIRST + i, tp.PERIODS[HOME + n - tp.note(BASES[i], 0)]


def put_tune(rows, tune, lead, channel, delay=0, loud=1.0):
    """Notes glide within a sample, and change sample without a new bow stroke between them."""
    notes = [(i * 16 + r, name, n, stroke) for i, b in enumerate(tune) for r, name, n, stroke in b]
    echo = loud < 1
    end, last, used = -1, None, None

    def cell(r, value):                               # the piece loops, so a late echo
        rows[(r + delay) % len(rows)][channel] = value  # carries on into its start

    for at, (r, name, length, stroke) in enumerate(notes):
        s, p = choose(name)
        volume = lead[s - FIRST][2]
        if r == end and stroke == 'small' and not echo:   # a lighter stroke: skip part of the attack
            cell(r, (p, s, 0x9, ACCENT))
        elif r != end or name == last or stroke:
            cell(r, (p, s, 0xC, max(1, round(volume * loud))))
        elif s == used:
            cell(r, (p, 0, 0x3, 0x80))
        elif echo:
            cell(r, (p, s, 0xC, max(1, round(volume * loud))))
        else:
            cell(r, (p, s, 0x9, ATTACK // 256))
        for k in range(4, length):
            cell(r + k, (0, 0, 0x4, 0x42 if k == 4 else 0))
        end, last, used = r + length, name, s
        stop = notes[at + 1][0] if at + 1 < len(notes) else len(rows)
        for k in range(end, stop):
            cell(k, (0, 0, 0xA, 0x01 if echo else RELEASE))


def build(new, lead, hook, echo, out):
    roots, text = hooks.HOOKS[hook]
    roots, tune = roots.split(), hooks.read(text)
    tp.grid.clear()
    for i in range(16):
        b = tp.new_bar()
        tp.put_drone(b, roots[i % 8], 40)
        tp.put_drums(b, tp.MID_F if i % 8 == 7 else tp.MID_2 if i % 2 else tp.MID_1)
        for row in b:
            p, s, e, v = row[tp.CH_DRUM]
            if s in (tp.JING, tp.TAK):
                row[tp.CH_DRUM] = (p, s, e, round(v * .85))
    tp.SAMPLES[:] = PLAIN
    ins.balance(new)
    tp.SAMPLES[:] = new + lead
    rows = [r for b in tp.grid for r in b]
    put_tune(rows, tune * 2, lead, tp.CH_TUNE)
    if echo:
        put_tune(rows, tune * 2, lead, 3, DELAY, ECHO)
    tp.grid[0][0][3] = (0, 0, 0xF, 7)
    return tp.write_mod(os.path.join(tp.HERE, out))


PLAIN = list(tp.SAMPLES)

if __name__ == '__main__':
    new = ins.build()
    name, x, v, start = new[0]
    new[0] = (name, hooks.soften(x, start, 6), v, start)
    for i in (tp.LEAD, tp.FULL):                           # replaced by the three new samples
        new[i - 1] = (new[i - 1][0], new[i - 1][1][-tp.LOOP:], new[i - 1][2], 0)
    lead = samples()
    for s in lead:
        print('  volume', s[0], s[2])
    unused = [(n, np.array([1.0, 0.0]), v, None) if i + 1 in (tp.LEAD, tp.FULL) else (n, x, v, lp)
              for i, (n, x, v, lp) in enumerate(new)]
    for echo, out in ((False, 'hook-2-gurdy.mod'), (True, 'hook-2-gurdy-echo.mod')):
        tp.SAMPLES[:] = PLAIN
        print(out, build(unused, lead, 2, echo, out))
