# 6. Scope

## Team and time

- **Art and music:** placeholders first, then generated. Tools to be chosen.
- Who is doing the rest: design, programming, and cleaning up generated art?
- How much time is available, and is there a deadline?
- How will it be released: free download, physical disks, both?

## Smallest fun version

- *(Proposed)* One short stage made of a few linking sections, the beast with two or three attacks, both weapons, a companion who can distract the beast, and one player wound that can be switched on or off. It answers three questions: is the fight fun, is it still fun when wounded, and does the companion add to it?

## Things to prototype

Questions only a test on the machine can answer.

| Test | What it decides |
|---|---|
| Player, beast and companion moving at once over a parallax background | Beast size, number of scenery layers, smoothness |
| Moving and aiming on one stick | Final controls |
| Trailing hair | Whether hair is separate from the body or drawn in |
| Village fire: shifting colours, small repeated flames, static | Whether the village is burning, smouldering or deserted |

## Feature priority

| Must have | Should have | Could have | Not this time |
|---|---|---|---|
| TBD | | | |

## Content budget

| Content | Count | Notes |
|---|---|---|
| Stages | 4 | Stages 3 and 4 may share tower artwork |
| Sections per stage | TBD | Opening, middle and closing groups for stages 1 to 3 |
| Enemies | 1 | The beast, with separate artwork for each of its 4 conditions |
| Companion | 1 | 3 conditions: 0, 1 or 2 wounds |
| Player wounds | 4 | Head, leg, striking arm, drawing arm |
| Endings | 4 wins, 1 defeat | Variations on one picture |
| Music tracks | TBD | |

## Milestones

1. **Spec agreed:** documents 1 to 6 are settled.
2. **Prototype:** the core loop is playable with placeholder art.
3. **Vertical slice:** one area at final quality.
4. **Content complete:** everything is in and playable from start to finish.
5. **Release:** tested on real hardware.

## Risks

| Risk | How we find out early | Fallback |
|---|---|---|
| The player, beast, companion, parallax and smooth motion don't fit together | Test them all at once, early, with rough art | Follow the order of cuts in [Constraints](2-constraints.md#where-this-design-pushes-the-limits) |
| The companion annoys, or fights the battle for you | Try the smallest fun version with and without them | Fewer, simpler actions |
| Stages feel repetitive or endless | Play one stage with only a few sections | More sections, or shorter fights |
| Winning feels like a punishment | Watch new players: do they lose on purpose? | Make the companion's suffering and the endings matter more |
| One wound is always the best choice | Track which wounds testers pick | Rebalance, or offer only some of them each time |
| Moving and aiming on one stick feels clumsy | Try it in the smallest fun version | Simplify aiming or aftertouch |
| Generated figures are inconsistent between frames | Try one full run cycle early, before relying on it | Draw the animation by hand over generated key poses |
| The title is close to an existing game's name | Check before any public or paid release | Keep "Umbrage" and change the rest |
