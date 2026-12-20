# 5. Presentation

## Art direction

- **Style:** *Shadow of the Beast*: deep parallax, graduated skies, large strange creatures.
- Which images capture it?
- How are the player, companion, beast and scenery told apart at a glance, even when they overlap?
- The companion's torch needs a few bright colours in every stage.
- Can the companion share the player's colours and still look different? Sharing would save colours for the beast and scenery.
- What is the palette plan: which colours are shared everywhere, and which change per area?

## Making the art and music

Start with placeholders. The final art and music will be generated; the tools are not chosen yet.

Replacing a placeholder leaves the gameplay alone only if these match the final version *(proposed)*:

- **Size and outline** of each figure, since they decide what hits and what misses.
- **Number and timing of animation frames,** since they decide how an action feels.
- **Number of colours,** since it decides what the machine can keep up with.

So each placeholder is a plain shape with the right size, timing and colour count. Its measurements become the brief for the final art.

Expect generated art to need work by hand: fitting it to the pixel grid and the shared palette, and keeping a figure consistent from frame to frame. Stills are the easier case, animated figures the harder one.

Generated music usually comes as a finished recording, which is far too large. It has to be rebuilt as short samples played on four channels, shared with the sound effects.

## Animation

- Which movements matter most to the feel, and deserve the most frames?
- How does the beast show its damage at each stage?
- **Flowing hair:** *(Proposed)* treat the hair as separate from the body. A short chain of small shapes trails from her head, each following the one in front a moment later. It reacts to every run, jump and slide without drawing hair into each frame. If that costs too much, use a handful of ready-drawn hair shapes picked by speed and direction.
- **The dress:** the skirt hides much of the legs, which may allow simpler leg drawing. The hem should swing with her movement.
- How does each player wound show?
- How does the companion look and move with 0, 1 and 2 wounds?

## Sound

- **Style:** the atmospheric, melancholy sound of *Shadow of the Beast*.
- Do music and effects play together, or does the player choose?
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
