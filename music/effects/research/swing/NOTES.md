# Her sickle cutting the air

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.
Round 1 was a, b, c. The author: "I think all of them are a bit too short and high pitched". Round 2 is d, e, f: longer and lower. a, b and c are unchanged.

## Round 2 (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `d.wav`, 0.32 s, 2,676 bytes, **first choice**, the lowest and longest. One real sword swipe at x 0.86, nothing layered, no moving filter: the main band falls by itself
  from about 1.15 kHz to 720 Hz in 0.1 s, then a thin tail. Everything below about 500 Hz is filtered out, to keep it a thin edge and not a paw.
- `e.wav`, 0.26 s, 2,148 bytes. Exactly a (round 1's first choice) slowed like a tape to x 0.70, for direct comparison. A steady band near 1 kHz, the shortest tail of the three.
- `f.wav`, 0.28 s, 2,340 bytes, the highest and airiest. b's recording at x 0.56. The fall from 1.5 to 0.9 kHz is helped by a moving filter, and the tail is brought up a little.

| | length | peak at | 10 dB down by | 20 dB by | level at 100 ms | below 300 | 300-1k | 1-2k | above 2k | centre |
|---|---|---|---|---|---|---|---|---|---|---|
| a | 0.18 s | 34 ms | 52 ms | 81 ms | -24 dB | .00 | .01 | .92 | .08 | 1,600 Hz |
| d | 0.32 | 40 | 96 | 149 | -12 | .00 | .57 | .39 | .04 | 994 |
| e | 0.26 | 48 | 73 | 110 | -15 | .00 | .34 | .62 | .04 | 1,129 |
| f | 0.28 | 43 | 87 | 129 | -15 | .00 | .03 | .95 | .02 | 1,416 |
| beast_swing/b | 0.24 | 61 | 113 | 133 | -10 | .28 | .32 | .28 | .13 | 933 |
| beast_jump/e | 0.38 | 14 | 21 | 326 | -3 | .16 | .69 | .10 | .04 | 689 |

- Apart from the beast's swing: d's centre is nearly as low, but it has nothing below 300 Hz (the paw has 28%), one falling streak and not three claws, and peaks 20 ms earlier.
  Apart from its jump: one early peak and a fall, where the jump holds its level for 0.25 s.
  Average difference in dB over 12 bands and 8 moments: to the swing d 10.1, e 10.0, f 10.4; to the jump 12.1, 15.8, 15.8. To each other 2.9 to 5.3.
- The loudest moment comes at 40-48 ms and only a tail 12-15 dB lower is left at 100 ms, for a hit or parry to cover.
- Tried: d at x 0.92 (centre 1,048 Hz, too near e) and f at x 0.60 (1,533 Hz, still high). Two softer, longer whooshes (402195, 402203) were made in a music program: one even hiss, one mostly a low hum.
## What the sound is made of
- A blade sheds small whirls of air. They give a band of noise centred near 0.2 x speed / thickness, with little below it and a slope above. As the blade speeds up,
  the centre and the loudness rise together. A katana 5 mm thick at 24 m/s measured about 960 Hz in a wind tunnel, with a second, weaker sound at 6-9 kHz (lost at our rate).
  [Selfridge and others, 2017](https://mdpi.com/2076-3417/7/11/1177) (read through a page summariser)
- By that rule a blade 2-3 mm thick at 20-25 m/s sits at 1.3-2.5 kHz. That was the aim of round 1: above the paw (200-300 Hz) and the claws (1.2-1.7 kHz), below our limit.
- Measured here, a real sword (Freesound 180832, 180834, 180837): centre 1.1-1.3 kHz, falling by about half during the swing, but only 21-28 dB above the room.
  Seven clean swishes: loud for only 30-60 ms, loudest after 10-35 ms, then a quiet tail in a narrow band.
- So the draft has the wrong shape: it is loudest at 91 ms, about when a hit can follow, and rises to 3 kHz, where it is plain hiss.
## When it is heard
`control.h` starts it as the swipe begins, and a hit can follow from about the third update. Round 1 is 10 dB down by 65 ms, round 2 by 73-96 ms.
## Round 1
- `a.wav`, 0.18 s, 1,504 bytes, that round's first choice. One recording at its own speed. A clear band at 1.5 kHz, a quick broad start, a thin tail. A moving filter helps its centre to fall.
- `b.wav`, 0.17 s, 1,420 bytes. The brightest and sharpest, nearest to the draft in colour. The recording is almost plain hiss, so the fall from 2.9 to 1.3 kHz is mostly the filter's.
  The most "blade", and the most likely to tire, or to be lost on a dull speaker.
- `c.wav`, 0.14 s, 1,168 bytes. Built like the beast's swing that was chosen: one thin stick swish, speeded up x 1.8 to 3.3 in five overlapping copies along an arc.
  The clearest fall in pitch (about 2 to 0.8 kHz) and the smallest file. Its family likeness to the beast's claws may be a gain or a confusion.

Centres: a 1,600, b 2,483, c 1,675 Hz (the draft 2,746). Loudest at 33-34 ms (the draft 91), 20 dB down by 78-98 ms. Nothing below 300 Hz.
## What was tried in round 1
- About 80 clips from FSD50K tagged as swishes, swords or whips were measured. Not used: 394877 "light sword" (clean, but centred at 900 Hz and very short), 388281, 395418, 395265 and 395266
  (like a, but lower or duller), 402195 (even hiss for 90 ms), staffs and bamboo (300-550 Hz), 180832-180837 (room noise, CC BY).

## Sources, all fetched 2026-12-23, all CC0
From FSD50K, clips/dev/NUMBER.wav: https://huggingface.co/datasets/Fhrozen/FSD50k. **Licence from FSD50K's metadata, not from the Freesound pages. Check those by hand before release.**
- `source-multi.wav` 0.87-1.10 s: "Multi- Swish", Freesound 394103. `source-sword.wav` 0-0.25 s: "Sword Movement Single 3", Freesound 395264.
  Both by Pinball_Wiz, says the description; the uploader is given as deleted_user_6479820.
- `source-stick.wav`: swish-12.wav, all of it. "Swishes Sound Pack" by artisticdude, CC0 (read on its page for the beast's swing). https://opengameart.org/content/swishes-sound-pack
- `source-swipe.wav` 4.16-4.52 s: "Sword Swipes", Freesound 380488, uploader Pinball_Wiz (round 2, d). https://freesound.org/s/380488/ (page not opened)

Remake: `python3 -I make.py`, or with the three fetched files (394103, 395264, swish-12) to cut round 1 again, or with 380488 for `source-swipe`. It needs `../roar/make.py`.
## Uncertain
- How they sound: whether d is still light enough beside the beast, whether e and f are soft or dull. Whether a reads as a blade or a stick, whether b is only hiss, whether c chirps, and whether any tires after a hundred swings.
- Where the recordings came from: the metadata says nothing of how they were made.
