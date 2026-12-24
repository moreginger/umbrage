# Her bow letting an arrow go
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
- The string gives most of its energy to the arrow, then stops hard against its own length. What is left shakes string and bow. A thesis that recorded a recurve bow
  found only 120 Hz, weakly 240 Hz, above the noise, and took it for the string swinging sideways; the author says the sound comes after the arrow has gone.
  [Mosawi, 2021](https://odr.chalmers.se/bitstreams/9cd9358b-5021-421e-86bc-b548149cb6dd/download), section 3.1
- The first milliseconds are the loudest ([patent for a string silencer](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6237584), read as a search summary only).
- Measured here, two shots of a real longbow (394185, 394178): a broad slap in two or three touches within 25-30 ms, then 15-20 dB down by about 40 ms,
  leaving a weak low hum (147 and 184 Hz in 394185). So a real bow is a slap with hardly any twang.
- A third (394180, with the arrow passing the microphone) holds tones near 545, 845 and 1,590 Hz that sag in pitch, and swells again after about 80 ms.
- The draft has nearly half its energy below 300 Hz, where a small speaker is weak, and a plain buzzing string.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.21 s, 1,756 bytes, **first choice**. A real longbow shot at x 1.12 for a smaller bow, with a calculated, quickly damped string at 205 Hz under it,
  and a whip of air that falls from about 1.7 to 1.1 kHz as the arrow leaves. The only one with all three parts: slap, string, arrow.
- `b.wav`, 0.17 s, 1,420 bytes. One recording, nothing added: another shot, at its own speed. The driest, shortest and most real, but mostly a slap.
- `c.wav`, 0.23 s, 1,920 bytes. One recording, nothing added, at x 1.15: release and arrow passing. The most twang, sagging in pitch. The longest, so the most likely to tire
  and to lie under the arrow's hit.

| | peak at | 10 dB down by | 20 dB by | below 300 | 300-1k | 1-2k | above 2k | centre | average level |
|---|---|---|---|---|---|---|---|---|---|
| draft | 1 ms | 69 ms | 153 ms | .47 | .18 | .10 | .26 | 1,025 Hz | -13.4 dB |
| a | 3 | 57 | 82 | .16 | .30 | .35 | .19 | 1,200 | -15.2 |
| b | 1 | 25 | 82 | .05 | .45 | .28 | .22 | 1,349 | -15.8 |
| c | 5 | 114 | 181 | .13 | .58 | .24 | .05 | 974 | -14.4 |
| swing/a | 33 | 63 | 96 | .00 | .01 | .92 | .08 | 1,599 | -14.0 |

"Down by" is the last moment above that level. Average difference in dB over 12 bands and 8 moments:

| | b | c | swing/a | sickle_hit/a | parry/c | arrow_hit (draft) | arrow_wood (draft) |
|---|---|---|---|---|---|---|---|
| a | 4.0 | 7.8 | 12.3 | 4.2 | 13.7 | 7.6 | 8.6 |
| b | - | 9.7 | 10.4 | 5.3 | 12.5 | 5.3 | 6.6 |
| c | - | - | 16.9 | 8.1 | 15.9 | 12.5 | 14.6 |

All are far from the swing, which starts softly and has no body. **The nearest is the sickle's hit**, for a and b: both are short broad thumps. c is the safest there.

## What was tried
- First a: more low string, slower start (peak at 13 ms), 73% below 1 kHz. Too near a thud, so the first touch was lifted and the lows cut.
- Second a: the whip later and louder. It stood apart as a second event at 80 ms, so it now starts at 22 ms and is 3 dB quieter.
- Not used: 394181 arrow passing (very quiet, near its noise), 249160 compound bow (release and hit only 0.2 s apart), 394004 bamboo swishes and 391446 slotted spoon (low, slow),
  418229 spring release (quiet, several clicks), 82801 ruler (mostly below 100 Hz), 65734 crossbow for a game (CC BY, dense, long).
- OpenGameArt refused the one search made, so it was left.

## Sources, all CC0, fetched 2026-12-23
From FSD50K: https://huggingface.co/datasets/Fhrozen/FSD50k, clips/eval/NUMBER.wav (394873: clips/dev). **Licence from FSD50K's metadata, not from the Freesound pages.
Check those by hand before release**, at https://freesound.org/s/NUMBER/
- `source-loose` 0.085-0.26 s: 394185 "Arrow  Loose.wav", saturdaysoundguy (a)
- `source-release` 0.055-0.305 s: 394178 "Longbow Release 1.wav", saturdaysoundguy (b)
- `source-flyby` 0.04-0.36 s: 394180 "Arrow Loose and Flyby", saturdaysoundguy; its author says it was cleaned and equalised (c)
- `source-throw` 0.08-0.23 s: 394873 "Throw 1.mp3", by Pinball_Wiz, says the description; uploader given as deleted_user_6479820 (a)

Remake: `python3 -I make.py`, or with the four fetched files to cut again. It needs `../roar/make.py`.

## Uncertain
- How they sound: whether a's string and air join the slap or sit beside it, whether b is only a slap, whether c's tones are a twang or a "boing", and whether any tires.
- The mix with the creak before, the hit after, and the music was not tried.
