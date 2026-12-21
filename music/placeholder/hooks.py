"""Three short tunes to choose between, each built around one repeated idea.

Lower than the first test piece, with a softer hurdy-gurdy. Each tune is eight
bars, played twice. Run:  python3 hooks.py   (builds hook-1.mod to hook-3.mod)
"""
import os
import numpy as np
import instruments as ins
import make_test_piece as tp
import two_pitch as two

SOFTEN = 5                           # dB taken off the sharpest part of the sound

# Each bar: "row pitch length"; "!" starts a new bow stroke.
HOOKS = {
    1: ('D2 A1 D2 F2 Bb1 C2 A1 D2', """
        0 D4 6, 6 D4 2, 8 F4 4, 12 E4 4
        0 C4 4, 4 A3 8
        0 D4 6, 6 D4 2, 8 F4 4, 12 G4 4
        0 A4 12
        0 Bb4 6, 6 A4 2, 8 F4 4!, 12 G4 4
        0 E4 6, 6 D4 2, 8 C4 6!
        0 D4 6, 6 D4 2, 8 F4 4, 12 E4 4
        0 D4 12"""),
    2: ('D2 D2 G2 C2 D2 F2 Bb1 D2', """
        0 D4 3, 3 A4 7!, 10 G4 2, 12 F4 4
        0 E4 3, 3 F4 3, 6 D4 8!
        0 D4 3, 3 Bb4 7!, 10 A4 2, 12 G4 4
        0 F4 3, 3 G4 3, 6 E4 8!
        0 D4 3, 3 A4 7!, 10 G4 2, 12 F4 4
        0 E4 3, 3 F4 3, 6 C4 8!
        0 Bb3 3, 3 D4 3, 6 F4 6!, 12 C4 4
        0 D4 12"""),
    3: ('D2 A1 C2 G2 Bb1 F2 A1 D2', """
        0 A4 3, 3 F4 3, 6 G4 4!, 12 C4 4
        0 A4 3, 3 F4 3, 6 E4 8!
        0 G4 3, 3 E4 3, 6 F4 4!, 12 C4 4
        0 G4 3, 3 E4 3, 6 D4 8!
        0 F4 3, 3 D4 3, 6 E4 4!, 12 Bb3 4
        0 F4 3, 3 D4 3, 6 C4 8!
        0 D4 3, 3 E4 3, 6 F4 3!, 9 D4 3, 12 C#4 4
        0 D4 12"""),
}


def read(text):
    bars = []
    for line in text.strip().splitlines():
        notes = []
        for part in line.split(','):
            row, name, length = part.split()
            stroke = 'small' if length.endswith('^') else length.endswith('!')   # ^ a small accent
            notes.append((int(row), name, int(length.rstrip('!^')), stroke))
        bars.append(notes)
    return bars


def put_tune(bar, notes, sample, volume):
    end, last = None, None
    for r, name, length, stroke in notes:
        p = tp.PERIODS[tp.note(name, tp.TUNED)]
        if r == 0 or stroke or r != end or name == last:
            bar[r][tp.CH_TUNE] = (p, sample, 0xC, volume)
        else:
            bar[r][tp.CH_TUNE] = (p, 0, 0x3, 0xFF)
        for k in range(4, length):                         # a slow waver on held notes
            bar[r + k][tp.CH_TUNE] = (0, 0, 0x4, 0x42 if k == 4 else 0)
        end, last = r + length, name
        if end < 16 and not any(n[0] == end for n in notes):
            stop = min([n[0] for n in notes if n[0] > end] + [16])
            for k in range(end, stop):                     # a breath
                bar[k][tp.CH_TUNE] = (0, 0, 0xA, 0x05)


def soften(x, start, amount=SOFTEN):
    """Turn down everything above about 1 kHz, more as it gets sharper."""
    size = 256
    f = np.fft.rfftfreq(size) * tp.RATE
    curve = 10 ** (-np.interp(f, [0, 700, 2200], [0, 0, amount]) / 20)
    h = np.roll(np.fft.irfft(curve, size), size // 2) * np.hanning(size)
    y = np.concatenate([np.zeros(size), x, x[start:start + size]])
    return np.convolve(y, h, 'full')[size + size // 2:][:len(x)]


def build(hook, new, extra, plain):
    roots, text = HOOKS[hook]
    roots, tune = roots.split(), read(text)
    tp.grid.clear()
    for i in range(16):
        b = tp.new_bar()
        tp.put_drone(b, roots[i % 8], 42)
        put_tune(b, tune[i % 8], tp.LEAD, 44)
        tp.put_drums(b, tp.MID_F if i % 8 == 7 else tp.MID_2 if i % 2 else tp.MID_1)
    tp.grid[0][0][3] = (0, 0, 0xF, 7)
    tp.SAMPLES[:] = plain
    ins.balance(new)
    power = lambda s: np.sqrt(np.mean(tp.to_bytes(s[1]).astype(float)[s[3]:] ** 2))
    two.use_high_sample({tp.LEAD: power(new[1]) / power(extra[0]), tp.FULL: power(new[2]) / power(extra[1])})
    tp.SAMPLES[:] = new + extra
    return tp.write_mod(os.path.join(tp.HERE, f'hook-{hook}.mod'))


if __name__ == '__main__':
    plain = list(tp.SAMPLES)
    new, extra = two.real(two.MATCH)
    for group in (new, extra):
        for i, (name, x, v, start) in enumerate(group):
            if name.startswith('hurdy'):
                group[i] = (name, soften(x, start), v, start)
    for hook in HOOKS:
        print(hook, build(hook, new, extra, plain))
