# Her arrow striking the beast
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.
## What the sound is made of
- Hunters tell a hit by ear: a "thud" is a solid chest hit, a "crack" a broken bone, a "plop" the gut. [Bowhunter Ed](https://www.bowhunter-ed.com/utah/studyGuide/Attention-to-Clues/301046_7291/).
  Others describe a dull, hollow, melon-like plunk (search summary only). So flesh is dull and toneless, and a crack belongs to something hard.
- Sound makers layer it: a body thud and a ruler's twang ([ZapSplat](https://www.zapsplat.com/?p=25733), search summary only); a whipped towel, a grapefruit stabbed with a spoon
  and a rattled bread knife (218462-218464, by their description in FSD50K). The twang is the shaft shaking, so it is left out here and kept for wood.
- Measured here: a real arrow in a target (249160) is over in 10-20 ms, broad, with no ring. Alone it is a knock, too short to be a reward, so its quiet end is brought up.
- The draft has .77 of its energy in a steady tone at 100-300 Hz and loses 7 dB on a small speaker.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.16 s, 1,336 bytes, **first choice**. The real arrow for the point, an arm being struck (x 1.5) for the body, a little splat at 10-85 ms. The most weight, and no steady tone.
- `b.wav`, 0.13 s, 1,084 bytes. One recording, nothing added: the real arrow, x 0.9, its end brought up, its top softened. The driest and shortest. Nearest to a knock, so nearest to wood.
- `c.wav`, 0.20 s, 1,672 bytes. No arrow in it: a burst of dough (x 1.6) for the blow, then a splat that carries on. The wettest and longest, and the most likely to cover the start of the roar.

| | 10 dB down by | 20 dB by | 100-300 Hz | 300-1k | 1-2k | above 2k | centre | lost on a small speaker | loudness |
|---|---|---|---|---|---|---|---|---|---|
| draft | 45 ms | 78 ms | .77 | .06 | .07 | .02 | 307 Hz | 7.4 dB | -11.8 dB |
| a | 35 | 65 | .52 | .40 | .07 | .02 | 453 | 2.9 | -12.8 |
| b | 29 | 63 | .11 | .80 | .07 | .02 | 549 | 1.1 | -14.5 |
| c | 49 | 114 | .23 | .54 | .16 | .06 | 730 | 1.3 | -16.2 |
| sickle_hit/a | 55 | 94 | .26 | .42 | .19 | .13 | 890 | 1.3 | -14.7 |
| loose/a | 57 | 82 | .16 | .30 | .35 | .19 | 1,202 | 0.8 | -15.2 |

"Lost on a small speaker" is a calculated cut below 300 Hz. Average difference in dB over 12 bands and 8 moments of 25 ms (not the same scale as in the other notes):

| | b | c | sickle_hit/a | loose/a | pain/b | arrow_wood (draft) | knife in wood 196563 | the same, x 1.4, above 600 Hz | ruler 72208 |
|---|---|---|---|---|---|---|---|---|---|
| a | 2.7 | 7.2 | 5.4 | 4.5 | 14.9 | 6.6 | 4.0 | 7.0 | 16.1 |
| b | - | 7.5 | 6.3 | 5.4 | 13.8 | 5.2 | 3.6 | 5.7 | 15.9 |
| c | - | - | 5.7 | 7.3 | 10.6 | 11.1 | 9.3 | 12.1 | 12.5 |

a and b are close, so the real choice may be between those two and c. a is duller and shorter than the sickle: a tenth of its energy above 1 kHz against a third.

## Keeping an arrow in wood away from it
- **A plain knock in wood is not enough**: a real knife in wood is only 4 dB from a. Wood must have what a lacks: a hard bright crack, little below 600 Hz, and a clear pitch
  that flutters as the shaft shakes, for 0.15-0.2 s. Flesh stays dull, toneless and soon over. The draft of wood is too low (centre 637 Hz).
- Leads: 196562 and 196563 "Knife throw", kylepyke, CC0 (a knife hitting wood: sped up, lows cut, for the crack). 72208 "Arrow_woosh__twang_01", strangely_gnarled, CC BY 3.0
  (a ruler on a desk from about 1.0 s, some 30 beats a second, tones near 700 Hz: 16 dB from a). 82801 ruler, payattention, CC0, but mostly below 100 Hz. Licences from FSD50K's metadata.

## What was tried
- First c, the dough alone: 9 ms of blow and little else. Then too much splat, which hid the blow. a had less body and splat at first and was 2.5 dB from b.
- Not used: 218462-218464 (CC BY; the swish is most of it, the hit is thin), 387478 and 387479 darts (CC BY; a tone near 230 Hz, a hollow wall, clipped), 321129 (nearly all 100-300 Hz), 204026
  punched pineapple (CC BY, mostly above 2 kHz), 389999 towel on concrete (long tail), 323464 and 326954 slaps (clicks), 209392, 209393, 210897 kung fu punches (made from "sounds I had
  lying about", so their origin is unclear). The sickle's meat and melon were left alone, to keep the two apart.

## Sources, all CC0, fetched 2026-12-23
From FSD50K: https://huggingface.co/datasets/Fhrozen/FSD50k, clips/dev/NUMBER.wav (321810: clips/eval). **Licence from FSD50K's metadata, not from the Freesound pages.
Check those by hand before release**, at https://freesound.org/s/NUMBER/
- `source-arrow` 10.39-10.57 s: 249160 "CompoundBow_CloseTarget.wav", MHockett (a, b)
- `source-block` 0.08-0.28 s: 321810 "Blocking Arm With Hand", mmasonghi (a)
- `source-splat` 0-0.25 s: 360942 "splat.ogg", gprosser (a, c)
- `source-dough` 0.08-0.30 s: 71274 "Dull Decompression Punch Impact Explodes 96kHz", qubodup; a packet of dough being opened (c)

Remake: `python3 -I make.py`, or with the four fetched files to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether a's three layers fuse, whether its wet is heard at all, whether b is only a knock, whether c is a splash.
- The mix with the roar of pain straight after, and with the music, was not tried.
