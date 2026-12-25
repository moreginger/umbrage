// How the beast gets about and fights. It has a new picture every second update, so it also decides and steps only then: its feet stay where they are put.
// A picture is on show two updates after it was asked for, so foe.x and foe.h, where it is seen and can be hit, lag behind mind.x and mind.h by the same two.
enum {
    NEAR_BY = 44, NEAR_ENOUGH = 50, WATCH = 100,                          // how near it wants to be to strike, how near a blow lands, and how far off it keeps when it is only watching
    REACH_DOWN = 38,                                                      // how far below its feet a blow lands: enough to strike down from a log. From anything higher it comes down
    LEAP_FROM = 90, LEAP_TO = 390, LEAP_CLEAR = 165, LEAP_RISE = 74, LEAP_ALONG = PX(7.5), LEAP_REST = 30, LEAP_LOW = 16, LEAP_HIGH = 40, LEAP_TOP = 76, LEAP_UP = 60, LEAP_OVER = 8,   // the leap in the demo: from how far off, how much open ground it needs, its speed upwards and along, and how many pictures before the next
    STIR_FOR = 20, HURL_FOR = 9, AGAIN_FOR = 6, HURLED = 4,                // how many pictures it draws its arms back before a whirl, before a stick, and before each stick after the first, and how long after it lets go
    STUNG = 2, AWAY = 150,                                                // the long fight: how many blows it takes before it springs away, and how far
    COIL_FOR = 11, OPEN_FOR = 8,                                          // the leap in the game can't be parried, and is aimed at where she is as it sets off. How many pictures it crouches first, as a warning, and how long it needs to recover: the time to strike. LEAP_LOW and LEAP_HIGH: the least and the most updates in the air. LEAP_TOP: how far off the ground its sprite is still whole, so it goes no higher than that if it can help it, and by LEAP_UP at most. But always LEAP_OVER above where it comes down
    HOP_RISE = 48, FALL_ALONG = PX(2), WEIGHT = 9,                        // stepping off things
    TOUGH = 26, ANSWERS = 62, LUNGES = 6, DUCKED = 2,                     // after a blow: for how many pictures nothing else hurts it, unless its answer comes sooner. How near she has to be for that, and how far it steps in at each picture. How often she can duck its claws before it springs away and leaps
    THROW_FROM = 70, THROW_TO = 240, THROW_REST = 32, WHIRL_EVERY = 3, WHIRL_FROM = 90,    // sticks: from how far off, and how many pictures before the next. In the chase, every third time it is a whirl instead, but only while her brother's torch can stop it
    LUNGE_FOR = 13, LUNGE_WARN = 1, LUNGE_FROM = 64, LUNGE_TO = 190, LOW_TO = 145, HIGH_STEP = 16, HIGH_GAP = 32, HIGH_TOP = 58, LOW_TOP = 26, PAST = 60,   // the two lunges, which can't be parried. How many pictures of warning, and how many of those are the first pose. From how far off, how far the high one goes in each picture, how much room there is under it and how high it reaches, how high the low one reaches, and how far past her the high one carries it
    PARRY_REST = 30, MOWS = 26,                                           // after a parry: how many pictures before it attacks again in any way. How near brambles have to be for it to swipe them out of its way
    ROARS = 26, ROARS_OVER = 9, LOOMS = 3, OVER_HER = 24,                           // how many pictures it roars for as the stage starts, and when she has fallen, how many it then stands over her for before he dares to come, and how near to her
    CLAW_REST = 30, FEET = 15, OVER = 10, MOUTH = 26, GUARDS = 74,
    NOTICE = 60, ARRIVES = 30, ROARS_FIRST = 14                            // in the chase: how many updates before it shows itself it growls, for how many pictures at most it then only walks up, and how many it stops to roar for once it is in view. It attacks nobody before that
                                     // pictures between strikes. From the edge of an obstacle: where it stops to climb, and where it stands afterwards
};
enum { B_GO, B_CLAW, B_HURT, B_CLIMB, B_COIL, B_LEAP, B_FALL, B_LAND, B_LUNGE, B_THROW, B_ROAR, B_FEAR, B_FLEE };     // B_ROAR: at the sky, as the stage starts and over her when she has fallen. The last two: driven off, by her or by the torch
static struct { LONG x; WORD h, rise, along, edge, top, base; UWORD state, at, left, step, rest, spring, throws, flings, struck, scared, burned, bolts, hush; WORD past_x[4], past_h[4]; UWORD turn, back, answers, ducked, lunges, waves, run, pull, part, mows, open, how, same, dice, volley, thrown, guards, over, arrives; WORD aim_x, aim_h; } mind;   // turn: what it does next: sticks, a whirl, a leap or lunge. how: this lunge is high or low, or 0 for a leap. same: how many times in a row. volley: how many sticks are still to come. guards: she is deep in the cave, and it waits outside. over: she has fallen, and it has roared over her (1), and stood there for long enough (2). back: it is springing away, which hurts nobody. open: she has parried it, so it won't answer her next blow. pull: its weight in this leap, in 1/256 of a pixel. rise is in those too, then, and part is what is left over of its height
enum { HIGH = 1, LOWLY };
static const UBYTE low_step[] = { 18, 18, 17, 16, 15, 14, 12, 10, 7, 4 };   // how far the low lunge slides in each picture
static UWORD beast_solid(void) { return rules.on && foe.here && rules.state == R_PLAY && mind.state != B_FLEE && mind.state != B_LUNGE; }
static WORD climb_under(UWORD i, WORD top) { return top - beast_climb[i][1]; }

static WORD floor_under(WORD x, WORD h) {                                 // the highest thing under it that isn't above h
    WORD f = ground_at(x); for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x >= b->x0 && x <= b->x1 && b->top <= h && b->top > f) f = b->top; return f;
}
static const struct Box *in_its_way(WORD x, WORD h, WORD dir, WORD far) {  // the nearest thing ahead that is higher than its feet
    const struct Box *q = 0; WORD best = far + 1;
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > h + 4) { WORD d = dir > 0 ? b->x0 - x : x - b->x1; if (d > -8 && d < best) { best = d; q = b; } }
    return q;
}
static void mind_starts(LONG x) { memset(&mind, 0, sizeof mind); mind.x = x; mind.h = ground_at(x >> 4); mind.spring = 20; mind.throws = 3; for (UWORD i = 0; i < 4; i++) { mind.past_x[i] = x >> 4; mind.past_h[i] = mind.h; } foe.x = x; foe.h = mind.h; foe.frame = BF_STAND; }
static void beast_goes(void) { rules.gone = rules.fight == FIGHTING ? FIGHT_AWAY : rules.fight == WON && !rules.rested ? FIGHT_REST : away_of[rules.third]; if (rules.fight == WON) rules.rested = 1; foe.x = her.x - PX(1) * 900L; foe.h = 0; }   // out of the picture for a while
#ifdef BOT
volatile WORD came[32][8]; static UWORD came_n;   // each time it comes: when it was announced, how far behind her and him it came in, then when it first went for either of them, whom, and when he was first reached               // for each leap that hits: how far it was going, how far up, how long it had been in the air, how she was moving and what she was doing
#endif
static void beast_returns(UWORD ahead, UWORD growled) {                                  // just out of sight, behind them or ahead
    WORD x = ahead ? view_x + 316 + 45 : view_x - 45; if (rules.fight != FIGHTING && !ahead && x > (WORD)(bro.x >> 4) - 150) x = (WORD)(bro.x >> 4) - 150; if (x < 60) x = 60; mind_starts((LONG)x << 4); mind.left = foe.left = ahead; if (rules.fight != FIGHTING) rules.nerve = nerve_of[rules.third]; if (!growled) cue(C_GROWL); mind.arrives = rules.fight != FIGHTING && rules.state == R_PLAY ? ARRIVES : 0;
#ifdef BOT
    if (rules.fight != FIGHTING && came_n < 32) { volatile WORD *q = came[came_n++]; q[0] = rules.updates - (growled ? NOTICE : 0); q[1] = (her.x >> 4) - x; q[2] = (WORD)(bro.x >> 4) - x; q[3] = q[6] = q[7] = 0; }
#endif
}
enum { R_GO, R_PULL, R_FALL, R_DOWN };
static struct { LONG x; WORD h, along, rise, edge, top, dir, from; UWORD state, at, n, low, left, step, going, waits, blocked, safe, asked, shaken, swats, struck, slow; WORD past_x[4], past_h[4]; UWORD past_n[4]; } lad;
static struct { WORD x, h; UWORD him; } prey;                              // who it is after: her, or her brother
static void lad_hit(WORD from); static UWORD lad_safe(void); static UWORD lad_blocked(void);
static UWORD beaten_off(void) { return rules.gone || mind.scared || mind.state >= B_FEAR; }
static void strikes(WORD x) { if (prey.him) lad_hit(x); else blow_lands(x); }
#ifdef BOT
volatile WORD wave_log[12][8]; static UWORD wave_n;                    // for each wave: when it began, where she was, how high, what she was doing and the torch. Then how it ended (1 her, 2 him), where and how high she was
#endif
static void go_to(UWORD state) {
#ifdef BOT
    if (came_n && (state == B_CLAW || state == B_COIL || state == B_THROW) && !mind.mows) { volatile WORD *q = came[(came_n - 1) & 31]; if (!q[3]) { q[3] = rules.updates; q[4] = prey.him; q[5] = state; } if (prey.him && !q[6]) q[6] = rules.updates; }
#endif
    mind.state = state; mind.at = 0; }
static void shrieks(void) { mind.hush = 90; cue(C_SHRIEK); }                // when it shows itself: as the stage starts, over her when she has fallen, and as the long fight starts
static void roars(void) { if (!mind.hush) { mind.hush = 90; cue(C_ROAR); } }   // as it attacks, but not every time: 6 seconds apart at least
#ifdef BOT
volatile WORD leap_log[24][8]; static WORD leap_from[4]; volatile UWORD tries[3], hurts[3]; volatile WORD leapt[128][10];
#endif
static UWORD root(UWORD v) { UWORD r = 0; for (UWORD b = 128; b; b >>= 1) if ((ULONG)(r + b) * (r + b) <= v) r += b; return r; }
static void leaps(WORD d, WORD up) {                                      // in an arc that comes down where she is now
    WORD n = (d < 0 ? -d : d) / 7; if (up > 0 && n < LEAP_LOW + (up >> 3)) n = LEAP_LOW + (up >> 3); if (n < LEAP_LOW) n = LEAP_LOW; if (n > LEAP_HIGH) n = LEAP_HIGH;
#ifdef BOT
    leap_from[0] = d; leap_from[1] = up; leap_from[2] = her.mode; leap_from[3] = her.vx;
#endif
    WORD top = LEAP_TOP - mind.h; if (top > LEAP_UP) top = LEAP_UP; if (top < LEAP_OVER) top = LEAP_OVER; if (top < up + LEAP_OVER) top = up + LEAP_OVER;
    UWORD pull = WEIGHT * 16; if (2 * (LONG)top < 256) { UWORD s = root(top << 8) + root((top - up) << 8), least = ((ULONG)s * s * 2) / (UWORD)(n * n); if (least < pull) pull = least; }   // lighter, so that it is in the air for as long, but not as high
    mind.pull = pull; mind.part = 0; mind.along = d * 16 / n; mind.rise = up * 256 / n + (WORD)((ULONG)pull * n >> 1); mind.left = d < 0;
}
static void beast_flies(void) { if (!(rules.on && mind.state == B_LEAP && in_its_way(mind.x >> 4, mind.h, mind.along < 0 ? -1 : 1, 14))) mind.x += mind.along; if (mind.state == B_LEAP && mind.pull) { WORD y = mind.part + mind.rise; mind.h += y >> 8; mind.part = y & 255; mind.rise -= mind.pull; return; } mind.h += mind.rise >> 4; mind.rise -= WEIGHT; }

static UWORD lunges(WORD x, WORD dir, WORD far, WORD to_her) {              // if there is a clear way along the ground to them, a high lunge or a low one. If not, a leap
    if (!rules.on || rules.state != R_PLAY || far < LUNGE_FROM || far > LUNGE_TO || to_her > 18 || to_her < -18 || mind.h != ground_at(x) || prey.h > ground_at(prey.x) + 4 || in_its_way(x, mind.h, dir, far + 16)) return 0;
    mind.dice = mind.dice * 25173 + 13849 + rules.updates; UWORD how = mind.dice >> 9 & 1 ? HIGH : LOWLY; if (how == mind.thrown >> 8 && mind.same > 1) how = 3 - how; if (far > LOW_TO) how = HIGH;   // the same one three times at most
    mind.same = how == mind.thrown >> 8 ? mind.same + 1 : 1; mind.thrown = (mind.thrown & 255) | how << 8; return how;
}
static UWORD between(WORD x) {                                             // is her brother between it and her? Sticks are meant for her
    WORD a = (WORD)(lad.x >> 4) - x, b = (WORD)(her.x >> 4) - x; return (a < 0) == (b < 0) && (a < 0 ? -a : a) < (b < 0 ? -b : b);
}
static UWORD walled(WORD x, WORD dir, WORD far) {                          // is there something in between that would stop a stick?
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > mind.h + 30 && b->bottom < mind.h + 38) { WORD d = dir > 0 ? b->x0 - x : x - b->x1; if (d > -20 && d < far) return 1; }
    return 0;
}
static UWORD had_enough(void) { return rules.on && rules.state == R_PLAY && rules.life && ((rules.fight == FIGHTING && rules.stung >= STUNG) || mind.ducked >= DUCKED); }
static void springs_away(WORD x, WORD me, WORD dir) {                     // two blows are enough: over her if there is no room behind it. Then it throws sticks or a whirl, or goes for her. Nothing hurts it until it lands
    WORD to = x - dir * AWAY; mind.turn = mind.ducked >= DUCKED ? 2 : mind.turn > 1 ? 0 : mind.turn + 1;
    if (rules.fight == FIGHTING) { WORD from = view_x + 30, end = view_x + 290; if (mind.turn == 1 && me > from + 60) to = from; else if (to < from || to > end) { to = me + dir * AWAY; if (to < from || to > end) to = me > from + 130 ? from : end; } }
    rules.stung = 0; mind.ducked = 0; mind.throws = 0; go_to(B_LEAP); cue(C_BEAST_JUMP); mind.struck = mind.back = 1; mind.top = mind.h; leaps(to - x, floor_under(to, mind.h + 70) - mind.h); foe.frame = BF_LEAP + 1;
    foe.tough = 20;
}
static void beast_thinks(WORD me, UWORD hunting) {                        // every second update
    WORD x = mind.x >> 4, d = me - x, dir = mind.left ? -1 : 1, far = d < 0 ? -d : d, to_her = prey.h - mind.h; UWORD i;
    if (mind.hush) mind.hush--; if (mind.rest) mind.rest--; if (mind.spring) mind.spring--; if (mind.throws) mind.throws--;
    if (foe.tough) foe.tough--;
    if (foe.hurt) {                                                       // a blow makes it reel, and then it answers. A parry leaves it open instead, for one more. Off the ground nothing stops it
        UWORD parried = foe.hurt == 2; foe.hurt = 0; mind.answers = !parried && !mind.open; mind.open = parried; foe.tough = parried ? 0 : TOUGH; if (parried) { mind.rest = PARRY_REST; if (mind.spring < PARRY_REST) mind.spring = PARRY_REST; if (mind.throws < PARRY_REST) mind.throws = PARRY_REST; }
        if (mind.state != B_CLIMB && mind.state != B_LEAP && mind.state != B_LUNGE && mind.state != B_FALL && mind.state < B_FEAR) { go_to(B_HURT); mind.lunges = 0; if (!parried) cue(C_PAIN); }
    }
    switch (mind.state) {
    case B_ROAR: {                                                        // mind.edge: for how long
        if (mind.scared || (prey.him && !mind.arrives) || rules.nerve <= 0) { mind.arrives = 0; go_to(B_GO); break; }
        if (mind.at == 2) { if (mind.arrives) roars(); else shrieks(); }
        foe.frame = BF_ROAR + (mind.at < 2 ? 0 : mind.at < 3 ? 1 : 2 + (mind.at >> 1 & 1)); if (++mind.at > mind.edge) { mind.arrives = 0; go_to(B_GO); foe.frame = BF_STAND; if (waits_for_him() && !mind.guards) foe.frame = BF_LOOM; }
        break; }
    case B_GO:
        if (mind.scared && lad.state == R_GO && lad.shaken > SHAKEN - 6) break;   // the torch is on its way round
        if (rules.on && (mind.scared || rules.nerve <= 0)) { if (!mind.scared && rules.state == R_PLAY) rules.drove++; mind.burned = mind.scared; cue(C_YELP); go_to(mind.scared ? B_FEAR : B_FLEE); foe.frame = mind.scared ? BF_FEAR : BF_STAND; mind.scared = 0; break; }
        if (far > 12) mind.left = d < 0;
        if (mind.arrives && (!--mind.arrives || (x > view_x + 20 && x < view_x + 296))) { UWORD seen = x > view_x - 10 && x < view_x + 326; mind.arrives = 0; if (seen) { mind.arrives = 1; mind.edge = ROARS_FIRST; mind.step = 0; mind.hush = 0; go_to(B_ROAR); foe.frame = BF_ROAR; break; } }   // it is in view: a roar first
        if (rules.on && to_her <= -REACH_DOWN) for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top == mind.h && x >= b->x0 && x <= b->x1 && prey.x > b->x0 - 16 && prey.x < b->x1 + 16) { mind.left = prey.x - b->x0 < b->x1 - prey.x; far = 99; break; }   // they are right under it: down by the end nearer to them
        dir = mind.left ? -1 : 1; foe.frame = BF_STAND;
        for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x > b->x0 + 2 && x < b->x1 - 2 && mind.h < b->top && mind.h + 8 > b->bottom) mind.h = b->top;   // it came into view in the middle of something
        if (hunting && had_enough()) { springs_away(x, me, dir); break; }
        if (far < NEAR_ENOUGH - 2 && !mind.rest && hunting && to_her > -REACH_DOWN && to_her < 50) { roars(); go_to(B_CLAW); break; }
        if (mind.waves) {                                                  // the whirl: along the ground, with nothing in the way
            mind.waves = 0; if (rules.fight == FIGHTING && hunting && !prey.him && !gale.life && far > WHIRL_FROM && x > view_x + 10 && x < view_x + 306 && mind.h == ground_at(x) && !in_its_way(x, mind.h, dir, far)) { mind.flings = 2; WAVE_NOTE(0); mind.throws = THROW_REST; mind.spring = STIR_FOR + 32; roars(); go_to(B_THROW); break; } mind.spring = 0;
        }
        if (rules.fight == FIGHTING && hunting && !prey.him && !mind.spring && !her.safe && (d > 60 || d < -60 || to_her >= 50) && far < 250) { roars(); go_to(B_COIL); mind.how = lunges(x, dir, far, to_her); break; }
        if (rules.on && rules.state == R_PLAY && hunting && !prey.him && !mind.throws && !gale.life && !sticks[0].life && !sticks[1].life && far > THROW_FROM && far < THROW_TO && !her.safe && to_her > -60 && to_her < 60 && x > view_x + 10 && x < view_x + 306 && !between(x) && !walled(x, dir, far)) {
            UWORD stir = rules.fight != FIGHTING && rules.torch && far > WHIRL_FROM && mind.h == ground_at(x) && !in_its_way(x, mind.h, dir, 90); if (stir && ++rules.throws < WHIRL_EVERY) stir = 0; if (stir) rules.throws = 0;
            mind.throws = THROW_REST; mind.flings = stir ? 2 : 1; mind.volley = rules.fight == FIGHTING ? (rules.nerve <= FIGHT_HITS / 2 ? 3 : 2) : rules.third ? 2 : 1; if (mind.spring < 22) mind.spring = 22; go_to(B_THROW); break; }
        if (mind.over && !prey.him && waits_for_him()) { ++mind.step; if (!mind.guards) foe.frame = BF_LOOM + (mind.step >> 3 & 1); else mind.left = x > CAVE_LEFT; if (mind.step > LOOMS) mind.over = 2; break; }
        { WORD o = (prey.him ? (WORD)(her.x >> 4) : (WORD)(lad.x >> 4)) - x, up = (prey.him ? her.h >> 4 : lad.h) - mind.h;   // the other one is in its way: it can't go through, so it strikes at them instead. But it steps over her when she is down
          if (rules.on && rules.fight != FIGHTING && rules.state == R_PLAY && !(prey.him && !rules.life) && o * dir > 0 && o * dir < NEAR_BY - 6 && far > o * dir && up > -REACH_DOWN && up < BODY_TALL) { mind.step = 0; if (hunting && !mind.rest && !(prey.him ? !rules.life || her.safe : lad_safe())) { prey.him ^= 1; go_to(B_CLAW); } break; } }
        if (!waits_for_him()) mind.over = 0;
        else if (!prey.him && to_her > -70 && to_her < 20) {              // she has fallen: right up to her, or over her on top of a log, for a roar, and then it stands over her until her brother comes
            if (far <= OVER_HER + 4 || (stage == FOREST && x > CAVE_LEFT - 24 && x < CAVE_LEFT + CAVE_LONG + 24 && far < WATCH)) { if (mind.guards) mind.left = x > CAVE_LEFT; mind.over = 1; mind.step = 0; mind.edge = ROARS_OVER; go_to(B_ROAR); foe.frame = BF_ROAR; break; }
            hunting = 2;
        }
        if (mind.guards && far <= 12) { mind.left = x > CAVE_LEFT; mind.step = 0; break; }
        if (far <= (hunting == 2 ? OVER_HER + 4 : mind.guards ? 12 : !hunting ? WATCH : to_her > -REACH_DOWN ? NEAR_BY : 6)) { mind.step = 0; break; }
        {
            const struct Box *b = in_its_way(x, mind.h, dir, LEAP_CLEAR);
            if (b) {
                WORD edge = dir > 0 ? b->x0 : b->x1, gap = (edge - x) * dir;
                if (gap <= FEET + 2) { mind.edge = edge; mind.top = b->top; mind.base = mind.h; i = b->top - mind.h; go_to(B_CLIMB); mind.at = i > 40 ? CLIMB_HIGH : i > 22 ? CLIMB_LOW : CLIMB_STEP; break; }   // high, low, or only a step
            } else if (hunting == 1 && !mind.spring && far > LEAP_FROM && far < LEAP_TO && mind.h == ground_at(x)) { roars(); go_to(B_COIL); mind.how = lunges(x, dir, far, to_her); break; }
        }
        { const struct Box *b = in_thorns(x, mind.h, MOWS); if (b && (dir > 0 ? b->x1 > x : b->x0 < x)) { mind.mows = 1; go_to(B_CLAW); break; } }
        if (++mind.step >= BEAST_STEPS) mind.step = 0;
        mind.x += dir * beast_stride[mind.step]; foe.frame = BF_WALK + mind.step; x = mind.x >> 4;
        { WORD f = floor_under(x, mind.h + 6); if (f > mind.h - 6) mind.h = f; else { WORD on = floor_under(x + dir * 34, mind.h), below = floor_under(x + dir * 8, mind.h); go_to(B_FALL); mind.top = mind.h; mind.rise = on > below ? HOP_RISE : 0; mind.along = dir * (on > below ? PX(2.7) : FALL_ALONG); foe.frame = BF_DROP; } }
        break;
    case B_CLAW:
        for (i = 0; i < 6 && mind.at >= claw_ends[i]; i++) {}
        if (i == 6 || (i > 3 && waits_for_him())) { mind.open = 0; mind.rest = mind.mows ? 4 : CLAW_REST; mind.mows = 0; mind.struck = 0; go_to(B_GO); foe.frame = BF_STAND; break; }
        foe.frame = BF_CLAW + i; mind.at++;
        if (mind.lunges && i < 3 && far > NEAR_BY - 8) { WORD to = x + dir * LUNGES, f = floor_under(to, mind.h + 6); if (f > mind.h - 6 && !in_its_way(x, mind.h, dir, 14)) { mind.x = (LONG)to << 4; mind.h = f; } }
        if (i == 3) mind.lunges = 0, foe.tough = 0;                       // from here on it is open
        if (i == 3) { const struct Box *b = in_thorns(x + dir * 20, mind.h, 24); if (b) { cue(C_BRAMBLES); cut_bramble(b); } }
        if (i == 3 && !mind.struck) { mind.struck = 1; cue(C_BEAST_SWING); if (!cfg.demo && !mind.guards && far < NEAR_ENOUGH && (d < 0) == mind.left && to_her > -REACH_DOWN && to_her < 56) { if (rules.on && !prey.him && !her.air && (her.mode == M_CROUCH || her.mode == M_SLIDE)) { mind.ducked++; break; } mind.ducked = 0; strikes(x); if (mind.scared) { mind.struck = 0; go_to(B_GO); } } }   // the picture before this one, with the claws out, is on show by now
        break;
    case B_HURT:
        for (i = 0; i < 3 && mind.at >= hurt_ends[i]; i++) {}
        if (i == 3) {
            foe.frame = BF_STAND; go_to(B_GO); if (rules.nerve > 0 && !mind.scared && hunting && had_enough()) { mind.answers = 0; springs_away(x, me, dir); break; } if (!mind.answers) break; mind.answers = 0;
            if (rules.on && hunting && rules.nerve > 0 && !mind.scared && far < ANSWERS && to_her > -REACH_DOWN && to_her < 50) { mind.left = d < 0; mind.lunges = 1; mind.rest = 0; roars(); go_to(B_CLAW); } else if (foe.tough > 3) foe.tough = 3;
            break;
        }
        foe.frame = BF_HURT + i; mind.at++; mind.struck = mind.flings = mind.mows = mind.how = 0;
        if (i < 2) { WORD to = x - dir * 3; if (!(rules.fight == FIGHTING && (to < FIGHT_FROM || to > FIGHT_TO)) && floor_under(to, mind.h + 6) > mind.h - 6 && !in_its_way(x, mind.h, -dir, 12)) { mind.x = (LONG)to << 4; mind.h = floor_under(to, mind.h + 6); } }
        break;
    case B_CLIMB: {                                                       // beast_climb: which picture, how far the corner is above the bottom of it, and for how long it is on show. Two ways to start, then all the same
        static UWORD held; UWORD n = mind.at;
        if (n >= CLIMB_END) { mind.x = (LONG)(mind.edge + dir * OVER) << 4; mind.h = mind.top; mind.step = 1; go_to(B_GO); foe.frame = BF_STAND; held = 0; break; }
        const UBYTE *p = beast_climb[n]; mind.x = (LONG)mind.edge << 4; mind.h = climb_under(n, mind.top); if (p[0] == BF_LOW || p[0] == BF_HIGH) mind.h = (mind.h + mind.base) >> 1;
        foe.frame = p[0]; if (++held >= p[2]) { held = 0; mind.at = p[3]; } break; }
    case B_COIL:
        if (!mind.at) { mind.aim_x = prey.x; mind.aim_h = prey.h; }
        i = mind.how ? LUNGE_FOR : COIL_FOR; foe.frame = !mind.how ? BF_LEAP : (mind.how == HIGH ? BF_FLY : BF_SKID) + (mind.at >= LUNGE_WARN); if (rules.on) { if (far > 12) mind.left = d < 0; if (mind.at == 1 || mind.at == i - 3) { foe_flash = FIGURE_FLASH + 1; foe_warns = 1; } }
        if (mind.how) { if (++mind.at > i) {
#ifdef BOT
            tries[mind.how]++;
#endif
            go_to(B_LUNGE); rules.leaps++; cue(C_BEAST_JUMP); mind.struck = 0; mind.run = mind.how == HIGH ? (far + PAST) / HIGH_STEP : (UWORD)sizeof low_step; } break; }
        if (++mind.at > (rules.on ? COIL_FOR : 4)) { go_to(B_LEAP); rules.leaps++; cue(C_BEAST_JUMP); mind.struck = 0; mind.top = mind.h; mind.rise = LEAP_RISE; mind.along = dir * LEAP_ALONG; if (rules.on) {
#ifdef BOT
            tries[0]++; { volatile WORD *q = leapt[tries[0] & 127]; q[0] = mind.aim_h; q[1] = mind.aim_x - x; q[2] = mind.h; q[3] = prey.h; q[4] = d; q[5] = 0; q[6] = her.mode; }
#endif
            if (rules.state == R_LAST) leaps(d, to_her); else leaps(mind.aim_x - x, mind.aim_h - mind.h); } foe.frame = BF_LEAP + 1; }
        break;
    case B_LEAP: case B_FALL: {
        WORD f = floor_under(x, mind.h + 12); const struct Box *b = in_its_way(x, mind.h, dir, 14); if (b && !(rules.on && mind.state == B_LEAP)) mind.along = 0;
        if (mind.rise < 0 && mind.h <= f) { WORD fell = mind.top - f; mind.h = f; mind.spring = !mind.back ? LEAP_REST : mind.turn == 2 ? 0 : 16; if (mind.back && mind.turn == 1 && rules.fight == FIGHTING) mind.waves = 1; if (mind.state == B_LEAP || fell > 14) { go_to(B_LAND); cue(C_BEAST_LAND); foe.frame = BF_LAND; } else { go_to(B_GO); foe.frame = BF_STAND; } break; }
        foe.frame = mind.state == B_FALL ? BF_DROP : BF_LEAP + (mind.at++ < 1 ? 1 : 2);
        if (mind.state == B_LEAP && !mind.struck && !mind.guards && !cfg.demo && far < 26 && to_her > (rules.state == R_LAST ? -70 : -40) && to_her < (rules.state == R_LAST ? 50 : 26)) { mind.struck = 1;
#ifdef BOT
            { volatile WORD *q = leap_log[rules.landed < 24 ? rules.landed : 23]; q[0] = leap_from[0]; q[1] = leap_from[1]; q[2] = leap_from[2]; q[3] = leap_from[3]; q[4] = mind.at * 2; q[5] = her.mode; q[6] = her.vx; q[7] = (WORD)(her.x >> 4) - CAVE * 256; }
#endif
            
#ifdef BOT
            hurts[0]++; { volatile WORD *q = leapt[tries[0] & 127]; q[5] = mind.at * 2; q[7] = her.h >> 4; q[8] = mind.h; q[9] = her.mode; }
#endif
            rules.landed++; if (prey.him) lad_hit(x); else hit(x); if (rules.on) mind.along = mind.scared ? -mind.along >> 2 : 0; }
        if (beast_solid()) { WORD a = (WORD)(her.x >> 4) - x, b = (WORD)(lad.x >> 4) - x; if ((a * dir > 0 && a * dir < BODY && (her.h >> 4) < mind.h + BODY_TALL && (her.h >> 4) + TALL > mind.h) || (b * dir > 0 && b * dir < BODY && lad.h < mind.h + BODY_TALL && lad.h + TALL > mind.h)) mind.along = 0; }   // it comes down in front of them
        break; }
    case B_LUNGE: {                                                       // flat out, high or low. What counts is where it is seen, which is a picture behind
        WORD step = mind.how == HIGH ? HIGH_STEP : low_step[mind.at < sizeof low_step ? mind.at : sizeof low_step - 1], to = x + dir * step, f = floor_under(to, mind.h + 12);
        foe.frame = (mind.how == HIGH ? BF_FLY : BF_SKID) + 2 + (mind.at > (mind.how == HIGH ? 0 : 3));
        if (!mind.struck) {
            WORD at = foe.x >> 4, h = foe.h, a = ((WORD)(her.x >> 4) - at) * dir, b = ((WORD)(lad.x >> 4) - at) * dir, up = (her.h >> 4) - h, tall = her.mode == M_SLIDE ? FLAT : her.mode == M_CROUCH ? LOW : TALL;
            if (a > -20 && a < 38 && !her.safe && her.mode != M_DOWN && rules.life && (mind.how == HIGH ? up < HIGH_TOP && up + tall > HIGH_GAP : up < LOW_TOP && up + tall > 0)) { mind.struck = 1; rules.landed++; hit(at);
#ifdef BOT
                hurts[mind.how]++;
#endif
            }
            else if (prey.him && b > -20 && b < 38 && lad.h - h < (mind.how == HIGH ? HIGH_TOP : LOW_TOP) && lad.h + TALL > h && !lad_safe()) { mind.struck = 1; lad_hit(at); }
            if (mind.struck && mind.run > mind.at + 2) mind.run = mind.at + 2;
        }
        if (mind.at++ >= mind.run || mind.scared || in_its_way(x, mind.h, dir, step + 12) || f < mind.h - 14 || (rules.fight == FIGHTING && (dir < 0 ? to < FIGHT_FROM : to > FIGHT_TO))) { f = floor_under(x, mind.h + 12); if (f > mind.h - 14) mind.h = f; go_to(B_LAND); cue(C_BEAST_LAND); foe.frame = mind.how == LOWLY ? BF_SKID + 4 : BF_LAND; mind.spring = LEAP_REST; break; }
        mind.x = (LONG)to << 4; mind.h = f;
        break; }
    case B_THROW: {                                                       // one stick after another, or a whirl
        UWORD whirls = mind.flings == 2, ready = whirls ? STIR_FOR : mind.lunges ? AGAIN_FOR : HURL_FOR; if (far > 12 && mind.at < ready) mind.left = d < 0; dir = mind.left ? -1 : 1;
        foe.frame = (whirls ? BF_STIR : BF_HURL) + (mind.at >= ready); if (whirls && (mind.at == 1 || mind.at == ready - 3)) { foe_flash = FIGURE_FLASH + 1; foe_warns = 1; }
        if (mind.at == ready + 1) { cue(C_THROW); if (whirls) whirl_starts(x + dir * 26, mind.left); else stick_starts(x + dir * 26, mind.h + 44, mind.left); }
        if (++mind.at > ready + HURLED) { mind.lunges = 1; mind.at = 0; if (whirls || !--mind.volley || !hunting || far < THROW_FROM - 20) { mind.lunges = mind.flings = 0; mind.rest = 4; go_to(B_GO); } }
        break; }
    case B_FEAR:                                                          // the torch: it covers its face and gives ground
        for (i = 0; i < 4 && mind.at >= fear_ends[i]; i++) {}
        if (i == 4) { go_to(B_FLEE); foe.frame = BF_STAND; break; }
        foe.frame = BF_FEAR + i; mind.at++; if (i < 2) { WORD to = x - dir * 3; if (!(rules.fight == FIGHTING && (to < FIGHT_FROM || to > FIGHT_TO)) && floor_under(to, mind.h + 6) > mind.h - 6 && !in_its_way(x, mind.h, -dir, 12)) { mind.x = (LONG)to << 4; mind.h = floor_under(to, mind.h + 6); } }
        break;
    case B_FLEE: {                                                        // away from her, or from his torch, at twice its usual pace, past anything in its way, until it is out of sight
        if (!mind.at++) mind.bolts = x > (mind.burned ? (WORD)(bro.x >> 4) : (WORD)(her.x >> 4)); mind.left = !mind.bolts; dir = mind.left ? -1 : 1;
        for (i = 0; i < 2; i++) { if (++mind.step >= BEAST_STEPS) mind.step = 0; mind.x += dir * beast_stride[mind.step]; }
        foe.frame = BF_WALK + mind.step; { WORD g = ground_at(mind.x >> 4); mind.h = mind.h > g + 10 ? mind.h - 10 : g; }
        break; }
    case B_LAND: foe.frame = mind.how == LOWLY ? BF_SKID + 4 : BF_LAND; if (++mind.at > (rules.on && !mind.back ? OPEN_FOR : 2)) { mind.how = 0; if (mind.back) mind.struck = 0; mind.step = mind.back = 0; if (mind.rest < 6) mind.rest = 6; go_to(B_GO); } break;
    }
}
static void beast_moves(UWORD t, UWORD hunting) {
    WORD me = her.x >> 4, x = mind.x >> 4, d = x - me;
    if (rules.on) {
        if (rules.gone) { if (rules.state == R_PLAY && rules.life && !--rules.gone) beast_returns(0, rules.fight != FIGHTING); else { if (rules.gone == NOTICE && rules.fight != FIGHTING && rules.life && rules.state == R_PLAY) cue(C_GROWL);  foe.x = her.x - PX(1) * 900L; return; } }   // it doesn't come back while she is down
        else if (mind.state == B_FLEE && rules.step != L_COMES && (x < view_x - 40 || x > view_x + 316 + 40)) { beast_goes(); return; }
        else if (mind.state == B_GO && rules.fight != FIGHTING && (d > 330 || d < -330)) { WORD n = rules.nerve; beast_returns(d > 0, 0); rules.nerve = n; }   // left far behind: it catches up out of sight
        x = mind.x >> 4; d = x - me;
    } else
    if (cfg.demo == 1 && t % DEMO < DEMO_ALONE) mind_starts((LONG)(me + 390) << 4);                      // out of sight at first, and every round of the demo is alike
    if ((d > 400 || d < -400) && mind.state == B_GO) { mind_starts((LONG)(d > 0 ? me + 230 : me > 280 ? me - 230 : 50) << 4); }   // left far behind: it comes back just out of sight
    if (mind.arrives) { hunting = 0; if (mind.state != B_GO && mind.state != B_ROAR && mind.state != B_CLIMB && mind.state != B_FALL && mind.state != B_LAND) mind.arrives = 0; }
    UWORD flies = mind.state == B_LEAP || mind.state == B_FALL;
    if (flies) beast_flies();
    if (mind.state == B_GO) {                                             // the nearer of the two. In the demo it would rather have him
        WORD a = d < 0 ? -d : d, b = x - (WORD)(bro.x >> 4); if (b < 0) b = -b; prey.him = hunting && !lad_safe() && (b < (rules.on ? a - 8 : a + 24) || (rules.on && !rules.life));
    }
    if (rules.on && !prey.him && mind.state == B_GO && !her.air && (her.h >> 4) - mind.h > 56 && bro.h - mind.h < 50 && hunting && !lad_safe()) prey.him = 1;   // she is up out of its reach, so it goes for him
    if (rules.fight == FIGHTING) prey.him = 0;                            // he is safe in the cave
    if (rules.life == 0 && waits_for_him()) prey.him = hunting = lad_blocked() != 0;   // it stands over her until he comes
    if (rules.state == R_LAST) prey.him = rules.falls != 0;               // the last blow: see journey.h
    prey.x = prey.him ? (WORD)(bro.x >> 4) : me; prey.h = prey.him ? bro.h : her.h >> 4;
    if (rules.fight == FIGHTING && !prey.him && prey.h < 30 && prey.x > CAVE_LEFT + MOUTH && prey.x < CAVE_LEFT + CAVE_LONG - MOUTH) { hunting = 0; mind.guards = 1; prey.x = x < CAVE_LEFT + CAVE_LONG / 2 ? CAVE_LEFT - GUARDS : CAVE_LEFT + CAVE_LONG + GUARDS; } else mind.guards = 0;   // she is deep in the cave: it waits outside the end that is nearer to it
    if (!(t & 1)) beast_thinks(prey.x, hunting);
    if (mind.state != B_GO && mind.state != B_CLAW) { const struct Box *b = in_thorns(mind.x >> 4, mind.h, 4); if (b) { cue(C_BRAMBLES); cut_bramble(b); } }   // it comes down in them, or runs off through them
    if (mind.x < PX(1) * 40L) mind.x = PX(1) * 40L;
    foe.left = mind.left; mind.past_x[t & 3] = mind.x >> 4; mind.past_h[t & 3] = mind.h;
    foe.x = (LONG)mind.past_x[(t + 2) & 3] << 4; foe.h = mind.past_h[(t + 2) & 3];
}
