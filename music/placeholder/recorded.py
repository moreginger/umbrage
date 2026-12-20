"""Third set of instruments: the hurdy-gurdy is cut from real recordings.

The drums and plucked string stay simulated (see instruments.py). Needs ffmpeg
to read the recordings. Run:  python3 recorded.py   (builds test-piece-v3.mod)
"""
import os
import subprocess
import numpy as np
import instruments as ins
import make_test_piece as tp

SR = 44100
RATE = tp.RATE
NOTES = []                           # what was chosen, for checking


def read(name, start, end):
    path = os.path.join(tp.HERE, 'recordings', name)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(float)[int(start * SR):int(end * SR)]


def cut(x, guess, cycles, loop, attack, blend, skip=0.0, lively=0.0):
    """Find the stretch of a recording that repeats best with `cycles` in `loop`,
    and return it, with `attack` samples leading into it. `lively` favours stretches
    that keep the recording's brightness over ones that merely loop smoothly."""
    f0 = SR / ins.pitch_of(x, SR, guess)
    best = None
    for stretch in np.linspace(0.994, 1.006, 25):
        step = SR / (f0 * stretch) * cycles / loop
        y = ins.lowpass(x, min(0.43 * SR / step, SR * 0.45), SR)
        y = np.interp(np.arange(int(skip * len(x)), len(x) - 2, step), np.arange(len(x)), y)
        if len(y) < loop + attack + 10:
            raise ValueError('recording too short')
        same = np.cumsum(y[:-loop] * y[loop:])
        one, two = np.cumsum(y[:-loop] ** 2), np.cumsum(y[loop:] ** 2)
        at = np.arange(attack, len(y) - loop)             # where the loop could start
        part = lambda c: c[at - 1] - c[at - blend]
        score = part(same) / np.sqrt(part(one) * part(two) + 1e-9)
        if lively:
            edge = np.cumsum(np.diff(y, prepend=0) ** 2)
            power = np.cumsum(y ** 2)
            bright = np.sqrt((edge[at + loop - 1] - edge[at - 1]) / (power[at + loop - 1] - power[at - 1]))
            score = score + lively * np.minimum(bright / np.sqrt(edge[-1] / power[-1]), 1.3)
        k = int(score.argmax())
        if best is None or score[k] > best[0]:
            best = (float(score[k]), y[at[k] - attack:at[k] + loop].copy(), stretch)
    score, y, stretch = best
    w = np.sin(np.linspace(0, np.pi / 2, blend)) ** 2
    y[attack + loop - blend:] = y[attack + loop - blend:] * (1 - w) + y[attack - blend:attack] * w
    NOTES.append((cycles, round(score, 3), round(1200 * np.log2(stretch), 1)))
    return y / np.sqrt(np.mean(y ** 2))


def finish(y, attack, drive, knock=0.0):
    y = y * np.clip(np.arange(len(y)) / (0.22 * attack), 0, 1)
    y = np.tanh(drive * y / np.abs(y).max())
    return ins.key_knock(y, knock) if knock else y


def build():
    new = ins.build()
    loop, long, att = tp.LOOP, tp.LOOP * 3 // 2, 1100
    open_string = read('hurdy-gurdy-melody-string.mp3', 0.6, 4.1)
    low_string = read('hurdy-gurdy-drone-string.mp3', 0.8, 10.8)

    melody = cut(open_string, 253, 384, long, att, 900)
    under = new[1][1].astype(float)                        # the simulated string, for weight
    under = ins.lowpass(np.concatenate([under[:att], under[att:], under[att:att + 300]]), 1000, RATE)[:att + long]
    under /= np.sqrt(np.mean(under ** 2))
    lead = melody + 0.55 * under

    upper = cut(open_string, 253, 768, long, att, 900)
    fourth = cut(low_string, 122.8, 288, long, att, 900)
    full = melody + 0.6 * under + 0.35 * upper + 0.5 * fourth

    third = len(low_string) // 3
    drone = (1.0 * cut(low_string[:third], 122.8, 64, loop, 700, 600)
             + 0.8 * cut(low_string[third:2 * third], 122.8, 96, loop, 700, 600)
             + 0.6 * cut(low_string[2 * third:], 122.8, 128, loop, 700, 600))
    for i, y, a, d, k in ((0, drone, 700, 1.5, 0), (1, lead, att, 1.5, .2), (2, full, att, 1.7, .2)):
        new[i] = (new[i][0], finish(y, a, d, k), new[i][2], a)
    return new


if __name__ == '__main__':
    new = build()
    ins.balance(new)
    tp.SAMPLES[:] = new
    size, patterns = tp.write_mod(os.path.join(tp.HERE, 'test-piece-v3.mod'))
    print(f'{size} bytes of samples, {patterns} patterns')
    print('cycles per loop, how well it repeats (1 = perfectly), tuning nudge in cents:', NOTES)
