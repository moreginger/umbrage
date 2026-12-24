# Her arrow sticking in wood: a miss
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
- Sound makers layer a thud with a ruler's twang, for the shaft ([ZapSplat](https://www.zapsplat.com/?p=25733), search summary only). Libraries sell "arrow hit wood" and
  "arrow hit wood shaking" as separate sounds ([Artlist](https://artlist.io/sfx/track/medieval-weapons---arrow-hit-wood-shaking/52737), title only).
- A shaft stuck in a tree is a rod held at one end. Its tones are not whole multiples: 1, 6.27, 17.5, 34.4, 56.8, 84.9 times the slow swing (standard beam theory, from memory;
  a search summary supported the first three). The swing itself is too low to hear. What is heard is the higher tones swelling with it.
- Measured here: a knife in wood (196563) is 10 dB down in 18 ms and broad, with .42 of its energy below 600 Hz: speed it up and cut the lows. A ruler (72208) beats about 30 times a second.
- **A CC0 recording with a real flutter was found**: a wooden cupboard door left to quiver (124431). About 42 beats a second, for more than 0.2 s, round 2 kHz, over tones near 340, 515 and 690 Hz.
- A "boing" is a pitch that slides or a long clear note. Here no pitch slides, the beats keep one speed, and all is over in 0.28 s.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.24 s, 2,004 bytes, **first choice**. The knife (x 1.4, above 700 Hz) for the crack, the door's quiver (x 1.25) for the shaft. The clearest crack-then-flutter, and furthest from the arrow in flesh.
- `b.wav`, 0.28 s, 2,340 bytes. One recording, nothing added: the door slammed (x 1.15), its quiet end brought up. The most natural join, but its blow is slower (peak at about 7 ms) and its flutter weaker.
- `c.wav`, 0.21 s, 1,756 bytes. An axe in kindling (x 0.85) and a calculated shaft: tones at 929, 1,534 and 2,292 Hz. The deepest, cleanest flutter and the shortest; the most likely to sound like a toy.

| | 10 dB down by | 20 dB by | below 600 Hz | 600-1k | 1-2k | 2-3k | above 3k | centre | average level | beats a second | depth of beats |
|---|---|---|---|---|---|---|---|---|---|---|---|
| draft | 30 ms | 54 ms | .59 | .25 | .15 | .01 | .00 | 637 Hz | -15.1 dB | 46 | .34 |
| a | 16 | 167 | .08 | .29 | .33 | .25 | .05 | 1,519 | -18.4 | 54 | .50 |
| b | 24 | 178 | .05 | .11 | .51 | .29 | .04 | 1,677 | -20.0 | 49 | .40 |
| c | 49 | 140 | .00 | .46 | .41 | .11 | .01 | 1,332 | -18.7 | 54 | .73 |
| arrow_hit/a | 47 | 65 | .79 | .13 | .07 | .01 | .00 | 453 | -12.8 | - | - |

"Down by" is the last moment above that level. A small speaker loses nothing. All three are quieter on average than the hit, which suits a miss, but the game may need to turn them up.

Average difference in dB over 12 bands and 8 moments of 25 ms (compare only within this table):

| | b | c | draft | arrow_hit/a | arrow_hit/b | parry/c | brambles/a | loose/a | sickle_hit/a |
|---|---|---|---|---|---|---|---|---|---|
| a | 6.3 | 13.0 | 15.5 | 14.9 | 13.7 | 8.5 | 7.2 | 13.7 | 11.9 |
| b | - | 8.9 | 11.5 | 12.3 | 11.5 | 6.5 | 8.9 | 11.7 | 10.5 |
| c | - | - | 9.7 | 10.6 | 10.1 | 9.2 | 14.9 | 12.5 | 12.6 |
| draft | - | - | - | 7.3 | 7.1 | 13.2 | 16.7 | 9.7 | 11.9 |

The draft was only 7 dB from the hit; a doubles that. The brambles are a's nearest neighbour: they are uneven snaps with no tone, a is one crack and then even beats. The parry is steady tones and lasts longer.

## What was tried
- First a and c had the flutter louder, which hid the crack; both were lowered. First c rang on three clean lines, near the parry, so its tones now die faster. First b had too weak a flutter.
- Not used: ruler 72208 (CC BY, and the door is CC0), ruler 82801 (nearly all below 300 Hz), axes 386222-386224 (extra ticks as the pieces fall, or a ringing tone), hammer on wood 80447 (a good hard crack,
  CC0, but a metal ring by its description), 154465 and 328762 (too low), log splits 177045 and 249158, spoon 175417, darts 387478 and 387479 (CC BY, low), floorboard 164494 (quiet).

## Sources, all CC0, fetched 2026-12-23
From FSD50K: https://huggingface.co/datasets/Fhrozen/FSD50k, clips/eval/NUMBER.wav. **Licence from FSD50K's metadata, not from the Freesound pages. Check those by hand before release**, at https://freesound.org/s/NUMBER/
- `source-knife` 0.25-0.45 s: 196563 "Knife throw 2.aif", kylepyke (a)
- `source-door` 6.12-6.46 s (a), `source-door2` 1.48-1.84 s (b): 124431 "cupboard-twang2.aif", alienistcog
- `source-kindling` 0.605-0.755 s: 320733 "Chopping Kindling.wav", PapercutterJohn (c)

Remake: `python3 -I make.py`, or with the three fetched files to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether a's flutter reads as a shaft or as a rattle or buzz, whether b is only a cupboard, whether c is a toy. For less flutter in a or c, lower the .36.
- The mix with the music was not tried.
