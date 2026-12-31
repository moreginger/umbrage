# Prototype step 2

The heroine's movement and weapons, with her [new art](../../docs/7-prototype.md#the-heroines-art). It now has two stages: bring her brother to the shrine, then through the burnt village, with the beast after them both ([the rules](../../docs/3-gameplay.md#winning-and-losing-a-stage)). Measurements are in [Technical](../../docs/8-technical.md#prototype-step-2).

## Run it

Start `umbrage-step2.adf` on an NTSC Amiga 500 with 512 KB of chip RAM, the 512 KB expansion and Kickstart 1.3, real or emulated. F5 in VS Code ("Prototype step 2") builds the disk image if anything has changed, and starts it in the emulator, without breakpoints or the profiler. It needs Microsoft's Python Debugger extension, amiga-debug, and `amiga.rom-paths.A500` set to your Kickstart 1.3 file. It takes over the machine, so reset to leave.

The title comes first, over [its picture](../../art/title/title.py), in turn with the credits, until fire is pressed. Then the stage's art and music load, which takes about 14 seconds, with a hint to look at, and fire starts it. Going on to the other stage takes only about 2 seconds, as what the stages share stays in memory.

The stage starts by itself when it has loaded. Press fire on the last page to go on to the next stage, or to try again if he is lost. After the village it starts again in the forest. **Her hearts are at the bottom left. His torch shows how often he can still drive the beast off.** Use a joystick in port 2, or the arrow keys and the space bar.

| Input | Action |
|---|---|
| Left, right | Run |
| Up, or up and sideways | Jump. Hold it to go higher |
| Down | Duck, and crawl with left or right |
| In the air, towards an edge | Catch it. Hold towards it, or up, to haul herself up. Let go to stop there. Down or away lowers her again, then she drops |
| Down while running | Slide |
| Tap fire | Swipe with the sickle. Left or right turns her first. In the air, chop downwards |
| Press fire just before a blow lands | Parry, against the beast's claws, the shards it throws, or F4. Anything orange can't be parried: its lunges, the whirl and the racing skull |
| Hold fire | Draw the bow. The stick aims. On the ground she stops, in the air the jump carries on |
| Hold down at the edge of a rock or log, with her brother at the foot of it | Pull him up. It goes by itself once it starts. Moving away from him, or a press of fire, lets go |
| Let go of fire after a hold | Shoot |

| Key | Changes |
|---|---|
| F1 | A demo that plays every move by itself, or you |
| F2 | Timing bars, as in step 1 |
| F3 | The beast and her brother, there or not. |
| F4 | Hits her, from the side the beast is on. For testing. She flickers once as she recovers, and can't be hit again for a second |
| F5 | Asks the music for its next part, in the demo. It changes at the end of the four bars being played |
| F6 | Music on or off |
| F7 | Goes to the other stage |
| Esc | Results page |
| F10 | Start again |

**The village is one fixed street,** 17 sections of 256 pixels long: farms, the main street, the road to the tower, and [the fight at its gate](../../docs/3-gameplay.md#stage-2-the-village). How it starts, and the claws in the door at the end, are still to come. It has [its own music](../../music/village/village.py). `make EXTRA=-DSTAGE=1` starts in it.

- **A barn and a house across the way** stop her brother. She goes over the roof, crawls back in under the jammed back door, and walks into the front door to push it open (`BAR_FOR` in `src/village.h`).
- **A grain store and a wagon** can be crawled or slid under.
- **From the last slope to the gate** the beast goes for her brother all the time (`ESCORT`).
- **The street climbs** 32 pixels into the village and 16 up to the tower. `RISES` in [`road.py`](../../art/village/road.py) says where, and `STREET_RUN` what stands along it.
- **The view rises too** when she is on a roof (`RISES` in `src/main.c`).
- **Ledges on the tower and the beam of the burning house** can be walked on, as well as the roofs.
- **At the big gate** her brother winds from inside, and stops while the beast is near it. Any hit turns it on her, and so does standing in its way. If she falls he throws his torch, once, and the gate slips back. The settings are at the top of `src/village.h` (`WIND_FOR`, `SLIPS`, `SIEGE_ON_HER`, `SIEGE_LOOKS`, `SIEGE_AWAY`).
- **The beast has new moves here:** its skull racing along at the gate, which she has to climb away from, a low throw, blows in twos, and a drop from a roof, with straw falling first. It throws shards, but not the whirl. A dive that has to be jumped is built but switched off (`LOW_LUNGES`).

The forest is 12 [sections](../../art/forest/sections-x2.png) that follow each other in a changing order, 12 to a stage, with the gentle slope always first and the shrine always last: branches, gentle slopes, fallen and hollow logs, rocks, a cave, walls and brambles. Each third of the stage has its own, except the cave, which is always the 8th, between two sections with trees. The demo goes through all of them in turn. The beast and her brother walk over the slopes, and pass in front of the scenery.

Her brother limps along at 60 pixels a second, a little slower than the beast walks, and goes ahead of her when the beast is behind. He walks low through tunnels, waits at the foot of rocks and logs until she pulls him up, and falls on his back after a drop of more than 14 pixels or a blow. It takes him about 1.4 seconds to get to his feet after a drop, and 1.7 after a blow, which also throws him back. The beast goes for whichever of them is nearer. If she gets more than 250 pixels from him he stops, an arrow points back to him, and the beast's next visit is to him. When she has no hearts left she falls, out of the tree if she is in one. The beast stands over her, and he comes back at once, steps in between her and the beast, and drives it off with the torch. She can't get up before that, and if the torch is out, the beast takes him. He holds out his arm when he needs a lift.

- **Brambles slow her and her brother down** (`THORN_FAST` in `src/control.h`) until a swipe of the sickle clears them. The beast swipes them away.
- **The beast** walks at half her speed, climbs what is in its way, and leaps to catch up when there is open ground ahead. It flashes orange before a lunge, which can't be parried. If it hangs in the air, duck. A leap ends in a swipe, which can be parried, and goes for where she was when it crouched. In the chase it growls before it shows itself, and roars before it attacks (`NOTICE`, `ARRIVES` and `ROARS_FIRST` in `src/beast.h`). It holds its claws up for a moment before it strikes. From further off it throws shards of wood, which she can parry, duck or jump, and now and then a green and orange whirl, which she can only climb away from or leave to her brother's torch. It is solid, so nobody can walk through it, unless it is running away. It goes straight through brambles. In the demo its blows don't land.
- **The beast answers every blow** with a swipe, and nothing hurts it until then, unless she has just parried. Duck or parry it (`TOUGH`, `ANSWERS`, `LUNGES`, `DUCKED` and `PARRY_REST` in `src/beast.h`).
- **At the cave** her brother hides, and nobody goes on until the beast has taken 14 blows. The view stays near the cave in the meantime, and always shows him. The cave is open at both ends. Nothing the beast throws gets into it. The settings are in `src/rules.h` (`FIGHT_HITS` and the lines around it) and `src/beast.h` (`STUNG`, `AWAY`, `LUNGE_FOR`, `STIR_FOR`, `HURL_FOR`, `LEAP_TOP`, `COIL_FOR`, `OPEN_FOR`).
- **Small allowances:** a jump counts up to 4 updates after leaving a ledge, or 4 before landing. The aim holds for 4 updates after the stick is let go, so letting go of the stick and fire together still shoots where she was aiming.
- **A full charge glints,** and takes two thirds of a second. Letting go sooner still shoots, but slower and not as far. A tap is anything shorter than a sixth of a second (`TAP`).
- **Every blow is seen and heard.** Splinters fly off the beast, a parry throws a white star, and whoever is hurt flashes. Two sounds can play at once. [How it works](../../docs/8-technical.md#sound-effects).
- **The music follows the stage.** In the forest there is one part for each third of it. In the village the tune comes with the fight at the stable, and the closing after the second house across the way (`TUNE_AT` and `BELLS_AT` in `src/journey.h`). In the demo it moves on by itself. [How it works](../../docs/8-technical.md#the-music-player).
- **To change the feel,** edit the settings at the top of `src/control.h`, `src/beast.h` for the beast, or `src/rules.h` for how hard the stage is, and run `make`.

## Build it

As in [step 1](../step1/README.md#build-it). Converting the art takes about a minute, and packing it another. Both only happen when the art or music changes, and only the changed parts are packed again.

| File | Contents |
|---|---|
| `src/control.h` | How she moves and fights, and the demo |
| `src/beast.h` | How the beast moves and fights |
| `src/brother.h` | What her brother does, and how she pulls him up |
| `src/rules.h` | What wins and loses a stage, with its settings |
| `src/journey.h` | The course of a stage: the last blow at its end, and the page after it |
| `src/village.h` | Barred doors, and the settings of the fight at the gate |
| `src/siege.h` | The fight at the gate |
| `src/tower.h` | Unpacks the tower on the way to it, moves its gate, and fades the light to the moon's |
| `src/sky.h` | The village's sky: smoke from what burns in the street, the river crossing, and embers |
| `src/title.h` | The title, the credits and the hints while loading |
| `src/bot.h` | A test player, to measure how hard the stage is. Only in builds made with `EXTRA=-DBOT`, which need 1 MB of expansion in the emulator (`--slow_memory=1024`) |
| `src/main.c` | The engine, cut down from step 1 to its recommended version, with small changes to the drawing order |
| `src/sections.h` | Puts the sections of the stage in order, and the grass on them |
| `src/breeze.h` | Moves the leaves and grass, and redraws brambles and gates when they change |
| `src/pips.h` | Her hearts, drawn in the earth by her own sprites |
| `src/music.h` | Plays the music |
| `src/voices.h` | Plays the sound effects, and mixes them into the drums |
| `src/impact.h` | Splinters, the star of a parry, and the flash of whoever is hurt |
| `src/load.h` | Loads and unpacks what the stages share, once, and then each stage's own tiles, back layer, map and tables, with the [loader](../loader/README.md) and the [sound packer](../sound/README.md) |
| `src/fast.s`, `src/support` | The same as in step 1, plus the switch to our own stack |
| `src/boot.s`, `src/link.ld` | The boot block, which first [checks that the game can run](../../docs/8-technical.md#the-wrong-kind-of-amiga), and where the program goes in memory |
| `tools/convert.py` | Turns the art into Amiga data |
| `tools/order.py` | Which number each colour gets, so that the art packs well. It can also look for a better order: do that after big changes to the art |
| `tools/hints.py` | The loading screen's hints and the words of the credits |
| `tools/accents.py` | Splits the beast and brother between the blitter and their sprites |
| `tools/lend.py` | Shows the heroine's wide poses with four sprites, and chooses what the two she lends her brother show |
| `tools/stage.py` | Packs the art and music |
| `tools/flat.py`, `tools/disk.py` | Make the disk image |
| [`music/build.py`](../../music/build.py) | Makes the music of both stages, and turns it into data for the player |
| [`music/forest`](../../music/forest/forest.py), [`music/village`](../../music/village/village.py) | The two pieces. The instruments are in the forest's |
| [`music/effects`](../../music/effects/effects.py) | Turns the chosen recordings into sound effects. [Sources and licences](../../music/effects/CREDITS.md) |
| [`art/heroine/heroine.py`](../../art/heroine/heroine.py) | Draws the heroine |
| [`art/forest/forest.py`](../../art/forest/forest.py) | Draws the forest, lays out its sections and sets its colours |
| [`art/village`](../../art/village) | The same for the village. `road.py` puts the street together, from the houses in `kit.py`, the burning house and the trees in `tall.py`, the tower in `keep.py`, and the smaller things in `street.py`. `crossing.py` has the picture behind the street, the river, the sky, and where smoke rises. What was traced from Tim's pictures of the tower and the fire is in `traced.npz` |
