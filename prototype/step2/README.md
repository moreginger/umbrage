# Prototype step 2

The heroine's movement and weapons, with her [new art](../../docs/7-prototype.md#the-heroines-art). It answers whether she is enjoyable to control. The beast hunts her for part of the time and keeps its distance for the rest. Measurements are in [Technical](../../docs/8-technical.md#prototype-step-2).

## Run it

Start `umbrage-step2.adf` on an NTSC Amiga 500 with 512 KB of chip RAM, the 512 KB expansion and Kickstart 1.3, real or emulated. Or press F5 in VS Code and pick "Prototype step 2" ([setup](../step1/README.md#run-it)). It takes over the machine, so reset to leave.

It loads its art and music from the disk first, which takes about 10 seconds. From VS Code, F5 puts `build/debug.adf` in the drive for this, so run `make` first.

Use a joystick in port 2, or the arrow keys and the space bar.

| Input | Action |
|---|---|
| Left, right | Run |
| Up, or up and sideways | Jump. Hold it to go higher |
| Down | Duck, and crawl with left or right |
| In the air, towards an edge | Catch it. Hold towards it, or up, to haul herself up. Let go to stop there. Down or away lowers her again, then she drops |
| Down while running | Slide |
| Tap fire | Swipe with the sickle. Left or right turns her first. In the air, chop downwards |
| Press fire just before a blow lands | Parry, against the beast's claws, its leap, or F4 |
| Hold fire | Draw the bow. The stick aims. On the ground she stops, in the air the jump carries on |
| Hold down at the edge of a rock or log, with her brother at the foot of it | Pull him up. It goes by itself once it starts. Moving away from him, or a press of fire, lets go |
| Let go of fire after a hold | Shoot |
| Stick just after letting go of fire | Turns the arrow towards the stick. She keeps it on the string for a moment, to give time to move the stick. Holding the stick where she was aiming leaves the arrow alone |

| Key | Changes |
|---|---|
| F1 | A demo that plays every move by itself, or you |
| F2 | Timing bars, as in step 1 |
| F3 | The beast and her brother, there or not. |
| F4 | Hits her, from the side the beast is on. For testing. She flickers once as she recovers, and can't be hit again for a second |
| F5 | Asks the music for its next part. It changes at the end of the four bars being played |
| F6 | Music on or off |
| F7 | The flicker of the torch flame, on or off |
| Esc | Results page |
| F10 | Start again |

The forest is 12 [sections](../../art/forest/sections-x2.png) that follow each other in a changing order for as long as you run: branches, gentle slopes, fallen and hollow logs, rocks, a rock tunnel, walls and brambles. The order follows the music, so F5 changes the scenery to come as well. The demo goes through all of them in turn. The beast and her brother walk over the slopes, and pass in front of the scenery.

Her brother limps after her at 60 pixels a second, a little slower than the beast walks. He crouches through tunnels, waits at the foot of rocks and logs until she pulls him up, and takes about 1.4 seconds to get to his feet after a fall or a blow. The beast goes for whichever of them is nearer. If he is left far behind, he turns up again just out of sight.

- **Brambles block her** until two swipes of the sickle cut them down. Landing on them hurts.
- **The beast** walks at half her speed, climbs what is in its way, and leaps to catch up when there is open ground ahead. It holds its claws up for a moment before it strikes. It goes straight through brambles. In the demo its blows don't land.
- **Small allowances:** a jump counts up to 4 updates after leaving a ledge, or 4 before landing. The aim holds for 4 updates after the stick is let go, so letting go of the stick and fire together still shoots where she was aiming.
- **A full charge glints,** and takes two thirds of a second. Letting go sooner still shoots, but slower and not as far. A tap is anything shorter than a sixth of a second (`TAP`).
- **The music moves through its three parts by itself** for now, as there is no fight to follow yet: about 22 seconds of opening, then 36 of middle and 36 of closing. [How it works](../../docs/8-technical.md#the-music-player).
- **To change the feel,** edit the settings at the top of `src/control.h`, or `src/beast.h` for the beast, and run `make`.

## Build it

As in [step 1](../step1/README.md#build-it). Converting the art takes about a minute, and packing it can take two more. Both only happen when the art or music changes, and only the changed parts are packed again.

| File | Contents |
|---|---|
| `src/control.h` | How she moves and fights, and the demo |
| `src/beast.h` | How the beast moves and fights |
| `src/brother.h` | What her brother does, and how she pulls him up |
| `src/main.c` | The engine, cut down from step 1 to its recommended version, with small changes to the drawing order |
| `src/sections.h` | Puts the sections of the stage in order, and the grass on them |
| `src/breeze.h` | Moves the leaves and grass, and redraws brambles when they are cut |
| `src/fog.h` | The fog inside the earth, drawn by the heroine's sprites |
| `src/music.h` | Plays the music |
| `src/load.h` | Loads and unpacks the art and music, with the [loader](../loader/README.md) |
| `src/fast.s`, `src/support` | The same as in step 1, plus the switch to our own stack |
| `src/boot.s`, `src/link.ld` | The boot block, and where the program goes in memory |
| `tools/convert.py` | Turns the art into Amiga data |
| `tools/accents.py` | Splits the beast and brother between the blitter and their sprites |
| `tools/stage.py` | Packs the art and music |
| `tools/flat.py`, `tools/disk.py` | Make the disk image |
| [`music/forest`](../../music/forest/forest.py) | Writes the forest music, and turns it into data for the player |
| [`art/heroine/heroine.py`](../../art/heroine/heroine.py) | Draws the heroine |
| [`art/forest/forest.py`](../../art/forest/forest.py) | Draws the forest, lays out its sections and sets its colours |
