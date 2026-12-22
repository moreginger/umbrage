"""Turns a piece into data for the player in the game, and plays that data back on a PC.

write() makes three files:
  music.bin    what to tell the sound chip on each tick
  samples.bin  all the samples, for chip memory
  forest.h     where everything is, for the C compiler

music.bin, for each tick on which something changes:
  one byte     low half: which channels change, one bit each. High half: how many ticks after this one have no change (0 to 14)
               0xf0 ends a block
  per channel  1 bit: start a sample. 1 bit: new period. 6 bits: volume
               then the number of the sample, if one starts, and the number of the period, if it is new

Run:  python3 player.py folder out.wav [block ...]   (plays the blocks given, by number, and fades out over the last)
"""
import os
import re
import struct
import sys
import numpy as np

CLOCK = 3579545                      # NTSC sound clock
TICK = .02                           # a tick is 1/50 s, from a timer of its own
FULL = 63


def encode(tracks, places, instrument, period):
    out, starts = bytearray(), []
    for at, end in places:
        starts.append(len(out))
        lines, now = [], [None] * 4
        for t in range(at, end):
            mask, body = 0, b''
            for c, k in enumerate(tracks):
                v, p, go = min(FULL, int(round(k.vol[t]))), int(k.per[t]), k.go[t]
                if go is None and v == 0:
                    p = now[c][1] if now[c] else p             # nothing to hear: don't bother with the pitch
                if go is None and (v, p) == now[c]:
                    continue
                new = now[c] is None or p != now[c][1]
                if now[c] is None and p == 0:
                    new = False
                body += bytes([(go is not None) << 7 | new << 6 | v])
                if go is not None:
                    body += bytes([instrument(go)])
                if new:
                    body += bytes([period(p)])
                mask, now[c] = mask | 1 << c, (v, p)
            if mask or not lines or lines[-1][2] == 14:
                lines.append([mask, body, 0])
            else:
                lines[-1][2] += 1
        for mask, body, idle in lines:
            out += bytes([idle << 4 | mask]) + body
        out.append(0xf0)
    return bytes(out), starts


def write(folder, tracks, places, samples, blocks):
    bank, where = bytearray(4), {}                    # starts with silence, for samples that play once
    for name, (x, loop) in samples.items():
        x = x[:len(x) & ~1]
        where[name] = (len(bank), len(x), loop)
        bank += x.astype(np.int8).tobytes()
    starts, periods = [], []

    def number(table, item):
        if item not in table:
            table.append(item)
        assert len(table) <= 256
        return table.index(item)
    data, offsets = encode(tracks, places, lambda go: number(starts, go), lambda p: number(periods, p))
    rows = []
    for name, skip in starts:
        at, size, loop = where[name]
        rows.append((at + skip, (size - skip) // 2, at + loop if loop is not None else 0, (size - loop) // 2 if loop is not None else 1))
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, 'music.bin'), 'wb').write(data)
    open(os.path.join(folder, 'samples.bin'), 'wb').write(bank)
    names = ', '.join(f'{i} {b["name"]}' for i, b in enumerate(blocks))
    open(os.path.join(folder, 'forest.h'), 'w').write(f'''// made by music/forest/forest.py
enum {{ SAMPLE_BYTES = {len(bank)}, MUSIC_BYTES = {len(data)} }};
static const struct Start {{ UWORD at, length, loop, loop_length; }} music_start[] = {{ {", ".join("{ %d, %d, %d, %d }" % r for r in struct_rows(rows))} }};
static const UWORD music_period[] = {{ {", ".join(map(str, periods))} }};
static const UWORD music_block[] = {{ {", ".join(map(str, offsets))} }};   // {names}
EMBED music_bin[] = {{
#embed "{os.path.abspath(folder)}/music.bin"
}};
EMBED samples_bin[] = {{
#embed "{os.path.abspath(folder)}/samples.bin"
}};
''')
    print(f'music: {len(bank)} bytes of samples, {len(data)} bytes of score, {len(rows)} ways to start a sample, {len(periods)} periods, {places[-1][1] * TICK:.0f} s')


def struct_rows(rows):
    """Places are stored as words, not bytes, so that 128 KB fits in 16 bits."""
    return [(a // 2, n, b // 2, m) for a, n, b, m in rows]


# ------------------------------------------------------------------ playback
def read(folder):
    text = open(os.path.join(folder, 'forest.h')).read()
    grab = lambda name: [int(v) for v in re.findall(r'\d+', re.search(name + r'\[\] = \{(.*?)\};', text)[1])]
    s = grab('music_start')
    return (open(os.path.join(folder, 'music.bin'), 'rb').read(), np.frombuffer(open(os.path.join(folder, 'samples.bin'), 'rb').read(), np.int8),
            [tuple(s[i:i + 4]) for i in range(0, len(s), 4)], grab('music_period'), grab('music_block'))


def sound(folder, order, rate=44100, over=4):
    """What the sound chip would put out, one row per channel, by following music.bin alone."""
    data, bank, starts, periods, blocks = read(folder)
    fine, step = rate * over, int(rate * over * TICK)
    out = [[] for _ in range(4)]
    state = [dict(vol=0, per=400, at=0, end=2, loop=0, size=2, pos=0.0) for _ in range(4)]
    for b in order:
        p = blocks[b]
        while data[p] != 0xf0:
            head = data[p]
            p += 1
            for c in range(4):
                if head >> c & 1:
                    x, s = data[p], state[c]
                    p += 1
                    s['vol'] = x & 63
                    if x & 128:
                        a, n, l, m = starts[data[p]]
                        p += 1
                        s.update(at=a * 2, end=a * 2 + n * 2, loop=l * 2, size=m * 2, pos=0.0)
                    if x & 64:
                        s['per'] = periods[data[p]]
                        p += 1
            for c, s in enumerate(state):
                n = step * (1 + (head >> 4))
                q = s['pos'] + np.arange(n) * CLOCK / s['per'] / fine
                k = s['at'] + q.astype(int)
                k = np.where(k < s['end'], k, s['loop'] + (k - s['end']) % s['size'])
                out[c].append(bank[k] * (s['vol'] / 64 / 128))
                s['pos'] += n * CLOCK / s['per'] / fine
    out = np.array([np.concatenate(x) for x in out])
    size = out.shape[1] // over * over
    return out[:, :size].reshape(4, -1, over).mean(2)


def filtered(x, rate, cut=4900):
    """The A500's fixed output filter, which is a gentle one."""
    n = 1 << 15
    f = np.fft.rfftfreq(2 * n, 1 / rate)
    k = 1 / (1 + 1j * f / cut)
    y = np.zeros(len(x) + 2 * n)
    for i in range(0, len(x), n):
        y[i:i + 2 * n] += np.fft.irfft(np.fft.rfft(x[i:i + n], 2 * n) * k)
    return y[:len(x)]


def mix(channels, rate=44100, across=.3):
    """Left is channels 0 and 3, right is 1 and 2, with some of each let across for headphones."""
    left, right = (filtered(channels[a] + channels[b], rate) for a, b in ((0, 3), (1, 2)))
    x = np.stack([left * (1 - across) + right * across, right * (1 - across) + left * across], 1)
    x = x / np.sqrt(np.mean(x ** 2)) * .125
    return np.where(np.abs(x) < .7, x, np.sign(x) * (.7 + .28 * np.tanh((np.abs(x) - .7) / .28)))


def save(path, x, rate=44100):
    import wave
    w = wave.open(path, 'wb')
    w.setnchannels(x.shape[1])
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    w.close()


if __name__ == '__main__':
    order = [int(a) for a in sys.argv[3:]] or [0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 2]
    x, last = mix(sound(sys.argv[1], order)), sound(sys.argv[1], order[-1:]).shape[1]
    x[-last:] *= np.linspace(1, 0, last)[:, None] ** 2
    save(sys.argv[2], x)
