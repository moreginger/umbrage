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

## How the heroine is stored

She is two complete sets of pictures, one facing each way, with the sunlit edge drawn in. Nothing about one depends on the other, so either can be changed freely.

## Results

On the emulated A500, with the motor already running:

| | Seconds since the start |
|---|---|
| Heroine ready, facing right | 2.4 |
| Disk finished (77,246 bytes) | 3.5 |
| Heroine ready, facing left | 4.0 |
| Everything ready (298 KB) | 4.7 |

| Pretend fault | Everything ready | Result |
|---|---|---|
| One sector damaged, read again once | 5.0 | Every byte right |
| One sector damaged, read again five times | 6.2 | Every byte right |
| The last track damaged once | 4.8 | Every byte right |
| No data for two seconds | 6.8 | Every byte right |

An earlier version stored her once and made both directions while loading. It used 50 KB of disk instead of 75, and took 4.8 seconds.

**Not tested:** a real Amiga or a real drive, starting the motor from a standstill, swapping disks, and music playing while it loads.

## Build it

As in [step 2](../step2/README.md#build-it), which must be built first. `make` takes about five minutes when the art changes, because the packer is simple, not fast. `make test KICKSTART=file` runs the tests, with a Kickstart 1.3 file.

| File | Contents |
|---|---|
| `src/disk.h` | The loader. Step 2 uses it too |
| `src/art.h` | Unpacks the art and puts it back in order. Step 2 uses it too |
| `src/disk.s` | Decoding, unpacking and reordering, in assembly |
| `src/main.c` | The test |
| `src/boot.s`, `src/start.s`, `src/link.ld` | The boot block, the first thing the program does, and where it goes in memory |
| `prepare.py`, `disk.py` | Pack the art, and make the disk image |
| `check.py` | Stops the build if the compiler makes a mistake we ran into with copying loops |
| `test.py`, `run.sh` | Run it in the emulator |
