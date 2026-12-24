# The roar of pain: an arrow or the sickle hurts the beast

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What a cry of pain is made of
- A strained voice stops behaving: the pitch jumps suddenly, tones at half the pitch appear, or it breaks into noise. A review of vertebrate calls
  proposes these as signs of high arousal in aggression, distress and pain. Its direct evidence on pain is for noise, in babies' cries, not for pitch jumps.
  [Review, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC11966157/)
- Noise alone can't separate pain from the attack, since the attack roar is already noise. So here the difference is a clear tone: high at once, then falling.
  That choice is mine, from the shape asked for, and isn't taken from a study.
- The lion recording holds a real example: 0.9 s in, its voice breaks upwards into a clear tone for 0.3 s (strong lines near 560 and 800 Hz), then drops to about 270 Hz and falls.

## Round 2: "I like B best, but it's not perfect" (b.wav is in the game now)
The author didn't say what is wrong with b. These are its weak points as measured, each a guess at the reason:
- It is nearly a pure falling tone (tone .85, roughness .08), which may read as a howl. Roar c, the one chosen, is .31 and .22.
- Its lion recording is squashed flat: in its loudest 0.2 s the peaks stand only 3.5 dB above the average (cow 7.3, second lion 10.7).
- It has no weight at the start: 0% of the first 0.2 s is below 300 Hz. What it has there comes later, in the tail.
- It is long: 14% of the energy comes after 0.4 s, and half loudness takes 11 ms.
New candidates. All keep b's shape: a voice that jumps up in the first 0.06 s and then falls.
- `d.wav`, 0.68 s, 5,684 bytes, **first choice**. Less howl, more kinship. b's lion, equally loud with the open part of the very snarl of roar c. Nearest to b.
- `e.wav`, 0.66 s, 5,516 bytes. More weight, shortest tail. A second lion's short burst under b's lion, with b's bark for the top. Furthest from b.
- `f.wav`, 0.70 s, 5,852 bytes. A clean recording: a cow screaming, slowed and bent as b was, with roar c's snarl for the throat. No lion.
  Two clear lines, near 900-1,100 and 450-500 Hz at first. It holds its voice longest, so it is the one that could still read as a howl, or as a cow.

| | half loudness at | below 300 Hz | 300-1k | 1-2k | above 2k | roughness | tone | below 300, first 0.2 s | after 0.4 s | dB from b | dB from roar c |
|---|---|---|---|---|---|---|---|---|---|---|---|
| b | 11 ms | .14 | .76 | .07 | .04 | .08 | .85 | .00 | .14 | 0 | 8.8 |
| d | 3 | .05 | .67 | .19 | .09 | .17 | .45 | .01 | .06 | 6.0 | 8.1 |
| e | 7 | .16 | .67 | .12 | .05 | .13 | .35 | .11 | .02 | 8.2 | 10.0 |
| f | 4 | .02 | .77 | .15 | .07 | .14 | .64 | .01 | .18 | 6.6 | 8.5 |
| roar c | 10 | .08 | .72 | .09 | .12 | .22 | .31 | | | 8.8 | 0 |

Measured anew, so don't compare with round 1's figures. "dB from" is the average difference over 16 bands and 7 moments of the first 0.6 s.
- With the thud (arrow_hit a, sickle_hit a) starting 0, 0.05 or 0.1 s earlier at the same peak, 96% or more of each roar's first 0.2 s lies where it is louder than the thud. b is as good, so this doesn't choose between them.
- At 1.35 times the speed: d 0.50 s, e 0.49, f 0.52 (b 0.62). The strongest line starts near 1,200 to 1,600 Hz and falls to 280-410. Whether it then sounds like a smaller animal needs an ear.
- Tried: the second lion alone for e. No clear tone, dark, 11.2 dB from b, so out of the family. First f fell too little and faded later.
- Looked at, not used: 97380, 97381 lions (CC BY, distant, noisy); 149190 tiger (CC BY, overloaded); 347258 tiger (CC BY, noisy); 35142 elephant, 57181 camel (CC BY, steady);
  Jarred Gibb's pig screams 233149-233155 and cow moans (CC0, steady, no break upwards).
- FSD50K 270383 is settled: its source, 223978 "Lion lament" by roman_cgr, is itself in FSD50K and marked CC0. Both are clean but swell slowly and are dark, so neither is used.

## Round 1
- `a.wav`, 0.76 s, 6,356 bytes. A short bark by the performer of the roars, with b's lion over it, speed x 1.35 falling to x 0.75.
- `b.wav`, 0.84 s, 7,024 bytes. Mostly the lion, with a little bark for breath. **The author's favourite.**
- `c.wav`, 0.70 s, 5,852 bytes. The snarl of roar a bent from high to low, with a made creature scream. Hoarse, little tone.
- First cuts started on the high note, so no jump was visible. Rubberduck's `hurt` and Ogrebane's pack: mostly small creatures. Stilgar's growls: nothing much above 1 kHz.

## Sources, all fetched 2026-12-23
- `source-cow.wav`: 1.30-2.02 s of FSD50K 365134 "Cow Scream", gibarroule, CC0. `source-burst.wav`: 12.55-13.30 s of 69571 "Lions two.mp3", Bidone, CC0.
  https://huggingface.co/datasets/Fhrozen/FSD50k, clips/dev/NUMBER.wav. **Licence from FSD50K's metadata**: check by hand before release, at https://freesound.org/s/NUMBER/
- `source-open.wav`, `source-bark.wav`: monster-snarl-attack.ogg, 12.86-13.91 and 3.38-4.18 s. `source-snarl.wav`: monster-snarl-5.ogg, 8.92-10.02 s.
  "Monster snarls" by Darsycho, CC0, read on its page. https://opengameart.org/content/monster-snarls
- `source-lion.wav`: 0.82-1.92 s. "Lion raring-sound1TamilNadu178.ogg" by தகவலுழவன் (Info-farmer), public domain, own recording of a zoo lion, edited by its author.
  https://commons.wikimedia.org/wiki/File:Lion_raring-sound1TamilNadu178.ogg
- `source-scream.wav`: scream_01.ogg, 0-0.73 s. "80 CC0 creature SFX" by rubberduck, CC0. https://opengameart.org/content/80-cc0-creature-sfx

Remake: `python3 -I make.py`. Its head says how to cut the clips again. It needs `../roar/make.py`. a, b and c come out unchanged.

## Uncertain
- How they sound: whether two animals fuse into one in d, e and f, whether f is a cow, and whether the author's complaint about b is any of these.
