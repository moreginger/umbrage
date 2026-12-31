"""The forest stage's music, written for the game's own player.

It grows from the test piece in ../placeholder (test_piece_v5.py): the same three
riffs, hurdy-gurdy, drums and plucked string. New here: a struck bass that moves
under the tune, a richer hurdy-gurdy that is fuller still in the closing, a second
riff that develops, a plucked string that is in tune, more varied drums, and parts
that can repeat for as long as the fight stays in them.

The instruments and the ways of playing them are here too, and ../village/village.py uses them.
Run:  python3 ../build.py out-folder   (makes both pieces: see player.py for what it writes)
"""
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'placeholder')]
import gurdy
import hooks
import instruments as ins
import make_test_piece as tp
import riffs
import tune3

TICKS = 7                            # ticks in a row; a tick is 1/50 s. 16 rows to a bar
DRUM, TUNE, BASS, ECHO = range(4)    # sound channels: 0 and 3 are left, 1 and 2 right
ECHO_ROWS, ECHO_LOUD = 3, .18

# ---------------------------------------------------------------- instruments
LONG, SHORT = (7600, 8400), (5600, 6400)   # how long the hurdy-gurdy's loops may be, in bytes
rng = np.random.default_rng(23)


def even_turns(f, size):
    """gurdy.best_loop, but with an even number of turns, so a string an octave lower fits too."""
    def miss(n):
        t = f * n / gurdy.RATE
        return abs(1200 * np.log2(2 * round(t / 2) / t))
    n = min(range(*size, 2), key=miss)
    return n, 2 * round(f * n / gurdy.RATE / 2), miss(n)


# From a real one, at the start of Andrey Vinogradov's "Lullaby": strings an octave apart, where the higher ones are two that are not quite in tune,
# so they drift slowly in and out of each other. And the pitch is steady: no waver, as a key can't be shaken like a finger on a violin.
# Matching the recording's tone as well was tried twice, brighter and darker, and lost the twang. So the tone (gurdy.TONE), the buzz and the drone are our own.
PAIR = (0, 1.0, .115), (1, .92, .13)


def string(names, size, octaves, pair=None):
    """The three samples of one string (or a pair of them), so many octaves from the note that the loop is made for."""
    kept = gurdy.BASES, gurdy.best_loop, gurdy.STRINGS

    def loop(f):
        n, turns, miss = even_turns(f / 2 ** octaves, size)
        return n, round(turns * 2 ** octaves), miss
    gurdy.BASES, gurdy.best_loop, gurdy.STRINGS = [n[0] + str(int(n[1]) + octaves) for n in names], loop, pair or kept[2]
    out = gurdy.samples()
    gurdy.BASES, gurdy.best_loop, gurdy.STRINGS = kept
    return out


def strings(size, high, low, buzz):
    """The tune's three samples: a string at the note, a pair an octave above, and one an octave below, at the loudness given."""
    layers = [(string(gurdy.BASES, size, 0), 1), (string(gurdy.BASES, size, 1, PAIR), high)] + ([(string(gurdy.BASES, size, -1), low)] if low else [])
    rms = lambda x: np.sqrt(np.mean(x[gurdy.ATTACK:] ** 2))
    out = []
    for k, name in enumerate(gurdy.BASES):
        at = layers[0][0][k][3]
        first = layers[0][0][k][1] / rms(layers[0][0][k][1])
        x = first
        for layer, loud in layers[1:]:
            y = layer[k][1] / rms(layer[k][1])
            x = x + loud * y * together(first, y, at)
        x = alive(x, at, even_turns(gurdy.freq(name), size)[1] // 2, .22)
        x = x / np.abs(x[at:]).max()
        out.append((rattle(np.tanh(1.1 * x), gurdy.freq(name), buzz), at))
    return out


def together(a, b, at, step=128):
    """The low string can lurch when the wheel first catches it. This holds it to the pace of the high one until the loop."""
    loud = lambda x: np.array([np.sqrt(np.mean(x[max(0, k - step):k + step] ** 2)) for k in range(0, at, step)])
    gain = np.append(np.minimum(1, loud(a) / loud(b)), 1)
    return np.interp(np.arange(len(a)), np.arange(len(gain)) * step, gain)


def alive(x, at, turns, depth=.38):
    """Every overtone of a real string comes and goes by itself. A fixed blend is what makes a sound like a cheap keyboard.
    Each one here gets slow swells of its own, in whole cycles of the loop, so the loop still has no seam."""
    loop = len(x) - at
    X = np.fft.rfft(x[at:])
    h = np.round(np.arange(len(X)) / turns).astype(int)
    t = 2 * np.pi * (np.arange(len(x)) - at) / loop
    change = np.zeros(len(x))
    for k in range(1, h.max() + 1):
        part = np.fft.irfft(np.where(h == k, X, 0), loop)
        part = np.concatenate([part[-at:], part])
        a, b, c = rng.uniform(0, 2 * np.pi, 3)
        deep = depth * min(1, .35 + k / 8)             # the lowest ones move least, so the note itself stays steady
        change += part * deep * (.6 * np.sin(t + a) + .5 * np.sin(2 * t + b) + .35 * np.sin(3 * t + c))
    return x + change * np.clip(np.arange(len(x)) / at, 0, 1)


def rattle(x, f, loud):
    """The loose bridge that buzzes when the wheel is jerked: only at the start of a stroke, and gone before the loop."""
    n = gurdy.ATTACK
    t = np.arange(n) / gurdy.RATE
    x = x.copy()
    turn = (f / 2 * t + .004 * np.cumsum(rng.normal(size=n))) % 1
    hits = np.exp(-turn * 16) * (1 + .5 * rng.normal(size=n))
    buzz = ins.modes(hits - hits.mean(), gurdy.RATE, [(620, 5, .8), (1150, 6, 1.0), (1700, 7, .8), (2400, 8, .4)])
    buzz *= loud * np.sqrt(np.mean(x[n:] ** 2) / np.mean(buzz[:500] ** 2))
    top = np.abs(x[n:]).max()
    x[:n] += buzz * np.clip(t * 250, 0, 1) * np.exp(-t * 22) * np.clip((n - np.arange(n)) / 250, 0, 1)
    return np.clip(x, -top, top)                       # a peak here would make the whole sample quieter


def pluck(n=7000):
    """A pair of wire strings on a wooden box. ins.plucked has a fault: its string comes out longer than it should,
    so its overtones don't belong to the note. Here each string's length is checked by its pitch."""
    f0, total = tp.CLOCK / 381 * 256 / tp.LOOP, 0      # the pitch the other samples count as D4
    fine = ins.SIM
    size = int(n / gurdy.RATE * fine) + 2000
    whole = int(fine / f0)
    start = np.zeros(whole)
    for k in range(1, 40):                             # plucked a little under a sixth of the way along
        start += np.sin(np.pi * k * .155) / k ** .8 * np.sin(2 * np.pi * k * np.arange(whole) / whole + rng.uniform(0, 6))
    for detune, loud in ((1, 1.0), (1.0009, .7)):
        line, out = start.tolist(), np.zeros(size)
        for k in range(size):
            i = k % whole
            out[k] = line[i]
            line[i] = .9915 * (.76 * line[i] + .24 * line[(i + 1) % whole])
        period = ins.pitch_of(out[1000:int(fine * .5)], fine, f0)
        out = np.interp(np.arange(size) * period * f0 * detune / fine, np.arange(size), out, right=0)
        total = total + loud * out
    x = np.interp(np.arange(n) * fine / gurdy.RATE, np.arange(size), ins.lowpass(total, gurdy.RATE * .43, fine))
    t = np.arange(n) / gurdy.RATE
    x = .8 * x / np.abs(x).max() + .35 * ins.modes(x, gurdy.RATE, ins.BOX)
    x[:200] += .10 * rng.normal(size=200) * np.exp(-t[:200] * 300)      # the finger
    return ins.fade(x * np.clip(t * 900, 0, 1), .3)


STRIKE = 4096                        # the bass string's pluck dies away before the loop starts


def bass():
    """A low string struck over the wheel's drone. After the strike only the drone is left, and repeats."""
    loop, rate = tp.LOOP, gurdy.RATE
    d2 = rate / loop * 64
    drone = ins.hurdy([(d2, 64, 1.0, .18), (d2 * 1.5, 96, .7, .17), (d2 * 2, 128, .55, .16), (d2 * 2.0156, 129, .4, .15)],
                      STRIKE, loop, 0, bright=.4)
    drone = hooks.soften(drone, STRIKE, 6)
    t = np.arange(STRIKE) / rate
    hit = np.zeros(STRIKE)
    for k in range(1, 26):
        f = d2 * k * (1 + .00012 * k * k)
        hit += np.sin(2 * np.pi * f * t + k) * np.exp(-t * (3.2 + .75 * k)) * abs(np.sin(np.pi * k * .21)) / k ** .55
    hit = hit / np.abs(hit).max() + .35 * np.sin(2 * np.pi * 95 * t) * np.exp(-t * 34)
    hit *= np.clip(t * 700, 0, 1) * np.clip((STRIKE - np.arange(STRIKE)) / 1400, 0, 1)
    drone = drone / np.abs(drone).max()
    drone[:STRIKE] *= np.clip(t / .12, .35, 1) * np.clip(t * 700, 0, 1)
    x = .62 * drone
    x[:STRIKE] += .8 * hit
    return np.tanh(1.5 * x / np.abs(x).max())


MUSIC = .4                           # how loud all of it is in the game, so that the effects stand out. The drums are stored as quiet as they are heard,
                                     # and the effects fit in the room above them, so that the two can simply be added. The rest is turned down by its volumes
DRUMS = {'B': 60 / 64, 'M': 44 / 64, 'K': 44 / 64}   # the loudest hits of each drum, before that
SAMPLES = {}                         # name: (data, loop start or None)


# The bass, the drums and the plucked string have chance in them. These bring back the ones that were listened to and liked.
LIKED = dict(bass=35892066534824165416890094412449810619, drums=181854348420452607211632659619114599445,
             pluck=197306847856397294087705624648480902042)


def same_dice(name, dice=ins.rng):
    dice.bit_generator.state = dict(dice.bit_generator.state, state=dict(state=LIKED[name], inc=dice.bit_generator.state['state']['inc']), has_uint32=0)


def make_samples():
    gurdy.LEAD_VOLUME = 43
    for voice, size, high, low, buzz in (('one', LONG, .45, .25, .42), ('two', SHORT, .35, .65, .42)):
        for i, sample in enumerate(strings(size, high, low, buzz)):
            SAMPLES[voice, i] = sample
    same_dice('bass')
    SAMPLES['bass'] = (bass(), STRIKE)
    same_dice('pluck', rng)
    SAMPLES['pluck'] = (pluck(), None)
    same_dice('drums')
    for name, x in zip('BMK', tune3.kit()):
        SAMPLES[name] = (x, None)
    for name, (x, at) in SAMPLES.items():
        x = tp.to_bytes(x)
        SAMPLES[name] = (np.round(x * MUSIC * DRUMS[name]).astype(np.int8) if name in list(DRUMS) else x, at)


def power(name, skip=0):
    x, at = SAMPLES[name]
    x = x.astype(float)[at if at is not None else skip:]
    return np.sqrt(np.mean(x[:6000] ** 2))


# ---------------------------------------------------------------------- parts
# Each block: roots, drums, how the bass plays, the tune, and what else happens. Four bars each, but two for the way in.
# Riff B grew from the one in riffs.py, which said the same thing three times in even notes. It keeps the climbing
# opening, now in the first riff's lilt (3 + 3 + 2), and the third time it breaks away to a long high note and falls.
RIFF_B = """
    0 D4 3, 3 F4 3, 6 E4 2, 8 G4 2, 10 F4 6!
    0 E4 3, 3 C4 3, 6 D4 10!
    0 F4 3, 3 A4 3, 6 G4 2, 8 Bb4 2, 10 A4 6!
    0 G4 3, 3 E4 3, 6 F4 6!, 12 A4 4^
    0 Bb4 6!, 6 A4 2, 8 G4 4, 12 A4 2, 14 Bb4 2
    0 C5 3, 3 A4 3, 6 Bb4 6!, 12 G4 4^
    0 A4 6!, 6 G4 2, 8 F4 4, 12 E4 4
    0 C#4 3, 3 E4 3, 6 A4 10!"""
A, B, C = (text.strip('\n').splitlines() for text in (tune3.TUNE.strip(), RIFF_B.strip(), riffs.RIFF_C.strip()))
A_ROOTS, B_ROOTS, C_ROOTS = tune3.ROOTS, riffs.B_ROOTS, riffs.C_ROOTS

# One letter per row, capitals are loud. B big drums, M middle drums, K rim.
# Against the loudest hit, which is 63. While an effect plays, all hits come from a copy at half the loudness, so the soft ones here are about half too.
HITS = {'B': ('B', 63), 'b': ('B', 31.5), 'M': ('M', 63), 'm': ('M', 26), 'K': ('K', 63), 'k': ('K', 29)}
OPEN_1 = ['B---------------', '----------------', 'b--b------------', '--------------b-']
OPEN_2 = ['B---------b-----', '------k-----k---', 'B---------b-----', '------k---b---k-']
OPEN_3 = ['B--b------------', '------k---b-----', 'B--b----------b-', '------k-b---b-k-']
WAY_IN = ['B--k--k---b-m-m-', 'B-----B-K--mM-MM']
BEAT_A = ['B--M--B-K--mb-m-', 'B--M--B-K-mMb-mm', 'B--M--B-K--mb-m-', 'B--M-mB-K-mMbmMM']
TURN_A = BEAT_A[:3] + ['B--B--B-mmMMMMBB']
BEAT_B = ['B--m--B-K--Mb-m-', 'B--m--B-K-mMb-MM', 'B--m--B-K--Mb-m-', 'B--m--B-KmmMB-MM']
TURN_B = BEAT_B[:3] + ['B--B--B-BmMMBMMM']
BIG_1 = ['B-----B-K--mB-m-', 'B--m--B-KmmMBmMM', 'B-----B-K--mB-m-', 'B--m--B-KMmMBMMM']      # room under the long high notes, and busy as they fall
BIG_2 = ['B-m---B-K-mMB-mm', 'B-mM-mB-KmmMBmMM', 'B-mM-mB-K-mMB-mm', 'B--B-MB-mmMMBMBB']
BIG_3 = ['B-mM-mB-K-mMB-kk', 'BmmM-mB-KmmMBmMM', 'B-mM-mB-K-mMB-kk', 'BmmM-mB-KMmMBMMM']
BIG_4 = BIG_3[:3] + ['B--B--B-BMMMBBBB']

# How the bass plays: (row, loudness), and whether the last stroke steps towards the next bar's root.
STEADY = ([(0, 1), (6, .72), (12, .85)], False)
WALK = ([(0, 1), (6, .72), (12, .85), (14, .75)], True)
PUSH = ([(0, 1), (3, .66), (6, .85), (8, .95), (11, .66), (14, .85)], True)
HEAVY = ([(0, 1), (3, .62), (6, .95), (10, .62), (12, .95), (14, .8)], True)
SCALE = 'A1 Bb1 C2 D2 F2 G2 A2'.split()       # roots whose own fifth is in the scale, so not E

# Plucked hints, as (bar, row, note)
HINTS_1 = [(1, 0, 'A4'), (1, 3, 'F4'), (1, 6, 'G4'), (2, 0, 'A4'), (2, 3, 'F4'), (2, 6, 'E4')]
HINTS_2 = [(0, 0, 'G4'), (0, 3, 'E4'), (0, 6, 'F4'), (1, 0, 'G4'), (1, 3, 'E4'), (1, 6, 'D4'),
           (3, 0, 'G4'), (3, 3, 'E4'), (3, 6, 'C4')]
HINTS_3 = [(0, 0, 'D4'), (0, 2, 'F4'), (0, 4, 'E4'), (0, 6, 'G4'), (0, 8, 'F4'),
           (2, 0, 'F4'), (2, 2, 'A4'), (2, 4, 'G4'), (2, 6, 'Bb4'), (2, 8, 'A4')]

# Far away, on the echo's channel: the hurdy-gurdy, hardly there, as (bar, row, note, rows). It swells and dies away again, and an effect may cut it off.
FAR_1 = [(1, 8, 'D4', 18), (3, 2, 'C4', 13)]
FAR_2 = [(0, 10, 'A4', 16), (2, 10, 'F4', 10), (3, 10, 'E4', 6)]
FAR_3 = [(0, 12, 'A4', 12), (1, 10, 'Bb4', 8), (2, 12, 'A4', 16)]

BLOCKS = [
    dict(name='opening 1', roots='D2 D2 D2 C2', drums=OPEN_1, hints=HINTS_1, fade=True, far=FAR_1),
    dict(name='opening 2', roots='D2 D2 F2 C2', drums=OPEN_2, hints=HINTS_2, far=FAR_2),
    dict(name='opening 3', roots='D2 D2 F2 C2', drums=OPEN_3, hints=HINTS_3, far=FAR_3),
    dict(name='way in', roots='Bb1 A1', drums=WAY_IN, swell='D4'),
    dict(name='middle A1', roots=A_ROOTS[:4], drums=BEAT_A, bass=STEADY, tune=A[:4]),
    dict(name='middle A2', roots=A_ROOTS[4:], drums=TURN_A, bass=WALK, tune=A[4:]),
    dict(name='middle B1', roots=B_ROOTS[:4], drums=BEAT_B, bass=PUSH, tune=B[:4]),
    dict(name='middle B2', roots=B_ROOTS[4:], drums=TURN_B, bass=PUSH, tune=B[4:]),
    dict(name='closing C1', roots=C_ROOTS[:4], drums=BIG_1, bass=HEAVY, tune=C[:4], big=True),
    dict(name='closing C2', roots=C_ROOTS[4:], drums=BIG_2, bass=HEAVY, tune=C[4:], big=True),
    dict(name='closing A1', roots=A_ROOTS[:4], drums=BIG_3, bass=HEAVY, tune=A[:4], big=True),
    dict(name='closing A2', roots=A_ROOTS[4:], drums=BIG_4, bass=HEAVY, tune=A[4:], big=True),
]
# The order inside each part: first block when it is entered from the part before, block to go back to, last block.
# The opening plays 1, 2, then 3, 2, 3, 2... and always leaves through the way in.

LOUD = dict(tune=1.08, big=1.27, pluck=44, drone=22, far=11, middle=.80, closing=1.0, bass=31, bass_big=38)


# ------------------------------------------------------------------- playing
class Track:
    """What one sound channel is told on every tick: a volume, a period, and which sample to start, if any."""
    def __init__(self, ticks):
        self.vol, self.per, self.go = np.zeros(ticks), np.zeros(ticks, int), [None] * ticks


def bass_period(name):
    return tp.PERIODS[tp.note(name, tp.BASS)]


def put_drums(t, at, hits, loud):
    for r, k in enumerate(hits):
        if k in HITS:
            name, v = HITS[k]
            a = at + r * TICKS
            t.go[a] = (name, 0)
            t.per[a:], t.vol[a:] = tp.PERIODS[tune3.KIT_NOTE], v * loud


def step_to(root, after):
    """The note of the scale next to the following bar's root, on the side the bass is coming from."""
    i, j = SCALE.index(root), SCALE.index(after)
    if i == j:
        return SCALE[max(0, i - 1)] if i else SCALE[1]
    k = j + (1 if i > j else -1)
    return SCALE[k] if k != i else root


def put_bass(t, at, root, after, how, volume):
    strokes, walk = how
    for k, (r, loud) in enumerate(strokes):
        a = at + r * TICKS
        name = step_to(root, after) if walk and k == len(strokes) - 1 else root
        t.go[a] = ('bass', 0)
        t.per[a:], t.vol[a:] = bass_period(name), volume * loud


def put_drone(t, at, root, volume, fade, first):
    """The wheel alone: the pitch moves without a new start, with a small dip as it does."""
    if fade:
        t.go[at] = ('bass', STRIKE)              # straight into the loop, from silence
        t.vol[at:] = np.minimum(np.arange(len(t.vol) - at) * volume / (12 * TICKS), volume)
    elif first:
        t.go[at] = ('bass', STRIKE)              # started afresh in each block, under the drum, so a block can follow any other
        t.vol[at:] = volume
    elif t.per[at] != bass_period(root):
        n = min(10, len(t.vol) - at)
        t.vol[at:] = volume
        t.vol[at:at + n] = volume * np.linspace(.55, 1, 10)[:n]
    t.per[at:] = bass_period(root)


def breathe(t, at, end, bar):
    """The drone swells and sinks, once in every two bars, as slowly as someone asleep."""
    t.vol[at:end] *= 1 - .3 * np.cos(np.pi * np.arange(end - at) / (2 * bar)) ** 2 * np.clip(np.arange(end - at) / (4 * TICKS), 0, 1)


def put_far(t, at, end, notes, bar):
    t.vol[at:end], t.go[at:end] = 0, [None] * (end - at)
    for b, r, name, length in notes:
        i, p = choose(name)
        a, n = at + (b * bar + r) * TICKS, length * TICKS
        t.go[a] = (('one', i), gurdy.ATTACK)               # past the bow's scrape: nobody is near enough to hear that
        assert a + n <= end
        t.per[a:end] = p
        t.vol[a:a + n] = LOUD['far'] * np.sin(np.pi * np.arange(1, n + 1) / (n + 1)) ** .8


def put_hints(t, at, hints, bar=16):
    rows = {b * bar + r for b, r, _ in hints}
    for b, r, name in hints:
        for lag, loud in ((0, 1), (3, .48), (6, .24)):       # its own echoes, unless the next note comes first
            if lag and any(b * bar + r < q <= b * bar + r + lag for q in rows):
                break
            a = at + (b * bar + r + lag) * TICKS
            t.go[a] = ('pluck', 0)
            t.per[a:], t.vol[a:] = tp.PERIODS[tp.note(name, tp.TUNED)], LOUD['pluck'] * loud


def choose(name):
    s, p = gurdy.choose(name)
    return s - gurdy.FIRST, p


# Nobody plays every long note alike. Each in turn takes the next of these, which say how its loudness moves: a swell, a note that is leant on
# and then let go, or a plain one. The pitch stays put, as it does on a real one.
WAYS = [.07, -.16, .12, -.08]


def press(n, swell=.07):
    """How hard the wheel is turned through a note of n ticks: a push, a slight ease, then a swell if there is time, or a slow release."""
    k = np.arange(n)
    return 1 + .10 * np.exp(-k / 5) - .07 * np.exp(-((k - 16) / 9) ** 2) + swell * np.clip((k - 24) / 40, 0, 1)


def put_tune(t, notes, delay, loud):
    """notes: (row, name, length, stroke, voice, volume), with rows counted from the start of the piece."""
    echo = loud < 1
    end, last, used, held = -1, None, None, 0
    for r, name, length, stroke, voice, volume in notes:
        a, stop = (r + delay) * TICKS, (r + delay + length) * TICKS
        if a >= len(t.vol):
            break
        i, p = choose(name)
        s = (voice, i)
        if r == end and stroke == 'small' and not echo:
            t.go[a] = (s, 256)                   # a lighter stroke: skip part of the attack
        elif r != end or name == last or stroke:
            t.go[a] = (s, 0)
        elif s != used:
            t.go[a] = (s, 0 if echo else gurdy.ATTACK)
        v = volume * QUIET[s] * loud
        t.per[a:], t.vol[a:stop] = p, v
        stop_here = min(stop, len(t.vol))
        swell = WAYS[held % len(WAYS)]
        held += length >= 6
        if not echo:
            t.vol[a:stop_here] = v * press(stop - a, swell)[:stop_here - a]
            v = t.vol[stop_here - 1]
        if not echo and t.go[a] and t.go[a][1] == 0:       # a new stroke starts a shade flat, and is in tune three ticks later
            t.per[a:a + 3] = np.round(p * np.array([1.007, 1.004, 1.002]))[:len(t.per) - a]
        t.per[min(stop, len(t.per)):] = p
        fall = np.arange(1, max(1, len(t.vol) - stop) + 1)
        t.vol[stop:] = np.maximum(0, v - (.4 if echo else 1.7) * fall)[:max(0, len(t.vol) - stop)]
        end, last, used = r + length, name, s


QUIET = {}


def balance():
    """Makes the samples, and works out how loud each of the hurdy-gurdy's has to be played."""
    make_samples()
    rms = {k: power(k) for k in SAMPLES if k[0] in ('one', 'two')}
    least = min(rms.values())
    for k, v in rms.items():
        QUIET[k] = 41 * least / v


def play(blocks, rows=16, put_echo=lambda t, notes, bells: put_tune(t, notes, ECHO_ROWS, ECHO_LOUD)):
    """The whole piece once through, in the order the blocks are listed. Returns the tracks and each block's place. rows: how many to a bar.
    put_echo gets the notes of the tune, and the bells as (row, note, loudness), with rows counted from the start of the piece."""
    bar, places, at = rows * TICKS, [], 0
    for b in blocks:
        n = len(b['drums']) * bar
        places.append((at, at + n))
        at += n
    drum, tune, bas, echo = tracks = [Track(at) for _ in range(4)]
    notes, bells = [], []
    names = lambda b: b['roots'].split() if isinstance(b['roots'], str) else b['roots']
    for i, (b, (at, end)) in enumerate(zip(blocks, places)):
        roots, following = names(b), names(blocks[(i + 1) % len(blocks)])
        big = b.get('big')
        level = LOUD['closing'] if big else LOUD['middle'] if b.get('tune') else 1
        for k, (root, hits) in enumerate(zip(roots, b['drums'])):
            assert len(hits) == rows, (b['name'], hits)
            put_drums(drum, at + k * bar, hits, level)
            if 'bass' in b:
                put_bass(bas, at + k * bar, root, (roots + following[:1])[k + 1], b['bass'], LOUD['bass_big'] if big else LOUD['bass'])
            else:
                put_drone(bas, at + k * bar, root, LOUD['drone'], b.get('fade') and k == 0, k == 0)
        if 'bass' not in b and 'swell' not in b:
            breathe(bas, at, end, bar)
        if 'hints' in b:
            put_hints(tune, at, b['hints'], rows)
        if 'swell' in b:                         # the hurdy-gurdy grows out of nothing, up to the tune's own loudness
            s, p = choose(b['swell'])
            tune.go[at] = (('one', s), 0)
            n = end - at
            tune.vol[at:end] = np.minimum(1, np.linspace(.04, 1.25, n)) * QUIET['one', s]
            tune.per[at:end] = p
        if 'tune' in b:
            for k, line in enumerate(hooks.read('\n'.join(b['tune']))):
                assert all(r + length <= rows for r, _, length, _ in line), b['name']
                for r, name, length, stroke in line:
                    notes.append((at // TICKS + k * rows + r, name, length, stroke, 'two' if big else 'one', LOUD['big' if big else 'tune']))
        bells += [(at // TICKS + k * rows + r, name, loud) for k, r, name, loud in b.get('bells', [])]
    put_tune(tune, notes, 0, 1.0)
    put_echo(echo, notes, bells)
    for b, (at, end) in zip(blocks, places):     # after the tune's echo, which would silence them
        if 'far' in b:
            put_far(echo, at, end, b['far'], rows)
    return tracks, places
