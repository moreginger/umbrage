# The roar: the beast commits to an attack

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What a roar is made of
- Pitch: lions about 40 to 200 Hz, tigers 83 to 246 Hz (average 158); single roars last 0.5 to 1.5 s. [Klemuk and others, 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3206895)
- In the clips here, energy is mostly between 200 and 2,000 Hz, not at the pitch itself. The voice is broken up by fast irregular pulses, seen as upright stripes.
- The strongest resonance rises and falls (about 500 to 850 Hz in the snarls), which fits a mouth opening and closing. The draft has no clear arc like this.
- Films layer animals and change their speed: Jurassic Park's T. rex used a baby elephant, a tiger and an alligator. [Discover](https://www.discovermagazine.com/the-animals-hiding-in-a-t-rexs-roar-37971) (read as a search summary only)
- Slowing a recording lowers pitch and resonances together, so the animal seems bigger. That is done here.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 1.08 s, 9,032 bytes, **first choice**. A dry monster snarl slowed to 84% speed (x 0.84), with a tiger at x 0.80 behind it. Rough, quick to start, arc in the first 0.4 s.
- `b.wav`, 1.16 s, 9,700 bytes. Real animals only: a lion at x 0.74 and a tiger at x 0.95. The most tonal, with a steady line near 200-240 Hz. Could read as a bellow, and is nearest to the draft pain roar.
- `c.wav`, 1.04 s, 8,696 bytes. One snarl at x 0.88, nothing layered. A growl of 0.2 s breaks open into the roar. Strongest on small speakers, least low weight.

| | half loudness at | below 100 Hz | 100-300 | 300-1k | 1-2k | above 2k | lost below 300 Hz | roughness |
|---|---|---|---|---|---|---|---|---|
| draft | 117 ms | .28 | .47 | .14 | .08 | .04 | 6.4 dB | .48 |
| a | 33 ms | .01 | .26 | .45 | .21 | .07 | 1.9 dB | .54 |
| b | 21 ms | .00 | .44 | .41 | .14 | .02 | 2.7 dB | .20 |
| c | 13 ms | .01 | .07 | .72 | .09 | .12 | 1.1 dB | .67 |

"Lost" is the drop in level through a filter standing in for a small speaker. "Roughness" is the share of loudness changes at 25 to 150 per second.
Against the draft pain roar (300-1k .68, roughness .22, a clean falling tone), a and c are much rougher and longer.

## What was tried
- First cuts kept the quiet lead-in: a took 135 ms to reach half loudness, c had half a second of growl. Both were cut closer.
- The lion alone: almost nothing above 1 kHz and flattened peaks, so it got a treble lift and a tiger on top.
- The tiger alone: heavy cage echo, which smears into plain noise. Used only behind something else.
- Yellowstone grizzly: jaw pops and huffs, no roar. Stilgar's growls: little above 1 kHz. Rubberduck's and Ogrebane's packs: mostly under 1 s.

## Sources, all fetched 2026-12-23, licence read on each item's page
- `source-snarl.wav`: monster-snarl-5.ogg, 8.92-10.02 s. "Monster snarls" by Darsycho, CC0. https://opengameart.org/content/monster-snarls
- `source-attack.wav`: monster-snarl-attack.ogg, 12.86-13.91 s. Same page, author and licence.
- `source-tiger.wav` 60.09-61.04 s, `source-tiger2.wav` 53.06-54.16 s: "Angry tiger.wav" by schots, CC0. https://freesound.org/people/schots/sounds/439280/
  fetched from https://commons.wikimedia.org/wiki/File:439280_schots_angry-tiger.wav (Freesound needs an account to download)
- `source-lion.wav`: 4.95-6.05 s. "Lion raring-sound1TamilNadu178.ogg" by தகவலுழவன் (Info-farmer), public domain, own recording of a captive lion.
  https://commons.wikimedia.org/wiki/File:Lion_raring-sound1TamilNadu178.ogg

Remake: `python3 -I make.py`, or with the four fetched files (snarl-5, snarl-attack, tiger, lion) to cut the clips again.

## Uncertain
- How they sound, above all whether the layers in a fuse into one animal, and whether b is a roar or a moo.
- Darsycho doesn't say how the snarls were made (animal, voice or processed).
- Avoided: Commons "Lion sound effect.wav", "Tiger sound effect.wav" and other animals by Zagzav12, marked CC0 and "own work". One new account
  holding many dangerous animals may not own them. This is a suspicion, not a finding.
