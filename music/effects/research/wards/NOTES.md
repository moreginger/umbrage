# The ward: her brother shouts and thrusts his torch at the beast

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.
## What the sound is made of
- A small speaker: resonances sit higher as the throat is shorter. A 4-year-old boy measured 11.3 cm, women about 15 cm.
  [Vorperian and others](https://pmc.ncbi.nlm.nih.gov/articles/PMC2597712) (part read; it gave no figure for ages 7 to 9, so "12 to 15% higher than a woman" is my estimate).
- A shout: a fast start, a pitch that climbs then falls, strong overtones from 1 to 3 kHz. The draft has only two strong lines, at about 430 and 860 Hz, and holds them nearly level.
- Fear: the voice breaks and turns rough. The second yell of the boy used here does that from its middle on (seen as grey between the lines).
- A waved torch, as recorded, is a rumble: 80% below 300 Hz, swelling over 0.2 to 0.3 s. The Amiga and small speakers lose that, so the part from 600 Hz up is lifted.
## Second round: d, e and f. The flame of c, three new voices
Tim on c: "the flame swish is good. The yell isn't right." What the measurements suggest is wrong with that yell:
- **Vowel.** The recording is strongest at 450 to 750 Hz, like the half-closed "eh" of "help". The boy's "ha" used in d is strongest at 1,050 to 1,350 Hz, an open "ah".
- **Melody.** It drifts from 350 to 420 Hz and is faded out before it falls. A challenge jumps up and drops at once; a level call that stops short sounds like a cut word.
- **Start.** 28 ms to half loudness, with no "h" or "y" in front of the vowel.
- **Timing.** The voice was not the problem: it already leads, and the flame peaks at 0.27 s. The new voices keep that and are over by 0.28 to 0.32 s.

All three are 0.60 s, 5,016 bytes. From 0.33 s on e and f are identical to c and d differs by less than a step; c's own gains are reused.
- `d.wav`, **first choice**: "hah!" A young boy's single "ha", from a mock-evil laugh. Pitch x 1.05 to 1.2, resonances x 1.06, 0.19 s drawn out to 0.28 s. Already wordless.
- `e.wav`: "yah!" A man's war cry "yargh", resonances x 1.36, pitch x 1.2 to 1.3; its glide and its last fall kept, the middle taken out. The fiercest and roughest.
- `f.wav`: "aah!" A real child's scream cut from 0.88 s to 0.31 s, pitch untouched, one shrill line near 1,600 Hz turned down. Hard start. The most frightened.

| | half loudness at | pitch, start, top, last clear | below 700 Hz | 700-1k | 1-2k | above 2k | loudness, first 0.25 s |
|---|---|---|---|---|---|---|---|
| c | 28 ms | 350, 420, 410 | .19 | .31 | .48 | .02 | -8.4 dB |
| d | 16 ms | 390, 500, 445 | .09 | .05 | .76 | .11 | -7.8 dB |
| e | 35 ms | 400, 595, 535 | .24 | .06 | .50 | .20 | -8.5 dB |
| f | 7 ms | 445, 535, 535 | .18 | .19 | .56 | .07 | -6.7 dB |

Tried: finding one voice level that kept the peak of c made e and f almost silent, since the flame sets that peak. So the voice is set on its own.
Not used: "Boy Scream" (219883, CC BY) and "BOY SCREAM" (222586, CC0), long level screams, ages not given. Reitanna's "HEEH!" (343964, CC0), made to shoo something away in a game, but "ee" and a woman. Children shouting numbers (330844 and on, CC BY): words. LiamG_SFX's battle cries (323079-84, CC BY), level. OpenGameArt refused the one page asked for (403), so its CC0 hero voices were not checked. One boy's voice pack found on itch.io is sold, not free.

**The same performer when `struck`** (none has an acted cry of pain):
- d: the long "bwaaah" that opens the same recording, 0.35-0.75 s: near 590 Hz, falling to 500 and breaking into breath. The best match of the three.
- e: the end of the same yargh, 0.9-1.4 s in `source-yargh.wav`, falling and rough, with the same changes. Good shape, but a groan more than a yelp.
- f: only the last 0.35 s of the same scream (`source-kid.wav` 0.60-0.95 s), a fall from 550 to 315 Hz. Usable, but close to f itself.
Sources, fetched 2026-12-23 from FSD50K (clips/dev/NUMBER.wav). **Licence from FSD50K's metadata**, so check the pages by hand before release:
- `source-ha.wav` 0.85-1.20 s: "Evil Laugh 2.wav" by ecfike, CC0, "a young boy doing an evil laugh". Freesound 137204.
- `source-yargh.wav` 1.12-2.58 s: "Warcry Yarghh! - British Male" by theuncertainman, **CC BY 4.0, must be credited** (read on its page, 2026-12-24). Freesound 402645.
- `source-kid.wav` 0-1.05 s: "kid screaming.wav" by EricSueiro, CC0, some crowd noise behind. Freesound 220815.
Uncertain: whether d still sounds like a laugh or a jeer; whether e is a boy or a small man; whether f is brave at all; and whether drawing out and cutting left a buzz.
## First round: a, b and c (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.56 s, 4,680 bytes. A boy's yell x 1.12 (speed, so pitch and resonances together), climbing to about 430 Hz, then breaking. A real waved torch runs under it and 0.15 s past it.
- `b.wav`, 0.52 s, 4,348 bytes. A woman's battle cry x 1.13, a breathy "hyah" shape at about 515 Hz. Same torch. The brightest, and the only one that was wordless to start with.
- `c.wav`, 0.60 s, 5,016 bytes. The same boy's shorter, steadier yell x 1.12, then the flame bursts out after it, louder: two events, not one.
Tried: quiet lead-ins cut (they took 41 to 57 ms). Toddler "Hey!" (170786): calm. Indian Kid Shouts (165898): noisy. 10-year-old boy (219685): one long scream.
Sources, all fetched 2026-12-23, licence read on each item's own page
Freesound needs an account to download, so its clips came from FSD50K, a public research copy: https://huggingface.co/datasets/Fhrozen/FSD50k (clips/dev/NUMBER.wav).
- `source-boy.wav` 1.00-1.47 s, `source-boy2.wav` 0.17-0.54 s: "yell kid male help help.aiff" by benjaminharveydesign (now bevibeldesign), CC0. https://freesound.org/people/benjaminharveydesign/sounds/316648/
- `source-waving.wav` 3.52-4.27 s: "Waving Torch.wav" by spookymodem, CC0. https://freesound.org/people/spookymodem/sounds/249809/
- `source-pass.wav` 0.62-1.57 s: "23 FIACCOLA PASS.aiff" by lollosound, CC0. https://freesound.org/people/lollosound/sounds/124372/
- `source-woman.wav`: Type 3/attack3.wav, 0-0.39 s. "Female RPG Voice Starter Pack" by cicifyre, CC0. https://opengameart.org/content/female-rpg-voice-starter-pack
Remake: `python3 -I make.py`, or with the seven fetched files (boy, attack3, waving, pass, laugh, yargh, kid) to cut the clips again.
## For the other voices, and still uncertain
- The girl (`stunned`, `falls`): Type 1 or 2 of the same pack. "Little Girl Scream" by annatabernero, a 10-year-old, CC0. https://freesound.org/people/annatabernero/sounds/219658/
- `struck` with b: Type 3/damaged1 to 3.wav, same voice, same x 1.13.
