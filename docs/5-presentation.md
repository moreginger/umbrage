# 5. Presentation

## Art direction

- **Style:** *Shadow of the Beast*: deep parallax, graduated skies, large strange creatures.
- Which images capture it?
- How are the player, companion, beast and scenery told apart at a glance, even when they overlap?
- The companion's torch needs a few bright colours in every stage.
- The player has 15 colours of her own. The companion, the beast and the front scenery share 7, so each stage's 7 must suit all three. In the forest, the leaves above and the earth below have colours of their own. See [Technical](8-technical.md#the-forests-colours).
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
- **A hurdy-gurdy carries the main tune.** It is [simulated](../music/placeholder/gurdy.py), not recorded, at three pitches through the same wooden body. [Listen](../music/placeholder/hook-2-gurdy-echo.mp3).
- **A quiet echo of the tune plays on the fourth channel** when no effect needs it, so an effect interrupts the echo and never the tune.
- *(Proposed)* Build tracks the way the references are built: long held low notes, steady drums, and a tune that arrives late. That is one part for each music channel. *Beast*'s "Plains" file already fits all its drums on one channel.
- **Each stage's music builds in three parts,** matching the [opening, middle and closing sections](3-gameplay.md#what-makes-it-feel-like-a-journey). Each part repeats until the fight moves on.
  - *(Proposed)* Opening: low drone, light drums, hints of the tune. Middle: full beat and the tune. Closing: busier drums and the tune at its most intense.
  - *(Proposed)* Parts change at the end of a musical phrase, and share one set of samples.
  - *(Proposed)* When the beast vanishes, the drums drop out. Their return warns that it's coming back.
- **One main tune runs through all three stages and the endings,** changing with the story. *(Proposed)* Each stage also has its own second melody, rhythm and lead sound, so the tune doesn't tire. How it could change:

  | Where | *(Proposed)* |
  |---|---|
  | Forest | As in the test piece: hunted, steady, mournful |
  | Village | A lament in 6/8 with bells. Written, see below |
  | Tower | Keeps climbing in pitch, with more urgent drums |
  | Top of the tower | The fullest version, with the heaviest drums |
  | Endings | Almost bare. Warmer if the beacon is lit, unfinished in defeat |

- **The forest music:** [listen](../music/forest/forest.mp3). It plays in [prototype step 2](../prototype/step2/README.md), written by a [script](../music/forest/forest.py). It has the test piece's three riffs, with the second one developed. Agreed on 2026-12-22, after one round of changes. New in it:
  - **A struck bass that moves.** The drone is now struck like a low string, in a different rhythm for each riff, and steps towards the next chord.
  - **A fuller hurdy-gurdy in the closing,** with a second string an octave lower, so the closing stands out more from the middle.
  - **A less synthetic hurdy-gurdy.** Each overtone swells and fades by itself, the bridge buzzes as a stroke starts, the wheel's pressure changes through a note, and a quiet low string sits under the middle's tune too.
  - **A developed riff B.** It takes on riff A's lilt, and its third phrase breaks away to a long high note and falls, where it used to repeat the first.
  - **A new plucked string.** The old sample's overtones didn't belong to the note, so it sounded detuned.
  - **More varied drums,** in patterns of four bars instead of two.
  - **Parts that can repeat.** The opening has a third section, with plucked hints of riff B, and two bars that lead into the tune.
- **The forest's changes of 2026-12-31** *(Tim liked them a lot)*: a barer opening, with a drone that breathes and a hurdy-gurdy far away. Fewer drums under the long high notes of the closing. Long notes are played in four different ways in turn, instead of all alike. The tunes are the same.
- **A hurdy-gurdy closer to a real one,** in both pieces since 2026-12-31, chosen by Tim from three. Tim picked the start of Andrey Vinogradov's ["Lullaby"](https://www.youtube.com/watch?v=_FtFBuF5gr0) as the model. Nothing was taken from it but measurements:
  - An octave above the tune are two quieter strings that aren't quite in tune, so they drift in and out of each other and shimmer.
  - The pitch is steady, without a waver.
  - The tone, the buzz of the strokes and the drone stay as they were. Copying the recording's tone was tried twice: brighter was shrill, and darker lost the twang.
- **The village music** *(Tim likes it a lot)*: [listen](../music/village/village.mp3), written by a [script](../music/village/village.py). A lament with bells, as [the village cast them](3-gameplay.md#its-history) and believed that they guide the dead home.
  - **Opening:** one great bell over the drone, then smaller ones that hint at the tune. **Middle:** the hurdy-gurdy, over a bell that tolls. **Closing,** from the second house across the way: the drums gallop, and four bells are rung in changes, in a new order in every bar.
  - **The same as in the forest:** D minor, the hurdy-gurdy, the drums, the bass, and a falling third followed by a step. **Different:** the tunes, a sway in 6/8 instead of 4/4, and no C sharp.
  - The bells are on the echo's channel while there is a tune, so some sound effects cut them off, and never the tune.
- **Test piece:** [listen](../music/placeholder/test-piece-v5b.mp3). A 90-second placeholder with the three parts, built by a [script](../music/placeholder/test_piece_v5.py), so any note or sound can be changed. The [first version](../music/placeholder/test-piece-v3c.mp3) set the mood, and [version 4](../music/placeholder/test-piece-v4.mp3) used tune 3 alone.
- **Three riffs per piece.** Tune 3 is riff A. [Riff B](../music/placeholder/riffs.py) climbs where tune 3 falls, in quicker notes. The forest music has a developed version. Riff C is the biggest, with long high notes. The middle plays A then B, and the closing plays C, then A comes back.
- **The main tune grows from the [third](../music/placeholder/tune3.py) of three ideas,** a short pattern that steps downward. It is played plainly over bigger drums, with no echo on the drums. Long notes run into the next one, which starts with a light bow stroke: [listen](../music/placeholder/tune-3-accent-more.mp3). 60 KB of samples.
- Music and effects play together: three channels for music, one for effects and the echo.
- Which events must be heard for the game to play well?

## Screens

| Screen | Purpose | Leads to |
|---|---|---|
| Title | [A woodcut](../art/title/title-shown.png) of the beast, the heroine and her brother. The words fade into it slowly, in red, while it dims a little. Takes turns with the credits until fire is pressed | Opening, or credits |
| Credits | Shown in turn with the title, over the same picture. It has to credit theuncertainman, whose war cry is the brother's yell. See [the sounds' credits](../music/effects/CREDITS.md) | Title |
| Opening | The fire and its aftermath, told in stills without words *(proposed)* | Stage 1 |
| Loading | One of four hints at random, each with the heroine showing it: tap fire to attack, hold fire to aim, hold down to pull her brother up, and parry. Before the village it is always the same two in turn: when to press fire to parry, and how to get through the barred door. Asks for fire once the stage is ready | Game |
| Game | | |
| Wound choice | After a win: choose the player's wound (may happen in play) | Next stage |
| Companion wounded | After a loss: short cutscene or still | Next stage, or an ending |
| Endings | One per result | Title |

## In-game information

- What must always be visible? What can be shown in the world instead?

## Text

- *(Proposed)* As little as possible, and none that explains the beast. This also saves translating it.
