# 8. Technical

How the game uses the machine, and why. Items marked *(Proposed)* are suggestions, not yet agreed.

**All costs here are paper estimates** unless they are listed under [What has been checked](#what-has-been-checked). Prototype step 1 exists to replace them with measurements.

A **memory slot** is one turn at the memory. The display, blitter and processor all share them, so slots are the common currency for speed.

## Summary

| Topic | Choice |
|---|---|
| Target | NTSC, 30 updates a second, 320×240, two disks |
| Display | Dual playfield: 7-colour front layer, 3-colour back layer, sky and back colours changed by the copper |
| Figures | Heroine and torch flame are sprites. Beast, brother, arrow and stones are blitted |
| Scrolling | Mostly one direction per stage, with a small drift the other way |
| To try | Flipping figures while playing, and drawing on a single screen |
| Sound | Three channels for music, one for effects and an echo |
| Tools | C with 68000 assembly, amiga-debug for VS Code, tested on an emulator for now |

## Display

![Dithered dual playfield](../art/placeholder/dual-still.png)

The chosen look is the lower picture, E. See it [scrolling](../art/placeholder/dual-scroll.gif).

| Part | Bitplanes | Colours |
|---|---|---|
| Front layer: scenery, beast, brother, small objects | 3 | 7, plus transparent |
| Back layer: distant scenery | 2 | 3, plus transparent. The copper changes them down the screen |
| Sky | None | One colour per line, set by the copper |
| Heroine | Sprites | 15 of her own |
| Torch flame | Sprite | 3, shared with the heroine's reds and golds |

- **Why dual playfield:** the depth looks far better than one layer, even with fewer colours.
- **7 colours is a hard limit** for the front layer. The hardware allows three bitplanes per layer.
- **Why only 3 colours at the back:** it looks nearly as good as 7 and leaves about 30% more time. No figures are drawn there, so the copper can change its colours freely.
- **Dithering** suggests more colours at no drawing cost. *(Proposed)* Use it on large areas such as hide and bark, and keep faces, hands and other small details solid.
- *(Proposed)* Each stage picks its own 7 front colours. The copper can also change them in areas the figures never reach, such as the canopy and the earth.
- **The top and bottom 8 lines are scenery only,** because TVs may hide them.
- **NTSC makes the art look leaner.** Its pixels are about 6/7 as wide as they are tall, so figures look about 17% taller and thinner than in the first drawings ([comparison](../art/placeholder/ntsc-shape.png)). *(Proposed: accept this.)*

## Figures

| Object | Drawn by | Notes |
|---|---|---|
| Heroine | Sprites 0 to 5, joined in three pairs | Every pose fits in 48 pixels wide, hair and weapon included. Any height |
| Torch flame | Sprite 6 | Placed over the brother's torch |
| Beast, brother | Blitter, front layer | |
| Arrow, stones | Blitter, front layer | Small |

- Sprite 7 is lost while scrolling sideways.
- **The heroine is always in front** of the beast and brother.
- **Changes the art needs:** her slide (52 pixels) and strike (53) must fit in 48, and she must use 15 colours instead of 16.
- **Her hair is drawn into her frames,** not made of separate moving shapes.

### Animation

- The heroine changes pose 15 times a second, and up to 30 for fast actions such as a strike or parry. Every figure's position updates 30 times a second.
- *(Proposed)* Frames to plan for: 40 for the heroine, 36 for the beast, 24 for the brother, each facing one way. The heroine's 40 could be:

| Action | Frames |
|---|---|
| Run | 8 |
| Strike, five directions | 10 |
| Crouch and crawl | 5 |
| Aim, five directions | 5 |
| Jump and fall | 4 |
| Idle, slide, parry, hurt | 2 each |

### Masks

Masks are not stored. Colour 0 is transparent, so combining a frame's three bitplanes gives its mask, and the blitter does that once per new pose.

### Flipping while playing (to try)

Figures are stored facing one way and flipped when needed. The machine has no hardware flip, so this costs time:

| New flipped pose | Share of the worst-case time left |
|---|---|
| Heroine, in one update | 22% |
| Beast, over two updates | 20% of each |
| Brother, over two updates | 9% of each |

- The beast and brother commit to a move one update early, so the flip is ready in time.
- *(Proposed)* When something can't be planned, such as the beast being hit, the old pose holds for one more update.
- *(Proposed)* The beast and brother never flip in the same update.
- Time can be borrowed from the AI while a flip is running.
- **If it's too slow:** store both directions in the expansion and copy frames across. This costs about 130 KB of the expansion, and the stored artwork on disk stays the same.

## Scrolling

| Stage | Scrolls | Small drift |
|---|---|---|
| Forest, village | Sideways | 16 lines up and down, for jumps |
| Tower climb | Up and down | 32 pixels sideways |
| Tower roof | Not at all | |

- **Front layer:** *(Proposed)* sections are maps of 16×16 tiles. Only the strip about to appear is drawn, and the picture wraps around in memory, so a stage can be any length.
- **Back layer:** a repeating picture that scrolls more slowly and needs almost no drawing. *(Proposed)* It can change between the opening, middle and closing sections, to bring the destination into view.
- **The sky stays fixed to the screen.**
- **The village must fit in one screen height,** rooftops included, and the tower is one screen wide.
- *(Proposed)* The camera drifts gently instead of copying every jump, so aiming stays comfortable.

### The copper list

Every line has the same layout: wait, sky colour, then three back colours. The waits and the sky never change. When the back layer moves up or down, the blitter copies its colours from a table covering the full height of the background. Two lists are used in turn, so the copper never reads a half-changed one.

## Drawing on one screen (to try)

The front layer has one copy instead of three. The picture is shown twice per update, and the figures are erased and redrawn after the display has passed them the second time, before it returns.

1. **Prepare:** controls, decisions, flips and masks, new scenery just off screen, and the next copper list.
2. **Draw:** erase and redraw all the blitted figures in one quick burst.

- **What it saves:** about 66 KB of chip RAM.
- **Estimated fit:** the burst needs about 65% of the safe time with the figures near the ground, and 82% with the beast leaping above the brother. Gaps between blits aren't included.
- **The risk:** running late shows as flicker or tearing, where two screens would only show the old picture for longer.
- **Middle step:** one screen plus a clean master copy for erasing. It saves 33 KB and needs about 58% of the safe time.
- **Safe version:** two screens plus the master copy. The program is built in the same two phases, so it can use any of the three.

## Frame budget

Worst case for one update, using the safe version with three copies. About 53,900 slots are free after the picture, sprites, sound and other fixed jobs.

| Job | Slots | Share |
|---|---|---|
| Beast | 7,000 | 13% |
| Brother | 3,300 | 6% |
| Arrow, stones, one spare object | 1,700 | 3% |
| New strip of scenery | 4,300 | 8% |
| Copper changing colours | 4,800 | 9% |
| Updating those colours | 1,400 | 3% |
| **Total** | **22,600** | **42%** |

- The 31,300 slots left are for the processor and for flipping. At best that is about half the processor's full speed, or roughly 125,000 cycles per update.
- **The expansion is no faster than chip RAM.** The processor has to wait for the display and blitter there too.
- What to cut if this doesn't fit is left open until there are measurements.

## Memory

*(Proposed)* Both tables depend on the frame counts above and on first guesses for sound. They assume the game takes over the whole machine.

### Chip RAM (512 KB)

The display, blitter and sound can only use this.

| Contents | KB |
|---|---|
| Front layer, three copies | 99 |
| Music samples | 100 |
| Beast, facing one way | 65 |
| Effect samples | 60 |
| Back layer | 41 |
| Scenery tiles (256) | 24 |
| Copper lists and colour table | 12 |
| Poses in use | 9 |
| Small objects | 4 |
| Other, including disk loading | 10 |
| **Total** | **424, leaving 88** |

- With one copy of the front layer, about 154 KB is left.
- The tower's larger layers need about 15 KB more.

### Expansion (512 KB)

Only the processor can reach it, so it works as a store. Data is copied to chip RAM just before it's needed.

| Contents | KB |
|---|---|
| Program and working data | 70 |
| Heroine, facing one way | 45 |
| Section maps, tables and music score | 30 |
| Brother, facing one way | 19 |
| **Total** | **164, leaving 348** |

*(Proposed)* Uses for the space left: more scenery tiles, long sounds fed in piece by piece, cutscene pictures, and part of the next stage loaded early.

### Disks

- **Two disks, swapped once,** between stages 2 and 3.
- Rough total: 1.8 MB before compression, about 900 to 1,080 KB after. One disk holds 880 KB.

## Sound

- **One channel is reserved for effects.** Music uses the other three.
- **Parts are mixed into single samples beforehand,** such as chords, drums with bass, and echoes. This costs no processor time, and short loops can be cut from generated music.
- **The effects channel plays a quiet echo of the tune** when no effect needs it. An effect interrupts only the echo, never the tune. It needs no extra samples.
- **No echo inside the drum channel.** It was tried at several strengths, and the plain drums sounded best.
- **To try: mix effects into the drum channel,** so the tune's echo is never interrupted. Effects would start up to one update later. It only works if every drum is stored at the same rate and never changes pitch, as the current drums are. Estimated at 3 to 5% of each update and about 4 KB of chip RAM, not yet measured.
- **Effects play at slightly different speeds each time,** for variety. That is free on their own channel. Mixed into the drums, it costs more processor time.
- *(Proposed)* Long loops are fed in from the expansion, at about 1% of the processor's worst-case time per channel.
- *(Proposed)* When two effects clash, the more useful one wins: the beast's warnings, then hits and parries, then weapons and stones, then footsteps.
- **Efficiency decides the music format,** not which tools can open it.
- **To try:** play it with [Light Speed Player](https://github.com/arnaud-carre/LSPlayer), which turns a MOD into a ready-made list of sound chip commands. Its author measured 0.83 scanlines per tick on average and 2.27 at peak on a PAL A500. At 50 ticks a second, that is about 0.3% of each update. Still to check: that it leaves the effects channel alone.
- *(Proposed)* Prepare the music with [lspx](https://github.com/dansalvato/lspx), which makes files for that player. It accepts full-quality samples and shrinks each one to suit the notes it plays, with an NTSC setting. It is new (version 0.1.3) and can't yet make files that jump between sections, so either that gets added or the sections are handled another way.
- *(Proposed)* Each stage has one set of samples shared by several short sections of music, as *Beast II* and *III* did. Their in-game sets are 57 to 88 KB, within the 100 KB allowed here.
- *(Proposed)* Music is timed by its own timer, not the screen refresh, so it plays at the same speed on NTSC and PAL.

## Tools

| Need | Choice |
|---|---|
| Language | C, with 68000 assembly for flipping, the copper, the blitter and the drawing burst |
| Compiler, debugger, profiler | [amiga-debug](https://github.com/BartmanAbyss/vscode-amiga-debug) extension for VS Code |
| Engine | Our own. *(Proposed)* [ACE](https://github.com/AmigaPorts/ACE) is a useful reference |
| Testing | Emulator for now. A real Amiga 500 may be possible later |

- **The extension can run NTSC programs, but its profiler assumes PAL:** 313 lines and 50 refreshes a second. The cost of single jobs should still be right, but shares of a frame won't be. This is the first thing to test.
- **Timing bars:** the program also changes the border colour while each job runs. This shows its cost in any emulator and on a real machine.
- The emulator needs a Kickstart 1.3 ROM.
- **Emulator only is a risk for the single screen,** which depends on exact timing. Check it on a real machine before relying on it for release.

## Prototype step 1

Three figures moving and overlapping over a scrolling, layered background. This defines step 1 of the [prototype plan](7-prototype.md). The contents and pass marks are *(Proposed)*.

### What it contains

- A test program that starts from a disk image, with placeholder art. It is not a game.
- The display described above, at 320×240 and 30 updates a second, with a forest that repeats.
- The heroine, run left and right with the joystick, with a simple jump to show the drift.
- The beast and brother moving on fixed paths that cross each other and her, with the flame, an arrow and two stones.
- **A worst-case script** that plays the same way every time: everything overlaps, the screen scrolls, and figures turn round often.
- Looping samples on all four channels.
- **A stand-in for the AI:** a loop that uses up an adjustable amount of processor time, starting at 40,000 cycles per update.
- Timing bars, and a count of late updates.

### Order of work

| Part | What | Question it answers |
|---|---|---|
| 1a | A nearly empty NTSC program, with timing bars | Does the profiler work for NTSC, and do the two methods agree? |
| 1b | The full scene in the safe version: three copies, both directions stored | Does the design fit at all? |
| 1c | Flipping while playing | Can we afford it? |
| 1d | One screen plus a master copy, then one screen alone | Does it stay free of flicker? |
| 1e | The same scene scrolling up and down | Will the tower work? |

Each option can be switched on and off, so versions can be compared.

### Not included

Attacks, hits, real AI, linked sections, disk loading, music and final art.

### Art it needs

- A walk for the beast, which has only three poses so far.
- The heroine in 15 colours, in poses no wider than 48 pixels.
- The forest split into 16×16 tiles, in the new colours.

### Passes when

- The worst-case script runs for five minutes in the emulator with no late updates and the AI stand-in running.
- No flicker or tearing is visible.
- Everything fits in memory, with the sound space set aside.

**Result:** a disk image, and the tables in this document with measurements next to the estimates.

## What has been checked

| Fact | Source |
|---|---|
| Blitter speed: a plain copy takes 2 slots a word, a masked draw 4 | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node012A.html?html=true) |
| 226 slots a line, and how they are shared | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node012B.html?html=true) |
| Largest picture on NTSC: 368×241 | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node0085.html?html=true) |
| Scrolling sideways disables sprite 7 | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node0089.html?html=true) |
| The expansion shares the display's memory time | [vAmiga documentation](https://dirkwhoffmann.github.io/vAmiga/docs/References/Configuration/Memory.html) |
| The mask and flip methods give the right pixels | Tested on the beast's three poses, on a PC. Speed not tested |
| The profiler's PAL numbers | Read in the extension's source. Not run |

## Still open

- Is a hard drive install wanted?
- Should the game also run on PAL machines?
- How often do the beast and brother change pose? *(Proposed: 10 to 15 times a second.)*
