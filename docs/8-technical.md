# 8. Technical

How the game uses the machine, and why. Items marked *(Proposed)* are suggestions, not yet agreed.

**Costs marked as measured come from [prototype step 1](#results),** run in an emulator, not on a real machine. The rest are paper estimates.

A **memory slot** is one turn at the memory. The display, blitter and processor all share them, so slots are the common currency for speed.

## Summary

| Topic | Choice |
|---|---|
| Target | NTSC, 30 updates a second, 312×224, one disk if it all fits |
| Display | Dual playfield: 7-colour front layer, 3-colour back layer, sky and back colours changed by the copper |
| Figures | Heroine and torch flame are sprites. Beast, brother, arrows and what the beast throws are blitted, with one more sprite each for the beast and brother |
| Scrolling | Mostly one direction per stage, with a small drift the other way |
| Tried in step 1 | Flipping figures while playing (fits for the beast and brother, not the heroine as well), and drawing on a single screen (not needed so far) |
| Sound | Four channels of music, one of them an echo. Effects are mixed into the drums, and a second one takes the echo's channel |
| Tools | C with 68000 assembly, amiga-debug for VS Code, tested on an emulator for now |

## Display

![Dithered dual playfield](../art/placeholder/dual-still.png)

The chosen look is the lower picture, E. See it [scrolling](../art/placeholder/dual-scroll.gif).

| Part | Bitplanes | Colours |
|---|---|---|
| Front layer: scenery, beast, brother, small objects | 3 | 7, plus transparent |
| Back layer: distant scenery | 2 | 3, plus transparent. The copper changes them down the screen |
| Sky | None | One colour per line, set by the copper |
| Heroine | Sprites | 15 of her own |
| Torch flame, parts of the beast and brother | Sprites | 3, shared with the heroine: orange, gold and cream |

- **Why dual playfield:** the depth looks far better than one layer, even with fewer colours.
- **7 colours is a hard limit** for the front layer. The hardware allows three bitplanes per layer.
- **Why only 3 colours at the back:** it looks nearly as good as 7 and leaves about 30% more time. No figures are drawn there, so the copper can change its colours freely.
- **Dithering** suggests more colours at no drawing cost. *(Proposed)* Use it on large areas such as hide and bark, and keep faces, hands and other small details solid.
- *(Proposed)* Each stage picks its own 7 front colours. The copper can also change them on the way down the screen, as the forest does below.
- **The picture is 224 lines high,** with 8 empty lines above and below, because a TV may hide about 12 lines at each edge. The hearts end 17 lines above the bottom of the screen, or 9 when the view has followed her up. The title and the loading screens use all 240.
- **The art is still drawn 240 lines high.** The game leaves out the top 16, which are treetops and sky (`CUT` in `art/forest/forest.py`).
- **NTSC makes the art look leaner.** Its pixels are about 6/7 as wide as they are tall, so figures look about 17% taller and thinner than in the first drawings ([comparison](../art/placeholder/ntsc-shape.png)). *(Proposed: accept this.)*

## Figures

| Object | Drawn by | Notes |
|---|---|---|
| Heroine | Sprites 0 to 5, joined in three pairs | Every pose fits in 48 pixels wide, hair and weapon included. Any height |
| Stars, moon | Sprites 6 and 7, fed by the copper | Behind both layers, and still on the screen (see below) |
| Her life | Four of the heroine's six sprites, below her feet | In front of the earth (see below) |
| Torch flame, brother's shirt | Sprite 6, fed by the copper | Lower down the screen than the sky (see below) |
| Beast's skull and horns, light on the arm and leg | Sprite 7, fed by the copper | The same |
| The rest of the beast and brother | Blitter, front layer | |
| Arrow, the beast's shards | Blitter, front layer | Small |
| The beast's whirl | Blitter, front layer | 48 x 46 |

- **Sprites 6 and 7 need help from the copper.** While the picture scrolls sideways, the chipset can't load sprite 7, or half of sprite 6 ([a fault in the original chipset](https://eab.abime.net/showthread.php?t=89276)). The sprites still work, so the copper can write their picture data on every line instead.
- **Measured in the emulator:** both show correctly while scrolling, in the forest and the tower. The one flaw is sprite 7 in the leftmost 5 pixels of the screen, where a single line can be wrong. It is probably the line where the picture wraps round in memory.
- **In the forest they draw the stars and the moon.** Sprite 6 is every star, one after another down the screen, and one flickers every other update. Sprite 7 is a thin crescent moon, 42 lines tall. It slides sideways as it goes down, so the curve is wider than its 16 pixels.
- **Below that they belong to the brother and the beast.** Sprite 6 draws the torch flame, then the brother's shirt. Sprite 7 follows the slant of the beast's skull and horns, then slides over to the light on the arm and leg. The rest of both is blitted. [`accents.py`](../prototype/step2/tools/accents.py) splits each pose, and chooses the path of the sprite.
- **Her brother is drawn for both of these ways** ([`brother.py`](../art/brother/brother.py)). Every pixel knows its garment, so each keeps its own colours: `shared` gives what the blitter draws, and `own` what the sprites below draw. His sister's sprites have no plum. They stay clear over his trousers and scarf, so the blitter's purple shows there in every pose.
- **This frees a colour of the front layer.** Bone white is only in the sprites now.
- **While she lies on the ground, her six sprites also draw her brother's orange, gold and cream,** as he stands over her. Each sprite has his lines first, then the words that move it to her, then hers. His own sprite only reaches 16 pixels of each line, and the blitter draws the rest of him, so nothing else changes where it can't be done: when he walks, crouches or falls, is less than 12 lines above her, or swings at nothing. It costs 4 KB of expansion, 4 KB of chip RAM and no time that shows (`patch_guard` in `main.c`). The three colours share their two high bits, so only the first sprite of each pair is stored.
- **She only needs four of her sprites, except when she crawls or falls.** Two joined pairs show her, and each pair can move sideways part-way down. It leaves one line empty, where the chipset reads its new place, so the pictures are stored as before, with a short list of the moves ([`lend.py`](../prototype/step2/tools/lend.py), `place_pair` in `main.c`). Her poses were drawn, or changed by a pixel or two, so that nothing is left out ([`heroine_fits.py`](../art/heroine/heroine_fits.py)).
- **She lends the other two to her brother.** Joined, they show him in the colours he was drawn in, red hair included, 16 pixels wide. The blitter still draws all of him underneath, so he goes back to the plainer colours he shares with the beast when she needs them: in the crawl and the fall, for the star of a parry, and while either of them flashes (`lend` in `main.c`). They aren't used while he winds the gate.
- **The fog under the racing skull takes four sprites,** side by side: the pair she lends, and 6 and 7 on the lines below the skull and the torch flame. Meanwhile her brother is in his plainer browns. Its three shades take the place of six of her colours from its top down, chosen because there is little of them below her waist. The copper sets them in the words that would place sprites 6 and 7, which are free on most lines. As she crawls or falls she needs the pair, so 6 and 7 draw only the front of the fog. The spark of a hit is left out while there is fog.
- **They share three colours with the heroine:** orange `f51`, gold `eb6` and cream `fec`. The orange is as red as it is for the torch flame. In her it is only the brightest strands of her hair. Every other pixel round the edge of the flame is left out, so it looks softer.
- **The copper draws the sun,** by changing the colour of the sky.
  - Changing a colour, waiting and changing it again takes at least 32 pixels, which is as wide as the whole sun. That made its narrow top come out square, and too far to the right.
  - So each line waits only once, then changes the colour four times in a row, 8 or 12 pixels apart. [`convert.py`](../prototype/step2/tools/convert.py) has the shape of each line.
- **Stars at the height of the figures go out.** This would only show if the beast stood on something tall.
- **What it costs** is in [Costs](costs.md).
- **Four of her own six sprites draw her hearts below her feet.** See [the hearts](#hearts-in-the-earth).
- **The heroine is always in front** of the beast and brother.
- **Her hair is drawn into her frames,** not made of separate moving shapes.

### Animation

- The heroine changes pose 15 times a second, and up to 30 for running and for fast actions such as a strike or parry. Every figure's position updates 30 times a second.
- *(Proposed)* Frames to plan for: 36 for the beast and 24 for the brother, each facing one way.
- **The heroine has 132 so far,** more than the 40 first planned:

| Action | Frames |
|---|---|
| Bow: five directions, on the ground (3 each) and in the air (2 each) | 25 |
| Sickle: across (8, with turning back from it), and down from the air (5) | 13 |
| Turn round at a run | 5 |
| Run | 14 |
| Idle | 8 |
| Jump, fall and land | 11 |
| Duck, and crawl on hands and knees | 17 |
| Hang from a ledge (3) and haul herself up (6) | 9 |
| Skid to a stop, after two frames of the turn | 1 |
| Slide and get up | 3 |
| Parry | 3 |
| Lean on an obstacle | 3 |
| Being hit, on the ground (4) and in the air (2) | 6 |
| Fall when beaten, lie there and get up | 6 |
| Pull her brother up | 8 |

### Masks

Masks are not stored. Colour 0 is transparent, so combining a frame's three bitplanes gives its mask, and the blitter does that once per new pose.

### Flipping while playing

The machine has no hardware flip, so facing the other way costs either memory or time. **Measured:** flipping all three figures while playing is too slow, but flipping only the beast and brother fits.

- **The heroine** is stored facing both ways, in the expansion. She answers to the player, so her poses can't be known early. The two directions are separate pictures, because the sun lights the same side of the screen whichever way she faces. That takes no extra memory, but about 100 KB more disk space before compression.
- **The brother** is stored facing both ways too, and only copied. Until 2026-12-30 he was half flipped and turned round in the game like the beast, for nothing.
- **The beast** is flipped while playing. It commits to a pose one update early, and each flip is spread over two updates.
- **Its art is stored half flipped.** A flip takes the blitter four passes. Two are done in advance, so facing left needs only the other two, and facing right undoes the first two. Both directions cost the same, which halves the worst case.
- **What it saves:** about 84 KB of the expansion (the beast's 65 KB and the brother's 19 KB).
- **If time runs short,** give the beast and brother a new pose every three updates (10 a second instead of 15). That lowers the average by 4 points, but the worst update hardly at all.
- **If that isn't enough,** store both directions of everything in the expansion and copy frames across. This costs about 130 KB of the expansion.
- *(Proposed)* When something can't be planned, such as the beast being hit, the old pose holds for one more update.

**Tried and dropped:**

- **A 128 KB lookup table** that flips 16 pixels at a time. The beast's worst update took 15.0%, against 9.3% for half-flipped art, and the table is bigger than the memory saved.
- **Cutting figures into strips** to skip empty space. It would skip about 13% of the beast and 8% of the brother (calculated, not built).
- **Letting the processor work while the blitter flips.** No gain with the AI stand-in, which reads memory all the time. Real AI code that calculates more might gain a little.

## Scrolling

| Stage | Scrolls | Small drift |
|---|---|---|
| Forest, village | Sideways, and in the village up with the road, 48 lines in all, and a little further when she is on a roof | 16 lines up and down, for jumps |
| Tower climb | Up and down | 32 pixels sideways |
| Tower roof | Not at all | |

- **Front layer:** sections are maps of 16×16 tiles, 256 pixels wide, that can follow each other in any order. Only the strip about to appear is drawn, and the picture wraps around in memory, so a stage can be any length. The forest has 12 sections, made from 631 tiles, and 22 more for the leaves and the candle that move. **1,365 is the most a stage can have,** because the map stores half of where each one starts in 16 bits, and a tile is 96 bytes. Tiles that differ by only a pixel or two are stored once, which saves about 28 of them.
- **Which section comes next** is picked as it's needed, from the ones for the part of the music being played. The same one never comes twice in a row.
- **Back layer:** a repeating picture that scrolls more slowly and needs almost no drawing. In the forest it is 384 pixels wide, so its trees are slow to repeat, and it scrolls at a quarter of the ground's speed. The colour behind it is the sky's. *(Proposed)* It can change between the opening, middle and closing sections, to bring the destination into view.
- **The sky stays fixed to the screen.**
- **The village must fit in one screen height,** rooftops included, and the tower is one screen wide.
- **The camera doesn't copy her every jerk.** It follows her running exactly. When something else moves her, such as catching a ledge, climbing, pulling her brother up, a hit or a wall, it glides after her. It also starts and stops gently when it leans, and when it rises with her. Before 2026-12-31 a caught ledge could move the whole picture 12 pixels in one update.
- **The view leans towards the beast and towards her aim.** The settings are above `camera` in [`main.c`](../prototype/step2/src/main.c).

### The copper list

Every line waits for the right edge of the picture, then changes one back colour and one front colour. One of the three back colours is enough, because each is never more than one step in 16 from what it should be. The upper 149 lines are longer, for the sky, and for the stars, moon and sun. When a layer moves up or down, the blitter copies its colours from a table covering its full height. Two lists are used in turn, so the copper never reads a half-changed one.

**The borders are black.** The Amiga fills them with colour 0, which is also the sky. So each line with sky in it sets that colour to black at the right edge, and to the sky at the left edge of the next line. *Shadow of the Beast* does the same.

- **It costs about 0.3% of an update,** and 2 KB of chip RAM. Done on every line, with nothing else changed, it cost nearly 2% and made updates late.
- **The picture is 312 pixels wide,** not 320, because the copper can only change a colour at certain places. The last 4 pixels on the right are border, and so are the first 4 on the left, which puts the picture in the middle.
- **The eyes in the undergrowth** are a back colour that turns orange for one line, so no sky colour is needed that low.
- **Not checked:** a real Amiga.

**Tried and dropped:** scrolling the undergrowth twice as fast as the trees behind it. It broke up the picture.

### Leaves and grass that move

**The grass is a layer of its own.** The floor tiles are bare earth, and each column of the map can have one piece of grass laid over them, level or sloping. It covers the foot of whatever stands behind it, so nothing has to be stored both with and without grass.

- **It is drawn whenever its column is:** as the scenery scrolls in, behind the figures, and when something small is erased. That is one more masked blit for each column.
- **There are 21 pieces,** each 16 pixels wide in up to four poses. They take 10.2 KB in the program and 20 KB of chip RAM. Four are for slopes, and three make a bramble.
- **It has two colours,** the leaf green and near-black. Brambles can use all seven.
- **A bramble is grass that slows people down.** It has two pictures: whole and stubble. The new one is drawn once everything else in the update is done, a column at a time.

Now and then a gust stirs the low leaves and the grass, and grass leans away from the heroine's feet. For leaves, the tile is swapped for another in the map, then drawn again on the screen. Grass is drawn again in another pose. [`breeze.h`](../prototype/step2/src/breeze.h) does it.

- **It only uses time spent waiting for the beam,** at most 11 columns an update. When there is no such time, the leaves wait.
- **The candle in the wayside shrine flickers** the same way, all the time, with a table of poses in place of the wind.
- **Leaves and grass near the beast, her brother or an arrow stay still,** because drawing them again would cut into the figure.
- **Anything in the map can move this way,** at 96 bytes for each extra tile.

### Sloping ground

Each section gives the height of the ground at the edges of its 16 columns, and it is straight in between. It rises 4 or 8 pixels in each column, to 16 at most, and always ends level, so the sections still follow each other in any order. The heroine, the beast, her brother and arrows all use the same height. The view stays still as she walks up a slope, because it follows her height above the ground.

### More tiles than the map can number

The map holds half of where each tile starts, in 16 bits, so it reaches 128 KB, or 1,365 tiles. Until 2026-12-28 it reached 64 KB, or 682. The village has 1,054 in chip RAM, and the tower would need another 286, more than there is memory for:

- **The tower is kept packed,** in 6 KB among the street's own tiles. Halfway through the village it is unpacked over the tiles that only the first part of the street used, 448 bytes in each update, or 128 in a long one. From then on she can't go back there. [`tower.h`](../prototype/step2/src/tower.h) does this.
- **The gate has 16 tiles of its own,** drawn again by the blitter whenever it moves: the archway, and in it the gate, as far up as it is.
- **Pieces are placed on steps of 16 pixels** wherever they can be, and houses share the tiles of their walls and thatch. The wall under the street repeats every 64 pixels and 32 lines, and the road rises in steps of 16, so that the stones interlock on the slopes too.
- **Chip RAM is the limit now:** about 21 KB are left in the village, or 220 tiles.

### The village's background

**It is one picture, the crossing at last light, that stays where it is on the screen.** It has a river, a bridge, a mill and a burning village on the far bank, in 7 colours and the sky's. Until 2026-12-28 the background was 1,280 pixels long and scrolled at a quarter of the speed of the street. [`crossing.py`](../art/village/crossing.py) has the picture's colours, the river and the places that smoke, and [`sky.h`](../prototype/step2/src/sky.h) shows it.

- **The river ripples without drawing.** Each of its lines is a line of the picture, from the bottom up, or one of 6 streaks. They were not stored a second time until 2026-12-30. With 4 colours, a line and its reflection need different ones, so now most of them are. The copper's modulo picks each line. The picture is 12 pixels wider than the screen on each side, so the scroll can move each line on its own, and the water ripples. One blit in each update writes the scroll of those 35 lines.
- **Above the picture, both planes of the back layer show one bitplane of smoke.** It is a ring of 152 lines that moves with the street. The copper makes it sway.
- **All smoke comes from something that burns.** There are 13 such places, over lit windows, hearths and burnt roofs. In three roofs it starts low in the hole, and is seen through the rafters.
- **Four plumes serve all 13.** Each goes on rising in a strip of its own, 64 pixels wide. When a place is about to come into view, the blitter copies a plume there, whole. When it is out of view, the plume goes to the next place along the street. Two places must not need the same part of the ring at once, which `crossing.py` checks.
- **The picture has two bitplanes, so 4 colours at a time, since 2026-12-30.** Until then it had a third from line 111 down, which slowed down the processor and the blitter. It is still drawn with 7 colours and the sky's. The copper changes the sky's and up to two of the others before each line, and makes 143 more changes along the 35 lines above the water, where the houses and the bridge are. [`four.py`](../art/village/four.py) works out which changes are worth their time. Red counts for more than other colours there, above all in the lit windows on the right, which are a few pixels each. In the picture 1.1% of the pixels are clearly different from the 7 colours, and in the river none.
- **A colour can change at three places in every 32 pixels,** next to one another without waiting. Any later one needs a wait first, which takes as long as another change. The places were measured in the emulator. The blitter fills in the sprites' words for many lines at once, which only works while the lines of the copper list are equally long. So those 35 lines are in three stretches, each with its own length.
- **In long updates, the smoke waits.** So does the glow of the embers.

### A street that rises

- **Heights are in steps of 16 pixels between sections,** so the pieces on the higher street use the same tiles. The slopes share theirs too.
- **The sky and the crossing stay where they are on the screen,** and the smoke moves with the street, sideways and up and down. Until 2026-12-28 the whole copper list went up and down with the street.
- **The street's own colours move with it,** so a house has the same colours at any height.
- **On a roof the view is up to 20 lines higher,** so the bottom of the smoke in a burnt roof would be behind the picture. It fades out over 10 lines there.
- **The gold of the fires fades to moonlight** at the tower, a few lines in each update.
- **The embers glow by changing their one colour** in that table, up and down in about 2 seconds. The beast's claws use the same colour, so they glow too.

### Hearts in the earth

The heroine never reaches the layer of earth under the grass, so her sprites are free there. Four of them show her life, at the bottom left. Each draws a human heart, 13 pixels wide and 13 tall.

- **Two lines of the picture set it up.** They have a copper list of their own, which the main list jumps to, and which jumps back. It gives the sprites new pictures, places and colours. [`pips.h`](../prototype/step2/src/pips.h) does this.
- **After that it costs the copper nothing,** and the pictures are only changed when she gains or loses one.
- **The view never drops so low that they are hidden.**
- **Sprites 6 and 7 can't help.** Scrolling takes away the memory reads that would give them pictures.
- **The same sprites drew wisps of fog before.** They cost about 3.5% of an update and 5 KB. An earlier fog over the grass made moire.

## The forest's colours

The front layer still has 7 colours on any one line, but each line can change one of them. **Near-black `101`, tan `b85`, purple `325` and brown `642` stay the same all the way down, and in every stage,** for the beast and brother. The scenery is drawn with them too. The other three are the stage's own. [`forest.py`](../art/forest/forest.py) sets what each should be on the way down, and works out the order of the changes.

| Lines of the layer | Colour 2 | Colour 4 | Colour 7 |
|---|---|---|---|
| 0 to 104: treetops | Middle green | Bright leaves | Dark green |
| 104 to 164: trunks, branches, her jumps | Warm light on the bark | Sun on the edges of the wood | Leaves |
| 164 to 228: the ground fight | Candle | Stone | Grass, and the beast's claws |
| 230 to 256: earth | Eyes in a burrow | Stones and roots | Dark green, under the grass |

- **Wood is near-black, purple and brown, with tan only on its brightest edges,** so that the figures stand out against it.
- **Stone has one colour of its own,** and shades into purple in scattered grains instead of a checked pattern.
- **Tops of ledges are a brighter green,** on the few lines where they can be.
- **Anything that climbs changes colour with height.** The slopes are low, so for now only the heroine climbs that far.

## Drawing on one screen

**It works, with no master copy.** The front layer has one copy instead of three, which saves 57 KB of chip RAM. Nothing was late or flickered in the five-minute worst case, forest or tower. See the [results](#results).

1. **Prepare:** decisions, flips and masks, new scenery just out of sight, and the next copper list.
2. **Work out the drawing.** Every blit goes on a list, with the line the beam must have passed before it can start.
3. **Draw** each thing as soon as the beam has passed it. The AI runs in the gaps.
4. **Read the stick and place the heroine** late, between drawing the small things and the big ones. See [control delay](#control-delay).

- **A taller layer:** 32 lines more than the picture, so a new row of tiles is always drawn out of sight and nothing waits for it.
- **Never missing:** the beast is drawn together with the scenery behind it, box over box. Only the parts of its old box that stick out are erased. The brother is drawn the same way, except where the two overlap. Then he is erased and drawn over the beast.
- **Clean scenery** comes from a small patch of memory behind each of the two, which slides along with them. The arrow, stones and flame keep a copy of what was behind them.
- **The cost:** about 3 to 4 points more of an update than the safe version, mostly for working out the list. Common cases are handled in assembly, and anything unusual goes through the C code.
- **A figure cut off at the left edge** spills into the hidden column on the right. That column is drawn again just before it comes into view. Until 2026-12-30 it was repaired in every update, and both figures were drawn again each time.
- **The AI must be able to pause.** In the prototype, the stand-in stops itself at the right line. The game would use a copper interrupt, and nothing it interrupts may use the blitter. *(Not built yet)* In a trial, each interrupt cost about 0.27% of an update (640 cycles). An update might need four to eight, so 1 to 2%. The stand-in's own way of stopping costs about 1.5%, so the change should roughly pay for itself.
- **The risk:** running far too late shows as flicker or tearing, where two screens would only show the old picture for longer.
- **Safe version:** two screens plus a master copy stays in the program for comparison.
- **Erasing straight from the tiles was tried,** with no patches and a tight assembly loop. In short runs the tower took the same time (92%), but the forest rose from 87% to 94%. Of 1,918 updates, 5 ran late and 4 had something drawn too late for the beam, against none with patches.
- **Why the patches win:** a masked draw has to read the background anyway. Reading it from a clean patch erases most of the old figure for free.
- **The limit is setting blits up, not blitter speed.** The drawing list uses about 8,000 memory slots per update, out of roughly 70,000 free (an estimate).

## Control delay

The joystick is read near the end of each update, not the start. The heroine is all sprites, so placing her takes only a few words of the copper list and can wait until just before the picture is shown.

| From reading the stick to the start of the picture | Average |
|---|---|
| Read at the start of the update | 33 ms |
| Read late, one screen | 7 ms |
| Read late, two screens, no master copy | 5 to 6 ms, varying from 1 to 13 |
| Read late, two screens and a master copy | 8 ms, varying from 3 to 15 |

- **A press also waits for the next read,** up to 33 ms, or 17 ms on average.
- **The camera and the other figures see where she went one update later.** Hits will have to allow for that.

## Frame budget

Estimated before the prototype. Worst case for one update, using the safe version with three copies. About 53,900 slots are free after the picture, sprites, sound and other fixed jobs.

| Job | Slots | Share |
|---|---|---|
| Beast | 7,000 | 13% |
| Brother | 3,300 | 6% |
| Arrow, stones, one spare object | 1,700 | 3% |
| New strip of scenery | 4,300 | 8% |
| Copper changing colours | 4,800 | 9% |
| Updating those colours | 1,400 | 3% |
| **Total** | **22,600** | **42%** |

- The 31,300 slots left are for the processor and for flipping. At best that is about half the processor's full speed, or roughly 125,000 cycles per update.
- **The expansion is no faster than chip RAM.** The processor has to wait for the display and blitter there too.
- What to cut if this doesn't fit is left open until there are measurements.

## Memory

*(Proposed)* Both tables depend on the frame counts above and on first guesses for sound. They assume the game takes over the whole machine.

### Chip RAM (512 KB)

The display, blitter and sound can only use this.

| Contents | KB |
|---|---|
| Front layer, three copies | 99 |
| Music samples | 100 |
| Beast, facing one way | 65 |
| Effect samples | 60 |
| Back layer | 41 |
| Scenery tiles (256) | 24 |
| Copper lists and colour table | 12 |
| Poses in use | 9 |
| Small objects | 4 |
| Other, including disk loading | 10 |
| **Total** | **424, leaving 88** |

- With one copy of the front layer, about 145 KB is left (57 KB more, measured).
- The tower's larger layers need about 15 KB more.

### Expansion (512 KB)

Only the processor can reach it, so it works as a store. Data is copied to chip RAM just before it's needed.

| Contents | KB |
|---|---|
| Program and working data | 70 |
| Heroine, facing both ways (118 frames, measured) | 233 |
| Section maps, tables and music score | 30 |
| Brother, facing one way | 19 |
| **Total** | **352, leaving 160** |

*(Proposed)* Uses for the space left: more scenery tiles, long sounds fed in piece by piece, cutscene pictures, and part of the next stage loaded early.

### Disks

- **One disk, if the three stages fit** as [estimated](costs.md#disk). The plan was two, swapped once, when there were four stages.
- Rough total: 1.8 MB before compression, about 900 to 1,080 KB after. One disk holds 880 KB.

### Packing the art

Reorder the art so it packs well, pack it with ZX5, and rebuild it after loading. Sound has [its own packer](../prototype/sound/README.md). **Measured on 2026-12-25** with the whole first stage, 594 KB raw, in the emulator:

| Method | On disk | Loaded after |
|---|---|---|
| ZX0-style, as it was until then | 293 KB | 15.5 s |
| ZX5 instead | 289 KB | 15.6 s |
| ZX0-style, with the art prepared better and the first version of the sound packer | 246 KB | 13.7 s |
| Our own art packer, with the same | 232 KB | 14.9 s |
| **ZX5, with the same and the sound packer as it is now, chosen** | **237 KB** | **13.6 s** |

- **[ZX5](https://github.com/einar-saukas/ZX5)** is a known format, needs no memory to work in, and is a little smaller than ZX0. Our own art packer was smaller still, but slower to unpack, and it needed 5 KB.
- **Our ZX5 packer** is [`zx5.c`](../prototype/loader/zx5.c). The official one takes minutes to hours and gigabytes for our bigger files, and came out the same to within 2% on the six we compared. The official unpacker reads our files, as version 1 of the format.
- **Bytes are stored down each column,** plane by plane, so similar ones sit together.
- **The colours are renumbered** so that similar shades share bitplanes. That costs nothing while playing. [`order.py`](../prototype/step2/tools/order.py) holds the order. It is good for the art as it is now, so look for a new one after big changes and for each stage: it does that too.
- **The heroine is drawn facing each way,** so either set can be changed freely, light included. On disk, the left-facing one is stored as its changes from the mirror image of the right-facing one. The two took 48 KB while only the warm edge differed. Since 2026-12-31 the left-facing one is lit from behind her, as the sun is on the right, and they take 60.
- **Her brother isn't stored that way,** as he came out bigger.

**Earlier test,** on 2026-12-21 and 22, with 298 KB of placeholder art ([full results](../prototype/packing/README.md)): LZ4-style was 47 KB against ZX0's 42, and about twice as fast. Shrinkler was 39 KB, but would have taken about 14 seconds.

**How *Dread* and *Grind* do it.** Both are recent first-person shooters for the A500. *Dread*'s [source from 2022](https://github.com/Krzysiek-K/Dread-source-drop) is public. *Grind*, its successor, isn't, but there is a [public unpacker](https://github.com/temisu/ancient/blob/master/src/GRNDDecompressor.cpp) for a "Grind" format.

- ***Dread* packs with deflate,** the method zip uses. Our prepared art comes to 41 KB that way against ZX0's 42, but the [unpacker it uses](https://github.com/Krzysiek-K/Dread-source-drop/blob/HEAD/dreadmake/src/inflate.asm) is rated by its author at about 25 KB a second on an A500. That is about 7 seconds for this art, against 1.2.
- **The Grind format** is similar to deflate, with data padded to 512-byte disk sectors. It wasn't tested here.
- **We copy *Dread*'s loader design:** no operating system, the disk read directly, and the next track fetched while the last one is being used.
- **It needs 13 KB of chip RAM** for its track buffer while loading, more than the 10 KB set aside above for loading and everything else.

### The disk loader

[Prototype step 2](../prototype/step2/README.md) loads this way. The loader was first built and tested [on its own](../prototype/loader/README.md). It reads the disk from interrupts while the main program unpacks what has arrived. **Measured** in the emulator:

- **Speed:** the disk delivers about 22 KB a second. The first stage, 594 KB of art and sound, takes up 237 KB of the disk and is ready in 13.6 seconds (2026-12-25). The art alone, 392 KB, takes 7.4 in the separate test.
- **It loads in two parts** (2026-12-25). The boot block loads the program, then the hints, the credits and the title's picture load, and the disk stops. The picture starts to appear about 12.5 seconds after switching on, 3 of them the Amiga's own start (2026-12-26). It was 11.5 when the title was only words. Fire starts the stage loading, with a hint on show, which takes 13.6 to 13.8 seconds. Then it asks for fire again, and the stage starts after 0.8 more with an empty screen while the game sets itself up. That was 1.6 until the splinters were drawn faster. How the hints are stored is in [`hints.py`](../prototype/step2/tools/hints.py).
- **From switching on,** before that, the game was running after about 14 seconds with the art of 2026-12-22, against 41 when AmigaDOS loaded it as one big file. It takes longer now that there is more to load.
- **The expansion holds one copy of everything.** What the display, blitter and sound use is unpacked straight into chip RAM, so step 2 needs 140 KB less of the expansion.
- **The program has its own stack** and never calls the system. Before, a program about 7 KB bigger crashed at start-up, because its stack ended up in chip RAM that the game was using.
- **Sound packs to 104 KB from 158,** with [a packer of its own](../prototype/sound/README.md). It needs 12 KB to work in, borrowed from chip RAM that is still free then.
- **Faults:** with a damaged sector, or no data for two seconds, it tried again and every byte came out right.
- **It uses no timers,** so it doesn't clash with the music. Playing music while loading isn't tested.
- **Each stage has its own tiles, back layer, map and tables,** and nothing else is loaded again. Going on to the next stage takes about 2 seconds of loading (2026-12-25). The heroine, the beast, her brother and the sound stay in memory.
- **Hard drives aren't supported.** The loading code is separate, so that could be added later.
- **Not tested:** a real Amiga, starting the motor from a standstill, and swapping disks.

### The wrong kind of Amiga

Built on 2026-12-24, in [`boot.s`](../prototype/step2/src/boot.s). The boot block checks the machine before it loads anything, and shows a message in the system's own alert box if the game can't run. There is one message for everything. It adds nothing to the program.

| Machine | What happens |
|---|---|
| Not 512 KB of chip RAM and 512 KB of slow RAM at `$C00000` | It stops, and says what is needed. Before, it ended in a Guru Meditation. Other extra memory doesn't help yet, as the program is built to run at that address |
| PAL, with a newer Agnus chip (ECS or AGA) | It switches the machine to NTSC, and plays |
| PAL, with the first Agnus chip (OCS) | It stops, with the same message. The heroine would be invisible: the sprites load their headers at line 25 there, not 20, which undoes the copper's placing of them. The game would also run a sixth slower |
| Fast RAM as well, more chip or slow RAM, or an A1200 with slow RAM | It plays. Nothing was late in about 1,900 updates of the demo with fast RAM, or 1,500 on an A1200 |

- **PAL is found by counting the lines of a picture.** The switch is `BEAMCON0`. The lines are counted again after it, as the oldest chips ignore it. The screen has to accept 60 Hz. The game can't check that, and assumes it does.
- **Kickstart 2 can put the boot block in the expansion,** where it overwrote itself while moving the program there. It now does that from chip RAM.
- **Tested in the emulator only,** with Kickstart 1.2, 1.3, 2 (37.132) and 3.1.
- **A standard NTSC A1200 could run the game, but this disk can't yet.** It has 2 MB of chip RAM and no memory at `$C00000`, so it gets the message. As a test on 2026-12-24, the program was built to run at `$100000` in chip RAM instead. The demo then ran on an emulated A1200 with nothing late in 2,792 updates (45% on average, 71% at worst), and four pictures looked right. The sound wasn't checked. One disk for both machines would need the program to be moved to either address as it loads. [On the list for later](decisions.md#open), with 1 MB of chip RAM.
- **It can't tell when an emulator is too slow for the game.** The game's clocks slow down with it.

## Sound

- **Up to two effects play at once.** The first is [added to the drums](#sound-effects). The second takes the channel of the tune's echo. The tune is never interrupted, and the bass only by the beast's shriek.
- **Parts are mixed into single samples beforehand,** such as chords, drums with bass, and echoes. This costs no processor time, and short loops can be cut from generated music.
- **The fourth channel plays a quiet echo of the tune** when no effect needs it. It needs no extra samples.
- **No echo inside the drum channel.** It was tried at several strengths, and the plain drums sounded best.
- *(Proposed)* Long loops are fed in from the expansion, at about 1% of the processor's worst-case time per channel.
- **Efficiency decides the music format,** not which tools can open it.
- **We use [our own player](#the-music-player).** It works the same way as [Light Speed Player](https://github.com/arnaud-carre/LSPlayer), which was tried in the prototype and made no difference to the game's speed.
- *(Proposed)* Each stage has one set of samples shared by several short sections of music, as *Beast II* and *III* did. Their in-game sets are 57 to 88 KB, within the 100 KB allowed here.
- **Music is timed by its own timer,** not the screen refresh, so it plays at the same speed on NTSC and PAL.

### Sound effects

Built into prototype step 2 on 2026-12-23, in [`voices.h`](../prototype/step2/src/voices.h) and [`effects.py`](../music/effects/effects.py). All but a few layers come from recordings. [Their sources and licences](../music/effects/CREDITS.md).

- **Mixing is a plain add,** 4 bytes at a time, in an interrupt for every 140 bytes. It takes 2.6% of an update while an effect plays, and 0.7% on average in a hard-fought stage.
- **The sum always fits,** because of how loud things are stored. The drums peak at 48 of 127. While an effect plays they drop to half, from a copy in the expansion (21 KB), which leaves 102 for the effect. Halving or limiting while mixing cost up to twice as much.
- **The music is at 40% of its first volume,** so that the effects stand out.
- **The drums never change pitch,** at 8,363 Hz, so everything mixed into them plays at that speed. The same recordings at another speed always take the echo's channel: the throw, the yelp as the beast flees, and its growl before it returns.
- **The beast shrieks when it shows itself:** as the stage starts, over the heroine when she has fallen, and as the long fight starts. Single attacks have the roar, so the shriek stays rare. It is an elk's bugle over the snarl of the attack roar, mixed beforehand into one sample. Mixing the two while playing would save no memory, as the elk lasts as long as the whole.
- **The shriek plays on two channels:** the echo's, on the left, and the bass's, on the right. The copy on the right is 0.7% faster, so the note beats, about 11 times a second. The two also swing in loudness, one up as the other goes down, 2.5 times a second. The bass falls silent for those 1.6 seconds, then carries on from where the music has got to. The drums and the tune play on, and so can one more effect, mixed into the drums.
- **When there are too many,** the more important one wins: falls, warding off, the shriek and the attack roar, then hits and parries, then weapons, then jumps. Letting an arrow go cuts off the creak of the bow.
- **Checked in the emulator:** in the log of the sound chip, the mixed sound matched the sum of the two samples. No update was late in 39,270, over 8 stages played by the test player.
- **To hear them without the game,** make a page with [`page.py`](../music/effects/page.py).

### The music player

Built into [prototype step 2](../prototype/step2/README.md) on 2026-12-22, in [`music.h`](../prototype/step2/src/music.h). All the work of turning notes into settings for the sound chip is done on the PC by [`player.py`](../music/forest/player.py). The Amiga only copies what changes, 50 times a second.

| | Forest music, on 2026-12-22 |
|---|---|
| Processor time | About 1% of each update on average. The slowest single tick took 1.7%, and an update has one or two ticks |
| Samples, in chip RAM | 86 KB, of the 100 KB allowed |
| Score, in the expansion | 6 KB for 103 seconds |

- **Measured in the emulator:** eight runs of 30 seconds, four with music and four without, on the first version. Twelve more on the second version, all with music. Nothing was late in any of them.
- **Each stage has its own music** since 2026-12-31, made by [`build.py`](../music/build.py). It shares all the samples but one, 7 KB, which is loaded with the stage: the forest's plucked string or the village's bell. The scores are 4 KB for the forest and 3 for the village, and only one is in memory. In the emulator both stages had the right music in memory after changing from one to the other, and none of about 1,000 updates in each was late.
- **Sections:** the music is in blocks of four bars, the same 12 blocks in each stage. The game asks for a part, and the player moves on when the block ends, so within 9 seconds in the forest and 7 in the village. Leaving the opening adds a two-bar lead-in.
- **Compared with Light Speed Player** (v1.33, standard mode) on 2026-12-22, both playing the first version of the music in the same prototype. Four runs of 30 seconds each, two in the opening and two in the closing. The whole update took the same time with either, to 0.1 points, and nothing was late.

  | | Ours | Light Speed Player |
  |---|---|---|
  | Average tick, opening / closing | 0.26% / 0.38% of an update | 0.34% / 0.40% |
  | Slowest tick | 1.7% | 1.1% |
  | Score | 6.8 KB | 11.7 KB |
- **Checked against the score:** in 1-second stretches from all three parts, every sample byte the emulated sound chip fetched was the right one. In a few stretches, the emulator's log lacked one of the volume changes. It was there when the stretch was run again.
- **It uses both timers of CIA B,** and the measuring code uses timer B of CIA A.
- **It turns off the Amiga's second, duller sound filter,** the one tied to the power light.
- **Not done yet:** a test on a real Amiga.

## Tools

| Need | Choice |
|---|---|
| Language | C, with 68000 assembly for flipping, the copper, the blitter and the drawing burst |
| Compiler, debugger, profiler | [amiga-debug](https://github.com/BartmanAbyss/vscode-amiga-debug) extension for VS Code |
| Engine | Our own. *(Proposed)* [ACE](https://github.com/AmigaPorts/ACE) is a useful reference |
| Testing | Emulator for now, with `--warp_mode=1` for test runs: about five times faster, with the same measurements. A real Amiga 500 may be possible later |

- **The extension's profiler works for NTSC,** although its display is laid out for PAL's 313 lines. On Linux its NTSC setting does nothing by itself: the emulator also needs `uae_ntsc = true` ([how](../prototype/step1/README.md#ntsc-in-the-emulator)).
- **Timing bars:** the program also changes the border colour while each job runs. This shows its cost in any emulator and on a real machine. Timing every job took 1.5% of an update by itself, so since 2026-12-30 that only happens while the bars are on, or with `cfg.bars` at 2, which counts without showing them. Otherwise only waiting is told apart from working.
- The emulator needs a Kickstart 1.3 ROM.
- **Emulator only is a risk for the single screen,** which depends on exact timing. Check it on a real machine before relying on it for release.

## Prototype step 1

Three figures moving and overlapping over a scrolling, layered background. This defines step 1 of the [prototype plan](7-prototype.md).

**Built and measured in an emulator on 2026-12-21:** [program and instructions](../prototype/step1/README.md).

### Results

**It fits, on [one screen](#drawing-on-one-screen),** with the heroine stored facing both ways and the beast and brother [flipped while playing](#flipping-while-playing).

| Part | Question | Answer |
|---|---|---|
| 1a | Do the profiler and the program's own timing agree? | Yes, to within 0.4% for every job |
| 1b | Does the design fit? | Yes. No late updates in the five-minute worst case. No flicker or tearing in the 78 updates compared picture by picture, forest and tower |
| 1c | Can we afford flipping while playing? | For the beast and brother, yes, from half-flipped art. For all three, no: 435 late updates with the blitter and 766 with the processor |
| 1d | Is one screen free of flicker? | Yes, alone, when the drawing is worked out ahead. No flicker in the 234 updates compared picture by picture. Simpler ways flickered |
| 1e | Will the tower work? | Yes. No late updates in the five-minute worst case |

| Version (five-minute worst case) | Average update | Worst update | Late, of 8,992 | Chip RAM left |
|---|---|---|---|---|
| **Forest, one screen, recommended** | 86.1% | 106.1% | 0 | 146 KB |
| **Tower, one screen, recommended** | 91.8% | 108.9% | 0 | 146 KB |
| Forest, safe version | 77.8% | 90.8% | 0 | 89 KB |
| Tower, safe version | 80.5% | 95.4% | 0 | 89 KB |
| Forest, safe version with 10 poses a second | 75.1% | 90.3% | 0 | 89 KB |
| Tower, safe version with 10 poses a second | 77.9% | 96.7% | 0 | 89 KB |
| Forest, beast and brother flipped from normal art | 79.4% | 99.1% | 2 | 89 KB |
| Tower, beast and brother flipped from normal art | 81.8% | 101.7% | 206 | 89 KB |
| Forest, everything stored in the expansion | 72.9% | 85.2% | 0 | 89 KB |
| Tower, everything stored in the expansion | 75.1% | 90.1% | 0 | 89 KB |
| Forest, the beast's two directions in chip RAM | 71.1% | 82.4% | 0 | 28 KB |
| Forest, all flipped by the blitter | 81.2% | 108.3% | 435 | 89 KB |
| Forest, all flipped by the processor | 82.7% | 113.3% | 766 | 89 KB |
| Forest, everything stored, one screen and a master copy | 76.1% | 87.9% | 0 | 122 KB |

- **Chip RAM left** is after setting aside 160 KB for sound, 36 beast frames, 256 tiles and 10 KB for other uses.
**One screen, after its list building was moved to assembly** (short runs from four parts of the test):

| | Average update | Worst update | Late | Building the list |
|---|---|---|---|---|
| Forest | 80% (was 87%) | about 100% (was 106%) | 0 of 2,105 | 13% (was 19%) |
| Tower | 84% (was 92%) | 103% (was 109%) | 0 of 2,105 | 13% (was 19%) |

- **Pictures:** identical to the safe version at every point compared, with no flicker in the 78 updates checked picture by picture.
- **Room for more AI:** 20,000 more cycles in the forest and 16,000 more in the tower still ran with nothing late, in 573 updates each. More than that was not tried.
- **What made it slow:** the picture's own memory use roughly halves the processor's speed while the screen is drawn, so the fix was fewer instructions and fewer memory accesses, not faster drawing.

- **One screen can go over 100% without being late.** The drawing can finish a little after the update ends, as long as it stays ahead of the beam. It was always at least 80 lines ahead. The next update then makes up the time.
- **The safe version leaves a little more in the tower.** The AI stand-in uses 40,000 cycles. From these figures, it could grow by about 6,000 in the tower and 16,000 in the forest before anything ran late, or by about 19,000 in the tower with everything stored. At 64,000 cycles, a short run of the recommended version was late in 53 of 386 updates in the forest and 100 of 386 in the tower.
- **The five-minute runs** were made before the list building was sped up. The first four rows come from the last build before that. The last four come from the earliest. Forest with everything stored in the expansion was run on both, and differed by less than half a point.
- **Not covered:** the tower's back layer only drifts, so a taller one that scrolls further still has to be added. The background's 240-pixel repeat sometimes shows two moons.

**Two screens with no master copy** is a middle way. Each screen saves what was behind its own figures and puts it back. It needs no waiting for the beam, no interrupts and no extra 16 lines. Measured in short runs, with the AI stand-in at 40,000 cycles:

| | Mean | Worst | Late | Chip RAM free |
|---|---|---|---|---|
| Forest | 86% | 96% | 0 of 1,719 | 114 KB |
| Tower | 89% | 99.8% | 11 of 2,865 | 114 KB |
| Tower, AI at 36,000 cycles | 87% | 98% | 0 of 2,865 | 114 KB |

- **The tower needs about 4,000 cycles back.** The forest has about 4,000 to spare: with 8,000 more, 1 of 573 was late.
- **A late update shows the old picture for one more frame.** It can't tear or flicker.
- **Drawing the beast with its scenery, as one screen does, was slower here.** In the tower it was late more often, so it was left out.

Where the time goes, in the safe version. One screen spends about 4 points more on erasing, because that includes working out the list. The estimate was a share of the free memory slots, and the measurement is a share of the whole update's time, so they compare only roughly.

| Job | Estimated | Average | Worst, forest | Worst, tower |
|---|---|---|---|---|
| AI stand-in | – | 20.4% | 20.5% | 20.5% |
| Logic | – | 1.3% | 1.5% | 1.4% |
| Heroine pose | – | 2.5% | 6.1% | 6.1% |
| Beast pose, with flip | – | 8.1% | 9.6% | 10.2% |
| Brother pose, with flip | – | 5.2% | 8.1% | 7.9% |
| New scenery | 8% | 7.0% | 15.5% | 16.6% |
| Erase figures | with drawing | 8.4% | 10.9% | 11.1% |
| Draw figures | 22%, with erasing | 21.9% | 24.4% | 26.9% |
| Copper list | 12%, with colours | 3.9% | 5.9% | 6.0% |

### If we need more speed later

Good enough for now (2026-12-21). Ideas, most promising first:

1. **Spread out the scenery work.** It averages about 10% of an update but peaks at 19% in the forest and 22% in the tower, when an edge of the layer and a figure's patch need tiles in the same update. Some of that could wait an update, because it is out of sight.
2. **Skip what hasn't changed.** The test moves everything in every update. A figure that keeps its pose and place, with nothing touching it, needs no drawing at all.
3. **Trim the list further.** It still takes about 13%. What is left is spread over the small things (about 3%), the big figures (about 2%) and the C code around them.
4. **Slow the poses.** Ten poses a second instead of 15 saved about 3 points in the safe version.
5. **Give the AI less time,** or spread its decisions over several updates.

Still to do before the game relies on this:

- **Build the copper interrupt,** so that drawing can cut in on the AI. Only its cost has been tried. Nothing it interrupts may use the blitter.
- **Allow for the late joystick read in hits.** The camera and the others see where the heroine went one update later.
- **Run on a real Amiga.** Everything so far is from an emulator.
- **Repeat the five-minute worst case.** The latest build has only had short runs.

Tried and not worth repeating: two screens with no master copy, and erasing straight from the tiles. Both are described above.

A trap in `fast.s`: the compiler may keep its stack frame in register A5, so the assembly must save it before using it.

### What it contains

- A test program that starts from a disk image, with placeholder art. It is not a game.
- The display described above, at 320×240 and 30 updates a second, with a forest that repeats.
- The heroine, run left and right with the joystick, with a simple jump to show the drift.
- The beast and brother moving on fixed paths that cross each other and her, with the flame, an arrow and two stones.
- **A worst-case script** that plays the same way every time: everything overlaps, the screen scrolls, and figures turn round often.
- Looping samples on all four channels.
- **A stand-in for the AI:** a loop that uses up an adjustable amount of processor time, starting at 40,000 cycles per update.
- Timing bars, and a count of late updates.

### Order of work

| Part | What | Question it answers |
|---|---|---|
| 1a | A nearly empty NTSC program, with timing bars | Does the profiler work for NTSC, and do the two methods agree? |
| 1b | The full scene in the safe version: three copies, both directions of every figure stored | Does the design fit at all? |
| 1c | Flipping while playing | Can we afford it? |
| 1d | One screen plus a master copy, then one screen alone | Does it stay free of flicker? |
| 1e | The same scene scrolling up and down | Will the tower work? |

Each option can be switched on and off, so versions can be compared.

### Not included

Attacks, hits, real AI, linked sections, disk loading, music and final art.

### Art it needs

- A walk for the beast, which has only three poses so far.
- The heroine in 15 colours, in poses no wider than 48 pixels.
- The forest split into 16×16 tiles, in the new colours.

### Passes when (all met, in the emulator)

- The worst-case script runs for five minutes in the emulator with no late updates and the AI stand-in running.
- No flicker or tearing is visible.
- Everything fits in memory, with the sound space set aside.

**Result:** a disk image, and the tables in this document with measurements next to the estimates.

## Prototype step 2

The heroine's movement and weapons, on step 1's single screen: [program and instructions](../prototype/step2/README.md). The settings that decide the feel are together at the top of [`control.h`](../prototype/step2/src/control.h).

**The whole first stage, played by a scripted test player in the emulator on 2026-12-24,** 24 games at each skill. The fight at the cave takes 14 blows, a parry does no damage, and she stays down once the torch is out. Measured again on 2026-12-25, with the leap aimed at where she was as it crouched, and more notice in the chase. Played again the same day, when she got up with 2 hearts and the cave stopped refilling them. 13 of 234,344 updates were late, by up to 30% of an update. Each shows the picture before it for 1/30 of a second longer.

| Test player | Stages won | Won the fight at the cave, of those who reached it | The same with 1 heart, and at least 3 at the cave |
|---|---|---|---|
| Good: parries most blows and shards, ducks the high lunge, jumps or runs from the low one, climbs away from the whirl | 7 | 11 of 23 | 2, and 8 of 22 fights |
| Average: misses about half its parries | 0 | 0 of 19 | 0, and 0 of 14 fights |

- **The fight takes** 69 seconds, in the middle case. The good player was hit by 41 of 186 lunges and leaps, and 6 of 28 whirls.
- **Climbing as soon as it crouches** now works: 2 of 103 leaps hit a test player that did so, where it was 49 of 64.
- **The torch decides it.** Nearly every lost stage ended with her fourth fall, or her third if the beast had got to him as well.
- **Her falls were tested in 13 places** in and around the cave and on both sides of it, on each branch, on the roof and on the ground, with the torch out and low. With it out, the stage was lost within 9 seconds. Otherwise he got her up within 6.
- **Someone who only swings** loses 1 to 3 hearts on the beast's first visit, and has used up the torch by the third or fourth.
- **It shows that the stage can be won, not that it is fun.** The test player reacts faster than a person, but handles jumps and rocks badly.

**The forest redrawn, measured in the emulator on 2026-12-22,** with music, in runs of 1,697 updates:

| | Average update | Worst update | Late | Drawn too late |
|---|---|---|---|---|
| Before: the demo, and two runs with the stick moved at random | 70% | 98% | 0 of 5,091 | 0 |
| After: the demo, and five random runs | 73 to 77% | 100% | 0 of 10,182 | 0 |
| With the new trees and moving leaves: the demo, and three random runs | 86 to 88% | 99% | 0 of 6,788 | 0 |
| With the denser distance, and the stars, moon and sun: the same four runs | 87 to 89% | 102% | 0 of 6,788 | 0 |
| With the grass layer, and new ground and objects: the demo twice, and two random runs, one of them longer | 85 to 88% | 110%, still shown on time | 0 of 9,867 | 0 |
| With slopes, brambles, the tunnel and fog: the demo, and two random runs | 88 to 89% | 119%, still shown on time | 0 of 4,786 | 0 |

- **Where the time went:** about 3% on what she can stand on and how the beast and brother climbed the banks it had then, 1% on the copper list, and the rest on drawing.
- **The moving leaves account for the higher average.** They fill time that was spent waiting.
- **Chip RAM:** about 77 KB more than before the redraw, for the extra tiles, the wider back layer, the grass and the fog.
- **Loading:** 9.3 seconds, for 416 KB of art and music that took up 166 KB of the disk. Now it is 444 KB, in 187 KB. It takes 9.9 seconds. The stage has to pack into 192 KB to load this way, so it is nearly full. *(With the sounds, on 2026-12-23, it packs to 250 KB, so it is loaded in two parts.)*
- **Every section can be crossed both ways,** checked on a PC with her control code, also with a jump as low as a leg wound might make it.
- **Not checked:** the split between the two speeds on a real Amiga.

**The first version, measured in short runs in the emulator on 2026-12-21,** forest only, with the AI stand-in at 40,000 cycles:

| | Average update | Worst update | Late | Drawn too late |
|---|---|---|---|---|
| Stick moved at random, six runs | 70% | 101%, still shown on time | 0 of 3,582 | 0 |
| The demo, once through | Not noted | 85% | 0 of 1,019 | 0 |

- **It isn't directly comparable with step 1,** whose script was built to be the worst case. The beast and brother move less here.
- **Her controls cost little:** reading the stick, moving her and changing her pose take about 5% of an update, 9% at worst.
- **Scenery in memory was correct** at the end of every random run. A later check found that an arrow half off the left edge could leave a piece behind when the view moved left. That is fixed.
- **Arrows are hidden in the top 8 lines.** An arrow there was sometimes drawn a few lines after the beam had passed it.
- **An arrow touching one figure is drawn straight after it,** not after both. Waiting for the second made one arrow, passing the beast's shoulders, a line or two late in one run. This costs about 0.5% of an update.
- **Her control code was also run on a PC** for 3,000,000 random updates. She never ended up inside anything or below the ground.
- **Not tested:** a real joystick or keyboard, and a real Amiga.

| Movement | Now |
|---|---|
| Full speed | 128 pixels a second, reached in 8 updates |
| Stop from full speed, reverse | 12 updates, 14 updates |
| Jump | 28 pixels for a tap, 65 held |
| Slide | 85 pixels in 30 updates. It starts no faster than she was running, and slows down |
| Arrow at full charge | About 200 pixels a second, half what it was. Shot level, it lands 149 pixels away |
| Arrow, from letting go of fire to leaving the bow | 5 updates. The stick can then turn it for 9 |
| Tap or hold | Fire let go within 5 updates is a tap |
| Turn round at a run | She faces the new way at once. The turning pictures last 10 updates |
| Sickle | 14 updates, and it can hit from the fourth. She lunges 22 pixels from standing. Reaches the beast from 76 pixels away standing, about 96 at a run |
| Parry | 9 updates, if fire was pressed within 5 updates before the blow. A new press counts again 24 updates after the last that did |

## What has been checked

| Fact | Source |
|---|---|
| Blitter speed: a plain copy takes 2 slots a word, a masked draw 4 | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node012A.html?html=true) |
| 226 slots a line, and how they are shared | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node012B.html?html=true) |
| Largest picture on NTSC: 368×241 | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node0085.html?html=true) |
| Scrolling sideways disables sprite 7 | [Hardware manual](https://discmaster.textfiles.com/file/18/Amiga%20Developer%20CD%20v2.1.iso/Reference/HTML/Hardware_Manual_guide/node0089.html?html=true) |
| The expansion shares the display's memory time | [vAmiga documentation](https://dirkwhoffmann.github.io/vAmiga/docs/References/Configuration/Memory.html) |
| The mask and flip methods give the right pixels | Tested on the beast's three poses, on a PC. Speed not tested |
| The profiler on NTSC | Run. It gives the right numbers once the emulator itself is in NTSC mode |
| The extension's NTSC setting on Linux | Run. It has no effect: the emulator needs `uae_ntsc = true` as well |
| Sprite 6 is damaged by sideways scrolling | Seen in the emulator, and described by [WinUAE's author](https://eab.abime.net/showthread.php?t=89276). Not tried on a real machine |

## Still open

- Should the game also run on PAL machines that can't be switched to NTSC?
- How often do the beast and brother change pose? *(Proposed: 10 to 15 times a second.)*
