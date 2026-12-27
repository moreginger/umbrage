# The aurora, for stage 3 (the tower)

Tim approved this on 2026-12-27. On this branch it takes the place of the village's sky, only so that it could be tried out. The tower needs a stage of its own, so that the village keeps its smoke.

- `aurora.py` draws the strips, streaks, colours, fixed stars, and the mountains and lake. `prototype/step2/src/aurora.h` draws it all in the game. It is included instead of `sky.h`.
- Build it with `STAGE=1` and `AURORA_PLANES=2` (4 colours, as chosen).
- The large shooting star is `meteor_large()`. The start of the final fight should call it from a short cutscene, while she is low on the screen. It is too slow for a fight: 9 updates in 10,500 were late, all while it fell. For now `MET_LARGE` sets it off on a timer, and `MET_SCENE=1` makes her stand still for it.
- The timer has to go when the cutscene is made.

What it took on the emulated A500, in the demo: 53.5% of an update on average and 96.7% at worst, not counting the aurora's own drawing, which is done in idle time. Chip memory 459 KB. With only the small stars, none of 10,703 updates of play was late.
