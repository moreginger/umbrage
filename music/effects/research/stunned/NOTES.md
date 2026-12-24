# Stunned: the beast hits the heroine and she loses one heart

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
- Acted pain rises in pitch, pitch range, loudness and roughness as the pain gets worse (search summary only, paper not read).
  So one lost heart should be short and only partly rough, leaving the long, rough cry for `falls`.
- In the pack used here, one performer acted both. Two of her three Type 2 "damaged" cries start at or near their highest pitch and
  drop into breath. All three "attack" cries climb first, then fall. That start is what I used to tell hurt from attack.
- Breath knocked out: the voice lines fade while the noise goes on. The draft has no such change, and little above 1 kHz.
- A blow on a body is dull. Below 130 Hz is lost here, so the thump is kept to about 130 to 520 Hz.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.24 s, **first choice**. One recorded "damaged" cry x 1.06 (speed, so pitch and resonances together), nothing added.
  About 510 Hz falling to 300, turning to breath. Dry and single, like the roar that won.
- `b.wav`, 0.24 s. Another woman's real grunt x 1.10, falling more steeply and breaking up, over a thump. Darker, more "ugh".
- `c.wav`, 0.29 s. The thump first, then mostly breath with a little voice in it, x 1.06. Same performer as a. The most winded, the least voice.

| | half loudness at | below 300 | 300-1k | 1-2k | 2-3.7k | lost on a small speaker |
|---|---|---|---|---|---|---|
| draft | 0 ms | .16 | .80 | .03 | .01 | 0.8 dB |
| a | 19 ms | .00 | .67 | .11 | .21 | 0.2 dB |
| b | 19 ms | .10 | .44 | .43 | .03 | 0.5 dB |
| c | 34 ms (the voice waits 20) | .20 | .45 | .07 | .26 | 1.2 dB |

Against her brother: his cries (`../wards/a`, `b`) climb and last twice as long, with fire after them. Hers fall at once and stop.
`wards/b` is the same performer as a and c here (her Type 3 voice), so a and `wards/a`, the real boy, are the safest pair.

## Sources, all fetched 2026-12-23
- `source-damaged2.wav` (Type 2/damaged2.wav, 0-0.33 s) and `source-damaged1.wav` (Type 2/damaged1.wav, 0-0.40 s): "RPG Voice Starter Pack"
  by Cici Fyre, CC0, read on the author's page https://cicifyre.itch.io/rpg-voice-starter-pack
  The files are the copy fetched for `wards` from https://opengameart.org/content/female-rpg-voice-starter-pack
- `source-grunt.wav`: "grunt.wav" by Reitanna, 0.05-0.37 s, CC0. Freesound 242623.
- `source-impact.wav`: "weird impact.wav" by Reitanna, 0.07-0.27 s, CC0. Freesound 244757.
  Both came from FSD50K, a public research copy, clips/dev/NUMBER.wav: https://huggingface.co/datasets/Fhrozen/FSD50k
  Their licence was read in FSD50K's own metadata, **not on the Freesound pages**. Check those before release.

Remake: `python3 -I make.py`, or with the four fetched files (damaged2, grunt, damaged1, impact) to cut the clips again.

## Not used, and why
- Freesound's robots.txt shuts out Claude's crawler by name. I saw that after reading three of its pages, and then stopped. Nothing was downloaded from it.
- **Worth Tim fetching by hand:** "Girl Taking Damage" by mvVoiceActing, CC0, 14 s of pain cries by one voice, tagged girl and woman.
  https://freesound.org/people/MadamVicious/sounds/218190/ It could supply `stunned` and `falls` together. A comment says a game, Nun Massacre, used it.
- Also there: "Fighting Game grunts - young female" by AderuMoro, CC BY 4.0, 17 s with death cries. https://freesound.org/people/AderuMoro/sounds/213295/
- Type 1/damaged1 and 3 climb to 760-890 Hz, like a squeal. "pain: ouch" (Freesound 234039) is CC BY and rises first. A 10-year-old's scream (219658) is a scream.

## The same voice elsewhere
- If a or c wins. `falls`: Type 2/damaged3 (0.26 s, holds about 440 Hz, then breath), slowed or bent down at the end; it is short for 0.5 s.
  Jump: Type 2/jump1 (0.12 s) or jump3 (0.15 s). Keep x 1.06 for all.
- If b wins. `falls`: Reitanna "SCREAMAH" (343954, 0.42 s, turns rough, then falls) is the best shape for it that I found; "cracky ah" (344028) is longer.
  Jump: "pleased oh!" (242663, 0.2 s) or "grunt2" (242622, 0.2 s). All CC0 in FSD50K's metadata. Keep x 1.10 for all.

## Uncertain
- How they sound: whether a is a hurt cry or a squeak, whether the thumps read as a blow or a click, and whether c is too faint in voice over music.
- Age. Both are adult women; x 1.06 and x 1.10 are guesses for a girl of 13.
