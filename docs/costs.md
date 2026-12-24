# Costs

Where the time, memory, disk space, sprites and colours go in [prototype step 2](../prototype/step2/README.md). **Measured on 2026-12-24,** in the emulator, not on a real Amiga. Update it whenever something that costs a noticeable amount goes in or comes out.

- **Set aside** is kept for something the full game is known to need. Don't use it for anything else.
- **Spare** is free for new things.

| What | Limit | Used | Set aside | Spare |
|---|---|---|---|---|
| [Time](#time), on average | 100% of an update | 57% | 12% for the beast's thinking | **31%.** Moving leaves fill about 10% of it, and give way to anything else |
| [Time](#time), in the busiest updates | Shown on time | | 20,000 cycles for the beast's thinking | **About 10,000 cycles,** or 4% of an update |
| [Program](#program) | 156 KB | 154 KB | None | **2 KB,** the tightest of all. 8 KB more is [held back](#held-back) |
| [Chip RAM](#chip-ram) | 512 KB | 417 KB | 48 KB: 23 for the beast's poses, 15 for sound, 10 for loading | **47 KB** |
| [Expansion](#expansion) | 512 KB | 420 KB | None | **92 KB** |
| [Disk](#disk) | 880 KB | 415 KB, with one stage | About 408 KB for three more stages, as an estimate | **About 55 KB,** for a title, credits and endings |
| [Sprites](#sprites) | 8 | 8 | None | **None** on the same lines |
| [Front layer's colours](#colours) | 7 | 7 | 3 of them are for each stage to choose | **None** |

**In short: memory has room, and the program and the busiest updates don't.** Any new code beyond 2 KB needs the program loaded lower first, and anything that runs in every update has to fit in about 10,000 cycles.

## Held back

Savings that could be made if something runs out. None is in the game yet.

| Saving | Gives | Cost |
|---|---|---|
| Load the program 16 KB lower in memory | 8 KB more program | Two small changes. It has started in the emulator |
| A picture 304 pixels wide | About 2% of an update, as an estimate | A narrower picture. Not tried |
| No moving leaves | About 10% on average, but nothing in the busiest updates, where they already stop | Stiller trees |

## Time

One update is 1/30 of a second, or about 239,000 cycles. The demo, once through (1,897 updates, none late). In 8 games played by the test player, the average was 76 to 79%, the worst 100 to 112%, and none of 39,270 updates was late:

| Job | Average | Worst |
|---|---|---|
| **Set aside:** the AI stand-in, a guess at what the beast's thinking will need. Halved on 2026-12-23, to 20,000 cycles | 11.7% | 17.7% |
| Copper list: scrolling, colours, sky, hearts, and the sprites of the beast and brother | 8.6% | 22.6% |
| Erasing the beast, brother and small things | 11.4% | 20.9% |
| Heroine: reading the stick, moving her, copying her pose and placing her | 10.3% | 20.7% |
| New scenery, about 5%, and moving leaves in the time left | 16.0% | 35.0% |
| Drawing the beast, brother and small things | 6.2% | 18.4% |
| Beast's pose | 5.7% | 11.6% |
| Brother's pose | 4.2% | 7.2% |
| Logic and controls, with what the beast and her brother do | 5.3% | 12.3% |
| **Total** | **79.5%** | **106.2%** |

Music and sound interrupt all of these, so their time is spread over them. **Adding a sound effect to the drums takes 2.6% of an update** while it plays.

The worst of each job comes in different updates, so they don't add up to the total. An update can take more than 100% and still be shown on time, because some of the drawing goes on after its picture starts to show, just ahead of the beam.

**How much more would fit?** The same runs, with the AI stand-in made smaller and bigger:

| Cycles for the beast's thinking | Demo, average | Late, of 1,897 | Two whole games, late of 8,685 |
|---|---|---|---|
| 0 | 70.0% | 0 | 0 |
| **20,000, as set aside** | **79.5%** | **0** | **0** |
| 30,000 | 83.2% | 0 | 0 |
| 35,000 | 84.9% | 0 | Not run |
| 40,000 | 86.5% | 0 | 3 |
| 50,000 | 89.7% | 7 | 18 |
| 60,000 | 93.1% | 32 | Not run |

So about 10,000 cycles can be added to every update before any is late. A late one shows the picture before it for 1/30 of a second longer.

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

**157,932 bytes, of 159,744 at most.** The boot block loads it in one piece, below its own stack, so this is the tightest limit on new code. Its tables count too: the beast's sprite takes 22 KB, and her brother's 11.

Loading it 16 KB lower, at `0x54000`, raises the limit to 167,936 bytes, where the stage begins on the disk. That would leave 10 KB. It needs one number changed in [`boot.s`](../prototype/step2/src/boot.s) and one in `tools/disk.py`.

## Chip RAM

| Contents | KB |
|---|---|
| Music samples | 86 |
| Sound effects, 20 of them | 60 |
| Scenery tiles (678, of 682 at most) | 64 |
| Back layer | 45 |
| Front layer | 35 |
| Copper lists | 24 |
| Poses in use, and the scenery behind the figures | 18 |
| Grass | 20 |
| Beast, 37 pictures | 42 |
| Arrow, the beast's slash, and the scenery behind small things | 7 |
| Splinters, sparks and the star of a parry | 12 |
| Colour tables, beast's and brother's sprites, start of memory | 4 |
| **Used** | **417** |
| Set aside for more poses for the beast, up to 65 KB | 23 |
| Set aside for music and sounds, up to 160 KB | 15 |
| Set aside for loading, which needs 13 KB as built now | 10 |
| **Spare** | **47** |

## Expansion

| Contents | KB |
|---|---|
| Heroine, facing both ways. Most of her 125 frames are stored 32 pixels wide, the rest 48 | 186 |
| Program, with its tables. The beast's sprite takes 22, her brother's 11 | 154 |
| Working data | 17 |
| Brother, 31 pictures for each way he faces, as the sun is always on the right | 30 |
| Music score and map | 12 |
| The drums at half loudness, to mix with | 21 |
| **Used** | **420** |
| **Spare** | **92** |

## Disk

| Contents | KB packed | Another stage |
|---|---|---|
| Boot block and program, with room to grow by 10 KB | 165 | Shared |
| Heroine, facing both ways | 68 | Shared |
| Sound effects | 45 | Shared |
| Music samples | 65 | 65 at most, less if it shares some |
| Scenery tiles | 30 | 30 |
| Back layer | 9 | 9 |
| Beast and brother | 28 | 28, as their wounds change |
| Music score and map | 4 | 4 |
| **Used, with one stage** | **415** | |
| Set aside for three more stages like this one, about 136 each | 408 | |
| **Spare** | **About 55** | |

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
