"""Make the candidates a.wav, b.wav and c.wav beside this file: the heroine loses her last heart, cries out and drops to the forest floor.
Uses the filters in ../stunned/make.py, so that she stays the same girl.

    python3 -I make.py                                              from the trimmed clips kept here
    python3 -I make.py DAMAGED2 HEALED2 DAMAGED3 HEALED1 BODY LEAVES      cut the clips again first, from the six fetched files
"""
import importlib.util, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('stunned', f'{HERE}/../stunned/make.py')
st = importlib.util.module_from_spec(spec); spec.loader.exec_module(st)
st.HERE = HERE              # so that it reads and writes here
st.CLIPS = [('damaged2', 0, .33), ('healed2', .05, .48), ('damaged3', 0, .38), ('healed1', 0, .47), ('body', .43, .50), ('leaves', .03, .40)]     # name, start, seconds
R, clip, unit, level, eq, faster, fit, bump, high, low, even, shape = (getattr(st, k) for k in 'R clip unit level eq faster fit bump high low even shape'.split())
GIRL = 1.06                 # the speed-up of the chosen stunned/c.wav


def join(x, y, at, start, over=.03):    # x until `at`, then y from about `start`, moved a little so that the two waves line up
    n, i = int(over * R), int(at * R)
    old = x[i:i + n]
    j = max(range(int((start - .004) * R), int((start + .004) * R)), key=lambda j: np.dot(old, y[j:j + n]) / np.linalg.norm(y[j:j + n]))
    new = y[j:] * np.linalg.norm(old) / np.linalg.norm(y[j:j + n]); t = np.linspace(0, 1, n)
    return np.concatenate([x[:i], old * (1 - t) + new[:n] * t, new[n:]])


def longer(x, by, win=.04, slack=.006):     # the same pitch for longer: overlapping pieces, each moved so that it continues the wave before it
    n = int(win * R) & ~1; h = n // 2; s = int(slack * R); w = np.hanning(n + 1)[:n]
    x = np.pad(x, (s, n + s)); out = np.zeros(int(len(x) * by) + n); at = s; k = 0
    while True:
        out[k:k + n] += w * x[at:at + n]; k += h
        want = int(k / by) + s
        if want + s + n > len(x) or at + h + n > len(x): return out[:k]
        follow = x[at + h:at + h + n]
        at = max(range(want - s, want + s), key=lambda j: np.dot(follow, x[j:j + n]))


def bend(x, L, *points):    # tape whose speed changes: (second in the result, speed)
    speed = np.interp(np.arange(int(L * R)) / R, *zip(*points))
    return np.interp(np.cumsum(speed) - speed[0], np.arange(len(x)), x, right=0)


def drop(L, at):            # a real person hitting the ground, over real leaves: the highest part taken off, so that it is soft
    body = eq(faster(clip('body', .02), .9), lambda f: high(f, 130, 6) * bump(f, 230, .6, .8) * low(f, 900))
    leaves = eq(faster(clip('leaves', .02), .7), lambda f: high(f, 350) * low(f, 1800, 3))
    x = fit(level(even(body, .2)), L - at) + .42 * fit(level(even(leaves, .45)), L - at)
    return fit(shape(x, (0, 0), (.008, 1), (.10, .9), (.2, .4), (L - at, 0)), L, at)


def a():      # one long fall: the start of a hurt cry runs on into the same performer's long falling sigh, drawn out a little
    L = .78
    v = faster(join(clip('damaged2', .022), longer(clip('healed2', .08), 1.3), .08, .045), GIRL)
    v = eq(even(v, .5), lambda f: bump(f, 1000, .9, 1.5))      # her sigh is dull beside the cry, and a small speaker loses its low note
    v = shape(fit(level(v), L), (0, 0), (.004, 1.4), (.08, 1.3), (.2, 1.1), (.33, .8), (.44, .45), (.54, 0), (L, 0))
    return v + .85 * drop(L, .42), 1.4


def b():      # one cry held at full strength, then giving way
    L = .80
    v = bend(longer(clip('damaged3', .015), 1.4), L, (0, GIRL), (.20, GIRL), (.42, .80), (L, .74))
    v = shape(fit(level(even(v, .4)), L), (0, 0), (.008, 1.4), (.22, 1.2), (.36, 1), (.46, .5), (.56, 0), (L, 0))
    return v + .85 * drop(L, .44), 1.4


def c():      # two: the hurt cry, a catch, then a weak moan as she goes down
    L = .84
    v = shape(fit(level(even(faster(clip('damaged2', .022), GIRL), .25)), L), (0, 0), (.004, 1.5), (.08, 1.2), (.17, .8), (.215, 0), (L, 0))
    m = shape(fit(level(even(faster(clip('healed1', .03), GIRL), .35)), L, .235), (0, 0), (.235, 0), (.26, .8), (.36, .75), (.47, .45), (.58, 0), (L, 0))
    return v + m + .85 * drop(L, .48), 1.4


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 7: st.cut(sys.argv[1:])
    for how in (b,): st.finish(*how(), how.__name__)
