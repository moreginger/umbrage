# 3. Gameplay

Items marked *(Proposed)* are suggestions, not yet agreed.

## Core loop

- **Every few seconds:** read the beast's attack, avoid or parry it, strike back.
- **Every stage:** get your brother to the end of it alive.
- **Across the game:** carry the wounds forward and adapt to them.

## Winning and losing a stage

**The goal is to bring her brother to the shrine at the end of the stage.** The beast can't be killed on the way, only driven off for a while. All of this is working in [prototype step 2](7-prototype.md). The numbers are settings in [`rules.h`](../prototype/step2/src/rules.h).

| Who | What they have | When it runs out |
|---|---|---|
| Brother | A torch that drives the beast off 3 times. It burns lower each time. He takes a fresh one in each stage | The next attack that reaches him loses the stage |
| Heroine | 4 hearts | She is knocked to the ground, out of a tree if she is in one. The beast comes up to her and roars, and her brother is there almost at once. He steps in between her and the beast and drives it off with a swing of the torch, which uses up one of its 3 times. She can't get up until the beast has been driven off, and he stays until she is up. If the torch is out, she doesn't get up: he comes to her all the same, and the beast takes him. She gets up with 2 hearts, and the other 2 stay broken |
| Beast | Its nerve: 4 points at every visit. A swipe or a quick arrow takes 1, a full arrow 2. A parry takes nothing | It runs away for 8 to 11 seconds, less in each third |

**The beast is there from the start.** It is behind them, roaring at the sky for almost 2 seconds, which is their head start. The first section is always the same, so that it has open sky behind it.

The beast goes for whichever of the two is nearer. If she stands out of its reach, it goes for him.

- **The beast is solid.** Neither of them can walk through it, and it can't walk through them: it strikes at whoever is in its way. A well-timed jump from higher up gets over it. It only runs through them when it is driven off.
- **It also throws shards of wood.** From 70 to 240 pixels away it pulls an arm back with three of them in its hand, then throws them together, points first, at the height of her head and chest. They are fast, but she can parry them, duck, or jump over. Later in the stage it throws twice in a row.
- **Sometimes it throws a whirl instead:** a spinning wind with green leaves and orange thorns in it, as tall as she is, moving slowly along the ground. She can't parry it. She has to get up on something, or go round behind her brother. In the chase, every third throw is a whirl, but only while his torch is lit.
- **A lit torch stops shards and whirls, at no cost.** Once it is out, either of them takes her brother if it gets to him.
- **Orange means it can't be parried.** That goes for the whirl, both lunges and the leap: the beast flashes orange before each. Its close swipes and the shards can be parried, and have no flash.

- **It always answers a blow.** A blow makes it reel, and then nothing else hurts it until it has swiped back. That swipe can't be interrupted, and it steps in as it swings. She has to parry it, duck it or get away. Blows that land too soon glance off with sparks.
- **A parry does no harm, but buys time.** It throws the beast off balance: it doesn't attack again for 2 seconds, and she can land one blow in that time without an answer.
- **Its claws pass over her if she ducks or slides.** The second time in a row that she ducks them, it springs away and leaps, so staying down isn't safe.
- **In the chase it gives notice.** It growls 2 seconds before it shows itself. Then it walks into view and stops for a roar, and goes for nobody until that is over. That leaves her at least 3.4 seconds to get back to her brother.
- **From further off it lunges, high or low.** Neither can be parried. It flashes orange, and its outline says which one is coming:
    - **High:** it rears up with its arms spread, then flies at her flat out, at the height of her head. Duck or slide under it.
    - **Low:** it drops onto its hands, then slides along the ground. Get up on something, jump it, or back away.
- **It leaps when she is up out of its reach,** or when something is in the way. That can't be parried either. It crouches for about two thirds of a second first, and flashes orange twice. It comes down where she was when it crouched, so moving away or climbing as soon as it crouches gets her clear. It reaches down on her, but hardly above itself.
- **After a lunge or a leap it needs about half a second to recover,** which is the time to strike.

### The long fight at the cave

**About 60% of the way through, always in the same place, the chase stops for a longer fight.** Her brother crawls into a cave and stays there, and she can't go on without him. The beast is too big for the cave, and what it throws breaks on the rocks, so nothing can hurt him in it. He doesn't leave until the beast is driven off.

- **She starts it with the hearts she has left.** Nothing is refilled, so playing the chase well pays off here.
- **She can't get away just by running.** The arena is the cave and the trees on both sides of it. The view scrolls with her, but only as far as keeps her brother in the picture.
- **The cave is open at both ends,** so she can run through it and come out behind the beast. If she stays in there, the beast waits outside the nearer end.
- **It takes 14 blows to drive the beast off.** Each counts as one, whichever weapon it is.
- **It never stands still for long.** After two blows it springs away, over her if there is no room behind it. Nothing hurts it until it lands. Then it throws shards, sends a whirl, or goes for her with a lunge or a leap, in turn. It throws twice in a row, and three times once it has taken half its blows.
- **The whirl drives her up into the trees.** The beast draws both arms back for about 1.3 seconds and flashes orange twice. Then the whirl moves along the ground towards her.
    - She has to be up on a branch or the roof of the cave, or inside the cave. It is too tall to jump.
    - A blow while the beast is drawing its arms back stops it.
    - It breaks on the rocks of the cave. It only gets to her brother if he has left the cave to help her, and then a lit torch stops it.
- **There is plenty to jump across:** four branches at two heights, the roof of the cave, and the ground below. It can leap up to any of them.
- **The torch still saves her** if she falls. He comes out of the cave to her, or stands below the branch she is on. It only drives the beast off for a few seconds. The blows she has landed still count.
- **No branch is safe to stand still on.** The beast can't reach her deep inside the cave, but she can't hurt it from there either.
- Afterwards the beast stays away for 11 seconds, the longest rest in the stage.

### Who is wounded

**At the shrine the beast attacks once more, from behind. How the stage was played decides who takes the blow.** Nothing is chosen.

| During the stage | Who is wounded | Effect on the next stage |
|---|---|---|
| She never fell | Her. She steps in front of him | She loses some ability, so it is harder |
| She fell at least once | Him. She is too slow | She is no weaker, so it is easier |
| He was caught with the torch out | Nobody. The stage is lost, and starts again | None |

For now, the wound is only named on the page at the end. It has no effect yet.

The beast follows the same fixed progression of wounds each game. *(Proposed: so it is wounded even when the player loses, by the companion stepping in.)*

The companion survives two hits. The third kills them, the player dies too, and the game is lost.

### What this adds up to

- Wounds carried into a stage equal the stages won so far.
- *(To revisit: these totals and the endings below were worked out when a lost stage was what wounded him. Read "won" as she is wounded, and "lost" as he is.)*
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

They come in a set order, one for each stage in which she takes the blow. Each weakens one core ability.

| Order | Wound | Weakens | Effect | Pushes the player towards |
|---|---|---|---|---|
| 4 | Head | Parry | Shorter parry window | Dodging rather than parrying |
| 1 | Leg | Jump | Lower jump; hauls up onto ledges | Sliding and parrying |
| 3 | Striking arm | Sickle | Weaker strike | Bow, full charges |
| 2 | Drawing arm | Bow | Slower charge | Closing in |

- The slide is never weakened, so she always has one dependable way to avoid an attack.
- Someone who never falls in the first three stages goes into the final fight with three of the four.

Rules to hold to:

- **Never impossible.** Every stage must be finishable with any set of wounds. A leg wound changes how the tower is climbed, not which way (see [Hauling up](#hauling-up)).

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

On screen throughout the fight, engaging the beast and helping the player. His torch is his only protection (see [Winning and losing a stage](#winning-and-losing-a-stage)).

### How they help

**They distract; the player does the damage.** They draw the beast's attention and its attacks, which gives the player an opening. They help without doing the job for the player.

- The beast visibly turns towards whoever has its attention, so an opening is easy to read.
- *(Proposed)* A distraction is short, and the beast shrugs it off sooner if the player doesn't use it.

| Action | Range | Effect |
|---|---|---|
| Burning torch | Close | Drives the beast off when it reaches him, 3 times in a stage |

Throwing stones is left out for now, to keep it simple.

### How their wounds show

*(Proposed)* Each wound makes them slower and less able to help.

| Wounds | Condition |
|---|---|
| 0 | Quick and bold. Torch burns bright |
| 1 | Limping. Torch burns lower |
| 2 | Barely standing. Torch nearly out |

**Balance rule:** losing a stage should still make the next one easier overall. So the help lost to a companion's wound must matter less than a wound to the player.

### Rules to hold to

*(Proposed)*

- **Never in the way.** They don't block the player's movement or shots. Protecting him is the point of the stage, but it should never feel like minding him: he always makes for the end, and never climbs back. He only turns round when she has fallen.
- **The torch explains why they aren't hurt.** The beast recoils from the flame. When the player falls, they step in and the torch no longer protects them, which is how they take the wound.
- **They stay together.** She can't go more than 220 pixels from him, in either direction. He goes ahead of her when the beast is behind.
- **Easy to tell apart.** The player must never lose track of who is who.

## Controls

Joystick and one button.

| Input | Action |
|---|---|
| Left / right | Run |
| Any upward direction | Jump, steerable in the air |
| Down | Duck low with both hands over her head; with left / right, crawl |
| Towards a ledge in the air | Catch the edge. Hold towards it or up to haul herself up. Down or away lowers her again, then drops |
| Down while running | Slide |
| Tap fire | Swipe across with the sickle. In the air it is an overhead chop downwards |
| Press fire just before a blow lands | Parry, whichever way the stick is |
| Hold fire on the ground | Skid to a quick stop and draw the bow; the stick only aims |
| Hold fire in the air | Draw and aim while the jump carries on along its path |
| Release fire after a hold | Shoot |
| Stick after release | Aftertouch: bends the arrow in flight. She holds the arrow for a moment first, to give time for it |

### Weapons

| Weapon | Range | Behaviour |
|---|---|---|
| Bow | Long | Aimed in 8 directions, with aftertouch. The arrow falls and turns along its path, drawn at 16 angles. Arrows are infinite |
| Sickle | Close, with a bit of reach | A desperate, wide swipe from left to right with her arm straight and her whole body behind it. Two attacks: across, and down from the air. Well timed, the same button is a parry |

**There is no weapon switch.** A tap is always the sickle and a hold is always the bow. When she uses neither, the bow is on her back, the sickle is through the back of her belt and her hands are free.

### Aiming

Charging on the ground is a commitment: she stops because there is an opening, often one her brother has made. Jumping is how she shoots on the move. The stop must feel crisp, never sluggish. To be confirmed in the prototype.

### Details to settle

| Issue | Proposed answer |
|---|---|
| Telling a tap from a hold | Fire let go within a sixth of a second is a tap. She keeps moving until it is decided |
| When the parry takes effect | A blow that lands within a sixth of a second of pressing fire is parried, and she turns to face it. For over half a second after that, a new press doesn't count, so hammering the button isn't a shield. On the ground only |
| Aftertouch also moves the player | Keep it to a brief window and a gentle bend, so it is a nudge, not steering |
| Feel | Small allowances for late jumps and early button presses |

### Stopped by an obstacle

When something she can't pass stops her, she leans on it as if tired or sheltering, breathing hard and looking back, for as long as the stick is held. She never pushes it. Brambles don't stop her, so she never leans on them.

### Being hit

*(Proposed, and working in [prototype step 2](7-prototype.md). To be tuned with the beast's attacks.)*

- She turns to face the blow and is thrown back about 20 pixels. She can't act for half a second.
- It breaks whatever she was doing: a shot being drawn is lost, a swing stops, and she loses her grip on a ledge.
- In the air she is knocked up and back.
- Nothing can hit her again for a second after she recovers. She flickers once as she recovers, as a hint, and can move and attack. To be decided with the beast's attacks: whether she needs this at all.
- No attack knocks her flat, for now.
- Under something low there is no room to be thrown about, so she stays down with her arms over her head and is only pushed.

### Hauling up

- **Any edge can be caught.** In the air, pushing towards an edge within reach of her hands catches it.
- **The stick drives the climb.** Holding towards the ledge or up hauls her up. Letting go stops her where she is. Down or away lowers her again, and then she drops.
- **The higher she catches it, the less there is to climb.** From a full hang it takes 0.6 seconds. A jump that nearly clears the edge only takes the last part.
- **On the way up, a jump that will clear the edge is never interrupted.**
- She can't use a weapon until she is up or has let go.
- Healthy legs clear most ledges in one jump. With a leg wound, the same jump only catches the edge, and the player hauls themselves up.
- The cost is time and exposure to attack, so the wound matters without a second route to design.
- Ledges must be low enough for the wounded jump to catch.
- Working in [prototype step 2](7-prototype.md): 10 frames, which stay in memory because any edge can be caught.

## View

- Side-on and scrolling.
- **The chase runs towards the right.** Scenery can block or help differently from each side.
- **The view makes room for the beast.** When it is near, the view shifts towards it, by up to 45 pixels while she runs, so that she still sees what is ahead. It shifts by up to 88 while she stands to face it. While she draws the bow the view moves the way she aims.
- Stages 1 to 3 travel: the fight moves through the landscape. Stage 4 is fought in one place, on the tower roof.

## How a travelling fight works

**A stage has a set length and an end they can see: the shrine.** It is assembled as the player moves, from hand-made sections that link together, 12 of them for now. That takes about 2.5 to 5 minutes. There are no locked screens, and no barriers that vanish once enough damage is done.

The details below are a working draft, to be tested in the prototype.

### What keeps the fight together

- **She can always run, but he can't.** He is slower than the beast, so leaving him behind loses the stage.
- **Distance sets the style of fight.** Running opens a gap, which brings out the bow and the beast's ranged attacks. Standing ground brings the sickle and close attacks.
- **The beast sets the rhythm.** When hurt it can break off, vanish into the scenery, and return from ahead, behind or above. This gives quiet moments without stopping the player.
- **Standing still is risky.** The beast presses harder the longer the player holds one spot, so the fight keeps moving.

### What makes it feel like a journey

- Sections come in three groups: opening, middle and closing. How far along they are decides which group is used, and which part of the music.
- The shrine is always in the last section.
- The cave is always the 8th of the 12, with a section of trees before it and one after it, so that there are branches on both sides.

### Rules for sections

- Any section must link to any other in its group, and to any in the next group.
- Every section must be passable with any set of wounds.
- The same section never appears twice in a row.
- The companion must have a way through each one, or a place to leave and rejoin.
- Each one offers something to fight with: a ledge, a gap, a low branch to slide under.
- *(Proposed)* The ground shows what blocks her. Grass grows over the foot of what she can walk past, and what stops her stands on bare earth.
- **Obstacles are natural shapes:** rocks, tree stumps, fallen and hollow logs, field walls and rock tunnels. The ground itself only rises and falls gently, and everyone can walk over it.
- **Brambles slow her down,** to under a third of her running speed, and her brother to half of his. One swipe of the sickle clears them. The beast swipes them out of its way, which holds it up for a moment. They don't hurt.
- Low passages make her crawl or slide. Her brother crouches through them.
- **Her brother needs her help to climb.** He waits at the foot of a rock or log until she kneels at the edge and pulls him up: hold down to start. Moving away from him, or fire, lets go. He limps, no faster than the beast walks, and is slow to get up after a fall.

### To settle

- How many sections does each stage need before repeats become obvious?
- What stops a very cautious player dragging a stage out? For now, only that the beast keeps coming back.

The player's health carries across the whole stage.

## Challenge

- Is the beast the only enemy? *(Proposed: yes, plus stage hazards.)*
- Her health is 4 hearts in the earth at the bottom left. It refills each stage, and wounds are the lasting damage.
