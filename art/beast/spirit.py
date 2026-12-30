#!/usr/bin/env python3
"""Lean, upright designs for the beast, drawn with the tools in beast.py. Each has a walk and a ranged attack."""
import beast
from beast import *
from thrown import shards
BARK = [INK, INK, DARK, WOOD, WOOD, MID]; FARBARK = [INK, INK, DARK, WOOD]; CLOTH = [INK, INK, INK, DARK, DARK, MID]; SKIN = [INK, INK, DARK, DARK, MID, LIT]
def dark_face(s, o, ang, jaw, D, far=False):
    """No face: only a long shadow with two eyes."""
    k = D['head']; at = place(o, ang, k)
    for q in D['antlers']: horn(s, lambda x, y: at(x+3.5, y), q, [1.5, 1.2, .9, .3], FARHORN, 0, shadow=.1)
    s.body([([at(-3, -1.5), at(2, -.5), at(7.5, 3.6)], [5.2, 4.8, 2.4])], D['ramp'], .7, -.10, fur=.2, seed=6)
    for x, y in ((2.6, -.6), (6.0, .2)): q = at(x, y); [s.dot(q+P(*d), INK) for d in ((-1, 0), (1, 0), (0, -1), (0, 1))]; s.dot(q, OWN); s.dot(q+P(0, 1), OWN)
    for q in D['antlers']: horn(s, at, q, [1.9, 1.5, 1.1, .3], HORN, 0, .1)
def skull_face(s, o, ang, jaw, D, far=False):
    head_skull(s, o, ang, jaw, D); at = place(o, ang, D['head'])
    for q in D['antlers']: horn(s, at, q, [1.6, 1.3, .9, .3], HORN, 0, .1)
def goat_face(s, o, ang, jaw, D, far=False): head_goat(s, o, ang, jaw, D)

# ---- depth ('deep' in the settings): light and shade laid under the grain, so that nothing gets an outline
def soft(s, pts, r, amount, near, edge=.45): s.tone += amount*near*blur((s.shape([(curve(pts, 4), r)])[0] >= 0)*1., edge); s.tone[near] = np.maximum(s.tone[near], 0)
def trunk(s, hip, sh, D):
    """Ribs, a shoulder blade and a hollow waist."""
    near = s.mat == s.ramps.index(D['ramp']); u = (sh-hip)/np.hypot(*(sh-hip)); n = P(-u[1], u[0]); n = n if n[0] > 0 else -n; mid = (sh+hip)/2+P(*D['curve'])
    at = lambda q, d: hip*(1-q)**2+2*q*(1-q)*(2*mid-(hip+sh)/2)+sh*q*q+n*d                      # along the spine from 0 to 1, and out towards the belly
    soft(s, [at(.04, 3.2), at(.34, 3.0), at(.62, 4.8)], [1.6, 2.0, 1.6], -.14, near, 1.1)
    o = at(.5, 0); s.tone += np.where(near, .119*np.clip(-((beast.XX-o[0])*n[0]+(beast.YY-o[1])*n[1])/6, -1, 1)+.056, 0)          # the trunk is round: light along the back, shade towards the belly
    for i, w in enumerate((4.0, 5.2, 6.0, 6.2)):
        q = .46+i*.135; p = [at(q+.05, -w*.75), at(q, 0), at(q-.07, w*.7), at(q-.05, w)]
        soft(s, [z-u for z in p], [.5, .85, .7, .35], -.385, near); soft(s, [z+u*.55 for z in p], [.45, .8, .65, .3], .252, near)
    a, b, c = at(1.0, -4.4), at(.98, 1.2), at(.60, -3.6); soft(s, [b, (b+c)/2+n*.8, c], [.9, 1.1, .7], -.252, near, .6); soft(s, [a, (a+c)/2+n*1.3, c+u*1.2], [.8, 1.3, .6], .168, near, .6)
def swell(s, p, r, D, up, down):
    """A joint, like a knot in the wood: light above, dark below."""
    near = s.mat == s.ramps.index(D['ramp']); soft(s, [p+P(-.4, -r*.45), p+P(.5, -r*.45)], [r*.65, r*.65], up, near); soft(s, [p+P(-.6, r*.75), p+P(.6, r*.75)], [r*.5, r*.5], -down, near)
def sinew(s, hip, kn, a, D):
    """Strands from the hip that gather at the knee, with dark grooves between them, and a tendon down the back of the shin."""
    near = s.mat == s.ramps.index(D['ramp']); t = D['thin']; d = kn-hip; u = d/max(1e-6, np.hypot(*d)); n = P(u[1], -u[0]); n = -n if n[0] < 0 else n; at = lambda q, o: hip+d*q+n*o*t
    for o0, o1, o2, q0, q1 in ((1.7, 1.9, .5, .16, .88), (-1.3, -.9, -.5, .24, .94)): soft(s, [at(q0, o0), at(.55, o1), at(q1, o2)], [.35, .75, .35], -.483, near, .35)
    for o0, o1, o2, q0, q1 in ((.1, .6, .1, .20, .90), (-2.7, -2.3, -1.2, .30, .84), (3.0, 3.1, 1.3, .18, .80)): soft(s, [at(q0, o0), at(.5, o1), at(q1, o2)], [.4, .8, .4], .276, near, .35)
    e = a-kn; w = e/max(1e-6, np.hypot(*e)); m = P(w[1], -w[0]); m = m if m[0] > 0 else -m; b = lambda q, o: kn+e*q+m*o*t
    soft(s, [b(.16, -.2), b(.5, -.4), b(.86, -.2)], [.3, .6, .3], -.46, near, .3); soft(s, [b(.12, -1.6), b(.42, -1.5), b(.9, -.9)], [.4, .6, .3], .23, near, .3)

def limb(s, pts, rad, ramp, bias, seed, D, rim=True, shadow=.3, deep=.85):
    if D.get('deep') and rim: s.body([(curve(pts, 4), rad)], ramp, .7, bias-.03*deep, gain=1+.35*deep, fur=D['fur'], grain=(5+2*deep, .8+.15*deep), seed=seed, shadow=shadow+.18*deep); return      # rounder, with a soft shadow on what is behind
    s.body([(curve(pts, 4), rad)], ramp, .7, bias, fur=D['fur'], grain=(5, .8), seed=seed, rim=rim, shadow=shadow)
def arm(s, sh, hand, D, far, ang):
    ramp = D['far'] if far else D['ramp']; k = .88 if far else 1; g = 0 if far else .05+D.get('lift', 0)*.7; t = D['thin']*D.get('armk', 1)
    was = s.snap(); el, hand = ik(sh, hand, D['upper'], D['fore'], D.get('elbow', 1)); limb(s, [sh, el], [3.6*t*k, 2.5*t*k], ramp, g, 4+far, D, not far, deep=1.1); limb(s, [el, hand], [2.6*t*k, 2.0*t*k, 1.6*t*k], ramp, g, 5+far, D, not far, deep=1.1)
    if D['ragged'] and not far: s.locks([(sh+(el-sh)*q, 100, 8) for q in (.3, .75)]+[(el+(hand-el)*q, 100, 7-q*3) for q in (.1, .45)], ramp, .3, 31, base=1.7)
    s.body([([hand, hand+pol(ang, 1.6)], [1.7*t, 1.4*t])], ramp, .4, .1, shadow=.1, rim=False)                 # a small palm and long, spread fingers. Only the claws take its colour
    grip = D.get('grip'); u, v = pol(ang, 1), pol(ang+90, 1); fill = lambda q, z: (s.behind if far else s.dots).extend((q[0]+(q[1]-q[0])*t/9, z) for t in range(10))
    for i in range(3):
        if grip is not None:                                                                                   # half clenched, as if round someone's neck: the fingers come out sideways, bend at the knuckle, and the claws close in. grip: 0 open, 1 shut
            o = (-1, .15, 1)[i]; b = hand+u*(2.2+abs(o)*.6)+v*o*(4.6-grip*.8); c = b+u*3.0+v*o*(.6-grip*1.4); e = c+u*(2.6-grip*.8)-v*o*(1.2+grip*1.8)
            s.body([([hand+u, b, c], [1.0, .95, .7])], [WOOD] if far else [WOOD, MID], .2, .2, shadow=0, rim=False); fill((c, e), D['clawc']); continue
        a = ang-34+i*32; b = hand+pol(a, 2.6); c = b+pol(a+(1-i)*14, D['nails']); e = c+pol(ang+14, 2.4)
        s.body([([hand, b, c], [.75, .7, .5])], [DARK] if far else [DARK, MID], .2, .2, shadow=0, rim=False)
        n = int(max(abs(e-c)))+1; [(s.behind if far else s.dots).append((c+(e-c)*q/n, D['clawc'] if 'clawc' in D else WOOD if far else OWN)) for q in range(n+1)]
    if D.get('deep') and not far:                                                       # the shoulder flows out of the body
        q = np.clip((np.hypot(beast.XX-sh[0], beast.YY-sh[1])-1.5)/5.5, 0, 1); q += .4*(1-q); same = (was[1] == s.mat) & (s.mat == s.ramps.index(ramp)); s.tone = np.where(same, s.tone*q+was[0]*(1-q), s.tone); swell(s, el, 2.4*t, D, .176, .264)
    return hand
def leg(s, hip, foot, D, far, roll=0):
    ramp = D['far'] if far else D['ramp']; k = .88 if far else 1; g = 0 if far else .05+D.get('lift', 0)*.7; t = D['thin']
    a = foot+pol(-110.7+roll*48, 9.6); kn, a = ik(hip, a, D['thigh'], D['shin'], -1)
    limb(s, [hip, kn], [5.0*t*k, 4.0*t*k, 2.7*t*k], ramp, g, 2+far, D, not far); limb(s, [kn, a], [2.8*t*k, 1.8*t*k], ramp, g, 3+far, D, not far); limb(s, [a, foot+P(0, -2)], [1.7*t*k, 1.6*t*k], ramp, g, 3, D, False)
    if D['ragged'] and not far: s.locks([(hip+(kn-hip)*q+P(-1.5, 0), 108, 9) for q in (.1, .5, .9)], ramp, .28, 21, base=2.1)
    s.body([([foot+P(-1.4, -1.6), foot+P(3.6, -.9)], [1.9, 1.3])], [INK, WOOD if far else DARK, WOOD if far else OWN] if D['hoof'] else ramp, .4, 0, rim=False)
    if D.get('deep') and not far: sinew(s, hip, kn, a, D); swell(s, kn, 2.5*t, D, .102, .204)

def tread(ph, stride, base, duty=.60, lift=8.5):
    """Where a foot is, and how far it has rolled onto its toes. It is lifted high and comes down hard."""
    ph %= 1
    if ph < duty: q = ph/duty; return P(base+stride*(.5-q), 0), max(0, (q-.62)/.38)**1.5
    q = (ph-duty)/(1-duty); e = q*q*(3-2*q); return P(base+stride*(-.5+e), -lift*math.sin(math.pi*q**.85)), max(-.25, 1-q*1.7)
def stand(D, walk=None, pose=None):
    D = dict(D, **(pose or {})); s = Pic(D.get('size', 1.)); w = 2*math.pi*(walk or 0); on = walk is not None; hf, ff = P(*D['hf']), P(*D['ff']); bob = P(0, 0); sway = 0
    if on and not D['drift']: b = D.get('base', (-1, 2)); hf = P(b[0], 0)+gait(walk, D['stride'], 5); ff = P(b[1], 0)+gait(walk+.5, D['stride'], 5); bob = P(0, 1.3*math.cos(2*w)); sway = math.sin(w)
    if on and D['drift']: bob = P(0, 1.8*math.sin(w)); sway = .5*math.sin(w+1)
    hip = P(*D['hip'])+bob; sh = P(*D['sh'])+bob*1.1; hd = P(*D['hd'])+bob+P(0, .8*math.sin(2*w+.8) if on else 0); C = D['ramp']
    nh, fh = P(*D['nh'])+bob+P(4*sway, 0), P(*D['fh'])+bob-P(4*sway, 0); rn, rf = D.get('rolls', (0, 0)); na, fa = D['na'], D['fa']
    if on and D.get('stalk'):                                                                 # heavy: the weight drops onto each foot, the shoulders roll over it, and the head stays level, watching
        lf = D.get('lifts', (8.5, 8.5)); dt = D.get('duty', .60); hf, rn = tread(walk, D['stride'], D['base'][0], dt, lf[0]); ff, rf = tread(walk+.5, D['stride'], D['base'][1], dt, lf[1]); c = math.cos(w-.5)
        drop = P(0, 2.0*math.cos(2*w-1.1)); hip = P(*D['hip'])+drop+P(.6*math.cos(2*w), 0); sh = P(*D['sh'])+drop*.75+P(1.3*math.cos(2*w-1.7), .9*c); hd = P(*D['hd'])+drop*.3+P(1.2*math.cos(2*w-2.2), 0)
        late = math.cos(w-1.0); nh = P(*D['nh'])+drop*.7+P(-4.5*late, -1.8*abs(late)); fh = P(*D['fh'])+drop*.7+P(3.5*late, 1.5*late); na += 9*late; fa -= 9*late
    arm(s, sh+P(3, 1.5), fh, D, True, fa)
    if D['drift']:                                                                    # a torn shroud that thins out into the mist
        q = [math.sin(w-i*1.1)*i*.9 for i in range(5)]; tail = [sh+P(-1, 1), hip+P(-1+q[1], -6), hip+P(-3+q[2], 6), hip+P(-7+q[3], 18), hip+P(-12+q[4], 29)]
        s.body([(curve(tail, 5), [5.6, 5.0, 6.4, 6.6, 3.5])], C, 1.4, .0, fur=.42, grain=(13, 1.5), slant=.12, seed=2)
        s.locks([(tail[2]+(tail[3]-tail[2])*t+P(x, 0), 98+a, n) for t, x, a, n in ((.2, 4, -6, 19), (.5, -5, 22, 17), (.6, 1, 6, 21), (.9, 3, 4, 18), (.95, -4, 26, 16))], C, .30, 60+0, base=3.0)
    else:
        leg(s, hip+P(2, 0), ff, D, True, rf); mid = (sh+hip)/2+P(*D['curve'])
        s.body([(curve([hip, mid, sh], 6), D['trunk'])], C, 1.2, D.get('lift', 0), fur=D['fur'], grain=(5, .8), slant=.25, seed=1)
        if D['hollow']:                                                                # a light behind the ribs
            u = (sh-hip)/np.hypot(*(sh-hip)); o = hip+(sh-hip)*.62+P(1.5, 0); n = P(-u[1], u[0]); m = s.shape([([o-u*7, o+u*6], [3.0, 4.6, 3.8])])[0] >= 0; s.lay(m, .95, [OWN], .2)
            for i in range(5): c = o+u*(-7+i*3.3); s.lay(s.shape([(curve([c-n*5.4, c-u*1.2, c+n*5.4], 4), [.75, .75])])[0] >= 0, .1, [INK, DARK], 0)
        else:
            if D.get('deep'): trunk(s, hip, sh, D)
            else:
                for i in range(4): c = hip+(sh-hip)*(.45+i*.13); m = (s.shape([(curve([c+P(-1, -1), c+P(2.4, 1.6), c+P(4.2, .4)], 4), [.35, .6, .35])])[0] >= 0) & (s.mat > 0); s.tone[m] -= .3
        leg(s, hip+P(-1, 0), hf, D, False, rn)
        if D['ragged']: s.locks([(hip+P(-3+i*2.6, -2), 98-i*4, 13) for i in range(4)], C, .30, 71, base=2.3)
    s.body([([sh+P(-1, 0), hd-pol(D['ha'], 3)], [D['trunk'][-1]*.8, D['neck']])], C, 1, D.get('lift', 0), fur=D['fur'], seed=5)
    if D['ragged']: s.locks([(sh+P(-5+i*2.8, -2+abs(i-1)), 112-i*7, 11) for i in range(4)], C, .36, 51, base=2.5)
    old = s.mat.copy(), s.tone.copy(); n = len(s.dots); z = s.k/D.get('headsize', s.k); size(D.get('headsize', s.k)); SQUASH[0] = D.get('sq', 1.); D['face'](s, hd*z, D['ha'], D['jaw'], D); SQUASH[0] = 1.; size(s.k); s.dots[n:] = [(p/z, c) for p, c in s.dots[n:]]      # the head can have a size of its own
    head = (s.mat != old[0]) | (s.mat == s.ramps.index(HORN)) | (s.tone > old[1]); m = len(s.dots)
    hand = arm(s, sh+P(-1.5, 2), nh, D, False, na)
    if 'stick' in D:                                                                     # what it is about to throw
        shards(s, hand+pol(D['na'], 3)+P(-3, -5), D['stick'], spread=.8)
    if D.get('sap'):                                                                     # splits in the bark, with its own colour inside
        ax = lambda x, y: hip+(sh-hip)*x+P(y, 0)
        for q in (((.18, 1), (.34, 3), (.46, 1.4), (.62, 3.6)), ((.46, 1.4), (.56, -1.6), (.72, -2)), ((.70, 1.8), (.82, 3.6), (.95, 2.4)), ((-.10, -1), (.04, 1.2), (.12, -.6))):
            m = (s.shape([([ax(*z) for z in q], [.35, .75, .7, .3])])[0] >= 0) & (s.mat > 0); s.lay(m, .95, [D.get('sapc', OWN)], .25, 'sapc' not in D, 1.0)
    if D['roots']:
        r = np.random.RandomState(8)
        for i in range(7): p = sh*(1-i/6)+hip*(i/6)+P(-4, 0); s.body([([p, p+pol(-150+r.uniform(-25, 25), 3.5), p+pol(-128+r.uniform(-30, 30), r.uniform(5, 8))], [1.0, .7, .25])], FARBARK, .3, .1, shadow=0)
        if D.get('deep'): s.locks([(sh+P(-4+i*2.4, -3), 104-i*6, 5+i % 2*3) for i in range(4)]+[(hip+P(-2+i*3, -3), 95, 6) for i in range(2)], [INK, DARK, WOOD, WOOD], .40, 91, base=1.15, rim=False)      # short, so that the chest shows
        else:
            s.locks([(sh+P(-4+i*2.4, -3), 100-i*5, 8+i % 2*4) for i in range(4)]+[(hip+P(-2+i*3, -3), 95, 9) for i in range(2)], [INK, DARK, LEAF], .42, 91, base=1.15, rim=False)
    if D.get('charge'): s.lay(s.shape([([hand+pol(D['na'], 5), hand+pol(D['na'], 5.2)], [D['charge'], D['charge']])])[0] >= 0, .9, [D.get('clawc', OWN)], 0)
    if D.get('sweep'):                                                                   # three torn streaks behind the claws
        c = sh+P(-1.5, 2)
        for i in range(3):
            tip = hand+pol(na-34+i*32, 9)-c; r = np.hypot(*(hand+pol(na, 5)-c))+(i-1)*4; a1 = math.degrees(math.atan2(tip[1], tip[0])); a0 = a1-D['sweep']*(1-.22*abs(i-1))
            for q in range(90): e = q/90; p = c+pol(a0+(a1-a0)*e, r*(1-.06*(1-e))); s.dots.append((p, D['clawc'])); (e > .5) and s.dots.append((p+P(0, 1), D['clawc']))
    if D.get('ghost'):                                                                 # only its skull and horns, and the claw it has raised: what there is of it before and after it vanishes
        keep = head & (np.hypot(XX-hd[0]+2, YY-hd[1]+2) < 21); dots = s.dots[n:m]
        if D['ghost'] > 1: keep |= np.hypot(XX-hand[0], YY-hand[1]) < 9; dots += s.dots[m:]
        s.mat[~keep] = 0; s.tone[~keep] = 0; s.rim[~keep] = False; s.dots = dots; s.behind = []
    s.edge = D.get('edge', OWN); s.sunny = D['ramp']; a = s.done(D['rim'])
    if D['drift']:
        y, x = np.mgrid[0:H, 0:W]; h = OY-y; keep = np.clip((h-1)/17, 0, 1) > np.tile(BAYER, (H//4, W//4)); a[~keep] = 0
    if D['ramp'] is PALE: low = a[OY-42:]; low[(low == LEAF)] = WOOD                                # lower down, colour 7 has to be the grass
    return a

PALE = []
LEAN = dict(hip=(-3, -32), sh=(3, -52), hd=(10, -57), ha=24, jaw=8, hf=(-5, 0), ff=(6, 0), nh=(10, -27), fh=(19, -33), na=75, fa=70, thigh=15.5, shin=14, upper=15, fore=16, thin=1., trunk=(4.0, 3.4, 5.6, 5.4), curve=(-2.5, 0), neck=2.8, stride=19, fur=.2, ragged=True, hoof=True, drift=False, hollow=False, roots=False, nails=3.2, head=.82, rim=.75,
 ramp=SKIN, far=FAR, antlers=(), horns=((-1, -4), (-4, -10), (-10, -13), (-16, -19)), claw=OWN)
SPIRITS = {
 'goatman': dict(LEAN, face=goat_face),
 'root': dict(LEAN, face=skull_face, head=.86, ramp=BARK, far=FARBARK, coat=BARK, nape=[4.2, 4.6], fur=.34, ragged=False, roots=True, hoof=False, thin=.9, rim=.12, horns=((-1, -4), (-6, -9), (-13, -12), (-19, -18)), antlers=(((-7, -9), (-5, -14), (-7, -19)), ((-13, -13), (-12, -18), (-15, -23)), ((-1, -4), (2, -8), (2, -13)))),
 'shroud': dict(LEAN, face=skull_face, head=.9, ramp=CLOTH, far=FAR, drift=True, hip=(-3, -30), rim=.3, coat=CLOTH, nape=[5, 4.6], fur=.2, nails=4.2, thin=.8, nh=(13, -31), fh=(22, -39), horns=((-1, -4), (-6, -8), (-12, -9), (-17, -5))),
 'hollow': dict(LEAN, face=dark_face, head=.86, hollow=True, ragged=False, thin=.86, rim=.4, hoof=False, trunk=(3.6, 3.4, 6.8, 5.8), horns=(), antlers=(((-1, -4), (-6, -9), (-13, -12), (-19, -18)), ((-7, -9), (-5, -14), (-7, -19)), ((-13, -13), (-12, -18), (-15, -23)), ((-1, -4), (2, -8), (2, -13)))),
}
ROOT = SPIRITS['root']; WOODEN = dict(ROOT, face=skull_face, head=.9, horns=SPIRITS['shroud']['horns'], antlers=(), nape=[5, 4.6], hip=(-9, -31), sh=(3, -51), hd=(10, -57), nh=(13, -31), fh=(20, -39), stride=14, hf=(-13, 0), ff=(-1, 0), nails=4.2, curve=(-2.5, -1), rim=.3, base=(-8, -6))
GLEAM = [INK, INK, DARK, WOOD, WOOD, OWN]; PALE[:] = [INK, INK, DARK, WOOD, LEAF, OWN]                                              # with a second colour of its own for the lit bark
MIXES = {'plain': WOODEN, 'sap': dict(WOODEN, sap=True, ramp=GLEAM, coat=GLEAM, lift=.17), 'two': dict(WOODEN, sap=True, ramp=PALE, coat=PALE, lift=.17)}
# a throw: gather, reach back and up with the light growing, let go, follow through
CAST = [(5, dict(sh=(0, 3), hd=(-1, 4), hip=(-1, 3), nh=(-4, 0), fh=(-2, 4), charge=1.8)), (8, dict(sh=(-3, -1), hd=(-4, -2), ha=-16, jaw=16, nh=(-14, -40), na=-200, fh=(8, -20), charge=3.6)),
        (3, dict(sh=(3, 0), hd=(4, 0), ha=0, jaw=20, nh=(22, -29), na=-80, fh=(-8, 0))), (6, dict(sh=(4, 3), hd=(5, 4), ha=6, jaw=12, nh=(20, -4), na=35, fh=(-10, 4)))]
def cast(D, i):
    o = {}
    for k, v in CAST[i][1].items(): o[k] = v if k in ('charge', 'na') else tuple(a+b for a, b in zip(D[k], v)) if isinstance(v, tuple) else D[k]+v
    return stand(D, pose=o)
SHINE = {
 'goatman': ((-84, 'fd8'), (-66, 'fa5'), (-52, 'f83'), (-34, 'd63'), (-14, 'a65'), (0, 'dca')),
 'root': ((-84, 'cb9'), (-72, 'eec'), (-58, 'ddb'), (-46, 'bd6'), (-30, '9c4'), (0, '894')),
 'shroud': ((-84, 'bbb'), (-70, 'eef'), (-58, 'dee'), (-44, 'ace'), (-24, '79b'), (0, '568')),
 'hollow': ((-84, 'b85'), (-68, 'fd6'), (-58, 'fe8'), (-48, 'fb3'), (-38, 'f82'), (-20, 'b64'), (0, '986')),
}
SHINE['plain'] = SHINE['shroud']
SHINE['sap'] = ((-84, 'bbb'), (-70, 'eef'), (-55, 'eed'), (-51, 'fd9'), (-47, 'fb4'), (-40, 'fa2'), (-30, 'f82'), (-22, 'c63'), (-10, '975'), (0, 'a98')); SHINE['two'] = SHINE['sap']
BARKLIGHT = ((-78, 'b97'), (-56, 'b86'), (-46, 'a75'), (-41, '875'))                       # colour 7, down to the lines where it has to be grass again

GREEN = 8                                                                                  # stands for the forest's leaf green: it loses this power after stage 1
KEPT = [INK, INK, DARK, WOOD, WOOD, MID]                                                   # MID stands for tan in the five fixed colours
FINAL = dict(WOODEN, stalk=True, stride=21, base=(-6, -5), sh=(4, -49), hd=(14, -53), ha=20, trunk=(4.4, 3.9, 6.6, 6.7), armk=1.18, thin=.98, nape=[5.8, 5], neck=3.4, nh=(11, -26), fh=(14.5, -35), lift=.12, rim=.5, edge=LIT, ramp=KEPT, coat=KEPT, clawc=GREEN, nails=4.4)
FINAL['size'] = .95; FINAL['headsize'] = 1.; FINAL.update(edge=SUN, rim=1., deep=True, fur=FINAL['fur']*.66)                                                                        # so the walk fits in 48 pixels, and the strike in 64
# The walk. It is made of wood, and stiff on its near side: that leg is dragged through low, comes down and holds, and then it lurches onto the other, which it lifts high.
# So the pictures aren't evenly spaced through a step. PACE says how far each is from the one before, and the ground it covers follows it, so that the feet never slide.
PACE = (.5, .5, .95, 1.5, 1.6, 1.0, .65, .7, 1.1, 1.4, 1.3, .8); STEPS = len(PACE); FINAL.update(lifts=(5.5, 10.5), stride=30, base=(-1.5, -.5), duty=.56)
PHASE = [sum(PACE[:i+1])/sum(PACE) for i in range(STEPS)]; CYCLE = FINAL['stride']/FINAL['duty']*FINAL['size']         # how far it goes in two steps, in pixels
def walk(D, i): return stand(D, walk=PHASE[i % STEPS])
# It doesn't walk evenly, but freezes with a foot down and then lurches on. So six of those are enough: twice a leg on its way and a foot that is down. The third is also how it stands.
# Now and then it is suddenly further on, and then its head is turned to us, and only half back in the pictures of the next step. Each is a picture of the walk and how far the head is turned
LURCH = (2, 4, 5, 8, 10, 11); TURNED = ((5, 2), (8, 1), (10, 1))
def turned(D, i, k): ha, dx, dy, sq = ((0, 0, 0, 1.), (-17, -1, -1, .9), (-34, -2, -2, .8))[k]; return walk(dict(D, ha=D['ha']+ha, hd=(D['hd'][0]+dx, D['hd'][1]+dy), sq=sq), i)
# a rake with the near claw: coil, rear up and hold (the warning), step in and strike, drag down, follow through, recover. The first number is how long each lasts, in 30ths of a second
CLAW = [(4, dict(hip=(-3, 4), sh=(-5, 5), hd=(-6, 5), ha=4, nh=(-15, -3), na=40, fh=(-1, 3))),
        (10, dict(hip=(-1, 0), sh=(-5, -3), hd=(-4, -2), ha=-10, jaw=12, nh=(-23, -35), na=-190, fh=(7, -7), ff=(4, -4))),
        (2, dict(hip=(6, 3), sh=(9, 2), hd=(8, 4), ha=2, jaw=22, nh=(30, -19), na=-20, fh=(-6, 2), hf=(3, 0), ff=(15, 0), sweep=62)),
        (3, dict(hip=(8, 5), sh=(12, 6), hd=(11, 7), ha=6, jaw=20, nh=(27, 7), na=55, fh=(-14, 0), hf=(3, 0), ff=(15, 0), sweep=66)),
        (7, dict(hip=(7, 6), sh=(12, 10), hd=(12, 10), ha=4, jaw=10, nh=(2, 13), na=120, fh=(-14, 2), hf=(3, 0), ff=(15, 0))),
        (6, dict(hip=(4, 3), sh=(6, 5), hd=(6, 5), jaw=4, nh=(0, 6), na=90, fh=(-5, 2), hf=(3, 0), ff=(12, 0)))]
def claw(D, i):
    o = {}
    for k, v in CLAW[i][1].items(): o[k] = v if k in ('sweep', 'na') else tuple(a+b for a, b in zip(D[k], v)) if isinstance(v, tuple) else D[k]+v
    return stand(D, pose=o)
# struck: her blade comes round level from our side, past its chest and away from us, rising a little at the end. It folds over the blade, then its near side is driven round with it, so its back turns to us and the head goes after it, late
HURT = [(4, dict(hip=(-7, 2), sh=(-1, 6), hd=(3, 9), ha=40, jaw=26, sq=.95, nh=(17, -9), na=5, fh=(9, -5), fa=0, curve=(-4.5, 0), hf=(-3, 0), ff=(-3, 0))),
        (6, dict(hip=(-5, 1), sh=(-3, -1), hd=(-6, -7), ha=-58, jaw=30, sq=.62, nh=(15, -17), na=-35, fh=(-33, -9), fa=-170, curve=(-4.5, 1), hf=(-9, 0), ff=(1, 0))),
        (6, dict(hip=(-6, 5), sh=(-6, 8), hd=(-6, 9), ha=8, jaw=14, sq=.82, nh=(5, 4), na=70, fh=(-17, 5), fa=110, curve=(-2.5, 1), hf=(-9, 0), ff=(3, 0)))]
def act(D, poses, i):
    o = {}
    for k, v in poses[i][1].items(): o[k] = v if k in ('sweep', 'na', 'fa', 'charge', 'grip', 'sq') else tuple(a+b for a, b in zip(D[k], v)) if isinstance(v, tuple) else D[k]+v
    return stand(D, pose=o)
# Climbing. Places are measured from the corner of the ledge, with the rock ahead and below. It can start from a ledge as high as its waist (32 to 35) or its shoulders (48 to 56).
# The rest is the same for both. The first number is how long each lasts, in 30ths of a second
CLIMB = {
 'low':   (6, dict(hip=(-17, 1), sh=(-7, -15), hd=(3, -19), ha=22, nh=(5, -1), na=20, fh=(11, -1), fa=15, hf=(-21, 32), ff=(-13, 32))),
 'high':  (7, dict(hip=(-20, 25), sh=(-15, 5), hd=(-6, -1), ha=-10, nh=(4, -1), na=25, fh=(10, -1), fa=20, hf=(-23, 52), ff=(-15, 52))),
 'heave': (6, dict(hip=(-15, 11), sh=(-7, -9), hd=(3, -14), ha=6, jaw=12, nh=(5, -1), na=15, fh=(12, -1), fa=15, hf=(-5, 32), ff=(-14, 38), rolls=(-.9, .5))),
 'knee':  (5, dict(hip=(-7, -12), sh=(5, -24), hd=(16, -26), ha=26, nh=(13, -1), na=10, fh=(20, -1), fa=15, hf=(-13, 8), ff=(-15, 22), rolls=(.9, .6))),
 'push':  (4, dict(hip=(0, -17), sh=(12, -31), hd=(23, -32), ha=30, nh=(14, -2), na=40, fh=(22, -6), fa=40, hf=(2, 0), ff=(-4, 2), rolls=(0, .9))),
 'rise':  (5, dict(hip=(2, -25), sh=(13, -42), hd=(24, -45), ha=24, nh=(18, -16), na=70, fh=(24, -24), fa=60, hf=(2, 0), ff=(10, 0))),
 'drop':  (0, dict(hip=(-3, -36), sh=(4, -54), hd=(14, -58), ha=10, jaw=14, nh=(19, -41), na=-25, fh=(-9, -58), fa=-130, hf=(-9, -8), ff=(8, -5), rolls=(.5, .2))),
 'land':  (5, dict(hip=(-7, -21), sh=(5, -37), hd=(16, -39), ha=26, nh=(12, -10), na=70, fh=(19, -19), fa=60, hf=(-7, 0), ff=(4, 0))),
}
UNDER = dict(low=32, high=52, heave=40, knee=36, push=16, rise=0, drop=0, land=0)                                # how far the corner is above the ground line of the picture. The last two are measured from the ground
def climb(D, k):
    up = P(0, UNDER[k]); return stand(D, pose={n: tuple(P(*v)-up) if isinstance(v, tuple) and n != 'rolls' else v for n, v in CLIMB[k][1].items()})

# A leap, to cover ground: it coils, springs, hangs in the air with its claws out ahead, and lands (the climb's "land"). Measured from the ground under it, or, in the air, from where the ground would be
LEAP = [(7, dict(hip=(-12, -19), sh=(4, -32), hd=(16, -32), ha=10, jaw=4, nh=(-8, -12), na=140, fh=(-2, -10), fa=130, hf=(-9, 0), ff=(-1, 0))),
        (3, dict(hip=(-4, -35), sh=(12, -49), hd=(23, -53), ha=0, jaw=16, nh=(24, -29), na=10, fh=(29, -38), fa=0, hf=(-20, -2), ff=(-14, 0), rolls=(1., .9))),
        (0, dict(hip=(-7, -35), sh=(10, -48), hd=(21, -50), ha=4, jaw=22, nh=(25, -26), na=20, fh=(29, -35), fa=5, hf=(-24, -15), ff=(-16, -8), rolls=(1.2, .9)))]
def leap(D, i): return stand(D, pose=LEAP[i][1])
# The claws come down as it does, and they are the attack: near the top of the leap the arm goes up and back, and just before it lands it rakes down in front of it
AIR = [dict(hip=(-8, -38), sh=(3, -52), hd=(13, -55), ha=2, jaw=20, nh=(-19, -78), na=-150, fh=(22, -45), fa=0, hf=(-17, -13), ff=(-5, -20), rolls=(.9, .3), curve=(-3, 1)),
       dict(hip=(-7, -31), sh=(10, -43), hd=(20, -44), ha=16, jaw=24, nh=(30, -20), na=42, fh=(-3, -34), fa=140, hf=(-16, -7), ff=(-5, -3), rolls=(1.0, .4), sweep=78)]
# The dive: from the crouch before a leap it tips forward, arms swept back, and flies low with the skull first. Then the head is thrown up, and comes down as it gets its feet under it. The horns always point back.
# The high lunge has the same pictures, but goes off in the air: it rises, hangs there for a moment with its head down, and shoots across with room below it
DIVE = [dict(hip=(-12, -26), sh=(4, -37), hd=(17, -36), ha=36, jaw=2, nh=(-18, -23), na=165, fh=(-13, -28), fa=175, hf=(-18, 0), ff=(-9, 0), rolls=(.7, .3), curve=(-2, -2)),
        dict(hip=(-13, -24), sh=(5, -30), hd=(19, -26), ha=46, jaw=2, nh=(-22, -31), na=175, fh=(-18, -37), fa=185, hf=(-25, -3), ff=(-20, 0), rolls=(1.1, 1.0), curve=(-1, -2)),
        dict(hip=(-13, -20), sh=(7, -21), hd=(21, -15), ha=50, jaw=2, nh=(-19, -29), na=190, fh=(-15, -33), fa=195, hf=(-29, -13), ff=(-26, -17), rolls=(1.4, 1.3), curve=(0, -2)),
        dict(hip=(-13, -21), sh=(4, -34), hd=(16, -45), ha=-62, jaw=30, nh=(-18, -23), na=150, fh=(-14, -30), fa=165, hf=(-21, 0), ff=(-6, 0), curve=(1, 3), rolls=(.8, 0)),
        dict(hip=(-10, -27), sh=(3, -43), hd=(14, -47), ha=-8, jaw=12, nh=(-9, -20), na=120, fh=(-3, -27), fa=110, hf=(-13, 0), ff=(3, 0), curve=(-1, 0))]
# The kick, for someone who stays down in front of it: the knee comes up, then the foot goes out as it leans back
KICK = [dict(hip=(-5, -33), sh=(-1, -51), hd=(9, -55), ha=22, jaw=8, nh=(-9, -32), na=120, fh=(13, -36), fa=20, hf=(8, -16), ff=(-2, 0), rolls=(.3, 0)),
        dict(hip=(-1, -33), sh=(-10, -49), hd=(-1, -55), ha=12, jaw=20, nh=(-24, -34), na=150, fh=(8, -42), fa=-20, hf=(28, -23), ff=(-3, 0), rolls=(-.9, 0), curve=(-1, 1))]
# Throwing the shards: the arm goes back and low, unlike the claws, with the points up behind it, and then over. The whirl: both arms go back, and sweep round
HURL = [dict(hip=(-9, -30), sh=(0, -47), hd=(11, -52), ha=8, jaw=6, nh=(-23, -31), na=170, fh=(18, -45), fa=-20, hf=(-12, 0), ff=(5, 0), stick=125),
        dict(hip=(-3, -30), sh=(10, -46), hd=(20, -49), ha=8, jaw=18, nh=(34, -48), na=-15, fh=(-3, -31), fa=120, hf=(-13, 0), ff=(11, 0))]
STIR = [dict(hip=(-9, -26), sh=(1, -40), hd=(12, -43), ha=6, jaw=10, nh=(-23, -20), na=150, fh=(-16, -33), fa=170, hf=(-12, 0), ff=(7, 0)),
        dict(hip=(-5, -28), sh=(9, -43), hd=(19, -45), ha=4, jaw=22, nh=(33, -26), na=10, fh=(33, -38), fa=-10, hf=(-13, 0), ff=(10, 0))]
# The same from a crouch, with the arm level: at the height of her shins, so ducking is no help
SKIM = [dict(hip=(-11, -24), sh=(-2, -38), hd=(9, -41), ha=14, jaw=6, nh=(-20, -21), na=175, fh=(15, -30), fa=0, hf=(-15, 0), ff=(4, 0), stick=165),
        dict(hip=(-5, -23), sh=(9, -34), hd=(20, -35), ha=14, jaw=18, nh=(32, -18), na=5, fh=(-4, -24), fa=130, hf=(-16, 0), ff=(11, 0))]
def held(D, pose): return stand(D, pose=pose)
# A roar of anger at the sky: it draws itself in, rears up, and throws its head back, with its arms raised in front of it and its hands half clenched. The last two alternate for as long as it lasts, and its hands shake
ROAR = [(5, dict(hip=(0, 3), sh=(1, 5), hd=(1, 8), ha=24, jaw=-4, nh=(1, -4), na=-30, fh=(3, -4), fa=-30, grip=.8)),
        (4, dict(hip=(1, -1), sh=(-4, -3), hd=(-7, -6), ha=-50, jaw=12, nh=(8, -9), na=-45, fh=(10, -20), fa=-50, ff=(3, 0), grip=0)),
        (4, dict(hip=(3, -2), sh=(-6, -4), hd=(-16, -8), ha=-100, jaw=30, nh=(8, -19), na=-60, fh=(8, -35), fa=-65, hf=(-1, 0), ff=(6, 0), curve=(3, 0), grip=.25)),
        (4, dict(hip=(3, -1), sh=(-7, -3), hd=(-18, -7), ha=-106, jaw=36, nh=(7, -21), na=-52, fh=(7, -37), fa=-55, hf=(-1, 0), ff=(6, 0), curve=(3.5, 0), grip=.6))]
# Over someone who has fallen: it leans down to them bit by bit, and stays there
LEAN_OVER = [dict(hip=(-8, -32), sh=(4, -50), hd=(15, -52), ha=34, jaw=6, nh=(5, -25), na=85, fh=(13, -31), fa=80, hf=(-10, 0), ff=(3, 0)),
             dict(hip=(-10, -31), sh=(6, -45), hd=(18, -43), ha=42, jaw=8, nh=(11, -18), na=75, fh=(20, -25), fa=65, hf=(-11, 0), ff=(3, 0), curve=(-2, -2)),
             dict(hip=(-12, -30), sh=(8, -38), hd=(20, -33), ha=48, jaw=12, nh=(11, -9), na=80, fh=(27, -13), fa=60, hf=(-12, 0), ff=(2, 0), curve=(-2, -4)),
             dict(hip=(-13, -29), sh=(9, -32), hd=(21, -24), ha=50, jaw=26, nh=(10, -7), na=60, fh=(28, -9), fa=50, hf=(-13, 0), ff=(1, 0), curve=(-1, -5))]
def ghosts(D): return [stand(dict(D, ghost=1), walk=PHASE[5]), claw(dict(D, ghost=2), 1)]
# Its skull by itself, at the height of its head. First the jaw drops wide open and the head tips back, and it stays like that: the warning. Then it races along and snaps, with streaks behind it.
# Thorns shoot up from the ground under it, and sink back behind it. They stay where they are as it moves on by RACES in each picture, so there are as many of them to a round of the pictures as fit exactly
RACES, THORNS = 13, 10                                                        # RACES is SKULL_STEP in beast.h
def bare_skull(D, jaw, ha):
    D = dict(D, bare=1); s = Pic(D['size']); s.edge = D.get('edge', OWN); s.sunny = D['ramp']; head_skull(s, P(*D['hd']), ha, jaw, D); return s.done(D['rim'])
def streaks(a, k):
    rnd = lambda i: (math.sin(k*127.1+i*311.7)*43758.5453) % 1
    for i, (h, x) in enumerate(((56, 0), (51, -1), (46, 1), (41, 7))):
        x -= int(5*rnd(i))
        for d in range(min(x+32, 17+int(16*rnd(i+7)))):
            if d > 16 and (d+k) % 3 == 0: continue
            if not a[OY-h, OX+x-d]: a[OY-h, OX+x-d] = OWN if d < 11 else LIT
def thorns(k):
    a = np.zeros((H, W), int); gap = 4*RACES/THORNS; rnd = lambda i, z=0: (math.sin(i % THORNS*127.1+z*311.7)*43758.5453) % 1; x0 = OX+13; out = []
    for i in range(-20, 40):
        d = k*RACES-i*gap-rnd(i)*3                                             # how far behind the jaw it is
        if -9 < d < 45: e = (40*math.sin(math.pi/2*(d+9)/15)**1.6 if d < 6 else 40*math.exp(-(d-6)/19))*(.55+.6*rnd(i, 1)); out.append((rnd(i, 3), d, e, .42+.35*rnd(i, 2), 1.6+2.2*min(1, e/26)))
    for _, d, e, lean, w in sorted(out):
        for h in range(int(e) if e >= 3 else 0):
            u = h/e; r = w*(1-u)**.8; c = x0-d+lean*h*(.35+.65*u)
            for x in range(math.floor(c-r), math.ceil(c+r)+1):
                q = (x-c)/max(r, .6)
                if abs(q) <= 1.15 and OX-32 <= x < OX+32: a[OY-1-h, x] = INK if q < -.75 else WOOD if q < -.05 else OWN if d < 24 and (q >= .8 or u > .6) else MID
    return a
def skulls(D):
    """The jaw on its way down, wide open, and then the ones with the thorns."""
    out = [bare_skull(D, 44, -16), bare_skull(D, 74, -32)]
    for k, (jaw, ha) in enumerate(((74, -32), (48, -26), (18, -14), (48, -26))): q = bare_skull(D, jaw, ha); q = np.where(q > 0, q, thorns(k)); streaks(q, k); out.append(q)
    return out
# The second blow of a pair comes down from above, so ducking doesn't help: both arms up over its head, then down onto the ground in front
OVER = [dict(hip=(-5, -30), sh=(2, -51), hd=(9, -54), ha=-14, jaw=14, nh=(-3, -69), na=-125, fh=(15, -68), fa=-70, hf=(-10, 0), ff=(8, 0)),
        dict(hip=(-1, -26), sh=(13, -39), hd=(22, -38), ha=24, jaw=24, nh=(29, -9), na=60, fh=(24, -11), fa=65, hf=(-10, 0), ff=(11, 0), sweep=70)]
if __name__ == '__main__':
    import sys; from PIL import Image
    PAL = {0: (90, 90, 110), 1: (17, 0, 17), 2: (68, 68, 119), 3: (187, 136, 85), 4: (136, 153, 187), 5: (51, 34, 85), 6: (102, 68, 34), 7: (187, 34, 34), 8: (187, 34, 34)}
    pics = [walk(FINAL, 0)]+[held(FINAL, q) for q in DIVE+AIR+KICK+SKIM+LEAN_OVER+OVER]+ghosts(FINAL)+skulls(FINAL); a = np.concatenate(pics, 1); im = np.zeros(a.shape+(3,), np.uint8); print(a.shape, np.unique(a), OWN, SUN)
    for v in np.unique(a): im[a == v] = PAL.get(int(v), (255, 238, 204))
    Image.fromarray(im).resize((a.shape[1]*3, a.shape[0]*3), 0).save(sys.argv[1])
    for q in pics: ys, xs = np.where(q > 0); print(xs.max()-xs.min()+1, ys.max()-ys.min()+1, OY-ys.min(), OY-ys.max())
