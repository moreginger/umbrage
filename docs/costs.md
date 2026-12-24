# Costs

Where the time, memory, disk space, sprites and colours go in [prototype step 2](../prototype/step2/README.md). **Measured on 2026-12-24,** in the emulator, not on a real Amiga. Update it whenever something that costs a noticeable amount goes in or comes out.

- **Set aside** is kept for something the full game is known to need. Don't use it for anything else.
- **Spare** is free for new things.

| What | Limit | Used | Set aside | Spare |
|---|---|---|---|---|
| [Time](#time), on average | 100% of an update | 57% | 12% for the beast's thinking | **31%.** Moving leaves fill about 10% of it, and give way to anything else |
| [Time](#time), in the busiest updates | Shown on time | About 1 in 10,000 is late, at the cave or when a whirl is about | 20,000 cycles for the beast's thinking | **None** |
| [Program](#program) | 172 KB | 131 KB | None | **41 KB** |
| [Chip RAM](#chip-ram) | 512 KB | 442 KB | 44 KB: 19 for the beast's poses, 15 for sound, 10 for loading | **26 KB** |
| [Expansion](#expansion) | 512 KB | 440 KB | None | **72 KB** |
| [Disk](#disk) | 880 KB | 445 KB, with one stage | About 465 KB for three more stages, as an estimate | **None:** about 30 KB too much, or 2 KB spare after moving the stage up behind the shorter program |
| [Sprites](#sprites) | 8 | 8 | None | **None** on the same lines |
| [Front layer's colours](#colours) | 7 | 7 | 3 of them are for each stage to choose | **None** |

**In short: memory has room, but the busiest updates and the disk don't.** Anything that runs in every update makes more of them late. The program has 41 KB left.

## Held back

Savings that could be made if something runs out. None is in the game yet.

| Saving | Gives | Cost |
|---|---|---|
| A picture 304 pixels wide | About 2% of an update, as an estimate | A narrower picture. Not tried |
| No moving leaves | About 10% on average, but nothing in the busiest updates, where they already stop | Stiller trees |

## Time

One update is 1/30 of a second, or about 239,000 cycles. The demo, once through (1,889 updates, none late). In 48 games played by the test player, with the long fight at the cave, the worst update took 128%, and 21 of 210,864 were late. Nearly all of those had a whirl on screen with arrows, or a lunge. Before the whirl and the lunges, none was:

| Job | Average | Worst |
|---|---|---|
| **Set aside:** the AI stand-in, a guess at what the beast's thinking will need. Halved on 2026-12-23, to 20,000 cycles | 11.7% | 17.1% |
| Copper list: scrolling, colours, sky, hearts, and the sprites of the beast and brother | 8.1% | 22.6% |
| Erasing the beast, brother and small things | 10.1% | 21.7% |
| Heroine: reading the stick, moving her, copying her pose and placing her | 10.7% | 19.6% |
| New scenery, about 5%, and moving leaves in the time left | 15.9% | 35.0% |
| Drawing the beast, brother and small things | 5.9% | 19.5% |
| Beast's pose | 5.8% | 11.6% |
| Brother's pose | 4.3% | 7.6% |
| Logic and controls, with what the beast and her brother do | 6.0% | 13.4% |
| **Total** | **78.5%** | **103.2%** |

Music and sound interrupt all of these, so their time is spread over them. **Adding a sound effect to the drums takes 2.6% of an update** while it plays.

The worst of each job comes in different updates, so they don't add up to the total. An update can take more than 100% and still be shown on time, because some of the drawing goes on after its picture starts to show, just ahead of the beam.

**How much more would fit?** Earlier the same day, before the last changes to the fight and the brambles, with the AI stand-in made bigger:

| Cycles for the beast's thinking | Demo, average | Late, of 1,889 | Three whole games, late of 22,766 |
|---|---|---|---|
| **20,000, as set aside** | **79.9%** | **0** | **0** |
| 30,000 | 83.5% | 0 | 0 |
| 35,000 | 85.2% | 0 | Not run |
| 40,000 | 86.8% | 1 | 10 |

So then about 10,000 cycles could be added to every update before any more were late. It has not been measured again since the whirl. Before the fight at the cave, 50,000 made 7 late in the demo, and 60,000 made 32. A late one shows the picture before it for 1/30 of a second longer.

The beast stays away from the start of the demo, while she pulls her brother up, which makes the average look about 2% better than before.

What switching one thing off saves, measured before her brother was redrawn:

| Switched off | Average | Worst update |
|---|---|---|
| Beast and brother | 16.3% | 19% |
| AI stand-in | 13.5% | 14% |
| Fog, since taken out | 1.8% | 4 to 5% |
| Music | 0.9% | 3% |

- **The averages look smaller than they are,** because the moving leaves use up some of any time that is freed. Without the fog, the copper list and the AI stand-in take 3.6% less, and the leaves take back 2%.
- **The beast's and brother's sprites, with the sun drawn by the copper,** added 1.6% to the average.

## Program

**133,988 bytes, of 176,128 at most.** The boot block loads it in one piece at `0x54000`, below its own stack, so this is the limit on new code. The lines of the beast's, her brother's and the flame's sprites used to be part of it, and are now loaded from the disk with the stage. It has only been tried in the emulator, with one Kickstart.

The limit was 159,744 until it was loaded 16 KB lower. The stage begins 11 KB further along the disk too, to make room (`STAGE_SECTOR` in `load.h`, and `tools/disk.py`).

## Chip RAM

| Contents | KB |
|---|---|
| Music samples | 86 |
| Sound effects, 20 of them | 60 |
| Scenery tiles (653, of 682 at most) | 62 |
| Back layer | 45 |
| Front layer | 35 |
| Copper lists | 24 |
| Poses in use, and the scenery behind the figures | 18 |
| Grass | 20 |
| Beast, 50 pictures, and what it throws: 8 of a stick and 4 of the whirl | 61 |
| Arrow, masks for the sticks and the whirl, and the scenery behind small things | 15 |
| Splinters, sparks and the star of a parry | 12 |
| Colour tables, beast's and brother's sprites, start of memory | 4 |
| **Used** | **442** |
| Set aside for more poses for the beast, up to 80 KB | 19 |
| Set aside for music and sounds, up to 160 KB | 15 |
| Set aside for loading, which needs 13 KB as built now | 10 |
| **Spare** | **26** |

## Expansion

| Contents | KB |
|---|---|
| Heroine, facing both ways. Most of her 125 frames are stored 32 pixels wide, the rest 48 | 186 |
| Program, with its tables | 131 |
| Lines of the beast's sprite (31), her brother's (11) and the flame's (1) | 43 |
| Working data | 17 |
| Brother, 31 pictures for each way he faces, as the sun is always on the right | 30 |
| Music score and map | 12 |
| The drums at half loudness, to mix with | 21 |
| **Used** | **440** |
| **Spare** | **72** |

## Disk

| Contents | KB packed | Another stage |
|---|---|---|
| Boot block and program, with room to grow by 44 KB | 176 | Shared |
| Heroine, facing both ways | 68 | Shared |
| Sound effects | 45 | Shared |
| Music samples | 65 | 65 at most, less if it shares some |
| Scenery tiles | 30 | 30 |
| Back layer | 9 | 9 |
| Beast and brother | 37 | 37, as their wounds change |
| Lines of their sprites | 10 | 10 |
| Music score and map | 4 | 4 |
| **Used, with one stage** | **445** | |
| Set aside for three more stages like this one, about 155 each | 465 | |
| **Spare** | **None: about 30 too much** | |

**Room can be made.** The program is 44 KB shorter than the space kept for it. Moving the stage up to 12 KB behind it would free 32 KB. Storing the poses that don't change with a wound only once would free more. Neither is done.

**The three more stages are an estimate.** It counts on the shared parts being stored only once, so the effects would have to be packed apart from the forest's music. They are packed together now.

## Sprites

| Sprites | Sky | Where the figures are | Below the grass |
|---|---|---|---|
| 0 to 5 | Heroine, wherever she is | Heroine | Her life: 4 of them draw a heart each |
| 6 | Stars, half the moon | Torch flame, then the brother's shirt | Can't be used while scrolling, without the copper's help |
| 7 | Moon | Beast's skull and horns, then the light on the arm and leg | The same |

## Colours

| Where | Fixed | The stage's own |
|---|---|---|
| Front layer, 7 | Near-black `101`, tan `b85`, purple `325`, brown `642` | 3, and the copper can change them on the way down |
| Back layer, 3, and sky | None | All, changed on the way down |
| Heroine, 15 | All. The last three are also the beast's and brother's sprites: orange `f51`, gold `eb6`, cream `fec` | None |

## How to measure again

The game counts all of this itself. Press F1 for the demo, then Esc for the results page. To see how much more would fit, change the AI stand-in, the fifth number of `cfg` in `main.c`, which is in units of 40 cycles. For the memory, add up the sizes given to `chip()` in [`main.c`](../prototype/step2/src/main.c). `make` prints the packed sizes when it packs.
