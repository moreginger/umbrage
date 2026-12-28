# The aurora, for stage 3 (the tower)

An aurora in 4 colours that moves, with streaks, fixed stars and shooting stars, and mountains round a frozen lake below it. Tim approved it on 2026-12-27. **It isn't in the game yet:** nothing here is built until the tower is a stage of its own.

- [`aurora.py`](aurora.py) makes the pictures, the colours and the tables. `python3 aurora.py still OUT.png 2 5 20` draws the sky as it is 5 and 20 seconds in, without the streaks and shooting stars.
- [`aurora.h`](../../prototype/step2/src/aurora.h) draws it in the game.
- **The version that ran** is commit 7dd1c56, on the branch `aurora-stage-3`. There it takes the place of the village's sky, in the game as it was on 2026-12-26. Build it with `STAGE=1`. `git diff deb445d 7dd1c56` shows every connection below.

## Connecting it

| Where | What it needs |
|---|---|
| `convert.py`, `stage.py` | The strips and streaks as a packed part, the `aur_` tables, and the `AUR_` sizes. `WORD` as a kind of table |
| `load.h` | Room in chip RAM below the picture for the strips (`chip_strips`), and unpacking them there |
| `main.c`, copper list | On every line down to `SPLIT`: two colour changes for the back layer, and six words for sprites 6 and 7. Then the change to the layer below. Red (`MET_RED`) for colour 29 at the top |
| `main.c`, `accents()` | Call `meteor_clear()` as soon as `sw` is known, and `meteor_step()` after `accents()` |
| `main.c`, `hero_step()` | Set `met_her` to her top line |
| `main.c`, waiting for the beam | Call `aur_piece()` when there is time, as for the moving leaves |

`aurora.h` still uses names that the village's sky has as well: `SMOKE_LINES`, `SPLIT`, `smoke_setup()`, `sky_step()`, `patch_back()`, `back_slot()` and `step_slot()`. They need names of their own once both skies are in the program.

## What to know first

- **The large shooting star** is `meteor_large()`. The start of the final fight should call it from a short cutscene, while she is low on the screen. During a fight it is too slow: 9 of 10,539 updates were late, all while it fell. Until there is a cutscene, `MET_LARGE` sets it off on a timer, and `MET_SCENE=1` makes her stand still for it. Take the timer out then.
- **Its cost, on the emulated A500:** 53.5% of an update on average and 96.7% at worst in the demo, and 459 KB of chip RAM. That was about 26 KB more than the village then. None of 10,703 updates of play was late with only the small stars.
- **Measure again on the tower.** The village has changed since. It has a third bitplane from line 111 down, its background no longer scrolls, and about 21 KB of chip RAM is left there. The aurora was tried over a background with two. It is drawn in the time left over, so with less of that it moves more slowly.
