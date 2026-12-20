# 3. Gameplay

Items marked *(Proposed)* are suggestions, not yet agreed.

## Core loop

- **Every few seconds:** read the beast's attack, avoid or parry it, strike back.
- **Every stage:** wear the beast down before it wears you down.
- **Across the game:** carry the wounds forward and adapt to them.

## Stage outcomes

| Result | Who is wounded | Effect on the next stage |
|---|---|---|
| **Win:** beast is beaten | The player, who chooses the wound | Player loses some ability, so it is harder |
| **Loss:** player takes too much damage | The companion, who steps in (short cutscene or still) | Player is no weaker, so it is easier overall |

The beast follows the same fixed progression of wounds each game. *(Proposed: so it is wounded even when the player loses, by the companion stepping in.)*

The companion survives two hits. The third kills them, the player dies too, and the game is lost.

### What this adds up to

- Wounds carried into a stage equal the stages won so far.
- Losing stages 1, 2 and 3 ends the game, so the player always reaches stage 4 with between one and three wounds.
- The difficulty balances itself: a struggling player stays healthier but runs out of safety net.

### Endings

Stage 4 always ends the game. The result depends on who wins it, and on the companion's wounds going in.

| Companion's wounds before stage 4 | Stage 4 won | Stage 4 lost |
|---|---|---|
| 0 | **True win** (4 wins) | **Weak win, companion dies** |
| 1 | **Middle win** *(needs a name)* | **Weak win, companion dies** |
| 2 | **Weak win, companion lives**, badly hurt | **Defeat**: both die |

Losing stages 1, 2 and 3 is also a defeat.

### Losing the final fight

If the companion can still take a hit, they give their life to finish the beast. If they can't, the third hit kills them and the player, as in any other stage.

This is the simple version, chosen for now. The alternative was to let the final fight carry on after the companion takes the hit.

## Player wounds

One is chosen after each win in stages 1 to 3, with a joystick direction. Each wound weakens one core ability.

| Direction *(proposed)* | Wound | Weakens | Effect | Pushes the player towards |
|---|---|---|---|---|
| Up | Head | Parry | Shorter parry window | Dodging rather than parrying |
| Down | Leg | Jump | Lower jump; hauls up onto ledges | Sliding and parrying |
| Towards the beast | Striking arm | Pitchfork | Weaker strike | Bow, full charges |
| Away from the beast | Drawing arm | Bow | Slower charge | Closing in |

- The slide is never weakened, so she always has one dependable way to avoid an attack.
- A player who wins the first three stages takes three of the four, so they decide which ability to keep whole for the final fight.

Rules to hold to:

- **No free choice.** The beast fights closer each stage, so a bow wound could become the obvious pick. Later stages need moments where only the bow reaches.
- **Never impossible.** Every stage must be finishable with any set of wounds. A leg wound changes how the tower is climbed, not which way (see [Hauling up](#hauling-up)).

*(Proposed)* **Make the choice part of the action.** As the beast lunges, time slows, and the stick direction decides how she takes the blow. Wounds she already has are not offered.

## The beast

Bigger than the player, but not huge: there must always be room to move around it and avoid its attacks. About a quarter taller than the player. A gaunt, bear-like shape with lean limbs, long claws and goat horns sweeping back, and no tail. It should look dangerous, never cute.

Moves from distant attacks to close ones as its own wounds mount.

| Stage | Condition | Fighting style |
|---|---|---|
| 1 | Unhurt | Mostly at range |
| 2 | TBD | TBD |
| 3 | TBD | TBD |
| 4 | Badly wounded | Close and desperate |

## The companion

On screen throughout the fight, engaging the beast and helping the player. They have no health: nothing that happens to them during a stage counts, only how the stage ends.

### How they help

**They distract; the player does the damage.** They draw the beast's attention and its attacks, which gives the player an opening. They help without doing the job for the player.

- The beast visibly turns towards whoever has its attention, so an opening is easy to read.
- *(Proposed)* A distraction is short, and the beast shrugs it off sooner if the player doesn't use it.

| Action | Range | Effect |
|---|---|---|
| Throw stones | Far | Does no damage, but makes the beast turn towards them |
| Burning torch | Close | Wards the beast off, so they aren't hit themselves |

### How their wounds show

*(Proposed)* Each wound makes them slower and less able to help.

| Wounds | Condition |
|---|---|
| 0 | Quick and bold. Torch burns bright, stones come often |
| 1 | Limping. Torch burns lower, fewer stones |
| 2 | Barely standing. Torch nearly out, rarely throws |

**Balance rule:** losing a stage should still make the next one easier overall. So the help lost to a companion's wound must matter less than a wound to the player.

### Rules to hold to

*(Proposed)*

- **Never a burden.** They don't block the player's movement or shots, and never need rescuing during a stage.
- **The torch explains why they aren't hurt.** The beast recoils from the flame. When the player falls, they step in and the torch no longer protects them, which is how they take the wound.
- **They needn't follow every step.** They can drop out of view and rejoin, as the beast does. Each section marks where they can run, jump and climb.
- **Easy to tell apart.** The player must never lose track of who is who.

## Controls

Joystick and one button.

| Input | Action |
|---|---|
| Left / right | Run |
| Any upward direction | Jump, steerable in the air |
| Down | Crouch; with left / right, inch along |
| Down while running | Slide |
| Hold fire on the ground | Skid to a quick stop and charge the current weapon; the stick only aims |
| Hold fire in the air | Charge and aim while the jump carries on along its path |
| Release fire | Strike or shoot |
| Stick after release | Aftertouch: bends the arrow in flight |

### Weapons

| Weapon | Range | Behaviour |
|---|---|---|
| Bow | Long | Aimed in 8 directions, with aftertouch. Arrows are infinite |
| Pitchfork (or similar) | Middle | Strike depends on direction; backwards is a parry |

The weapon switches automatically by distance.

### Aiming

Charging on the ground is a commitment: she stops because there is an opening, often one her brother has made. Jumping is how she shoots on the move. The stop must feel crisp, never sluggish. To be confirmed in the prototype.

### Details to settle

| Issue | Proposed answer |
|---|---|
| Distance may change during a charge | The weapon is fixed when fire is pressed, and the weapon in hand is always visible |
| "Backwards" needs a reference | The player faces the beast while charging, so backwards means away from it |
| When the parry takes effect | A short window on release, so holding back isn't a permanent shield |
| Aftertouch also moves the player | Keep it to a brief window and a gentle bend, so it is a nudge, not steering |
| Feel | Small allowances for late jumps and early button presses |

### Hauling up

- Healthy legs clear a ledge in one jump. With a leg wound, the same jump only catches the edge, and the player hauls themselves up.
- The cost is time and exposure to attack, so the wound matters without a second route to design.
- Ledges must be low enough for the wounded jump to catch.
- It needs one short extra animation. It is only needed when the leg wound is carried, so it need not take up memory otherwise.

## View

- Side-on and scrolling.
- Stages 1 to 3 travel: the fight moves through the landscape. Stage 4 is fought in one place, on the tower roof.

## How a travelling fight works

**The stage lasts as long as the fight.** It is assembled as the player moves, from hand-made sections that link together. It ends when the beast or the player is beaten, not at a fixed place. There are no locked screens, and no barriers that vanish once enough damage is done.

The details below are a working draft, to be tested in the prototype.

### What keeps the fight together

- **The player can always run, but running doesn't end the stage.** The beast is faster and catches up.
- **Distance sets the style of fight.** Running opens a gap, which brings out the bow and the beast's ranged attacks. Standing ground brings the pitchfork and close attacks.
- **The beast sets the rhythm.** When hurt it can break off, vanish into the scenery, and return from ahead, behind or above. This gives quiet moments without stopping the player.
- **Standing still is risky.** The beast presses harder the longer the player holds one spot, so the fight keeps moving.

### What makes it feel like a journey

- Sections come in three groups: opening, middle and closing. The fight's progress decides which group is used, so the landscape changes as the beast weakens.
- Once either side is close to falling, the closing sections bring the destination into view. The player arrives as the fight is decided.

### Rules for sections

- Any section must link to any other in its group, and to any in the next group.
- Every section must be passable with any set of wounds.
- The same section never appears twice in a row.
- The companion must have a way through each one, or a place to leave and rejoin.
- Each one offers something to fight with: a ledge, a gap, a low branch to slide under.

### To settle

- How many sections does each stage need before repeats become obvious?
- What stops a very cautious player dragging a stage out? *(Proposed: the beast grows fiercer over time.)*

The player's health carries across the whole stage.

## Challenge

- Is the beast the only enemy? *(Proposed: yes, plus stage hazards.)*
- How is player health shown, and does it refill each stage? *(Proposed: it refills; wounds are the lasting damage.)*
