"""The three-part test piece with three riffs: tune 3 (A), and B and C from riffs.py.

Opening, 8 bars: as in version 4, the drone and plucked hints of tune 3.
Middle, 16 bars: tune 3, then riff B, over the plain beat.
Closing, 16 bars: riff C, then tune 3 comes back, over the bigger beat.

Run:  python3 test_piece_v5.py   (builds test-piece-v5.mod)
"""
import os
import numpy as np
import gurdy
import hooks
import instruments as ins
import make_test_piece as tp
import riffs
import tune3
from test_piece_v4 import OPEN_ROOTS, OPEN_HITS, put_hints, pulse, drums

MIDDLE = [(tune3.TUNE, tune3.ROOTS), (riffs.RIFF_B, riffs.B_ROOTS)]
CLOSING = [(riffs.RIFF_C, riffs.C_ROOTS), (tune3.TUNE, tune3.ROOTS)]


def build(out):
    plain = list(tp.SAMPLES)
    new = ins.build()
    name, x, v, start = new[0]
    new[0] = (name, hooks.soften(x, start, 6), v, start)

    # Written with the old sample numbers first, so balance() can match the new sounds' loudness.
    tp.grid.clear()
    for i, root in enumerate(OPEN_ROOTS):
        b = tp.new_bar()
        tp.put_drone(b, root, 34 if i else 4)
        if i == 0:                                   # the drone fades in
            for r in range(1, 12):
                b[r][tp.CH_DRONE] = (0, 0, 0xA, 0x10 if r % 2 else 0x00)
            b[12][tp.CH_DRONE] = (0, 0, 0xC, 34)
    put_hints(tp.grid)
    for bar in tp.grid:                              # the plucked hints 2 dB quieter too
        for row in bar:
            p_, s_, e_, v_ = row[tp.CH_TUNE]
            if e_ == 0xC:
                row[tp.CH_TUNE] = (p_, s_, e_, max(1, round(v_ * .8)))
    for part, volume in ((MIDDLE, 34), (CLOSING, 50)):
        for _, roots in part:
            for root in roots:
                tp.put_drone(tp.new_bar(), root, volume)
    ins.balance(new)

    empty = np.array([1.0, 0.0])
    for i in (tp.LEAD, tp.FULL, tp.BUZZ, tp.JING, tp.GREAT):
        new[i - 1] = ('', empty, 0, None)
    for i, name, x in zip((tune3.BIG, tune3.MID, tune3.TAK), ('big drums', 'middle drums', 'rim'), tune3.kit()):
        new[i - 1] = (name, x, 64, None)
    gurdy.LEAD_VOLUME, gurdy.ACCENT, gurdy.RELEASE = 43, 1, 2   # the tune 2 dB under tune 3 alone
    lead = gurdy.samples()
    tp.SAMPLES[:] = new + lead

    for i, bar in enumerate(tp.grid):
        if i < 8:
            drums(bar, OPEN_HITS[i])
        elif i < 24:
            drums(bar, tune3.FILL if i % 8 == 7 else tune3.BEAT[i % 2], 0.8)
            pulse(bar, False)
        else:
            drums(bar, tune3.FILL if i % 8 == 7 else tune3.BIGGER[i % 2])
            pulse(bar, True)

    s, p = gurdy.choose('D4')                        # the hurdy-gurdy swells in under bars 7 and 8
    steps = round((lead[s - gurdy.FIRST][2] - 3) / 6)   # up to the tune's own loudness, 6 a row
    for r in range(32):
        tp.grid[6 + r // 16][r % 16][tp.CH_TUNE] = (0, 0, 0xA, 0x10) if r % 2 and r < 2 * steps else (0, 0, 0x4, 0x41 if r == 1 else 0)
    tp.grid[6][0][tp.CH_TUNE] = (p, s, 0xC, 3)

    rows = [r for b in tp.grid for r in b]
    tune = [[]] * 8 + [bar for text, _ in MIDDLE + CLOSING for bar in hooks.read(text)]
    gurdy.put_tune(rows, tune, lead, tp.CH_TUNE)
    gurdy.put_tune(rows, tune, lead, 3, gurdy.DELAY, gurdy.ECHO)
    tp.grid[0][0][3] = (0, 0, 0xF, 7)
    result = tp.write_mod(os.path.join(tp.HERE, out))
    tp.SAMPLES[:], used = plain, list(tp.SAMPLES)
    return result, used, tune


if __name__ == '__main__':
    (size, patterns), used, _ = build('test-piece-v5.mod')
    print(f'{size} bytes of samples, {patterns} patterns')
