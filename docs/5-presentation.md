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

Generated music usually comes as a finished recording, which is far too large. It has to be rebuilt as short samples played on three channels. The fourth is kept for sound effects. See [Technical](8-technical.md#sound).

## Animation

- Which movements matter most to the feel, and deserve the most frames?
- How does the beast show its damage at each stage?
- **Flowing hair:** drawn into each of her frames. Together with her body and weapon it must fit in 48 pixels wide.
- **The dress:** the skirt hides much of the legs, which may allow simpler leg drawing. The hem should swing with her movement.
- How does each player wound show?
- How does the companion look and move with 0, 1 and 2 wounds?

## Sound

- **Style:** the atmospheric, melancholy sound of *Shadow of the Beast*.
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
