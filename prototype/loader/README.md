# Loader test

Loads step 2's art from a floppy without the Amiga's operating system, unpacks it as it arrives, checks every byte and shows the times. [Step 2](../step2/README.md) uses the same loader. How it fits in is in [Technical](../../docs/8-technical.md#the-disk-loader).

## Run it

Start `umbrage-loader.adf` on an NTSC Amiga 500 with 512 KB of chip RAM, the 512 KB expansion and Kickstart 1.3, real or emulated. It takes over the machine, so reset to leave. It should say "all right" seven times. Fire loads everything again (not tested yet).

## How it works

1. **The disk is read from interrupts,** one track at a time, while the main program unpacks what has already arrived. The unpacker waits by itself if it catches up.
2. **The head moves on before the last track is decoded.** Decoding takes about as long as the head needs to settle, so that time isn't wasted.
3. **A damaged track is read again,** keeping the sectors that were right. Every fourth failure, the head goes back to track 0 to find its place.
4. **It never gives up.** After a second without data, or nine failures, `disk.trouble` is set so the game can ask for the right disk.
5. **It uses no timers,** because the music needs both of CIA B's. It uses the disk and vertical blank interrupts.

## How the art is packed

With [ZX5](https://github.com/einar-saukas/ZX5), by our own packer, `zx5.c`. The official unpacker reads its files with `dzx5 -c`, for version 1 of the format.

The heroine is two complete sets of pictures, one facing each way, with the sunlit edge drawn in. The left-facing set is stored as what differs from the mirror image of the other, so it takes little room, but can still be changed freely.

## Results

On the emulated A500 on 2026-12-25, with the first stage's art and the motor already running:

| | Seconds since the start |
|---|---|
| Heroine ready, facing right | 2.3 |
| Heroine ready, facing left | 4.3 |
| Disk finished (120,524 bytes) | 5.3 |
| Everything ready (392 KB) | 7.4 |

| Pretend fault | Everything ready | Result |
|---|---|---|
| One sector damaged, read again once | 7.7 | Every byte right |
| One sector damaged, read again five times | 8.9 | Every byte right |
| The last track damaged once | 7.5 | Every byte right |
| No data for two seconds | 9.4 | Every byte right |

**Not tested:** a real Amiga or a real drive, starting the motor from a standstill, swapping disks, and music playing while it loads.

## Build it

As in [step 2](../step2/README.md#build-it), which must be built first. It takes the art that step 2 packed. `make test KICKSTART=file` runs the tests, with a Kickstart 1.3 file.

| File | Contents |
|---|---|
| `src/disk.h` | The loader. Step 2 uses it too |
| `src/art.h` | Unpacks the art and puts it back in order. Step 2 uses it too |
| `src/disk.s` | Decoding, unpacking and reordering, in assembly |
| `src/main.c` | The test |
| `src/boot.s`, `src/start.s`, `src/link.ld` | The boot block, the first thing the program does, and where it goes in memory |
| `zx5.c` | The packer. Step 2 uses it too |
| `prepare.py`, `disk.py` | Put the packed art in one file, and make the disk image |
| `check.py` | Stops the build if the compiler makes a mistake we ran into with copying loops |
| `test.py`, `run.sh` | Run it in the emulator |
