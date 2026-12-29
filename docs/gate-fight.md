# Reworking the gate fight

Notes for a later round on [the fight at the gate](3-gameplay.md#the-fight-at-the-gate), from Tim playing the build of 2026-12-28. Nothing here is built or decided, except what Tim said, and what is marked as built since.

**Built on 2026-12-29, for the whole village:** the beast kicks her away if she stays down in front of it, dives at someone who ducks, and sometimes throws low. See [the beast in the village](3-gameplay.md#the-beast-in-the-village). How much harder that makes ducking at the gate is still to be judged. Blows still get her nothing there.

## What Tim found

- **The gate fight is challenging, and the rest of the stage very easy.**
- **Damaging the beast isn't rewarded.** Striking it over and over gets her nothing.
- **Ducking is too easy an answer.** She can crouch in front of it, let a blow pass over, and strike.

## Why it plays like that

| What she does | What the game does now | Where |
|---|---|---|
| Lands a blow | It turns on her for 8 seconds, reels, and answers. After two blows it springs away. The beast's nerve is set back to full in every update, so blows never add up | `siege_step()`, `SIEGE_ON_HER`, `STUNG` |
| Leaves it alone | It goes to the gate, and her brother stops winding | `HEARS`, `siege_prey()` |
| Stays alive for long enough | The gate opens after 45 seconds of winding. Only time wins the fight | `WIND_FOR` |
| Ducks its claws | They always miss. After the second duck in a row it springs away and leaps, which is also a rest for her | `DUCKED`, `had_enough()` |
| Falls | The gate slips back by 8 seconds | `SLIPS` |

So the best way to play is to keep it busy with as little risk as possible. Ducking does that: its answer to a blow is a swipe, a swipe can always be ducked, and a duck costs nothing. A parry is harder and gains her little more.

## Ideas for blows that count

These are proposals. The first is the one I would try first.

1. **Blows buy winding time.** After a set number of blows it breaks off and limps out of the picture for some seconds, while the gate goes up undisturbed. It comes back angrier. The player sees the reward at once, in the gate.
2. **The gate moves with a good blow.** One after a parry gives her brother the courage for a few quick turns, with a shout and a jump of the gate.
3. **The beast shows its wounds.** At a third and two thirds of the blows it changes how it moves, for example no more leaps, so the end of the fight feels earned.

Whatever it is, waiting should still win in the end, only much more slowly, so that a careful player isn't stuck.

## Ideas for the duck

1. **A low swipe.** When she is already crouching as it draws back its arm, it swipes along the ground, with its own pose as a warning. She has to jump it or parry it. Ducking late, once the high swipe has begun, still works. That makes the duck a matter of timing.
2. **It steps in.** If she stays down, it comes down on her with both arms, the blow that ducking doesn't stop. That one is already drawn.
3. **She can't strike straight from a crouch.** Getting up takes a moment, so a duck saves her but doesn't win her a blow. A parry does.

The second needs no new pictures, and the third none either, so they are the cheapest to try. The first needs a pose, at about 1.2 KB of chip RAM each, and that is [short in the village](costs.md#chip-ram).

## The rest of the stage

It should get harder on the way, so that the gate isn't a sudden step up. Things to try: the beast's rests get shorter from the main street on, more drops from roofs, and pairs of blows before the last slope. The last stretch of road, where it goes for her brother, is a good place to teach what the gate fight asks for.

## Questions for that round

- Should the fight be shorter if she fights well? How long should the best player need, compared with 45 seconds now?
- Do the changes to the duck count for the whole game, or only from the village on? The cave fight in the forest uses the same rules.
- How many tries should the gate take for someone new? The [test player](../prototype/step2/README.md) can measure it. With `cfg.bot & 2048` it does what Tim found, swings once and ducks what comes back, so it can show whether a change stops that.
