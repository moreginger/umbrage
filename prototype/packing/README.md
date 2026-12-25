# Packing test

Finds out how small step 2's art can get on disk, and how long an A500 takes to unpack it. It is a measuring tool: nothing here is in the game, which now uses [ZX5](../loader/zx5.c) and a [sound packer](../sound/README.md). Its `prepare.py` was written for the art of 2026-12-22, and doesn't work with today's. What was chosen is in [Technical](../../docs/8-technical.md#packing-the-art).

## Run it

Build [step 2](../step2/README.md#build-it) first.

| Command | Does |
|---|---|
| `make` | Prepares and packs the art, and shows the sizes. Takes a few minutes, because the packer tries everything |
| `make time KICKSTART=file` | Unpacks it on an emulated A500 with Kickstart 1.3, checks every byte and shows the times |
| `python3 prepare.py build search` | Looks for the best colour orders again. Needed when the art changes a lot |

## How the art is prepared

1. **The heroine is stored once,** facing right and without her sunlit edge. After loading, the A500 makes both directions and adds the light to each, by the same rule as `sunlit` in [`heroine.py`](../../art/heroine/heroine.py).
2. **Bytes are stored down each column** instead of along each line, so similar bytes sit together. Tiles are grouped by bitplane and column across the whole set.
3. **Colours are renumbered** so that similar shades share bitplanes. The palette is renumbered to match, so the picture is the same and it costs no time.

## Results

Sizes in bytes.

| Art | Raw | Packed as it is | Prepared, then packed | Prepared, LZ4-style | Prepared, Shrinkler |
|---|---|---|---|---|---|
| Heroine, both ways | 240,384 | 74,946 | 30,035 | 32,783 | 28,016 |
| Beast | 19,440 | 7,980 | 5,766 | 6,740 | 5,528 |
| Brother | 5,676 | 2,512 | 1,761 | 2,163 | 1,696 |
| Tiles | 22,752 | 3,370 | 3,076 | 3,819 | 2,764 |
| Back layer | 15,360 | 1,928 | 1,549 | 1,954 | 1,368 |
| Map | 1,920 | 563 | 353 | 403 | 320 |
| **Total** | **305,532** | **91,299** | **42,540** | **47,862** | **39,692** |

The two middle columns use the ZX0-style packer. Without preparing, Shrinkler's total is 82,164.

If the sunlight ever stops following a rule, the left-facing heroine can be stored as changes to the mirrored right-facing one. The heroine then takes 48,523 bytes.

Times on the emulated A500, with the screen off:

| Job | ZX0-style | LZ4-style | Shrinkler |
|---|---|---|---|
| Heroine | 0.81 s | 0.43 s | |
| Beast | 0.16 s | 0.08 s | 1.92 s |
| Brother | 0.05 s | | |
| Tiles | 0.12 s | | 1.08 s |
| Back layer | 0.07 s | | |
| Heroine: reorder, make both directions, add the light | 1.94 s | | |

Not measured: reordering the other art, which is far less data than the heroine, and a screen that is showing a picture.

## Files

| File | Contents |
|---|---|
| `prepare.py` | Reorders the art |
| `pack.c` | Packs in a ZX0-style and an LZ4-style format. Its ZX0-style files are not compatible with ZX0's own tools |
| `src/unpack.s` | The three unpackers, and the heroine's mirroring and light, in 68000 assembly |
| `src/main.c` | Times them |
| `measure.py`, `run.sh`, `time.sh` | Run the test in the emulator |
