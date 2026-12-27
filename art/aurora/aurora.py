"""The aurora: what the game needs to draw it, and a model of how it does. See prototype/step2/src/aurora.h.
A curtain is a row of joints, 8 pixels apart. Each has a height for the lower edge and a brightness. Between two joints goes a strip, drawn here in advance: one for each pair of brightnesses and each slope of the edge.
python3 aurora.py still OUT.png PLANES seconds...   python3 aurora.py film OUT.mp4 PLANES seconds updates"""
import math, os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../forest'))
JOINTS, WORDS, ROWS, SPLIT = 43, 21, 134, 136                        # the picture is 336 x 134
LEVELS, SLOPES, GAP = 6, (-4, -2, 0, 2, 4), 5                        # brightnesses, slopes in lines for 8 pixels, and how far apart the brightnesses of two neighbours can be
TALL, UP = 80, 70                                                    # lines in a strip, and how many of them are above the edge. The top 4 are empty: see aur_column in aurora.h
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]])+.5)/16
def shape(d, q, top):
    """How bright it is d lines above the edge, for a ray of brightness q"""
    long = 9+36*q; up = .80*np.exp(-np.maximum(d, 0)/long)+.32*np.exp(-((d-4.5)/6)**2); foot = .80+.32*math.exp(-(4.5/6)**2)
    return np.where(d >= 0, up, foot*np.exp(-(np.minimum(d, 0)/2.8)**2))*np.clip((UP-4-d)/24., 0, 1)*q**.85*top
# Thin streaks, which drift along a curtain, fade in, and fade away. Each is a picture 8 pixels wide that is laid over the curtain, so it can stand at any pixel. There are two widths, and as many brightnesses as a curtain has
ACROSS = [[0, .2, .7, 1, .6, .2, 0, 0], [.1, .4, .8, 1, .95, .7, .35, .05]]; STREAKS = 3      # STREAKS: the most there can be in each curtain. How they move is in aurora.h, and not in the model here
def streaks(planes):
    top = (1 << planes)-1; y = np.arange(TALL); d = UP-y; D = np.tile(BAYER, (TALL//4, 2)); out = []
    for a in ACROSS:
        for n in range(1, LEVELS):
            q = n/(LEVELS-1); v = np.where(d >= 0, np.exp(-np.maximum(d, 0)/(18+34*q)), np.exp(-(np.minimum(d, 0)/4.5)**2))*np.clip((UP-4-d)/20., 0, 1)*(.15+.85*q)*.80*top
            out.append(np.clip(np.floor(v[:, None]*np.array(a)[None]+D*.98), 0, top).astype(int))
    return out
def strips(planes):
    """All the strips, and where each one is: [brightness on the left][on the right][slope], 255 for none"""
    top = (1 << planes)-1; at = np.full((LEVELS, LEVELS, len(SLOPES)), 255); out = []; D = np.tile(BAYER, (TALL//4, 2)); y = np.arange(TALL); x = (np.arange(8)+.5)/8
    for a in range(LEVELS):
        for b in range(LEVELS):
            if abs(a-b) > GAP or not a+b: continue
            for k, s in enumerate(SLOPES):
                at[a, b, k] = len(out); out.append(np.stack([np.clip(np.floor(shape(UP+s*i-y, (a+(b-a)*i)/(LEVELS-1), top)+D[:, j]*.98), 0, top) for j, i in enumerate(x)], 1).astype(int))
    return out, at
# ---- how the joints move. Every table is a loop of 256, and every place in one is the high byte of a word, so it all goes round by itself
def noise(cells, seed):
    r = np.random.default_rng(seed).random(cells); q = np.arange(256)*cells/256; i = q.astype(int); f = q-i; f = f*f*(3-2*f); return r[i]*(1-f)+r[(i+1) % cells]*f
sine = lambda a: np.round(a*4*np.sin(2*np.pi*np.arange(256)/256)).astype(int)     # in quarters of a line
WAVES = [[9, 6, 2.5], [6, 4, 1.5]]; WAVE = [[sine(a) for a in w] for w in WAVES]
#          the height of the edge, how it leans, then for each wave: the step from joint to joint, from one time the whole picture is drawn to the next, and where it starts
SLOWER = .6; PASS = 4.8                                           # the speeds below are for each update, as they were at first. PASS: how many updates it takes to draw it all
CURTAINS = [dict(base=70, lean=.20, waves=((1700, 112, 0), (3250, -165, 10000), (7000, 285, 30000)), cloud=((620, -16, 9000), (390, 14, 0), (780, -21, 20000))),
            dict(base=101, lean=.22, waves=((1350, -90, 20000), (2900, 142, 3000), (6100, -255, 0)), cloud=((500, 14, 42000), (330, -12, 11000), (680, 18, 50000)))]
for c in CURTAINS:
    for q in ('waves', 'cloud'): c[q] = tuple((x, round(v*SLOWER*PASS), z) for x, v, z in c[q])
CLOUDS = [np.clip(np.round(16*(-.22+1.65*noise(26, 2))), 0, 15).astype(int), np.clip(np.round(16*(-.42+1.75*noise(20, 9))), 0, 15).astype(int)]   # where there is a curtain at all
RAYS = [np.round(8*noise(110, 4)).astype(int), np.round(7*noise(120, 5)).astype(int)]                               # two rows of rays that slide past each other. The sum is up to 15
def level(cloud, ray): return min(LEVELS-1, int(round((LEVELS-1)*min(1, cloud/15*(.10+1.28*(ray/15)**1.3)*1.12))))
LEVEL = np.array([[level(c, r) for r in range(20)] for c in range(16)])
def joint(k, x, t):
    c = CURTAINS[k]; at = lambda q: ((x*q[0]+t*q[1]+q[2]) & 0xffff) >> 8
    e = c['base']*4+int(x*c['lean']*4)+sum(int(w[at(q)]) for w, q in zip(WAVE[k], c['waves']))
    return (e+4) >> 3 << 1, CLOUDS[k][at(c['cloud'][0])], RAYS[0][at(c['cloud'][1])]+RAYS[1][at(c['cloud'][2])]
def half(S, at, k, x, t):
    """The strip between joints x and x + 1, and its top line"""
    e, c, r = joint(k, x & ~1, t); f, d, s = joint(k, (x & ~1)+1, t); n = max(-4, min(4, f-e))
    if x & 1: e, c, r = e+n, d, s; f, d, s = joint(k, x+1, t); n = max(-4, min(4, f-e))   # a slope that is too steep is made up for at the next column
    g = abs(n) >> 1; a, b = LEVEL[c, r+g], LEVEL[d, s+g]
    i = at[a, b, n//2+2]; return (None if i == 255 else S[i]), e-UP
def draw(S, at, t, pic, words, count=2):
    for w in words:
        for x in (w*2, w*2+1):
            col = np.zeros((ROWS, 8), int)
            for k in range(count):
                p, y = half(S, at, k, x, t)
                if p is not None: a, z = max(0, y), min(ROWS-4, y+TALL); col[a:z] |= p[a-y:z-y]
            pic[:, x*8:x*8+8] = col
# ---- colours
def ramp(*stops): ys = [s[0] for s in stops]; return np.stack([np.interp(np.arange(248), ys, [s[1][i] for s in stops]) for i in range(3)], 1)
SKY = ramp((0, (0, 0, 2.2)), (60, (0, 1, 3.4)), (105, (0, 1.8, 4)), (135, (0, 3, 5)), (170, (1, 4, 6)))
DIM = ramp((0, (0, 1, 5)), (30, (0, 2, 6.5)), (60, (0, 3.8, 7)), (95, (0, 5.2, 6.6)), (127, (0, 5.4, 4.8)))
MID = ramp((0, (0, 3, 8)), (30, (0, 5, 9)), (60, (0, 8, 9.5)), (95, (0, 9.8, 8)), (127, (0, 10, 5)))
TOP = ramp((0, (2, 7, 11)), (30, (2, 10, 12)), (60, (3, 13.8, 12)), (95, (4, 15, 10.5)), (127, (6, 15, 6)))
mix = lambda a, b, q: a*(1-q)+b*q
def colours(planes): return [DIM, MID, TOP] if planes == 2 else [mix(SKY, DIM, .5), DIM, mix(DIM, MID, .5), MID, mix(MID, TOP, .4), mix(MID, TOP, .75), TOP]
def rgb4(c, y): return np.clip(np.floor(c+(.25 if y % 2 else .75)), 0, 15).astype(int)
def writes(planes, slots=2):
    """The colours the copper sets: before line 0, all of them. Then so many for each line, whichever are furthest from what they should be. Returns the first ones, and (colour, value) for each slot"""
    want = colours(planes); now = [c[0].copy() for c in want]; first = [rgb4(c, 0) for c in now]; since = [0]*len(want); out = []
    for y in range(ROWS):
        for s in range(slots):
            k = max(range(len(want)), key=lambda k: (int((np.abs(want[k][y]-now[k])**2).sum()*16), y*slots+s-since[k])); now[k] = want[k][y]; since[k] = y*slots+s; out.append((k, rgb4(now[k], since[k]//len(want)+k)))
    return first, out
TURNS = 16
def turned(planes):
    """The colours drift round a loop of TURNS steps: at the top between blue and violet, lower down between green and yellow, and all of them get a little brighter and darker. Each step has the values for all the slots of writes(), and the wave of it runs down the screen"""
    want = colours(planes); _, w = writes(planes); out = []; high = np.clip((88-np.arange(248))/60, 0, 1)[:, None]; hue = high*np.array([2.4, -1.3, .6])+(1-high)*np.array([1.6, .3, -2.2])
    for i in range(TURNS):
        row = []
        for n, (k, _) in enumerate(w):
            y = n//2; a = 2*math.pi*(i/TURNS+y/300); c = want[k][y]; c = c+math.cos(a)*hue[y]*(1 if k < len(want)-1 else .7)+math.sin(a)*c*.11; row.append(rgb4(np.maximum(c, 0), n//len(want)+k))
        out.append(row)
    return out
def shown(pic, planes, turn=None):
    first, w = writes(planes); w = w if turn is None else [(k, v) for (k, _), v in zip(w, turned(planes)[turn])]; pal = np.array([[0, 0, 0]]+first); out = np.zeros((ROWS, 320, 3), np.uint8)
    for y in range(ROWS):
        for k, v in w[y*2:y*2+2]: pal[k+1] = v
        pal[0] = rgb4(SKY[y], y); out[y] = pal[pic[y, :320]]*17
    return out
def stars():
    """The fixed stars, one line each, as far as line 71: below that the sprites are the beast's and the brother's. For each line what sprite 6 is given: place, high word, low word. There is no moon"""
    r = np.random.default_rng(12); out = [[0, 0, 0] for _ in range(72)]; y = 3
    while y < 70: bits = 0x8000 >> int(r.integers(0, 16)); out[y] = [int(2*r.integers(4, 146)+128) >> 1, bits, bits if r.random() < .75 else 0]; y += int(r.integers(3, 8))
    return out
# ---- what is below the aurora: mountains round a frozen lake, which shines a little in its light. Two bitplanes, and it repeats every 384 pixels
ROCK = ramp((0, (0, 1, 2)), (150, (0, 1, 2.5)), (190, (0, 2, 3.5)), (247, (0, 1.5, 3)))
SNOW = ramp((0, (1, 6, 7)), (150, (1, 6.5, 7.5)), (178, (0, 4.5, 6)), (186, (0, 5.5, 6.5)), (215, (0, 7, 7.5)), (247, (0, 5, 6)))
NEAR = ramp((0, (0, 0, 1.4)), (247, (0, 0, 1.4)))
def distance():
    from forest import noise; h, w = 248, 384; a = np.zeros((h, w), int); y, x = np.mgrid[:h, :w]; n = lambda sx, sy, s: noise(w, h, sx, sy, s); d = np.tile(BAYER, (h//4, w//4))
    big, mid, small = n(96, 248, 11)[0], n(32, 248, 12)[0], n(8, 248, 13)[0]; top = 150+26*(1-big)+14*(1-mid)+5*(1-small); top = 143+18*(top-top.min())/(top.max()-top.min()); lake = 186
    slope = np.roll(top, -3)-np.roll(top, 3); down = y-top; lit = .62-down/46+np.clip(slope[None]*.05, -.4, .4)+(n(12, 9, 14)-.5)*1.5+(n(5, 4, 15)-.5)*.9
    m = (y >= top) & (y < lake); a[m] = np.where(lit > d, 2, 1)[m]
    ice = .30+.55*n(48, 3, 16)+.5*(n(14, 2, 17)-.5)+(y-lake)/160; m = y >= lake; a[m] = np.where(ice > d, 2, 1)[m]; a[(y >= lake) & (y < lake+2)] = 3
    bank = 214+10*n(64, 248, 18)[0]+3*n(9, 248, 19)[0]; a[y >= bank] = 3; return a
def below():
    """The colours for each row of that: one of the three at a time"""
    want = [ROCK, SNOW, NEAR]; now = [c[136].copy() for c in want]; since = [0]*3; out = []
    for y in range(248):
        k = y % 3 if y < 152 else max(range(3), key=lambda k: (int((np.abs(want[k][y]-now[k])**2).sum()*8), y-since[k])); now[k] = want[k][y]; since[k] = y; out.append((k, rgb4(now[k], y//3)))
    return out
if __name__ == '__main__':
    from PIL import Image; import subprocess
    mode, out, planes = sys.argv[1], sys.argv[2], int(sys.argv[3]); S, at = strips(planes); print(len(S), 'strips', len(S)*TALL*planes, 'bytes'); pic = np.zeros((ROWS, 336), int)
    if mode == 'still':
        ims = []
        for t in map(float, sys.argv[4:]): draw(S, at, int(t*30), pic, range(WORDS)); im = Image.fromarray(shown(pic, planes)); ims.append(np.asarray(im.resize((822, 402), 0)))
        Image.fromarray(np.concatenate([np.concatenate(ims[::2]), np.concatenate(ims[1::2])], 1)).save(out)
    else:
        secs, cyc = float(sys.argv[4]), int(sys.argv[5]); draw(S, at, 0, pic, range(WORDS)); order = [i*8 % WORDS for i in range(WORDS)]; n = 0
        f = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '320x134', '-r', '30', '-i', '-', '-vf', 'scale=822:402:flags=neighbor', '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(secs*30)):
            while n < (i+1)*WORDS//cyc: draw(S, at, i, pic, [order[n % WORDS]]); n += 1
            f.stdin.write(shown(pic, planes).tobytes())
        f.stdin.close(); f.wait()
