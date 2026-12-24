# Drawing characters

How to draw a semi-realistic person about 45 pixels tall, with a head about 8 pixels tall. Written for the heroine, and meant for the brother too. *(Proposed)*

Rules marked with a number come from the [sources](#sources). The rest come from redrawing the heroine and comparing the results. No source found covers a turned face or a shoulder at this size, so those two sections are our own findings.

## Proportions

- **Five to six heads tall.** A guide for pixel characters gives 4 to 6 heads for realistic figures at 48 pixels [1]. The heroine is about 5½. Fewer looks like a cartoon.
- **Length goes in the legs**, not the neck. One pixel too much neck is obvious.
- **Limbs are 2 to 3 pixels thick**, and taper. An even thickness looks like a tube.
- **Check the silhouette:** fill her with one colour. The pose and the weapon should still be clear [1].

## Edges, light and colour

- **No drawn outline.** Each material darkens into its own shadow colour at the edge. The cost is that she depends on contrast with the background [1], so always judge her on the real scene. The Blasphemous team does the same [2].
- **Light from the front, side and top** describes form best. Light from behind is for mood [3]. The heroine has the first, with a thin lit edge on her top and back.
- **Avoid pillow shading:** darkening a shape evenly all the way round looks puffy. Choose one light direction.
- **Two to four tones for each material**, in flat patches with hard edges. Avoid single stray pixels [3].
- **Shift the hue as well as the brightness.** Skin goes from grey purple in shadow, through orange, to light yellow [3]. Don't just add black or white.
- **Darken the far arm and leg** to separate them from the near ones [4].
- **Save the lightest colour** for the blouse, weapon points and the odd glint. A light pixel anywhere else becomes the first thing people see. Light lacing on her bodice was mistaken for a knife.
- **Leave out small details.** Three pixels of lacing were a detail too much, even in a dark tone, so her bodice is plain.

## The face

There is room for about 4 by 5 pixels of skin, so suggest features with shadow and don't draw them.

| Part | Do | Avoid |
|---|---|---|
| Eyes | One dark brown pixel each, under a fringe or brow shadow | Black dots, which look like a skull. Joined eyes, which look like sunglasses |
| Nose, side on | No pixel sticking out. The mouth and chin step back by one instead | A pixel past the face, which looks long even in a dark tone |
| Nose, turned | Nothing, or a one-step change of tone | Any dark pixel |
| Mouth | Leave out, or use one step darker than the skin | A line |
| Jaw | Shadow below it, to separate head from neck | An outline |
| Forehead | Mostly covered by hair | A large pale area |

- **Side on:** the eye is a soft brown shadow at the very front of the face, with nothing in front of it. An eye set further back looks wrong.
- **Not every frame needs an eye.** When she dips in the run, her fringe covers it.
- **Turned:** the far eye sits near the far edge, and hair shows on both sides of the face.
- General guides suggest eyes of 2 by 2 pixels or more at this size [1]. That suits large cartoon heads, not a head 8 pixels tall.

- **On hands and knees, turn the face a little towards us** and keep the hair off it: brow, eye, cheek and chin must all show. Side on, with hair over the brow, it becomes a blob.
- **Keep her eye dark when the sun is in front of her.** The warm edge must skip it, or her face loses its only detail.

## The body, turned to the camera

- Standing, jumping and attacks are turned. The run and crawl are almost side on.
- **The nearer leg turns out.** Its boot points at us, short and wide, while the other leg stays in profile. Two feet in profile make the whole figure look side on.
- **Show the dress strap.** It runs over the shoulder, inside the sleeve. Without it the arm looks glued to the chest.
- **Stand her upright.** Lean her back a degree or two, with the head over the shoulders. Any lean forward looks hunched at this size. Save it for the run and for effort.
- **Move the shoulders apart** by about 3 pixels each way, and the hips by about 1.
- **Show the near shoulder, the chest and part of the far shoulder.** The front of the bodice moves towards the way she faces.
- **Leave room for the waist:** about 5 pixels of plain cloth between the bust and the belt.
- **Suggest the bust with light and shadow only**, and no detail between the breasts:
  - Turned: one band of light, and one row of shadow below it, both right across the chest. A curve or light on the leading side alone turns her side on again.
  - Turned: keep a strip of shadow down the far side of the torso, darkest under the bust. Without it she looks flat.
  - Side on: a slight curve forward, with a soft shadow beneath.

## Joining an arm to the body

An arm looks glued on when it has a dark line all round it, one even tone, and a round end laid over the chest.

- **Start the arm at the shoulder's edge**, not inside the chest. An arm that starts further in looks dislocated across her front.
- **Keep the shoulder small:** no wider than the upper arm.
- **Don't put the sleeve's colour across the chest.** A white blouse band beside a white sleeve reads as one huge shoulder. Her bodice goes up to the collar instead.
- **No line round the arm.** Use one step of shadow, and only on what is directly below it.
- **Let the upper arm hang or swing** from the shoulder. Held out level, it looks like a wing.
- **Make the forearm one step darker** than the upper arm.
- **Keep elbows clear of the face.**
- **Keep things on her back clear of it too.** A bow tip beside the face looks like a pipe. Tilt it so the tip comes out behind her hair, and draw it darker than when it is in her hands.
- **What she holds goes in front of her.** A bow aimed down is drawn over her skirt, with the arm that holds it.

## Hair

- **One thick ribbon that splits only near the tip.** Shade it as a single rounded shape, from dark below to light above, with one long glint along its upper side. Separate strands in different tones look like noise. Start the ribbon and its glint at the crown, not behind the head, or the head and the tail look like two objects. Solid at the scalp, with clear pixels mixed in along the edges from about a third of the way down, and more towards the tips. Keep it about 4 pixels thick: a solid edge makes it look bulky.
- **On hands and knees it arcs up and back from the crown first,** with some volume, then falls past the near shoulder in front of the arm. Hanging straight down it looks limp, and it doesn't lie along her back.
- **It grows from the crown** and lies over the back of the head before it leaves it.
- **All the strands follow one wave**, which starts at the scalp.
- **A sudden turn cracks it like a whip.** The hair keeps going the old way, passes over her head, and the tip arrives last. Set an angle for the scalp, the middle and the tip in each pose (`whip`), with the tip always behind the scalp.
- **Never straight up.** Hair that stands on end looks like a flame. Bend it back over her.
- **The wave travels.** Hair moves like a snake through a tunnel: the bends stay still in the world and the hair slides through them [4]. As she runs on the spot in the drawings, the wave runs from head to tip.
- **Settings:** in [`heroine.py`](../art/heroine/heroine.py), `WAVE` is the length of the wave (11 pixels) and `BEND` how far it moves the tips (2.4 pixels).

## Cloth

- **Broad, uneven patches of tone.** A dark back, a mid front and one light patch at the knee. Even folds fanning out from the belt were tried and rejected: they look like stripes.

## Finish

- **A warm edge from the low sun** *(approved)*. The last pixel on the right of each patch takes a warm, lighter colour (`SUN` in the script). It lifts her off the dark trees, which are lit from the right too. It stays on the right of the screen whichever way she faces. The sun drifts across as the view scrolls, so it is sometimes on her other side.
- **No stray single pixels.** The script joins each one to the patch beside it (`tidy`), except in hair, thin lines and deliberate dots.

## Movement

- **Strong key poses first.** Add frames before or after them only once the movement works with as few as possible [5].
- **Exaggerate a run:** legs and arms fully stretched at the longest point, a turn of the chest [4], and a clear rise and fall.
- **Elbows open behind and close in front.** A fixed elbow looks stiff.
- **Standing still is a movement too.** The weight rolls between the legs, one knee gives, and the free arm follows a little late.
- **A swing needs its arc.** A few poses are too few to follow, so the blade leaves a pale crescent that starts at the blade and thins out towards where it came from. One that doesn't touch the blade looks like a second object.
- **Turn the body through a swing.** She winds up with her chest to us and finishes with her back to us. The turn shows the force more than the arm does.
- **A straight arm looks desperate, a bent one careful.** Keep the arm straight through the whole swing. When it points at us, draw it shorter, not bent.
- **Each attack needs its own outline.** The same swing at three angles looks like one move. Change the height of her hips and the direction of the arc too.
- **Empty hands make a better run.** Both arms can pump, and nothing crosses the body.
- **In a lunge, the back foot is flat and turned to the side.** On its toes it looks unsteady.
- **Work out where a carried item is** in every frame of a twist. She wears the bow with her head and right arm through it: the wood on her back, the string from her right shoulder to her left hip. Facing us, only the string shows; with her back to us, only the wood. With both behind her, it seems to float.
- **A string across the chest is dark and clearly diagonal.** Pale and near the middle, it looks like lacing.
- **Only the blade is solid.** The blur behind it is all mixed with clear pixels, thinner towards its tail, and never white. A solid blur looks like part of the weapon.
- **A duck is a small, closed shape.** Hips near the heels, back curled, one arm over the crown and the other in front of the brow. Leave a gap between the arms so the face still shows.
- **Climbing is drawn from the ledge, not from her feet.** Her hands stay on one spot of the ledge while the body rises past them, so set hands, knees and ankles by their distance from the corner (`HAUL` in the script). Hold her still for as long as each pose shows, or her hands slide.
- **Her far hand and leg are behind the block.** Only the nearer hand shows on its face.
- **She climbs by planting her nearer foot on top,** then moves her weight over it. The boot stays on one spot, and the front of the hem lifts with the knee so the boot shows. Swinging a bare leg up sideways was tried and rejected.
- **Six poses are enough for a climb,** each shown for three updates.
- **A blow goes through her in three poses:** she folds round it, is thrown open, then catches herself with an arm across her stomach. Going from closed to open shows the force. Her hair flies forward as her body goes back, then follows a pose late.
- **Hair and cloth arrive late.** The body moves first.

## Checklist

1. Is the pose clear as a solid shape?
2. Does she stand out from the darkest and the lightest part of the scene, at real size?
3. Is anything lighter than it deserves?
4. Is there a dark line where two parts should join?
5. Does the movement still work at game speed?

## Sources

1. [How to Draw Pixel Art Characters](https://pixnote.net/en/learn/character), Pixnote
2. [Blasphemous project updates](https://blasphemous.backerkit.com/hosted_preorders/project_updates?page=7), The Game Kitchen (read as a search summary only)
3. [Pixel art tutorial](https://www.androidarts.com/pixtut/pixelart.htm), Android Arts
4. [Sprinting animation](https://pixeljoint.com/forum/forum_posts.asp?TID=25257), advice from artists on the Pixel Joint forum
5. [Using a 3D pipeline for 2D animation in Dead Cells](https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-), Thomas Vasseur. Their characters are 3D models drawn at about 50 pixels tall

## Poses to draw: the beast's two lunges

**Notes for later. Nothing here is drawn or in the game yet.** The beast now has one leap, with one crouch before it. It comes down wherever she was, so it is hard to tell whether to back away, duck or climb. The idea is to split it into two lunges, each with its own warning and its own answer:

| | High lunge | Low lunge |
|---|---|---|
| She has to | Duck or slide under it | Back away, or get up on something |
| Warning, 2 poses | It rears up to its full height: arms spread high, skull and horns thrown back, one foot off the ground | It drops onto its hands: skull almost on the ground, back end high, claws dug into the earth |
| Lunge, 2 poses | Stretched out flat at her head height, arms reaching forward and legs trailing. There has to be a clear gap under it, of at least 30 pixels, which is her height when she crouches | Skidding along the ground, one arm sweeping ahead, no higher than her waist |
| Landing | The crouch it has now | 1 pose: slides to a stop with its claws in the ground |

- **The outline has to tell them apart,** one tall and one flat, as both flash orange. They need to be clear while she is running.
- **The warning poses matter most.** The rest could start out as the leap's poses.
- **Hold the last warning pose still** for at least a quarter of a second, so there is something to read.
- **The leap stays** for reaching her on a branch or the roof of the cave, with the crouch it has now.
- **It would cost** about 10 KB of chip RAM for 9 poses, from the 23 KB set aside for the beast, and about 5 KB of program for its sprite. That is an estimate, from what the poses take now.
- **Other poses that would help:** pulling an arm back and low before it throws the slash, so that it doesn't look like the close swipe, which can be parried. Losing its balance after a parry, instead of the pose for being hurt.
