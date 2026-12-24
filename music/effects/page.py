"""Makes a page to listen to the effects on: python3 page.py game-build-folder out.html"""
import base64, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'forest')]
import effects, player
O = 44100
# name: label, who, rank when two clash
SAY = dict(climb=('Climbs, or pulls him up', 'Her', 1), beast_land=('Lands', 'The beast', 2), jump=('Jump', 'Her', 1), land=('Land', 'Her', 1), draw=('Bow draw', 'Her', 2), loose=('Loose', 'Her', 2), arrow_hit=('Arrow hits the beast', 'Her', 3), arrow_wood=('Arrow hits wood or ground', 'Her', 2),
  swing=('Sickle swing', 'Her', 2), sickle_hit=('Sickle hit', 'Her', 3), brambles=('Brambles cut', 'Her', 2), parry=('Parry', 'Her', 3), stunned=('Stunned', 'Her', 3), falls=('Falls, last heart gone', 'Her', 4),
  wards=('Wards off the beast', 'Her brother', 4), struck=('Struck down', 'Her brother', 4), beast_swing=('Swing', 'The beast', 2), beast_jump=('Jump', 'The beast', 2), pain=('Pain roar', 'The beast', 3), roar=('Attack roar', 'The beast', 4))
AGAIN = [('Throws its slash', 'beast_swing', 1.3, 64), ('Yelps as it flees', 'pain', 1.35, 58), ('Growls before it returns', 'roar', .72, 30)]
# the new versions to choose from: research/<sound>/<letter>.wav, and what each one is
NEW = dict(roar=dict(a='monster snarl and tiger', b='lion and tiger', c='one snarl, a growl that breaks open'),
  pain=dict(b='mostly the lion', d='the lion, with the snarl of the attack roar', e='two lions, heavier and shorter', f='a cow, and some of that snarl'),
  beast_swing=dict(a='slowed swishes, claws and a grunt', b='air and claws, no voice', c='a huff of breath'),
  beast_jump=dict(f='tears off the ground, then a snort', d='one animal grunt, slowed', e='the ground and rushing air, no voice'),
  wards=dict(d='a young boy: hah!', e='a war cry, raised: yah!', f='a frightened child: aah!'),
  struck=dict(a='the same voice, a blow and a fall', b='a yelp of pain and a blow', c='argh, tumbling, and a fall'),
  stunned=dict(a='a sharp cry, nothing added', b='a rough grunt and a thump', c='a thump, then breath'),
  falls=dict(a='one long fall, then the body', b='one cry that gives way', c='a cry, a catch, a moan'),
  arrow_hit=dict(a='a real arrow, weight and a splat', b='the real arrow alone', c='dough and a splat'),
  arrow_wood=dict(a='a knife in wood, a quivering shaft', b='a cupboard door alone', c='an axe in kindling, a made shaft'),
  swing=dict(d='one sword swipe, the lowest', e='the old A, slowed', f='the old B, slowed, airy'),
  draw=dict(b='floorboards, growing', g='B, a little lower', h='B, much lower', i='B, slowed down, so lower and longer'),
  loose=dict(a='a longbow, string and rushing air', b='a longbow alone', c='a longbow and the arrow passing'),
  sickle_hit=dict(a='a meat chop and a melon stab', b='one meat chop', c='the chop, then a slash'),
  jump=dict(a='her breath of effort', b='a foot and cloth, no voice'),
  land=dict(a='feet in leaves', b='a step on earth, and twigs'),
  brambles=dict(a='a blade through cane, and leaves', b='one branch breaking', c='scissors and snaps'),
  parry=dict(a='a clash at half speed', b='a clash and two knives, long ring', c='hammer on steel, and a made ring'))
def pack(x): return base64.b64encode(np.asarray(x).tobytes()).decode()
def drums(folder, order):                             # the drum channel as numbers: its samples, and its volume on each tick
    data, bank, starts, _, blocks = player.read(folder); x, vol, at, end, v, left = [], [], 0, 0, 0, 0.
    for b in order:
        p = blocks[b]
        while data[p] != 0xf0:
            head = data[p]; p += 1
            for c in range(4):
                if head >> c & 1:
                    y = data[p]; p += 1
                    if c == 0: v = y & 63
                    if y & 128:
                        if c == 0: at = starts[data[p]][0] * 2; end = at + starts[data[p]][1] * 2; v += 128   # 128: a new hit
                        p += 1
                    if y & 64: p += 1
            for _ in range(1 + (head >> 4)):
                left += effects.RATE * player.TICK; n = int(left); left -= n; k = np.arange(at, at + n); x.append(np.where(k < end, bank[np.minimum(k, end - 1)], 0)); at += n; vol.append(v); v &= 127
    return np.concatenate(x).astype(np.int8), np.array(vol, np.uint8)
ORDER = [4, 5, 6, 7]; ch = player.sound(sys.argv[1], ORDER); D, V = drums(sys.argv[1], ORDER)
def stem(x): x = player.filtered(x, O); x = x[:len(x) & ~1].reshape(-1, 2).mean(1); return pack((np.clip(x, -1, 1) * 32767).astype('<i2'))
chosen = effects.CHOSEN; effects.CHOSEN = {}; made = effects.everything()   # the drafts
data = {k: dict(label=v[0], who=v[1], vol=64, rank=v[2], secs=round(len(made[k]) / effects.RATE, 2), kb=round(len(made[k]) / 1024, 1), raw=pack(np.asarray(made[k]).astype(np.int8))) for k, v in SAY.items()}
new = {k: [dict(letter=c.upper(), what=w, secs=round(len(x) / effects.RATE, 2), kb=round(len(x) / 1024, 1), raw=pack(x)) for c, w in v.items() if os.path.exists(f'{HERE}/research/{k}/{c}.wav') for x in [effects.recorded(k, c)]] for k, v in NEW.items()}
again = [dict(label=a, of=b, rate=c, vol=d) for a, b, c, d in AGAIN]
page = open(f'{HERE}/page.html').read().replace('/*DATA*/', f'const FX={json.dumps(data)},AGAIN={json.dumps(again)},NEW={json.dumps(new)},CHOSEN={json.dumps(chosen)},RATE={effects.RATE},DRUMS="{pack(D)}",HITS="{pack(V)}",RIGHT="{stem(ch[1] + ch[2])}",ECHO="{stem(ch[3])}";')
open(sys.argv[2], 'w').write(page); print(len(page) // 1024, 'KB')
