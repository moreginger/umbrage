"""The heroine's poses, as the game uses them: final() lists every frame, and picture() draws one.
 Most are given in depth: where her hips are, how far hips, chest and head are turned to us and leant forwards, and the angles of her arms and legs. The rest take an older pose from heroine_drawing.py and put the same body into it."""
import heroine_drawing as H, math
ALL = []; HAIR = []
for name, loop, ps in H.ANIMS:
    ALL += [(name, loop, ps, i) for i in range(len(ps))]
S = {}
# each: where her hips are; how far hips, chest and head are turned to us and leant forwards; legs, nearer first: an ankle, or thigh and shin; arms, nearer first: upper arm, forearm
MORE = {}
def stand(i, face='one'):
    """Standing loosely: the weight rolls, the chest lifts, and the arms follow a little late."""
    v = 2*math.pi*i/12; a, b, c = math.sin(v), math.sin(v-.9), .5-.5*math.cos(v)
    return dict(at=(-.4-.7*a, 21.6-.7*c), pelvis=(48, 0), chest=(56, -3+1.2*b), head=(30, -2), legs=((-7.0, 1.6), (6.0, 1.6)), arms=(((-24-3*b, 12), (6+5*b, 16)), ((24+3*b, -8), (42+4*b, 4))), hands=('loose', 'loose'), face=face)
for i in range(12): S[i] = stand(i); MORE[i] = dict(length=.5, hem=1.8+.5*math.sin(2*math.pi*i/12-1.4), flare=1.3)
S[117] = dict(at=(0, 25), pelvis=(38, -30), chest=(52, -42), head=(32, -10), legs=(((34, 12), (-22, 4)), ((66, -4), (36, 0))), arms=(((52, 34), (84, 20)), ((112, -12), (150, 4))))
MORE[117] = dict(hem=1, hide=True, whip=(200, 180, 212), tight=.7); S[117].update(hands=('small', 'small'), sleeve=(.06, .3))
for i in range(H.RUNS):
    t = 8*i/H.RUNS; a, b, n, m = H.through(H.RUN, t), H.through(H.RUN, t+4), H.through(H.ARM, t), H.through(H.ARM, t+4); lean, lift = H.through(((34, 1), (36, 0), (32, 2), (31, 5)), t % 4); w = math.sin(math.radians(n[0]))
    S[12+i] = dict(pelvis=(8-6*w, lean*.55), chest=(22-16*w, lean), head=(10, lean*.3), lift=max(0, lift), legs=(((a[0], 4), (a[0]-max(2, a[1]), 0)), ((b[0], -2), (b[0]-max(2, b[1]), 0))), arms=(((n[0], 12), (n[0]+n[1], 10)), ((m[0]*.95, -10), (m[0]*.95+m[1], -4))))
# While a foot is on the ground it stays where it is: the game moves her 4 pixels for each of these pictures, so the ankle goes back by 4 in each. The knee is worked out from there.
STEP, LANDS, HIPS = 4, 10.4, (18.9, 20.0, 20.4, 21.8)                           # how far she moves in a picture; how far ahead of her middle the foot comes down; how high her hips are over it
PUSH = {4: ((-4.4, 3.0), 36), 5: ((-10.4, 6.2), 46)}                            # the heel comes up while the toes stay on their place, then the foot leaves: its ankle, and how far the toes point down
for i in range(H.RUNS):
    for n, k in (i, 0), ((i+H.RUNS//2) % H.RUNS, 1):                          # n: how far this leg is through its stride. The nearer leg is half a stride ahead
        if n > 5: continue
        q = S[12+i]; hips = HIPS[n] if n < 4 else (22.6, 23.1)[n-4]; to = (LANDS-STEP*n, 1.7) if n < 4 else PUSH[n][0]
        q['at'] = (0, hips); q['legs'] = tuple(to if m == k else l for m, l in enumerate(q['legs'])); toes = [None, None]; toes[k] = (-6, 0, 0, 4)[n] if n < 4 else PUSH[n][1]; MORE[12+i] = dict(toes=tuple(toes))
CROUCH_AT = (5.4, 34, 8, 9.5); CROUCH_ARMS = lambda a, b: (((134+2*b, 10), (242+2*b, 8)), ((118+2*b, -8), (226+2*b, 0)))     # both forearms over her head
for i in range(4):                                                            # down on one knee, sheltering her head under both forearms
    a, b = math.sin(i*math.pi/2), math.sin(i*math.pi/2-.8)
    S[42+i] = dict(at=(-2.6, CROUCH_AT[0]+.3*a), pelvis=(44, 12), chest=(46, CROUCH_AT[1]-2*a), head=(34, CROUCH_AT[2]-2*b), legs=(((72, 26), (-84, 0)), (CROUCH_AT[3], 1.6)), arms=CROUCH_ARMS(a, b), hands=('small', 'fist'), face='one'); MORE[42+i] = dict(whip=(190, 150+4*b, 124+6*b), hem=1, flare=1.4, length=.35, arms=None, feet=None, toes=(-60, 0), fold=.02*i, over_far=True)
LEGS = (((126, 8), (28, 0)), ((112, -8), (50, 0)))                            # on the ground: one knee up
LAID = ([(-.6, -2.3), (4, -2.5), (8, -3.9), (11.4, -5.6), (13.8, -5.0), (15.6, -1.6), (18.2, 1.6), (17.0, 3.4), (12, 3.0), (6, 3.6), (0, 2.6)], [], [(48, 9, -.2), (66, 7, .12), (84, 7, -.12), (108, 9, .2)])      # her skirt over them
for i in range(3):                                                            # three pictures, there and back: she arches her back and twists as she drags the air in, then sinks
    u = i/2; S[120+i] = dict(at=(6, 2.6), pelvis=(56-6*u, -80), chest=(64-26*u, -84+19*u), head=(40, -80+10*u), legs=(((126+5*u, 8), (28-4*u, 0)), ((112+7*u, -8), (50-8*u, 0))), arms=(((70+4*u, 34), (112+6*u, 6)), ((56, 20), (72, 20))), hands=('loose', 'loose'), face='flat'); MORE[120+i] = dict(whip=(196, 100, 64), cloth=LAID, toes=(0, -10))
# up on one elbow, turned to us, before she rolls over onto her knees
S['122'] = dict(at=(6, 2.8), pelvis=(58, -62), chest=(66, -48), head=(48, -4), legs=LEGS, arms=(((-10, 6), (80, 26)), ((40, 20), (64, 30))), hands=('loose', 'loose'), face='one', clear=True); MORE['122'] = dict(whip=(200, 128, 96), cloth=LAID, toes=(0, -10))
S[118] = dict(at=(1, 15.5), pelvis=(38, -36), chest=(52, -47), head=(32, -14), legs=(((50, 10), (24, 0)), ((74, -4), (34, 0))), arms=S[117]['arms'], hands=('small', 'small'), sleeve=(.06, .3)); MORE[118] = dict(hem=.5, hide=True)
S[71] = dict(at=(-1.6, 16.6), pelvis=(26, 22), chest=(34, 16), head=(24, 4), legs=((2.4, 1.7), (-5, 1.7)), arms=(((-26, 14), (8, 12)), ((22, -8), (62, 0))), hands=('loose', 'loose'), face='side'); MORE[71] = dict(whip=(168, 128, 108))
HANDS = {n: ('open', 'open') for n in ('skid', 'turn', 'leap', 'apex', 'land', 'hit', 'air hit', 'fall')}; HANDS.update({n: ('loose', 'loose') for n in ('crouch', 'lower', 'crawl', 'rise', 'slide', 'lift')}); HANDS.update({n: ('fist', 'open') for n in ('sickle level', 'air sickle', 'parry')})
def frame(k, how=None):
    name, loop, ps, i = ALL[k]; qs = [dict(p) for p in ps]
    qs[i].update(solid=how or S.get(k) or dict(same=True, hands=HANDS.get(name, ('fist', 'fist'))), **MORE.get(k, {}))
    return H.draw(qs[i], H.hair_for(qs, loop)[i])[0]

FALLS = 4; IDLES = 8                                                          # how many frames the fall and standing have
def falling(n=FALLS):
    """The fall as a loop: the skirt flaps in the wind and the hair ripples, while her legs tread and her arms balance, mostly up and down."""
    qs = []; base = dict(ALL[37][2][0]); T = 2*math.pi
    for i in range(n):
        v = T*i/n; a, b, c = math.sin(v), math.sin(v-1.0), math.sin(v-2.1)
        solid = dict(at=(.1*a, 28+.4*b), pelvis=(38+b, 1-a), chest=(48-2*b, 1+1.5*a), head=(24, 3-1.5*c),
            legs=(((32+6*a, 14), (-86+10*b, -10)), ((3-3*a, -4), (-13-6*b, 0))), arms=(((-57+7*b, 38), (-62+11*c, 22)), ((30-5*b, -40), (74-11*c, -20))), hands=('open', 'open'), fingers=(-72+13*c, 104-13*c))
        qs.append({**base, 'solid': solid, 'flying': (v, .5*a), 'toes': (78, 62+8*b), 'wind': (-7.4, -6.6-1.2*b), 'stream': .85, 'whip': None})
    hair = H.hair_for(qs, 1); return [(q, h) for q, h in zip(qs, hair)]
def fall_frame(i, n=FALLS): return H.draw(*falling(n)[i])[0]

OPEN = dict(same=True, hands=('open', 'open')); SMALL = dict(same=True, hands=('small', 'open'))
def leant(s, h): return H.pose(feet=(-12, 0.5), hip=16.8+.8*s, hx=-2.8-.5*h, lean=18-5*s, grip=((2.6, 25.6+1.1*s), (12, 27)), corner=(6, 30), back=True, whip=(60, 24-8*h, 40-14*h), hem=.4+.5*h, flare=1.1, fold=.3+.05*h, look='level' if s > -.5 else 'down', nod=.5, spin=.7, turn=.7, toes=(0, None))
def turned(**k): return H.pose(**{**k, 'turn': k['spin']})
EXTRA = {  # new pictures, and older ones with a new pose: the pose, and how her body is drawn
 '114b': (turned(feet=(-13, 8), hip=14.3, hx=-4, lean=-9, nod=1.0, arms=((-30, 26), (92, 40)), whip=(178, 150, 112), hem=0, flare=2.2, fold=.48, toes=(0, None), look='level', spin=.65, wave=.6), SMALL),
 '115': (turned(feet=(-12.5, 7), hip=13.8, hx=-3, lean=16, nod=.7, arms=((-22, 44), (58, 34)), whip=(186, 138, 98), hem=1, flare=1.8, fold=.55, toes=(0, None), look='level', spin=.45, wave=.75), SMALL),
 '36b': (turned(thigh=(0, 0), look='level', hem=2, flare=2.6, wind=(-5, -4), stream=.7, length=.2, fold=.2, toes=(60, 40), spin=.85, wave=.4), dict(at=(0, 25.5), pelvis=(40, 0), chest=(50, 0), head=(26, 2), legs=(((24, 10), (-84, -6)), ((40, -4), (-26, 0))), arms=(((-76, 34), (-78, 20)), ((66, -26), (88, -14))), hands=('open', 'open'), fingers=(-80, 100))),
 '40b': (turned(thigh=(21, 68), flex=(98, 102), lean=13, arms=((-72, 30), (44, 26)), wind=(-3.0, -2.6), flare=3, hem=2, hx=-1, look='down', length=.2, spin=.7, wave=.3), OPEN),
 '108b': (turned(weapon='sickle', aim=-30, near=(12.5, .5), arms=(None, (-24, 44)), lean=7, feet=(-12, 10), hip=17.2, wind=(-3, 0), hem=1, side=1, flare=1.2, spin=.75, wave=.75), dict(same=True, hands=('fist', 'open')))}
for i in range(3): EXTRA[f'{109+i}'] = (leant(math.sin(2*math.pi*i/3+.5), math.sin(2*math.pi*i/3-.6)), dict(same=True, hands=('fist', 'fist')))
AFTER = {36: '36b', 40: '40b', 108: '108b', 114: '114b'}
def slash(t, far, at, pelvis, chest, head, feet, face, whip, before=None, **more):
    """One picture of the sickle attack. t: where the arm points, 180 behind her, 90 at us, 0 ahead, below 0 beyond her."""
    tilt = more.pop('tilt', 0); g = H.swing(t, tilt, 12.9)-H.swing(t, tilt, 0)*.6; u = H.swing(t, tilt, 1)-H.swing(t, tilt, 0); a = math.degrees(math.atan2(g[0], g[1])); o = math.degrees(math.acos(min(1, math.hypot(*g)/12.8))); q = more.pop('bent', 5); mine = more.pop('arm', None)
    return H.pose(**{'weapon': 'sickle', 'aim': more.pop('aim', math.degrees(math.atan2(u[1], u[0]))), 'short': max(.45, math.hypot(*u)), 'side': 1 if t > 90 else -1, 'turn': math.sin(math.radians(chest[0]))*.95, 'whip': whip, 'swing': None if before is None else (before, t, tilt), 'toes': (0, None), 'length': .42, 'bright': True, **more,
        'solid': dict(at=at, pelvis=pelvis, chest=chest, head=head, legs=((feet[0], 1.6), (feet[1], 1.6)), arms=(mine or ((a-q, o), (a+q, o)), far), hands=('fist', 'open'), face=face, clear=face in ('away', 'lost') and not more.get('around'))})
SLASH = [  # wound up; she steps in; the blade comes round in front of her; it lands, and her back and head are already turning away; her hair whips past her; she bends her arm and starts to look back; the sickle goes behind her hip; and she is side on, with her hair still following
 slash(186, ((90, 4), (72, 16)), (-3.4, 17.2), (52, -4), (66, -14), (30, -4), (-12.5, 8), 'one', (176, 152, 190), hold=(-97, -1), hem=-.5, flare=1.2, fold=.1),
 slash(124, ((66, 0), (56, 10)), (.4, 15.6), (38, 9), (46, 8), (20, 2), (-13, 11), 'one', (186, 168, 194), None, hold=((166, 20), (76, 2)), hem=1.5, flare=1.6, fold=.25),
 slash(66, ((-14, -10), (-2, -10)), (2.4, 14.4), (22, 14), (22, 17), (6, 4), (-13.5, 13), 'side', (196, 186, 166), 124, hold=((82, 8), (-8, 4)), trail=((3, 14), (-19, 4)), hem=3, flare=2.2, fold=.42),
 slash(2, ((-58, -10), (-72, -20)), (2.4, 13.2), (-16, 16), (-46, 20), (-40, 7), (-10.5, 13), 'lost', (112, 172, 236), 66, hold=((60, 5), (-30, 12)), trail=((17, 5), (2, 7), 'thin'), hem=2.4, flare=1.9, fold=.6, long=1.1),
 slash(-30, ((-80, 10), (-94, 6)), (2.6, 13.8), (-34, 12), (-62, 15), (-60, 8), (-13.5, 13.5), 'away', (44, 12, -26), None, hold=((8, 6), (-72, 16)), hem=0, flare=4.2, fold=.8, around=True, long=1.15, tight=.7),
 slash(-34, ((-52, 10), (-60, 4)), (1.4, 14.8), (-28, 8), (-50, 9), (-46, 4), (-13, 12.5), 'lost', (70, 40, 14), hold=((5, -52), (-122, 0)), hem=-.5, flare=3.4, fold=.95, around=True, tight=.7, arm=((36, -10), (74, -16))),
 slash(-34, ((-20, 4), (-14, 4)), (.2, 17.0), (-12, 5), (-24, 5), (-20, 2), (-11, 10), 'side', (92, 74, 46), hold=((0, -78), (-150, 0)), hem=.4, flare=2.4, fold=1.1, around=True, tight=.7, arm=((-14, 14), (24, 10))),
 slash(-34, ((12, -8), (28, 0)), (-.6, 19.4), (14, 3), (14, 3), (6, 0), (-8, 7.5), 'side', (122, 98, 62), hold=((176, -72), (180, 20)), hem=1.2, flare=1.6, fold=1.25, around=True, tight=.8, arm=((-48, 10), (-8, -10)))]
from heroine_moves import HOP, KNEES, BEND
SLASH = HOP
def idle_frame(i, n):
    qs = []
    for m in range(n):
        p = dict(ALL[round(m*12/n) % 12][2][round(m*12/n) % 12]); v = 2*math.pi*m/n; b = math.sin(v-.9); qs.append({**p, 'wind': (-4.2+1.2*b, 1.6+.5*b), 'solid': stand(m*12/n), 'length': .5, 'hem': 1.8+.5*math.sin(v-1.4), 'flare': 1.3, 'fold': .05*math.sin(v)})
    return H.draw(qs[i], H.hair_for(qs, 1)[i])[0]
def final(idles=IDLES):
    """Every picture as the game would use it: its old number, or a new name, its action, and how it is drawn."""
    out = [(f'{i}', 'idle', ('idle', i, idles)) for i in range(idles)]
    for k, (n, _, _, i) in enumerate(ALL):
        if n == 'idle' or k in (64, 112): continue
        if n == 'drop': out += [(f'37{"abcdef"[q]}', n, ('fall', q)) for q in range(FALLS)] if i == 0 else []
        elif n == 'sickle level': out += [(f'S{q+1}', n, ('slash', q)) for q in range(len(SLASH))] if i == 0 else []
        elif n == 'slide': out += [(f'K{q+1}', n, ('knees', q)) for q in range(len(KNEES))] if i == 0 else []
        elif n == 'rise': out.append(('K0', 'bend', ('bend', 0)))
        elif k in (26, 27): out.append((f'{k+4}', n, ('frame', k+4)))      # the skid starts with two poses of the turn
        elif n == 'lift': l = f'{k}' if i < 4 else '126b' if i == 4 else f'{k-1}'; out.append((l, n, ('frame', k)))
        elif k == 122: out += [('121b', n, ('lying', 2)), ('122', n, ('lying', '122'))]
        else: out.append((f'{k}', n, ('extra', f'{k}') if f'{k}' in EXTRA else ('frame', k)))
        if k in AFTER: out.append((AFTER[k], n, ('extra', AFTER[k])))
    return out
from heroine_fits import FIT                                            # small changes that make a pose narrow enough for two pairs of sprites
def made(j):
    """The pose of a frame, and its hair before that."""
    if j[0] == 'frame':
        k = j[1]; name, loop, ps, i = ALL[k]; qs = [dict(p) for p in ps]; qs[i].update(solid=S.get(k) or dict(same=True, hands=HANDS.get(name, ('fist', 'fist'))), **MORE.get(k, {})); return qs, i, loop
    if j[0] == 'extra': q, how = EXTRA[j[1]]; return [dict(q, solid=how)], 0, 0
    if j[0] in ('slash', 'knees', 'bend'): return [{'slash': SLASH, 'knees': KNEES, 'bend': BEND}[j[0]][j[1]]], 0, 0
    k = 122; q = dict(ALL[k][2][ALL[k][3]] if j[1] == '122' else ALL[121][2][ALL[121][3]]); n = j[1] if j[1] == '122' else 122; q.update(solid=S[n], **MORE[n]); return [q], 0, 0
def picture(j, fit=None):
    if j[0] == 'idle': return idle_frame(j[1], j[2])
    if j[0] == 'fall': return fall_frame(j[1], FALLS)
    qs, i, loop = made(j); more = FIT.get(j, {}) if fit is None else fit; qs[i] = {**qs[i], **more}; return H.draw(qs[i], H.hair_for(qs, loop)[i])[0]
def lit_picture(q):
    """The same, for a frame and where the sun is: see light() in heroine_drawing.py. It is here and not in heroine.py, as the workers can't use that before it is loaded."""
    H.light(q[1]); a = picture(q[0]); H.light(1); return a
