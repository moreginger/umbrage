"""Finds how two joined pairs of sprites can show a pose of the heroine that is wider than 32 pixels, and what one pair that she can spare shows of her brother.
A joined pair is 16 pixels wide. It can move sideways part-way down if it leaves one line empty, as the chipset reads its new place there."""
import numpy as np

def best(gain, keep, k, lam):
    """The best path for k pairs. gain(y): what each choice of places is worth on line y, with one more place on each axis for 'not there'. Returns k places a line, or -1."""
    V = None; back = []; n = keep
    for y in range(gain.h):
        G = gain(y)
        if V is None: V = G; back.append(None); continue
        rec = []
        for ax in range(k):
            M = np.moveaxis(V, ax, -1); off = M[..., n]-lam; stay = M[..., :n]; j = stay.argmax(-1); top = np.take_along_axis(stay, j[..., None], -1)[..., 0]
            fro = np.where(stay >= off[..., None], np.arange(n), n); nv = np.maximum(stay, off[..., None]); fb = np.where(M[..., n] >= top, n, j); vb = np.maximum(M[..., n], top)
            V = np.moveaxis(np.concatenate([nv, vb[..., None]], -1), -1, ax); rec.append(np.moveaxis(np.concatenate([fro, fb[..., None]], -1), -1, ax))
        back.append(rec); V = V+G
    s = list(np.unravel_index(V.argmax(), V.shape)); path = [None]*gain.h
    for y in range(gain.h-1, -1, -1):
        path[y] = [int(q) if q < n else -1 for q in s]
        if y:
            for ax in range(k-1, -1, -1): s[ax] = back[y][ax][tuple(s)]
    return np.array(path)
class Gain:
    def __init__(self, worth, k): self.h, w = worth.shape; self.c = np.c_[np.zeros(self.h), worth.cumsum(1)]; self.n = w-15; self.k = k; self.w = w
    def __call__(self, y):
        c, n, X = self.c[y], self.n, np.arange(self.n); one = c[X+16]-c[X]
        if self.k == 1: return np.r_[one, 0.]
        G = np.zeros((n+1, n+1)); A, B = np.meshgrid(X, X, indexing='ij'); lo, hi = np.maximum(A, B), np.minimum(A, B)+16
        G[:n, n] = G[n, :n] = one; G[:n, :n] = one[A]+one[B]-np.where(hi > lo, c[np.maximum(hi, lo)]-c[lo], 0); return G

def runs(path):
    """The places of one pair as [first line, end, place]. Where it isn't needed it stays where it was, so that there are as few as can be."""
    out = []
    for y, x in enumerate(path):
        if x < 0: continue
        if out and out[-1][2] == x: out[-1][1] = y+1
        else: out.append([y, y+1, int(x)])
    if not out: return [[0, len(path), 0]]
    out[0][0] = 0; out[-1][1] = len(path)
    for a, b in zip(out, out[1:]): assert b[0] > a[1]; a[1] = b[0]-1        # the line before the new place is the empty one
    return out
def two(a):
    """a: a pose, -1 where it is clear, 48 wide. Returns the runs of both pairs, or None if something doesn't fit."""
    g = Gain((a >= 0)*1., 2); p = best(g, g.n, 2, .5); r = [runs(p[:, i]) for i in (0, 1)]; got = np.zeros(a.shape, bool)
    for q in r:
        for y0, y1, x in q: got[y0:y1, x:x+16] = 1
    return None if ((a >= 0) & ~got).any() else r
def one(worth, lam=4.):
    """The runs of a single pair, where worth is what each pixel gains."""
    g = Gain(worth, 1); return runs(best(g, g.n, 1, lam)[:, 0])
