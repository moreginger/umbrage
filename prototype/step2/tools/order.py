"""Which number each colour gets on the Amiga. Similar shades with similar numbers share bitplanes, so the art packs smaller. It makes no difference to the picture or to the speed.
convert.py gives the palettes and all the art these numbers. After changing the art a lot, or for a new stage, look for better ones. It takes a minute or two:
python3 order.py BUILD      (after make. Put what it prints below, then make again)"""
FRONT = [4, 3, 1, 7, 6, 5, 2]                                              # the front layer: the tiles, the beast, her brother and small things. Colour 1 in the drawings becomes the first of these, and so on
HEROINE = [3, 1, 2, 8, 9, 12, 5, 4, 6, 7, 10, 11, 13, 14, 15]              # the last three have to stay, as the beast's and brother's sprites use them too. 9 to 11 are what the fog borrows: her red, light and linen, as there is little of those below her waist

if __name__ == '__main__':
    import itertools, multiprocessing, random, re, sys, zlib
    from concurrent.futures import ProcessPoolExecutor
    import numpy as np
    B = sys.argv[1]; A = open(f'{B}/assets.h').read(); rd = lambda n: np.frombuffer(open(f'{B}/{n}.bin', 'rb').read(), np.uint8); drawn = lambda order: np.argsort([0]+order)
    frames = lambda n: [tuple(map(int, x.split(','))) for x in re.search(n+r'_frames\[\] = \{(.*?)\};', A).group(1)[1:-1].split('},{')]
    def figures(n): b = rd(n); return [drawn(FRONT)[sum(np.unpackbits(b[o:o+h*w*6].reshape(h, 3, w*2)[:, p], axis=1).astype(int) << p for p in range(3))] for o, w, h, _, _ in frames(n)]
    def heroine():
        b = rd('hero'); out = []
        for o, w, h, _, _ in frames('hero'):
            f = b[o:o+h*w*8].reshape(w*2, h, 2, 2); a = [sum(np.unpackbits(f[2*s+q, :, p], axis=1).astype(int) << 2*q+p for q in range(2) for p in range(2)) for s in range(w)]; out.append(drawn(HEROINE)[np.hstack(a)])
        return out
    def size(pics, n, order):                                                # zlib is quick, and close enough to tell which order is better
        new = np.array([0]+order); return len(zlib.compress(b''.join(np.packbits(np.stack([new[a] >> p & 1 for p in range(n)], 1).astype(np.uint8), axis=2).transpose(2, 1, 0).tobytes() for a in pics), 9))
    def heroine_job(seed):                                                   # swap two colours for as long as that helps
        pics = heroine(); m = HEROINE[:12]; some = [k for k in range(12) if k not in (4, 10, 11)]; v = [m[k] for k in some]; random.Random(seed).shuffle(v) if seed else 0; [m.__setitem__(*q) for q in zip(some, v)]; full = lambda q: q+HEROINE[12:]; best = size(pics, 4, full(m))
        while True:
            tries = []
            for i, j in itertools.combinations([k for k in range(12) if k not in (4, 10, 11)], 2): q = m[:]; q[i], q[j] = q[j], q[i]; tries.append((size(pics, 4, full(q)), q))
            if min(tries)[0] >= best: return best, full(m)
            best, m = min(tries)
    def front_job(k):                                                        # every order there is
        t = np.concatenate([rd('forest_tiles'), rd('village_tiles')]).reshape(-1, 16, 3, 2); tiles = [drawn(FRONT)[sum(np.unpackbits(t[:, :, p], axis=2).astype(int) << p for p in range(3))].reshape(-1, 16)]; pics = [figures('beast'), figures('brother'), tiles]
        return min((sum(size(x, 3, list(m)) for x in pics), list(m)) for m in itertools.islice(itertools.permutations(range(1, 8)), k, None, 16))
    with ProcessPoolExecutor(mp_context=multiprocessing.get_context('fork')) as pool: h = min(pool.map(heroine_job, range(8))); f = min(pool.map(front_job, range(16)))
    print('FRONT =', f[1]); print('HEROINE =', h[1]); print('sizes with zlib:', *f[:1], *h[:1], 'and now', size(heroine(), 4, HEROINE))
