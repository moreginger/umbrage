# Plan: a generated body for the heroine and her brother

*Proposed 2026-12-30. Steps 1 and 2 were done on 2026-12-30 and 31. Step 3, her brother, is open: start at [Step 3](#step-3-her-brother).*

## What happened with the heroine

- **Step 1, the run: done.** Her foot stays still on the ground (commit cc0c574).
- **Step 2, the generated body: dropped by Tim**, after three rounds and all 133 frames. *"I think you're right this was better before."* The one clearly better pose was the side view of the sickle swing (frame 97). It was then redrawn in the old art, with the model's picture as the guide (commit b4bc593).
- **What that means for him:** at this size, a model pays as a **drawing guide** for turned and folded poses. Don't expect to replace good drawn frames with it. Compare a few poses early, and stop if they aren't clearly better.

**The question:** the Tide Sentinel prototype (`~/git/sentinel`) gets its heroine from MPFB, a human generator for Blender: a real body with a skeleton, dressed and posed by a script, then reduced to pixels. Would that improve Umbrage's figures?

**Short answer:**

| Figure | Worth it? | Why |
|---|---|---|
| Heroine's run | Done, **without** the generator | Her standing foot slid, see step 1. Her own skeleton could fix that |
| Heroine's body | Tried and dropped | She already has a skeleton in depth, and Tim is happy with her. Only one turned pose gained |
| Brother | Tried 2026-12-31, dropped | The body was not clearly better than drawing at 39 pixels. He is drawn by hand, in `art/brother/brother.py` |
| Beast | No | The generator only makes humans |

## What helped in Tide Sentinel, and what didn't

- **Helped:** proportions that stay the same in every pose, limbs that cover each other correctly, and a run whose standing foot is locked to the floor.
- **Still drawn by hand:** her head and hands. At 64 pixels tall they were too small to leave to the model. The heroine here is 45 tall, so expect to draw more by hand, not less.
- **Took the most work:** clothes. Thighs came through the skirt until it was pushed out over them. Umbrage's long skirt moves far more.
- **Hair:** the bob in the sprite is drawn by hand. The heroine's long hair should keep its present code (`whip`, `WAVE`, `BEND`).

## Step 1: stop her foot sliding in the run

*Done. Kept as it was planned.*

The run has 14 pictures, one for every 4 pixels she moves (`control.h`, `her.step >> 6`). So while a foot is on the ground, it should move back 4 pixels from one picture to the next. Measured from the skeleton, in pixels:

| Pictures | Ankle, ahead of her middle | Moves back by | Should be |
|---|---|---|---|
| 0, 1, 2, 3 | 12.4, 6.7, -0.2, -4.8 | 5.7, 6.9, 4.6 | 4, 4, 4 |
| 7, 8, 9, 10 | 12.9, 7.2, 0.2, -4.3 | 5.7, 7.0, 4.5 | 4, 4, 4 |

That is a slide of about 5 pixels in each step. Her ankle is also 1 to 1.4 pixels higher at both ends than in the middle.

1. The finished run gets its legs from the loop `for i in range(H.RUNS)` in `art/heroine/heroine_poses.py`, which fills `S[12]` to `S[25]`. (`runs()` in `heroine_drawing.py` is the older version: changing its legs alone does nothing.) There, give the foot on the ground a fixed place on the floor, as an ankle position. `solid()` then works out the knee with `ik()`. Keep the angles from `RUN` for the leg in the air.
2. Spread the correction: land a little less far ahead, and leave the ground a little further back. Keep the full stretch in the air, which gives the run its force.
3. Blend into and out of the locked part over one picture, so the knee doesn't jump.
4. `('frame', 12)`, `18`, `19` and `25` in `heroine_fits.py` replace the whole pose of the run's 1st, 7th, 8th and 14th pictures. They would undo the lock, so remove and refit them. `convert.py` lists any frame that is "still with three".

**Check:** the ankle moves back 4.0 pixels (give or take 0.3) in each picture on the ground. Line up the pictures on a floor that moves 4 pixels a time, as in `~/git/sentinel/sentinel/feet.png`. **Tim judges:** old and new run side by side, at game speed.

The brother's limp is already meant to do this: `STRIDE` is how far his foot moves back in each picture.

*Frame numbers from here on are the game's, counted from 0. The ones in `heroine_fits.py` are older and differ.*

## Step 2: try the generated body on 5 frames of the heroine

*Done and dropped. Kept as it was planned.*

Work in a copy outside the repo. Use frames that test different things:

| Frame | Tests |
|---|---|
| 0, standing | Whether it can match what Tim already likes |
| 11, run | Legs crossing |
| 39, crouch | A folded body |
| 97, hop sickle | A turned body |
| 121, falling to the ground | Foreshortening |

1. **Body:** make her in MPFB, with proportions from `skeleton()` (thigh 10.5, shin 10.2, upper arm and forearm 6.4 pixels) and the reference picture in `art/heroine`. Match the present sprite, not a new design.
2. **Poses:** most of hers are already in depth (`solid`: hips, chest, head, arms, legs). Write one function that turns those angles into bone rotations. Then no pose has to be made again. Older poses without `solid` angles for a limb have ankles or hands in 2D; use the joints that `skeleton()` works out.
3. **Clothes:** give the model only a bodice, sleeves and boots. Keep the drawn skirt, hair, head, hands, bow and sickle, placed on the model's joints.
4. **Reduce it** the way `~/git/sentinel/sentinel/sprite.py` does: each pixel gets the material that fills most of it, then the tone. Then use the present `tidy` and `sunlit`.

**Tim judges:** a sheet with the present frame, the new one, and both as solid shapes, at real size on the forest and the village.

**Go on only if** the new ones are clearly better in at least 3 of the 5, and none is worse. If they are only as good, stop: redoing 133 frames wouldn't pay. If just the turned poses gain, use the model as a drawing guide for those.

## Step 3: her brother

**Open.** Nobody has made a model of him yet.

**Before starting,** look at the newest state of his redraw in `~/.cache/umbrage-brother`. It belongs to the thread "Free up heroine sprites for others", so read it there, but work in a folder of your own. Agree with that thread who draws which pose.

**Decided by Tim:**

- 39 pixels tall, in his present clothes and colours.
- Standing: his far hand 3 pixels higher than in the first stills, and a short torch (`far=(70, 72)`, `stick=7.5`, `torch=-84`).
- In a crouch: a low walk for moving, one knee for waiting.
- All of him is always blitted, with a joined pair of sprites on top. No split sprites.
- Knocked down by the beast: he faces it and falls backwards in 4 pictures: off his feet, in the air, lands, lies there. No "hit" picture and no bounce. That blow loses the stage, so he doesn't get up from it.
- Light: today's balance of light and dark, not stronger, from the right of the screen whichever way he faces.

**Not decided:** how he gets up after a fall of more than 14 pixels. There are drawings from hands and knees, and an idea to let him sit up from his back.

**The drawings to compare with** are made by scripts in that folder:

| Script | What it has |
|---|---|
| `little.py` | Him at 39 pixels. `draw()` takes the pose and `sun`, 1 or -1 |
| `sun.py` | Standing, limping and on one knee, lit for both directions |
| `knock.py`, `fall.py` | The first knockdown, and the shorter fall Tim asked for |
| `getup.py` | Getting up |

**What to do:**

1. **Body.** Copy `~/.cache/umbrage-figure-models/model/make_body.py` and change the sliders to a teenage boy, shorter and slighter than her. Run `blender -b -P make_body.py` once. It writes `body.npz` (17 MB, so keep it out of git), and Blender isn't needed again.
2. **Poses.** Adapt `heroine-model/body3d.py` from the same folder. It turns a pose into bones and draws the body in pixels. His poses are flat (`hip`, `lean`, `turn`, `feet`, `near`, `far`), like her older ones, so use the part marked `same`: it works out depth from how much shorter a limb looks than it is. His limbs are 8.5, 8.5, 5.8 and 5.7 pixels (`THIGH`, `SHIN`, `UPPER`, `FORE` in `little.py`).
3. **Clothes.** Shirt, trousers and boots from the model. Keep his head, hands, torch and flame as they are drawn now.
4. **Try three poses:** standing with the torch, one step of the limp, and "in the air" from the fall. The last is where a model should help most.
5. **Show Tim** a sheet with the drawn pose, the model, and both as solid shapes, enlarged and at real size, on the forest and the village.
6. **If the model is clearly better,** go on with the fall, the low walk (8 pictures) and the limp (10). His foot has to move back 4 pixels in each picture on the ground (`STRIDE` in `art/brother/brother.py`). **If only some poses are better,** redraw those in `little.py` with the model as the guide.
7. **Leave the pull-up to the end.** He shares the `PULL` table with her, so their hands must still meet.

## What the heroine taught us

- **Compare pixel rows, not impressions.** Print both frames as letters, row by row. Her belt looked a pixel too low, but it was on the right rows: the dark line under it was missing.
- **Single pixels carry the look:** the bracer, the light edge of a boot, the shadow under a belt. The model loses them, so draw them on afterwards.
- **Limbs come out too thin.** The lower legs and sleeves had to be made thicker than the body really is.
- **Stretch cloth over the body** before drawing it. `spanned()` in `body3d.py` does this for the chest.
- **Tones need more contrast** than the plain light gives, or a shirt turns into one flat colour.
- **Look at movement early.** Drawing all her frames takes about 20 to 60 seconds, so a GIF beside the present art costs little.
- **Small shifts:** four of her frames came out a pixel too low. Line each one up with the present frame.

The scripts for this are in `~/.cache/umbrage-figure-models`: `all.py` (every frame), `pairs.py` (sheets, old over new), `clip.py` (GIF), `check.py` (fit in the sprites, flicker), `rows.py` (pixel rows). They are written for her frames. That folder is a cache, so copy what you need.

## Limits that must not change

- **Heroine** (for the record): 84 x 96 canvas, `OX, OY = 46, 70`, 15 colours, 133 frames in the same order (`INDEX`), at most 48 pixels wide. Everything except the crawl and the fall has to fit two pairs of sprites.
- **Brother:** his colours, and no more chip RAM than his present art, as the village has little spare.
- **Light:** the warm edge is always on the right of the screen, whichever way they face.
- **Collisions and timing** stay as they are. Weapon and hand positions must match the present frames.
- **Memory and speed:** the same number of frames at the same width costs nothing more. More or wider frames do. Update `costs.md` if anything changes, and test the finished floppy.
- **Drawing rules:** [9-character-art.md](9-character-art.md).

## What to reuse

Blender 5.3.1 and MPFB 2.0.18 are installed on this computer. According to MPFB, its body, sliders and skeletons are CC0.

| In `~/git/sentinel/sentinel` | For |
|---|---|
| `body.py` | Making the body (`BUILDS`), dressing it (`dress`), posing it (`body`, `leg`, `reach`), locking the feet (`run`) |
| `passes.py`, `render.py` | Camera, and the render split into materials and tones |
| `sprite.py` | Reducing to pixels, drawn heads and hands |
| `pictures.sh` | Rendering with four Blenders at once |

Copy what is needed into `art/`, so Umbrage doesn't depend on the other folder.

**Traps we met:** open `.npz` files fully before several processes use them. Thicken cloth last, or it gets speckles. Fix a pose in the script, not in Blender, or the next build loses it.
