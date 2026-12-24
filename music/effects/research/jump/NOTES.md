# The heroine jumps, climbs, and pulls her brother up

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
All measured here from recordings; no new reading was done.
- A light effort is mostly breath: the noise comes first, and a short note appears in it after about 0.03 s. The performer's three jump clips all do this, for 0.10 to 0.14 s.
- A foot leaving the ground is a landing turned round. In a recording of running in place on earth (319224), some steps swell for about 80 ms and stop dead,
  while others start with a knock and die away. The first kind is used here. A landing is loud at once, then fades.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.115 s, 960 bytes, **first choice**. Her voice alone, one clip (jump1) x 1.06, nothing added. Breath, then a light note near 410 Hz.
- `b.wav`, 0.13 s, 1,084 bytes. No voice: the swelling scuff, then one flick of cloth at 0.07 s.
- `c.wav`, 0.15 s, 1,252 bytes. **For climbing and pulling up only, at normal speed.** Her voice (jump2) x 1.06: lower and longer, rising from about 260 to 320 Hz as she strains.

| | half loudness at | 10 dB down by | 20 dB by | below 300 Hz | 300-1k | 1-2k | above 2k | centre | lost on a small speaker |
|---|---|---|---|---|---|---|---|---|---|
| draft | 11 ms | 105 ms | 132 ms | .12 | .73 | .11 | .04 | 717 Hz | 0.6 dB |
| a | 9 | 88 | 99 | 0 | .55 | .19 | .26 | 1,347 | 0 |
| b | 19 | 83 | 103 | .02 | .60 | .36 | .02 | 858 | 0.1 |
| c | 27 | 126 | 130 | .22 | .31 | .30 | .17 | 1,122 | 1.1 |
| a x 0.74 | 12 | 120 | 132 | .17 | .60 | .13 | .10 | 816 | 0.8 |
| b x 0.74 | 31 | 111 | 138 | .11 | .76 | .12 | 0 | 603 | 0.5 |
| draft x 0.74 | 14 | 138 | 175 | .15 | .79 | .05 | .01 | 497 | 0.7 |

Average difference in dB over 12 bands and 8 moments of 25 ms (bigger is harder to confuse; my own version of the measure, so don't mix it with the tables in other folders):

| | b | c | land/a | swing/a | stunned/c |
|---|---|---|---|---|---|
| a | 5.4 | 9.4 | 6.2 | 7.7 | 18.9 |
| b | - | 8.5 | 4.8 | 9.5 | 16.7 |
| c | - | - | 10.1 | 12.1 | 14.0 |

b is the nearest to the landing, being earth as well. What separates them is mostly the shape: b swells to its loudest at 55 ms, the landing peaks at 20 ms and is 10 dB down by 44.

## One recording for both speeds?
- **a, no.** Slowed x 0.74 its note is about 305 Hz, which would suit a strain, but her resonances fall by the same quarter. Counting the x 1.06, they are at 0.78 of the performer's own.
  By calculation that is a throat about 28% longer than this adult woman's, so a big person and not a girl. c has nearly the same pitch with her resonances left alone. It costs 1,252 bytes.
- **b, yes**, as far as numbers go: it has no speaker to change. It becomes a slower, duller scrape, and says less about effort.
- If the bytes can't be spared, a at about x 0.9 is a smaller change than x 0.74. That is a guess, not tested.

## Tried
- jump3 (Type 2) for a: softer and breathier, 345 falling to 306 Hz, but slower to start. It is the one to try if a tires.
- First b: started 12 ms earlier in the scuff, and was at half loudness only at 27 ms, late for a button press.
- Not used: "Jogging in a forest" (395562, CC0; steps drowned in grass noise) and "corriendo y saltando" (404092, CC0; echo and rumble).

## Sources, all CC0
- `source-jump1`, `source-jump2`, 0-0.23 s (all of each): "RPG Voice Starter Pack", Cici Fyre, Type 2, fetched 2026-12-23 for `wards`. Page and licence as recorded in `../stunned/NOTES.md`, not read again: https://cicifyre.itch.io/rpg-voice-starter-pack
- `source-scuff` 8.70-8.86 s: 319224 "Running in place Dirt Tennis Shoes.wav", worthahep88 (b). Another step of it is in `../land/b.wav`.
- `source-cloth` 2.58-2.70 s: 280205 "flapping cloth.wav", memuse (b).
  Both from FSD50K, clips/dev/NUMBER.wav, fetched 2026-12-23 for `land` and `beast_jump`: https://huggingface.co/datasets/Fhrozen/FSD50k **Licence from FSD50K's metadata**; check by hand before release, at https://freesound.org/s/NUMBER/

Remake: `python3 -I make.py`, or with the four fetched files to cut the clips again. It needs `../stunned/make.py`.

## Uncertain
- How they sound: whether a is a light effort or a squeak, whether b's scuff and flick read as a jump or only a rustle, and whether c sounds strained or pained.
- Whether a voice on every jump tires after hundreds of times. If it does, use b for jumping and keep her voice (c) for climbing, or play a on only some jumps.
- The level under the music: not tried. All three are at full scale, so the game should play them quietly.
