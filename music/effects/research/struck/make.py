"""Make the candidates a.wav, b.wav and c.wav beside this file: the beast strikes her little brother down.
Uses the tools of ../wards/make.py, so that he stays the boy of ../wards/e.wav, and the clips' cutter and the blow of ../stunned/make.py.

    python3 -I make.py                                              from the trimmed clips kept here
    python3 -I make.py YARGH INJURY GRUNTS IMPACT BODY LEAVES       cut the clips again first, from the six fetched files
"""
import importlib.util, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True


def tools(name):
    spec = importlib.util.spec_from_file_location(name, f'{HERE}/../{name}/make.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


wards, st = tools('wards'), tools('stunned')
st.HERE = HERE              # so that it reads and writes here
st.CLIPS = [('yargh', 1.12, 1.46), ('injury', .25, .50), ('grunts', 5.65, .36), ('impact', .07, .20), ('body', .43, .50), ('leaves', .03, .40)]     # name, start, seconds
R, clip, level, eq, faster, fit, bump, high, low, even, shape = (getattr(st, k) for k in 'R clip level eq faster fit bump high low even shape'.split())
SMALL = 1.36                # what made the man of wards/e a boy: his resonances times this
plain = wards.pitch


def boy(x, contour, warp, up, small=SMALL):     # wards.voice(), but its pitch finder is kept within a quarter of a contour read off the spectrogram
    """contour: (second in x, Hz). warp: (second out, second in x). up: (second out, times the pitch)."""
    def near(x, lo, hi, hop=.005):
        w = int(.03 * R); win = np.hanning(w); own = np.fft.irfft(np.abs(np.fft.rfft(win, 4 * w)) ** 2); y = np.pad(x, w); out = []
        for t in np.arange(0, len(x) / R, hop):
            i = int(t * R) + w - w // 2; s = y[i:i + w]; c = np.interp(t, *zip(*contour))
            r = np.fft.irfft(np.abs(np.fft.rfft((s - s.mean()) * win, 4 * w)) ** 2); r = r / (r[0] + 1e-9) / (own / own[0] + 1e-3)
            a, b = int(R / c / 1.25), int(R / c * 1.25) + 1; k = a + r[a:b].argmax(); out.append(R / k if r[k] > .4 else c)
        return np.array(out), hop
    wards.pitch = near
    try: return wards.voice(x, 0, 0, warp, up, small)
    finally: wards.pitch = plain


BANDS = np.geomspace(300, 3600, 22)


def tone(x):                # the smoothed spectrum of the loud part, in dB: where a voice's resonances sit
    n, h = 4096, int(.04 * R); w = np.hanning(h)
    p = [np.abs(np.fft.rfft(x[i:i + h] * w, n)) ** 2 for i in range(0, len(x) - h, h // 4)]
    top = max(q.sum() for q in p); p = sum(q for q in p if q.sum() > .1 * top); f = np.maximum(np.fft.rfftfreq(n, 1 / R), 1)
    d = np.array([10 * np.log10(np.average(p, weights=np.exp(-.5 * (np.log2(f / b) / .17) ** 2))) for b in BANDS])
    return d - d.mean()


def e_voice():              # the voice alone of ../wards/e.wav
    v = wards.voice(wards.clip('yargh'), 180, 480, [(0, .055), (.10, .17), (.2, .33), (.32, 1.0)], [(0, 1.2), (.1, 1.3), (.32, 1.25)], SMALL)
    return shape(even(v, .35), (0, 0), (.006, 1), (.2, 1), (.32, 0), (.4, 0))


def like_e(x, most=9):      # another man's voice, its smoothed spectrum moved towards that of wards/e, by at most this many dB
    d = np.clip(tone(e_voice()) - tone(x), -most, most)
    return eq(x, lambda f: 10 ** (np.interp(np.log(f), np.log(BANDS), d) / 20))


def falls(L, at, loud=.45):     # a small body dropping into leaves: the recordings of ../falls, faster, so lighter
    body = eq(faster(clip('body', .06), 1.25), lambda f: high(f, 150, 6) * low(f, 900))
    leaves = eq(faster(clip('leaves', .02), .8), lambda f: high(f, 350) * low(f, 2200, 3))
    x = fit(level(even(body, .2)), L - at) + .6 * fit(level(even(leaves, .45)), L - at)
    return loud * fit(shape(x, (0, 0), (.006, 1), (.07, .9), (L - at, 0)), L, at)


def injury(small=SMALL):
    return boy(clip('injury'), [(0, 310), (.10, 335), (.16, 325), (.24, 250), (.35, 175), (.5, 150)],
               [(0, .025), (.10, .12), (.17, .19), (.34, .36)], [(0, 1.72), (.04, 1.8), (.12, 1.66), (.2, 1.6), (.34, 1.4)], small)


def argh(small=SMALL):
    return boy(clip('grunts'), [(0, 330), (.06, 385), (.10, 415), (.15, 375), (.22, 315), (.30, 260), (.36, 200)],
               [(0, .055), (.05, .10), (.18, .22), (.32, .33)], [(0, 1.4), (.05, 1.42), (.2, 1.3), (.32, 1.2)], small)


def yargh():
    return boy(clip('yargh'), [(0, 200), (.12, 400), (.18, 445), (.6, 370), (1, 280), (1.2, 235), (1.46, 150)],
               [(0, .15), (.05, .20), (.14, .45), (.26, .95), (.38, 1.38)], [(0, 1.36), (.05, 1.42), (.2, 1.3), (.38, 1.2)])


def a():      # the man of wards/e, the same shout: from its highest point straight down to its end, with nothing before
    L = .52
    v = shape(fit(level(even(yargh(), .5)), L), (0, 0), (.004, 1.5), (.06, 1.35), (.16, 1.1), (.27, .75), (.38, 0), (L, 0))
    return v + .9 * st.thump(L) + falls(L, .29), 3


def b():      # another man, kicked in the belly: a hard start, a level yelp, and the voice gone into breath
    L = .44
    v = shape(fit(level(even(like_e(injury()), .35)), L), (0, 0), (.004, 1.4), (.06, 1.3), (.16, 1.1), (.28, .7), (.37, 0), (L, 0))
    return v + .9 * st.thump(L), 3


def c():      # a third man's "argh": it jumps up and tumbles down, then he drops into the leaves
    L = .56
    v = shape(fit(level(even(like_e(argh()), .35)), L), (0, 0), (.004, 1.4), (.08, 1.3), (.2, 1), (.28, .7), (.35, 0), (L, 0))
    return v + .9 * st.thump(L) + falls(L, .26), 2


if __name__ == '__main__':     # only what was picked: some of the others need clips that aren't kept here (see CREDITS.md)
    if len(sys.argv) == 7: st.cut(sys.argv[1:])
    for how in (b,): st.finish(*how(), how.__name__)
