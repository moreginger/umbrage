# Her sickle cutting through brambles
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
- Sound makers snap twigs, pencils and celery for breaking things ([Rode](https://rode.com/en-gb/about/news-info/a-quick-guide-to-recording-foley-effects)). Sound libraries sell
  "hacking thick foliage" beside separate handling, shaking and rustling ([Effectsworks](https://artlist.io/sfx/pack/leaves--branches-vol-1/9140)). Both read as search summaries only.
  No account of how a machete in bushes is recorded was found, so the rest is measured here.
- One stem snapping (about a dozen clips of twigs, branches, carrot, celery, spaghetti): 10 dB down in 2-8 ms, 20 dB in 4-23 ms, no pitch, and usually a third to four fifths of its energy
  above 3.7 kHz. At our rate it becomes a thin tick, so the slower, lower parts must be brought up.
- A cane blade cut by a small guillotine (329359) is a real blade through a real woody stem: two touches 11 ms apart, then a body at 1-2 kHz. It keeps three quarters of its energy in our range.
- A branch gives way in a quick run: 378292 has four snaps in 32 ms. Scissors through paper are a steady hiss for 80 ms: a slice, but no stems.
- So: a few snaps 15-25 ms apart, uneven in time, size and loudness, all within 0.1 s, then a thin loose rustle 12-20 dB lower.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.26 s, 2,172 bytes, **first choice**. The cane cut five times over at five speeds (x 0.78 to 1.15), like five stems of different thickness in one stroke, then leaves and two small twig ticks as they fall.
  The most body, the lowest of the three, and the furthest from the swing just before it.
- `b.wav`, 0.20 s, 1,672 bytes. One recording, nothing added: a branch broken by hand, slowed to x 0.66, four clean snaps and its own rustle. The driest and brightest, but the thinnest: snaps, with little sign of a blade.
- `c.wav`, 0.22 s, 1,836 bytes. The slice: a blade through paper under three snaps, the last a firm cut through cane at 66 ms. More "shhk" than "crackle".

| | snaps at | 10 dB down by | 20 dB by | below 1k | 1-2k | 2-3k | above 3k | centre | average level |
|---|---|---|---|---|---|---|---|---|---|
| draft | 11 within 130 ms | 131 ms | 143 ms | .10 | .41 | .41 | .08 | 1,982 Hz | -15.9 dB |
| a | 4, 28, 49, 57, 91 ms | 96 | 168 | .17 | .68 | .11 | .04 | 1,497 | -16.1 |
| b | 3, 18, 38, 51 | 112 | 137 | .01 | .33 | .50 | .16 | 2,358 | -17.7 |
| c | 4, 33, 78 | 89 | 140 | .16 | .48 | .26 | .10 | 1,734 | -16.7 |

"Down by" is the last moment above that level. Almost nothing lies below 300 Hz, so a small speaker loses none. Nothing rings: the draft's snaps have pitched tails, these don't.

Average difference in dB over 12 bands and 8 moments:

| | b | c | draft | sickle_hit/a | parry/c | swing/a | arrow in wood (draft) |
|---|---|---|---|---|---|---|---|
| a | 7.9 | 4.6 | 6.6 | 8.6 | 6.4 | 11.2 | 12.6 |
| b | - | 5.9 | 5.1 | 9.2 | 4.9 | 5.5 | 9.1 |
| c | - | - | 6.0 | 8.2 | 5.7 | 9.9 | 11.4 |

The parry is nearest because it shares the 1-3 kHz range. The measure can't see what separates them: the parry holds steady tones for 0.3 s, and these are broken into snaps.

## What was tried
- First c: paper and leaves louder, four snaps. It turned to a wash of noise with the snaps buried, so the paper was cut by 4 dB, the leaves by 6, and one snap dropped.
- First b was 1.6 dB quieter; its snaps are now pressed harder.
- Not used: bushes 168423 (hum, noisy), spaghetti 214360 and twig 322415 (mostly above 3.7 kHz), carrot 174941 and celery 264480 (one tick each), branch 164472 (cracks already mixed by its author),
  knife 418527 (rings), scissors 236007 (nearly all above 3.7 kHz), watercolour paper 318670 (hollow, 300-1,000 Hz), 354095 (quiet, muddled).

## Sources, all fetched 2026-12-23, all CC0
From FSD50K: https://huggingface.co/datasets/Fhrozen/FSD50k, clips/dev/NUMBER.wav. **Licence from FSD50K's metadata, not from the Freesound pages. Check those by hand before release**, at https://freesound.org/s/NUMBER/
- `source-reed` 0-0.20 s: 329359 "Reed Guillotine.wav", bassoonrckr (a, c)
- `source-branch` 1.04-1.32 s (b), `source-branch2` 0.70-0.90 s (c): 378292 "destruction of tree branch.wav", 13GPanska_Langerova_Lucie
- `source-twigs` 1.07-1.17 s: 354103 "few small branches snapping, close up, high frequency,H6.wav", Bini_trns (a)
- `source-paper` 1.16-1.32 s: 424381 "Scissors cut paper", Maxyspb (c)
- `source-leaves` 0.03-0.30 s: 422751 "Landing_Forest_1.wav", KieranKeegan (a, c)

Remake: `python3 -I make.py`, or with the five fetched files to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether a reads as one stroke or as a rattle, whether b is only a twig underfoot, and whether c is paper. If a rattles, drop its fourth cut or move the cuts closer in `a()`.
- The mix with the swing before it and the music was not tried.
