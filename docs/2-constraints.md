# 2. Constraints

The limits that shape the design. The facts are fixed; the targets are ours to choose.

**Target machine:** Amiga 500, OCS, with the 512 KB expansion (1 MB in total).

## Hardware facts

| Area | Limit | What it means for design |
|---|---|---|
| Processor | 68000 at about 7 MHz | Limits how many things can move and think at once |
| Memory | 512 KB chip RAM plus the 512 KB expansion | Graphics and sound being shown or played must sit in the 512 KB of chip RAM. The expansion can hold everything else, and data waiting to be used, but it is no faster |
| Screen | Typically 320×256 (PAL) or 320×200 (NTSC) in low resolution | Sets how far the player can see, and the size of characters |
| Colours | Normally up to 32 on screen, from a palette of 4096 | Palettes must be planned per scene; they can be changed partway down the screen |
| Extra colour modes | 64 colours (the second 32 are half-bright copies), or HAM with all 4096 | HAM is hard to animate, so it mainly suits still images |
| Layered scrolling | Two independent layers, with 7 colours plus transparent on the front one and 8 on the back | Parallax costs colour |
| Hardware sprites | 8, each 16 pixels wide with 3 colours; pairs combine for 15 colours | Cheap for a few small objects; larger or more numerous objects cost drawing time |
| Sound | 4 sample channels, 2 fixed left and 2 fixed right | Music and effects compete for channels |
| Storage | 880 KB per floppy disk | Limits total content; loading pauses are part of the pacing |
| Controls | Digital joystick, normally one fire button; keyboard and mouse | Every core action must fit a stick and one button, or justify more |

## Targets

- **Region:** NTSC.
- **Smoothness:** 30 updates a second.
- **Picture:** 312×224, in the middle of the screen.
- **Disks:** one, if the three stages fit as [estimated](costs.md#disk). Otherwise two, with one swap. No hard drive install for now.
- **Saving:** none, passwords, or save to disk? *(Proposed: none, if a run fits in one sitting.)*
- **Authenticity:** must it feel possible for its era, or just run on the hardware?

## Where this design pushes the limits

- **Three moving figures, deep parallax and fluid motion all compete** for the same drawing time and colours. The player, the beast and the companion can all be on screen together, often close to each other. This is the biggest risk in the project.
- **Keep every figure compact.** A figure is drawn as a rectangle, empty space included, so anything thin that sticks out is expensive. The beast has no tail for this reason, and its horns sweep back over its body instead of sticking out. This applies to every pose, not just standing.
- **If it doesn't all fit,** what to cut is decided from the prototype's measurements. Fluid motion is never cut. See [Technical](8-technical.md) for how it is meant to fit.
- **The companion's condition is known before a stage loads,** so only one version of them has to be in memory.
- **Having one opponent helps.** Memory that would go on many enemies can go on one well-animated beast.
- **Wounds multiply artwork.** Drawing every combination of wounds isn't realistic, so most need to show through movement or a small detail.
- **Each stage loads its own artwork,** so only the beast's current condition has to be in memory, and it can look and move differently each time. The player's wounds are also known by then, so only the animations they need have to be loaded.
- **All of it still has to fit on the disk,** so three beasts cost disk space even though they don't cost memory.
- **Stages built from repeating sections suit the machine.** A small set of scenery pieces can make a long stage.
- **The scene between stages can cover the loading,** if its still and sound are small enough to load first.
