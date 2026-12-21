"""Smoother instruments, tried on the second tune in hooks.py.

Run:  python3 smooth.py   (builds hook-2-smooth.mod)
"""
import os
import numpy as np
import hooks
import instruments as ins
import make_test_piece as tp
import two_pitch as two

RATE = tp.RATE
# Loudness of each harmonic, in dB: an even fall, with no nasal bump in the middle.
TONE = [0, -2, -7, -10, -16, -17, -23, -22, -27, -28, -30, -32, -35, -38, -41, -45]
NOISE = 12                           # dB taken off the scratch between the harmonics


def keep_near(n, turns, width):
    """Which parts of a loop's spectrum belong to the note, and to which harmonic."""
    k = np.arange(n // 2 + 1)
    h = np.maximum(1, np.round(k / turns)).astype(int)
    return h, np.abs(k - h * turns) <= width + h           # natural waver widens the upper ones


def rebuild(z, gain, attack, ramp):
    """Reshape a loop, then lead into it with its own last few turns, faded in."""
    y = np.fft.irfft(np.fft.rfft(z) * gain, len(z))
    y = np.concatenate([y[-attack:], y])
    y[:ramp] *= np.sin(np.linspace(0, np.pi / 2, ramp)) ** 2
    return y


def smooth_string(x, start, turns, attack=1100, ramp=560):
    z = tp.to_bytes(x).astype(float)[start:]
    h, near = keep_near(len(z), turns, 4)
    quiet = np.where(near, 1, 10 ** (-NOISE / 20))
    power = np.abs(np.fft.rfft(z) * quiet) ** 2
    level = np.array([10 * np.log10(power[h == k].sum() + 1e-9) for k in range(1, len(TONE) + 1)])
    want = np.array(TONE) - TONE[0] + level[:2].max()
    change = np.clip(want - level, -30, 6)
    gain = 10 ** (change[np.minimum(h, len(TONE)) - 1] / 20)
    return rebuild(z, gain * quiet, attack, ramp)


def smooth_drone(x, start, attack=700, ramp=600):
    z = tp.to_bytes(x).astype(float)[start:]
    _, near = keep_near(len(z), 32, 4)
    f = np.arange(len(z) // 2 + 1) * RATE / len(z)
    gain = 10 ** (np.interp(f, [0, 350, 800, 1600, 3200, 4700], [0, 0, -6, -14, -24, -30]) / 20)
    return rebuild(z, np.where(near, gain, gain * 10 ** (-NOISE / 20)), attack, ramp)


def soft_drum(x, rate, top):
    return ins.lowpass(np.asarray(x, float), top, rate)


def phrase(bars, tune, sample, volume):
    """One long bow stroke per phrase: notes change without the sound restarting."""
    rows = [r for b in bars for r in b]
    notes = [(i * 16 + r, name, n) for i, b in enumerate(tune) for r, name, n, _ in b]
    end, last = -1, None
    for r, name, length in notes:
        p = tp.PERIODS[tp.note(name, tp.TUNED)]
        if r == end and name != last:
            rows[r][tp.CH_TUNE] = (p, 0, 0x3, 0x50)        # a quick glide to the new note
        else:
            rows[r][tp.CH_TUNE] = (p, sample, 0xC, volume)
        for k in range(4, length):
            rows[r + k][tp.CH_TUNE] = (0, 0, 0x4, 0x42 if k == 4 else 0)
        end, last = r + length, name
        stop = min([n[0] for n in notes if n[0] >= end] + [len(rows)])
        for k in range(end, stop):
            rows[k][tp.CH_TUNE] = (0, 0, 0xA, 0x03)        # fades, rather than stopping


def build(hook):
    plain = list(tp.SAMPLES)
    new, _ = two.real(two.MATCH)
    fields = lambda i: new[i - 1]
    for i in (tp.LEAD, tp.FULL):
        name, x, v, start = fields(i)
        new[i - 1] = (name, smooth_string(x, start, 256), v, 1100)
    name, x, v, start = fields(tp.DRONE)
    new[0] = (name, smooth_drone(x, start), v, 700)
    for i, top in ((tp.TAK, 2200), (tp.BUZZ, 2200), (tp.JING, 3200), (tp.DOUM, 1500), (tp.DOUMJ, 1800)):
        name, x, v, start = fields(i)
        new[i - 1] = (name, soft_drum(x, tp.DRUM, top), v, start)

    roots, text = hooks.HOOKS[hook]
    roots, tune = roots.split(), hooks.read(text)
    tp.grid.clear()
    for i in range(16):
        b = tp.new_bar()
        tp.put_drone(b, roots[i % 8], 42)
        if i % 8:                                          # the drone glides between notes too
            p = b[0][tp.CH_DRONE][0]
            b[0][tp.CH_DRONE] = (p, 0, 0x3, 0x50)
        if i % 8 != 7:
            b[15][tp.CH_DRONE] = (0, 0, 0, 0)
        tp.put_drums(b, tp.MID_F if i % 8 == 7 else tp.MID_2 if i % 2 else tp.MID_1)
        for row in b:
            p, s, e, v = row[tp.CH_DRUM]
            if s in (tp.TAK, tp.BUZZ, tp.JING):
                row[tp.CH_DRUM] = (p, s, e, round(v * .7))
    phrase(tp.grid, tune * 2, tp.LEAD, 48)
    tp.grid[0][0][3] = (0, 0, 0xF, 7)
    tp.SAMPLES[:] = plain
    ins.balance(new)
    tp.SAMPLES[:] = new
    return tp.write_mod(os.path.join(tp.HERE, f'hook-{hook}-smooth.mod'))


if __name__ == '__main__':
    print(build(2))
