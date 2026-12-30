# Drawing the beast and brother faster

An investigation from 2026-12-30. **Changes 1, 4 and 5 are in the game since that evening.** Tim turned down 2 and 3, which store the beast facing right. 6 is still open. Everything below was timed before that, in a separate copy made from `eac70dc`, without the later work on the beast's fight. What the three do in the game is [at the end](#in-the-game).

**In short:** the brother is mirrored for nothing, and both figures are often drawn again when nothing about them has changed. Fixing these and two smaller things takes a village game from 65.4% of an update to 61.9 on average. Updates over 90% fall from 228 to 72, of about 7,200. The pictures stay the same, and it costs 8 KB of chip RAM, or none without the beast's stored walk.

It is all from the emulator, not a real Amiga. One update is 1/30 of a second, about 239,000 cycles.

## How they were drawn

1. **Prepare the pose.** Each figure gets a new pose at most every second update, in turns. The picture is kept half mirrored, so facing either way takes two passes of the blitter. A third makes the mask. The brother's picture is first copied from the expansion.
2. **Keep the scenery behind him or it.** A small clean patch of scenery follows each figure.
3. **Work out the list.** The processor lists the blits, each with the line the beam has to pass first.
4. **Draw.** The figure and the scenery behind it go to the screen together, in three blits, one for each bitplane. Only what sticks out of the new box is erased separately. If the two overlap, the brother is erased and drawn over the beast.
5. **Skip it** if the pose and place are as they were.

## Where the time goes

Three village games by the test player, 11,021 updates, as a share of an update:

| Job | Average | In the longest 1% |
|---|---|---|
| Preparing the beast's pose | 2.1% | 4.7% |
| Preparing the brother's pose | 2.4% | 3.4% |
| The patches of scenery | 1.2% | 5.8% |
| Working out the list, with arrows and other small things | 7.4% | 16.0% |
| Drawing, with the small things | 4.2% | 11.8% |
| **Together** | **17.2%** | **41.8%** |
| The whole update | 65.7% | 100.3% |

- **Drawing both in one update is what makes updates long.** It happens in 9% of all updates, but in 86% of the longest 1%.
- **Much of it isn't needed.** 26% of the times the beast is drawn, and 22% for the brother, it looks just as before. Mostly this is because one of them is cut off at the left edge of the picture. Then everything is drawn again, by the slower C code.
- **The list costs about 5.5% even when nothing is drawn.** Most of that is for arrows and sticks that aren't there.

## What was tried

Two village games, seeds 1 and 2, the same 7,200 updates each time:

| Change | Average | Longest 1%, average | Updates over 90% | Over 100% | Chip RAM |
|---|---|---|---|---|---|
| **Today** | **65.4%** | **100.9%** | **228** | **25** | |
| 1. Don't mirror the brother | 64.5% | 99.7% | 178 | 25 | None |
| 2. Keep the beast facing right | 64.8% | 100.6% | 235 | 29 | None |
| 2 and 3. Also keep its walk to the left | 64.5% | 98.6% | 145 | 18 | 8 KB |
| 4. A cheaper left edge | 65.1% | 99.3% | 177 | 17 | None |
| 5. Leave out small things that aren't there | 63.5% | 99.5% | 165 | 26 | None |
| 6. Draw only the part of a patch that is needed | 65.5% | 100.3% | 238 | 26 | None |
| 1, 4, 5 and 6 | 62.8% | 96.7% | 111 | 11 | None |
| **All of them** | **61.9%** | **94.0%** | **72** | **5** | **8 KB** |

The two rows with several changes, and "Today", are from slightly shorter or longer stretches of the same games, which moves them by 0.1% at most.

In the forest, all of them take the average from 49.1% to 46.1, and the longest 1% from 84.6 to 77.1. In the village the drawing was 138 lines too late for the beam at worst, and 24 lines ahead of it with all of them.

1. **Don't mirror the brother.** He is stored once for each way he faces, because the light always comes from the right. But he is still stored half mirrored, and turned round in the game. If he is stored as he will be drawn, only the copy and the mask are left. The room for turning him could then go too, about 2 KB of chip RAM. That was done when it went into the game.
2. **Keep the beast facing right.** About 80% of its new poses face right. Those then need no passes, and are drawn straight from the stored picture. Facing left takes four passes instead of two, so its longest updates get longer. On its own this isn't worth it.
3. **Keep its walk to the left.** Its six walking pictures are turned round once, the first time each is needed, and kept. This makes up for the drawback of 2.
4. **A cheaper left edge.** A figure cut off at the left spills into a hidden column at the right. That is repaired in every update now. It only has to be right when the view moves on and shows it, so it can wait until then.
5. **Leave out small things that aren't there.** The list only looks at arrows, sticks and splinters in the air.
6. **Draw only the part of a patch that is needed.** When a figure comes into view, its whole patch is drawn at once. Drawing only the columns it covers took the forest demo's longest update from 102% to 86. In the village games it made no clear difference.

**Checked:** every picture of both demos with all six, against today's, with the wind switched off. Of about 1,800 different pictures in each stage, 4 differed, each in one small spot for one update. The cause of those was not looked for. The test player's games also went exactly the same way. Still to check: games by hand, and a real Amiga.

## What isn't worth it

| Idea | Why not |
|---|---|
| Keep the last few poses, whichever they are | With room for 4, only 10 to 23% of the beast's poses are found again, and 1 to 5% of the brother's. It takes 12 each before most are, about 30 KB (estimated) |
| One blit for all three bitplanes | The mask has to be three times as big. Making it takes about 1.7% of an update for each new pose of the beast, and saves perhaps 0.5% (both calculated) |
| Cut the figures into strips, to skip empty space | Saves at most 13% of the beast's blits, which are about 3% of an update. More blits to set up use that up (calculated) |
| Store the masks | Saves about 0.6% for each new pose, for 20 KB of chip RAM for the beast (calculated) |

## With the joined sprite for the brother

Tim's plan is to always blit all of him, and lay a joined pair of sprites on top. That fits with all of this. He is blitted in full today as well, so the plan adds only the sprites. Not mirroring him halves the cost of his pose, from 2.3% to 1.3 in the forest demo.

## Suggested order

1. **1, 4 and 5** first: no memory, and most of the gain. **Done.**
2. **2 and 3 together:** Tim decided against storing the beast facing right.
3. **6,** for the forest's longest updates.

**What is left after that:** both figures are still drawn in one update in about half of the longest ones. Leaps are the worst case: boxes that run over the end of a memory loop are cut in pieces, which makes up to 20 blits. That is the next place to look.

## In the game

The three changes together, on top of the finished beast fight. The test player's games, seeds 1 and 2, the same 8,000 updates before and after:

| | Village before | After | Forest before | After |
|---|---|---|---|---|
| Average | 64.4% | **61.4%** | 48.3% | **45.4%** |
| Longest 1%, average | 98.4% | **93.7%** | 82.9% | **78.0%** |
| Updates over 90% | 181 | **80** | 5 | **1** |
| Updates over 100% | 21 | **8** | 0 | 0 |
| Closest the drawing came to the beam | 46 lines too late | **26 lines ahead** | 86 ahead | **78 ahead** |

- **Memory:** 2.4 KB less chip RAM, and the program is 0.3 KB smaller.
- **The games went the same way,** with the same poses and places in every update.
- **One change can be seen.** Cut brambles vanish at once. Before, they stayed until nobody was cut off at the left edge, more than 10 updates in the forest demo.
- **The slower C code for a figure at the left edge is gone.** The assembly now does it all.
- **The pictures are the same.** Compared one by one, with the wind switched off: both demos, and most of a game in each stage. Apart from the brambles, a few differ for a single update, in small spots, such as the glint on her bow.
- **A flash at the bottom of the village is fixed.** When an update was so long that its picture came a few lines too late, the rows of wall under the street turned to garbage for 1/60 of a second. It happened before these changes too, and they moved it. The new picture now starts at once if the beam is still above line 16. In a whole village game it no longer appears.
- **Not checked:** games by hand, and a real Amiga.

### What is left

After these, working out the list took about 5% of an update. Its busiest loops are already in assembly. Three more changes went in the same evening, all still in C, and are in [Costs](../costs.md#time): only waiting is timed, the list is skipped when nothing has changed, and the blitter is set up once for each sprite of the beast's and brother's.

The next candidates for assembly are both in the village: updating the copper list, about 10% of an update, and the rising smoke, 3.6%. A guess is 2 to 3 points for the two together, as the compiler's code is already decent.

The copy is in `~/.cache/umbrage-blit` on Tim's computer: `opt` has the changes, switched on with `-DP1` to `-DP6`, and `changes.patch` is all of them. Their numbers there differ: P1 is change 1, P2 is 2, P6 is 3, P3 is 4, P5 is 5 and P4 is 6. `games.sh` and `same.py` time them, `films.py` and `seq.py` compare the pictures.
