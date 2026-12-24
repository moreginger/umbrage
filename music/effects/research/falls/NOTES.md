# Falls: the heroine loses her last heart, cries out and drops to the forest floor

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.

## What the sound is made of
- It must be the girl of `../stunned/c.wav`: same performer (Cici Fyre, Type 2), same speed-up, x 1.06.
- Worse than stunned means longer, more voice, and a long fall in pitch and strength. `../stunned/NOTES.md` has the background; no new reading was done.
- A body is not one knock. In the recording used here, a rustle comes about 0.08 s before the blow, and it dies away over 0.3 s. The rustle runs under the end of her cry, so there is no hole.
- Half of that recording is below 150 Hz, which is lost here. So its 150 to 400 Hz part is lifted, and the top is taken off so that it is not a slap.

## What Type 2 has (raw pitch in Hz, before x 1.06)
There are no death or defeat cries in Types 1, 2 or 3. The longest hurt cry in Type 2 has about 0.25 s of clear voice.
- damaged1 (the one in stunned c): 390, mostly breath. damaged2: 525 falling to 290, then breath. damaged3: held at 430 to 450 for 0.2 s, then drops and turns to breath.
- healed1: 380 to 227. healed2: 416 to 206 over 0.3 s, then breath. These are the longest wordless falls, but **acted as relief, not pain**.
- The spell words have long falls too (burn: 480 to 212), but they are words. Type 1 is a squeal (600 to 900 Hz). Type 3 is lower (damaged1 falls to 270). Neither was needed.

## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.78 s, 6,520 bytes, **first choice**. One long fall. The first 0.08 s of damaged2 runs on into healed2, joined where both are near 415 Hz.
  About 510 Hz falling to 220 over 0.26 s, then breath, then the body at 0.5 s. healed2 is drawn out x 1.3 at the same pitch.
- `b.wav`, 0.80 s, 6,688 bytes. One cry (damaged3), no join. Held near 460 Hz for 0.2 s, then gives way to about 280. The loudest and most voiced.
  Drawn out x 1.4, then slowed from x 1.06 to about x 0.8, so her resonances drop too as she gives way.
- `c.wav`, 0.84 s, 7,024 bytes. Two events: damaged2, a catch of 0.03 s, then healed1 as a weak moan (408 to 240). Only the speed is changed. The body falls at 0.56 s.
All three have the same body fall.

| | half loudness at | below 300 Hz | 300-1k | 1-2k | above 2k | clear voice | lost on a small speaker | energy against stunned c |
|---|---|---|---|---|---|---|---|---|
| draft | 11 ms | .14 | .81 | .04 | .01 | 0.36 s | 0.8 dB | +5.1 dB |
| stunned c | 33 | .20 | .45 | .07 | .26 | 0 | 1.4 | 0 |
| a | 19 | .16 | .66 | .14 | .04 | 0.28 | 1.2 | +3.3 |
| b | 25 | .08 | .78 | .11 | .03 | 0.36 | 0.9 | +5.3 |
| c | 21 | .11 | .62 | .14 | .13 | 0.38 | 1.0 | +3.2 |

"Clear voice" is a strict count (pitch above 190 Hz, strongly repeating, within 20 dB of the loudest), so 0 for stunned c means "mostly breath", not "no voice".

## Tried
- First a: joined later, at about 340 Hz. The pitch then fell in 0.16 s and the voice was weak after 0.2 s. Joined earlier, the fall is slower and even.
- First timing: the body started after the cry had ended, leaving silence before the blow.
- Her sigh has a strong low note and little else, so 1 kHz is lifted in a.
- Reitanna "SCREAMAH" (343954) and "cracky ah" (344028): another woman, at 600 to 1,000 Hz. Not needed.

## The same girl, very short (keep x 1.06)
- **Jump: Type 2/jump1.wav**, 0.02-0.14 s: a breathy start, then about 380 Hz. Second: jump3.wav, 0.03-0.16 s, 344 falling to 310, softer.
- **Climbing: Type 2/jump2.wav**, 0.02-0.17 s: the lowest, 247 rising to 297, like a strain. jump3 could alternate with it. attack1 to 3 are louder and longer; keep them for blows.

## Sources, all fetched 2026-12-23
- `source-damaged2` 0-0.33 s, `source-healed2` 0.05-0.53, `source-damaged3` 0-0.38, `source-healed1` 0-0.47: "RPG Voice Starter Pack", Cici Fyre, CC0, Type 2.
  Page and licence as recorded in `../stunned/NOTES.md`: https://cicifyre.itch.io/rpg-voice-starter-pack
- `source-body` 0.43-0.93 s: "Thump; close.wav" by TylerAM, "somebody hitting the ground", CC0. Freesound 389665.
- `source-leaves` 0.03-0.43 s: "Landing_Forest_1.wav" by KieranKeegan, CC0. Freesound 422751.
  Both from FSD50K, clips/dev/NUMBER.wav: https://huggingface.co/datasets/Fhrozen/FSD50k **Licence from FSD50K's metadata**; check by hand before release.
- Not used: "Body fall_01" to "04", Adam_N (346692-346695, CC0), cleaner but 56 to 89% below 150 Hz. "BodyFall" (187136, CC0), a sharp slap.

Remake: `python3 -I make.py`, or with the six fetched files to cut the clips again. It needs `../stunned/make.py`.

## Uncertain
- Whether a and c sound relieved instead of hurt, because of the healed clips. b has no such risk. Whether the join in a can be heard, and whether b's drawn-out note buzzes.
- Whether the body reads as a body in leaves or as a dull knock. Its level is the `.85` in a, b and c; the leaves are the `.42` in `drop()`.
- Length: 0.78 to 0.84 s against the 0.6 s aimed at. The last 0.1 s is quiet and could go.
