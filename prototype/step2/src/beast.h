// How the beast gets about and fights. It has a new picture every second update, so it also decides and steps only then: its feet stay where they are put.
// A picture is on show two updates after it was asked for, so foe.x and foe.h, where it is seen and can be hit, lag behind mind.x and mind.h by the same two.
enum {
    NEAR_BY = 44, NEAR_ENOUGH = 50, WATCH = 100,                          // how near it wants to be to strike, how near a blow lands, and how far off it keeps when it is only watching
    REACH_DOWN = 38,                                                      // how far below its feet a blow lands: enough to strike down from a log. From anything higher it comes down
    LEAP_FROM = 90, LEAP_TO = 390, LEAP_CLEAR = 165, LEAP_RISE = 74, LEAP_ALONG = PX(7.5), LEAP_REST = 30,   // the leap: from how far off, how much open ground it needs, its speed upwards and along, and how many pictures before the next
    HOP_RISE = 48, FALL_ALONG = PX(2), WEIGHT = 9,                        // stepping off things
    CLAW_REST = 30, FEET = 15, OVER = 10                                  // pictures between strikes. From the edge of an obstacle: where it stops to climb, and where it stands afterwards
};
enum { B_GO, B_CLAW, B_HURT, B_CLIMB, B_COIL, B_LEAP, B_FALL, B_LAND };
static struct { LONG x; WORD h, rise, along, edge, top, base; UWORD state, at, left, step, rest, spring, struck; WORD past_x[4], past_h[4]; } mind;
static WORD climb_under(UWORD i, WORD top) { return top - beast_climb[i][1]; }

static WORD floor_under(WORD x, WORD h) {                                 // the highest thing under it that isn't above h
    WORD f = ground_at(x); for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x >= b->x0 && x <= b->x1 && b->top <= h && b->top > f) f = b->top; return f;
}
static const struct Box *in_its_way(WORD x, WORD h, WORD dir, WORD far) {  // the nearest thing ahead that is higher than its feet
    const struct Box *q = 0; WORD best = far + 1;
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > h + 4) { WORD d = dir > 0 ? b->x0 - x : x - b->x1; if (d > -8 && d < best) { best = d; q = b; } }
    return q;
}
static void mind_starts(LONG x) { memset(&mind, 0, sizeof mind); mind.x = x; mind.h = ground_at(x >> 4); mind.spring = 20; for (UWORD i = 0; i < 4; i++) { mind.past_x[i] = x >> 4; mind.past_h[i] = mind.h; } foe.x = x; foe.h = mind.h; foe.frame = BF_STAND; }
static struct { WORD x, h; UWORD him; } prey;                              // who it is after: her, or her brother
static void lad_hit(WORD from); static UWORD lad_safe(void);
static void strikes(WORD x) { if (prey.him) lad_hit(x); else blow_lands(x); }
static void go_to(UWORD state) { mind.state = state; mind.at = 0; }
static void beast_flies(void) { mind.x += mind.along; mind.h += mind.rise >> 4; mind.rise -= WEIGHT; }

static void beast_thinks(WORD me, UWORD hunting) {                        // every second update
    WORD x = mind.x >> 4, d = me - x, dir = mind.left ? -1 : 1, far = d < 0 ? -d : d, to_her = prey.h - mind.h; UWORD i;
    if (mind.rest) mind.rest--; if (mind.spring) mind.spring--;
    if (foe.hurt) { foe.hurt = 0; if (mind.state != B_CLIMB && mind.state != B_LEAP && mind.state != B_FALL) go_to(B_HURT); }   // off the ground nothing stops it
    switch (mind.state) {
    case B_GO:
        if (far > 12) mind.left = d < 0; dir = mind.left ? -1 : 1; foe.frame = BF_STAND;
        for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x > b->x0 + 2 && x < b->x1 - 2 && mind.h < b->top && mind.h + 8 > b->bottom) mind.h = b->top;   // it came into view in the middle of something
        if (far < NEAR_ENOUGH - 2 && !mind.rest && hunting && to_her > -REACH_DOWN && to_her < 50) { go_to(B_CLAW); break; }
        if (far <= (!hunting ? WATCH : to_her > -REACH_DOWN ? NEAR_BY : 6)) { mind.step = 0; break; }
        {
            const struct Box *b = in_its_way(x, mind.h, dir, LEAP_CLEAR);
            if (b) {
                WORD edge = dir > 0 ? b->x0 : b->x1, gap = (edge - x) * dir;
                if (gap <= FEET + 2) { mind.edge = edge; mind.top = b->top; mind.base = mind.h; i = b->top - mind.h; go_to(B_CLIMB); mind.at = i > 40 ? CLIMB_HIGH : i > 22 ? CLIMB_LOW : CLIMB_STEP; break; }   // high, low, or only a step
            } else if (hunting && !mind.spring && far > LEAP_FROM && far < LEAP_TO && mind.h == ground_at(x)) { go_to(B_COIL); break; }
        }
        if (++mind.step >= BEAST_STEPS) mind.step = 0;
        mind.x += dir * beast_stride[mind.step]; foe.frame = BF_WALK + mind.step; x = mind.x >> 4;
        { WORD f = floor_under(x, mind.h + 6); if (f > mind.h - 6) mind.h = f; else { WORD on = floor_under(x + dir * 34, mind.h), below = floor_under(x + dir * 8, mind.h); go_to(B_FALL); mind.top = mind.h; mind.rise = on > below ? HOP_RISE : 0; mind.along = dir * (on > below ? PX(2.7) : FALL_ALONG); foe.frame = BF_DROP; } }
        break;
    case B_CLAW:
        for (i = 0; i < 6 && mind.at >= claw_ends[i]; i++) {}
        if (i == 6) { mind.rest = CLAW_REST; mind.struck = 0; go_to(B_GO); foe.frame = BF_STAND; break; }
        foe.frame = BF_CLAW + i; mind.at++;
        if (i == 3 && !mind.struck) { mind.struck = 1; if (!cfg.demo && far < NEAR_ENOUGH && (d < 0) == mind.left && to_her > -REACH_DOWN && to_her < 56) strikes(x); }   // the picture before this one, with the claws out, is on show by now
        break;
    case B_HURT:
        for (i = 0; i < 3 && mind.at >= hurt_ends[i]; i++) {}
        if (i == 3) { go_to(B_GO); foe.frame = BF_STAND; break; }
        foe.frame = BF_HURT + i; mind.at++; mind.struck = 0;
        if (i < 2) { WORD to = x - dir * 3; if (floor_under(to, mind.h + 6) > mind.h - 6 && !in_its_way(x, mind.h, -dir, 12)) { mind.x = (LONG)to << 4; mind.h = floor_under(to, mind.h + 6); } }
        break;
    case B_CLIMB: {                                                       // beast_climb: which picture, how far the corner is above the bottom of it, and for how long it is on show. Two ways to start, then all the same
        static UWORD held; UWORD n = mind.at;
        if (n >= CLIMB_END) { mind.x = (LONG)(mind.edge + dir * OVER) << 4; mind.h = mind.top; mind.step = 1; go_to(B_GO); foe.frame = BF_STAND; held = 0; break; }
        const UBYTE *p = beast_climb[n]; mind.x = (LONG)mind.edge << 4; mind.h = climb_under(n, mind.top); if (p[0] == BF_LOW || p[0] == BF_HIGH) mind.h = (mind.h + mind.base) >> 1;
        foe.frame = p[0]; if (++held >= p[2]) { held = 0; mind.at = p[3]; } break; }
    case B_COIL:
        foe.frame = BF_LEAP; if (++mind.at > 4) { go_to(B_LEAP); mind.struck = 0; mind.top = mind.h; mind.rise = LEAP_RISE; mind.along = dir * LEAP_ALONG; foe.frame = BF_LEAP + 1; }
        break;
    case B_LEAP: case B_FALL: {
        WORD f = floor_under(x, mind.h + 12); const struct Box *b = in_its_way(x, mind.h, dir, 14); if (b) mind.along = 0;
        if (mind.rise < 0 && mind.h <= f) { WORD fell = mind.top - f; mind.h = f; mind.spring = LEAP_REST; if (mind.state == B_LEAP || fell > 14) { go_to(B_LAND); foe.frame = BF_LAND; } else { go_to(B_GO); foe.frame = BF_STAND; } break; }
        foe.frame = mind.state == B_FALL ? BF_DROP : BF_LEAP + (mind.at++ < 1 ? 1 : 2);
        if (mind.state == B_LEAP && !mind.struck && !cfg.demo && far < 26 && to_her > -40 && to_her < 50) { mind.struck = 1; strikes(x); }
        break; }
    case B_LAND: foe.frame = BF_LAND; if (++mind.at > 2) { mind.step = 0; if (mind.rest < 6) mind.rest = 6; go_to(B_GO); } break;
    }
}
static void beast_moves(UWORD t, UWORD hunting) {
    WORD me = her.x >> 4, x = mind.x >> 4, d = x - me;
    if (cfg.demo == 1 && t % DEMO < DEMO_ALONE) mind_starts((LONG)(me + 390) << 4);                      // out of sight at first, and every round of the demo is alike
    if ((d > 400 || d < -400) && mind.state == B_GO) { mind_starts((LONG)(d > 0 ? me + 230 : me > 280 ? me - 230 : 50) << 4); }   // left far behind: it comes back just out of sight
    UWORD flies = mind.state == B_LEAP || mind.state == B_FALL;
    if (flies) beast_flies();
    if (mind.state == B_GO) {                                             // the nearer of the two, but it would rather have him
        WORD a = d < 0 ? -d : d, b = x - (WORD)(bro.x >> 4); if (b < 0) b = -b; prey.him = hunting && !lad_safe() && b < a + 24;
    }
    prey.x = prey.him ? (WORD)(bro.x >> 4) : me; prey.h = prey.him ? bro.h : her.h >> 4;
    if (!(t & 1)) beast_thinks(prey.x, hunting);
    if (mind.x < PX(1) * 40L) mind.x = PX(1) * 40L;
    foe.left = mind.left; mind.past_x[t & 3] = mind.x >> 4; mind.past_h[t & 3] = mind.h;
    foe.x = (LONG)mind.past_x[(t + 2) & 3] << 4; foe.h = mind.past_h[(t + 2) & 3];
}
