# The shriek: the beast shows itself

Picked by the author on 2026-12-24 out of six: "Definitely the elk". It was chosen for them by measurement and spectrogram only.

## What it is
- The author asked for a higher-pitched, chilling shriek or scream. An elk's bugle is a long, eerie note, far too high for the size of the animal.
- `f.wav`, 1.60 s, 13,380 bytes, 8-bit steps held in a 16-bit WAV at 8,363 Hz. The bugle is slowed to 0.74 of its speed, which puts its note near 1,600 Hz.
  Under it is the snarl of the attack roar at 0.80 of its speed, for the first 1.1 s, so that it is the same animal.
- 85% of its energy is between 1,000 and 2,000 Hz. The roars are strongest between 300 and 1,000 Hz, so it stands apart from them.
- The bugle was recorded from far off: everything below 900 Hz is taken out, as that was only wind.

## Not picked
Two versions of a performer's wraith shriek (433735), a scream that climbs into a whistle, a slowed hen (413826), and a short torn squeal (344037). They are left out.

## Sources, fetched 2026-12-24
- `source-elk.wav`, 1.28-3.23 s: "elk.2.wav" by lwdickens, CC0, https://freesound.org/s/263488/
  Fetched from FSD50K, https://huggingface.co/datasets/Fhrozen/FSD50k, clips/dev/263488.wav. **Licence from FSD50K's metadata:** check it by hand on Freesound before release.
- The snarl is `../roar/source-attack.wav`, "Monster snarls" by Darsycho, CC0.

Remake: `python3 -I make.py`. It needs `../roar/make.py`.
