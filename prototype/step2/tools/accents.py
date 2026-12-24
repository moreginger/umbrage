"""Splits a pose of the beast or her brother between the blitter and the sprite that draws over it, 16 pixels wide, which can slide sideways as it goes down."""
import numpy as np, spirit as S
ORANGE, GOLD, CREAM = 1, 2, 3                                                 # the sprites' colours

def path(worth, cost=3.):
    """Where the sprite is on each line, always at an even place. worth: what each pixel gains from being in it. Each move costs something, as the copper has to make it."""
    h, w = worth.shape; c = np.c_[np.zeros(h), worth.cumsum(1)]; X = np.arange(0, w-16, 2); gain = c[:, X+16]-c[:, X]; best = gain[0].copy(); back = []
    for y in range(1, h):
        j = int(best.argmax()); moved = best[j]-cost; stay = best >= moved; back.append(np.where(stay, np.arange(len(X)), j)); best = np.where(stay, best, moved)+gain[y]
    k = int(best.argmax()); p = [k]
    for b in back[::-1]: k = int(b[k]); p.append(k)
    return X[p[::-1]]
def split_brother(art, tip, oy):
    """The same for her brother, from ../../../art/brother/brother.py. Above the foot of the flame, his sprite is busy with the flame. When he swings the torch there is no separate flame, and the arc of fire matters more than the shirt."""
    free = np.indices(art.shape)[0]-oy >= round(tip[1]); swung = 1+2*((tip[1] < -90) & (np.indices(art.shape)[1] > art.shape[1]//2+12)); reach = np.zeros(art.shape, bool)
    for y, x in enumerate(path(np.where(free, np.select([art == 8, art == 9, art == 10], [3., 1.5, 2.], 0.)*swung, 0.), 5.)): reach[y, x:x+16] = 1
    return np.where(art > 7, S.MID, art), np.where(reach & free, np.select([art == 8, art == 9, art == 10], [CREAM, GOLD, ORANGE], 0), 0)
def split(art):
    """What the blitter draws, and what the sprite draws. Bone that the sprite can't reach is left tan. The claws are the stage's own colour."""
    b = art.copy(); b[art == S.OWN] = S.MID; b[art == S.LEAF] = S.DARK; b[art == S.GREEN] = S.LEAF; edge = art == S.SUN; b[edge] = S.MID
    low = np.indices(art.shape)[0] >= S.OY-34; limb = (art == S.MID) & low          # the light on the beast's near arm and leg
    reach = np.zeros(art.shape, bool)
    for y, x in enumerate(path((art == S.OWN)*3.+limb*1.2+edge*2., 5.)): reach[y, x:x+16] = 1
    on = (art == S.OWN) & reach; sp = np.where(on, CREAM, 0)
    under = np.zeros_like(on); under[:-1] = ~on[1:]; behind = np.zeros_like(on); behind[:, 1:] = ~on[:, :-1]
    sp[on & under & ((np.indices(on.shape)[0] > S.OY-60) | behind)] = GOLD         # the shaded side of the skull and horns
    yy, xx = np.indices(art.shape); sp[limb & reach & ((xx+yy) % 2 == 0)] = GOLD             # gold and tan, mixed
    sp[edge & reach & ((xx+yy) % 3 > 0)] = GOLD                                               # more gold on the edges that face the sky
    return b, sp
