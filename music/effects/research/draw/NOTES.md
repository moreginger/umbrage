# Her bow creaking as she draws it
Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## Round 2: d, e, f
The author: "B is best, but needs another round", without saying what is wrong; b is in the game. Measured weaknesses of b, each a guess at the reason:
- 8 slips take turns, 30 times in all. Two slips of b are typically 0.80 alike (1 is a copy); in a, 0.35.
- It ends at 0.39 s, though a full draw takes about 0.5 s, and it goes silent twice. Its tone hardly rises: 966 to 1,206 Hz.
- Nothing in it is a bow: no string, and no body that all slips share.
All three now draw on 36 slips, 14 of boards and 22 of the old chair of a, ordered from dull to bright. A slip that comes twice is at least four places on.
- `d.wav`, 0.48 s, 4,012 bytes, **first choice**: against copies and the ratchet. Still b's three creaks, with uneven gaps and loudness, 37 slips.
- `e.wav`, 0.48 s, 4,012 bytes: against the floorboards. Slips x 1.2 to 1.45, less below 380 Hz, all through one calculated body (640, 1,380, 2,250 Hz),
  and a quiet calculated string that tightens from 230 to 400 Hz. The slips themselves set it going, so it has no start of its own and adds no click.
- `f.wav`, 0.50 s, 4,144 bytes: against an unclear strain. One pull, never stopping: about 70 slips a second at first, 160 at the end.

| | slips alike | unevenness of gaps | longest gap | level first, last 0.1 s | centre first, last 0.05 s | first 0.17 s: slips, level |
|---|---|---|---|---|---|---|
| b | .80 | .44 | 43 ms | -18, -12 dB | 966, 1,206 Hz | 10, -17.2 dB |
| d | .42 | .55 | 41 | -17, -14 | 860, 1,987 | 9, -16.6 |
| e | .37 | .47 | 32 | -18, -13 | 1,219, 1,656 | 11, -18.2 |
| f | .41 | .37 | 19 | -18, -13 | 781, 2,176 | 11, -18.9 |

Cut at 0.17 s, d has given one creak and most of the second, like b; e the same; f only its slow, even start. So f is the weakest on short shots and the nearest to a ratchet there.
Average difference in dB as below: b-d 4.3, b-e 7.2, b-f 4.6, d-e 6.4, d-f 2.7, e-f 6.5. So d and f are near each other in tone and differ in shape. All are 14 dB or more from loose/a, swing/d and brambles/b.
Tried: a start 13 dB below the end (f) and deeper gaps (d), too faint for a short shot; the string twice as loud (e), a plain note; three chair slips above 2 kHz, a squeak.
Uncertain: whether the last 0.1 s, brighter than b, is strain or a squeak; whether e's string is heard, or sounds calculated. A grip of leather was not tried.

## What the sound is made of
- A creak is a run of tiny slips: two surfaces stick, load up, and let go, again and again. In a simple model of it, pressing harder makes each stick last longer, so the slips come slower ([van den Doel's creaking demo](https://www.cs.ubc.ca/~kvdoel/jass/creaking/creaking.html), read as a search summary only). So a real strain need not speed up.
  That slips which quicken and rise sound like growing tension is my assumption.
- Sound makers use a "creak box": rope wrapped tightly round a wooden rod. Tension, rope and grip change the pitch ([Boom Box Post](https://boombox-post.squarespace.com/blog/2023/4/10/lunch-an-learn-how-to-make-a-creak-box)).
- No recording of a bow being drawn was found: in FSD50K, bows are only shot. All three are stand-ins.
- Measured here: slow slips stand apart as ticks (up to about 50 a second), and near 100 a second and above they join into a note. Even spacing risks a ratchet, one steady run a door.
- In the game the shortest shot lets go about 0.17 s after the creak starts, and a full draw takes about 0.5 s.

## Round 1 (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.35 s, 2,908 bytes, first choice in round 1. One recording, nothing added: an old wooden chair taking a weight. Three slips, six more, then they run together into a tight creak.
  Speed climbs from x 0.90 to 1.09, and 0.055 s of near silence after the third slip is left out. The most irregular, so the furthest from a ratchet.
- `b.wav`, 0.39 s, 3,260 bytes. Eight real slips of creaking floorboards, set in calculated time: three creaks of 5, 8 and 17 slips, each longer, faster, higher and louder.
- `c.wav`, 0.34 s, 2,840 bytes. One recording, its pauses shortened: a leather shoe being rubbed. Three low creaks, the last the longest. Grip and glove more than wood; much the lowest.

| | loudness by thirds, dB | centre by thirds, Hz | below 300 | 300-1k | 1-2k | above 2k | dip between slips | average level |
|---|---|---|---|---|---|---|---|---|
| draft | -20, -15, -14 | 775, 871, 931 | .04 | .60 | .29 | .07 | 14 dB | -15.7 dB |
| a | -17, -16, -13 | 1,367, 1,491, 1,569 | .02 | .21 | .57 | .19 | 9 | -14.7 |
| b | -18, -16, -13 | 983, 1,068, 1,179 | .06 | .31 | .58 | .05 | 23 | -15.0 |
| c | -13, -14, -10 | 667, 635, 669 | .13 | .76 | .07 | .04 | 14 | -12.0 |

Average difference in dB over 12 bands and 8 moments: a-b 9.5, a-c 14.0, b-c 15.1.
Not used: cable 330247, doors 402464, 376477 and 125956, toy 185830, chairs 264135, 264142, 264154 and 371023, tree 95264, forest 405137, boot 327921, ship 73257 (notes, ratchets or steady noise).

## Sources, all CC0, fetched 2026-12-23
From FSD50K: https://huggingface.co/datasets/Fhrozen/FSD50k, clips/dev/NUMBER.wav (248258: clips/eval). **Licence from FSD50K's metadata, not from the Freesound pages.
Check those by hand before release**, at https://freesound.org/s/NUMBER/
- `source-chair` 4.64-5.10 s, `source-chair2` 5.44-6.04 s: 159645 "CHAIR,_WOODEN_SQUEAKS2.wav", rightpurdy (a, d, e, f)
- `source-boards` 0.33-0.97 s, `source-boards2` 1.86-2.33 s: 248258 "floorboards creaking", stondi (b, d, e, f)
- `source-leather` 6.44-6.70 s, `source-leather2` 4.54-4.72 s: 127555 "Leather.wav", romulofs; also tagged sneaker and rubber (c)
Remake: `python3 -I make.py`, or with the three fetched files to cut again. It needs `../roar/make.py`.

Uncertain in all: how they sound, and whether any tires, once per shot. The cut to `loose` and the mix with the music were not tried.

## Round 3, 2026-12-23: "Bow: Try B but lower pitch"
Measured only. All use b's own slips. `g` and `h` keep b's timing and length and play each slip at 80% and 64% of the speed, about 4 and 8 semitones down.
`i` is all of b at 74%, about 5 semitones down, so its creaks also come further apart, and it lasts 0.50 s. Same source as b: FSD50K 248258, stondi, CC0.
