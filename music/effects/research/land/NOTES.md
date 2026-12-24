# Landing on the forest floor
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
All measured here from recordings; no new reading was done.
- A real landing among leaves (422751): leaves start about 40 ms before the thump, the thump (mostly 100-400 Hz) lasts about 50 ms, and leaves at 700-3,000 Hz are as strong as the thump and outlast it a little.
- A running step on earth (319224) starts at once, has most of its energy at 200-900 Hz and a rough tail of about 80 ms. No pitch in either.
- A jump onto a floor without leaves (422419) is .96 below 300 Hz: nothing is left of it on a small speaker. So the leaves must carry the sound.
- The draft is a tone at 92 Hz (.76 of its energy below 100 Hz). It loses 10 dB on a small speaker, and 11 dB when slowed for the beast.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.125 s, 1,044 bytes, **first choice**. One recording, nothing layered: 422751 at x 1.25, its leaves brought up beside its thump. The softest start and the leafiest.
- `b.wav`, 0.13 s, 1,084 bytes. A running step on earth, with twigs from another step 12 ms later. Starts at once, drier and firmer, fewer leaves.
- `c.wav`, 0.25 s, 2,088 bytes. **For the beast only, at normal speed**: a whole body hitting the ground, with a's leaves at x 0.6 under it.

| | half loudness at | 10 dB down by | 20 dB by | below 100 Hz | 100-300 | 300-1k | 1-2k | above 2k | centre | lost on a small speaker |
|---|---|---|---|---|---|---|---|---|---|---|
| draft | 0 ms | 41 ms | 84 ms | .76 | .14 | .05 | .04 | .01 | 189 Hz | 9.9 dB |
| a | 13 | 39 | 78 | 0 | .17 | .38 | .31 | .14 | 1,064 | 0.9 |
| b | 1 | 29 | 88 | 0 | .26 | .52 | .17 | .04 | 680 | 1.6 |
| draft x 0.62 | 0 | 92 | 138 | .89 | .03 | .06 | .02 | 0 | 118 | 11.1 |
| a x 0.62 | 23 | 65 | 128 | .02 | .35 | .39 | .23 | .01 | 660 | 1.9 |
| b x 0.62 | 3 | 47 | 145 | .06 | .41 | .45 | .07 | 0 | 422 | 2.9 |
| c | 5 | 98 | 153 | 0 | .44 | .52 | .03 | .01 | 415 | 2.5 |

"Lost" is a calculated cut below 300 Hz. "Down by" is the last moment above that level.
Average difference in dB over 12 bands and 8 moments of 25 ms (as in the arrow_hit notes; bigger is harder to confuse):

| | b | c | draft | brambles/a | arrow_hit/a | sickle_hit/a |
|---|---|---|---|---|---|---|
| a | 4.8 | 10.3 | 7.3 | 11.6 | 4.6 | 4.4 |
| b | - | 8.4 | 5.8 | 12.0 | 4.0 | 4.9 |
| a x 0.62 | 6.7 | 6.5 | 10.6 | 10.4 | 8.1 | 6.5 |

- Brambles: well apart (four separate snaps, almost nothing below 300 Hz). Arrow: nearer, because both are short dull knocks. a has .45 above 1 kHz against the arrow's .09, and a soft start against a sudden one. The measure doesn't show which matters to the ear.

## One recording for both speeds?
By the numbers, yes: a at x 0.62 keeps its thump (strongest near 177 Hz) and its leaves (now near 1 kHz), and loses only 1.9 dB on a small speaker.
But it is a bigger landing, not a crash: it is 10 dB down by 65 ms, against 98 for c. If the beast must feel huge and 2 KB can be spared, use c for it. b slowed is heavier than a, but has lost most of its crunch.

## What was tried
- First a, plain: 2.7 dB from arrow_hit/a, too close, so its leaves were raised. Raised evenly they were a smooth hiss, so their quick ups and downs were deepened.
- First b, the step on twigs (320512) alone: one click and little else. With the earth step but only one twig it was 3.2 dB from the arrow. First c: .7 at 100-300 Hz, a boom.
- Not used: 137746 (.96 below 100 Hz, wind or handling noise), 207824 (.95 below 100 Hz), 422419 (above), 386007 (a 10 ms knock), 264470 (good steps, but 10 ms of thump and few leaves), 421791 and 422745 (noisy),
  179339 (noisy), 62591, 335176, 429802 (rumble), 133282 (clipped).

## Sources, all CC0, fetched 2026-12-23
From FSD50K: https://huggingface.co/datasets/Fhrozen/FSD50k, clips/dev/NUMBER.wav (320512: clips/eval). **Licence from FSD50K's metadata, not from the Freesound pages. Check those by hand before release**, at https://freesound.org/s/NUMBER/
- `source-forest` 0.03-0.43 s: 422751 "Landing_Forest_1.wav", KieranKeegan (a, c). Also used in brambles, falls and beast_jump
- `source-dirt` 9.03-9.29 s: 319224 "Running in place Dirt Tennis Shoes.wav", worthahep88 (b)
- `source-twigs` 4.37-4.61 s: 320512 "Footsteps in Forest.wav", PapercutterJohn (b)
- `source-body` 0.43-0.88 s: 389665 "Thump; close.wav", TylerAM (c). Also the body in falls

Remake: `python3 -I make.py`, or with the four fetched files to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether a reads as feet in leaves or only a rustle (lower its `2.2` for more thump), and whether b's twigs are heard as twigs.
- Whether either tires after hundreds of times, and the level under the music: not tried.
