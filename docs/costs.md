# Costs

Where the time, memory, disk space, sprites and colours go in [prototype step 2](../prototype/step2/README.md). **Measured on 2026-12-24,** the disk, loading and the village's memory on 2026-12-25, and the time, program, expansion and disk on 2026-12-26, and again that evening with the village's gates and the beast's new moves. The village's time and memory, the program, expansion and disk were measured again on 2026-12-27, in the emulator, with its new background and hill, not on a real Amiga, and on 2026-12-28 with the crossing behind it.The time, program, expansion and disk were measured again on 2026-12-28, once the heroine lent her brother two sprites, and memory, program and disk again after the village's street and tower were redrawn, twice. The totals for expansion and disk were worked out from what changed. Update it whenever something that costs a noticeable amount goes in or comes out.

- **Set aside** is kept for something the full game is known to need. Don't use it for anything else.
- **Spare** is free for new things.

| What | Limit | Used | Set aside | Spare |
|---|---|---|---|---|
| [Time](#time), on average | 100% of an update | 48% in the forest, 57 in the village | None since 2026-12-27 | **52%,** or 43 in the village. Moving leaves fill some of it, and give way to anything else |
| [Time](#time), in the busiest updates | Shown on time | None late in 29,600 in the forest, none in 17,508 in the village on 2026-12-28 | None | **None** in the village |
| [Program](#program) | 172 KB | 136 KB | None | **36 KB** |
| [Chip RAM](#chip-ram) | 512 KB | 463 KB in the forest, 470 in the village | 12 KB: 2 for sound, 10 for loading | **37 KB**, or 30 in the village |
| [Expansion](#expansion) | 512 KB | 501 KB | None | **11 KB** |
| [Disk](#disk) | 880 KB | 540 KB, with two stages | About 190 KB for the tower and the rest of the village, as an estimate | **About 151 KB**, before her wounded versions |
| [Sprites](#sprites) | 8 | 8 | None | **None** on the same lines. Two of the heroine's six go to her brother whenever she can spare them |
| [Front layer's colours](#colours) | 7 | 7 | 3 of them are for each stage to choose | **None** |

**In short: the village's busiest updates are full, and chip RAM and the expansion are getting short.** The disk has room, if the other stages are like this one. Anything that runs in every update makes more of them late. New pictures cost memory and disk, but next to no time.

**What a picture costs,** roughly:

| Picture | Memory |
|---|---|
| Heroine, both ways | 1.4 KB of expansion |
| Her brother, both ways | 1.8 KB of expansion, 0.5 of it for the sprites she lends him |
| Beast | 1.2 KB of chip RAM and 0.5 KB of expansion. What was set aside for it is used up |

## Held back

Savings that could be made if something runs out. None is in the game yet.

| Saving | Gives | Cost |
|---|---|---|
| A picture 304 pixels wide | About 2% of an update, as an estimate | A narrower picture. Not tried |
| Move the stage forward on the disk | About 40 KB of disk | The program could then only grow by about 12 KB |

## Time

One update is 1/30 of a second, or about 239,000 cycles. This is the demo of each stage, once through (1,889 updates). None was late, and nothing was drawn too late:

| Job | Forest, average | Worst | Village, average | Worst |
|---|---|---|---|---|
| Switching between jobs. Until 2026-12-27 this also held an AI stand-in, 20,000 cycles in the forest and 10,000 in the village, a guess at what the beast's thinking would need | 0.6% | 3.1% | 0.6% | 3.3% |
| Copper list: scrolling, colours, sky, hearts, and the sprites of the beast and brother. In the village also the smoke, the embers and the river | 8.3% | 18.9% | 21.1% | 30.7% |
| Erasing the beast, brother and small things | 8.7% | 22.6% | 7.0% | 20.5% |
| Heroine: reading the stick, moving her, copying her pose and placing her, and the sprites she lends her brother | 9.5% | 18.2% | 11.2% | 20.2% |
| New scenery | 5.6% | 35.5% | 5.4% | 29.2% |
| Drawing the beast, brother and small things | 3.9% | 18.4% | 1.9% | 14.9% |
| Beast's pose | 2.3% | 10.4% | 2.4% | 11.9% |
| Brother's pose | 2.2% | 7.0% | 1.9% | 10.0% |
| Logic and controls, with what the beast and her brother do | 6.0% | 13.0% | 6.6% | 12.3% |
| **Total** | **47.2%** | **86.7%** | **58.1%** | **100.2%** |

**The gliding camera costs nothing on balance,** measured on 2026-12-31 in the demo of each stage. The gliding took 0.9% of an update at first, and about 0.4 once it skipped its sums whenever nothing needs smoothing. Time saved elsewhere in the camera makes up for the rest: the forest went from 30.07% to 29.98, and the village from 40.67 to 40.66.

**Lending two of her sprites to her brother takes 1.2 to 1.5% of an update,** and 3% in the longest one. Showing her with four sprites instead of six takes 0.2%. In three long runs by the test player in the village, 14 of 21,100 updates were late, against 10 of 21,600 without the lending. The forest's figures are from 2026-12-27, and the village's from 2026-12-28. The new brother of 2026-12-31 changed nothing: the demo takes 42.0% of an update in the forest and 52.3% in the village, within 0.1 of before.

**What the crossing costs,** measured on 2026-12-28 against the long background that it replaced: the village's demo went from 51.6% of an update to 58.1, and games by the test player from about 61 to 66. Most of it is because the screen has six bitplanes from line 111 down instead of only near the houses, which slows down everything that runs meanwhile. The rest is the copper list, with the smoke, and the river. In three long runs by the test player, none of 17,508 updates was late, and 2 were drawn too late. With earlier versions of the same day it was none or one.

**Moving leaves now count as waiting,** as they only use time that is left over. Until 2026-12-26 they were part of the new scenery, and made the totals about 10% bigger in the forest.

**What the crossing saves in 4 colours,** measured on 2026-12-30 in the village's demo, with the same build otherwise:

| Changes along the lines | Average | Busiest update | Pixels of the picture that are clearly different | Chip RAM |
|---|---|---|---|---|
| None, with a third bitplane | 60.3% | 105.2% | None | 477.5 KB |
| 0 | 53.8% | 100.2% | 3.7% | 475.1 |
| 79 | 55.5% | 100.6% | 1.6% | 476.1 |
| 135 | 56.4% | 101.7% | 1.0% | 476.6 |
| **143,** in the game, with the red windows and fires counting for more | **56.5%** | **101.1%** | **1.1%** | **476.7** |
| 176 | 56.9% | 101.4% | 0.8% | 477.0 |
| 270 | 57.8% | 102.1% | 0.4% | 477.9 |
| 322 | 58.2% | 102.3% | 0.4% | 478.4 |

No update was late in any of them. The rows with 79, 270 and 322 are from runs that were stopped a little before the end.

**What the village's long background cost on 2026-12-27,** before the crossing took its place, measured by leaving out one part at a time: 2.6% on average for the third bitplane with its 7 colours, 1.9 for the glow of the embers before it was made cheaper, 1.1 for the street's colours moving with the ground, and 0.7 for the columns drawn as she runs. Together they made 2 to 7 updates of the demo late. What can wait now does in long updates. Then what was set aside for the beast's thinking was released in both stages, as its moves are built. In whole games by the test player in the village, 14 of 29,300 updates were late, against 20 of 22,000 with 5,000 cycles still set aside. About one in each game is where the [tiles change over](8-technical.md#more-tiles-than-the-map-can-number), in the square.

**What the optimization round of 2026-12-26 saved,** counted the same way before and after:

| | Before | After |
|---|---|---|
| Forest, average | 68.7% | 56.8% |
| Village, average | 69.9% | 63.2% |
| Forest, 6 games by the test player | 6 late of 28,600 | None of 29,600 |
| Village, 6 games by the test player | 68 late of 21,600 | 8 of 21,700 |
| Program | 136,392 bytes | 117,936 |

- **Poses that don't change aren't prepared again,** and the beast and her brother aren't drawn again if they look just the same in the same place.
- **Copying, the timer, starting the blitter and finding the section of the stage** are quicker.
- **Three compiler settings** (`LEAN` in the Makefile) made the program smaller, and no slower.

Music and sound interrupt all of these, so their time is spread over them. **Adding a sound effect to the drums takes 2.6% of an update** while it plays.

The worst of each job comes in different updates, so they don't add up to the total. An update can take more than 100% and still be shown on time, because some of the drawing goes on after its picture starts to show, just ahead of the beam.

**How much more would fit?** On 2026-12-24, in the forest, before the optimization round and with moving leaves counted, the AI stand-in was made bigger:

| Cycles for the beast's thinking | Demo, average | Late, of 1,889 | Three whole games, late of 22,766 |
|---|---|---|---|
| **20,000, as set aside** | **79.9%** | **0** | **0** |
| 30,000 | 83.5% | 0 | 0 |
| 35,000 | 85.2% | 0 | Not run |
| 40,000 | 86.8% | 1 | 10 |

So then about 10,000 cycles could be added to every update before any more were late. It should be more now, but has not been measured again. Before the fight at the cave, 50,000 made 7 late in the demo, and 60,000 made 32. A late one shows the picture before it for 1/30 of a second longer.

The beast stays away from the start of the demo, while she pulls her brother up, which makes the average look about 2% better than before.

What switching one thing off saves, measured before her brother was redrawn:

| Switched off | Average | Worst update |
|---|---|---|
| Beast and brother | 16.3% | 19% |
| AI stand-in | 13.5% | 14% |
| Fog, since taken out | 1.8% | 4 to 5% |
| Music | 0.9% | 3% |

- **The averages look smaller than they are,** because the moving leaves, still counted then, used up some of any time that was freed. Without the fog, the copper list and the AI stand-in take 3.6% less, and the leaves took back 2%.
- **The beast's and brother's sprites, with the sun drawn by the copper,** added 1.6% to the average.

**Drawing the beast and brother with less waste,** on 2026-12-30: her brother is stored as he is drawn, a figure cut off at the left edge is no longer drawn again in every update, and arrows and sticks that aren't there are left out. In the same 8,000 updates of games by the test player:

| | Before | After |
|---|---|---|
| Forest, average | 48.3% | 45.4% |
| Forest, longest 1% | 82.9% | 78.0% |
| Village, average | 64.4% | 61.4% |
| Village, longest 1% | 98.4% | 93.7% |
| Village, updates over 90% | 181 | 80 |
| Chip RAM | | 2.4 KB less |

**The same evening, three smaller things** took one test game in each stage from 61.4% to 58.9 in the village, and from 44.3 to 41.9 in the forest:

- **Only waiting is timed,** not every job, unless the timing bars are on. This is most of it.
- **The list of blits is skipped** when nothing at all has changed, and arrows that aren't in the air are left out sooner.
- **The blitter is set up once** for all the lines of the beast's or the brother's sprite.

The table of jobs above is from before all of this. To make a new one, every job has to be timed, with `cfg.bars` at 2. [The investigation](research/drawing-the-figures.md) has the details, and what else was tried.

## Program

**152,660 bytes, of 176,128 at most,** on 2026-12-31, of which the new brother added about 1 KB. It was 145,540 on 2026-12-30, with the reworked beast, the fight at the stable and the racing skull. Taking out the falling lamps and the steering of arrows saved 0.8 KB, and the fog under the skull took 2.7. The village's doors, gate fight and new moves took 11.9 KB of it, and its slopes, the glow and the long background about 4. The crossing, in place of that background, is 1.8 KB shorter. It has the code of both stages. Each stage's tables, 17 KB for the forest with its grass and about 17 for the village with its background, are loaded with its art. The title, credits and loading screen take 2.6 KB of it. The title's picture is on the disk, 14.6 KB packed, and is only in memory while it is shown. The boot block loads it in one piece at `0x54000`, below its own stack, so this is the limit on new code. Its tables count too. The lines of the beast's, her brother's and the flame's sprites used to be part of it, and are now loaded from the disk with the stage. It has only been tried in the emulator, with Kickstart 1.2, 1.3, 2 and 3.1. The boot block itself is 458 bytes, of 1,024 at most, with the [check for the wrong kind of Amiga](8-technical.md#the-wrong-kind-of-amiga).

The limit was 159,744 until it was loaded 16 KB lower. The stage begins 11 KB further along the disk too, to make room (`STAGE_SECTOR` in `load.h`, and `tools/disk.py`).

## Chip RAM

| Contents | KB |
|---|---|
| Music samples | 86 |
| Sound effects, 21 of them. The beast's shriek is 13 | 73 |
| Scenery tiles (653) | 62 |
| Back layer | 45 |
| Front layer | 33 |
| Copper lists | 23 |
| Poses in use, and the scenery behind the figures. The heroine's take 0.7 less since her wide poses fit in four sprites, and her brother's 2.4 less since he isn't turned round in the game | 16 |
| Grass | 20 |
| Beast, and what it throws: 59 pictures. The 12 that only the village needs, 6.8 KB, and the fog there, 5.0, are not loaded here since 2026-12-30. Two sprites draw a part of it, so there is less of it for the blitter | 63 |
| Arrow, masks for the shards and the whirl, and the scenery behind small things | 12 |
| Splinters, sparks and the star of a parry | 12 |
| Colour tables, beast's and brother's sprites, start of memory | 4 |
| The torch flame: 24 pictures, each upright and leaning both ways | 7 |
| Her brother's colours, put together with her sprites, and the two she lends him: one of each for each copper list | 5 |
| Not listed one by one | 5 |
| **Used** | **463** |
| Set aside for music and sounds, up to 160 KB | 2 |
| Set aside for loading, which needs 13 KB as built now | 10 |
| **Spare** | **35** |

This is the forest. **The village uses about 470 KB,** measured on 2026-12-30: it has [more tiles](8-technical.md#more-tiles-than-the-map-can-number) (1,054, 99 KB, with the tower packed among them), less of the back layer (9 KB), no grass, no whirl and no sound of brambles, but 15 KB of smoke, 4 for the plumes' own strips, and longer copper lists. The crossing saved 8 KB. Before that it was 501 KB until the picture was made 16 lines shorter, which saved 2 KB, and the flame moved into a gap in memory, which saved 7.

**There is almost no room left for more sound.** A new effect or longer music has to come out of what is spare. The loading screen takes 5 KB more, only while loading, and the game uses all of that memory afterwards. While loading, the beast is unpacked before the scenery, as the stage no longer fitted the other way round. That left about 47 KB free, before the loading screen, at the tightest moment. The 12 KB of tables for unpacking the sound are needed earlier, when far more is free.

## Expansion

| Contents | KB |
|---|---|
| Heroine, facing both ways. All of her 133 frames are stored 32 pixels wide, except the 18 of the crawl and the fall, which are 48 | 176 |
| Program, with its tables | 136 |
| The stage's tables. The village's have its background in them, 9 KB | 20 |
| Lines of the beast's sprite, her brother's and the flame's | 40 |
| What her sprites draw of her brother: 5 pictures for each way he faces | 4 |
| What the two sprites she lends him show: 45 pictures for each way he faces | 24 |
| Working data, with 9 for the village's sky | 25 |
| Brother, 45 pictures for each way he faces, as the sun is always on the right. He was redrawn at 39 pixels on 2026-12-31, with 3 pictures more in the same room | 40 |
| Music score and map. The score has room for the longer of the two, the forest's 4 KB | 10 |
| The drums at half loudness, to mix with | 21 |
| Not listed one by one | 5 |
| **Used** | **501** |
| **Spare** | **11** |

**The linker counts 11 KB spare** on 2026-12-30, after the fog under the skull. Its pictures are in chip RAM, as they would have left only 4.

**Builds with the test player need 1 MB of expansion** in the emulator, since 2026-12-28. The program for testing no longer fits in 512 KB, and only the emulator is used for it.

**The game only runs from the disk.** Started as a program, AmigaDOS takes some of the expansion for itself, and about 458 KB was the most that fitted. Since 2026-12-27, F5 in VS Code starts the disk image instead, so that limit no longer matters.

## Disk

| Contents | KB packed | Another stage |
|---|---|---|
| Boot block and program, with room to grow by 36 KB | 176 | Shared |
| Hints for the loading screen, with their own copies of her pictures, and the credits. It was 8.7 before the village got a second one, about the parry, on 2026-12-31 | 11.2 | Shared |
| The title's picture. It was left out here before | 14 | Shared |
| Heroine, facing both ways. It was 48 before her left side got its own light on 2026-12-31 | 60 | Shared |
| What her sprites draw of her brother | 1 | Shared |
| What the sprites she lends him show | 11 | Shared |
| Sound effects | 47 | Shared |
| Music samples that the stages share | 55 | Shared |
| The forest's own: tiles 27, back layer 9, tables 5, map 1 | 43 | |
| The village's own: tiles 47, tables with the background 7, map 2 | 56 | |
| Beast and brother | 40 | 40, as their wounds change |
| Lines of their sprites | 13 | 13 |
| Each stage's own music: its score and one sample. The forest's is 6, the village's 8 | 14 | 8 |
| **Used, with two stages** | **540** | |
| Set aside for the tower, if it is like the forest | 143 | |
| Set aside for the village's versions of the beast and brother | 46 | |
| **Spare** | **154** | |

**Her wounded versions come out of what is spare.** There are three more of her: leg, arm, and both. Complete sets would take about 60 KB each, 180 in all. It should be much less, as most of her pictures stay the same.

**With the four stages planned at first, it was 83 KB too much until 2026-12-25,** when the art got [ZX5 and better preparation](8-technical.md#packing-the-art), and the sound [a packer of its own](../prototype/sound/README.md).

**More room can be made.** The program is 36 KB shorter than the space kept for it. Moving the stage up to 12 KB behind it would free about 40 KB. Storing the poses that don't change with a wound only once would free more. Neither is done.

**What is set aside is an estimate,** and the tower may well need more. It also has to have about as much art and sound as the forest, that packs as well. It counts on the shared parts being stored only once, so the effects would have to be packed apart from the forest's music. They are packed together now, and would be slightly smaller apart.

**The village's music cost far less than the 60 KB set aside for it,** as it shares all its samples with the forest's but one. That one, the bell, takes the place in chip RAM of the forest's plucked string, so it costs none.

**Before, the lines of the sprites were left out of a stage's share,** as they were in the program. If only some of their pictures change with a wound, each stage takes less than this.

## Sprites

| Sprites | Sky | Where the figures are | Below the grass |
|---|---|---|---|
| 0 to 5 | Heroine, wherever she is | Heroine. While she lies there, her brother as well, above her. 4 and 5 are the front of the fog under the racing skull | Her life: 4 of them draw a heart each |
| 6 | Stars, half the moon | Torch flame, then the brother's shirt. Where he needs neither, the beast's second sprite, beside the first. Then the back of the fog | Can't be used while scrolling, without the copper's help |
| 7 | Moon | Beast's skull and horns, then the light on the arm and leg. Then the back of the fog | The same |

## Colours

| Where | Fixed | The stage's own |
|---|---|---|
| Front layer, 7 | Near-black `101`, tan `b85`, purple `325`, brown `642` | 3, and the copper can change them on the way down |
| Back layer, 3, and sky | None | All, changed on the way down |
| Heroine, 15 | All. The last three are also the beast's and brother's sprites: orange `f51`, gold `eb6`, cream `fec`. The fog under the racing skull borrows those and her red, light and linen, from its top down | None |

## How to measure again

The game counts all of this itself. Press F1 for the demo, then Esc for the results page. To see how much more would fit, raise the fifth number of `cfg` in `main.c`, now 0, which uses up time in units of 40 cycles. For the memory, add up the sizes given to `chip()` in [`main.c`](../prototype/step2/src/main.c). `make` prints the packed sizes when it packs.
