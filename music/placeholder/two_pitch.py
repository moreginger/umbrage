"""Adds a second hurdy-gurdy sample, made at C5, for the higher notes.

Run:  python3 two_pitch.py simulated   (builds test-piece-v2b.mod)
      python3 two_pitch.py real        (builds test-piece-v3b.mod)
      python3 two_pitch.py matched     (builds test-piece-v3c.mod: the real one, with
                                        the high sample's tone moved towards the low one's)
"""
import os
import sys
import numpy as np
import instruments as ins
import make_test_piece as tp
import recorded as rec

RATE = tp.RATE
HIGH_LEAD, HIGH_FULL = 11, 12
SHIFT = 10                           # C5 is ten semitones above D4
ATT = 1100
LOW, HIGH = (tp.LOOP, 256), (8112, 456)      # loop length, turns of the note in it
SHORT = (4056, 228)                  # for the recording, whose high notes are brief
MATCH = 0.7                          # 0 = leave the high sample alone, 1 = copy the low tone fully


def harmonics(x, start, turns_per_sample, count=8):
    """Loudness of each harmonic in the looping part, in dB below the total."""
    z = tp.to_bytes(x).astype(float)[start:]
    S = np.abs(np.fft.rfft(z)) ** 2
    f = np.arange(len(S)) / len(z) / turns_per_sample
    h = np.array([S[(f > k - .5) & (f <= k + .5)].sum() for k in range(1, count + 1)])
    return 10 * np.log10(h / h.sum())


def match_tone(high, high_start, high_pitch, low, low_start, low_pitch, amount):
    """Filter the high sample so its harmonics move towards the low sample's."""
    gap = harmonics(low, low_start, low_pitch) - harmonics(high, high_start, high_pitch)
    gain = np.clip(gap * amount, -12, 12)
    size = 512
    f = np.fft.rfftfreq(size)
    curve = 10 ** (np.interp(f / high_pitch, np.arange(1, 9), gain) / 20)
    h = np.roll(np.fft.irfft(curve, size), size // 2) * np.hanning(size)
    y = np.concatenate([np.zeros(size), high, high[high_start:high_start + size]])
    return np.convolve(y, h, 'full')[size + size // 2:][:len(high)]


def simulated(loop, cycles, att, fuller):
    f = RATE / loop * cycles
    strings = [(f, cycles, 1.0, .115), (f * (cycles + 1) / cycles, cycles + 1, .75 if fuller else .8, .125)]
    if fuller:
        strings += [(f * 2, cycles * 2, .45, .115), (f * .75, cycles * 3 // 4, .22 if cycles > 300 else .45, .14)]
    return ins.hurdy(strings, att, loop, .30, drive=1.7 if fuller else 1.5)


def steadiest(x, low, high):
    """The longest stretch of a recording that stays on one note between two pitches."""
    size, hop = 2048, 441
    track = []
    for i in range(0, len(x) - size, hop):
        s = x[i:i + size] * np.hanning(size)
        a = np.fft.irfft(np.abs(np.fft.rfft(s, size * 2)) ** 2)
        lags = np.arange(int(rec.SR / high), int(rec.SR / low) + 1)
        k = lags[a[lags].argmax()]
        p, q, r = a[k - 1:k + 2]
        good = a[k] / a[0] > 0.5 and lags[0] < k < lags[-1]
        track.append(rec.SR / (k + 0.5 * (p - r) / (p - 2 * q + r)) if good else 0)
    best = (0, 0, 0)
    for i in range(len(track)):
        j = i
        while j < len(track) and track[j] and abs(1200 * np.log2(track[j] / np.median(track[i:j + 1]))) < 22:
            j += 1
        if j - i > best[1] - best[0]:
            best = (i, j, float(np.median(track[i:j])))
    i, j, f = best
    return x[i * hop:j * hop + size], f, (i * hop / rec.SR, (j * hop + size) / rec.SR)


def real(amount=0.0):
    new = rec.build()
    open_string = rec.read('hurdy-gurdy-melody-string.mp3', 0.6, 4.1)
    low_string = rec.read('hurdy-gurdy-drone-string.mp3', 0.8, 10.8)
    tune = rec.read('hurdy-gurdy-melody-string.mp3', 4.0, 9.7)
    top, f, where = steadiest(tune, 400, 520)
    print(f'high note used: {f:.0f} Hz, {where[0] + 4:.2f} to {where[1] + 4:.2f} s')
    del rec.NOTES[:]

    def under(loop, cycles, att):
        y = simulated(loop, cycles, att, False).astype(float)
        y = ins.lowpass(np.concatenate([y, y[att:att + 300]]), 1000 * cycles / loop / (256 / 8116), RATE)[:att + loop]
        return y / np.sqrt(np.mean(y ** 2))

    loop, n = LOW
    a = rec.cut(open_string, 253, n, loop, ATT, 900, lively=.6)
    u = under(loop, n, ATT)
    lead = rec.finish(a + .55 * u, ATT, 1.5, .2)
    full = rec.finish(a + .6 * u + .35 * rec.cut(open_string, 253, n * 2, loop, ATT, 900, lively=.6)
                      + .5 * rec.cut(low_string, 122.8, n * 3 // 4, loop, ATT, 900, lively=.6), ATT, 1.7, .2)
    loop, n = SHORT
    att = 600
    b = rec.cut(top, f, n, loop, att, 450, lively=.6)
    v = under(loop, n, att)
    hi = rec.finish(b + .55 * v, att, 1.5, .2)
    hi_full = rec.finish(b + .6 * v + .35 * rec.cut(top, f, n * 2, loop, att, 450, lively=.6)
                         + .28 * rec.cut(open_string, 253, n * 3 // 4, loop, att, 450, lively=.6), att, 1.7, .2)
    new[1] = (new[1][0], lead, new[1][2], ATT)
    new[2] = (new[2][0], full, new[2][2], ATT)
    if amount:
        for _ in range(2):
            hi = match_tone(hi, att, n / loop, lead, ATT, LOW[1] / LOW[0], amount if _ == 0 else 0.25 * amount)
            hi_full = match_tone(hi_full, att, n / loop, full, ATT, LOW[1] / LOW[0], amount if _ == 0 else 0.25 * amount)
    return new, [('hurdy-gurdy high', hi, 40, att), ('hurdy full high', hi_full, 48, att)]


def sim():
    new = ins.build()
    new[1] = (new[1][0], simulated(*LOW, ATT, False), new[1][2], ATT)
    new[2] = (new[2][0], simulated(*LOW, ATT, True), new[2][2], ATT)
    return new, [('hurdy-gurdy high', simulated(*HIGH, ATT, False), 40, ATT),
                 ('hurdy full high', simulated(*HIGH, ATT, True), 48, ATT)]


def use_high_sample(levels):
    """Give whole bow strokes to the high sample when their notes average A4 or above."""
    cells = [(row, i) for i, row in enumerate(r for bar in tp.grid for r in bar)]
    stroke, moved, total = [], 0, 0

    def close():
        nonlocal moved, total
        if not stroke or stroke[0][tp.CH_TUNE][1] not in (tp.LEAD, tp.FULL):
            return
        notes = [tp.PERIODS.index(r[tp.CH_TUNE][0]) for r in stroke]
        total += len(notes)
        if np.mean(notes) < tp.note('A4', tp.TUNED) - 0.5:
            return
        moved += len(notes)
        for r, n in zip(stroke, notes):
            _, s, e, v = r[tp.CH_TUNE]
            if s:
                v = min(64, round(v * levels[s]))
                s = HIGH_LEAD if s == tp.LEAD else HIGH_FULL
            r[tp.CH_TUNE] = (tp.PERIODS[n - SHIFT], s, e, v)

    for row, _ in cells:
        p, s, _, _ = row[tp.CH_TUNE]
        if p and s:
            close()
            stroke = [row]
        elif p:
            stroke.append(row)
    close()
    return moved, total


if __name__ == '__main__':
    kind = sys.argv[1]
    out = {'simulated': 'v2b', 'real': 'v3b', 'matched': 'v3c'}[kind]
    turns = HIGH if kind == 'simulated' else SHORT
    new, extra = sim() if kind == 'simulated' else real(0 if kind == 'real' else MATCH)
    ins.balance(new)
    power = lambda s: np.sqrt(np.mean(tp.to_bytes(s[1]).astype(float)[s[3]:] ** 2))
    moved, total = use_high_sample({tp.LEAD: power(new[1]) / power(extra[0]), tp.FULL: power(new[2]) / power(extra[1])})
    tp.SAMPLES[:] = new + extra
    size, patterns = tp.write_mod(os.path.join(tp.HERE, f'test-piece-{out}.mod'))
    print(f'{kind}: {size} bytes of samples; {moved} of {total} hurdy-gurdy notes use the high sample')
    for low, high in ((new[1], extra[0]), (new[2], extra[1])):
        a = harmonics(low[1], low[3], LOW[1] / LOW[0])
        b = harmonics(high[1], high[3], turns[1] / turns[0])
        wobble = []
        for x in (low, high):
            z = tp.to_bytes(x[1]).astype(float)[x[3]:]
            e = np.array([np.sqrt(np.mean(z[i:i + 400] ** 2)) for i in range(0, len(z) - 399, 400)])
            wobble.append(round(float(20 * np.log10(e.max() / e.min())), 1))
        print(f'  {low[0]:18} low {np.round(a).astype(int)} high {np.round(b).astype(int)}',
              f'average gap {np.abs(a - b).mean():.1f} dB, loudness wobble low/high {wobble} dB')
