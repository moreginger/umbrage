# Costs

Where the time, memory, disk space, sprites and colours go in [prototype step 2](../prototype/step2/README.md). **Measured on 2026-12-24,** and the disk, program, loading and everything about the village on 2026-12-25, in the emulator, not on a real Amiga. Update it whenever something that costs a noticeable amount goes in or comes out.

- **Set aside** is kept for something the full game is known to need. Don't use it for anything else.
- **Spare** is free for new things.

| What | Limit | Used | Set aside | Spare |
|---|---|---|---|---|
| [Time](#time), on average | 100% of an update | 57% | 12% for the beast's thinking | **31%.** Moving leaves fill about 10% of it, and give way to anything else |
| [Time](#time), in the busiest updates | Shown on time | About 1 in 14,000 is late, at the cave or when a whirl is about | 20,000 cycles for the beast's thinking | **None** |
| [Program](#program) | 172 KB | 133 KB | None | **39 KB** |
| [Chip RAM](#chip-ram) | 512 KB | 474 KB in the forest, 433 in the village | 21 KB: 9 for the beast's poses, 2 for sound, 10 for loading | **17 KB**, or 58 in the village |
| [Expansion](#expansion) | 512 KB | 474 KB | None | **38 KB**. It is [too much to start from VS Code](#expansion) |
| [Disk](#disk) | 880 KB | 445 KB, with two stages | About 250 KB for the tower and the rest of the village, as an estimate | **About 185 KB**, before her wounded versions |
| [Sprites](#sprites) | 8 | 8 | None | **None** on the same lines |
| [Front layer's colours](#colours) | 7 | 7 | 3 of them are for each stage to choose | **None** |

**In short: the busiest updates are full, and memory is getting short.** The disk has room, if the other stages are like this one. Anything that runs in every update makes more of them late. New pictures cost memory and disk, but next to no time.

**What a picture costs,** roughly:

| Picture | Memory |
|---|---|
| Heroine, both ways | 1.5 KB of expansion |
| Her brother, both ways | 1.3 KB of expansion |
| Beast | 1.2 KB of chip RAM and 0.5 KB of expansion. About 7 fit in what is set aside for it |

## Held back

Savings that could be made if something runs out. None is in the game yet.

| Saving | Gives | Cost |
|---|---|---|
| A picture 304 pixels wide | About 2% of an update, as an estimate | A narrower picture. Not tried |
| Move the stage forward on the disk | About 22 KB of disk | The program could then only grow by about 12 KB |
| No moving leaves | About 10% on average, but nothing in the busiest updates, where they already stop | Stiller trees |

## Time

One update is 1/30 of a second, or about 239,000 cycles. The demo, once through (1,889 updates, none late). In 48 games played by the test player, with the long fight at the cave, the worst update took 130%, and 13 of 234,344 were late. Before the roar, the swing of the torch, her fall and her sprites for her brother went in, it was 21 of 210,864, so they add nothing that can be measured. Before the whirl and the lunges, none was late:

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

**The village** takes 77.2% on average and 110.0% at worst, in its own demo (1,889 updates). It only has 10,000 cycles set aside for the beast's thinking, half of what the forest has. None was late, but **3 were drawn too late,** by up to 44 lines, when the beast and her brother were on top of each other. A figure can flicker for 1/30 of a second then. The build with only the village in it had none, and was about 1% quicker. The forest is about 1% slower too since the program knows both stages: 79.9%, with none late or drawn late.

| Job, in the village | Average | Worst |
|---|---|---|
| Copper list, with the smoke, the tower and the embers | 17.2% | 30.6% |
| New scenery | 12.5% | 27.6% |
| Heroine | 9.6% | 18.4% |
| Erasing | 7.8% | 22.8% |
| Logic and controls | 7.2% | 15.0% |
| Beast's pose | 6.8% | 12.9% |
| AI stand-in | 6.7% | 12.6% |
| Brother's pose | 5.2% | 13.0% |
| Drawing | 4.2% | 26.6% |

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

**136,392 bytes, of 176,128 at most.** It has the code of both stages. Each stage's tables, 17 KB for the forest with its grass and 5 for the village, are loaded with its art. The title, credits and loading screen take 1.6 KB of it. The boot block loads it in one piece at `0x54000`, below its own stack, so this is the limit on new code. Its tables count too. The lines of the beast's, her brother's and the flame's sprites used to be part of it, and are now loaded from the disk with the stage. It has only been tried in the emulator, with Kickstart 1.2, 1.3, 2 and 3.1. The boot block itself is 458 bytes, of 1,024 at most, with the [check for the wrong kind of Amiga](8-technical.md#the-wrong-kind-of-amiga).

The limit was 159,744 until it was loaded 16 KB lower. The stage begins 11 KB further along the disk too, to make room (`STAGE_SECTOR` in `load.h`, and `tools/disk.py`).

## Chip RAM

| Contents | KB |
|---|---|
| Music samples | 86 |
| Sound effects, 21 of them. The beast's shriek is 13 | 73 |
| Scenery tiles (653, of 682 at most) | 62 |
| Back layer | 45 |
| Front layer | 35 |
| Copper lists | 24 |
| Poses in use, and the scenery behind the figures | 19 |
| Grass | 20 |
| Beast, 56 pictures, and what it throws: 6 of the shards and 4 of the whirl. The roar and standing over her take 8 | 71 |
| Arrow, masks for the shards and the whirl, and the scenery behind small things | 15 |
| Splinters, sparks and the star of a parry | 12 |
| Colour tables, beast's and brother's sprites, start of memory | 4 |
| The torch flame: 24 pictures, each upright and leaning both ways | 7 |
| Her brother's colours, put together with her sprites: one for each copper list | 4 |
| **Used** | **474** |
| Set aside for more poses for the beast, up to 80 KB | 9 |
| Set aside for music and sounds, up to 160 KB | 2 |
| Set aside for loading, which needs 13 KB as built now | 10 |
| **Spare** | **17** |

This is the forest. **The village uses 433 KB:** it has fewer tiles (396, 37 KB), a lower back layer (20 KB) and no grass, but 15 KB of smoke and longer copper lists.

**There is almost no room left for more sound.** A new effect or longer music has to come out of what is spare. The loading screen takes 5 KB more, only while loading, and the game uses all of that memory afterwards. While loading, the beast is unpacked before the scenery, as the stage no longer fitted the other way round. That left about 47 KB free, before the loading screen, at the tightest moment. The 12 KB of tables for unpacking the sound are needed earlier, when far more is free.

## Expansion

| Contents | KB |
|---|---|
| Heroine, facing both ways. Most of her 130 frames are stored 32 pixels wide, the rest 48 | 192 |
| Program, with its tables | 133 |
| The stage's tables. The forest's are the bigger ones | 17 |
| Lines of the beast's sprite, her brother's and the flame's | 35 |
| What her sprites draw of her brother: 5 pictures for each way he faces | 4 |
| Working data, with 5 for the village's sky | 21 |
| Brother, 41 pictures for each way he faces, as the sun is always on the right | 39 |
| Music score and map | 12 |
| The drums at half loudness, to mix with | 21 |
| **Used** | **474** |
| **Spare** | **38** |

**It no longer starts from VS Code,** which was given up on 2026-12-25. AmigaDOS loads the program there, and takes some of the expansion for itself. A build of 458 KB (469,340 bytes, by `size build/a.elf`) starts. One of 460 KB (470,576) didn't: its variables ended up in chip RAM, were overwritten, and it hung while loading. The disk doesn't have this problem.

## Disk

| Contents | KB packed | Another stage |
|---|---|---|
| Boot block and program, with room to grow by 39 KB | 176 | Shared |
| Hints for the loading screen, with their own copies of her pictures, and the credits | 6.5 | Shared |
| Heroine, facing both ways | 46 | Shared |
| What her sprites draw of her brother | 1 | Shared |
| Sound effects | 47 | Shared |
| Music samples | 57 | 57 at most, less if it shares some |
| The forest's own: tiles 27, back layer 9, tables 5, map 1 | 43 | |
| The village's own: tiles 16, back layer 2, tables and map 1 | 20 | |
| Beast and brother | 35 | 35, as their wounds change |
| Lines of their sprites | 11 | 11 |
| Music score | 3 | 3 |
| **Used, with two stages** | **445** | |
| Set aside for the tower, if it is like the forest | 143 | |
| Set aside for the village's own music, and its versions of the beast and brother | 106 | |
| **Spare** | **186** | |

**Her wounded versions come out of what is spare.** There are three more of her: leg, arm, and both. Complete sets would take about 46 KB each, 138 in all. It should be much less, as most of her pictures stay the same.

**With the four stages planned at first, it was 83 KB too much until 2026-12-25,** when the art got [ZX5 and better preparation](8-technical.md#packing-the-art), and the sound [a packer of its own](../prototype/sound/README.md).

**More room can be made.** The program is 39 KB shorter than the space kept for it. Moving the stage up to 12 KB behind it would free about 22 KB. Storing the poses that don't change with a wound only once would free more. Neither is done.

**What is set aside is an estimate,** and the tower may well need more. It also has to have about as much art and sound as the forest, that packs as well. It counts on the shared parts being stored only once, so the effects would have to be packed apart from the forest's music. They are packed together now, and would be slightly smaller apart.

**Before, the lines of the sprites were left out of a stage's share,** as they were in the program. If only some of their pictures change with a wound, each stage takes less than this.

## Sprites

| Sprites | Sky | Where the figures are | Below the grass |
|---|---|---|---|
| 0 to 5 | Heroine, wherever she is | Heroine. While she lies there, her brother as well, above her | Her life: 4 of them draw a heart each |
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
