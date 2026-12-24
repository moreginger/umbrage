# The beast's swipe: a huge clawed paw

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What a swipe is made of
- Air breaking away behind a moving thing gives a band of noise. Its centre rises with speed and falls with thickness, roughly 0.2 x speed / thickness.
  So a paw should sound lower than a blade. [Selfridge and others, 2017](https://doaj.org/article/012c33b1a42147ff955eaf19263115ff) (read as a search summary only: the paper's pages refused the fetch)
- By that rule 200-300 Hz fits something 1-2 cm thick at 15-20 m/s. A real paw would be lower still, below what a small speaker plays. This is a compromise.
- Real swung sticks, measured here: a sharp hump at 200-300 Hz (thick) or about 600 Hz (thin), loud for only 40-80 ms, with hiss some 40 dB lower.
  The hump is reached in 10-40 ms. The draft rises slowly, over 130 ms.
- Creature attacks in games are usually layers: a whoosh, a texture and a voice (search summaries of sound library pages only).

## When it is heard
`beast.h` starts the sound on the picture where the blow lands, not before it. So it can't warn her: the picture must do that. The sound has to peak
almost at once. All candidates peak at 55-70 ms, where the draft took 130.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.30 s, 2,508 bytes, **first choice**. The paw (stick swishes slowed to x 0.60-0.68), three claws 24 ms apart (a thin swish speeded up,
  near 1.7, 1.4 and 1.2 kHz, with the stick's own hiss brought up), and a short grunt by the performer of roar a, slowed to x 0.80.
- `b.wav`, 0.24 s, 2,004 bytes. No voice: air and claws only, claws louder and 30 ms apart. Shortest and cleanest. The one to take if a grunt on every swipe tires.
- `c.wav`, 0.32 s, 2,676 bytes. The voice is the whoosh: a huff of breath by the same performer, whose chest, throat and hiss open and close in turn, over a quiet paw. The most animal, the least like a swing.

| | peak at | 10 dB down by | 100-300 Hz | 300-1k | 1-2k | above 2k | centre | lost below 300 Hz | loudness |
|---|---|---|---|---|---|---|---|---|---|
| draft | 130 ms | 183 ms | .10 | .18 | .61 | .05 | 1,174 Hz | 0.7 dB | -11.9 dB |
| draft of her sickle | 107 | 139 | .00 | .00 | .11 | .89 | 2,740 | 0.0 | -14.6 |
| a | 55 | 192 | .28 | .45 | .17 | .09 | 737 | 1.9 | -11.4 |
| b | 61 | 113 | .27 | .32 | .28 | .13 | 935 | 1.7 | -12.1 |
| c | 70 | 176 | .25 | .54 | .16 | .05 | 656 | 1.7 | -14.2 |

"Lost" is the drop in level through a filter standing in for a small speaker. The draft also has .05 below 100 Hz, the candidates none.

## At 1.3 times the speed (the thrown slash)
| | length | peak at | below 300 Hz | centre |
|---|---|---|---|---|
| a | 0.23 s | 42 ms | .17 | 957 Hz |
| b | 0.18 | 45 | .20 | 1,215 |
| c | 0.25 | 54 | .09 | 853 |

All keep their start, their order of claws and most of their energy below 1 kHz, so they stay far below the sickle's draft. The voice in a and c becomes a smaller animal's.

## What was tried
- First cut: peaks at 76-101 ms, more than half the energy of a and b below 300 Hz (3.6 and 4.4 dB lost on a small speaker), claws hardly visible.
  The paw was speeded up a little, the claws raised, everything moved earlier.
- Remaxim's "animal melee sound": the same bamboo stick with a ringing tail near 230 Hz, nothing above 1 kHz. Not used.
- Qubodup's bamboo stick, from the preview on its page (the pack is a .7z): 260-540 Hz, very like the swishes used. Pyranostudios' air whoosh: a quiet even loop.

## Sources, all fetched 2026-12-23
- `source-stick.wav`: swish-9.wav, 0-0.20 s. `source-thin.wav`: swish-11.wav, 0-0.10 s. "Swishes Sound Pack" by artisticdude, CC0, read on its page.
  Own recordings of sticks and a clothes hanger, says the author. https://opengameart.org/content/swishes-sound-pack
- `source-grunt.wav` 7.00-7.42 s and `source-huff.wav` 0.12-0.48 s: monster-snarl-attack.ogg. "Monster snarls" by Darsycho, CC0
  (licence read for the roar, not again here). https://opengameart.org/content/monster-snarls

Remake: `python3 -I make.py`, or with the three fetched files (swish-9, swish-11, snarl-attack) to cut again. It needs `../roar/make.py` for the filters.

## Uncertain
- How they sound: whether paw, claws and grunt fuse, and whether the claws read as claws or as three small chirps. If chirps, lower `.75` in `a()`.
- Her new sickle sound wasn't available, so "bigger and lower" is checked only against its draft.
