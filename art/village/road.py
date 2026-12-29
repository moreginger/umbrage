"""The village's street as the game has it: one long picture, cut into sections of 256 pixels, with what stands in the way and the tiles that change. The pieces are in tall.py, kit.py and keep.py."""
import glob, hashlib, os, sys, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tall import *; import kit, keep
F = {k: list(v) for k, v in S.STOPS.items()}; F[S.ASH] = [(0, 'ea4'), (112, 'ea4'), (128, 'ca6'), (144, 'a98')]+[q for q in F[S.ASH] if q[0] > 200]; F[S.EMBER] = [(0, 'd41'), (122, 'd41')]+[q for q in F[S.EMBER] if q[0] > 130]      # the fires turn the light gold along the whole street. At the tower there is only the moon
GOLD_STOPS, COLD_STOPS = F, S.STOPS
SEC, LONG, UP, KEEP, WAY, END = 256, 17, 4, 3728, 3952, 4144                    # UP: all of it is 4 lines higher than the forest, so that the street's edge is on the edge of a tile. That saves 100 of them. WAY: the left of the way into the tower. END: nothing right of this is ever seen
GATE_AT = WAY-192                                                             # what the game counts from at the tower: see village.h
RISES = [(832, 64), (960, 64), (3232, 64)]
def level(x): return sum(16*min(max(x-a, 0), n)//n for a, n in RISES)
edges = [level(16*i) for i in range(LONG*16+1)]; full, high = road(edges, 400, 60)
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art.pkl')      # drawing it all takes a while, so it is kept until one of the scripts changes
def stamp(): return hashlib.md5(b''.join(open(f, 'rb').read() for f in sorted(glob.glob(os.path.join(os.path.dirname(CACHE), '*.py'))+glob.glob(os.path.join(os.path.dirname(CACHE), '*.npz'))+[W.__file__]))).hexdigest()
def cut(f): a = blank(); f(a); a[g:] = 0; return a
def make():
    out = S.pieces()
    out['small tree'] = cut(small_tree); out.update(town=cut(town_house), oak=cut(oak), great=cut(kit.great), broken=cut(kit.broken), burnt=cut(kit.burnt), low=cut(kit.cottage), longer=cut(kit.longer), barn=cut(kit.open_house(True)), home=cut(kit.open_house(False)), keep=keep.tower2(0), store=cut(lambda a: kit.grain_store(a, 0)))
    out['parts'] = {k: np.pad(v, ((0, 0), (16, 0)))[:, :keep.TW] for k, v in keep.PARTS.items()}
    def opened(barn):
        def f(b):
            old = S.front_door; S.front_door = lambda pic, x: old(pic, x, False); kit.open_house(barn)(b); S.front_door = old
        return cut(f)
    out['barn open'], out['home open'] = opened(True), opened(False)
    for k in range(4): a = out['lamp'].copy(); S.glass(a, 24, GLASS, k); out[f'lamp {k}'] = a
    b = blank(); lamp(b, 24, GLASS, 15); part = (slice(GLASS-13, GLASS+8), slice(16, 33)); b[part] = np.where(np.isin(out['lamp'][part], (INK, SLATE, TAN, EMBER, WOOD)) & (np.abs(xx[part]-24) < 8) & (yy[part] > GLASS-12), 0, b[part]); b[g:] = 0; out['lamp down'] = b
    out['beam'] = BEAM; return out
A = pickle.load(open(CACHE, 'rb')) if os.path.exists(CACHE) else {}
if A.pop('stamp', None) != stamp(): A = make(); pickle.dump({**A, 'stamp': stamp()}, open(CACHE, 'wb'))
BEAM[:] = A.pop('beam')      # where the beam of the town house is
def vaults():
    base = np.zeros((400, 128), int); base[:g+10] = COB[:g+10, :128]; rows = np.arange(g+10, 400); base[rows] = np.tile(BAND, (1, 2))[(rows-g-10) % 32]; S.STREET = base
    return {k: S.vault(k)[g+10:g+60] for k in ('casks', 'fire', 'flooded', 'roots', 'bones', 'empty')}
VA = vaults()
CELLARS = [('fire', 1088), ('empty', 1408), ('roots', 1856), ('casks', 2048), ('flooded', 2368), ('bones', 2688), ('empty', 3008)]
for k, x in CELLARS: y = 60+g+10-int(high[x]); full[y:y+50, x:x+64] = VA[k]
STREET_RUN = [('fence', -32), ('store', 64), ('hay', 192), ('oak', 224), ('fence', 480), ('small tree', 704), ('cart', 512), ('barn', 576), ('hay', 800), ('mould', 896), ('barrel', 1024),
 ('low', 1056), ('lamp', 1200), ('town', 1264), ('great', 1472), ('small tree', 1840), ('longer', 1712), ('barrel', 1920), ('home', 1952), ('lamp', 2128), ('broken', 2176), ('fence', 2368), ('lamp', 2448), ('road cart', 2512),
 ('frame', 2608), ('hay', 2752), ('low', 2800), ('burnt', 2928), ('store', 3136), ('milestone', 3296), ('oak', 3296), ('fence', 3584), ('keep', KEEP)]
solid = lambda l, r, h, b=0: (l, r, h, b, S.SOLID)
ledge = lambda l, r, h: (l, r, h, h-8, S.LEDGE)
LOW, WALL = kit.LOW, kit.WALL
ACROSS = [solid(8, 168, LOW, WALL), solid(8, 18, WALL, S.BARRED), solid(158, 168, WALL, S.UNDER)]
STAND = {'town': [ledge(BEAM[0]+4, BEAM[1]-4, g-BEAM[2])], 'keep': [ledge(a+16, min(b, 400)+16, keep.PANEL) for a, b in keep.WALK], 'low': [ledge(18, 126, LOW)], 'barrel': [ledge(8, 24, 24)], 'cart': [ledge(4, 66, 30)], 'frame': [ledge(6, 102, 59)], 'hay': [ledge(8, 40, 31)], 'barn': ACROSS, 'home': ACROSS,   # nobody can stand on the stone with the tower's lamp: a jump from there would take her out of the picture
 'road cart': [solid(4, 76, 46, S.UNDER)], 'store': [solid(10, 86, 82, S.UNDER)], 'mould': [solid(2, 28, 24), solid(28, 62, 44)]}      # what she can stand on or has to get past. She can only just reach a roof 112 high from something that stands next to it, and the highest ones not at all. Nor the one after the house across the street, where she has to come down to let her brother in
HOUSES = ('barn', 'longer', 'home', 'low')
DEEPER = np.arange(16); DEEPER[[S.ASH, S.TAN, S.WOOD, S.DARK]] = [S.WOOD, S.WOOD, S.DARK, S.INK]
def behind_roof(pic, x, a, e, later):
    """A tree behind a house lies in the shadow of its roof: the closer to the thatch, the darker. So the light edge of the roof stands out against it, without a line round it."""
    x0, x1 = x-24, x+a.shape[1]+24; roof = np.zeros((pic.shape[0], x1-x0), bool)
    for n, X in later:
        if n.split(' open')[0] not in HOUSES or X >= x1 or X+A[n].shape[1] <= x0: continue
        m = A[n][:g-56] > 0; q = np.zeros((m.shape[0], x1-x0), bool); l, r = max(X, x0), min(X+m.shape[1], x1); q[:, l-x0:r-x0] = m[:, l-X:r-X]; roof[60-e:60-e+m.shape[0]] |= q
    far = np.full(roof.shape, 99.); near = roof.copy(); far[near] = 0
    for d in range(1, 17):
        p = near.copy(); p[:-1] |= near[1:]; p[:, 1:] |= near[:, :-1]; p[:, :-1] |= near[:, 1:]
        if d % 2: p[:-1, 1:] |= near[1:, :-1]; p[:-1, :-1] |= near[1:, 1:]
        far[p & ~near] = d; near = p
    l = slice(max(0, x), x+a.shape[1]); f = far[:, l.start-x0:l.stop-x0]; tree = np.zeros(f.shape, bool); tree[60-e:60-e+a.shape[0]] = a[:, l.start-x:] > 0
    Y, X = np.mgrid[:f.shape[0], :f.shape[1]]; grit = np.array(S.DITHER)[Y % 4, X % 4]; part = pic[:, l]
    for reach, full_ in ((16, 7), (7, 1)): m = tree & (f > 0) & (1-(f-full_)/(reach-full_) > grit) & (part > 0); part[m] = DEEPER[part[m]]      # twice next to the thatch, once further off
def paint(run, base, high):
    pic = np.zeros_like(base); LEN = base.shape[1]
    for k, (n, x) in enumerate(run):
        a = A[n]; xs = np.where(A[n.split(' open')[0].split(' down')[0] if n[-1] not in '0123' else 'lamp'].any(0))[0]; e = int(high[int(np.clip(x+(xs[0]+xs[-1])//2, 0, LEN-1))])
        for X in range(max(0, x), min(LEN, x+a.shape[1])): c = a[:, X-x]; r = np.where(c > 0)[0]; pic[r+60-e, X] = c[r]
        if n == 'small tree': behind_roof(pic, x, a, e, run[k+1:])
    pic = np.where(base > 0, base, pic); pic[:, END:] = 0; return pic
def seat(base, run, edges, high):
    """Under whatever stands on it, the stone that lies a pixel lower than the others is as high as they are. Or else one could see through between them."""
    a = paint(run, np.zeros_like(base), high); even, _ = road(edges, len(base), 60, EVEN); n = base.shape[1]; on = np.array([a[60+g-4-int(high[x]):60+g-int(high[x]), x].any() for x in range(n)])
    for x in range(0, n, 64):
        q = x+np.array(LOW_STONE)
        if on[q].any():
            for X in q: y = 60+g-int(high[X]); base[y:y+9, X] = even[y:y+9, X]
seat(full, STREET_RUN, edges, high); pic = paint(STREET_RUN, full, high)
TALL = slice(60-S.PAD+UP, 60-S.PAD+UP+HGT+2*S.PAD)                               # the lines that the map has
class Section:
    lawn = [None]*16; group = 0
    def __init__(s, pic, x, lev): s.tall = pic[TALL, x:x+SEC]; s.pic = s.tall[S.PAD:-S.PAD]; s.x = x; s.edges = [lev(x+16*i)+UP for i in range(17)]; s.boxes = []; s.lamps = []
SECTIONS = []
def sections():
    if SECTIONS: return SECTIONS
    SECTIONS.extend(Section(pic, i*SEC, level) for i in range(LONG))
    for n, x in STREET_RUN:
        for l, r, h, b, kind in STAND.get(n, []):
            s = SECTIONS[(x+l)//SEC]; e = int(high[x+(l+r)//2])+UP; s.boxes.append((x+l-s.x, x+r-s.x, h+e, b if b == S.BARRED else b+e if b or kind == S.LEDGE else 0, kind))
        if n == 'lamp': s = SECTIONS[(x+24)//SEC]; assert not s.lamps; s.lamps.append(x+24-s.x)
    base, h0 = road([0]*17, 400, 60); last = [('barrel', 32), ('fence', 224)]; seat(base, last, [0]*17, h0); SECTIONS.append(Section(paint(last, base, h0), 0, lambda x: 0)); return SECTIONS      # the last one is what is behind her at the start
def cells():
    """The tiles that change: for each section, (column, row and what changes it, the tile for each pose)."""
    secs = sections(); out = [[] for _ in secs]
    def differ(pics, why):
        pics = [p[60+UP:60+UP+HGT] for p in pics]; any_ = np.zeros(pics[0].shape, bool)
        for p in pics[1:]: any_ |= p != pics[0]
        for x in sorted(set(np.where(any_.any(0))[0]//16)):
            for y in sorted(set(np.where(any_[:, x*16:x*16+16].any(1))[0]//16)):
                t = [p[y*16:y*16+16, x*16:x*16+16].astype(np.uint8).tobytes() for p in pics]; out[x//16].append((x % 16, int(y)+why*256, t+[t[-1]]*(4-len(t))))
    swap = lambda i, n: paint(STREET_RUN[:i]+[(n, STREET_RUN[i][1])]+STREET_RUN[i+1:], full, high)
    for i, (n, x) in enumerate(STREET_RUN):
        if n == 'lamp': differ([swap(i, f'lamp {k}') for k in range(4)], S.WIND); differ([pic, swap(i, 'lamp down')], S.BREAKS)
        if n in ('barn', 'home'): differ([pic, swap(i, n+' open')], S.OPENS)
    a = A['keep']; b = a.copy(); x0, x1, top = keep.GAP[0]+16, keep.GAP[1]+16, keep.GAP[2]
    for Y in range(top+1, g-3):
        for X in range(x0+5, x1-1):
            if b[Y, X] != INK: continue
            up = g-1-Y; row = up//5; v = up % 5; u = (X+row*4) % 9; d = math.hypot(X-x1-1, (Y-g+9)*1.1)
            if v == 4 or u == 8 or d > 19: continue
            lit = 1.0-d/16+.22*(v == 3 or u == 7); b[Y, X] = EMBER if lit > S.DITHER[Y % 4][X % 4] else DARK if d < 16 else INK
    # her brother behind the hay in the barn, with his torch: a red glow on the boards behind it, and along the top of the hay
    i = [n for n, _ in STREET_RUN].index('barn'); a2 = A['barn']; c = a2.copy(); hay = lambda X: max(0, 1-((X-84)/29)**2)**.55*26
    for X in range(64, 120):                                                   # the open door covers what is left of there
        top = g-hay(X)
        for Y in range(g-58, g-5):
            d = math.hypot(X+.5-84, (Y-g+24)*1.05); lit = 1.12-d/31; t = S.DITHER[Y % 4][X % 4]
            if Y < top+4 and a2[Y, X] in (INK, DARK) and lit > t: c[Y, X] = EMBER if lit-.18 > t else DARK if a2[Y, X] == INK else WOOD
            elif 0 <= Y-top < 3 and abs(X-84) < 24 and a2[Y, X] and (X+Y) % 2: c[Y, X] = EMBER
    A['barn glow'] = c; opens = [{(q[0], q[1] % 256) for q in o if q[1] >> 8 == S.OPENS} for o in out]; differ([pic, swap(i, 'barn glow')], S.LIGHTS); assert not any((q[0], q[1] % 256) in p for o, p in zip(out, opens) for q in o if q[1] >> 8 == S.LIGHTS)      # a tile can change for one reason only
    A['keep lit'] = b; k = len(STREET_RUN)-1; differ([pic, paint(STREET_RUN[:-1]+[('keep lit', KEEP)], full, high)], S.LIGHTS)
    # the lamp on the tower flickers too
    lx = 32; pics = []
    for k in range(4): q = a.copy(); S.glass(q, lx, GLASS, k); A[f'keep {k}'] = q; pics.append(q)
    if (pics[0][:g] == a[:g]).all(): differ([paint(STREET_RUN[:-1]+[(f'keep {k}', KEEP)], full, high) for k in range(4)], S.WIND)
    else: print('the lamp of the tower does not flicker: it is drawn in another way')
    return [sorted(q, key=lambda c: c[0]) for q in out]
def gate():
    """The way in, 64 by 64, without the gate and with nothing where that shows. Then where it shows, and the gate by itself, with 64 empty lines under it."""
    p = A['parts']; c = slice(WAY-KEEP, WAY-KEEP+64); r = slice(g-64, g); full_ = A['keep'][r, c]; m = p['inner'][r, c]; art = np.concatenate([p['gate'][r, c], np.full((64, 64), INK)]); bare = np.where(m, 0, full_); return bare, m, art
def glow():
    """His torch on the left wall inside the gate. See torchlight() in siege.h."""
    a = np.zeros((S.GLOW_LINES, 16), int); c = (S.WAY_L+S.WAY_R)//2
    for j in range(S.GLOW_LINES):
        h = S.GLOW_LINES-1-j; row = h//7; v = h % 7
        for i in range(16):
            X = S.GLOW_X+i; u = (X+row*5) % 12; d = math.hypot((X-192)*.8, (h-22)*.62)
            if (h > 30 and math.hypot(X+.5-c, h-29.5) > 26) or X < c-27 or v == 6 or u == 11: continue
            if 1.12-d/26+.2*(v == 5 or u == 10) > S.DITHER[j % 4][X % 4]: a[j, i] = 1
    return a
def cold():
    """The street's colours in the light of the moon only, for the same registers on the same lines as the golden ones."""
    W.STOPS = COLD_STOPS; w = W.wanted(); W.STOPS = GOLD_STOPS; lines, _ = W.front_lines(); return [''.join('%x' % int(v) for v in np.floor(w[y][r]+(.75 if y % 2 else .25)).clip(0, 15)) for y, (r, _) in enumerate(lines)]
def use():
    done = cells(); W.STOPS, W.sections, W.cells, W.LINES = GOLD_STOPS, sections, lambda: done, HGT+MOST_RISE
if __name__ == '__main__':
    use(); q = sections(); f = lambda ss: {a[y:y+16, x:x+16].astype(np.uint8).tobytes() for a in ss for y in range(0, 288, 16) for x in range(0, 256, 16)}
    print(len(f(s.tall for s in q)), 'tiles', [len(s.boxes) for s in q], [len(c) for c in W.cells()], [s.lamps for s in q])
