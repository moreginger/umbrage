"""The side-view houses as a kit. Every wall is 64 high and the thatch above it comes again every 128 across and every 32 up, so a tall house (ridge at 144) and a low one (ridge at 112, like the barn) use the same tiles."""
from tall import *
LOW, TALL, WALL = 112, 144, 64
def per(w, h, sx, sy, seed): return noise(w, h, sx, sy, seed)
def thatch(pic, x0, w, ridge, hole=None, seed=11):
    """x0: a multiple of 16. The roof reaches 8 pixels past the wall on each side."""
    P = 128; up = g-1-yy; h = up-WALL; q32 = h % 32; L, R_ = xx-x0, x0+w-1-xx; right = R_ < 48
    slant = (h+4)*13/80.; left, rgt = x0-9+slant, x0+w+9-slant                 # the straw at each end lies along the slope of the roof, and stands up straighter the further in it is
    lean = np.where(right, np.clip((44-R_)/44., 0, 1.15), -np.clip((44-L)/44., 0, 1.15))*13/80.; base = np.where(right, P-1-R_, L)+48*(h//32)*(~(right | (L < 48))); u = np.round(base+lean*(h % 80 if False else h)).astype(int) % P
    jag = per(P, 8, 3, 8, seed+3)[0][u]; wavy = h+5.5*(jag-.5)+2.0*np.sin(u/P*2*math.pi*3); nth = np.floor(wavy/16).astype(int); course = 1-(wavy % 16)/16; v2 = (u+nth*37) % P          # laid in rows, 16 high. Each has its own straw, so nothing runs on from one to the next
    stalk = per(P, 32, 1, 9, seed)[q32, v2]; fine = per(P, 32, 1, 5, seed+8)[q32, v2]; tuft = per(P, 32, 3, 12, seed+1)[q32, v2]; big = per(P, 32, 26, 16, seed+2)[q32, u]; wob = np.round(1.6*per(P, 8, 26, 8, seed+4)[0][L % P])
    top = g-ridge+wob; rough = 2.2*(per(16, 32, 4, 4, seed+5)[q32, xx % 16]-.5); right_ = rgt; left_ = left; fr = (np.where(right, P-1-R_, L)) % P; fringe = g-WALL+2+3.4*(per(P, 8, 3, 8, seed+6)[0][fr]-.4)+2.4*(per(P, 8, 16, 8, seed+7)[0][fr]-.5)
    m = (yy >= top) & (yy < fringe) & (xx >= left+rough) & (xx < rgt+rough); first = yy-top < 7; burn = np.zeros(xx.shape); edge = np.full(xx.shape, 9.)
    v = .47+.34*(stalk-.5)+.20*(fine-.5)+.20*(tuft-.5)+.20*(big-.5)-.30*(course-.42); v = np.where(course > .90, .06+.45*stalk, v); v = np.where(first, .72+.40*(stalk-.5)-.05*(yy-top), v)
    v = v-.13*np.clip(1-(xx-left)/11, 0, 1)+.10*np.clip(1-(rgt-xx)/9, 0, 1)
    if hole: hx, hw, hy, hh = hole; far = np.hypot((xx-hx)/hw, (up-hy)/hh); edge = far+.55*(N(12, 9, 81)-.5)+.25*(N(4, 4, 82)-.5); burn = np.clip(1.6-edge, 0, 1); v = v-.55*burn
    dith = np.tile(BAYER, (HGT//4, WID//4))-.5; z = np.clip(v, 0, .999)*6-.5+dith*.95+(sq-.5)*.35; q = np.array([INK, DARK, DARK, WOOD, WOOD, SLATE])[np.clip(np.round(z), 0, 5).astype(int)]      # the steps between the colours are dithered, along the straw
    cool = (big < .43) & (q == WOOD) & (dith+.5 > (big-.18)*2.4); q[cool] = SLATE                                                              # the side of each bundle that only the sky lights
    warm = np.clip((big-.42)*2.2, 0, 1)*np.clip(1.25-abs(course-.36)*2.6, 0, 1)+.28*(stalk-.5)-.9*burn; gl = (warm > .62+.46*(dith+.5)) & ~first & (q != INK) & (q != DARK); q[gl & (stalk > .36)] = TAN      # and the side that the fires light
    hot = (warm > .92+.30*(dith+.5)) & (fine > .55) & ~first & (q == TAN); q[hot] = ASH; tip = (course < .20) & (course > .09) & (stalk > .64) & (big > .48) & ~first & (burn < .3) & ((u+nth) % 3 > 0); q[tip] = np.where((big > .62) & (fine > .5), ASH, TAN)[tip]      # gold on the ends of the straw, where each row hangs over the next
    q[(yy < top+1.2) & (burn < .4) & (stalk > .42)] = TAN; q[(yy < top+1.2) & (burn < .4) & (stalk > .50) & (big > .35)] = ASH; ridge2 = first & (yy >= top+1.2) & (burn < .4) & (stalk > .55) & (dith > (yy-top)/7-.05); q[ridge2] = TAN; q[(yy-top >= 7) & (yy-top < 8.2+2*jag)] = INK; q[yy > fringe-1.6] = INK
    q[(xx > rgt+rough-2) & (stalk > .35) & (burn < .4)] = TAN; q[(xx > rgt+rough-1) & (stalk > .55) & (burn < .4)] = ASH; q[(q == ASH) & (up < 88)] = TAN; pic[m] = q[m]
    if hole: near = m & (edge >= 1.1) & (edge < 1.42) & (q != INK) & (dith+.5 > (edge-1.1)*2.6+.25) & (stalk > .5); pic[near & (up > 86)] = TAN                                    # straw round the hole, lit by what burns in it
    under = (yy >= fringe) & (yy < fringe+6) & (xx >= x0) & (xx < x0+w) & (np.tile(GRIT, (HGT//64, WID//64)) > (yy-fringe)/6.5) & (pic > 0); pic[under] = INK
    if hole:
        gone = m & (edge < 1); pic[gone] = 0; ye = g-WALL; low = gone & (yy > ye-14-6*(N(14, 9, 83)-.5)); pic[low] = np.where(sq > .80, DARK, INK)[low]; pic[low & (N(8, 5, 84) > .60) & (sq > .40)] = EMBER; old = pic.copy(); r = random.Random(4)
        for k, X in enumerate(range(int(hx-hw*1.3), int(hx+hw*1.35), 13)): beam(pic, (X, g-ridge+4+r.choice((0, 0, 18, 34))), (X+r.uniform(-2, 2), ye+1), 3.6, .95, 85+k, False)
        beam(pic, (hx-hw*1.4, g-ridge+5), (hx+hw*.4, g-ridge+7), 4.4, .9, 95, False); beam(pic, (hx-hw*1.3, g-(ridge+WALL)//2), (hx+hw*1.3, g-(ridge+WALL)//2+2), 3.4, .95, 96, False); pic[~gone] = old[~gone]
        rim = m & (edge >= 1) & (edge < 1.13); pic[rim] = INK; pic[rim & (edge < 1.09) & (N(9, 7, 86) > .5) & (sq > .25)] = EMBER
BAYS = {}
WIDTH = dict(brace=48, window=48, door=64, plain=32, stack=48, bell=64)
def bay(kind):
    """One bay of the front, with the post at its left. It is always drawn in the same place, so that it always comes out the same."""
    if kind in BAYS: return BAYS[kind]
    a = blank(); w = WIDTH[kind]; X = 64; e = g-WALL; seed = dict(brace=21, window=37, door=42, plain=24, stack=21, bell=52)[kind]
    m = (yy >= e-2) & (yy < g) & (xx >= X) & (xx < X+w); plaster(a, m, X, X+w, e, seed); q = K.wall(64, 14, 20, (7, 6), (8, 17), lambda x, y: 2.0, loop=False); K.lay(a, q[:, :w], X, g-12)
    if kind == 'brace': K.timber(a, (X+7, g-13), (X+w, e+13), 5, 331)
    if kind == 'plain': K.timber(a, (X+w, g-13), (X+8, e+13), 5, 333)
    if kind == 'window': pane(a, X+16, g-44, 23, 20, 335, .7, 2); K.timber(a, (X+18, g-20), (X+14, g-12), 3, 336)
    if kind == 'door':
        m = (xx >= X+30) & (xx < X+57) & (yy >= g-54) & (yy < g); dark_inside(a, m, X+45, g+1, 20, 30); shutter(a, X+7, g-51, 21, 50, 314); K.timber(a, (X+29, g-55), (X+29, g), 6, 311); K.timber(a, (X+59, g-55), (X+59, g), 6, 312); K.timber(a, (X+22, g-56), (X+w, g-56), 7, 313)
    if kind == 'bell': b = blank(); m = (yy >= e-2) & (yy < g) & (xx >= X) & (xx < X+w); S.bell_hole(a, X+34)
    K.timber(a, (X+3, e+4), (X+3, g-8), 7, 300); K.timber(a, (X, e+9), (X+w, e+9), 7, 330, 0, 2, False) if 'cap' in K.timber.__code__.co_varnames else K.timber(a, (X, e+9), (X+w, e+9), 7, 330)
    a[g:] = 0; BAYS[kind] = a[:, X:X+w]; return BAYS[kind]
def front(pic, x0, bays, ridge, hole=None, dormers=(), stack_at=None):
    x = x0
    for k in bays: b = bay(k); r = slice(x, x+b.shape[1]); m = b[g-WALL-2:g] > 0; pic[g-WALL-2:g, r][m] = b[g-WALL-2:g][m]; x += b.shape[1]
    K.timber(pic, (x-4, g-WALL+4), (x-4, g-8), 7, 300); pic[g-WALL:g, x-1] = INK; thatch(pic, x0, x-x0, ridge, hole)
    for X in dormers: dormer(pic, X, g-WALL-36, 20, 20, 317, .8)
    if stack_at is not None: stack(pic, stack_at, 22, g-ridge-28 if ridge+28 < 178 else g-172, 320)
def great(pic): front(pic, 16, ('brace', 'door', 'stack', 'window'), TALL, (66, 38, 116, 34), (184,), 141)
def broken(pic): front(pic, 16, ('window', 'bell', 'brace'), TALL, (66+64, 38, 116, 34))
def burnt(pic): front(pic, 16, ('brace', 'window', 'door'), TALL, (66, 38, 116, 34))
def cottage(pic): front(pic, 16, ('window', 'door'), LOW)
def longer(pic): front(pic, 16, ('door', 'window', 'brace'), LOW)
def open_house(barn):
    def f(pic):
        old = S.ROOF, S.CEILING; S.ROOF, S.CEILING = LOW, WALL; S.across(pic, 8, barn); S.ROOF, S.CEILING = old; pic[:g-WALL+3] = 0; K.timber(pic, (16, g-WALL+9), (176, g-WALL+9), 7, 330); thatch(pic, 16, 160, LOW)
    return f

def grain_store(pic, x):
    """The grain store: its own hipped roof, as high as it was and with no cap on it, covered in the straw of the houses."""
    S.grain_store(pic, x); t = blank(); thatch(t, 32, 224, 156); t[t == ASH] = np.where(sq > .55, ASH, TAN)[t == ASH]
    u = xx+.5-x-48; au = np.abs(u); top = g-88+np.clip(au-30, 0, 99)*1.5+2.5*(N(22, 99, 411)-.5); fringe = g-56+3*(N(3, 99, 412)-.5); m = (yy >= top) & (yy < fringe) & (au < 48)
    out = np.clip(yy-(g-88), 0, 99)/32.*np.clip((au-14)/34, 0, 1)*15*np.sign(u); X = 80+np.round(xx-x-47-out).astype(int) % 128; q = t[np.clip(yy-40, 0, HGT-1), X]; q = np.where(q == 0, DARK, q)      # the straw leans out with the slope at each end
    d = np.tile(BAYER, (HGT//4, WID//4)); hip = u-np.clip(30+(yy-(g-88))/1.5, 0, 47); q[(hip > -1.5) & (sq > .25)] = TAN; q[(u < -28-(yy-(g-88))/1.5) & (q != INK) & (d > .3)] = DARK
    e = yy < top+1.3; q[e] = np.where(u > -26, np.where(sq > .35, TAN, WOOD), WOOD)[e]; q[e & (u > 4) & (u < 30) & (sq > .6)] = ASH; q[yy > fringe-1.6] = INK; pic[m] = q[m]
