"""Turns the pieces into data for the player in the game, and plays that data back on a PC.

write() makes these files:
  forest_music.bin, village_music.bin   what to tell the sound chip on each tick
  samples.bin                           the samples that the stages share, for chip memory, with a gap for the next
  forest_voice.bin, village_voice.bin   the one sample that only that stage has
  tunes.h                               where everything is, for the C compiler

The music, for each tick on which something changes:
  one byte     low half: which channels change, one bit each. High half: how many ticks after this one have no change (0 to 14)
               0xf0 ends a block
  per channel  1 bit: start a sample. 1 bit: new period. 6 bits: volume
               then the number of the sample, if one starts, and the number of the period, if it is new

Run:  python3 player.py folder stage out.wav [block ...]   (plays the blocks given, by number, and fades out over the last)
"""
import os
import re
import struct
import sys
import numpy as np

CLOCK = 3579545                      # NTSC sound clock
TICK = .02                           # a tick is 1/50 s, from a timer of its own
FULL = 63


def encode(tracks, places, instrument, period, loud=(1, 1, 1, 1)):
    out, starts = bytearray(), []
    for at, end in places:
        starts.append(len(out))
        lines, now = [], [None] * 4
        for t in range(at, end):
            mask, body = 0, b''
            for c, k in enumerate(tracks):
                v, p, go = min(FULL, int(round(k.vol[t] * loud[c]))), int(k.per[t]), k.go[t]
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


def write(folder, pieces, samples, loud=(1, 1, 1, 1)):
    """pieces: stage: (tracks, places, blocks, the sample only this stage has). The stages share the lists of samples and periods."""
    bank, where = bytearray(4), {}                    # starts with silence, for samples that play once
    own = {piece[3]: stage for stage, piece in pieces.items()}
    voice_at = voice_bytes = 0
    os.makedirs(folder, exist_ok=True)
    save_as = lambda name, data: open(os.path.join(folder, name), 'wb').write(data)
    for name, (x, loop) in samples.items():
        x = x[:len(x) & ~1]
        if name in own:                               # these all go to the same place
            if not voice_at:
                voice_at, voice_bytes = len(bank), max(len(samples[n][0]) & ~1 for n in own)
                bank += bytes(voice_bytes)
            where[name] = (voice_at, len(x), loop)
            save_as(own[name] + '_voice.bin', x.astype(np.int8).tobytes().ljust(voice_bytes, b'\0'))
            continue
        where[name] = (len(bank), len(x), loop)
        bank += x.astype(np.int8).tobytes()
    starts, periods, offsets, sizes = [], [], [], []

    def number(table, item):
        if item not in table:
            table.append(item)
        assert len(table) <= 256
        return table.index(item)
    for stage, (tracks, places, blocks, _) in pieces.items():
        data, at = encode(tracks, places, lambda go: number(starts, go), lambda p: number(periods, p), loud)
        save_as(stage + '_music.bin', data)
        offsets.append(at)
        sizes.append(len(data))
        print(f'{stage}: {len(data)} bytes of score, {places[-1][1] * TICK:.0f} s')
    rows = []
    for name, skip in starts:
        at, size, loop = where[name]
        rows.append((at + skip, (size - skip) // 2, at + loop if loop is not None else 0, (size - loop) // 2 if loop is not None else 1))
    save_as('samples.bin', bank)
    names = [b['name'] for b in next(iter(pieces.values()))[2]]
    assert all([b['name'] for b in piece[2]] == names for piece in pieces.values()), 'the stages have to be built from the same blocks: see music.h'
    text = f'''// made by music/build.py
enum {{ SAMPLE_BYTES = {len(bank)}, MUSIC_BYTES = {max(sizes) + 3 & ~3}, DRUMS_AT = {where['B'][0]}, DRUM_BYTES = {len(bank) - where['B'][0]}, VOICE_AT = {voice_at} }};   // the drums are last. VOICE_AT: the sample that each stage has for itself. MUSIC_BYTES: the longest score
static const struct Start {{ UWORD at, length, loop, loop_length; }} music_start[] = {{ {", ".join("{ %d, %d, %d, %d }" % r for r in struct_rows(rows))} }};
static const UWORD music_period[] = {{ {", ".join(map(str, periods))} }};
static const UWORD music_block[][{len(names)}] = {{ {", ".join("{ " + ", ".join(map(str, o)) + " }" for o in offsets)} }};   // {', '.join(pieces)}: {', '.join(f'{i} {n}' for i, n in enumerate(names))}
'''
    open(os.path.join(folder, 'tunes.h'), 'w').write(text)
    print(f'music: {len(bank)} bytes of samples, {len(rows)} ways to start one, {len(periods)} periods')


def struct_rows(rows):
    """Places are stored as words, not bytes, so that 128 KB fits in 16 bits."""
    return [(a // 2, n, b // 2, m) for a, n, b, m in rows]


# ------------------------------------------------------------------ playback
def read(folder, stage='forest'):
    text = open(os.path.join(folder, 'tunes.h')).read()
    part = lambda name: open(os.path.join(folder, name + '.bin'), 'rb').read()
    grab = lambda name: [int(v) for v in re.findall(r'\d+', re.search(name + r'\[\](?:\[\d+\])? = \{(.*?)\};', text)[1])]
    s, blocks = grab('music_start'), grab('music_block')
    n = int(re.search(r'music_block\[\]\[(\d+)\]', text)[1])
    k = re.search(r'\};   // (.*?):', text[text.index('music_block'):])[1].split(', ').index(stage)
    bank, voice, at = bytearray(part('samples')), part(stage + '_voice'), int(re.search(r'VOICE_AT = (\d+)', text)[1])
    bank[at:at + len(voice)] = voice
    return part(stage + '_music'), np.frombuffer(bytes(bank), np.int8), [tuple(s[i:i + 4]) for i in range(0, len(s), 4)], grab('music_period'), blocks[k * n:(k + 1) * n]


def sound(folder, order, rate=44100, over=4, stage='forest'):
    """What the sound chip would put out, one row per channel, by following music.bin alone."""
    data, bank, starts, periods, blocks = read(folder, stage)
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
    folder, stage, out = sys.argv[1:4]
    order = [int(a) for a in sys.argv[4:]] or [0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 2]
    x, last = mix(sound(folder, order, stage=stage)), sound(folder, order[-1:], stage=stage).shape[1]
    x[-last:] *= np.linspace(1, 0, last)[:, None] ** 2
    save(out, x)
