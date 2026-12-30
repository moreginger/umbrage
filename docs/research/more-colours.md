# More colours for the figures

Research from 2026-12-29 and 30. It started from the [soft dual layer trick](https://powerprograms.nl/amiga/amiga_tech_part_6.html), to see if the beast and brother could have more colours. **Tim decided on 2026-12-30 not to use it in this game:** it costs too much time, and the heroine loses colours. One by-product is worth having, [the village's background in 4 colours](#worth-keeping-for-this-game).

Nothing here is in the game. **Measured** means timed on an emulated A500. **Estimated** means worked out from such measurements. Nothing was tried on a real Amiga, and the scenes were still pictures. One update is 1/30 of a second, about 239,000 cycles.

## Worth keeping for this game

### The village's background in 4 colours

The crossing has 8 colours, and needs a sixth bitplane from line 111 down. Tim liked this version, which does with 4 colours at a time and five bitplanes. It keeps dual playfield, so all sprites keep their 15 colours, and nothing has to be merged.

![The crossing in 8 colours, in 4 on each line, and in 4 at a time](crossing-4-colours.png)

**How:** the picture never moves on the screen, so the copper can change its colours partway along a line, always at the same place in the picture. With five bitplanes it gets a turn about every 8 to 12 pixels. A program picks the 4 colours each line starts with, and the best places to change one. The price it puts on a change sets the balance between quality and time:

| Price of a change | Changes | Most on a line | Picture's pixels changed | Clearly changed |
|---|---|---|---|---|
| None made: 4 fixed colours a line | 0 | 0 | 9.2%, river included | 2.8% |
| 400 | 123 | 7 | 3.5% | 1.1% |
| 150 | 255 | 11 | 1.1% | 0.2% |
| **100, as tested** | **303** | | **1.2%, river included** | **0.1%** |
| 60 | 352 | 13 | 0.3% | 0.1% |
| 20 | 402 | 16 | 0.1% | Under 0.05% |

The river has no changes along its lines, as it ripples sideways. In the rows for 400, 150, 60 and 20, 2.4% of its pixels change, none clearly.

- **Checked:** in the emulator, behind the scrolled street with 8 sprites, every pixel was right.
- **Time, measured:** compared with today's six bitplanes, the blitter gets 3.7% more done, or 7.5% if the changes are left out. So the changes use up half of the gain, and fewer of them would be faster. That is the share of blits that fit in the same time, not a share of an update.
- **Chip RAM, estimated:** about 3 KB more. The copper lists get longer and the river's lines have to be stored, against one bitplane less.

**Still to do:**

- Try prices from 100 to 400 in the game, and time the demo with each. Waits cost time as well as changes, so a price for each wait may do better.
- Test it with the moving river, the smoke above the picture and the glow of the embers.
- Check the places at the game's own width. The test was 304 pixels wide, and the game is 312.

### Smaller things

| What | Gives | State |
|---|---|---|
| Leave out the beast's gallop, slam, lamp, fire and thrown torch in the forest, which never shows them | About 14 KB of chip RAM | Found by reading the code, not tried. The cheapest gain here |
| A picture 304 pixels wide | All 8 sprites work while scrolling, without the copper's help, and about 2% of an update | Sprites checked in the emulator in the village, at one scroll position. The time is estimated |
| With that, sprites 6 and 7 as one joined pair | 15 colours in a strip 16 pixels wide, for the beast's skull or her brother, instead of 3 colours in each | An idea, not tried |
| Lighting the beast from its shapes: far limbs dark, and dark lines where limbs overlap | More depth | Tried with 14 and 15 colours only. Tim found it too smooth, and the model itself needs work: ribs, shoulder blades, knots, jaw. Whether it helps with today's 7 is open |

## The trick

In dual playfield the front layer has 7 colours. Without it, five bitplanes give 32 registers, and the layers have to be kept apart by hand:

- Odd and even bitplanes still scroll separately, so the front uses planes 1, 3 and 5, and the back 2 and 4.
- If a plane of the back is cut out wherever the front has something, that plane can carry colour for the front there. This is a merge, and has to be done again whenever the layers move against each other.
- A plane that isn't cut runs on behind the front, so every colour of the front needs a copy for each value of that plane.
- Joined sprites use registers 17 to 31, which are also the picture's as soon as there are five bitplanes. **That is the real price: the heroine's 15 colours.** With four bitplanes they stay free.

**What has to be merged** is only where the back shows through, or only the scenery's edges if the scenery itself uses no extra colours. In the village that is little. In the forest 92% of the 16x16 blocks have a gap.

## The options

Merges are measured, as an extra share of an update while scrolling, average and worst.

| Option | Front | Back, with sky | Sprites | Village | Forest |
|---|---|---|---|---|---|
| Today, dual playfield | 7 | 4, village 8 | 15 own | None | None |
| 5. Five planes, one merge | 14 | 4 | 8, shared | 13, 16% | 21, 30% |
| **6. Five planes, only the scenery's edges** | 7, figures 14 | 4 | 8, or **12 as below** | 8, 10% | 16, 22% |
| 7. Five planes, two merges | 28 | 4 | 15, shared | 25, 34% | 56, 58% |
| 8. The same, other way round | 12 | 8 | 15, shared | 27, 32% | Not measured |
| 9. No merge, fewer scenery colours | 3 to 5, figures 19 to 13 | 4 | 15 to 10 | None | None |
| **10. Four planes, one merge** | 14 | 2 | 15 own | 11, 16% | 25, 25% |
| 11. Four planes, two merges | 12 | 4 | 15 own | 22, 29% | 49, 50% |
| 12. Six planes, half-bright | 3 and their halves, beast 16 | 4 | 15, shared with the beast | No planes left | 10 to 13%, estimated |

Two were taken further.

### Option 6 with 12 sprite colours

![Figures today and with 14 colours, alone and in both stages](figures-14-colours.png)

The figures, and only they, are also cut out of the second plane of the back. That frees four registers for the sprites. The scenery keeps its 7 colours and the forest its background.

| Registers | Used by |
|---|---|
| 0, 2, 8, 10 | Back |
| 1, 4, 5, and copies in 9, 12, 13 | The level's own 3 scenery colours |
| 16, 17, 20, 21, and copies in 24, 25, 28, 29 | The 4 fixed scenery colours `101` `b85` `325` `642`, for sprites too |
| 18, 19, 22, 23, 26, 27, 30, 31 | Figures and sprites: `412` `245` `378` `7ab` `c32` `f51` `eb6` `fec` |
| 3, 6, 7, 11, 14, 15 | Blitted figures only: `101` `9c4` `335` `853` `b85` `a98` |

- **Checked:** the village scene in the emulator, 0 wrong pixels of 68,096, with an arrow in the last pair of sprites.
- **Figures, measured:** erasing and drawing the beast takes 16.4% of an update instead of 10.7, and her brother 8.8 instead of 4.2.
- **Whole update, estimated:** forest 70% on average and 119 at worst, against 47 and 87 today. Village 67 and 116, against 58 and 100, without the smoke.
- **Chip RAM, estimated:** about 20 KB more, with 17 spare in the forest.

### Option 10, with the beast as 8 sprites

The beast has 15 colours of its own, and the other two are blitted in the front's 14: about 10 fixed and 4 for the level.

- **The beast as sprites is cheap.** Timed in a copy of the game, its share while in the picture falls from 15.9% of an update to 2.8 in the forest, and from 9.8 to 2.6 in the village. Every pose fits, as none is wider than 64 pixels.
- **Blitting the heroine uses up the average gain,** as she moves in nearly every update. The 100 longest updates still get about 10 points shorter.
- **Whole update, estimated:** village 63% and 105, forest 68 and 104.
- **She looked worse** with 10 fixed colours. Seven schemes for her, with other dresses and hair, didn't convince Tim.
- **Other drawbacks:** the beast is always in front of her, the torch flame has to be blitted, and she can't be placed at the last moment any more.

**The background with 2 colours at a time:**

- **Village:** 1,000 to 1,260 changes along the lines. 4 to 5% of the pixels change, 1.7% clearly. No wrong pixels in the emulator. Each copper list grows by 6 to 7 KB.

![The crossing in 2 colours at a time](crossing-2-colours.png)

- **Forest:** it also works while scrolling, if the changes are tied to the picture and follow it in steps of 4 pixels. 5.7% change, 2.3% clearly, and 2.2% flicker. At four scroll positions at most 2 pixels were wrong. Each list is about 15.5 KB, and has to be rebuilt every 8 pixels the background moves, a guessed 5 to 10% of an update. The background couldn't easily move up and down with her jumps. Redrawing it with 2 fixed colours a line and dithering was cheaper, but Tim wasn't convinced.

![The forest in 2 colours at a time](forest-2-colours.png)

## For another game

- **Plan the colours before the art.** Most of the trouble came from figures drawn for 15 colours of their own.
- **Option 10 suits a game with one big enemy** and smaller figures, with a plain or still background.
- **Option 6 suits scenery with few gaps,** as in the village. A forest is the worst case.
- **A background that stays still on the screen** can have far more colours than its bitplanes allow.
- **Not solved:** keeping the merges ahead of the beam while scrolling. A second copy of each merged plane avoids the problem, for about 11 KB each.

## Copper timing, checked in the emulator

- Four bitplanes: a colour change every 8 pixels. Five: three turns every 32 pixels. Six: every 16.
- With four, a wait at horizontal position `h` gives its first change at pixel `2 * (h - 0x41) - 13`, in steps of 4 pixels.
- With four, shifting later changes by 4 pixels takes a wait with a gap of 28 pixels. 20 is too short.

## The scripts

[more-colours-scripts.tar.gz](more-colours-scripts.tar.gz) has the experiments as they were, with paths to Tim's computer and the art as of `acd51ad`. They are rough. Useful places to start:

| Script | What it does |
|---|---|
| `best4.py`, `chase.py` | Choose the crossing's 4 colours and the changes |
| `data5.py`, `test5.c`, `mk5.sh`, `run5.py` | Show it in the emulator and compare every pixel. `test6.c` times it |
| `two2.py`, `fdp.py` | 2 colours at a time, for the village and the forest |
| `six2.py`, `data6.py`, `test9.c` | Option 6 with 12 sprite colours |
| `parts.py`, `test3.c` | Time the merges |
| `deep2.py` | Lights the beast from its shapes |
| `game-bv.diff` | The change to the game that timed the beast as sprites |
