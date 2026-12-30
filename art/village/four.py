"""The crossing in 4 colours on each line instead of 8, which leaves out a bitplane. The copper makes up for it: it changes the colours before each line, and again along the lines of the picture.
Works out which changes are worth it, and writes crossing-4.json for crossing.py. Arguments: the price of one more pair of words on a line, and of one more length of line. A higher price is faster and has fewer colours."""
import os, sys, json, numpy as np
from itertools import combinations
HERE = os.path.dirname(os.path.abspath(__file__)); INF = 1e15
def lab(c):                                                                    # colours as the eye sees them: Oklab, times 100
    c = np.asarray(c, float)/15; c = np.where(c > .04045, ((c+.055)/1.055)**2.4, c/12.92); l = np.cbrt(c@np.array([[.4122, .5363, .0514], [.2119, .6807, .1074], [.0883, .2817, .6300]]).T); return l@np.array([[.2105, .7936, -.0041], [1.978, -2.4286, .4506], [.0259, .7828, -.8087]]).T*100
num = lambda c: int(c[0]) << 8 | int(c[1]) << 4 | int(c[2]); rgb = lambda v: (v >> 8, v >> 4 & 15, v & 15)
# Where along the picture a change can come, measured in the emulator for five bitplanes that are read from 0x30: three turns in every 32 pixels. After the sky's colour at 0 the modulo has the second turn, so the first change is at 20.
# A change in the very next turn needs only itself. For any later one the copper has to wait first, and that can also move it to the other three turns. The last one is early enough for the wait at the right edge
NODES = sorted([(b+p, 0) for b in range(0, 288, 32) for p in (0, 12, 20)]+[(b+p, 1) for b in range(0, 288, 32) for p in (4, 16, 28)]); NODES = [n for n in NODES if 20 <= n[0] <= 276]; WAIT = 32; MOST = 11
class Line:
    def __init__(s, row, extra, sky, fixed, weight, red, stray):                                   # row: its colours as numbers. extra: those of the next line. fixed: colour 0 has to be black. weight: how much each pixel matters. red, stray: how much worse it is to show that colour where it doesn't belong
        u, inv = np.unique(row, return_inverse=True); s.n = len(u); s.inv = inv.ravel(); s.u = [int(q) for q in u]+[q for q in sorted(extra) if q not in set(u.tolist())]
        while len(s.u) < 4 or s.u[-1] >= 0: s.u.append(-1-len(s.u))            # colours that are no use here: what is left over from the line before
        if fixed and 0 not in s.u: s.u.append(0)
        D = ((lab([rgb(q) for q in s.u[:s.n]])[:, None]-lab([rgb(max(q, 0)) for q in s.u])[None])**2).sum(-1); D[:, [q < 0 for q in s.u]] = 1e6; D[[[q != red] for q in s.u[:s.n]] & np.array([[q == red for q in s.u]])] *= stray
        k = range(len(s.u)); s.sets = [c for c in combinations(k, 3)]; s.states = [(a, c) for c in s.sets for a in k if a not in c and (s.u[a] == 0 if fixed else s.u[a] >= 0)]; at = {q: i for i, q in enumerate(s.states)}
        s.set_of = np.array([s.sets.index(c) for a, c in s.states]); cost = np.stack([D[:, [a, *c]].min(1) for a, c in s.states])[:, s.inv]*weight; s.P = np.c_[np.zeros(len(cost)), cost.cumsum(1)]; s.D = D
        near = []
        for a, c in s.states:                                                  # the states that one change turns into this one
            q = [at[(b, c)] for b in k if b != a and (b, c) in at]
            for i in range(3): rest = c[:i]+c[i+1:]; q += [at[(a, t)] for b in k if b != a and b not in c for t in [tuple(sorted(rest+(b,)))] if (a, t) in at]
            near.append(q)
        m = max(1, max(len(q) for q in near)); s.near = np.array([(q or [i])+[(q or [i])[0]]*(m-max(1, len(q))) for i, q in enumerate(near)])
    def along(s, start, most):                                                 # start: what each state costs before the line. For each number of pairs up to most: the cost of ending in each state, and how to get there
        W = s.P.shape[1]-1; N = len(NODES); S = len(s.states); V = np.full((most+1, N, S), INF); how = {}; base = start; end = np.full((most+1, S), INF); last = np.full((most+1, S), -1)
        end[0] = base+s.P[:, -1]
        for k in range(1, most+1):
            end[k] = end[k-1]; last[k] = last[k-1]; best = np.full(S, INF); by = np.full(S, -1); j = 0
            for i, (x, ph) in enumerate(NODES):
                if k >= 2:
                    while j < N and NODES[j][0] <= x-WAIT: q = V[k-2, j]-s.P[:, NODES[j][0]]; m = q < best; best = np.where(m, q, best); by = np.where(m, j, by); j += 1
                t = np.full(S, INF); f = np.full(S, -9)
                if k >= 2:
                    t = best+s.P[:, x]; f = by.copy()
                    if x >= 12+WAIT: q = base+s.P[:, x]; m = q < t; t = np.where(m, q, t); f = np.where(m, -1, f)
                if x == 20: q = base+s.P[:, x]; m = q < t; t = np.where(m, q, t); f = np.where(m, -2, f)
                p = next((h for h in range(i-1, -1, -1) if NODES[h][1] == ph), None)
                if p is not None: q = V[k-1, p]+s.P[:, x]-s.P[:, NODES[p][0]]; m = q < t; t = np.where(m, q, t); f = np.where(m, 1000+p, f)
                near = t[s.near]; a = near.argmin(1); src = s.near[np.arange(S), a]; V[k, i] = near[np.arange(S), a]; how[k, i] = (src, f[src]); q = V[k, i]+s.P[:, W]-s.P[:, x]; m = q < end[k]-1e-9; end[k] = np.where(m, q, end[k]); last[k] = np.where(m, k*1000+i, last[k])
        return end, last, how
    def path(s, last, how, k, state):
        out = []; q = int(last[k, state])
        while q >= 0:
            k, i = divmod(q, 1000); src, f = how[k, i]; prev, f = int(src[state]), int(f[state]); x = NODES[i][0]; out.append((x, f != -2 and f < 1000, prev, state)); state = prev; q = (k-2)*1000+f if 0 <= f < 1000 else (k-1)*1000+f-1000 if f >= 1000 else -1
        return state, out[::-1]
def solve(rows, sky, slots, along, price, piece, black, weight, red, stray):
    """rows: the colours each line should have. slots: how many changes there is room for before each line. along: which lines may have changes along them. black: from this line on colour 0 is black. weight: how much each pixel matters. red: a colour for each line, and stray: how much worse it is to show it in the wrong place."""
    n = len(rows); L = [Line(np.array(r), {int(q) for q in rows[i+1]}-{sky[i+1]} if i+1 < n else set(), sky[i], i >= black, np.array(weight[i]), red[i], stray) for i, r in enumerate(rows)]
    ys = [i for i in range(n) if along[i]]; e = np.array([L[i].along(np.zeros(len(L[i].states)), MOST)[0].min(1) for i in ys]); C = np.r_[np.zeros((1, MOST+1)), e.cumsum(0)]     # how many pairs each stretch of lines gets
    m = len(ys); T = [0.]+[INF]*m; B = [None]*(m+1)
    for b in range(1, m+1):
        for a in range(b): q = C[b]-C[a]+price*(b-a)*np.arange(MOST+1); k = int(q.argmin()); v = T[a]+q[k]+piece; (T.__setitem__(b, v), B.__setitem__(b, (a, k))) if v < T[b] else 0
    pairs = [0]*n; b = m
    while b: a, k = B[b]; pairs[ys[a]:ys[a]+b-a] = [k]*(b-a); b = a
    F = None; keep = []
    for i, l in enumerate(L):
        G = np.zeros(len(l.sets)) if F is None else None; back = None
        if F is not None:
            pv = [frozenset(prev.u[q] for q in c if prev.u[q] >= 0) for c in prev.sets]; use = list(range(len(pv))); G = np.full(len(l.sets), INF); back = np.zeros(len(l.sets), int); allin = np.zeros((len(pv), len(l.u))); [allin.__setitem__((a, l.u.index(q)), 1) for a, c in enumerate(pv) for q in c if q in l.u]
            for t, c in enumerate(l.sets): miss = sum((1-allin[:, q]) for q in c if l.u[q] >= 0); q = np.where(miss <= slots[i], F+miss*.01, INF); back[t] = q.argmin(); G[t] = q.min()
        start = G[l.set_of]; end, last, how = l.along(start, pairs[i]); f = np.full(len(l.sets), INF); who = np.zeros(len(l.sets), int); q = end[pairs[i]]
        for st in np.argsort(-q, kind='stable'): f[l.set_of[st]] = q[st]; who[l.set_of[st]] = st
        keep.append((back, last, how, who)); F = f; prev = l
    t = int(F.argmin()); print('error', round(float(F.min())), 'pairs', sum(pairs), 'stretches', [(sum(1 for q in pairs[:i])) for i in range(1, n) if pairs[i] != pairs[i-1]], sorted(set(pairs))); sol = [None]*n
    for i in range(n-1, -1, -1):
        back, last, how, who = keep[i]; l = L[i]; st = int(who[t]); begin, moves = l.path(last, how, pairs[i], st); sol[i] = (begin, moves); t = l.set_of[begin]; t = int(back[t]) if back is not None else None
    # which register has which colour
    reg = [None]*4; out = []; firsts = None
    for i, l in enumerate(L):
        begin, moves = sol[i]; a, c = l.states[begin]; want = [l.u[q] for q in c]; load = []; have = reg[1:]
        need = [q for q in want if q >= 0 and q not in have]; free = [r for r in (1, 2, 3) if reg[r] not in want or reg[r] in reg[1:r]]
        for q in need: r = free.pop(0) if None not in reg[1:] else next(r for r in (1, 2, 3) if reg[r] is None); free = [f for f in free if f != r]; reg[r] = q; load.append((r, q))
        if i == 0: firsts = load; load = []
        assert len(load) <= slots[i]; reg[0] = l.u[a]; first = reg[0]; idx = np.zeros(len(l.inv), int); x0 = 0; mv = []
        def fill(x0, x1): near = np.array([1e9 if q is None else l.D[:, l.u.index(q)] if q in l.u else np.full(len(l.D), 1e9) for q in [reg[r] for r in range(4)]] if None not in reg else [np.full(len(l.D), 1e9) if q is None or q not in l.u else l.D[:, l.u.index(q)] for q in reg]); idx[x0:x1] = near.argmin(0)[l.inv[x0:x1]]
        for x, wait, p, q in moves:
            fill(x0, x); (pa, pc), (qa, qc) = l.states[p], l.states[q]; old = {pa, *pc}-{qa, *qc}; new = {qa, *qc}-{pa, *pc}; new = l.u[new.pop()]; old = l.u[old.pop()]
            r = 0 if pa != qa else next(r for r in (1, 2, 3) if (reg[r] == old if old >= 0 else reg[r] not in [l.u[z] for z in pc if l.u[z] >= 0])); reg[r] = new; mv.append((x, bool(wait), r, max(new, 0))); x0 = x
        fill(x0, len(l.inv)); out.append(dict(sky=max(first, 0), load=load, moves=mv, pairs=pairs[i],row=''.join(map(str, idx))))
    return firsts, out
