# Struck: the beast strikes her little brother down

Nobody has listened to these files. They were chosen and compared by measurement and by spectrogram only.
## What the sound is made of
- It must be the boy of `../wards/e.wav`: a man's shout with resonances x 1.36 and pitch x 1.2 to 1.3. That recipe is used here for every voice.
- **Hurt, not attack.** `wards/e` climbs from 393 to 580 Hz over 0.1 s, then falls. These start at or near their top, reach half loudness within 5 ms
  (e takes 41), and only fall. `../stunned/NOTES.md` found the same difference between one performer's "damaged" and "attack" cries. No new reading was done.
- **A blow under the start:** the same slowed knock as in the chosen `stunned/c`, so a hit by the beast sounds alike on both of them.
- **A small fall** (a and c only): the body and leaves of `../falls`, the body faster (lighter), quieter than the voice, starting as the voice ends.
## Candidates (8,363 Hz, 8-bit steps held in 16-bit WAVs)
- `a.wav`, 0.52 s, 4,348 bytes, **first choice**. The performer of `wards/e`, from the same shout: its highest point, then its whole long fall squeezed
  into 0.38 s. 595 Hz falling to about 320. Rough all the way. Blow, cry, fall into leaves.
- `b.wav`, 0.44 s, 3,676 bytes. Another man, acting a kick in the belly. A hard start, a level yelp near 560 Hz for 0.15 s,
  then the voice breaks into breath. Blow and cry only, no fall: the shortest.
- `c.wav`, 0.56 s, 4,680 bytes. A third man's "argh". 565 Hz tumbling to 310, the clearest tone and the least rough. Blow, cry, fall into leaves.

| | half loudness at | below 300 Hz | 300-700 | 700-1k | 1-2k | above 2k | loudest 0.25 s | tone against noise |
|---|---|---|---|---|---|---|---|---|
| draft | 0 ms | .06 | .07 | .69 | .18 | .01 | -7.9 dB | 11.8 dB |
| a | 3 | .13 | .13 | .05 | .61 | .08 | -8.4 dB | 3.2 dB |
| b | 4 | .11 | .17 | .06 | .55 | .11 | -9.1 | 2.8 |
| c | 1 | .14 | .33 | .12 | .29 | .13 | -9.2 | 4.6 |
| wards e | 41 | .09 | .37 | .10 | .36 | .08 | -8.8 | 3.0 |
| stunned c | 36 | .24 | .51 | .03 | .07 | .15 | -12.4 | -0.7 |
| falls b | 26 | .09 | .67 | .13 | .09 | .01 | -7.1 | 16.3 |
## How near the voices come to wards/e
Difference between smoothed spectra (22 bands, 300 to 3,600 Hz, level ignored), voice alone, against the voice alone of `wards/e`:

| | as recorded, x 1.36 | after moving its tone towards e (at most 9 dB in a band) | tone against noise (e: 4.5 dB) |
|---|---|---|---|
| a, same man | 2.6 dB | not done, not needed | 3.3 dB |
| b, injury | 3.3 | 1.7 | 3.9 |
| c, argh | 6.2 | 2.2 | 5.7 |
| the heroine, falls b and stunned c (whole sounds) | 9.7 and 10.2 | | |

The draft is 7.7 dB away. So b is as near as the performer himself, and c needed much more correction. A close spectrum does not prove that he is heard as the same person.
Against the heroine: her cries sit at 460 Hz falling to about 280, strongest at 300 to 700 Hz. His start 100 Hz higher, and a and b are strongest at 1 to 2 kHz. c is the least far from her.
## Tried
- The voice tool of `wards` lost the pitch in the rough parts (it jumped an octave), so here it is kept within a quarter of a contour read off the spectrogram.
- The fall first came 0.03 to 0.08 s later and left a hole in c. The drive of a and b was raised from 1.5 to 3 to make them louder.
- More clips by theuncertainman in FSD50K, 13 besides the shout, all speech. "To Arms!" (419320), "No!" (402021), "Go Go Go" (402642-44), "Kill them all" (397299),
  "Advance!" (421874), "Loose!" (421872-73) and four quiet lines (by title only). None is a cry of pain. The nearest is "all" in 397299 (1.75-2.5 s), an open "aw" that falls, but it is darker and a word.
- pfranzen's groans (404327, CC BY), 2.72-3.1 s, a good "ow" falling 330 to 175 Hz: a spare. SoundsForHim's grunt (399626, CC0): low and winded. Not used: "Ow" (362335), a calm word. "ouchie" (332451), a cartoon. ecfike's "bwaaah" (137204), a real boy, but not this one.
## Sources, all fetched 2026-12-23 from FSD50K, a public research copy: https://huggingface.co/datasets/Fhrozen/FSD50k **Licence from FSD50K's metadata**, so check the pages by hand before release. Page addresses are https://freesound.org/s/NUMBER/ (not opened).
- `source-yargh.wav` 1.12-2.58 s: "Warcry Yarghh! - British Male" by theuncertainman, **CC BY 4.0, must be credited** (read on its page, 2026-12-24). 402645. The same clip as in `../wards`.
- `source-injury.wav` 0.25-0.75 s: "Injury scream" by joseppujol, CC0. 221543 (clips/eval).
- `source-grunts.wav` 5.65-6.01 s: "Grunts.wav" by bennychico11, **CC BY 3.0, must be credited**. 80438.
- `source-impact.wav` 0.07-0.27 s: "weird impact.wav" by Reitanna, CC0. 244757.
- `source-body.wav` 0.43-0.93 s: "Thump; close.wav" by TylerAM, CC0. 389665.
- `source-leaves.wav` 0.03-0.43 s: "Landing_Forest_1.wav" by KieranKeegan, CC0. 422751.
Remake: `python3 -I make.py`, or with the six fetched files to cut the clips again. It needs `../wards/make.py` and its clip `source-yargh.wav`, and `../stunned/make.py`.
## Uncertain
- Whether a boy is heard, or a small man, as with `wards/e`. Whether squeezing 1.2 s of shout into 0.38 s leaves a buzz in a, or sounds like a fast slide.
- Whether a is hurt enough: the shout was acted as a war cry, and only its shape has been changed. b and c were acted as pain.
- Whether the blow is noticed under so strong a voice (`.9` before `st.thump`), and whether the fall helps or only blurs (`loud` in `falls()`).
