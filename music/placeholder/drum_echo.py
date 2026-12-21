"""What tune 3 would sound like with an echo mixed into the drum channel.

A MOD file can't do this, so the drum channel is worked out here the way the game
would: 8-bit, at one fixed rate, adding a quarter of what it played 3 rows ago.
Run:  python3 drum_echo.py drums.wav drums-echo.wav   (the drum channel alone)
"""
import sys
import wave
import numpy as np
import make_test_piece as tp
import tune3

ROW = 7 * 0.02                       # seconds
LATE = 3                             # rows


def channel(used, echo):
    n = int(len(tp.grid) * 16 * ROW * tune3.KIT)
    dry = np.zeros(n)
    hits = [(i * 16 + r, row[tp.CH_DRUM]) for i, b in enumerate(tp.grid) for r, row in enumerate(b) if row[tp.CH_DRUM][1]]
    for (at, (_, s, _, v)), after in zip(hits, [h[0] for h in hits[1:]] + [len(tp.grid) * 16]):
        a, b = int(at * ROW * tune3.KIT), int(after * ROW * tune3.KIT)
        x = tp.to_bytes(used[s - 1][1]).astype(float) * v / 64
        dry[a:b][:len(x)] = x[:b - a]                    # a new hit cuts the last one
    out, late = np.round(dry), int(LATE * ROW * tune3.KIT)
    clipped = 0
    if echo:
        for a in range(late, n, late):                   # each stretch hears the one before it
            z = out[a:a + late]
            z += np.floor(out[a - late:a][:len(z)] / 4)
            clipped += int((np.abs(z) > 127).sum())
            np.clip(z, -128, 127, out=z)
    return out, clipped


if __name__ == '__main__':
    _, used = tune3.build('tune-3.mod')
    for echo, path in zip((False, True), sys.argv[1:]):
        x, clipped = channel(used, echo)
        t = np.arange(int(len(x) / tune3.KIT * 44100)) * tune3.KIT / 44100
        y = np.interp(t, np.arange(len(x)), x) / 128 * 0.5
        with wave.open(path, 'wb') as w:
            w.setparams((1, 2, 44100, 0, 'NONE', ''))
            w.writeframes((y * 32767).astype(np.int16).tobytes())
        print(path, f'{clipped} of {len(x)} samples clipped, rms {np.sqrt((x ** 2).mean()):.1f}')
