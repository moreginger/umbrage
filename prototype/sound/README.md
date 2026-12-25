# Sound packer

Packs 8-bit sound for the Amiga 500 without losing anything, and unpacks it on a plain 68000. The [game's loader](../loader/README.md) uses it for the music samples and sound effects.

It doesn't depend on the rest of the game, so it can be moved to a project of its own. Only the test borrows files, from the loader and step 2.

## What it does to our sound

Measured on 2026-12-25 with the forest's music samples and all the effects:

| | Bytes | Saved |
|---|---|---|
| As it is | 162,238 | |
| ZX0-style, stored as the change from one sample to the next | 126,500 | 22% |
| ZX5, stored the same way | 126,478 | 22% |
| FLAC, by ffmpeg | 114,036 | 30% |
| **This** | **106,992** | **34%** |
| TTA, by ffmpeg | 103,165 | 36% |
| WavPack, by ffmpeg | 100,343 | 38% |

- **On other sound:** the samples of ten *Shadow of the Beast 2* and *3* tunes came to 477,280 bytes together, against 591,276 with ZX5. That is 19% less.
- **TTA and WavPack** do much more arithmetic for each sample. We expect that to be too slow on a 68000, but haven't timed it.
- **Most of what is left is noise,** which nothing can pack without losing some of it.

| On an emulated A500 | |
|---|---|
| Speed | About 50,000 samples a second, plus 0.07 seconds to make the tables |
| Memory while unpacking | 12,288 bytes for the tables, and about 300 bytes of stack |
| Program | 312 bytes of assembly, plus the C that makes the tables |

## Use it

Pack on a PC, with Python 3 and NumPy. It takes about 25 seconds for 160 KB:

```bash
python3 sound.py pack effects.raw effects.sound
```

The input is raw signed 8-bit samples, an even number of them. `pack` always unpacks the result again to check it. The number of samples isn't stored in the file, so keep it yourself.

On the Amiga, build `src/unsound.s` with GCC and include `src/unsound.h`:

```c
static const UBYTE *const everything = (const UBYTE *)0xffffffff;          // it is all in memory already
unsound(packed, out, samples, work, (const UBYTE *volatile *)&everything);
```

| Argument | What it is |
|---|---|
| `packed` | The file, at an even address |
| `out` | Where the samples go. It can be chip RAM |
| `samples` | How many, an even number |
| `work` | `UNSOUND_WORK` bytes at an even address, free again afterwards |
| `loaded` | The address of a pointer to the end of what has been loaded, for unpacking while the disk is still busy |

- **While loading,** something else, such as an interrupt, has to move the pointer on. The unpacker waits until 96 bytes past what it needs are in. So when the last of the file has arrived, set the pointer to an address higher than any memory, or it waits for ever.
- **It reads up to 4 bytes past the end** of the file, but never writes past the end of `out`.
- **Interrupts can stay on.** It uses all the registers but `a7`, and saves the ones GCC expects to keep.

## How it works

The idea is an old one, also used by Shorten and FLAC: guess the next sample from the ones before, and store only how wrong the guess was. Small errors are common, so they get short codes. We found no ready-made one for the 68000. What is different here is that everything the A500 has to work out is a look-up in a small table.

1. **The guess.** `(a × the last sample + b × the one before it) / 64`. There are 8 pairs of `a` and `b` for the whole file. Each block of 64 samples uses the pair that suits it best. Pair 0 is always "the same as the last sample".
2. **The code.** There are 4 tables of codes for the whole file, for example one for quiet parts and one for noise. Each block uses the best one. They are Huffman codes: the more often an error comes up, the shorter its code.
3. **No code is longer than 10 bits.** So the next 10 bits, whatever they are, can be looked up in a table of 1,024 entries, which gives the error and the length of its code. Nothing is read bit by bit.
4. **No multiplying either.** `a × sample` and `b × sample` are looked up too, in 256-byte tables made at the start.

**The packer works out the pairs and the codes from the sound itself.** It starts with a guess at both. Then every block picks its best pair and table, each pair and table is fitted again to the blocks that picked it, and that is repeated 40 times. It does all this from 6 random starts and keeps the smallest. Nothing is tuned to one game's sound.

**It weighs speed a little.** The A500 does pair 0 faster, so another pair is only used where it saves at least 8 bits in a block (`SLOW` in `sound.py`). That costs about 130 bytes in all.

## The format

All numbers are stored with the highest bit first.

| Part | Size | Contents |
|---|---|---|
| Guesses | 16 bytes | 8 pairs of signed bytes, `a` then `b`, in 64ths |
| Code lengths | 512 bytes | 4 tables of 256 half bytes: how long the code for each error is, from error 0 to 255. 0 if it isn't used, 10 at most |
| Blocks | The rest | One after another, as a stream of bits, filled up with zeros to an even number of bytes |

**The codes aren't stored,** only their lengths. To make them, take the errors in order of length, then of value, and count up. The first code is all zeros. Each next one is the one before plus 1, with zeros added at the end when the length grows.

**A block** is 2 bits for the code table, 3 bits for the guess, then the codes for 64 samples, or for what is left in the last block.

**A sample** is the guess plus the error, keeping the low 8 bits. The guess is `((a × last + 32) >> 6) + ((b × before + 32) >> 6)`, with samples from -128 to 127 and shifts that keep the sign. The two halves are rounded apart, because the A500 looks them up apart. Before the first sample, both are 0. They carry on from block to block.

`unpack` in `sound.py` is the same thing written as simple code.

## Making it better

What we tried, for whoever carries on:

| Change | Our sound | Why not |
|---|---|---|
| Our first version: 3 fixed guesses and 8 fixed code tables | 112,188 bytes | Bigger, a little slower, and 16 KB of tables |
| 16 or 32 pairs, and 8 code tables | About 1,400 less | 20 to 32 KB of tables |
| Codes of at most 9 bits | About 2,000 more | It would halve the code tables, to 4 KB |
| Codes of at most 8 bits | About 7,400 more | |
| Blocks of 32 samples | About 1,100 more, with 16 pairs and 8 tables | |
| Guessing from the last 4 samples | About 600 less | Two more look-ups for each sample |
| Guessing from the last 8 samples | About 1,400 less | Six more look-ups for each sample |
| Fibonacci delta, the old Amiga way | 81,119 | It loses quality: the error was large on our sound |

- **Most of the time goes on shifting,** as the 68000 needs 2 cycles for each bit it moves. The notes at the top of `src/unsound.s` say how the bits are kept.
- **Sounds that differ a lot pack better apart.** Our music and effects take 58,878 and 47,686 bytes as two files, 428 less than as one.

## Test it

```bash
KICKSTART=/path/to/kick13.rom python3 test.py
```

It packs nine made-up sounds, from 2 samples to 6,000 and from silence to pure noise, and unpacks them on an emulated A500. Then it checks every sample, and that nothing was written past the end. Add the names of raw files to try those as well. It needs the [amiga-debug extension](../step1/README.md#build-it) for VS Code. All were right on 2026-12-25. It hasn't been tried on a real Amiga.

## Files

| File | Contents |
|---|---|
| `sound.py` | The packer, and a simple unpacker that shows the format |
| `src/unsound.h` | Makes the tables, then calls the unpacker |
| `src/unsound.s` | The unpacker |
| `test.py`, `test/main.c` | The test |
