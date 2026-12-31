// What stands in the way in the village, and what can be done about it. Two buildings stand across the way, with a barred door. She climbs over the roof, crawls or slides back in under the back door, whose upper half is jammed, and pushes the front door open for her brother, who is alone in the meantime.
// And the big gate at the end, which her brother has to wind up while the beast is about: the gate fight. That part needs all three of them, and is in siege.h.
enum {
    BAR_FOR = 45, BAR_NEAR = 12, HEAVE = 15, PUSHES = 10 + HALF_WIDTH,     // how long she leans on the door, how near it she has to be to start, how long each heave takes, and how far from it her feet are meanwhile
    TOO_TALL = 115                                                        // the beast climbs nothing higher than this above the street
};
static struct { WORD x, h, v; UWORD falls; } dropped;                      // his torch, if he has thrown it: see torch_flies() in siege.h
static UWORD unbars; static WORD bar_x;                                    // for how long she has been lifting the bar, and where that gate is
static struct { UWORD state, wound, falls, stalks, on_her, hushed, thrown, breaks, beyond; LONG x; WORD along; } siege;    // the gate fight: see siege.h. hushed: he has stopped winding, because the beast is near. beyond: the beast went off behind the tower, and comes back from there. The rest is his torch in the air: for how many updates, when its splinters fly after it has hit, where, and how fast
enum { S_BEFORE, S_WINDS, S_OPEN, S_SHUT };
enum {
    GATE_AT = START * 256 + GATE_AT_X, GAP = GATE_AT + GAP_X, GATE = GATE_AT + GATE_X, INSIDE = GATE + 33, BARS = GATE_AT + 224, ESCORT = GATE_AT - 2 * 256 + 200, ARENA = GATE_AT - 50,   // the section, the hole he crawls in through, the gate itself, where he waits for her inside, the middle of the gate, which is what the beast claws at to get to him, where the beast begins to go for him all the time (as he comes out of the drain), and how far back she can go meanwhile
    GATE_VIEW = GATE_AT + 14, GATE_BACK = GATE_AT - 64, GATE_LAST = GATE_VIEW + 290,                  // the view stays between these, so that the gate is always in it. It never goes past the first, and only a part of the tower shows. GATE_LAST: how far to the right the beast goes in that fight
    WIND_FOR = 1350, WIND_STEPS = 14, SLIPS = 255, HEARS = 76,            // how long the winding takes, in updates, in how many steps the gate goes up, how much of it is lost if she falls, and how near the gate the beast has to be for him to stop and keep quiet
    LOBS = 12, LOB_AT = 4,                                                // the throw of his torch: how many pictures he is out in the hole for, and in which one he lets go
    SIEGE_FIRST = 130, SIEGE_ON_HER = 240, SIEGE_LOOKS = 50, SIEGE_AWAY = 150   // for how long the beast is after her when it comes, and after any blow. How long it looks at him before it goes for him, and how long it stays away
};
enum { BARN = START * 256 + 576, DOOR = BARN + 8, HAY = BARN + 92, BACK_DOOR = BARN + 168, STABLE_HITS = 8, KNOCKS = 2, LURKS_FOR = 200, LOW_REST = 40, THROWS_IN = 44, STANDS_OFF = 130, COMES_OUT = 40, CAMPED = 130 };   // the stable, its front door, where her brother hides, and its far end. How many blows it takes to drive the beast off there, how often it claws at the door, for how many updates it waits for her on the roof, and how many pictures between shards if she stays in. How far from the back door it throws those from, how far off it waits if she is at that door, and how near the door that is
enum { ST_BEFORE, ST_SHUTS, ST_HIDES, ST_WON, ST_DONE };
static struct { UWORD state, at, knocks, knocked, lurks, camps, tops; } stable;               // see stable.h. knocked: the beast has given up on the door. camps: for how many updates it has stood outside the back door while she stays in. After CAMPED of those it goes up on the roof for good. tops: it has thrown up at her on the roof, and leaps next
static UWORD stabled(void) { return stage == VILLAGE && (stable.state == ST_SHUTS || stable.state == ST_HIDES); }   // is that fight on?
static WORD too_tall(const struct Box *b) { return stage == VILLAGE ? TOO_TALL + ground_at(b->x0) : TOO_TALL; }
static UWORD pressing(void) { return rules.fight == FIGHTING || siege.state == S_WINDS || stabled(); }   // the long fights, at the cave, at the stable and at the gate: her blows don't drive it off, and it doesn't stand still for long
static void torch_flies(void);
static UWORD burning(void) { return dropped.falls != 0; }                  // it takes the place of a shard among the small things that can be drawn
static void village_starts(void) { dropped.falls = unbars = shines = 0; memset(&siege, 0, sizeof siege); memset(&stable, 0, sizeof stable); }
static const struct Box *door_here(void) {                                 // a barred door just to the left of her, with the bar on this side
    WORD me = (WORD)(her.x >> 4); for (const struct Box *b = boxes; b != boxes_end; b++) if (b->bottom == BARRED && me >= b->x1 && me < b->x1 + BAR_NEAR) return b;
    return 0;
}
static UWORD unbarring(void) {                                             // called with her brother's moves, as it is like pulling him up. She only has to walk into it. True while she is at it
    const UWORD others = STICK_RIGHT | STICK_UP | STICK_DOWN | STICK_FIRE; if (stage != VILLAGE) return 0;
    if (!unbars) {
        if (her.air || her.mode != M_MOVE || !(her.was & STICK_LEFT) || her.was & others || her.h >> 4 != ground_at((WORD)(her.x >> 4))) return 0;
        const struct Box *b = door_here(); if (!b || stabled()) return 0; bar_x = b->x0; her.mode = M_HELP; her.left = 1; her.vx = her.hold = her.early = her.whirl = her.landed = 0;
    }
    if (her.mode != M_HELP || !(her.was & STICK_LEFT)) { unbars = 0; if (her.mode == M_HELP) her.mode = M_MOVE; return 0; }   // she let go, or something hit her
    UWORD n = unbars++ % HEAVE; her.x = (LONG)toward((WORD)(her.x >> 4), bar_x + PUSHES, 3) << 4; if (n >= 4 && n < 10) her.x -= PX(1); her.frame = F_BRACE + n / (HEAVE / 3);   // she leans on it as on anything else that stops her, and puts her weight into it three times
    if (n == 4) cue(C_EFFORT); if (n == 7) { cue(C_ARROW_WOOD); bursts(BITS_RIGHT, bar_x + 14, (her.h >> 4) + 34); }
    if (unbars < BAR_FOR) return 1;
    unbars = 0; her.mode = M_MOVE; works[bar_x >> 8 & (SLOTS - 1)] |= UNBARRED; boxes_at = -1; to_mend(bar_x >> 4, 15, 160 + MAP_PAD - (her.h >> 4), 68); cue(C_BEAST_LAND); return 0;
}
