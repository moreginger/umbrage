"""Make her bow creaking as she draws it, a.wav to i.wav, beside this file. Uses the filters in ../roar/make.py.

    python3 -I make.py                          from the trimmed clips kept here
    python3 -I make.py CHAIR BOARDS LEATHER     cut the clips again first, from the three fetched files (159645, 248258, 127555)
"""
import importlib.util, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('roar', f'{HERE}/../roar/make.py')
roar = importlib.util.module_from_spec(spec); spec.loader.exec_module(roar)
roar.HERE = HERE            # so that it reads and writes here
R, clip, unit, eq, bump, high, even, shape = roar.R, roar.clip, roar.unit, roar.eq, roar.bump, roar.high, roar.even, roar.shape
CLIPS = [('chair', 0, 4.64, .46), ('boards', 1, .33, .64), ('leather', 2, 6.44, .26), ('leather2', 2, 4.54, .18),
         ('boards2', 1, 1.86, .47), ('chair2', 0, 5.44, .6)]     # name, which file, start, seconds


def cut(paths):
    for name, which, start, secs in CLIPS:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(start), '-t', str(secs), '-i', paths[which], '-ac', '1', '-af', 'volume=-5dB', '-ar', str(R),
                        '-c:a', 'pcm_s16le', '-map_metadata', '-1', '-fflags', '+bitexact', f'{HERE}/source-{name}.wav'], check=True)


SLIPS = (.0232, .053, .0832, .1126, .4763, .514, .5548, .6104)      # where each slip of the boards is loudest, seconds


def low(f, at, order=12): return 1 / np.sqrt(1 + (f / at) ** order)
def clean(name, floor): return unit(eq(clip(name), lambda f: high(f, floor, 8) * low(f, 3800)))


def bend(x, a, b, L):       # played at a speed that climbs from a to b: pitch and pace rise together, as the strain does
    s = np.linspace(a, b, int(L * R))
    return np.interp(np.cumsum(s) - s[0], np.arange(len(x)), x, right=0)


def piece(x, start, secs, speed, soft=.002):     # one slip or one creak out of a clip, with soft ends
    p = roar.slower(x[int(start * R):int((start + secs) * R)], speed)
    k = int(soft * R); p[:k] *= np.linspace(0, 1, k); p[-3 * k:] *= np.linspace(1, 0, 3 * k)
    return unit(p)


def add(y, p, at, loud):
    i = int(at * R); m = min(len(p), len(y) - i); y[i:i + m] += loud * p[:m]


def closer(x, gone, secs):  # leave out a quiet stretch, with a short cross-fade
    i, j, k = int(gone * R), int((gone + secs) * R), int(.004 * R); r = np.linspace(0, 1, k)
    return np.concatenate([x[:i], x[i:i + k] * (1 - r) + x[j:j + k] * r, x[j + k:]])


def a():     # one recording, nothing added: an old wooden chair taking a weight. Three slips, six more, then they run together
    L = .348
    x = closer(clean('chair', 150)[int(.012 * R):], .058, .055)
    x = even(bend(x, .90, 1.09, L), .5, 30)
    return shape(eq(x, lambda f: bump(f, 700, .8, .8)), (0, .75), (.06, .7), (.2, .8), (.335, 1), (L, 0)), 1.8


def b(pitch=1):     # real slips of floorboards, set in calculated time: three creaks, each longer, faster, higher and louder
    L = .39
    x, y, rng = clean('boards', 150), np.zeros(int(L * R)), np.random.default_rng(4)
    k = 0
    for start, n, gap in ((.002, 5, .0145), (.100, 8, .012), (.225, 17, .0088)):
        at = start
        for i in range(n):
            s = SLIPS[k % len(SLIPS)]; k += 1
            p = at / L
            q = piece(x, s - .0025, .022, (1 + .4 * p) * pitch, .001); q *= np.exp(-np.arange(len(q)) / R * 75 * pitch)
            add(y, unit(q), at, (.45 + .55 * p) * rng.uniform(.45, 1))
            at += gap * (1.25 - .5 * i / n) * rng.uniform(.7, 1.3)
    return shape(eq(y, lambda f: bump(f, 1500 * pitch, .8, .8)), (0, 1), (.37, 1), (L, 0)), 1.6


def c():     # one recording, its pauses shortened: leather rubbed, as of a grip and a glove. Three low creaks, short, longer, longest
    L = .34
    x, z, y = clean('leather', 130), clean('leather2', 130), np.zeros(int(L * R))
    add(y, piece(x, .015, .048, .95), .001, .6)
    add(y, piece(x, .175, .062, 1.02), .092, .75)
    p = bend(z[int(.026 * R):], 1.05, 1.4, .112)
    add(y, unit(even(p, .5, 20) * np.interp(np.arange(len(p)) / R, (0, .004, .102, .112), (0, .8, 1, 0))), .195, 1)
    return shape(eq(y, lambda f: bump(f, 1500, 1, 3)), (0, .8), (.32, 1), (L, 0)), 1.6


# ---- round 2: all in the family of b. 36 different slips instead of 8, so nothing should be heard as a copy
BOARDS = [('boards', s) for s in SLIPS] + [('boards', .4963), ('boards2', .0332), ('boards2', .0440), ('boards2', .1110), ('boards2', .1556), ('boards2', .4318)]
CHAIR = [('chair', s) for s in (.0289, .0455, .1367, .1543, .3186, .3385, .4240)] + \
        [('chair2', s) for s in (.0139, .0289, .1435, .2194, .2621, .2971, .3082, .3194, .3421, .3800, .4141, .4537, .4788, .5045, .5678)]


def slip(which, speed, die=110):        # one slip, loudest 2 ms after it starts
    name, s = which
    q = piece(clean(name, 150), max(0, s - .002 * speed), .014 * speed, speed, .0007)
    return unit(q * np.exp(-np.arange(len(q)) / R * die))


def centre(q): P = np.abs(np.fft.rfft(q, 2048)) ** 2; return (P * np.fft.rfftfreq(2048, 1 / R)).sum() / P.sum()


def rising(slips, mix, rng):            # from the dullest slip to the brightest, but not in strict order
    c = np.array([np.log2(centre(slip(s, 1))) for s in slips])
    return [slips[i] for i in np.argsort(c + rng.normal(0, mix, len(c)))]


def spread(pool, n):                    # n slips in order. When there are too few, some come twice, but moved three places on, so never side by side
    k = [int(i) for i in np.linspace(0, len(pool) - 1, n)]
    for i in range(1, n):
        if k[i] == k[i - 1]: j = i + 3 if i + 3 < n else i - 4; k[i], k[j] = k[j], k[i]
    return [pool[i] for i in k]


def steps(rng, L, first, last, wild, curve=1):     # when each slip comes: gaps shrink from first to last, each made longer or shorter by chance
    at, out = .001, []
    while at < L:
        out.append(at); at += (first + (last - first) * (at / L) ** curve) * np.exp(rng.normal(0, wild))
    return out


def d():     # against the ratchet and the copies: b's three creaks, with hardly a slip used twice, uneven gaps and loudness, and filling the full draw
    L = .48
    rng, y = np.random.default_rng(11), np.zeros(int(L * R))
    times = [t for start, secs, first, last in ((0, .088, .017, .013), (.118, .125, .015, .010), (.272, .19, .013, .0065)) for t in start + np.array(steps(rng, secs, first, last, .33))]
    pool = rising(BOARDS + CHAIR, .25, rng)
    pick = spread(pool, len(times))
    for t, s in zip(times, pick):
        p = t / L
        add(y, slip(s, .95 + .2 * p), t, (.6 + .4 * p) * np.exp(rng.normal(0, .25)))
    return shape(eq(y, lambda f: bump(f, 1200, .8, .8)), (0, 1), (.465, 1), (L, 0)), 1.6


def string(x, a, b, hold=.985):         # a string set going by the slips themselves, so with no start of its own, tightening from a to b Hz
    y, n = np.zeros(len(x)), len(x)
    f = a * (b / a) ** (np.arange(n) / n)
    for i in range(n):
        w = R / f[i] - .5; j = int(w); r = w - j
        if i > j + 2: y[i] = hold * ((1 - r) * (y[i - j] + y[i - j - 1]) + r * (y[i - j - 1] + y[i - j - 2])) / 2
        y[i] += x[i]
    return unit(eq(y, lambda f: high(f, 180, 8) * low(f, 1500, 4)))


def e():     # against the floorboards, for a small bow. Slips cut lighter, one body that all of them sound through, and a string that tightens under them
    L = .48
    rng, y = np.random.default_rng(5), np.zeros(int(L * R))
    times = [t for start, secs, first, last in ((0, .10, .016, .012), (.125, .125, .014, .010), (.275, .19, .012, .007)) for t in start + np.array(steps(rng, secs, first, last, .3))]
    pool = rising(BOARDS + CHAIR, .25, rng)
    pick = spread(pool, len(times))
    for t, s in zip(times, pick):
        p = t / L
        add(y, slip(s, 1.2 + .25 * p, 150), t, (.65 + .35 * p) * np.exp(rng.normal(0, .2)))
    wood = unit(eq(y, lambda f: high(f, 380, 6) * (.55 + bump(f, 640, .1, 1.6) + bump(f, 1380, .1, 2.2) + bump(f, 2250, .1, 1.2) - 2)))
    pull = shape(string(y, 230, 400), (0, .35), (L, 1))
    return shape(wood + .24 * pull, (0, 1), (.46, 1), (L, 0)), 1.5


def f():     # against an unclear strain: one pull, not three creaks. It never stops or starts again: slow heavy slips that tighten into a groan
    L = .496
    rng, y = np.random.default_rng(8), np.zeros(int(L * R))
    times = steps(rng, L - .012, .022, .0055, .22, .6)
    pool = rising(BOARDS + CHAIR, .1, rng)
    pick = spread(pool, len(times))
    for t, s in zip(times, pick):
        p = t / L
        add(y, slip(s, .85 + .5 * p), t, 10 ** (-7 * (1 - p) / 20) * np.exp(rng.normal(0, .15)))
    return shape(eq(y, lambda f: bump(f, 1300, .9, .8)), (0, 1), (.48, 1), (L, 0)), 1.4


# ---- round 3: "try B but lower pitch". The same slips at the same moments, each played slower
def g(): return b(.8)       # about 4 semitones down
def h(): return b(.64)      # about 8
def i():                    # all of b slowed, so the creaks also come further apart, up to the half second that a full draw takes
    x, drive = b(); L = .5
    return shape(roar.fit(roar.slower(x, .74), L), (0, 1), (.48, 1), (L, 0)), drive


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 4: cut(sys.argv[1:])
    for how in (g,): roar.finish(*how(), how.__name__)
