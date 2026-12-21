"""The three-part test piece again, built from tune 3 and its sounds.

Opening, 8 bars: the drone, a few big drums, and plucked hints of the tune with
    written-in echoes. The hurdy-gurdy swells in under the last two bars.
Middle, 16 bars: tune 3 twice over the plain beat, with its quiet echo.
Closing, 16 bars: tune 3 twice over the bigger beat. The drone is louder and is
    jerked in time with the tune.

Run:  python3 test_piece_v4.py   (builds test-piece-v4.mod)
"""
import os
import numpy as np
import gurdy
import hooks
import instruments as ins
import make_test_piece as tp
import tune3

OPEN_ROOTS = tp.CHORDS_OPEN
OPEN_HITS = ['B---------------', 'B---------------', 'B---------b-----', 'B---------b-----',
             'B-----k---b-----', 'B-----k---b---k-', 'B--k--k---b---k-', 'B-----B-K--mM-MM']
# Pieces of the tune, plucked: (bar of the opening, row, note)
HINTS = [(1, 0, 'A4'), (1, 3, 'F4'), (1, 6, 'G4'), (2, 0, 'A4'), (2, 3, 'F4'), (2, 6, 'E4'),
         (4, 0, 'G4'), (4, 3, 'E4'), (4, 6, 'F4'), (5, 0, 'G4'), (5, 3, 'E4'), (5, 6, 'D4')]


def put_hints(grid):
    taken = {b * 16 + r for b, r, _ in HINTS}
    for b, r, name in HINTS:
        at = b * 16 + r
        for lag, v in ((0, 46), (3, 22), (6, 11)):
            if lag and at + lag in taken:
                break
            grid[(at + lag) // 16][(at + lag) % 16][tp.CH_TUNE] = (tp.PERIODS[tp.note(name, tp.TUNED)], tp.PLUCK, 0xC, v)


def pulse(bar, strong):
    p, s, _, v = bar[0][tp.CH_DRONE]                  # the wheel is jerked in time with the tune
    for r in (6, 12):
        bar[r][tp.CH_DRONE] = (0, 0, 0xC, v)
    if strong:
        for r in (3, 9, 14):
            bar[r][tp.CH_DRONE] = (0, 0, 0xC, round(v * .72))


def drums(bar, hits, loud=1.0):
    for r, k in enumerate(hits):
        if k in tune3.HITS:
            s, v = tune3.HITS[k]
            bar[r][tp.CH_DRUM] = (tp.PERIODS[tune3.KIT_NOTE], s, 0xC, round(v * loud))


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
    for part, volume in (('middle', 34), ('closing', 50)):
        for i in range(16):
            tp.put_drone(tp.new_bar(), tune3.ROOTS[i % 8], volume)
    ins.balance(new)

    empty = np.array([1.0, 0.0])
    for i in (tp.LEAD, tp.FULL, tp.BUZZ, tp.JING, tp.GREAT):
        new[i - 1] = ('', empty, 0, None)
    for i, name, x in zip((tune3.BIG, tune3.MID, tune3.TAK), ('big drums', 'middle drums', 'rim'), tune3.kit()):
        new[i - 1] = (name, x, 64, None)
    gurdy.LEAD_VOLUME, gurdy.ACCENT, gurdy.RELEASE = 54, 1, 2
    lead = gurdy.samples()
    tp.SAMPLES[:] = new + lead

    for i, bar in enumerate(tp.grid):
        if i < 8:
            drums(bar, OPEN_HITS[i])
        elif i < 24:
            drums(bar, tune3.FILL if i % 8 == 7 else tune3.BEAT[i % 2], 0.8)   # the closing is bigger
            pulse(bar, False)
        else:
            drums(bar, tune3.FILL if i % 8 == 7 else tune3.BIGGER[i % 2])
            pulse(bar, True)

    s, p = gurdy.choose('D4')                        # the hurdy-gurdy swells in under bars 7 and 8
    for r in range(32):
        tp.grid[6 + r // 16][r % 16][tp.CH_TUNE] = (0, 0, 0xA, 0x10) if r % 2 and r < 18 else (0, 0, 0x4, 0x41 if r == 1 else 0)
    tp.grid[6][0][tp.CH_TUNE] = (p, s, 0xC, 3)

    rows = [r for b in tp.grid for r in b]
    tune = [[]] * 8 + hooks.read(tune3.TUNE) * 4
    gurdy.put_tune(rows, tune, lead, tp.CH_TUNE)
    gurdy.put_tune(rows, tune, lead, 3, gurdy.DELAY, gurdy.ECHO)
    tp.grid[0][0][3] = (0, 0, 0xF, 7)
    result = tp.write_mod(os.path.join(tp.HERE, out))
    tp.SAMPLES[:], used = plain, list(tp.SAMPLES)
    return result, used


if __name__ == '__main__':
    (size, patterns), used = build('test-piece-v4.mod')
    print(f'{size} bytes of samples, {patterns} patterns')
    for name, x, v, _ in used:
        if name:
            print(f'  {name:18} {len(x):6}  volume {v}')
