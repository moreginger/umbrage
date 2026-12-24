# Her sickle catching the beast's claws
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.
## What the sound is made of
- The parts of a metallic sound are not whole-number multiples of the lowest, and its pitch need not match its lowest part.
  [SFU sound studio handbook](https://www.sfu.ca/sonic-studio-webdav/cmns/Handbook%20Tutorial/Answers/answerV86.html)
- Sword sounds are often described as a burst of metal with a trailing ring, built from a clash and other impacts
  ([Pixflow](https://pixflow.net/blog/?p=90160), search summary only). No published measurements of blade against blade were found.
- Measured here, in nine clips of metal struck together as "swords": full loudness at once, then **about 0.1 s of dense metal noise**, hundreds of parts
  too close to separate, out of which two to five steady lines emerge. .55 to .86 of the energy is at 3.4-7 kHz, so at normal speed most is lost on the Amiga.
- Anvil, crowbar and knives are different: a few clean lines from the start, so nearer to a bell.
- The draft has that fault: a click of about 10 ms, then six clean lines. Its strongest line holds .45 of the ring. It lacks the dense part.

So the main step is slowing. At half speed, 3.4-7 kHz comes down to 1.7-3.5 kHz, and the ring lasts twice as long.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.38 s, 3,176 bytes, **first choice**. One recording, nothing added: a clash at x 0.5. Dense and hard, then lines near 1.67 kHz and 2.7 kHz.
  The loudest, 2.7 dB above the draft, and made like the roar that won.
- `b.wav`, 0.40 s, 3,344 bytes. Two recordings: another clash (x 0.6) for the blow, two knives struck together (x 0.6) for the ring. The clearest and
  longest ring, seven lines from 1.05 to 3.5 kHz. The most triumphant on paper, but also the nearest to a bell.
- `c.wav`, 0.36 s, 3,008 bytes. A hammer on a steel plate (x 0.9), with a calculated ring of nine parts. The heaviest: the only one with much below 1.5 kHz,
  and the shortest. Reads more as force than as a blade.

| | half of peak by | 10 dB down by | 20 dB by | 400-800 Hz | 800-1.5k | 1.5-2.5k | 2.5-3.4k | above 3.4k | strongest line, share of ring | loudness |
|---|---|---|---|---|---|---|---|---|---|---|
| draft | 0.6 ms | 141 ms | 236 ms | .02 | .34 | .38 | .25 | .01 | .45 | -16.2 dB |
| a | 1.9 | 124 | 225 | .01 | .04 | .57 | .36 | .02 | .37 | -13.5 |
| b | 1.1 | 115 | 259 | .00 | .12 | .59 | .15 | .14 | .35 | -16.7 |
| c | 1.1 | 99 | 195 | .05 | .36 | .27 | .26 | .05 | .37 | -15.5 |

None has anything below 400 Hz, so nothing is lost on a small speaker. Loudness is the average against a full-scale peak.

## How far from the other sounds
Average difference in dB over 12 bands and 8 moments, as in `../sickle_hit/`. The brambles are still the draft.

| | b | c | draft | sickle hit a | hit b | hit c | brambles |
|---|---|---|---|---|---|---|---|
| a | 4.2 | 4.5 | 5.9 | 12.6 | 11.5 | 9.7 | 5.8 |
| b | - | 5.3 | 4.8 | 15.3 | 14.0 | 12.0 | 7.4 |
| c | - | - | 5.7 | 12.2 | 10.6 | 9.2 | 5.7 |

All are far from the sickle in flesh. The brambles are the nearest neighbour, so their new version should be dry crackle, lower and with no lines.

## What was tried
- a with its quiet parts brought up more: louder, but it hardly faded for 0.1 s, so more a crash than a strike.
- Not used: 326800, the suggested clip (similar to a, but its peak at half speed comes 19 ms in); 326802 (several blows); crowbar 176226 and wheel rim 219627 (one line holds .79 and .95 of the ring: a bell); anvils 386100, 386106 (few lines); "clang metallic" 164561, 164562 (mostly below 400 Hz, a thud); blades 336982, 336983 (scrapes).

## Sources, all fetched 2026-12-23, all CC0
From FSD50K, clips/dev/NUMBER.wav (118796: clips/eval): https://huggingface.co/datasets/Fhrozen/FSD50k. **Licence from FSD50K's metadata, not from the Freesound pages. Check those by hand before release.**
- `source-clash.wav` 0-0.30 s: "Sword_Clash (2).wav" by JohnBuhr, Freesound 326841. `source-clash2.wav` 0-0.30 s: "Sword_Clash (40).wav", 326848.
  By his own description these are two large kitchen spatulas, recorded on an iPod touch, not swords.
- `source-knives.wav` 0.07-0.39 s: "5_Knife_Slash_E.wav" by lmbubec, Freesound 118796. Two knives hitting.
- `source-plate.wav` 0-0.40 s: "Anvil - Lokomo 125 kg - Hammer on 3mm steel 1 time short" by ldezem, Freesound 386113.

Remake: `python3 -I make.py`, or with the four fetched files (326841, 326848, 118796, 386113) to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether half speed makes a too big or slow, more shield than sickle (raise the .5 in `a()` towards .6 if so), and whether b chimes.
- The clash recordings touch full scale (10 samples in the first, 3 in the second). They have not been checked against the forest tune.
