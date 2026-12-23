# Costs

Where the time, memory, disk space, sprites and colours go in [prototype step 2](../prototype/step2/README.md). **Measured on 2026-12-23,** in the emulator, not on a real Amiga. Update it whenever something that costs a noticeable amount goes in or comes out.

| What | Used | Limit | Left |
|---|---|---|---|
| Time, average | 85 to 90% of an update | 100% | 10% or more, which the leaves partly fill |
| Time, worst update | 111 to 116% | Must still be shown on time | **None.** 2 of 3,089 updates were late |
| Chip RAM | 342 KB, or 454 KB with room set aside for the full game | 512 KB | 57 KB |
| Expansion | 382 KB | 512 KB | 130 KB |
| Art and music on disk, one stage | 206 KB packed, loaded in two parts | What fits on the disk with the other stages | |
| Sprites | All 8 | 8 | None on the same lines |
| Front layer's colours | 7 | 7 | 3 of them are the stage's own |

**The tightest are the worst updates.** A late one shows the picture before it for 1/30 of a second longer.

## Time

One update is 1/30 of a second. The demo, once through (1,892 updates, none late):

| Job | Average | Worst |
|---|---|---|
| AI stand-in: a guess at what the beast's thinking will need | 22.2% | 26.2% |
| Copper list: scrolling, colours, sky, fog, and the sprites of the beast and brother | 10.7% | 21.6% |
| Erasing the beast, brother and small things | 10.5% | 23.2% |
| Heroine: reading the stick, moving her (5.7%), copying her pose (1.9%, at worst 6.7%) and placing her | 9.6% | 17.0% |
| New scenery, and moving leaves in the time left | 12.5% | 32.7% |
| Drawing the beast, brother and small things | 5.2% | 16.1% |
| Beast's pose | 5.7% | 9.4% |
| Brother's pose | 4.2% | 6.9% |
| Logic and controls, with what the beast and her brother do | 4.3% | 7.8% |
| **Total** | **84.8%** | **116.0%** |

The worst of each job comes in different updates, so they don't add up to the total.

The beast stays away from the start of the demo, while she pulls her brother up, which makes the average look about 2% better than before.

What switching one thing off saves, measured before her brother was redrawn:

| Switched off | Average | Worst update |
|---|---|---|
| Beast and brother | 16.3% | 19% |
| AI stand-in | 13.5% | 14% |
| Fog | 1.8% | 4 to 5% |
| Music | 0.9% | 3% |

- **The averages look smaller than they are,** because the moving leaves use up some of any time that is freed. Without the fog, the copper list and the AI stand-in take 3.6% less, and the leaves take back 2%.
- **The beast's and brother's sprites, with the sun drawn by the copper,** added 1.6% to the average.

## Chip RAM

| Contents | KB |
|---|---|
| Music samples | 86 |
| Scenery tiles (678, of 682 at most) | 64 |
| Back layer | 45 |
| Front layer | 35 |
| Copper lists | 22 |
| Poses in use, and the scenery behind the figures | 21 |
| Grass | 20 |
| Beast, 33 pictures | 37 |
| Arrow, stones and other small things | 6 |
| Fog | 5 |
| Colour tables, beast's and brother's sprites, start of memory | 4 |
| **Total** | **342** |
| Set aside: more poses for the beast (to 65 KB), sound (to 160 KB), and 10 KB for loading | 112 |

## Expansion

| Contents | KB |
|---|---|
| Heroine, facing both ways. Most of her 125 frames are stored 32 pixels wide, the rest 48 | 186 |
| Program, with its tables. The beast's sprite takes 22, her brother's 11 | 138 |
| Working data | 17 |
| Brother, 31 pictures for each way he faces, as the sun is always on the right | 30 |
| Music score and map | 12 |
| **Total** | **382** |

## Disk, for one stage

| Contents | KB packed |
|---|---|
| Music samples | 68 |
| Heroine, facing both ways | 68 |
| Scenery tiles | 30 |
| Back layer | 9 |
| Beast and brother | 27 |
| Music score and map | 5 |
| **Total** | **206** |

The program takes another 138 KB, of the 142 KB set aside for it. **That is nearly full:** the stage has to start further along the disk before much more goes in. A disk holds 880 KB.

## Sprites

| Sprites | Sky | Where the figures are | Below the grass |
|---|---|---|---|
| 0 to 5 | Heroine, wherever she is | Heroine | Fog. Likely to be needed for the player's information instead |
| 6 | Stars, half the moon | Torch flame, then the brother's shirt | Can't be used while scrolling, without the copper's help |
| 7 | Moon | Beast's skull and horns, then the light on the arm and leg | The same |

## Colours

| Where | Fixed | The stage's own |
|---|---|---|
| Front layer, 7 | Near-black `101`, tan `b85`, purple `325`, brown `642` | 3, and the copper can change them on the way down |
| Back layer, 3, and sky | None | All, changed on the way down |
| Heroine, 15 | All. The last three are also the beast's and brother's sprites: orange `f84`, gold `eb6`, cream `fec` | None |

## How to measure again

The game counts all of this itself. Press F1 for the demo, then Esc for the results page. For the memory, add up the sizes given to `chip()` in [`main.c`](../prototype/step2/src/main.c). `make` prints the packed sizes when it packs.
