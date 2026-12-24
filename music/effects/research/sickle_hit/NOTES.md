# Her sickle biting into the beast
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
- Film and game sound people build a stab in layers: a blow for weight, and the cutting of something wet and firm for the flesh. A boxing glove is one
  source named for the weight; cabbage, celery and melon for the cut. [Krotos](https://www.krotosaudio.com/?p=28652) (search summary only: the page itself had no such text when read)
- Watermelon pulp cut with a knife makes the flesh, and works best with the knife's ring; cabbage gives a "crunching stab".
  [No Film School](https://nofilmschool.com/2016/11/tips-how-record-gory-stabby-sound-effects-your-horror-film) (read through a page summariser)
- Measured here. Meat chopped at a market stall: full loudness in about 10 ms, 10 dB down 40-60 ms after the blow starts, most energy at 200-1,000 Hz.
  A knife stabbed into a melon: a hard start, about 10 dB softer within 10 ms, then some 80 ms of wet friction, then the blade's faint ring at about 2.6 kHz and other pitches.
- So: a hard broad start, weight at 200-600 Hz (below that a small speaker loses it), and a short stretch of friction, which says "blade" where a bare thud says "fist".
  The ring is left out, because ringing metal belongs to the parry.
- The draft has .77 of its energy between 100 and 300 Hz, nearly all in one steady tone, and loses 6 dB on a small speaker. The draft of the arrow is built the same way.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.20 s, 1,672 bytes, **first choice**. Two real cuts starting together: the meat chop below about 1.1 kHz, the melon stab above 900 Hz, its friction
  brought up and stopped at 0.1 s, before the ring. The only one with both weight and a cut in 0.2 s.
- `b.wav`, 0.20 s, 1,672 bytes. One recording, nothing added: another chop from the same clip, x 0.94, upper half brought up. Dry and single, like the roar that won.
  Loudest, and surest on a small speaker, but more a chop on a board than a cut.
- `c.wav`, 0.27 s, 2,256 bytes. The chop, then the blade drawn through: slash foley slowed to x 0.72 so that it stays below 3.7 kHz. The clearest slice and
  the furthest from everything else, but the longest tail, so it covers the start of the roar of pain most.

| | peak at | 10 dB down by | 20 dB by | 100-300 Hz | 300-1k | 1-2k | above 2k | lost on a small speaker | loudness |
|---|---|---|---|---|---|---|---|---|---|
| draft | 15 ms | 61 ms | 102 ms | .77 | .03 | .09 | .09 | 6.0 dB | -14.3 dB |
| a | 12 | 57 | 95 | .26 | .42 | .19 | .13 | 1.3 | -14.7 |
| b | 8 | 58 | 95 | .06 | .62 | .28 | .04 | 0.4 | -11.5 |
| c | 13 | 135 | 169 | .24 | .29 | .19 | .28 | 1.2 | -12.1 |

All three pass half of their peak within 2 ms.

## How far from the other sounds
Average difference in dB over 12 bands and 8 moments. The others are still drafts, so repeat this when they are replaced.

| | b | c | arrow in the beast | arrow in wood | parry | brambles |
|---|---|---|---|---|---|---|
| a | 3.5 | 7.8 | 9.6 | 10.4 | 14.2 | 9.0 |
| b | - | 8.6 | 8.9 | 8.8 | 12.9 | 7.7 |
| c | - | - | 14.9 | 16.3 | 11.8 | 9.2 |

a and b are the closest pair, so the real choice may be between those two and c. To keep the arrow apart, make it a short dry thud with no friction after it.

## What was tried
- Earlier cuts of a had too little melon, or were only 2.6 dB from b. Not used: the splats 360942 and 361030 (.41 below 100 Hz in one, long wet tails), "knife stabs" 259559 (nearly all above 2 kHz), lettuce 125521 (a click near 1.4 kHz),
  sliced meat 360796 (slow sawing), a fist in a hand 413292 (a 10 ms click), a wet cloth 328816 (far too quiet).
- OpenGameArt and Kenney refused the visits, so neither the 20 sword sounds nor Kenney's impacts were looked at. The RPG Sound Pack is on this machine, but no licence for it
  is recorded in the notes and its page refused too, so it wasn't used.

## Sources, all fetched 2026-12-23, all CC0
From FSD50K, clips/eval/NUMBER.wav: https://huggingface.co/datasets/Fhrozen/FSD50k. **Licence from FSD50K's metadata, not from the Freesound pages. Check those by hand before release.**
- `source-chop.wav` 2.20-2.50 s, `source-chop2.wav` 3.38-3.68 s: "chopping_meat.wav" by helenacm, Freesound 101733. The Boqueria market, Barcelona.
- `source-melon.wav` 0.46-0.70 s: "Knife Stab.wav" by neilsher, Freesound 411743. A knife stabbing a melon.
- `source-slash.wav` 0-0.30 s: "slashkut.wav" by Abyssmal, Freesound 35213. A knife slashing in flesh, foley.

Remake: `python3 -I make.py`, or with the three fetched files (101733, 411743, 35213) to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether the two layers of a fuse into one bite, whether b reads as a kitchen, and whether c's slice reads as cloth or air.
- The meat recording clips at its peaks (28 samples in the chop of a and c, 138 in b's), which may be heard as a harder edge.
