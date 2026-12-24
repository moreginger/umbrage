# Costs

Where the time, memory, disk space, sprites and colours go in [prototype step 2](../prototype/step2/README.md). **Measured on 2026-12-23,** in the emulator, not on a real Amiga. Update it whenever something that costs a noticeable amount goes in or comes out.

| What | Used | Limit | Left |
|---|---|---|---|
| Time, average | 76 to 80% of an update | 100% | 20% or more, which the leaves partly fill |
| Time, worst update | 100 to 112% | Must still be shown on time | **None,** though none of 39,270 was late in 8 games played by the test player |
| Chip RAM | 417 KB, or 465 KB with room set aside for the full game | 512 KB | 47 KB |
| Expansion | 419 KB | 512 KB | 93 KB |
| Art, music and sounds on disk, one stage | 250 KB packed, loaded in two parts | What fits on the disk with the other stages | |
| Sprites | All 8 | 8 | None on the same lines |
| Front layer's colours | 7 | 7 | 3 of them are the stage's own |

**The tightest are the worst updates.** A late one shows the picture before it for 1/30 of a second longer.

## Time

One update is 1/30 of a second. The demo, once through (1,897 updates, none late). Real games average about the same:

| Job | Average | Worst |
|---|---|---|
| AI stand-in: a guess at what the beast's thinking will need. Halved on 2026-12-23, to 20,000 cycles | 11.7% | 17.7% |
| Copper list: scrolling, colours, sky, hearts, and the sprites of the beast and brother | 8.6% | 22.6% |
| Erasing the beast, brother and small things | 11.4% | 20.9% |
| Heroine: reading the stick, moving her, copying her pose and placing her | 10.3% | 20.7% |
| New scenery, and moving leaves in the time left | 16.0% | 35.0% |
| Drawing the beast, brother and small things | 6.2% | 18.4% |
| Beast's pose | 5.7% | 11.6% |
| Brother's pose | 4.2% | 7.2% |
| Logic and controls, with what the beast and her brother do | 5.3% | 12.3% |
| **Total** | **79.5%** | **106.2%** |

Music and sound interrupt all of these, so their time is spread over them. **Adding a sound effect to the drums takes 2.6% of an update** while it plays.

The worst of each job comes in different updates, so they don't add up to the total.

The beast stays away from the start of the demo, while she pulls her brother up, which makes the average look about 2% better than before.

**The program on the disk is 157,932 bytes, of 159,744 at most.** It is loaded in one piece by the boot block, so that is the tightest limit on new code: 2 KB is left. Loading it 16 KB lower in memory would leave 10 KB, and has started in the emulator.

What switching one thing off saves, measured before her brother was redrawn:

| Switched off | Average | Worst update |
|---|---|---|
| Beast and brother | 16.3% | 19% |
| AI stand-in | 13.5% | 14% |
| Fog, since taken out | 1.8% | 4 to 5% |
| Music | 0.9% | 3% |

- **The averages look smaller than they are,** because the moving leaves use up some of any time that is freed. Without the fog, the copper list and the AI stand-in take 3.6% less, and the leaves take back 2%.
- **The beast's and brother's sprites, with the sun drawn by the copper,** added 1.6% to the average.

## Chip RAM

| Contents | KB |
|---|---|
| Music samples | 86 |
| Sound effects, 20 of them | 60 |
| Scenery tiles (678, of 682 at most) | 64 |
| Back layer | 45 |
| Front layer | 35 |
| Copper lists | 22 |
| Poses in use, and the scenery behind the figures | 21 |
| Grass | 20 |
| Beast, 37 pictures | 42 |
| Arrow, the beast's slash, hearts and other small things | 8 |
| Splinters, sparks and the star of a parry | 13 |
| Colour tables, beast's and brother's sprites, start of memory | 4 |
| **Total** | **417** |
| Set aside: more poses for the beast (to 65 KB), sound (to 160 KB), and 10 KB for loading | 48 |

## Expansion

| Contents | KB |
|---|---|
| Heroine, facing both ways. Most of her 125 frames are stored 32 pixels wide, the rest 48 | 186 |
| Program, with its tables. The beast's sprite takes 22, her brother's 11 | 154 |
| Working data | 17 |
| Brother, 31 pictures for each way he faces, as the sun is always on the right | 30 |
| Music score and map | 12 |
| The drums at half loudness, to mix with | 21 |
| **Total** | **420** |

## Disk, for one stage

| Contents | KB packed |
|---|---|
| Music samples and sound effects | 111 |
| Heroine, facing both ways | 68 |
| Scenery tiles | 30 |
| Back layer | 9 |
| Beast and brother | 29 |
| Music score and map | 5 |
| **Total** | **250** |

The program takes another 154 KB, of the 156 KB there is room for in memory while it loads. **That is nearly full.** A disk holds 880 KB.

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

The game counts all of this itself. Press F1 for the demo, then Esc for the results page. For the memory, add up the sizes given to `chip()` in [`main.c`](../prototype/step2/src/main.c). `make` prints the packed sizes when it packs.
