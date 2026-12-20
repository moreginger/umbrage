# 5. Presentation

## Art direction

- **Style:** *Shadow of the Beast*: deep parallax, graduated skies, large strange creatures.
- Which images capture it?
- How are the player, companion, beast and scenery told apart at a glance, even when they overlap?
- The companion's torch needs a few bright colours in every stage.
- The player has 15 colours of her own. The companion, the beast and the front scenery share 7, so each stage's 7 must suit all three. See [Technical](8-technical.md#display).
- Artwork uses dithering to suggest more colours.

## Making the art and music

Start with placeholders. The final art and music will be generated; the tools are not chosen yet.

Replacing a placeholder leaves the gameplay alone only if these match the final version *(proposed)*:

- **Size and outline** of each figure, since they decide what hits and what misses.
- **Number and timing of animation frames,** since they decide how an action feels.
- **Number of colours,** since it decides what the machine can keep up with.

So the placeholders are drawn as recognisable figures at the intended size, timing and colour count. Their measurements become the brief for the final art. See the [first set](7-prototype.md#placeholder-art).

Expect generated art to need work by hand: fitting it to the pixel grid and the shared palette, and keeping a figure consistent from frame to frame. Stills are the easier case, animated figures the harder one.

**Music, to try:** Claude writes it as notes, and the user judges it by ear. A generator or free recordings may still supply better instrument sounds.

Generated music usually comes as a finished recording, which is far too large. It has to be rebuilt as short samples played on three channels. The fourth is kept for sound effects. See [Technical](8-technical.md#sound).

## Animation

- Which movements matter most to the feel, and deserve the most frames?
- How does the beast show its damage at each stage?
- **Flowing hair:** drawn into each of her frames. Together with her body and weapon it must fit in 48 pixels wide.
- **The dress:** the skirt hides much of the legs, which may allow simpler leg drawing. The hem should swing with her movement.
- How does each player wound show?
- How does the companion look and move with 0, 1 and 2 wounds?

## Sound

- **Style:** mournful, with a beat. Inspired by *Shadow of the Beast*, but original: no borrowed tunes or samples.
- **Mood references:** "The Plains" from *Beast* (the faster tune, with a full beat), and "The Land of Karamoon", "Karamoon Oasis" and "The Goblin Hideout" from *Beast II*.
- **A hurdy-gurdy carries the main tune.** It is cut from [free recordings](../music/placeholder/recordings/SOURCES.md) of a real one, with one sample for low notes and one for high, filtered so the two sound alike. A little simulated string underneath gives it weight.
- *(Proposed)* Build tracks the way the references are built: long held low notes, steady drums, and a tune that arrives late. That is one part for each music channel. *Beast*'s "Plains" file already fits all its drums on one channel.
- **Each stage's music builds in three parts,** matching the [opening, middle and closing sections](3-gameplay.md#what-makes-it-feel-like-a-journey). Each part repeats until the fight moves on.
  - *(Proposed)* Opening: low drone, light drums, hints of the tune. Middle: full beat and the tune. Closing: busier drums and the tune at its most intense.
  - *(Proposed)* Parts change at the end of a musical phrase, and share one set of samples.
  - *(Proposed)* When the beast vanishes, the drums drop out. Their return warns that it's coming back.
- **One main tune runs through all four stages and the endings,** changing with the story. *(Proposed)* Each stage also has its own second melody, rhythm and lead sound, so the tune doesn't tire. How it could change:

  | Where | *(Proposed)* |
  |---|---|
  | Forest | As in the test piece: hunted, steady, mournful |
  | Village | Slower and broken up, with gaps where notes should be |
  | Tower | Keeps climbing in pitch, with more urgent drums |
  | Roof | The fullest version, with the heaviest drums |
  | Endings | Almost bare. Warmer if the beacon is lit, unfinished in defeat |

- **Test piece:** [listen](../music/placeholder/test-piece-v3c.mp3). A 90-second placeholder with the three parts, three channels and 80 KB of samples. **Its mood is right,** so it sets the direction for the rest. It is built by [scripts](../music/placeholder/two_pitch.py), so any note or sound can be changed. The drums and plucked string are simulated. Earlier versions are in the same folder.
- The recordings are low-quality previews. Replace them with the originals before release.
- Music and effects play together: three channels for music, one for effects.
- Which events must be heard for the game to play well?

## Screens

| Screen | Purpose | Leads to |
|---|---|---|
| Title | | |
| Opening | The fire and its aftermath, told in stills without words *(proposed)* | Stage 1 |
| Game | | |
| Wound choice | After a win: choose the player's wound (may happen in play) | Next stage |
| Companion wounded | After a loss: short cutscene or still | Next stage, or an ending |
| Endings | One per result | Title |

## In-game information

- What must always be visible? What can be shown in the world instead?

## Text

- *(Proposed)* As little as possible, and none that explains the beast. This also saves translating it.
