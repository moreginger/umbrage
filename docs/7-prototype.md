# 7. Prototype plan

What to test, in what order, and what to do if a test fails. Riskiest first: each step can change the design of the ones after it.

The technology is chosen in [Technical](8-technical.md), which also [defines step 1 in detail](8-technical.md#prototype-step-1).

**Step 1 passed in an emulator on 2026-12-21** ([results](8-technical.md#results)).

**Step 2 is [built](../prototype/step2/README.md) and has been played once, with changes made since** (2026-12-21). It also has the controls of step 3: the bow, aftertouch, the sickle and the parry, against a beast that moves but doesn't attack. Whether they are enjoyable is for a person to judge.

**It now has a whole first stage that can be won or lost** (2026-12-23), which covers most of steps 4 and 5: see [the rules](3-gameplay.md#winning-and-losing-a-stage). The wounds of step 6 are only named at the end.

Pass marks are *(Proposed)*.

## Main steps

| # | Test | Passes when | If it fails |
|---|---|---|---|
| 1 | **Three figures at once.** All three move and overlap over a scrolling, layered background | Motion stays smooth, at the frame rate chosen in [Constraints](2-constraints.md), in the worst case: all three overlapping while scrolling | Decide what to cut from the measurements |
| 2 | **Moving.** Run, jump, slide and crawl, with trailing hair | Moving around an empty stage is enjoyable on its own. The hair doesn't cost smoothness | Adjust speeds and timing |
| 3 | **Aiming and weapons.** Stop to aim, bow, aftertouch, sickle and parry, against a target that moves but doesn't attack | New players hit what they aim at within a few minutes, and tapping for the sickle or holding for the bow never gives them the wrong one | Simplify aftertouch first, then change how long a tap can last |
| 4 | **The beast.** Two or three attacks, over a few linked sections | Every hit taken feels like the player's own mistake. The fight can be won and lost | Clearer warnings before attacks, then slower attacks |
| 5 | **The brother.** Torch, stones and distraction | Players use the openings he makes, and prefer playing with him to playing without | Fewer, simpler actions. Drop the stones first |
| 6 | **Wounds.** Each of the two, switched on one at a time, then both | Each changes how people play, none is the obvious pick, and the stage can still be finished | Rebalance the weakest or strongest one |

Steps 2 to 6 together make the [smallest fun version](6-scope.md#smallest-fun-version).

## Side tests

These can happen at any time.

| Test | Passes when | If it fails |
|---|---|---|
| **Village fire:** shifting colours, small repeated flames, static | One looks convincing without slowing anything down | Make the village deserted |
| **Generated animation:** one full run cycle of the heroine | She looks like the same person in every frame, at the right size and within the shared palette | Draw over generated key poses, or build on the placeholders |

## The heroine's art

![Every pose](../art/heroine/sheet-x3.png)

Drawn by a [script](../art/heroine/heroine.py) that replaces her placeholder: 132 frames, 45 pixels tall when standing, 15 colours, and at most 48 pixels wide. She has no outline, and turns partly to the camera except when running or crawling. Most poses are set in depth, as the angles of her hips, chest, head, arms and legs, in [`heroine_poses.py`](../art/heroine/heroine_poses.py). Her head is drawn pixel by pixel, except when running, her skirt has folds that follow her legs, and her hair follows a travelling wave. The rules she follows are in [Drawing characters](9-character-art.md). See her [run](../art/heroine/run-x4.gif).

- Still to draw: her two wounds, leg and drawing arm.
- **Her hands are free unless she is attacking,** with the bow on her back and the sickle through the back of her belt. So one set of movement frames serves both weapons.

## Placeholder art

![Mock screen](../art/placeholder/mock-screen-x3.png)

A mock-up, not a running game. It is drawn at 320×256 with 32 colours, before the display was chosen. For the chosen size and colours, see the [later mock-ups](8-technical.md#display). Neither shows that the machine can move all this smoothly: that is step 1.

| Figure | Standing height | Poses so far |
|---|---|---|
| [Heroine](../art/placeholder/heroine.png) (hair approved) | 46 pixels | Idle, jump, slide, aim level, aim up, strike, parry, 8-frame run |
| [Brother](../art/placeholder/brother.png) | 43 pixels | Idle, throw, ward off, 8-frame run |
| [Beast](../art/placeholder/beast.png) (look approved) | 57 pixels | Prowl, swipe, recoil |

- The beast is about a quarter taller than the heroine, and bulkier. Its first version was taller, with a tail and long spines. Making it smaller and removing them nearly halved the cost of drawing it:

| Beast, most expensive pose | Rectangle | Data to draw, 32 colours |
|---|---|---|
| First version (swipe) | 115×84 | 3,780 words |
| Current version (recoil) | 71×65 | 1,950 words |

- The [frame budget](8-technical.md#frame-budget) was a paper estimate. Step 1 has now [measured it](8-technical.md#results).
- There is also an [animated run](../art/placeholder/run-x4.gif) and an enlarged view of the [people](../art/placeholder/people-x3.png) and the [beast](../art/placeholder/beast-x3.png).
- Still to draw: crouch and crawl, hauling up, the other aiming directions, hit reactions, the beast's leap and its other two conditions, the brother's wounded versions.
- **Noticed:** the beast's purple hide sinks into a purple background. The final palette should keep its colours away from the scenery's.
- `art/placeholder/draw.py` draws all of it. It is a planning aid, not game code, and doesn't commit the project to any technology.
