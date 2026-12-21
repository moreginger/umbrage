"""The third tune: the plain hurdy-gurdy tune over bigger drums.

The livelier playing below (PLAIN_TIME, LIVELY) was tried and not liked; the
plain tune from hooks.py plays twice instead.

Run:  python3 tune3.py   (builds tune-3.mod)
"""
import os
import re
import numpy as np
import gurdy
import hooks
import instruments as ins
import make_test_piece as tp

KIT = tp.CLOCK / 428                 # every drum is made for this one rate (note C-2), so
KIT_NOTE = 12                        # effects could be mixed into the drum channel later
BIG, MID, TAK = 5, 6, 7

# The plain tune, with each held third note kept going until the next note,
# which starts with a small accent.
TUNE = re.sub(r' 4!, 12 (\S+) 4$', r' 6!, 12 \1 4^', hooks.HOOKS[3][1], flags=re.M)
ROOTS = 'D2 A1 C2 G2 Bb1 F2 A1 D2'.split()
PLAIN_TIME = """
    0 A4 3, 3 F4 3, 6 G4 4!, 10 A4 1, 11 G4 1, 12 C4 3, 15 G4 1
    0 A4 3, 3 F4 3, 6 E4 2!, 8 F4 1, 9 E4 5
    0 G4 3, 3 E4 3, 6 F4 4!, 10 G4 1, 11 F4 1, 12 C4 3, 15 F4 1
    0 G4 3, 3 E4 3, 6 D4 2!, 8 E4 1, 9 D4 5
    0 F4 3, 3 D4 3, 6 E4 4!, 10 F4 1, 11 E4 1, 12 Bb3 3, 15 E4 1
    0 F4 3, 3 D4 3, 6 C4 2!, 8 Bb3 1, 9 C4 5
    0 D4 3, 3 E4 3, 6 F4 3!, 9 D4 3, 12 C#4 3, 15 C4 1
    0 D4 12"""
LIVELY = """
    0 A4 2, 2 G4 1, 3 F4 3, 6 G4 3!, 9 A4 1, 10 G4 2, 12 C4 2, 14 F4 1, 15 G4 1
    0 A4 2, 2 G4 1, 3 F4 3, 6 E4 2!, 8 G4 1, 9 E4 5
    0 G4 2, 2 F4 1, 3 E4 3, 6 F4 3!, 9 G4 1, 10 F4 2, 12 C4 2, 14 E4 1, 15 F4 1
    0 G4 2, 2 F4 1, 3 E4 3, 6 D4 2!, 8 F4 1, 9 D4 5
    0 F4 2, 2 E4 1, 3 D4 3, 6 E4 3!, 9 F4 1, 10 E4 2, 12 Bb3 2, 14 D4 1, 15 E4 1
    0 F4 2, 2 E4 1, 3 D4 3, 6 C4 2!, 8 Bb3 1, 9 C4 5
    0 D4 2, 2 D4 1, 3 E4 3, 6 F4 2!, 8 G4 1, 9 F4 1, 10 D4 2, 12 C#4 2, 14 Bb3 1, 15 C#4 1
    0 D4 2, 2 C#4 1, 3 D4 9"""

# One letter per row. Capitals are loud.
HITS = {'B': (BIG, 56), 'b': (BIG, 28), 'M': (MID, 44), 'm': (MID, 18), 'K': (TAK, 44), 'k': (TAK, 20)}
BEAT = ['B--M--B-K--mb-m-', 'B--M--B-K-mMb-mm']
BIGGER = ['B-mM-mB-K-mMB-mm', 'BmmM-mB-KmmMBmMM']
FILL = 'B--B--B-mmMMMMBB'


def together(n, hits):
    """Several drummers, not quite in time with each other."""
    x = np.zeros(n)
    for ms, loud, how in hits:
        k = int(ms * KIT / 1000)
        d = ins.drum(n, KIT, **how)
        x[k:] += loud * d[:n - k]
    return x


def punch(x, drive, part):
    return ins.fade(np.tanh(drive * x / np.abs(x).max()), part)


def kit():
    deep = dict(spot=.16, bend=.75, stick=1.0, wet=.20, seconds=1.2)
    big = together(12000, [(0, 1.0, dict(low=56, ring=6.5, **deep)), (9, .7, dict(low=61, ring=7.5, **deep)),
                           (19, .5, dict(low=53, ring=7, **deep))])
    tom = dict(spot=.45, bend=.35, stick=1.1, wet=.28, seconds=.6)
    mid = together(6000, [(0, 1.0, dict(low=104, ring=8, **tom)), (12, .6, dict(low=112, ring=9, **tom))])
    rim = dict(spot=.95, bend=.06, stick=1.8, wet=.35, seconds=.4)
    tak = together(3600, [(0, 1.0, dict(low=235, ring=22, **rim)), (14, .6, dict(low=262, ring=24, **rim))])
    return punch(big, 1.7, .35), punch(mid, 1.8, .35), punch(tak, 1.6, .35)


def build(out):
    plain = list(tp.SAMPLES)
    new = ins.build()
    name, x, v, start = new[0]
    new[0] = (name, hooks.soften(x, start, 6), v, start)
    tp.grid.clear()
    for i in range(16):
        tp.put_drone(tp.new_bar(), ROOTS[i % 8], 36)
    ins.balance(new)

    empty = np.array([1.0, 0.0])
    for i in (tp.LEAD, tp.FULL, tp.BUZZ, tp.JING, tp.GREAT):
        new[i - 1] = ('', empty, 0, None)
    for i, name, x in zip((BIG, MID, TAK), ('big drums', 'middle drums', 'rim'), kit()):
        new[i - 1] = (name, x, 64, None)
    gurdy.LEAD_VOLUME = 54
    gurdy.ACCENT = 1                                     # a bit more of the bow's scrape
    gurdy.RELEASE = 2                                    # notes die away more gently
    lead = gurdy.samples()
    tp.SAMPLES[:] = new + lead

    for i, bar in enumerate(tp.grid):
        hits = FILL if i % 8 == 7 else (BEAT if i < 8 else BIGGER)[i % 2]
        for r, k in enumerate(hits):
            if k in HITS:
                s, v = HITS[k]
                bar[r][tp.CH_DRUM] = (tp.PERIODS[KIT_NOTE], s, 0xC, v)
        p, s, _, v = bar[0][tp.CH_DRONE]                  # the wheel is jerked in time with the tune
        for r in (6, 12):
            bar[r][tp.CH_DRONE] = (0, 0, 0xC, v)
        for r in (3, 9, 14):
            bar[r][tp.CH_DRONE] = (0, 0, 0xC, round(v * .72))
    rows = [r for b in tp.grid for r in b]
    tune = hooks.read(TUNE) * 2
    gurdy.put_tune(rows, tune, lead, tp.CH_TUNE)
    gurdy.put_tune(rows, tune, lead, 3, gurdy.DELAY, gurdy.ECHO)
    tp.grid[0][0][3] = (0, 0, 0xF, 7)
    result = tp.write_mod(os.path.join(tp.HERE, out))
    tp.SAMPLES[:], used = plain, list(tp.SAMPLES)
    return result, used


if __name__ == '__main__':
    result, used = build('tune-3.mod')
    print(result)
    for name, x, v, _ in used:
        if name:
            print(f'  {name:18} {len(x):6}  volume {v}')
