# Prototype step 1

Three figures moving and overlapping over a scrolling, layered background. It answers whether the [design](../../docs/8-technical.md) fits the machine. It is a measuring tool, not a game. The results are in [Technical](../../docs/8-technical.md#prototype-step-1).

## Run it

Start `umbrage-step1.adf` on an NTSC Amiga 500 with 512 KB of chip RAM, the 512 KB expansion and Kickstart 1.3, real or emulated. It takes over the machine, so reset to leave. After five minutes it shows its results page.

**From VS Code**, with the amiga-debug extension and Microsoft's C/C++ extension (on Linux, amiga-debug doesn't start its emulator without it). On Linux it also needs the SDL2_ttf library (`libsdl2-ttf-2.0-0` on Debian and Ubuntu). Set `amiga.rom-paths.A500` in the settings to your Kickstart 1.3 file, open this repository's folder, and press F5 to run "Prototype step 1". This starts `build/a.exe` rather than the disk image, but it is the same program. Run `make` first if `build` is missing.

| Key | Changes |
|---|---|
| F1 | Worst-case script, or walk with a joystick in port 2 (up jumps) |
| F2 | Timing bars: the sky turns the colour of the job being done |
| F3 | How figures face left (below) |
| F4 | Two screens and a master copy, one screen and a master copy, or one screen alone |
| F5 | Forest, or tower |
| F6 | A new pose for the beast and brother every two, three or four updates (15, 10 or 7.5 a second) |
| Esc | Results page |
| F10 | Start again |

F3 goes through six versions, in this order:

| Version | Where the left-facing art comes from |
|---|---|
| Half flipped (starts here) | The heroine's is stored in the expansion. The beast and brother are flipped while playing, from art stored half flipped |
| Stored | All stored, the beast's in chip RAM |
| Processor | All flipped while playing, by the processor |
| Blitter | All flipped while playing, by the blitter |
| Copy | All stored in the expansion, copied over when needed |
| Split | The heroine's is stored in the expansion. The beast and brother are flipped while playing, by the blitter, from normal art |

A flip takes the blitter four passes. Art stored **half flipped** has already had two of them, so facing left needs only the other two. Facing right undoes the first two, so both directions cost the same.

The colours of the timing bars: blue AI stand-in, grey logic, magenta heroine, purple beast, green brother, cyan scenery, orange erasing, red drawing, yellow copper list, black waiting.

## Build it

`make` needs the amiga-debug extension for VS Code, Python 3, NumPy and Pillow. Open the extension once first, so it makes its tools ready to run. Converting the art takes about a minute, and only happens when the art changes.

| File | Contents |
|---|---|
| `src/main.c` | The program |
| `src/fast.s` | Mirroring, copying and the AI stand-in, in assembly |
| `src/support` | Start-up support from the amiga-debug extension (GPL 3) |
| `tools/convert.py` | Turns the placeholder art into Amiga data |

## NTSC in the emulator

On Linux, the extension's NTSC setting doesn't work: its emulator ignores `ntsc_mode` and runs as PAL. It needs the line `uae_ntsc = true` in an FS-UAE configuration file, or `--uae_ntsc=true` on the command line.
