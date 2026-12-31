"""The village stage's music: a lament with bells, for a burning village that cast them.

The people here believed that the sound of a bell guides the dead home. So a great bell tolls through all of it, and at the end the bells
are rung in changes: four of them, one after the other, in a new order in every bar.

What it shares with the forest's music (../forest/forest.py): the key, the hurdy-gurdy, the drums and the struck bass, and one small idea.
The forest's tune is a falling third and then a step (A F G, A F E). Here the third is filled in and comes to rest on the step (A G F G),
as an answer to a rising fifth, D A, which is the bell's call. In the second tune the third falls in ever lower places.
What is different: it sways in 6/8, with 12 rows to a bar, where the forest marches in 4/4 with a limp. And there is no C sharp, so nothing pulls it home.

The bell takes the place in memory of the forest's plucked string.
Run:  python3 ../build.py out-folder
"""
import numpy as np
import forest
import gurdy

from forest import ECHO, TICKS, tp

ROWS = 12                            # to a bar. The beats are on 0 and 6
BELL_ROWS = 9                        # how long the tune's echo keeps out of a bell's way


# ----------------------------------------------------------------------- bell
STRUCK = 3830                        # the blow dies away before the loop starts
LOOP = 3170                          # holds a whole number of turns of everything that rings on
BELL_LEVEL = 46                      # the volume of the hardest blow, as the forest's LOUD
# A bell's own tones, against the note one hears: how many turns in the loop, how loud, how fast it dies away. The third above is a minor one, which is
# what makes a bell sound mournful. No bell is quite round, so each tone is two that beat against each other. This one is cracked, so they beat more than they should.
RINGS_ON = [(50, .55), (51, .13), (100, 1.0), (101, .45), (120, .62), (121, .25), (150, .22), (200, .50), (202, .22)]
DIES = [(2.51, .40, 7), (2.66, .32, 8), (3.01, .55, 8), (3.36, .20, 11), (4.17, .42, 13), (5.42, .30, 18), (6.79, .22, 25), (8.21, .16, 34), (9.7, .12, 42)]


def bell():
    """A bronze bell on D4. Played lower it is a bigger one, as a bell twice the size sounds an octave lower in every way."""
    dice = np.random.default_rng(41)
    k = np.arange(STRUCK + LOOP) - STRUCK
    t = (k + STRUCK) / gurdy.RATE
    x = np.zeros(len(k))
    for turns, loud in RINGS_ON:     # louder at first, and level from the loop on, where the score turns it down
        x += loud * np.sin(2 * np.pi * turns * k / LOOP + dice.uniform(0, 6)) * (1 + 1.1 * np.exp(-t * 9) * np.clip(-k / 900, 0, 1))
    f = gurdy.freq('D4')
    for ratio, loud, fast in DIES:
        for detune in (1, 1.004):
            x += loud * np.sin(2 * np.pi * f * ratio * detune * t + dice.uniform(0, 6)) * np.exp(-t * fast) * np.clip(-k / 600, 0, 1)
    clapper = np.diff(dice.normal(size=len(k) + 1)) * np.exp(-t * 260) * .5
    return np.tanh(1.15 * (x + clapper) / np.abs(x).max()) * np.clip(t * 2500, 0, 1)


def ring(t, a, name, loud, lasts=2.6):
    """A blow on a bell. It rings until something else is played on the same channel. The big ones last longer."""
    p = tp.PERIODS[tp.note(name, tp.TUNED)]
    t.go[a] = ('bell', 0)
    struck = STRUCK * p / tp.CLOCK * 50                    # in ticks
    after = np.clip(np.arange(len(t.vol) - a) - struck * .6, 0, None) * .02
    t.per[a:], t.vol[a:] = p, loud * BELL_LEVEL * np.exp(-after / (lasts * p / 762)) - .8 * (after > 0)
    t.vol[a:] = np.maximum(t.vol[a:], 0)


# ---------------------------------------------------------------------- tunes
# One line per bar, as in ../placeholder/riffs.py.
# The call: a rising fifth, and an answer that comes down through the forest's falling third. The second time it reaches higher, and falls further.
CALL = """
    0 D4 4!, 4 A4 8
    0 A4 2!, 2 G4 2, 4 F4 2, 6 G4 6!
    0 F4 4!, 4 D4 2, 6 F4 4!, 10 G4 2
    0 E4 10!
    0 D4 4!, 4 A4 8
    0 Bb4 4!, 4 A4 2, 6 G4 4!, 10 F4 2
    0 E4 6!, 6 F4 2, 8 E4 2, 10 C4 2
    0 D4 10!"""
CALL_ROOTS = 'D2 D2 Bb1 C2 D2 G2 A1 D2'.split()
# The search: the falling third and its step, each time lower, then a climb that stops on an open question.
SEARCH = """
    0 C5 6!, 6 A4 4, 10 Bb4 2
    0 G4 6!, 6 E4 4, 10 F4 2
    0 Bb4 6!, 6 G4 4, 10 A4 2
    0 F4 4!, 4 E4 2, 6 D4 6!
    0 D4 2!, 2 F4 2, 4 Bb4 2, 6 A4 4!, 10 G4 2
    0 A4 4!, 4 F4 2, 6 C5 6!
    0 Bb4 4!, 4 G4 2, 6 E4 4!, 10 G4 2
    0 A4 10!"""
SEARCH_ROOTS = 'F2 C2 G2 D2 Bb1 F2 C2 A1'.split()
# The flight: the call again, but it runs on up to the octave.
FLIGHT = """
    0 D4 2!, 2 A4 2, 4 D5 8
    0 D5 2!, 2 C5 2, 4 Bb4 2, 6 D5 4!, 10 Bb4 2
    0 C5 6!, 6 A4 4, 10 F4 2
    0 G4 4!, 4 E4 2, 6 G4 6!
    0 Bb4 2!, 2 D5 2, 4 Bb4 2, 6 A4 4!, 10 G4 2
    0 F4 4!, 4 G4 2, 6 Bb4 6!
    0 A4 4!, 4 G4 2, 6 E4 4!, 10 C4 2
    0 E4 10!"""
FLIGHT_ROOTS = 'D2 Bb1 F2 C2 G2 Bb1 A1 A1'.split()
CALL, SEARCH, FLIGHT = (x.strip('\n').splitlines() for x in (CALL, SEARCH, FLIGHT))

# ---------------------------------------------------------------------- drums
# One letter per row, as in forest.py
OPEN_1 = ['------------', '------------', '------------', '--------b-b-']
OPEN_2 = ['B-----------', '------k---b-', 'B-----------', '------k-b-b-']
OPEN_3 = ['B-----b-----', '------k---b-', 'B-----b-----', '------k-b-bm']
WAY_IN = ['B---b-K---m-', 'B-M-m-K-mMMM']
SWAY = ['B---m-K---m-', 'B---m-K-m-mm', 'B---m-K---m-', 'B-m-m-K-mMmm']
SWAY_ON = SWAY[:3] + ['B---M-B-MmMM']
TURN = ['B-m-m-K--mm-', 'B---mmK-m-mm', 'B-m-m-K--mm-', 'B-M-B-MmMMMB']
RUN = ['B-mmM-K-mmM-', 'B-mmMmK-mMmM', 'B-mmM-K-mmM-', 'BmmmMmKmMmMM']
RUN_ON = RUN[:3] + ['B-B-M-BmMMMB']

# How the bass plays: (row, loudness), and whether the last stroke steps towards the next bar's root
TREAD = ([(0, 1), (6, .75)], False)
WALK = ([(0, 1), (4, .62), (6, .85), (10, .7)], True)
DRIVE = ([(0, 1), (2, .55), (4, .7), (6, .95), (8, .6), (10, .8)], True)

# ---------------------------------------------------------------------- bells
# As (bar, row, note, loudness). A bell brings its own minor third, so it only goes with some chords: D under D, Bb and G; A under A, D and F; G under C and G
GREAT = 1.0
TOLL = .62                           # behind the tune
HINTS_2 = [(0, 0, 'D3'), (1, 0, 'D4'), (1, 4, 'A4'), (3, 0, 'D4'), (3, 4, 'G4')]
HINTS_3 = [(0, 0, 'D3'), (0, 8, 'D4'), (1, 0, 'A4'), (1, 6, 'G4'), (2, 0, 'D3'), (3, 0, 'A4'), (3, 2, 'G4'), (3, 4, 'E4')]
ALONE = [(0, 0, 'D3', GREAT), (2, 6, 'D3', .85)]


def small(hints):
    return [(b, r, n, GREAT if n == 'D3' else .6) for b, r, n in hints]


def toll(names):
    """One great blow at the start of each bar that has a bell named."""
    return [(b, 0, n, TOLL) for b, n in enumerate(names.split()) if n != '-']


def changes(orders):
    """The bells rung in changes, one every three rows, against the two beats of the bar. From one bar to the next, a bell moves by one place at most."""
    rung = dict(zip('1234', ('A4', 'G4', 'E4', 'D4')))
    return [(b, 3 * k, rung[c], .85 if k else 1.0) for b, order in enumerate(orders.split()) for k, c in enumerate(order)]


# The order of the blocks, and which ones repeat, is the same as the forest's: see music.h in the game
BLOCKS = [
    dict(name='opening 1', roots='D2 D2 D2 D2', drums=OPEN_1, tolls=ALONE, fade=True),
    dict(name='opening 2', roots='D2 D2 Bb1 C2', drums=OPEN_2, tolls=small(HINTS_2), far=[(2, 0, 'F4', 12), (3, 6, 'E4', 6)]),
    dict(name='opening 3', roots='D2 D2 Bb1 A1', drums=OPEN_3, tolls=small(HINTS_3), far=[(1, 9, 'D4', 14)]),
    dict(name='way in', roots='Bb1 A1', drums=WAY_IN, swell='D4', bells=toll('D3 A3')),
    dict(name='middle A1', roots=CALL_ROOTS[:4], drums=SWAY, bass=TREAD, tune=CALL[:4], bells=toll('D3 - D3 -')),
    dict(name='middle A2', roots=CALL_ROOTS[4:], drums=SWAY_ON, bass=WALK, tune=CALL[4:], bells=toll('D3 - A3 D3')),
    dict(name='middle B1', roots=SEARCH_ROOTS[:4], drums=TURN, bass=WALK, tune=SEARCH[:4], bells=toll('A3 - G3 D3')),
    dict(name='middle B2', roots=SEARCH_ROOTS[4:], drums=SWAY_ON, bass=WALK, tune=SEARCH[4:], bells=toll('D3 - G3 A3')),
    dict(name='closing C1', roots=FLIGHT_ROOTS[:4], drums=RUN, bass=DRIVE, tune=FLIGHT[:4], big=True, bells=changes('1234 2143 2413 4231')),
    dict(name='closing C2', roots=FLIGHT_ROOTS[4:], drums=RUN_ON, bass=DRIVE, tune=FLIGHT[4:], big=True, bells=changes('4321 3412 3142 1324')),
    dict(name='closing A1', roots=CALL_ROOTS[:4], drums=RUN, bass=DRIVE, tune=CALL[:4], big=True, bells=toll('D3 A3 D3 G3')),
    dict(name='closing A2', roots=CALL_ROOTS[4:], drums=RUN_ON, bass=DRIVE, tune=CALL[4:], big=True, bells=toll('D3 G3 A3 D3')),
]


def put_echo(t, notes, bells):
    """The fourth channel: the bells, and between them the echo of the tune."""
    rows = [r for r, _, _ in bells] + [len(t.vol)]
    late = forest.ECHO_ROWS
    for (r, name, loud), after in zip(bells, rows[1:]):
        ring(t, r * TICKS, name, loud)
        between = [n for n in notes if r + BELL_ROWS <= n[0] + late < after]
        if between:                                        # it starts afresh after a bell, and the next bell cuts it off
            forest.put_tune(t, between, late, forest.ECHO_LOUD)


def play():
    tracks, places = forest.play(BLOCKS, ROWS, put_echo)
    t = tracks[forest.TUNE]
    for b, (at, end) in zip(BLOCKS, places):               # where there is no tune, its channel is the bells'
        after = t.vol[end:].copy(), t.per[end:].copy()
        for bar, r, name, loud in b.get('tolls', []):
            ring(t, at + (bar * ROWS + r) * TICKS, name, loud)
        t.vol[end:], t.per[end:] = after
    return tracks, places
