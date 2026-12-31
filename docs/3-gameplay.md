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
| Brother | A torch that drives the beast off 3 times. It burns lower each time. He takes a fresh one in each stage, but if he was hurt at the end of the last one it only lasts 2 times | The next attack that reaches him loses the stage |
| Heroine | 4 hearts | She is knocked to the ground, out of a tree if she is in one. Her brother comes to her. If he gets there before the beast does, he simply helps her up, and that costs nothing. Otherwise it roars over her and slowly leans down, until he drives it off with a swing of the torch, which uses up one of its 3 times. She can't get up until then, and he stays until she is up. If the torch is out, she doesn't get up: he comes to her all the same, and the beast takes him. She gets up with 2 hearts, and the other 2 stay broken |
| Beast | Its nerve: 4 points at every visit. A swipe or a quick arrow takes 1, a full arrow 2. A parry takes nothing | It runs away for 8 to 11 seconds, less in each third |

**The beast is there from the start.** It is behind them, roaring at the sky for almost 2 seconds, which is their head start. The first section is always the same, so that it has open sky behind it.

The beast goes for whichever of the two is nearer. If she stands out of its reach, it goes for him.

- **It doesn't move like an animal.** It walks in lurches: two quick steps, then it stands frozen on one foot, for longer or shorter. Now and then it is suddenly 50 pixels further on, with its head turned to stare. The head stays turned for a moment and comes back over the next step.
- **The beast is solid.** Neither of them can walk through it, and it can't walk through them: it strikes at whoever is in its way. A well-timed jump from higher up gets over it. It only runs through them when it is driven off.
- **It also throws shards of wood.** From 70 to 240 pixels away it pulls an arm back with three of them in its hand, then throws them together, points first, at the height of her head and chest. They are fast, but she can parry them, duck, or jump over. Later in the stage it throws twice in a row.
- **Sometimes it throws a whirl instead:** a spinning wind with green leaves and orange thorns in it, as tall as she is, moving slowly along the ground. She can't parry it. She has to get up on something, or go round behind her brother. In the chase, every third throw is a whirl, but only while his torch is lit.
- **A lit torch stops shards and whirls, at no cost.** Once it is out, either of them takes her brother if it gets to him.
- **Orange means it can't be parried.** That goes for the whirl, the lunges and the racing skull: the beast flashes orange before each. Its claws and the shards can be parried, and have no flash. That includes the swipe at the end of a leap.

- **It always answers a blow.** A blow makes it reel, and then nothing else hurts it until it has swiped back. That swipe can't be interrupted, and it steps in as it swings. She has to parry it, duck it or get away. Blows that land too soon glance off with sparks.
- **The parry window opens as its arm goes back,** and stays open for a third of a second, about what other games give for an ordinary parry. *(Tim's request: the swing itself was too late to react to.)*
- **A parry does no harm, but buys time.** It throws the beast off balance: it doesn't attack again for 2 seconds, and she can land one blow in that time without an answer.
- **Its claws pass over her if she ducks or slides.** The second time in a row that she ducks them, it springs away and leaps, so staying down isn't safe.
- **From the fight at the cave on, it kicks her away if she stays close to it,** above all if she is ducked: after she ducks its claws, after a blow of hers from down there, or if she only sits there. That does no harm, but it puts her out of reach. Her blows don't stop it.
- **In the chase it gives notice.** It growls 2 seconds before it shows itself. Then it walks into view and stops for a roar, and goes for nobody until that is over. That leaves her at least 3.4 seconds to get back to her brother.
- **From further off it lunges.** It springs up and hangs in the air for a moment with its head down, flashes orange, then shoots at her horns first, at the height of her head. That can't be parried: duck or slide under it.
- **It leaps when she is up out of its reach,** or when something is in the way. It crouches for about two thirds of a second first, without a flash. The leap itself hurts nobody. Near the top it draws its arm back, and as it lands it rakes down in front of itself: that swipe is the attack, and can be parried. It comes down just short of where she was when it crouched, so moving away, or running under it, gets her clear.
- **After a lunge or a leap it needs about half a second to recover,** which is the time to strike.

### The long fight at the cave

**About 60% of the way through, always in the same place, the chase stops for a longer fight.** Her brother crawls into a cave and stays there, and she can't go on without him. The beast is too big for the cave, and what it throws breaks on the rocks, so nothing can hurt him in it. He doesn't leave until the beast is driven off.

- **She starts it with the hearts she has left.** Nothing is refilled, so playing the chase well pays off here.
- **She can't get away just by running.** The arena is the cave and the trees on both sides of it. The view scrolls with her, but only as far as keeps her brother in the picture.
- **The cave is open at both ends,** so she can run through it and come out behind the beast. If she stays in there, the beast waits outside the nearer end.
- **It takes 14 blows to drive the beast off.** Each counts as one, whichever weapon it is.
- **It never stands still for long.** After two blows it springs away, over her if there is no room behind it. Nothing hurts it until it lands. Then it throws shards, sends a whirl, or goes for her with a lunge or a leap, in turn. It throws twice in a row, and three times once it has taken half its blows.
- **After three shards it holds back** for at least a second and a half before it attacks again. That is time to hit it, or to get ready for the leap. The same goes for the gate in the village.
- **The whirl drives her up into the trees.** The beast draws both arms back for about 1.3 seconds and flashes orange twice. Then the whirl moves along the ground towards her.
    - She has to be up on a branch or the roof of the cave, or inside the cave. It is too tall to jump.
    - Once the beast has begun to draw its arms back, nothing stops it. A blow meanwhile still counts.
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
| She fell at least once | Him. She is too slow | She is no weaker, but his torch only drives the beast off 2 times instead of 3 |
| He was caught with the torch out | Nobody. The stage is lost, and starts again | None |

His wound costs a strike of the torch, also if the next stage has to be played again. Hers is only named on the page at the end, and has no effect yet.

The beast follows the same fixed progression of wounds each game. *(Proposed: so it is wounded even when the player loses, by the companion stepping in.)*

The companion survives two hits. The third kills them, the player dies too, and the game is lost.

### What this adds up to

- Every stage won wounds one of the two, so the wounds carried into a stage, hers and his together, equal the stages won so far.
- **At most two wounds are carried into the tower:** both hers, one each, or both his.
- A stage lost starts again. It wounds nobody.
- The difficulty balances itself: a struggling player stays healthier but runs out of safety net.

### Endings

Stage 3 always ends the game. The result depends on who wins it, and on the companion's wounds going in.

| Companion's wounds before stage 3 | Stage 3 won | Stage 3 lost |
|---|---|---|
| 0 | **True win** (3 wins) | **Weak win, companion dies** |
| 1 | **Middle win** *(needs a name)* | **Weak win, companion dies** |
| 2 | **Weak win, companion lives**, badly hurt | **Defeat**: both die |

### Losing the final fight

If the companion can still take a hit, they give their life to finish the beast. If they can't, the third hit kills them and the player, as in any other stage.

This is the simple version, chosen for now. The alternative was to let the final fight carry on after the companion takes the hit.

## Player wounds

**Each belongs to a stage.** She takes it at the end of that stage if she never fell in it.

| Stage | Wound | Weakens | Effect | Pushes the player towards |
|---|---|---|---|---|
| 1, forest | Leg | Jump | Lower jump, by about a third *(proposed)*; hauls up onto ledges | Sliding and parrying |
| 2, village | Drawing arm | Bow | Slower charge | Closing in |

- **Four versions of her:** unhurt, leg, arm, and both. Only one is in memory at a time. The leg mostly changes running, jumping and landing, and the arm changes the bow, so "both" can largely combine the other two.
- The sickle and the parry are never weakened, nor is the slide, so she always has a dependable way to fight and to avoid an attack.
- *(To check)* The lower jump would only just clear the beast's dive, if that comes back.

Rules to hold to:

- **Never impossible.** Every stage must be finishable with any set of wounds. A leg wound changes how the tower is climbed, not which way (see [Hauling up](#hauling-up)).

## The beast

Bigger than the player, but not huge: there must always be room to move around it and avoid its attacks. About a quarter taller than the player. A gaunt, bear-like shape with lean limbs, long claws and goat horns sweeping back, and no tail. It should look dangerous, never cute.

Moves from distant attacks to close ones as its own wounds mount. **It and she lose matching things,** so the last fight has to be close up.

| Stage | Condition | Fighting style |
|---|---|---|
| 1 | Unhurt | Mostly at range |
| 2 | Its throwing arm is burnt. No green, no whirl. It still throws shards | Close, and fast on all fours |
| 3 | Its leg is crushed as well. No leap | Close and desperate |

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
- **They have to stay together, but nothing holds her back.** He goes ahead of her when the beast is behind. If she gets more than 250 pixels away he stops where he is, and an arrow at the edge of the picture points back to him.
    - **The beast's next visit is then to him.** It growls and the arrow flashes, and she has 5 seconds to get back to him. If she does, the beast comes as usual.
    - If she doesn't, he drives it off alone, which uses up one of the torch's strikes. With the torch out, the stage is lost.
    - If she falls while he is that far away, he catches up out of sight and comes to her as always.
    - In the fights at the stable and the gate she can't go more than 220 pixels from him, and the fight at the cave has its own limits.
- **He keeps away from the beast.** While it is about, he walks no nearer to it than 150 pixels. Out of the picture he doesn't walk towards it at all, and goes on ahead if it is within 200 pixels behind him. He still comes when she falls.
- **Easy to tell apart.** The player must never lose track of who is who.

## Stage 2: the village

The outline was agreed on 2026-12-25. The details and all numbers are *(proposed)*. **All of it is in [prototype step 2](../prototype/step2/README.md)** since 2026-12-26, except how it starts and ends. It was changed on 2026-12-27 after Tim had played it, and is waiting to be played again. It has [music of its own](5-presentation.md#sound) since 2026-12-31.

**Between the stages:** at the shrine, whoever takes the blow, her brother's torch burns the beast's throwing arm.

### The beast in the village

- **It isn't there at the start.** The forest's roar is heard, and then nothing happens for about 7 seconds.
- **The dive is switched off for now** (`LOW_LUNGES` in `src/beast.h`): a lunge along the ground, head down, that has to be jumped. It came so rarely that nobody could learn the answer, and the racing skull already chases her off the ground.
- **It sometimes throws low,** a single shard along the ground. Ducking doesn't help: parry it, jump it or get out of the way.
- **Its swipes come in twos,** so one parry isn't enough. The second comes from above and can't be ducked. It is as quick as the first, with the same parry window.
- **It runs along the roofs and drops on her.** Falling straw shows where. It also leaps up at her when she stays on something out of its reach.
- **At the gate its skull comes off.** Its body disappears, and the skull hangs at the height of its head with its jaw dropping wide open. It never hangs still: it draws back a little, gathers speed and races along with its jaw still open, all the way to the end of where she can go, so she can't just back away. Nothing cuts it short once it has begun. It floats up and down by 3 pixels all the while. It flashes orange as it comes off, and again as it starts forwards. From close by it draws back for longer, so that there is time to climb: a test player who reacts after a quarter of a second was hit 10 times in 40, and 23 in 40 when the skull hung still for two seconds first. It goes over low fog that curls over under the jaw and rolls back into a long tail. In the warning the fog comes up out of the ground. It can't be parried, hit or jumped: she has to climb onto the ledge of the tower, at its corner or beside the arch. Its body comes back where the skull ends up, and then it needs a moment to recover.
- **Saved for the tower:** it vanishes, and strikes from her other side, or from the same one if her brother or a wall is in the way there. Its body goes first, and the skull hangs there for a moment. Then the skull and a raised claw come out of nothing, and the rest of it follows. She can turn and parry that. Built, but switched off in the first two stages.
- **It still throws its shards,** which she can parry, but not the whirl.
- **On the tower's ledge she isn't safe from the shards.** While the beast is after her it mostly throws, twice before it leaps up to her. It never throws at more than 45 degrees: if she is too steeply above it, it springs back first to make room.
- **In the fights at the stable and the gate, a rescue doesn't drive it off.** When her brother saves her with the torch, it reels, springs back and keeps its distance until she is up, and for about a second and a half after that. Then the fight goes on.
- It keeps its high lunge and its leap. Its claws are red instead of green. *(To try, and judge by how it looks. It should be a deep red, well away from the orange that means an attack can't be parried.)*

### The fight at the stable

**The first of the two houses across the way is also a fight, and always the same one.** Once she has opened the front door, her brother comes in, shuts it behind him, and hides behind the hay, torch and all. Only a red glow on the boards shows where he is. He stays there until she has driven the beast off.

- **It takes 8 blows,** each worth one, and the beast springs away after two in a row. If it goes off for a few seconds, the blows still count.
- **It comes from the left and attacks from the top of the stable.** It claws at the door twice, climbs onto the roof, runs along it and waits over the back door. As she comes out it drops in front of her with a swipe. Now and then it goes back up.
- **It starts whatever the beast is doing.** If the beast is inside the barn or past it as her brother comes in, it runs off, and comes back from the left. If she is still outside, he waits for her by the hay.
- **Staying inside is no answer.** After a while it comes down and throws low, in under the back door. As she comes up to that door it springs back, so that she has the room to crawl out.
- **It won't be shot from in there.** After about 5 seconds outside the back door, or as soon as an arrow from inside hits it, it jumps onto the roof and stalks back and forth above her, with straw falling under its feet. It stays up there until she comes out, and then drops on her.
- **Nor can she wait for it on top.** While she stands on the stable, it doesn't climb up to her. From the road it throws two shards up at her, if the edge of the roof leaves a clear way at 45 degrees or less. Then it crouches and leaps over her, lands behind her and swipes at once. Blows glance off until that swipe comes, so she has to parry it or duck. If there is no room behind her, it leaps at her with a swipe instead.
- **If she falls, he comes out to her,** and hides again once she is up.
- Afterwards the beast stays away for 11 seconds.
- **If his torch is already out as he gets there, there is no such fight.** The door stays open, and they go on as always.

The second house, further on, is as it was: over the roof, and let him in.

### Its history

**This village cast bells, and believed that the sound of a bell guides the dead home.** Nobody says so. It is in what is left behind, so that the houses aren't just any burnt houses:

- **In the street:** a great bell on the slope that cracked in the casting, still on its beam, which she pulls her brother up onto, a bell-shaped hole where one was dragged out of a house, and the wagon it was loaded on. Here and there an arched cellar opens under the street, with roots that have broken through, water with something in it, a stack of skulls, casks, stairs or a furnace that is still lit.
- **Behind it:** kilns like bottles, a tall frame where a bell was hung to hear how it rang, a loft with clay bells drying, the hall where the bronze was poured, and small bells on crooked poles over the poor houses.

The village stands on a hill. The street rises twice, 32 pixels into the village and 16 up to the tower. The view goes up with it, so the edge of the street stays where it is on the screen, and the courses of the wall below it stay level. The background goes from the valley to the roofs seen from above.

### What is new in the place

| Element | How it works |
|---|---|
| Roofs | She can go over them while he takes the street. She gets better shots, but is further from him |
| Houses across the way | A barn and a house block the street, with a barred door. She goes over the roof, crawls or slides back in under the back door, whose upper half is jammed, and pushes the front door open from inside by walking into it, which takes 1.5 seconds. Meanwhile her brother is alone outside. A hint shows it while the stage loads, in turn with one about the parry |
| A wagon with a bell on it | She can climb over it, or crawl or slide under. It is the bell that was dragged out of the house with the hole in its wall |
| A grain store on stone feet | They crawl or slide under it. The feet are short and broad, and end under the beams |

### How it runs

A bit longer than the forest. Since 2026-12-28 it is one fixed street, 4,144 pixels long, instead of 14 sections. The numbers are how far along it something is.

| Pixels | Place | What happens |
|---|---|---|
| Up to 1,050 | The farms at the foot of the hill, with the first burnt oak | The grain store, the barn across the way (576) with [its fight](#the-fight-at-the-stable), and the road up into the village |
| 1,050 to 2,500 | Main street, with a tall house on fire (1,264) | Roofs, drops from above, and the house across the way (1,952). The beam of the burning house can be walked on |
| 2,500 to 3,700 | The road to the tower, with a second oak | The wagon, another grain store, then up the last slope. From the middle of this road she can't go far back. There the beast begins to go for her brother again and again, and she has to bring him through. |
| From 3,700 | The foot of the tower | The long fight at its gate, which ends the stage. She can climb onto the stone that carries the lamp and the ledges below the carving of a bell procession. The tower is seen from straight in front and is wider than the screen, so only a part of it comes into view |

His torch still has 3 strikes, so the extra length also makes it harder. To be tuned.

### The fight at the gate

**Her brother winds the big gate open from inside the tower, and she keeps the beast away from it.** He crawls in through a thin gap where a stone is missing from the wall. It is too small for the beast. From then on he is out of the picture, and the rising gate shows how far he has got. The light of his torch shows in the gap and through the bars. It goes dark when the beast comes near, as he covers it and stops.

- **He stops winding while the beast is near the gate.** He shouts, and then keeps quiet until it has gone. So she has to draw it off, not only survive.
- **Her blows don't drive the beast off,** as at the cave. After two of them it springs away, and then throws shards or goes for her again. It throws twice in a row, and three times once the gate is half up.
- **If she leaves it alone, it goes for the gate.** It stops, looks and growls first, then walks up and claws at the bars. It can't get at him there. Any blow turns it on her for 8 seconds, and she can stand in its way.
- Undisturbed, he needs 45 seconds. Then he stands in the open gateway, and nothing gets at him there.
- **The beast stays in the picture for the whole fight,** also when it lunges past her on the right. If it ran off behind the tower before the fight, it comes back from there, over the wall.

**When she falls, he throws his torch.** He looks out of the gap and throws it at the beast, which runs off for a few seconds. The torch breaks up on it in sparks and splinters, and nothing is left burning.

- **He can do this once,** however much of the torch was left. After that he has none.
- If she falls again, or his torch was out already, he comes out to her without it and the beast takes him.
- Each fall also lets the gate slip back by 8 seconds of winding.

**To be reworked:** blows get her nothing, and ducking is too easy. See [the notes](gate-fight.md).

### How it ends

*(Not built yet. For now the beast's last leap is in the gateway, and then the gate falls.)* They force the tower door shut and the beast's claws come through the gap. If she never fell in this stage, they rake her drawing arm. If she did, they catch her brother. The door crushes its leg, which ends its leaping.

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

### Weapons

| Weapon | Range | Behaviour |
|---|---|---|
| Bow | Long | Aimed in 8 directions. The arrow can't be steered. It falls and turns along its path, drawn at 16 angles. Arrows are infinite |
| Sickle | Close, with a bit of reach | A desperate, wide swipe from left to right with her arm straight and her whole body behind it. Two attacks: across, and down from the air. Well timed, the same button is a parry |

**There is no weapon switch.** A tap is always the sickle and a hold is always the bow. When she uses neither, the bow is on her back, the sickle is through the back of her belt and her hands are free.

### Aiming

Charging on the ground is a commitment: she stops because there is an opening, often one her brother has made. Jumping is how she shoots on the move. The stop must feel crisp, never sluggish. To be confirmed in the prototype.

### Details to settle

| Issue | Proposed answer |
|---|---|
| Telling a tap from a hold | Fire let go within a sixth of a second is a tap. She keeps moving until it is decided |
| When the parry takes effect | A blow that lands within a third of a second of pressing fire is parried, and she turns to face it. That goes for every blow and for the shards. For over half a second after that, a new press doesn't count, so hammering the button isn't a shield. On the ground only |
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
- Every stage travels: the fight moves through the landscape. The third ends with a big fight in one place, at the top of the tower.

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
- Low passages make her crawl or slide. Her brother walks through them bent low, and waits on one knee.
- **Her brother needs her help to climb.** He waits at the foot of a rock or log until she kneels at the edge and pulls him up: hold down to start. Moving away from him, or fire, lets go. He limps, no faster than the beast walks, and is slow to get up after a fall. A blow from the beast throws him back about 23 pixels, onto his back. If it was his last, he stays there.

### To settle

- How many sections does each stage need before repeats become obvious?
- What stops a very cautious player dragging a stage out? For now, only that the beast keeps coming back.

The player's health carries across the whole stage.

## Challenge

- Is the beast the only enemy? *(Proposed: yes, plus stage hazards.)*
- Her health is 4 hearts in the earth at the bottom left. It refills each stage, and wounds are the lasting damage.
