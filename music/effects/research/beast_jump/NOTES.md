# The beast's leap: effort and push-off

Nobody here has listened to these files. They were chosen and compared by measurement and by spectrogram only.
Round 1 was a, b, c. The author heard them and said "keep trying". Round 2 is d, e, f.

## Why round 1 may have failed (my reading of the measurements)
- All three were pieces cut from the middle of longer growls: at half loudness within 2-13 ms, then faded by hand. Nothing builds up and nothing is let go.
- They were slowed a lot (down to x 0.55) and shut above about 550 Hz: centre 505-547 Hz, against 875 for roar c and 934 for swing b, the two he likes.
  22-33% of the energy sat at 100-300 Hz, so they were dull, and lost 1.5-2.6 dB on a small speaker.
- Nothing in them said "leaves the ground". b's push-off was a calculated tone. a and b also came from the same recordings as roar c and swing c.
- So round 2: whole events with their own start and end, real animals and real ground, slowed less (animals x 0.76-0.90), brighter.

## Round 2 (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `f.wav`, 0.40 s, 3,344 bytes, **first choice**. Scrape, then breath. 0-0.12 s: paws dig in and tear earth and leaves. From 0.12 s: a real horse's
  blast through the nose at x 0.84, with fluttering nostrils. The only one that tells both halves: push, then effort.
- `d.wav`, 0.37 s, 3,092 bytes. One dry recording, nothing layered, like roar c: a pig's whole grunt at x 0.76-0.90. About six throat pulses swell to a
  peak at 0.16 s, then the breath runs out. The most animal, and the one with a voice.
- `e.wav`, 0.38 s, 3,176 bytes. No voice at all: the same ground, longer and louder, then the air of the body going up (calculated noise, rising 280 to 700 Hz, peak at 0.20 s).

| | half loudness at | peak | 100-300 Hz | 300-1k | 1-2k | above 2k | centre, by thirds | roughness | lost below 300 Hz |
|---|---|---|---|---|---|---|---|---|---|
| a | 13 ms | 73 ms | .22 | .69 | .04 | .05 | 493, 601, 365 Hz | .34 | 1.8 dB |
| b | 2 | 37 | .33 | .56 | .05 | .06 | 454, 792, 396 | .41 | 2.6 |
| c | 3 | 95 | .28 | .65 | .05 | .00 | 540, 478, 488 | .20 | 1.5 |
| d | 72 | 162 | .17 | .67 | .13 | .03 | 633, 674, 906 | .36 | 1.0 |
| e | 5 | 14 | .16 | .69 | .10 | .04 | 707, 659, 746 | .31 | 1.0 |
| f | 7 | 173 | .10 | .82 | .06 | .02 | 650, 703, 693 | .36 | 0.7 |
| roar c | 10 | 543 | .07 | .72 | .09 | .12 | 954, 930, 592 | .34 | 0.7 |
| swing b | 31 | 58 | .27 | .32 | .28 | .13 | 892, 1082, 2165 | .07 | 1.7 |

"Lost" is the drop through a filter standing in for a small speaker. "Roughness" is the share of loudness changes at 25 to 150 per second.
Average difference in dB over 16 bands and 7 moments of the first 0.35 s (bigger is harder to confuse):
to roar c: a 10.6, b 12.2, c 14.2, d 8.2, e 10.5, f 7.9. To swing b: a 18.6, b 15.1, c 16.3, d 23.7, e 20.2, f 24.8.
d and f are nearer to roar c in colour. Their length (0.4 s against 1.04) and their early end must keep them apart. The swing is over by 0.12 s and has three clear claw streaks.

## What was tried in round 2
- First ground: smoothed so much that it was a plain wash. Its quick ups and downs were deepened (roughness .15 to .31), and a knock on real soil put first.
  With the knock at .9 it stood alone, like a landing, so it is at .5.
- First d: 105 ms to half loudness, and quiet for its peak. Cut closer and evened.
- Horse snort 397236 (CC0): clean, but no flutter, so it looks like plain air. Horse snort 32043 (CC BY): fluttering starts late.
- Bulls 103423-103428 (CC BY): long bellows over crowd noise. "Bull" 202066 (CC0): a human with reverb. Leaf kick 106130: 75% above 3.7 kHz.
- By title and tag, FSD50K has no gorilla, and its bears are human voices. Lion growls 270383 (CC0) are cut from another Freesound clip, so they were left alone.

## Sources of round 2, fetched 2026-12-23 from https://huggingface.co/datasets/Fhrozen/FSD50k (257858 in clips/eval, the rest in clips/dev)
All CC0. **Licence from FSD50K's metadata, not from the Freesound pages. Check by hand before release**, at https://freesound.org/s/NUMBER/
- `source-hog`: 257858 "Pig_Grunts_Snorts_Breathing_Hackney_City_Farm.wav", tompallant, 14.68-15.12 s
- `source-blow`: 400702 "HORSE BLOWS FARM AMBIANCE.wav", ohmypro, 17.84-18.24 s
- `source-leaves`: 422751 "Landing_Forest_1.wav", KieranKeegan, 0.03-0.38 s. `source-knock`: 386007 "Rabbit Thump on Soil", kessir, 0.635-0.785 s
- `source-dirt`, `source-dirt2`: 353799 "Footsteps_6_Dirt_shoe.wav", monte32, 4.17-4.62 and 5.13-5.61 s

## Sources of round 1, CC0 as recorded in the roar and pain notes
- `source-heave` 5.34-5.76 s, `source-huff` 0.10-0.46 s: monster-snarl-attack.ogg, Darsycho. https://opengameart.org/content/monster-snarls
- `source-closed`: grunt_03.ogg, 0.12-0.52 s, rubberduck. https://opengameart.org/content/80-cc0-creature-sfx

Remake: `python3 -I make.py`. Its head says how to cut the clips again. It needs `../roar/make.py`. a, b, c come out unchanged.

## Uncertain
- Whether d still sounds like a pig (slower: lower the speeds in `d()`), whether f's breath sounds like a horse, and whether e is more than a rustle under music.
- Whether the knock in e and f sounds like a landing. If so, lower the `.5` in `ground()`.
