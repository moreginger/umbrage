# Decisions

## Settled

| Date | Decision | Reason |
|---|---|---|
| 2026-12-19 | Target is the Amiga 500 with the OCS chipset | Project premise |
| 2026-12-19 | No code until the spec is agreed. Technology was also held back, until it was chosen on 2026-12-20 (see [Technical](8-technical.md)) | Plan the game first |
| 2026-12-20 | 1 MB of memory: the 512 KB expansion is required | Target chosen |
| 2026-12-20 | Title is *Umbrage of the Beast* | Nod to *Shadow of the Beast*, the main visual and audio influence |
| 2026-12-20 | One battle against one beast, over 4 stages | Core idea |
| 2026-12-20 | Win a stage: the player chooses a wound. Lose: the companion is wounded instead | Avoids a death spiral |
| 2026-12-20 | The beast weakens on a fixed progression | Same arc every game |
| 2026-12-20 | The player is a non-warrior with a bow and a mid-range weapon, switched by distance | Core idea |
| 2026-12-20 | Joystick and one button | Standard Amiga controls |
| 2026-12-20 | Stages 1 to 3 travel through the landscape | Suits a flight to safety |
| 2026-12-20 | Each stage loads its own version of the beast | It can change visibly without all four being in memory |
| 2026-12-20 | The beast is bigger than the player, but not massive | Room to move around and avoid attacks |
| 2026-12-20 | Fluid motion takes priority over spectacle | Core to how the game should feel |
| 2026-12-20 | Every stage must be finishable with any wounds | A wound should cost something, never block progress |
| 2026-12-20 | No locked screens, and no barriers that vanish on damage | They feel artificial and break the flow |
| 2026-12-20 | Stages are built from linking hand-made sections and last as long as the fight | Keeps the fight together without barriers, and reuses scenery |
| 2026-12-20 | The companion's third hit kills them and the player | Limits how often the player can be saved |
| 2026-12-20 | For now, stage 4 always ends the game. If lost, the companion dies finishing the beast (weak win), or both die if it is the third hit | Simpler than carrying the fight on |
| 2026-12-20 | The companion is on screen and helps in the fight, but has no health. Only the stage result wounds them | Makes the player care who takes the hit. Accepted as a big technical challenge |
| 2026-12-20 | The companion distracts the beast; the player does the damage | Helps without doing the job for the player |
| 2026-12-20 | The companion wards the beast off with a torch, and may throw harmless stones from range | Shows why they aren't hit, and adds variety. Stones can be dropped if they cost too much |
| 2026-12-20 | What to cut if the hardware can't keep up is decided when the prototype shows it's needed. This replaces an earlier rule that deep parallax goes first | The mock-ups showed how much the depth adds, and real measurements will be a better guide |
| 2026-12-20 | Stage 2 is the home village | Safety is gone, which leads to the tower |
| 2026-12-20 | The protagonist is an adult woman, a villager in a simple medieval dress | Non-warrior, with a distinctive outline |
| 2026-12-20 | The companion must not be imposing | Otherwise they should be doing the fighting |
| 2026-12-20 | The companion is her younger brother, in his late teens, and he provoked the beast | Explains the title, his distractions and his sacrifice |
| 2026-12-20 | He accidentally burned the place where the beast lived | Can't be undone, and explains why it fears his torch |
| 2026-12-20 | How sophisticated the beast is, and what the fire took from it, are never answered | The player draws their own conclusion |
| 2026-12-20 | In the true win, her fate is ambiguous but hopeful | Fits the tone, and the player decides |
| 2026-12-20 | They climb the tower to light a beacon and call for help | Gives the climb a purpose, and the torch another use |
| 2026-12-20 | For now, the five endings are variations on one picture | Saves artwork, and shows what the player's choices changed |
| 2026-12-20 | Holding fire on the ground stops her, and the stick only aims. In the air, the jump carries on | Makes charging a commitment, and one stick can't do both at once. To be tested first in the prototype |
| 2026-12-20 | With a leg wound, she hauls herself up onto ledges she would otherwise clear | The wound costs time and safety, and the tower needs only one route |
| 2026-12-20 | Stage 4 is fought in one place, on the tower roof | Nowhere left to run, and it frees the machine for the three figures |
| 2026-12-20 | Four wounds: head, leg, striking arm, drawing arm. Each is picked with a joystick direction | One per core ability. With only three, the third pick would be no choice |
| 2026-12-20 | Start with placeholder art. The final art and music will be generated | Gameplay can be proven first |
| 2026-12-20 | The beast is a gaunt, bear-like shape with goat horns and no tail, about a quarter taller than the player | Menacing, and nearly halves the cost of drawing it |
| 2026-12-20 | Target NTSC at 30 frames per second | 50 or 60 is too ambitious with three figures and the brother's decisions to work out. Choosing 30 avoids falling back to 25 |
| 2026-12-20 | Everything on screen updates at the same rate, for now | Simpler than moving small objects more often than the figures |
| 2026-12-20 | The picture is 320×240, with the top and bottom 8 lines kept as scenery only | More height for the tower. TVs may hide the edges |
| 2026-12-20 | Dual playfield: a 7-colour front layer over a separately scrolling back layer | The depth looks far better, even with fewer colours |
| 2026-12-20 | Artwork uses dithering to suggest more colours | Makes up for the small palette, and costs no drawing time |
| 2026-12-20 | The back layer uses 3 colours (2 bitplanes), changed down the screen by the copper | Looks nearly as good as 7, and leaves about 30% more drawing time |
| 2026-12-20 | The heroine and the torch flame are hardware sprites. The beast, brother, arrow and stones are blitted | She gets 15 colours of her own, and the flame 3 solid ones, instead of sharing the front layer's 7 |
| 2026-12-20 | Every pose of the heroine fits in 48 pixels wide (three pairs of sprites), weapon and hair included | No extra blit to keep in step with her. Height isn't limited |
| 2026-12-20 | The forest and village scroll sideways, the tower up and down, and the roof not at all. A small margin (16 lines, or 32 pixels in the tower) lets the view drift the other way | Shows depth in both directions for little cost |
| 2026-12-20 | The sky gradient stays fixed to the screen. The back layer's colours move with it, copied into a fixed-layout copper list by the blitter | Only what changes is rewritten, with almost no processor time |
| 2026-12-20 | Two disks, with one swap between stages 2 and 3 | One disk would be tight from the start, and the scene between stages covers the swap |
| 2026-12-20 | Masks for blitted figures are not stored. The blitter builds each one by combining the frame's three bitplanes | Colour 0 is transparent, so the planes already hold the mask. Saves a quarter of the memory for those frames |
| 2026-12-20 | To try: figures are stored facing one way and flipped while playing. The beast and brother get two updates per flip, and commit to a pose one update early. The heroine flips in one | Saves memory for tiles, sound and cutscenes. Processor time can be borrowed from the AI. Can be reversed by storing both directions if it's too slow |
| 2026-12-20 | To try: one copy of the front layer, with the figures erased and redrawn while the beam is elsewhere. Each update prepares first, then draws in one burst. The safe fallback is two screens and a clean master copy | Saves about 66 KB of chip RAM for animation, tiles and music |
| 2026-12-20 | The heroine's animation changes 15 times a second, and up to 30 for fast actions such as a strike or parry. Her position still updates 30 times a second | Looks fluid at her size, and fast actions feel instant |
| 2026-12-21 | Her run also changes pose 30 times a second | Smoother, and memory allows it |
| 2026-12-21 | Her close weapon is a sickle, carried through the back of her belt, with a wide swipe from left to right and body rotation. Three attacks and a parry: across, low, and only downwards in the air. Replaces the pitchfork, and the hoe tried after it | Fits a villager, and leaves her hands free when she moves |
| 2026-12-21 | Tap fire for the sickle, hold it for the bow. Replaces the 2026-12-20 switch by distance | The player always chooses, and nothing changes in her hands unexpectedly |
| 2026-12-22 | She can catch and haul herself up any edge her hands reach, not only with a leg wound | Edges just out of reach of a jump become routes, and a jump that falls short is forgiven |
| 2026-12-22 | The stick drives the climb both ways: towards the ledge or up climbs, the opposite lowers her and then drops her | The player can change their mind part way up |
| 2026-12-22 | Her jump is a third lower (43 pixels at most) and the arrow a fifth slower. A third slower was tried and felt too slow | More grounded movement. Higher ledges are climbed, not jumped |
| 2026-12-22 | After a hit she is safe for a second, with a single flicker as a hint. No attack knocks her flat, for now | One mistake shouldn't cost several hits. Lying down would need more frames |
| 2026-12-22 | The low sickle swipe is dropped, leaving across, and down from the air | It added little to the swipe across, and the stick has one meaning less |
| 2026-12-22 | A parry is only a matter of timing: fire, just before the blow lands. Replaces tapping away from the beast | Nothing extra to remember, and it rewards reading the attack |
| 2026-12-22 | She leans on an obstacle that stops her, looking back, and doesn't push it. Hands held out against it were tried first | It shows that it won't move, and that she is tired and hunted |
| 2026-12-22 | The forest's background scrolls as one layer, and the fog in the earth at half the ground's speed | Two speeds in the background broke up the picture, and faster fog whizzed by |
| 2026-12-22 | The borders at the left and right of the picture are black | They showed the sky's colours, with nothing in front of them |
| 2026-12-20 | One sound channel is reserved for effects. Music uses the other three, with several parts mixed into single samples to make them sound fuller | Effects never interrupt the music, and mixing makes up for the lost channel |
| 2026-12-20 | Written in C, with 68000 assembly for the time-critical parts, using the amiga-debug extension for VS Code (GCC) and our own engine | Gameplay will change often, while flipping, copper and drawing need exact control. Its profiler shows memory use within a frame |
| 2026-12-20 | Testing is on an emulator for now | A real Amiga 500 may be possible later |
| 2026-12-20 | The music is mournful with a beat, inspired by *Shadow of the Beast* but original | Suits the story and the fight, and the game should stand on its own |
| 2026-12-20 | The music format is chosen for efficiency, not for compatibility with tools | Memory and processor time are tight |
| 2026-12-20 | A hurdy-gurdy carries the main tune. It is simulated at three pitches, replacing an earlier choice to cut it from free recordings | A medieval village instrument that gives the game its own sound. The recorded one was too sharp, and smoothing it lost its character. About 72 KB with the other instruments |
| 2026-12-20 | The effects channel plays a quiet echo of the tune when no effect needs it | Adds space without extra samples. Effects interrupt the echo, never the tune |
| 2026-12-20 | The main tune grows from the third of three ideas, a short pattern that steps downward | The user liked it best of the three |
| 2026-12-20 | The drums have no echo | Tried at an eighth, a quarter and half strength: the plain drums sounded best, or no different |
| 2026-12-20 | The main tune is played plainly, without extra quick notes between the main ones, over the bigger drums | A livelier version was tried and not liked |
| 2026-12-20 | In the main tune, each long note runs straight into the next one, which starts with a light bow stroke | Stopping early sounded like the note cut out. A small accent keeps the new note clear |
| 2026-12-20 | Each piece is built from several riffs, not one short tune | One riff wears thin over a whole soundtrack. *The Land of Karamoon* uses three, each repeated two to four times |
| 2026-12-20 | Each stage's music builds in three parts, following the opening, middle and closing sections | Fits a fight of any length, and tells the player how it's going. Shared samples keep it cheap |
| 2026-12-20 | To try: the music is written as notes by Claude, starting with a placeholder test piece | Fits three channels and three parts from the start, and single notes can be changed |
| 2026-12-20 | The test piece sets the mood for the game's music | The user listened and agreed it feels right |
| 2026-12-20 | One main tune runs through all four stages and the endings, changing with the story | The game is one long fight, and small changes to a known tune can say a lot without words |
| 2026-12-21 | The heroine is stored facing both ways. The beast and brother are flipped while playing, from art stored half flipped. Replaces the 2026-12-20 plan to flip all three | Flipping all three was too slow. This had no late updates in the five-minute worst case, and saves about 84 KB of the expansion |
| 2026-12-21 | The joystick is read near the end of each update, and the heroine placed at once. The camera and the others see where she went one update later | Cuts the wait before the picture from 33 ms to about 7 ms. She is all sprites, so moving her late costs nothing |
| 2026-12-21 | Draw on one screen with no master copy, and speed up its drawing. Two screens with no master copy was tried and turned down | One screen saves 57 KB of chip RAM and two save only 25. Two also ran late in the tower |
| 2026-12-22 | The art is packed in a ZX0-style format, and reordered first so it packs better | 298 KB becomes 75. Deflate, as zip and *Dread* use, is slightly smaller but far slower to unpack |
| 2026-12-22 | On disk, the heroine is two complete sets of pictures, one facing each way, with the sunlit edge drawn in | Each can be changed exactly as we like. Costs about 34 KB more than making them while loading, and loads as fast |
| 2026-12-22 | Our own disk loader, without the operating system | The game takes over the machine anyway, and it can unpack while it loads |
| 2026-12-22 | No hard drive install for now | Not a priority. It could be added later |
| 2026-12-22 | Our own music player. Replaces the 2026-12-20 plan to try Light Speed Player | Both were measured in the prototype. The game ran at the same speed with either, and our score is smaller |
| 2026-12-22 | The chase runs towards the right | Scenery can then be made to block or help from one side, such as a hollow log closed by its root ball on the left |
| 2026-12-22 | To try: floor tiles are bare earth, with grass laid over them as a separate layer | Nothing is stored both with and without grass, and it blends over anything placed behind it |
| 2026-12-22 | No raised blocks of earth. Obstacles are rocks, stumps, logs and tunnels, and the ground can slope gently | The square blocks didn't look good |
| 2026-12-22 | No log piles in the forest. The fence, the field wall and the thickets stay, redrawn | The log pile didn't look good either |
| 2026-12-22 | To try: brambles that block the way until they are cut | Something to slow her down that she can destroy |
| 2026-12-22 | To try: dithered fog from sprites, in the earth layer only, wispy and with gaps, scrolling at its own speed and drifting | It covers some detail. The heroine's sprites are free there. Over the grass it made moire |
| 2026-12-22 | The forest stage's music is agreed, with a struck bass, a richer hurdy-gurdy and a developed second riff | The user listened and called it excellent |
| 2026-12-23 | The beast and brother get one sprite each, over what is blitted. The flame is a sprite again. Dual playfield stays | Frees bone white, so each stage has 3 front colours of its own. A background made of sprites would repeat every 96 pixels, and the heroine would have to be blitted |
| 2026-12-23 | The two sprites are orange `f84`, gold `eb6` and cream `fec`. The front layer's near-black, tan, purple and brown are fixed. Agreed after playing it | One gold helps the brother's flame and shirt, the beast's bone and limbs, and the sunlit edge of the heroine's clothes |
| 2026-12-23 | The claws use the stage's own colour | A redder stage would probably want red anyway |
| 2026-12-23 | The fog goes if time runs short | Its sprites are likely to be needed for the player's information |
| 2026-12-23 | A stage is won by getting her brother to a shrine at the end of it. His torch drives the beast off three times, dimming each time, and after that the next attack loses the stage. Replaces the stage that lasts as long as the fight | Protecting him becomes the point of the game |
| 2026-12-23 | She has a life meter, shown as hearts by the sprites that drew the fog. The fog is gone | She can't act with impunity |
| 2026-12-23 | Who is wounded is passive. Replaces the choice of wound with the stick | Simpler. The player's play decides it |
| 2026-12-23 | To try: she takes the wound if she never fell, and he takes it if she did. At no hearts she only falls for a while | Both outcomes stay possible without ending the stage early |
| 2026-12-23 | To try: when she falls, her brother comes back and drives the beast off, which uses up one of his torch's three times. Tim's idea | They look after each other, and falling has a price |
| 2026-12-23 | Her wounds come in a set order: leg, drawing arm, striking arm, head | Less ambitious, and less to draw and balance |
| 2026-12-23 | A playable first stage is enough for now, with no cutscene for the wound | Reduces ambition |
| 2026-12-23 | Her brother doesn't throw stones, for now | Keeps it simpler |
| 2026-12-23 | The orange of the sprites is `f51`, not `f84`, and the torch flame is mostly that, with a dithered edge | The flame was too pale. She gets redder hair with it |
| 2026-12-23 | The torch flame doesn't flicker on and off. Replaces the flame that was only in every other showing | It didn't look good |
| 2026-12-23 | She gets up with one heart, not two | The stage was a bit too easy |
| 2026-12-23 | The beast is solid, to her and her brother | |
| 2026-12-23 | When she falls, her brother steps in between her and the beast. He holds out his arm when he needs a lift | |
| 2026-12-23 | The last attack comes from behind, on the left. Replaces the one from ahead | |
| 2026-12-23 | The beast has an attack from a distance. It could be parried at first | |
| 2026-12-23 | The page before the game only says "RUN!" | The player will work out the controls |
| 2026-12-23 | The view frames her and the beast, and moves the way she aims | Leaves room to use the bow at an angle |
| 2026-12-23 | Hits get splinters, a parry gets a white star, and a wound gets a flash | Fighting needed clearer feedback |
| 2026-12-23 | Up to two sound effects at once. The first is added to the drums, the second takes the echo's channel. Replaces the single channel for effects | The drums never change pitch, so mixing is cheap |
| 2026-12-23 | The drums drop to half while an effect plays | Leaves the effect 80% of the range, with a plain add |
| 2026-12-23 | The music is at 40% of its first volume | The effects stand out |
| 2026-12-23 | The bow has no click, only the creak of the draw | The creak is enough |
| 2026-12-23 | Sound effects come from recordings, not calculation. Each was picked by ear from several versions | The calculated ones showed the intent but weren't good enough |
| 2026-12-23 | The time set aside for the AI is halved, to 20,000 cycles | Most of the game is in now |
| 2026-12-23 | He is wounded if she fell even once. Agreed, no longer a trial | |
| 2026-12-23 | A longer fight at a cave, about 60% of the way through. Her brother hides in it until she has landed 20 blows (first 12) | A pause in the chase, where she can use all her moves |
| 2026-12-23 | To try: she starts the fight at the cave with at least 3 hearts | Most players reach it with one, and then nearly always lost |
| 2026-12-23 | After a blow, nothing hurts the beast until it has answered with a swipe that has to be parried or ducked | Striking over and over held it in place, and drove it off without a scratch |
| 2026-12-23 | The beast's leap can't be parried. It crouches and flashes orange first | Makes her move, not only parry |
| 2026-12-23 | At the cave the beast also sends a wave along the ground, which can't be parried or jumped. The torch puts it out, but not once it has burned out | Nothing made her use the trees |
| 2026-12-23 | The fight at the cave takes place on one screen, which she can't leave | She could get away just by running |
| 2026-12-23 | The beast has 4 points of nerve at every visit in the chase. It was 4, 5 and 6 | |
| 2026-12-23 | The slash the beast throws can't be parried either, and is orange like the leap's warning and the wave. Replaces the one she could send back | One rule: orange can't be parried |
| 2026-12-23 | The wave has torn, ragged claws, and the slash smooth, shaded ones, in the front layer's own colours | Picked from three drawings |
| 2026-12-23 | No wall before the shrine | Climbing it made the last attack look odd |
| 2026-12-24 | A credits page opens from the title screen | One of the sounds has to be credited in the game |
| 2026-12-24 | The beast can't reach her brother in the cave, with a blow or the wave, even when his torch is out. Replaces the wave catching him there | It is too big to get in |
| 2026-12-24 | When she falls and the torch is out, she stays down. He comes to her, and the beast kills him | She got up by herself, so the stage could hardly be lost |
| 2026-12-24 | The view at the cave scrolls back to the left, as far as keeps her brother in the picture. Replaces the single still screen | The flat ground was too small to fight on |
| 2026-12-24 | The beast's long leaps are lower, and take as long as before | Its skull and horns are a sprite, which can't be shown near the top of the screen |
| 2026-12-24 | The fight at the cave takes 14 blows. Replaces 20 | 20 was too hard |
| 2026-12-24 | A parry does no damage, but the beast can't attack again straight away | Parrying is for staying alive, not for winning |
| 2026-12-24 | The slash and the wave are slower | More time to dodge |
| 2026-12-24 | Brambles slow the heroine and her brother down, and one swipe clears them. The beast swipes them away. Replaces blocking the way | They were already drawn as cut down after one swipe, but still blocked the way |
| 2026-12-24 | The beast throws sticks, which can be parried, and a slow green whirl, which can't. Replaces the slash and the wave | They stand out better, and are more fun to play |
| 2026-12-24 | A lit torch stops both at no cost. Neither can get into the cave | The flame is what keeps her brother safe |
| 2026-12-24 | The beast has a high lunge to duck and a low one to get away from, each with its own warning. The leap is kept for reaching her up high | She couldn't tell how to dodge the leap |
| 2026-12-24 | The cave is open at both ends during the fight. Her brother stays in it until the beast is driven off | It is drawn as a way through |
| 2026-12-24 | The disk switches a PAL Amiga to NTSC if it can. If not, or if memory is missing, it stops with one short message | On PAL the heroine can't be seen |
| 2026-12-24 | The switch assumes that the screen can show 60 Hz, with no question first | Most modern setups can |
| 2026-12-24 | The stick is now three shards of wood that don't spin, and the whirl is a wind with leaves in it. Both are shaded, with no outlines | The stick looked like a grey bone, and outlines didn't match the rest of the game |
| 2026-12-25 | The art is packed with ZX5 instead of our ZX0-style format | It saves little by itself, but it is a known format and needs no memory. An art packer of our own saved 11 KB more a stage, but was slower and needed 5 KB |
| 2026-12-25 | Sound gets a packer of our own | 104 KB instead of 124 for the first stage. Nothing ready-made was found that a 68000 can unpack quickly |
| 2026-12-25 | On disk, the left-facing heroine is stored as changes to the mirrored right-facing one. She is still drawn both ways | 25 KB less, together with new colour numbers, and either can still be changed freely |
| 2026-12-25 | The beast's leap goes for where she was when it crouched, not when it took off | It followed her up when she climbed away, which felt unfair |
| 2026-12-25 | In the chase, the beast growls 2 seconds before it shows itself, then roars in view before it attacks | It often got to her brother before she could go back for him |
| 2026-12-25 | She gets up with 2 hearts, not 1, and the fight at the cave no longer gives her any back. This replaces both rules of 2026-12-23 | One heart was too little to recover with, and a refill made the chase before it matter less |
| 2026-12-25 | Three stages, not four. The tower ends in the big fight at the top | One stage less to make |
| 2026-12-25 | Each wound belongs to a stage: the leg in the forest, the drawing arm in the village. The other two are dropped. Replaces the set order of 2026-12-23 | The end of the village can always show the same wound. It takes four versions of her, which is acceptable |
| 2026-12-25 | She and the beast lose matching things: her jump and its throwing, then her range and its leap | The fight at the top has to be close up |
| 2026-12-25 | The village is smouldering and empty, with roofs, barred gates and lamps to shoot down. It is a bit longer than the forest | See [the plan](3-gameplay.md#stage-2-the-village) |
| 2026-12-25 | The long fight in the village: her brother winds a gate open while she keeps the beast off him. Drawing it away must be easy | The opposite of the cave, but it mustn't get annoying |
| 2026-12-25 | To try: the beast's claws are red in the village | Green suited the forest, but the village is different |
| 2026-12-25 | Over the village, thin smoke is made by the program as it rises, and never repeats. The copper makes it sway and stretch, and draws a plain tower with one shaded side that grows as they get nearer. Red embers drift up | It looks alive for one bitplane of memory. The sprites that draw the stars and moon in the forest are free for the embers |
| 2026-12-25 | Why the village burnt is only hinted at: her brother burned the beast's home, and now theirs is burnt | The link is right, but it is better left vague |
| 2026-12-25 | Each stage loads its own tiles, back layer, map and tables. What the stages share stays in memory. Code of its own can come later | Memory, and the next stage loads in about 2 seconds |
| 2026-12-25 | Efficiency comes before being able to start the game from VS Code | The program had outgrown what AmigaDOS leaves free |
| 2026-12-27 | In the village, a barn and a house with a jammed back door replace the barred gates, and she pushes doors open instead of holding down | The gates felt isolated. She has to go over, crawl back in and leave her brother alone for a while |
| 2026-12-27 | The gate her brother winds open is the foot of the tower, and ends the stage. The tower in the distance slides out of view first, and its right side is never shown | It looked too small, and the gate should be part of it |
| 2026-12-27 | The gate fight takes 60 seconds instead of 40, and the beast's constant attack starts on the road before it | 40 was too short |
| 2026-12-27 | In the village the beast still throws its shards, but not the whirl | With nothing to throw, the game was weaker |
| 2026-12-27 | Only stones in the village's ground, with no earth under them | |
| 2026-12-27 | To try in the village: three things to crawl under, a wagon, a grain store on stone feet and a wall with a drain | We may not need all three. The feet of the grain store mustn't look too tall. See below for what stayed |
| 2026-12-27 | The village swaps the street's own tiles for the tower's near its end | More tiles, for a more beautiful tower. See [how](8-technical.md#more-tiles-than-the-map-can-number) |
| 2026-12-27 | The tower is square, seen at an angle without a vanishing point, and less of it is in view | Tim asked for it. It was round at first |
| 2026-12-27 | Under the wagon and the grain store stay as things to crawl under. The wall with the drain and the fallen house with straw are out | The drain didn't work, and one of the wagon and the fallen house is enough |
| 2026-12-27 | She leans on the barred door with the pose she has for anything that stops her | Instead of a push drawn for it. It also saves 5 KB |
| 2026-12-27 | The village stands on a hill, and its background is as long as the stage | The background repeated too soon, and showed no near houses |
| 2026-12-27 | *(Proposed)* It was a village that cast bells. See [its history](3-gameplay.md#its-history) | Something of its own instead of any burnt village. The idea is from a round with Codex, to be judged by how it plays |
| 2026-12-27 | Nothing is set aside for the beast's thinking any more, in either stage | Tim: use any compute reserves. It helps to pay for the 8 colours of the village's background. The beast's moves are already built |
| 2026-12-27 | The tower is seen from straight in front, with great buttresses and a level gate | The street is drawn flat from the side, so a tower at an angle never sat right in it |
| 2026-12-27 | Her brother crawls into the tower and winds the gate out of sight. He stops while the beast is near it. When she falls he throws his torch, once. Her blows don't drive the beast off there | A winch outside the walls made no sense. It also frees his sprite during that fight. The beast should be as persistent as at the cave |
| 2026-12-28 | The view rises with the road in the village, and the wall under a slope is built in level courses | Tim asked for it. Before, the climb showed more and more wall, and its stones slanted with the road |
| 2026-12-28 | The heroine is shown with four sprites, except in the crawl and the fall, and lends the other two to her brother whenever she can. Her sickle swing is now a hop, her slide is on her knees, and the end of her chop from the air has her legs tucked forward | He gets his own colours, red hair included, for about 1.5% of an update. Changing poses, not pixels, means that they can still be redrawn |
| 2026-12-28 | The picture is 312×224, in the middle of the screen, instead of 316×240 | TVs may hide the edges, and the hearts were as little as 1 line from the bottom. The black bars are now even. It also saves about 1% of an update |
| 2026-12-28 | The village is one fixed street, with larger houses, a tall house on fire, two great oaks and two smaller trees. The foreground was not as impressive as the first stage's | Tim: larger buildings or a larger tree, over budget on memory if needed. It has fewer different pieces in return |
| 2026-12-28 | The tower has great stones, a carving of a bell procession and a lamp on a stone of its own, after a picture from Tim. It is kept packed until she is halfway through the village, and from then on she can't go far back | There is no memory for it and the whole street at once |
| 2026-12-28 | The copper's tower in the distance is out | Tim: there is enough to see, and it still glitched |
| 2026-12-28 | The village's smoke moves with the street, up and down as well, and starts at the first burnt oak | It came loose from the street, and had no source |
| 2026-12-28 | The sound of brambles and the whirl are no longer loaded in the village | Neither is used there. It makes room for tiles |
| 2026-12-28 | Before the second grain store, the low house comes first, then a tall one with a burnt roof | Smoke should have something it comes from in the later part of the village too |
| 2026-12-28 | Behind the village is one picture of a river crossing, after a concept by Tim, that doesn't scroll. The copper mirrors it in the water, which ripples | It is calmer behind a busy street than the long background, and matches it better. It also saves 8 KB of chip RAM, for about 5% of an update |
| 2026-12-28 | The village's smoke rises only from what burns in the street: 13 places, over lit windows, hearths and burnt roofs, with four plumes that move from one to the next out of sight | Tim: floating smoke without a source looks bad. It ends by itself before the tower |
| 2026-12-29 | The beast walks in lurches, with now and then a jump further on, and gets a vanishing attack, a dive, a kick and a low throw in the village. Replaces the gallop, the low lunge and the picture of it standing | It should move like something unnatural. Ducking was too strong an answer |
| 2026-12-29 | The parry window opens as its arm goes back, and lasts a third of a second | The right moment came too late to feel right |
| 2026-12-29 | Two sprites side by side draw the beast's light parts, and one hit animation does for her blows and the torch | Better looking and cheaper, which pays for the new moves |
| 2026-12-29 | Her brother only spends the torch if the beast has reached her, or if he runs into it on the way back to the cave. Otherwise he helps her up for nothing | A fall far from the beast shouldn't cost a strike |
| 2026-12-29 | The first house across the way in the village is a fight of 8 blows, while her brother hides behind the hay with only the glow of his torch to be seen. Not if his torch is out. The second house stays as it was | Something different on the way to the tower, and all the sprites are free for the beast |
| 2026-12-29 | The high lunge uses the dive's drawings, from a hover in the air. Replaces rearing up and flying flat out | Its warning is the clearest, and it frees memory |
| 2026-12-29 | A leap hurts only with a swipe as it lands, which can be parried. Replaces a leap that hurts on contact and can't be parried | It wasn't clear if or when it would hit |
| 2026-12-29 | At the gate the beast's skull comes off and races along at the height of its head, with a trail that rises from the ground under it. She has to climb out of its way. Tim's idea. Replaces a first version low on the ground with a trail of fire, which could be jumped | A stronger end to the village, and a use for the tower's ledge |
| 2026-12-29 | Nobody can stand on the stone with the tower's lamp. Elsewhere, what is above the picture is cut off instead of all of her disappearing | A jump from there took her out of the picture |
| 2026-12-29 | The vanishing attack is saved for the tower, and the kick starts at the cave | Less that is new at once in the village |
| 2026-12-30 | Arrows can't be steered in flight. They are about 20% faster, and fall faster, so they reach as far as before | Hard to use |
| 2026-12-30 | Hanging lamps can't be shot down any more. They still hang there and flicker | It added little, and saves memory |
| 2026-12-30 | In the fight at the stable the beast comes from the left and attacks from the roof. The fight starts whatever the beast is doing | It could be skipped if the beast attacked at the wrong moment |
| 2026-12-30 | Her brother strikes as soon as he reaches the beast, without waiting for it to roar and lean down | He stood there doing nothing |
| 2026-12-30 | The racing skull keeps its jaw open, moves in every update, and has fog under it instead of thorns | It moved in every second update, which looked uneven |
| 2026-12-30 | The racing skull bobs, draws back a little and gathers speed, without a pause | It hung still for two seconds and then went at full speed at once |
| 2026-12-30 | The fog is violet-grey, is low, and tails off behind. It is a chain of swirls that roll back, each into the next one's place, in 16 pictures, over the full 64 pixels. It takes four sprites. The skull is smeared by its speed, without streaks. Tim chose it from ten sketches | The first fog hardly showed against the tower, and didn't move well. In the next one, a swirl disappeared each time round, and the one after rose too high in front |
| 2026-12-30 | The beast's low lunge is switched off for now | It came so rarely that nobody learnt the answer, and the racing skull already chases her off the ground |
| 2026-12-30 | The blow from above is as quick as the normal one. Shards can be parried for a third of a second, like every blow | Its arms were up for so long that people pressed too early, and one window for everything is easier to learn |
| 2026-12-30 | In the fights at the stable and the gate the beast stays when her brother saves her, and gives her about a second and a half once she is up | Tim's request, from his play test |
| 2026-12-30 | While she is up on the tower, the beast throws twice before it leaps, at 45 degrees at most | It never threw at her there |
| 2026-12-30 | A cracked bell on its beam instead of the two halves of a clay mould | The low half was too narrow for the two of them, so she was pushed into the high one, and nobody could tell what a mould was |
| 2026-12-31 | Facing left, the heroine is lit from behind, as strongly as from ahead when she faces right. Tim tried more light and turned it down | The sun is always on the right of the screen, and her shading was only mirrored |
| 2026-12-31 | The first music stays in the forest, with a barer opening, and the village gets a lament with bells | Claude and Codex both advised it. The village cast bells to guide the dead home, and it is the first place that should feel like a loss |
| 2026-12-31 | The hurdy-gurdy keeps its own tone, and gets two quiet strings an octave up that drift in and out of each other, and a steady pitch | Chosen by Tim from three. Copying the tone of a recording was tried twice: it was shrill, then it lost its twang |
| 2026-12-31 | If he was hurt at the end of a stage, his torch starts the next one with 2 strikes instead of 3 | Tim's request. How a stage was played should matter in the next |
| 2026-12-31 | Her brother stays away from the beast instead of following her to it, above all out of the picture | Tim's request. When she fought it from the left he walked right up to it from the other side |
| 2026-12-31 | She can leave her brother behind. He stops, an arrow points back to him, and the beast's next visit costs him a strike of the torch if she isn't back in time. Tim chose this over losing him at once, and over keeping the limit | A tester kept running into the limit, which felt like a wall |
| 2026-12-31 | Her brother is redrawn at 39 pixels, as a village lad: cream shirt with rolled sleeves, brown jerkin, plum trousers and scarf, a bandage and brown boots. The sunlit edge on his legs is bright. All of him is always blitted, with two joined sprites on top when his sister can spare them | He had her dress colours on his legs, and a round head from an older sort of game. The plum is also the colour of dark walls and trunks, and his legs vanished there without the edge |
| 2026-12-31 | He falls on his back, away from the beast, then sits up. He walks low through tunnels and waits on one knee. Drawn by hand, not from a generated body | Tim's choice. He should face the beast as it hits him. The generated body was not clearly better at this size |

## Open

In the order worth answering. Proposed answers are in the linked documents.

| Question | Blocks | Where |
|---|---|---|
| Which tools generate the art and music, and who cleans up the results? | Final art | [Presentation](5-presentation.md#making-the-art-and-music) |
| What are the characters called? | Story | [World](4-world.md#characters) |
| What do sprites 6 and 7 draw above the figures in the tower? In the forest it is the stars and moon, and in the village embers | Front layer's colours | [Technical](8-technical.md#figures) |
| Work with 1 MB of chip RAM and no expansion, such as a later A500 or an A1200. Agreed, for later | Nothing | [Technical](8-technical.md#the-wrong-kind-of-amiga) |
| Should it run on PAL machines that can't be switched to NTSC? | Release | [Technical](8-technical.md#still-open) |
