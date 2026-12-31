"""The loading screen's hints, and the credits page. Each hint has its own copy of the few pictures it needs, so that it can be shown while the stage loads.
convert.py calls hints(), and stage.py packs what it returns. src/title.h shows it.

A hint, as it is in memory: where its steps start, where the ground ends (or 0), an empty long word for the sprites that aren't used, the words, the pictures and the steps.
A picture: how many sprites, their height, then each sprite as the chipset wants it, with room for the two words that place it.
A step: how long it lasts in 1/60 s, then her picture and the second one, each with x and y. The last step is followed by 0, and it starts again.
Two hints can take turns, with the same ground: a step that lasts SAYS changes the words, and has where they are in place of her picture."""
import struct
import numpy as np

SAYS = 0xffff                                                                  # the same as in src/title.h
SURFACE = 146                                                                  # the line of the screen that they stand on: the same as in src/title.h
# All that CC BY 4.0 asks for: who made it, that we changed it, the licence, and a link. The page behind the link has the title, and links to the licence itself
CREDITS = """Yell by theuncertainman, modified
CC BY 4.0, freesound.org/s/402645"""

class Hint:
    def __init__(s, words, sprites, edge=0): s.words = s.text(words); s.sprites = sprites; s.edge = edge; s.pics = {}; s.blob = b''; s.steps = []
    def text(s, words): q = '\n'.join(words).encode()+b'\0'; return q+bytes(len(q) & 1)
    def picture(s, key, a):
        """a: the numbers of the heroine's colours, 16, 32 or 48 pixels wide."""
        if key not in s.pics:
            h, n = a.shape[0], a.shape[1]//8; d = s.sprites(a); s.pics[key] = len(s.blob), n
            s.blob += struct.pack('>2H', n, h)+b''.join(bytes(4)+d[i*h*4:(i+1)*h*4]+bytes(4) for i in range(n))
        return s.pics[key]
    def step(s, time, one, two=None): s.steps.append((time, one, two))
    def says(s, *words): s.steps.append((SAYS, ((len(s.blob), 0), 0, 0), None)); s.blob += s.text(words)
    def done(s):
        at = 8+len(s.words); out = struct.pack('>2HL', at+len(s.blob), s.edge, 0)+s.words+s.blob
        for time, *parts in s.steps:
            out += struct.pack('>H', time); assert sum(p[0][1] for p in parts if p) <= 8, 'too many sprites'
            for p in parts: out += struct.pack('>H2h', at+p[0][0], p[1], p[2]) if p else bytes(6)
        return out+bytes(2)

def hints(sprites, hero, number, stick, pull, gate):
    """sprites: turns colour numbers into sprite data. hero(name, i, left): her picture, and where its top left is from her feet. number: her nearest colour for each of the front layer's.
    stick: the shards, in the front layer's colours. pull: for each pose, how long it lasts and how far she is from the edge. gate: the barred door, shut and without its bar.
    The last hint belongs to the village, and is two in turn."""
    all = []
    def new(*words, **more):
        h = Hint(words, sprites, **more); all.append(h)
        def her(x, name, i=0): a, dx, dy = hero(name, i); return h.picture((name, i), a), x+dx, SURFACE-1+dy
        def thing(key, a, x, up): return h.picture(key, a), x-a.shape[1]//2, SURFACE-1-up-a.shape[0]//2
        return h, her, thing

    h, her, _ = new('TAP FIRE TO ATTACK')
    for i, time in enumerate((8, 2, 4, 6, 6, 6, 8, 8)): h.step(time, her(156, 'sickle level', i))
    h.step(40, her(156, 'idle'))

    h, her, _ = new('HOLD FIRE TO', 'AIM YOUR BOW')
    for i, time in enumerate((24, 80)): h.step(time, her(156, 'bow rise', i))

    edge = 176; h, her, _ = new('HOLD DOWN TO', 'PULL YOUR BROTHER UP', edge=edge)
    h.step(14, her(edge-pull[0][1], 'lower'))
    for i, (time, far) in enumerate(pull): h.step(time*4 if i < len(pull)-1 else 50, her(edge-far, 'lift', i))

    def parry(h, her, thing, x=140):                                          # it is all in the timing, so she stands until the shards are nearly there
        wood = number[stick]; h.step(40, her(x, 'idle')); at = 252
        while at > x+26: h.step(2, her(x, *(('parry', 0) if at < x+48 else ('idle',))), thing('shards', wood, at, 40)); at -= 7                  # as fast as in the game
        for i, size in enumerate((5, 8, 4)): h.step(4, her(x, 'parry', 1), thing(('star', i), star(size), x+20, 32))
        for i in range(6): h.step(2, her(x, 'parry', 2), thing(('bits', i//2), bits(i//2, wood), x+30+i*5, 34+i*4-i*i//2))
        h.step(20, her(x, 'idle'))
    parry(*new('YOUR SICKLE CAN', 'PARRY AN ATTACK'))

    tap = 'TAP FIRE JUST BEFORE', 'A BLOW TO PARRY IT'; h, her, thing = new(*tap)
    for _ in range(2): parry(h, her, thing)
    h.says('FIND A WAY IN AND', 'PUSH THE DOOR OPEN'); x = 146                                                    # she is on the inside of it, so she faces left
    def turned(name, i): a, dx, dy = hero(name, i, True); return h.picture((name, i, 'left'), a), x+17-dx-a.shape[1], SURFACE-1+dy
    def shown(k): return thing(('gate', k), number[gate[k]], x, 32)
    h.step(30, turned('idle', 0), shown(0))
    for i in (0, 1, 2)*3: h.step(10, turned('brace', i), shown(0))                                                # as long as in the game: BAR_FOR
    h.step(16, turned('brace', 1), shown(1)); h.step(60, turned('idle', 0), shown(1)); h.says(*tap)
    return [q.done() for q in all]

def star(size):
    """The star of a parry, as in src/impact.h."""
    y, x = np.mgrid[0:31, 0:16]; v = (abs(x-7)+1)*(abs(y-15)+2); return np.where((v > size*2) | (x > 14), 0, np.where(v > size+4, 13, np.where(v > size, 14, 15)))
def bits(k, wood):
    """What is left of the shards: short pieces that fly apart and tumble."""
    a = np.zeros((24, 16), int); lit, mid = 14, 5 if not (wood > 0).any() else int(np.bincount(wood[wood > 0]).argmax())
    for i, (x, y, dx, dy) in enumerate(((3, 11, 1, 0), (7, 8, 1, -1), (11, 13, 0, 1), (6, 15, 1, 1), (12, 9, 1, 0))):
        y += (y-12)*k//2; x += (x-7)*k//3; n = 4-k
        if k % 2: dx, dy = dy, -dx
        for j in range(n):
            u, v = x+dx*j, y+dy*j
            if 0 <= u < 16 and 0 <= v < 23: a[v+1, u] = mid; a[v, u] = lit if i % 2 or not j else mid
    return a
