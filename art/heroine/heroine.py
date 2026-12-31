#!/usr/bin/env python3
"""The heroine's finished frames: every pose of prototype step 2, in 15 colours and at most 48 pixels wide.
python3 heroine.py     (writes sheet-x3.png, every frame with its number in the colours of the game, and run-x4.gif)
 Other scripts import FRAMES (name, picture), LEFT, INDEX and PALETTE, and the drawing tools. heroine_drawing.py draws her, and heroine_poses.py has her poses. She always faces right here.
 FRAMES are lit from ahead, for when she faces right. LEFT are the same poses lit from behind, for when she is turned to the left: the sun stays on the right of the screen."""
import multiprocessing
from heroine_drawing import *
import heroine_drawing, heroine_poses

def finished():
    jobs = [j for j in heroine_poses.final() if j[:2] not in (('30', 'skid'), ('31', 'skid'))]     # the skid starts with two frames of the turn, which the game takes from there
    todo = [(j[2], sun) for sun in (1, -1) for j in jobs]
    try: pool = multiprocessing.get_context('fork').Pool(); frames = pool.map(heroine_poses.lit_picture, todo); pool.close()
    except (AssertionError, ValueError): frames = [heroine_poses.lit_picture(q) for q in todo]     # already in a pool, or no fork here
    n = len(jobs); assert all(((a >= 0) == (b >= 0)).all() for a, b in zip(frames[:n], frames[n:])); return jobs, frames[:n], frames[n:]      # the light never changes her outline
def point(j):
    """Where an arrow leaves her bow, from her feet. In frames without the bow it is as if she aimed level, in case an arrow goes just as she changes pose."""
    k = j[2][1] if 'bow' in j[1] else next(k for k, (n, _, _, i) in enumerate(heroine_poses.ALL) if n == 'bow level' and i == 2)
    _, _, ps, i = heroine_poses.ALL[k]; return tuple(int(round(v)) for v in skeleton(ps[i])['arms'][0][1]+pol(ps[i]['aim'], 1)*12)
JOBS, DRAWN, BEHIND = finished()
FRAMES, LEFT = ([(j[1], a) for j, a in zip(JOBS, l)] for l in (DRAWN, BEHIND)); POINT = [point(j) for j in JOBS]; INDEX = {}
for i, (n, _) in enumerate(FRAMES): INDEX[n] = (INDEX.get(n, (i, 0))[0], INDEX.get(n, (i, 0))[1]+1)
def contact(scale=3, across=10):
    """Every frame with the number the game knows it by, one action after another. An action that doesn't fit on the rest of a row starts a new one."""
    rows = [[]]
    for name, (first, n) in INDEX.items():
        if len(rows[-1])+min(n, across) > across: rows.append([])
        for k in range(n):
            if len(rows[-1]) == across: rows.append([])
            rows[-1].append((first+k, name if not k or not rows[-1] else ''))
    w, left, head = 70, 12, 40; strips = []
    for row in rows:
        ys = [box(FRAMES[i][1])[2:] for i, _ in row]; top, end = min(y for y, _ in ys)-1, max(max(y for _, y in ys), OY+1)+2
        im = Image.new('RGB', (w*across*scale, (end-top)*scale+head), (74, 58, 92)); dr = ImageDraw.Draw(im); dr.rectangle((0, 0, im.width, head-6), fill=(52, 40, 66))
        for c, (i, name) in enumerate(row):
            a = FRAMES[i][1]; x0, x1 = box(a)[:2]; assert left <= x0 and x1 <= left+w, i
            im.paste(Image.fromarray(in_game(a)[top:end, left:left+w]).resize((w*scale, (end-top)*scale), Image.NEAREST), (c*w*scale, head))
            dr.text((c*w*scale+12, 2), str(i), fill=(255, 255, 255), font_size=26)
            if name: dr.text((c*w*scale+62, 7), name, fill=(238, 187, 102), font_size=20)
            if name and c: dr.line((c*w*scale, 0, c*w*scale, im.height), fill=(110, 92, 130), width=2)
        strips.append(im)
    out = Image.new('RGB', (strips[0].width, sum(q.height for q in strips))); y = 0
    for q in strips: out.paste(q, (0, y)); y += q.height
    return out
if __name__ == '__main__':
    wide = [(n, i, box(a)[1]-box(a)[0]) for i, (n, a) in enumerate(FRAMES)]; over = [w for w in wide if w[2] > 48]
    print(len(FRAMES), 'frames, widest', max(w[2] for w in wide), 'over:', over, 'colours', len(np.unique([a for _, a in FRAMES]))-1, 'idle height', box(FRAMES[0][1])[3]-box(FRAMES[0][1])[2])
    contact().save(os.path.join(OUT, 'sheet-x3.png'))
    s, k = INDEX['run']; g = [picture(crop(sunlit(FRAMES[s+i][1])), 4) for i in range(k)]; g[0].save(os.path.join(OUT, 'run-x4.gif'), save_all=True, append_images=g[1:], duration=33, loop=0)
