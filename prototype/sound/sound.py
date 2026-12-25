#!/usr/bin/env python3
"""Packs 8-bit sound for the A500 without losing anything. The format, and how to use it, are in README.md.
python3 sound.py pack IN OUT            IN is raw signed 8-bit samples, an even number of them
python3 sound.py unpack IN OUT SAMPLES
As a module: pack(bytes) and unpack(bytes, samples)."""
import sys
import numpy as np

BLOCK = 64                # samples that share one guess and one code table
GUESSES, TABLES = 8, 4    # how many of each there are
LONGEST = 10              # bits in the longest code: the unpacker looks them up in tables of 1,024
HEADER = GUESSES*2+TABLES*128
SLOW = 8                  # the unpacker does guess 0 faster, so another one has to save at least this many bits in a block

def code_lengths(counts):
    """The best code lengths with none over LONGEST: the package-merge method. counts: how often each of the 256 values comes up."""
    used = [i for i in range(256) if counts[i] > 0]; L = np.zeros(256, int)
    if len(used) < 2: L[used] = 1; return L
    coins = sorted((float(counts[i]), (i,)) for i in used); row = []
    for _ in range(LONGEST): row = sorted(coins+[(p[0]+q[0], p[1]+q[1]) for p, q in zip(row[::2], row[1::2])], key=lambda c: c[0])
    for _, values in row[:2*len(used)-2]:
        for i in values: L[i] += 1
    return L

def codes(lengths):
    """The codes themselves: in order of length, then value, counting up. So only the lengths have to be stored."""
    out, at = {}, 0
    for n in range(1, LONGEST+1):
        for i in range(256):
            if lengths[i] == n: out[i] = f'{at >> (LONGEST-n):0{n}b}'; at += 1 << (LONGEST-n)
    return out

def errors(samples, guess):
    """What is left of each sample when this guess is taken away, as 0 to 255."""
    before = np.concatenate([[0, 0], samples]); return (samples-((before[1:-1]*guess[0]+32) >> 6)-((before[:-2]*guess[1]+32) >> 6)) & 255

def fit(samples, seed, rounds=40):
    """Works out the guesses and code tables from the sound: every block picks the best pair, each guess and table is fitted again to the blocks that picked it, and so on."""
    n = len(samples); blocks = -(-n//BLOCK); block = np.arange(n)//BLOCK; near = samples.astype(float); before = np.concatenate([[0, 0], near]); X = np.stack([before[1:-1], before[:-2]], 1); rng = np.random.RandomState(seed)
    G = np.array([[64, 0], [0, 0], [127, -64], [96, -32], [32, 0], [115, -58], [77, -26], [51, 6]])
    size = np.minimum(np.arange(256), 256-np.arange(256))*2; steep = np.arange(TABLES)*7/(TABLES-1); bits = size/2**steep[:, None]+1+steep[:, None]; best = (float('inf'),)
    for r in range(rounds):
        H = np.zeros((GUESSES, blocks, 256), np.float32)                                         # how often each error comes up, for each guess and block
        for g in range(GUESSES): np.add.at(H[g], (block, errors(samples, G[g])), 1)
        cost = np.stack([H[g]@bits.T+(SLOW if g else 0) for g in range(GUESSES)], 1).reshape(blocks, -1); pick = cost.argmin(1); guess, table = pick//TABLES, pick % TABLES
        counts = np.array([sum(H[g][(table == t) & (guess == g)].sum(0) for g in range(GUESSES)) for t in range(TABLES)])
        if r >= rounds-12:                                                                       # towards the end, with real codes
            L = np.array([code_lengths(c) for c in counts]); total = (counts*L).sum()+SLOW*(guess > 0).sum()
            if total < best[0]: best = (total, G.copy(), pick, L)
            bits = np.where(L > 0, L, 1000.); bits = np.minimum(bits, 14) if r % 3 == 0 else bits  # now and then, let blocks move to a table that has no code for them yet
        else: p = counts+.03; bits = np.minimum(-np.log2(p/p.sum(1, keepdims=True)), 14)
        if r >= rounds-9: continue
        for g in range(1, GUESSES):
            k = np.where((guess == g)[block])[0]
            if len(k) < 4*BLOCK:                                                                 # hardly used: start again from a block that packs badly
                if r > rounds-20: continue
                k = np.where(abs(block-cost.min(1).argsort()[-1-rng.randint(max(1, blocks//4))]) < 4)[0]
            w = G[g]/64.
            for _ in range(2): fair = 1/np.maximum(abs(near[k]-X[k]@w), 2); w = np.linalg.solve((X[k]*fair[:, None]).T@X[k]+.1*np.eye(2), (X[k]*fair[:, None]).T@near[k])   # the smallest errors, not the smallest squares
            G[g] = np.clip(np.round(w*64), -128, 127)
    return best

def pack(data, tries=6):
    if len(data) < 2 or len(data) & 1: raise ValueError('it needs an even number of samples')
    samples = np.frombuffer(data, np.int8).astype(int); _, G, pick, L = min((fit(samples, seed) for seed in range(tries)), key=lambda x: x[0])
    C = [codes(l) for l in L]; E = [errors(samples, g) for g in G]; out = [f'{int(v) & 255:08b}' for g in G for v in g]+[f'{int(v):04b}' for l in L for v in l]
    for i, p in enumerate(pick):
        g, t = divmod(int(p), TABLES); out.append(f'{t:02b}{g:03b}'); out += [C[t][v] for v in E[g][i*BLOCK:(i+1)*BLOCK].tolist()]
    s = ''.join(out); s += '0'*(-len(s) % 16); packed = int(s, 2).to_bytes(len(s)//8, 'big')
    if unpack(packed, len(data)) != data: raise AssertionError('it does not unpack to the same sound')
    return packed

def unpack(packed, n):
    """Slow and simple: this is the format, written as code."""
    signed = lambda v: (v+128 & 255)-128; G = [(signed(packed[2*g]), signed(packed[2*g+1])) for g in range(GUESSES)]
    lengths = [v for b in packed[GUESSES*2:HEADER] for v in (b >> 4, b & 15)]; T = [{c: v for v, c in codes(lengths[t*256:t*256+256]).items()} for t in range(TABLES)]
    s = bin(int.from_bytes(b'\1'+packed[HEADER:], 'big'))[3:]; at = 0; out = bytearray(); x1 = x2 = 0                      # the last sample, and the one before it
    while len(out) < n:
        table = T[int(s[at:at+2], 2)]; g = G[int(s[at+2:at+5], 2)]; at += 5
        for _ in range(min(BLOCK, n-len(out))):
            end = at+1
            while s[at:end] not in table: end += 1
            v = signed(table[s[at:end]]+((x1*g[0]+32) >> 6)+((x2*g[1]+32) >> 6)); at = end; x1, x2 = v, x1; out.append(v & 255)
    return bytes(out)

if __name__ == '__main__':
    how, src, dst, *n = sys.argv[1:] if len(sys.argv) > 3 else ('', '', '')
    if how == 'pack': b = open(src, 'rb').read(); p = pack(b); open(dst, 'wb').write(p); print(f'{len(b)} samples in {len(p)} bytes')
    elif how == 'unpack' and n: open(dst, 'wb').write(unpack(open(src, 'rb').read(), int(n[0])))
    else: sys.exit(__doc__)
