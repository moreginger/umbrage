// How the beast gets about and fights. It has a new picture every second update, so it also decides and steps only then: its feet stay where they are put.
// A picture is on show two updates after it was asked for, so foe.x and foe.h, where it is seen and can be hit, lag behind mind.x and mind.h by the same two.
enum {
    NEAR_BY = 44, NEAR_ENOUGH = 50, WATCH = 100,                          // how near it wants to be to strike, how near a blow lands, and how far off it keeps when it is only watching
    REACH_DOWN = 38,                                                      // how far below its feet a blow lands: enough to strike down from a log. From anything higher it comes down
    LEAP_FROM = 90, LEAP_TO = 390, LEAP_CLEAR = 165, LEAP_RISE = 74, LEAP_ALONG = PX(7.5), LEAP_REST = 30, LEAP_LOW = 16, LEAP_HIGH = 40, LEAP_TOP = 68, LEAP_UP = 60, LEAP_OVER = 8,   // the leap in the demo: from how far off, how much open ground it needs, its speed upwards and along, and how many pictures before the next
    STIR_FOR = 20, HURL_FOR = 9, AGAIN_FOR = 6, HURLED = 4,                // how many pictures it draws its arms back before a whirl, before a stick, and before each stick after the first, and how long after it lets go
    STUNG = 2, AWAY = 150,                                                // the long fight: how many blows it takes before it springs away, and how far
    COIL_FOR = 11, OPEN_FOR = 8,                                          // the leap in the game is aimed just short of where she is as it sets off, and what hurts is the swipe at the end of it, which can be parried like any other. How many pictures it crouches first, as a warning, and how long it needs to recover: the time to strike. LEAP_LOW and LEAP_HIGH: the least and the most updates in the air. LEAP_TOP: how far off the ground its sprite is still whole, so it goes no higher than that if it can help it, and by LEAP_UP at most. But always LEAP_OVER above where it comes down
    HOP_RISE = 48, FALL_ALONG = PX(2), WEIGHT = 9,                        // stepping off things
    TOUGH = 26, ANSWERS = 62, LUNGES = 6, DUCKED = 2,                     // after a blow: for how many pictures nothing else hurts it, unless its answer comes sooner. How near she has to be for that, and how far it steps in at each picture. How often she can duck its claws before it springs away and leaps
    THROW_FROM = 70, THROW_TO = 240, THROW_REST = 32, WHIRL_EVERY = 3, WHIRL_FROM = 90,    // sticks: from how far off, and how many pictures before the next. In the chase, every third time it is a whirl instead, but only while her brother's torch can stop it
    LUNGE_FOR = 5, LUNGE_FROM = 64, LUNGE_TO = 190, DIVE_TO = 135, HIGH_STEP = 16, HIGH_LIFT = 30, HANGS = 10, DIVE_TOP = 26, PAST = 60,   // the high lunge and the dive, which can't be parried. How many pictures the high one crouches for, from how far off, how far it goes in each picture, how much room there is under it, how long it hangs there first, how high up from the horns a lunge hits, and how far past her the high one carries it
    RAKES = 2, SHORT_OF = 24, RAKE_FAR = 48,                              // the swipe that ends a leap: how many pictures before it lands, how far short of her it aims to come down, and how far that reaches
    PARRY_REST = 30, MOWS = 26,                                           // after a parry: how many pictures before it attacks again in any way. How near brambles have to be for it to swipe them out of its way
    ROARS = 26, ROARS_OVER = 9, LEANS_FOR = 12, OVER_HER = 24,             // how many pictures it roars for as the stage starts, and when she has fallen. Then it leans down to her: for how many pictures each pose lasts. Her brother dares to come at the third. And how near to her it stands
    WARP = 51, STARES = 13, WARPS = 45,                                   // now and then it is suddenly further on: how far, which is two steps, for how many pictures it then stands and stares at her, and how often, of 256 steps
    LURKS = 80,                                                           // how far from a house it waits for them to come out
    VAULT_OVER = 64, VAULT_FOR = 40, VAULT_PAST = 62, VAULT_ROOM = 48, TOP_FROM = 140, TOP_TO = 236,   // when she waits on top of the stable: how high above the roof it goes as it leaps over her, for how many updates, how far behind her it lands, and how much roof there has to be for that. From how far off it throws up at her
    THREE_REST = 24,                                                      // after three shards in a row: how many pictures before it attacks again in any way. The last one takes about half of that to get to her
    GRACE = 22,                                                           // in the long fights, once her brother has got her up: how many pictures before it attacks again
    UP_THROWS = 2, UP_REST = 30,                                          // while she is up on the tower: how many times it throws before it leaps up to her, and how many pictures from one time to the next
    CLAW_REST = 30, FEET = 15, OVER = 10, MOUTH = 26, GUARDS = 74,
    NOTICE = 60, ARRIVES = 30, ROARS_FIRST = 14                            // in the chase: how many updates before it shows itself it growls, for how many pictures at most it then only walks up, and how many it stops to roar for once it is in view. It attacks nobody before that
                                     // pictures between strikes. From the edge of an obstacle: where it stops to climb, and where it stands afterwards
};
enum {                                                                    // only in the village. It throws shards there, but no whirl
    RAISES = 5, SLAMS = 6, SLAM_NEAR = 54,                                // the second blow of a pair, from above: how long its arms are up, which is as long as its arm goes back for the first, how long it takes to recover, and how near it lands
    CAMPS = 10, KICKS = 4, KICKED = 11, PUSH = PX(6),                      // if she stays close to it: how long until it may kick, where a picture that she is ducked counts twice, how long its knee is up, how long it all takes, and how fast she is pushed away
    SKULL = 4, NOTHING = 12, CLAWS_IN = 18, VANISHES = 30, OVERDUE = 55, VANISH_FROM = 200,                // at the tower, which isn't built yet, it vanishes, and strikes from her other side: until when its skull stays, until when there is nothing, until when there is only skull and claw. How often, of 256, and how much likelier that gets with every attack that it doesn't. And from how far off
    SKULL_OUT = 4, SURGES = 13, OPENS = 26, SKULL_STEP = 13, SKULL_ON = 40, FOG_GAPES = 20, FOG_SINKS = 3, SKULL_TOP = 56, SKULLS = 2, SKULL_FROM = 80, SKULL_FAR = 160, SKULL_TO = 230,   // at the gate its skull comes off and races along at the height of its head, with fog under it: when the skull is there, when it starts forwards, and when it has its full speed. Until then she has time to get up on the tower's ledge. How far it goes in each picture and for how many of them at most, as it goes on to the edge of the view, how many patches of fog stay behind and how thick each is at first, how high up is safe, every how many throws, leaps and lunges, and from how far off. SKULL_FAR: from there she can be up in time, so from nearer by it draws back for longer
    ROOF_LOW = 80, ROOF_HIGH = 116, ROOF_COIL = 6, ROOF_WARNS = 11, ROOF_LONG = 45, ROOF_PACE = PX(8)   // the roofs it can jump up to. How long it crouches before that, and before it drops on her, how long it stays up there at most, and how fast it goes along
};
enum { B_GO, B_CLAW, B_HURT, B_CLIMB, B_COIL, B_LEAP, B_FALL, B_LAND, B_LUNGE, B_THROW, B_ROAR, B_OVER, B_KICK, B_VANISH, B_SKULL, B_UP, B_ROOF, B_BURNT, B_FLEE };     // B_ROAR: at the sky, as the stage starts and over her when she has fallen. The last two: driven off, by her or by the torch
static struct { LONG x; WORD h, rise, along, edge, top, base; UWORD state, at, left, step, rest, spring, throws, flings, struck, scared, burned, bolts, hush; WORD past_x[4], past_h[4]; UWORD turn, back, answers, ducked, lunges, waves, run, pull, part, mows, open, how, same, dice, volley, thrown, guards, over, arrives, pair, roofs, held, turned, camps, low, enters, unseen, shove, skulls, ups, shots, vault; WORD aim_x, aim_h, lift; } mind;   // turn: what it does next: sticks, a whirl, a leap or lunge. how: this lunge is high or low, or 0 for a leap. same: how many times in a row. volley: how many sticks are still to come. guards: she is deep in the cave, and it waits outside. over: she has fallen, and it has roared over her (1), and stood there for long enough (2). back: it is springing away, which hurts nobody. open: she has parried it, so it won't answer her next blow. pull: its weight in this leap, in 1/256 of a pixel. rise is in those too, then, and part is what is left over of its height. held: for how many more pictures its foot stays down. turned: its head still is, after a warp. camps: for how long she has stayed down in front of it. low: this stick is a low one. enters: it comes over the wall of the tower. unseen: a bit for each of the last updates, whether there was nothing of it. shove: she ducked that, so a kick comes next. skulls: throws, leaps and lunges at the gate since its skull last came off. lift: how far above the ground a lunge or the skull is
static UWORD plain;                                                        // attacks since it last vanished
enum { HIGH = 1, DIVES, ROOFWARD, OVERHEAD };
static const UBYTE dive_step[] = { 4, 4, 12, 18, 16, 2, 2, 2, 14, 16, 8, 2, 0, 0, 0, 0, 1, 1, 0, 0 }, dive_pose[] = { 0, 0, 1, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 4, 4, 4, 4 };   // the dive: how far it goes in each picture, and which one. It hangs in the air for a moment
enum { DIVE_UP = 10, DIVE_FOR = 8, LOW_LUNGES = 0 };                                      // from which picture its head is thrown up, and for how many it crouches first. LOW_LUNGES: switched off for now, as it came too rarely to be learnt, and the racing skull already chases her off the ground
static UWORD beast_solid(void) { return rules.on && foe.here && rules.state == R_PLAY && mind.state != B_FLEE && mind.state != B_LUNGE && mind.state != B_VANISH && mind.state != B_SKULL; }
static UWORD luck(void) { mind.dice = mind.dice * 25173 + 13849 + rules.updates; return mind.dice >> 8; }   // 0 to 255
// It walks in jerks: two pictures on the way, then a foot comes down and it stands, for longer or shorter
static WORD lurches(void) {                                               // the next picture, and how far that takes it, in 16ths
    static const UBYTE stands[] = { 2, 1, 3, 2, 6, 3, 2, 8 }; if (mind.held) { mind.held--; return 0; }
    if (++mind.step >= LURCHES) mind.step = 0; if (mind.step == 2 || mind.step == 5) mind.held = stands[luck() & 7]; if (mind.step == 5) mind.turned = 0; return lurch[mind.step];
}
static UWORD walks(void) { return mind.turned && mind.step >= 2 && mind.step < 5 ? BF_TURNED + mind.step - 2 : BF_WALK + mind.step; }
static void rests(void) { mind.step = 2; mind.held = 0; foe.frame = walks(); }
static WORD climb_under(UWORD i, WORD top) { return top - beast_climb[i][1]; }

static WORD floor_under(WORD x, WORD h) {                                 // the highest thing under it that isn't above h
    WORD f = ground_at(x); for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x >= b->x0 && x <= b->x1 && b->top <= h && b->top > f) f = b->top; return f;
}
static const struct Box *in_its_way(WORD x, WORD h, WORD dir, WORD far) {  // the nearest thing ahead that is higher than its feet
    const struct Box *q = 0; WORD best = far + 1;
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > h + 4 && !(b->top > too_tall(b) && b->bottom > h + 50)) { WORD d = dir > 0 ? b->x0 - x : x - b->x1; if (d > -8 && d < best) { best = d; q = b; } }
    return q;
}
static void mind_starts(LONG x) { memset(&mind, 0, sizeof mind); mind.x = x; mind.h = ground_at(x >> 4); mind.spring = 20; mind.throws = 3; mind.step = 2; mind.dice = her.x ^ rules.updates; for (UWORD i = 0; i < 4; i++) { mind.past_x[i] = x >> 4; mind.past_h[i] = mind.h; } foe.x = x; foe.h = mind.h; foe.frame = BF_STAND; }
static UWORD siege_prey(void), siege_hurries(void), besieged(void);
static void beast_goes(void) { UWORD won = stable.state == ST_WON; if (won) stable.state = ST_DONE; rules.gone = won ? FIGHT_REST : pressing() ? FIGHT_AWAY : besieged() ? SIEGE_AWAY : rules.fight == WON && !rules.rested ? FIGHT_REST : away_of[rules.third]; if (rules.fight == WON) rules.rested = 1; foe.ghost = 0; foe.x = her.x - PX(1) * 900L; foe.h = 0; }   // out of the picture for a while
#ifdef BOT
volatile UWORD used[24]; volatile WORD came[32][8]; static UWORD came_n;   // each time it comes: when it was announced, how far behind her and him it came in, then when it first went for either of them, whom, and when he was first reached               // for each leap that hits: how far it was going, how far up, how long it had been in the air, how she was moving and what she was doing
#endif
static void leaps(WORD d, WORD up); static void go_to(UWORD state);
static void beast_returns(UWORD ahead, UWORD growled) {
    if (siege.beyond) {                                                    // it was on the far side of the gate, so that is where it comes from: over the wall, and down in front of the gate
        siege.beyond = 0; siege.on_her = SIEGE_FIRST; siege.stalks = 0; WORD x = view_x + 316 + 45; mind_starts((LONG)x << 4); mind.left = foe.left = 1; go_to(B_LEAP); mind.top = mind.h; mind.enters = mind.struck = mind.back = 1; leaps(GATE - 74 - x, 0); foe.frame = BF_LEAP + 1; cue(C_BEAST_JUMP); return; }
    if (stabled()) ahead = 0;                                              // always from the left: to the door first, and later over the roof
    if (ahead && stage == VILLAGE && view_x + 361 > GATE - 30) ahead = 0; siege.on_her = SIEGE_FIRST; siege.stalks = 0;                                  // just out of sight, behind them or ahead
    WORD x = ahead ? view_x + 316 + 45 : view_x - 45; if (rules.fight != FIGHTING && !ahead && x > (WORD)(bro.x >> 4) - 150) x = (WORD)(bro.x >> 4) - 150; if (x < (WORD)(her.x >> 4) - 320) x = (WORD)(her.x >> 4) - 320; if (stabled() && !ahead && x > DOOR - 60) x = DOOR - 60; if (x < 60) x = 60; mind_starts((LONG)x << 4); mind.left = foe.left = ahead; if (rules.fight != FIGHTING && !stabled()) rules.nerve = nerve_of[rules.third]; if (!growled) cue(C_GROWL); mind.arrives = rules.fight != FIGHTING && rules.state == R_PLAY ? ARRIVES : 0;
#ifdef BOT
    if (rules.fight != FIGHTING && came_n < 32) { volatile WORD *q = came[came_n++]; q[0] = rules.updates - (growled ? NOTICE : 0); q[1] = (her.x >> 4) - x; q[2] = (WORD)(bro.x >> 4) - x; q[3] = q[6] = q[7] = 0; }
#endif
}
enum { R_GO, R_PULL, R_FALL, R_DOWN };
static struct { LONG x; WORD h, along, rise, edge, top, dir, from; UWORD state, at, n, low, left, step, going, waits, blocked, safe, asked, shaken, swats, struck, slow, inside, thrown; WORD past_x[4], past_h[4]; UWORD past_n[4]; } lad;
enum { HIDDEN = 1, LOOKS_OUT, IN_THE_GATE };                               // lad.inside: he is in the tower, where nothing gets at him, and out of the picture. Or for a moment in the hole he crawled in through, to throw his torch. Or in the gateway, once it is open
static UWORD escorting(void) { return stage == VILLAGE && siege.state == S_BEFORE && rules.on && rules.state == R_PLAY && (WORD)(lad.x >> 4) > ESCORT; }   // on the road up to the tower
static UWORD besieged(void) { return siege.state == S_WINDS || escorting(); }
static const struct Box *housed(WORD x, WORD h) {                                      // is someone inside a building that stands across the way? The beast doesn't get in there
    if (stage == VILLAGE) for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->bottom > too_tall(b) - TOO_TALL + 45 && b->bottom < too_tall(b) - TOO_TALL / 2 + 8 && b->top < too_tall(b) && x > b->x0 && x < b->x1 && h < b->bottom) return b;
    return 0;
}
static struct { WORD x, h; UWORD him; } prey;                              // who it is after: her, or her brother
static void lad_hit(WORD from); static UWORD lad_safe(void); static UWORD lad_blocked(void);
static UWORD beaten_off(void) { return rules.gone || mind.scared || mind.state >= B_BURNT; }
static void strikes(WORD x) { if (prey.him) lad_hit(x); else if (!mind.pair) blow_lands(x); else if (!parries(x)) hit(x); }   // a parry of the first blow of a pair doesn't throw it off balance
#ifdef BOT
volatile WORD wave_log[12][8]; static UWORD wave_n;                    // for each wave: when it began, where she was, how high, what she was doing and the torch. Then how it ended (1 her, 2 him), where and how high she was
#endif
static void go_to(UWORD state) {
#ifdef BOT
    used[state]++;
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
    WORD top = LEAP_TOP - mind.h; if (top > LEAP_UP) top = LEAP_UP; if (top < LEAP_OVER) top = LEAP_OVER; if (top < up + LEAP_OVER) top = up + LEAP_OVER; if (mind.vault) { top = up + VAULT_OVER; n = VAULT_FOR; }
    UWORD pull = WEIGHT * 16; if (2 * (LONG)top < 256 || mind.vault) { UWORD s = root(top << 8) + root((top - up) << 8), least = ((ULONG)s * s * 2) / (UWORD)(n * n); if (least < pull) pull = least; }   // lighter, so that it is in the air for as long, but not as high
    mind.pull = pull; mind.part = 0; mind.along = d * 16 / n; mind.rise = up * 256 / n + (WORD)((ULONG)pull * n >> 1); mind.left = d < 0; mind.run = n >> 1;
}
static WORD short_of(WORD d) { return d > SHORT_OF ? d - SHORT_OF : d < -SHORT_OF ? d + SHORT_OF : d; }
static void beast_flies(void) { if (mind.enters || !(rules.on && mind.state == B_LEAP && rules.state != R_LAST && in_its_way(mind.x >> 4, mind.h, mind.along < 0 ? -1 : 1, 14))) mind.x += mind.along; if (mind.state != B_FALL && mind.pull) { WORD y = mind.part + mind.rise; mind.h += y >> 8; mind.part = y & 255; mind.rise -= mind.pull; return; } mind.h += mind.rise >> 4; mind.rise -= WEIGHT; }

static UWORD lunges(WORD x, WORD dir, WORD far, WORD to_her) {              // if there is a clear way along the ground to them, a high lunge or a dive. If not, a leap
    if (!rules.on || rules.state != R_PLAY || far < LUNGE_FROM || far > LUNGE_TO || to_her > 18 || to_her < -18 || mind.h != ground_at(x) || prey.h > ground_at(prey.x) + 4 || in_its_way(x, mind.h, dir, far + 16)) return 0;
    const UWORD other = LOW_LUNGES && stage == VILLAGE ? DIVES : 0; UWORD how = luck() & 1 ? HIGH : other; if (how == mind.thrown >> 8 && mind.same > 1) how = how == HIGH ? other : HIGH; if (LOW_LUNGES && stage == VILLAGE) { if (far > DIVE_TO) how = HIGH; else if (her.mode == M_CROUCH && !prey.him && luck() < 190) how = DIVES; }   // the same one three times at most. In the forest it is a leap or the high one. The dive is for someone who ducks
    mind.same = how == mind.thrown >> 8 ? mind.same + 1 : 1; mind.thrown = (mind.thrown & 255) | how << 8; return how;
}
static UWORD barn_side(WORD x) { return x < DOOR + 4 ? 0 : x > BACK_DOOR - 4 ? 2 : 1; }
static UWORD barn_between(WORD x, WORD me) { return stabled() && mind.h < ground_at(x) + 60 && barn_side(x) != barn_side(me); }   // the stable is in the way: no leaping through it
static UWORD between(WORD x) {                                             // is her brother between it and her? Sticks are meant for her
    if (lad.inside) return 0;
    WORD a = (WORD)(lad.x >> 4) - x, b = (WORD)(her.x >> 4) - x; return (a < 0) == (b < 0) && (a < 0 ? -a : a) < (b < 0 ? -b : b);
}
static UWORD walled(WORD x, WORD dir, WORD far, WORD under) {                          // is there something in between that would stop a stick?
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > mind.h + under && b->bottom < mind.h + under) { WORD d = dir > 0 ? b->x0 - x : x - b->x1; if (d > -20 && d < far) return 1; }
    return 0;
}
static UWORD other_side(WORD me, WORD x) {                                 // could it stand on her other side? mind.aim_x is where
    WORD to = me + (x < me ? NEAR_BY + 2 : -NEAR_BY - 2), a = x < to ? x : to, b = x < to ? to : x, h = ground_at(to); mind.aim_x = to; if (h > mind.h + 6 || h < mind.h - 6 || to < view_x + 12 || to > view_x + 304 || in_thorns(to, h, 8)) return 0;
    if (rules.fight == FIGHTING && (to < FIGHT_FROM || to > FIGHT_TO)) return 0;
    for (const struct Box *q = boxes; q != boxes_end; q++) if (q->kind == SOLID && q->x1 > a - 12 && q->x0 < b + 12 && q->bottom < h + 80) return 0;
    return lad.inside || (WORD)(lad.x >> 4) < to - BODY || (WORD)(lad.x >> 4) > to + BODY;
}
static UWORD warps(WORD x, WORD dir, WORD far, WORD o) {                   // further on all at once? Only along level ground with nothing on it. o: how far ahead the other one is
    WORD h = ground_at(x), to = x + dir * WARP; if (!rules.on || rules.state != R_PLAY || far < WARP + NEAR_BY + 14 || mind.h != h || (o > 0 && o < WARP + 40) || ground_at(to) != h || ground_at((x + to) >> 1) != h) return 0;
    return !in_its_way(x, h, dir, WARP + 20) && !in_thorns(x + dir * (WARP / 2), h, WARP / 2 + 12);
}
static UWORD vanishes(WORD me, WORD x, WORD far, WORD to_her) {            // instead of any other attack. If her brother or a wall is on her other side, it comes back on this one
    if (stage <= VILLAGE || !rules.on || rules.state != R_PLAY || !rules.life || prey.him || mind.mows || her.safe || far > VANISH_FROM || to_her >= 20 || to_her <= -20) return 0;
    if (luck() >= VANISHES + plain * OVERDUE) { plain++; return 0; }
    WORD side = x < me ? 1 : -1; if (!other_side(me, me - side * NEAR_BY)) { side = -side; if (!other_side(me, me - side * NEAR_BY)) { plain++; return 0; } }
    plain = 0; mind.back = 0; go_to(B_VANISH); mind.along = side; cue(C_GROWL); foe.frame = BF_GHOST; mind.turned = 0; return 1;
}
static UWORD can_kick(void) { return rules.on && (stage != FOREST || rules.fight != BEFORE); }   // from the fight at the cave on
static UWORD ducks(void) { return !her.air && (her.mode == M_CROUCH || her.mode == M_SLIDE); }
static void kicks(void) { mind.camps = mind.shove = mind.struck = mind.lunges = mind.pair = mind.turned = 0; roars(); go_to(B_KICK); foe.frame = BF_KICK; foe.tough = KICKS + 3; }   // her blows don't stop it
static const BYTE skull_eases[OPENS - SKULL_OUT] = { 0, -1, -2, -2, -2, -2, -1, -1, 0, 1, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13 };   // how far it goes in each picture at first: it draws back a little, and gathers speed
static struct { WORD x, h; UWORD up, left, pic; } fog;                      // under its skull. up: how many of its lines are out of the ground
static void fog_step(UWORD t) {                                            // it rises while the skull gapes, stands up as it races off, and sinks where that ends
    fog.pic = t >> 1 & (FOG_PICS - 1); UWORD on = mind.state == B_SKULL && mind.at > 5 && mind.at <= mind.run;
    if (!on) { fog.up = fog.up > FOG_SINKS ? fog.up - FOG_SINKS : 0; return; }
    fog.x = foe.x >> 4; fog.h = foe.h; fog.left = foe.left; if (mind.at > OPENS) fog.up = fog.up + 3 > FOG_TALL ? FOG_TALL : fog.up + 3; else if (fog.up < FOG_GAPES && t & 1) fog.up++;
}
static UWORD skull_goes(WORD x, WORD dir, WORD far, WORD to_her) {          // every other time that it would throw, leap or lunge at the gate, if there is a clear way for it
    if (siege.state != S_WINDS || !rules.on || rules.state != R_PLAY || !rules.life || prey.him) return 0; if (mind.skulls < SKULLS - 1) { mind.skulls++; return 0; }
    if (far < SKULL_FROM || far > SKULL_TO || to_her > 40 || to_her < -40 || mind.h != ground_at(x) || burning() || sticks[0].life || sticks[1].life || in_its_way(x, mind.h, dir, far)) return 0;
    mind.skulls = 0; go_to(B_SKULL); mind.run = 999; mind.struck = mind.turned = mind.back = 0; cue(C_GROWL); foe.frame = BF_GHOST; return 1;
}
static void rakes(WORD x, WORD dir, WORD to_her) {                         // the swipe at the end of a leap: in front of it, and nowhere else
    WORD a = (prey.x - x) * dir; mind.struck = 1; if (mind.guards || a < -12 || a > RAKE_FAR || to_her < -40 || to_her > 44) return;
#ifdef BOT
    hurts[0]++;
#endif
    rules.landed++; mind.pair = 0; strikes(x); mind.along = mind.scared ? -mind.along >> 2 : 0;
}
static UWORD stands_firm(void) { return stage == VILLAGE && (siege.state == S_WINDS || stabled()) && (!rules.life || rules.helped || her.mode == M_DOWN); }   // his torch doesn't drive it off in the long fights there, if it was to save her
static UWORD up_there(WORD to_her) { return siege.state == S_WINDS && to_her > 45 && !her.air && !prey.him; }   // on the ledge of the tower
static UWORD on_top(void) { WORD at = her.x >> 4; return stabled() && !prey.him && barn_side(at) == 1 && (her.h >> 4) > ground_at(at) + 60; }   // is she on the roof of the stable?
static WORD onto_roof(WORD x) { WORD at = her.x >> 4; return x < at ? at - DOOR : BACK_DOOR - at; }   // how far in from the edge of it that is nearer to the beast
static UWORD flat_enough(WORD far, WORD to_her) { if (to_her > 60 && on_top()) return far >= TOP_FROM && far >= 3 * onto_roof(mind.x >> 4); return siege.state != S_WINDS ? to_her < 60 : to_her + STICK_HIGH - 44 <= far - 26; }   // at the gate it throws up at her too, but never steeper than 45 degrees. From its hand, and at her head
static UWORD had_enough(void) { return rules.on && rules.state == R_PLAY && rules.life && ((pressing() && rules.stung >= STUNG) || mind.ducked >= DUCKED); }
static void springs_away(WORD x, WORD me, WORD dir) {                     // two blows are enough: over her if there is no room behind it. Then it throws sticks or a whirl, or goes for her. Nothing hurts it until it lands
    WORD to = x - dir * AWAY; mind.turn = mind.ducked >= DUCKED ? 2 : mind.turn > 1 ? 0 : mind.turn + 1;
    if (rules.fight == FIGHTING) { WORD from = view_x + 30, end = view_x + 290; if (mind.turn == 1 && me > from + 60) to = from; else if (to < from || to > end) { to = me + dir * AWAY; if (to < from || to > end) to = me > from + 130 ? from : end; } }
    else if (siege.state == S_WINDS) { WORD from = view_x + 30, end = GATE + 20; if (to < from || to > end) { to = me + dir * AWAY; if (to < from || to > end) to = me > from + 130 ? from : end; } }
    else if (stabled() && barn_side(x) != 1) { WORD from = barn_side(x) ? BACK_DOOR + 24 : view_x + 30, end = barn_side(x) ? view_x + 290 : DOOR - 24; if (to < from || to > end) { to = me + dir * AWAY; if (to < from || to > end) to = me > (from + end) >> 1 ? from : end; } }   // it stays on the side of the building that it is on
    else if (stage == VILLAGE && to > GATE - 40) to = me - AWAY;
    rules.stung = 0; mind.ducked = 0; mind.throws = 0; go_to(B_LEAP); cue(C_BEAST_JUMP); mind.struck = mind.back = 1; mind.top = mind.h; leaps(to - x, floor_under(to, mind.h + 70) - mind.h); foe.frame = BF_LEAP + 1;
    foe.tough = 20;
}
static const struct Box *roof_near(WORD x) {                               // a high roof that it can get up to, with her under it or nearly so
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == LEDGE && b->top >= ROOF_LOW + ground_at(b->x0) && b->top <= ROOF_HIGH + ground_at(b->x0) && prey.x > b->x0 - 34 && prey.x < b->x1 + 34 && x > b->x0 - 110 && x < b->x1 + 110) return b;
    return 0;
}
static WORD roof_top(void) { WORD h = 0; for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->x0 < HAY && b->x1 > HAY && b->top > h) h = b->top; return h; }   // of the stable
static void straw(WORD x) { if (!burst.left) { bursts(x & 8 ? BITS_LEFT : BITS_RIGHT, x, mind.h - 4); burst.along = 0; burst.up = -1; } }   // what comes down when it is up on a roof
static UWORD low_one(void) { return stage == VILLAGE && rules.on && mind.flings == 1 && luck() < (her.mode == M_CROUCH ? 170 : 85); }   // at the height of her shins, so she can't duck it
static void beast_thinks(WORD me, UWORD hunting) {                        // every second update
    WORD x = mind.x >> 4, d = me - x, dir = mind.left ? -1 : 1, far = d < 0 ? -d : d, to_her = prey.h - mind.h; UWORD i;
    if (mind.hush) mind.hush--; if (mind.rest) mind.rest--; if (mind.spring) mind.spring--; if (mind.throws) mind.throws--;
    if (foe.tough) foe.tough--;
    if (foe.hurt) {                                                       // a blow makes it reel, and then it answers. A parry leaves it open instead, for one more. Off the ground nothing stops it, and nothing stops a whirl once it has begun
        UWORD parried = foe.hurt == 2; foe.hurt = 0; mind.answers = !parried && !mind.open; mind.open = parried; foe.tough = parried ? 0 : TOUGH; if (parried) { mind.rest = PARRY_REST; if (mind.spring < PARRY_REST) mind.spring = PARRY_REST; if (mind.throws < PARRY_REST) mind.throws = PARRY_REST; }
        siege.on_her = SIEGE_ON_HER; if (!parried && stabled() && housed((WORD)(her.x >> 4), her.h >> 4)) stable.camps = CAMPED + 1;
        if (mind.state != B_UP && mind.state != B_CLIMB && mind.state != B_LEAP && mind.state != B_LUNGE && mind.state != B_FALL && mind.state != B_VANISH && mind.state != B_SKULL && mind.state < B_BURNT && !(mind.state == B_THROW && mind.flings == 2)) { go_to(B_HURT); mind.lunges = 0; if (!parried) cue(C_PAIN); }
    }
    switch (mind.state) {
    case B_ROAR: {                                                        // mind.edge: for how long
        if (mind.scared || (prey.him && !mind.arrives) || rules.nerve <= 0) { mind.arrives = 0; go_to(B_GO); break; }
        if (mind.at == 2) { if (mind.arrives) roars(); else shrieks(); }
        foe.frame = BF_ROAR + (mind.at < 2 ? 0 : mind.at < 3 ? 1 : 2 + (mind.at >> 1 & 1)); if (++mind.at > mind.edge) { mind.arrives = 0; go_to(B_GO); rests(); mind.edge = 0; if (waits_for_him() && !mind.guards) foe.frame = BF_LEAN; }
        break; }
    case B_GO:
        if (mind.scared && lad.state == R_GO && lad.shaken > SHAKEN - 6) break;   // the torch is on its way round
        if (rules.on && (mind.scared || rules.nerve <= 0)) { if (stabled() && !mind.scared) stable.state = ST_WON; if (!mind.scared && rules.state == R_PLAY) rules.drove++; mind.burned = mind.scared; cue(C_YELP); go_to(mind.scared ? B_BURNT : B_FLEE); foe.frame = mind.scared ? BF_HURT : BF_STAND; mind.scared = 0; break; }
        if (stage == VILLAGE && rules.on) {
            if (mind.h > floor_under(x, mind.h) + 10) { go_to(B_FALL); mind.top = mind.h; mind.rise = 0; mind.along = dir * FALL_ALONG; foe.frame = BF_DROP; break; }   // off a roof
            if (stabled() && hunting && !prey.him && !mind.arrives && rules.life && mind.h > ground_at(x) + 60 && me > BACK_DOOR - 4 && me < BACK_DOOR + 110) { go_to(B_ROOF); mind.run = mind.step = mind.turned = 0; mind.edge = DOOR; mind.base = BACK_DOOR; foe.frame = BF_WALK; break; }   // it comes along the top of the stable, or has been waiting for her there
            if (stabled() && hunting && !prey.him && !mind.spring && !mind.rest && mind.h == ground_at(x) && x > BACK_DOOR && x < BACK_DOOR + 130 && me > BACK_DOOR && me < BACK_DOOR + 130 && far > 24 && !(++mind.roofs & 3)) {   // now and then it goes back up there
                go_to(B_COIL); mind.how = ROOFWARD; mind.aim_x = BACK_DOOR - 26; mind.left = 1; mind.top = roof_top(); mind.edge = DOOR; mind.base = BACK_DOOR; break; }
            if ((hunting || (mind.arrives && far <= onto_roof(x) + 34)) && rules.life && rules.state == R_PLAY && on_top() && mind.h == ground_at(x) && barn_side(x) != 1 && far <= TOP_TO) {   // she waits on top of it, to strike as it climbs up: so it doesn't climb. It throws up at her if the edge of the roof leaves a clear way, and then it leaps, over her if there is room behind her
                WORD in = onto_roof(x), from = in * 3 < TOP_FROM ? TOP_FROM : in * 3; rests(); if (mind.rest || mind.spring > 20 || her.safe || burning() || sticks[0].life || sticks[1].life) break;
                if ((x < view_x + 20 || x > view_x + 292) && far > in + 34) { mind.left = d < 0; mind.x += dir * lurches(); foe.frame = walks(); break; }   // into the picture first, unless the wall is in the way
                UWORD throws = !stable.tops && from <= TOP_TO; if (far < (throws ? from : in + 60)) { WORD to = me - dir * (throws ? from + 6 : in + 90); if (to > view_x + 14 && to < view_x + 302) { go_to(B_LEAP); cue(C_BEAST_JUMP); mind.struck = mind.back = 1; mind.top = mind.h; leaps(to - x, ground_at(to) - mind.h); mind.left = dir < 0; foe.frame = BF_LEAP + 1; break; } throws = 0; }
                if (throws) { stable.tops = 1; mind.throws = THROW_REST; mind.flings = 1; mind.low = mind.lunges = 0; mind.volley = 2; go_to(B_THROW); break; }
                stable.tops = 0; go_to(B_COIL); mind.how = OVERHEAD; foe.tough = ROOF_COIL + 3; break; }
            if (stabled() && !prey.him && !mind.arrives && rules.life && stable.camps > CAMPED && barn_side((WORD)(her.x >> 4)) == 1 && mind.h == ground_at(x) && x > BACK_DOOR + 10 && x < BACK_DOOR + STANDS_OFF + 20) {   // she has been in there for too long, or shot at it from in there: up onto the roof, where it stays until she comes out
                go_to(B_COIL); mind.how = ROOFWARD; mind.aim_x = BACK_DOOR - 26; mind.left = 1; mind.top = roof_top(); mind.edge = DOOR; mind.base = BACK_DOOR; foe.tough = ROOF_COIL + 3; break; }
            if (siege.stalks && siege.stalks < SIEGE_LOOKS) { mind.left = (WORD)(lad.x >> 4) < x; rests(); foe.frame = BF_LEAN + (siege.stalks > 16); break; }   // it has its eye on her brother
        }
        if (far > 12) mind.left = d < 0;
        if (mind.arrives && (!--mind.arrives || (x > view_x + 20 && x < view_x + 296))) { UWORD seen = x > view_x - 10 && x < view_x + 326; mind.arrives = 0; if (seen) { mind.arrives = 1; mind.edge = ROARS_FIRST; rests(); mind.hush = 0; go_to(B_ROAR); foe.frame = BF_ROAR; break; } }   // it is in view: a roar first
        if (rules.on && to_her <= -REACH_DOWN) for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top == mind.h && x >= b->x0 && x <= b->x1 && prey.x > b->x0 - 16 && prey.x < b->x1 + 16) { mind.left = prey.x - b->x0 < b->x1 - prey.x; far = hunting ? 99 : WATCH + 99; break; }   // they are right under it: down by the end nearer to them
        dir = mind.left ? -1 : 1; foe.frame = walks();
        if (hunting == 1 && !prey.him && !her.air && (ducks() ? far < 62 : far < NEAR_ENOUGH)) { if (mind.camps < 99) mind.camps += ducks() ? 2 : 1; } else mind.camps = 0;
        for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x > b->x0 + 2 && x < b->x1 - 2 && mind.h < b->top && mind.h + 8 > b->bottom && b->top < too_tall(b)) mind.h = b->top;   // it came into view in the middle of something
        if (hunting && had_enough()) { springs_away(x, me, dir); break; }
        if (can_kick() && rules.state == R_PLAY && mind.camps > CAMPS && far < 58 && !mind.rest && to_her < 12 && to_her > -12 && room(TALL)) { mind.camps = 0; if (ducks() || luck() < 80) { kicks(); break; } }
        if (far < NEAR_ENOUGH - 2 && !mind.rest && hunting && to_her > -REACH_DOWN && to_her < 50) {
            if (vanishes(me, x, far, to_her)) break;
            roars(); go_to(B_CLAW); mind.turned = 0; break; }
        if (mind.waves) {                                                  // the whirl: along the ground, with nothing in the way
            mind.waves = 0; if (rules.fight == FIGHTING && hunting && !prey.him && !gale.life && far > WHIRL_FROM && x > view_x + 10 && x < view_x + 306 && mind.h == ground_at(x) && !in_its_way(x, mind.h, dir, far)) { mind.flings = 2; WAVE_NOTE(0); mind.throws = THROW_REST; mind.spring = STIR_FOR + 32; roars(); go_to(B_THROW); break; } mind.spring = 0;
        }
        if (stabled() && !hunting && !prey.him && !mind.arrives && rules.life && x > BACK_DOOR && x < BACK_DOOR + 70 && mind.h < ground_at(x) + 8) {   // she is coming out: it springs back, which gives her the room to
            WORD at = her.x >> 4, to = BACK_DOOR + STANDS_OFF; if (at > BACK_DOOR - COMES_OUT && at < BACK_DOOR + 4) { mind.left = 1; go_to(B_LEAP); cue(C_BEAST_JUMP); mind.struck = mind.back = 1; mind.turn = 0; mind.top = mind.h; leaps(to - x, floor_under(to, mind.h + 70) - mind.h); mind.left = 1; foe.frame = BF_LEAP + 1; break; } }
        if (stabled() && !hunting && !prey.him && !mind.arrives && rules.life && !mind.throws && !mind.rest && !burning() && !sticks[0].life && !sticks[1].life && !her.safe && x > BACK_DOOR + THROWS_IN - 10 && x < BACK_DOOR + THROWS_IN + 10 && x < view_x + 306 && mind.h == ground_at(x) && barn_side((WORD)(her.x >> 4)) == 1) {   // she stays in there: low, in under the back door
            mind.left = 1; mind.throws = LOW_REST; mind.flings = mind.low = mind.volley = 1; go_to(B_THROW); foe.frame = BF_SKIM; break; }
        if (up_there(to_her) && hunting && rules.state == R_PLAY && rules.life && mind.ups < UP_THROWS && x > view_x + 10 && x < view_x + 306) {   // mostly it throws, and only then leaps up to her. If she is too steeply above it, it makes room first
            if (mind.throws || mind.rest || her.safe || burning() || sticks[0].life || sticks[1].life) { rests(); break; }
            if (!flat_enough(far, to_her)) { springs_away(x, me, dir); mind.throws = 4; break; }
            if (far < THROW_TO) { mind.ups++; mind.throws = UP_REST; mind.flings = 1; mind.low = 0; mind.volley = siege_hurries() ? 3 : 2; if (mind.spring < 22) mind.spring = 22; go_to(B_THROW); break; }
        }
        if (pressing() && hunting && !barn_between(x, me) && !prey.him && !mind.spring && !her.safe && (d > 60 || d < -60 || to_her >= 50) && far < 250) { mind.ups = 0; if (skull_goes(x, dir, far, to_her) || vanishes(me, x, far, to_her)) break; roars(); go_to(B_COIL); mind.how = lunges(x, dir, far, to_her); break; }
        if (rules.on && rules.state == R_PLAY && hunting && !prey.him && !mind.throws && !burning() && !gale.life && !sticks[0].life && !sticks[1].life && far > THROW_FROM && far < THROW_TO && !her.safe && to_her > -60 && flat_enough(far, to_her) && x > view_x + 10 && x < view_x + 306 && !between(x) && !walled(x, dir, far, 38)) {
            if (skull_goes(x, dir, far, to_her) || vanishes(me, x, far, to_her)) break; UWORD stir = stage == FOREST && rules.fight != FIGHTING && rules.torch && far > WHIRL_FROM && mind.h == ground_at(x) && !in_its_way(x, mind.h, dir, 90); if (stir && ++rules.throws < WHIRL_EVERY) stir = 0; if (stir) rules.throws = 0;
            mind.throws = THROW_REST; mind.flings = stir ? 2 : 1; mind.volley = rules.fight == FIGHTING ? (rules.nerve <= FIGHT_HITS / 2 ? 3 : 2) : siege.state == S_WINDS ? (siege_hurries() ? 3 : 2) : rules.third ? 2 : 1; if (mind.spring < 22) mind.spring = 22; go_to(B_THROW); mind.low = low_one(); break; }
        if (mind.over && !prey.him && waits_for_him()) { UWORD n = mind.edge++; if (!mind.guards) foe.frame = BF_LEAN + (n >= LEANS_FOR * 3 ? 3 : n >= LEANS_FOR * 2 ? 2 : n >= LEANS_FOR); else mind.left = x > CAVE_LEFT; if (n >= LEANS_FOR * 2) mind.over = 2; break; }   // it leans down over her, and holds still at the end
        { WORD o = (prey.him ? (WORD)(her.x >> 4) : (WORD)(lad.x >> 4)) - x, up = (prey.him ? her.h >> 4 : lad.h) - mind.h;   // the other one is in its way: it can't go through, so it strikes at them instead. But it steps over her when she is down
          if (rules.on && rules.fight != FIGHTING && rules.state == R_PLAY && !(prey.him ? !rules.life : lad.inside) && o * dir > 0 && o * dir < NEAR_BY - 6 && far > o * dir && up > -REACH_DOWN && up < BODY_TALL) { rests(); if (besieged() && !prey.him) { siege.on_her = 0; break; } if (hunting && !mind.rest && !(prey.him ? !rules.life || her.safe : lad_safe())) { prey.him ^= 1; siege.on_her = SIEGE_ON_HER; go_to(B_CLAW); } break; } }
        if (!waits_for_him()) mind.over = 0;
        else if (!prey.him && to_her > -70 && to_her < 20) {              // she has fallen: right up to her, or over her on top of a log, for a roar, and then it stands over her until her brother comes
            if (far <= OVER_HER + 4 || (stage == FOREST && x > CAVE_LEFT - 24 && x < CAVE_LEFT + CAVE_LONG + 24 && far < WATCH)) { if (mind.guards) mind.left = x > CAVE_LEFT; mind.over = 1; rests(); mind.turned = 0; mind.edge = ROARS_OVER; go_to(B_ROAR); foe.frame = BF_ROAR; break; }
            hunting = 2;
        }
        if (stage == VILLAGE && rules.on && hunting == 1 && !prey.him && !mind.spring && to_her >= 46 && to_her < 112 && far < LEAP_FROM && mind.h == ground_at(x)) { roars(); go_to(B_COIL); mind.how = 0; break; }   // she is up on something, out of reach of its claws
        if (mind.guards && far <= 12) { mind.left = x > CAVE_LEFT; rests(); break; }
        if (far <= (hunting == 2 ? OVER_HER + 4 : mind.guards ? 12 : !hunting ? WATCH : to_her > -REACH_DOWN ? NEAR_BY : 6)) { rests(); break; }
        if (stage == VILLAGE && rules.on) {
            const struct Box *b; UWORD chases = !(prey.him && besieged()), level = mind.h == ground_at(x) && rules.state == R_PLAY && hunting == 1;   // it only walks up to her brother on the road to the tower and at the winch, so there is time to stop it
            if (level && !prey.him && !mind.spring && far > 24 && far < 190 && to_her < 40 && (b = roof_near(x)) && ++mind.roofs & 1) {   // every other time: up onto the roof
                WORD to = x + dir * 40; if (to < b->x0 + 14) to = b->x0 + 14; if (to > b->x1 - 14) to = b->x1 - 14; go_to(B_COIL); mind.how = ROOFWARD; mind.aim_x = to; mind.top = b->top; mind.edge = b->x0; mind.base = b->x1; break; }
            if (!chases) hunting = 3;           // no leaps
        }
        {
            const struct Box *b = in_its_way(x, mind.h, dir, LEAP_CLEAR);
            if (b) {
                WORD edge = dir > 0 ? b->x0 : b->x1, gap = (edge - x) * dir;
                if (gap <= FEET + 2) { if (b->top > too_tall(b)) { rests(); break; }
                    if (stabled() && x < DOOR && !stable.knocked) { rests(); if (mind.rest) break; if (stable.knocks < KNOCKS) { stable.knocks++; mind.mows = 1; roars(); go_to(B_CLAW); break; } stable.knocked = 1; }   // it claws at the door a few times, and then it takes the roof
                    mind.edge = edge; mind.top = b->top; mind.base = mind.h; i = b->top - mind.h; go_to(B_CLIMB); mind.at = i > 40 ? CLIMB_HIGH : i > 22 ? CLIMB_LOW : CLIMB_STEP; break; }   // high, low, or only a step
            } else if (hunting == 1 && !mind.spring && far > LEAP_FROM && far < LEAP_TO && mind.h == ground_at(x)) { if (vanishes(me, x, far, to_her)) break; roars(); go_to(B_COIL); mind.how = lunges(x, dir, far, to_her); break; }
        }
        { const struct Box *b = in_thorns(x, mind.h, MOWS); if (b && (dir > 0 ? b->x1 > x : b->x0 < x)) { mind.mows = 1; go_to(B_CLAW); break; } }
        if (!mind.held && (mind.step == 2 || mind.step == 5)) {            // about to set off: or is it further on already?
            WORD o = ((prey.him ? (WORD)(her.x >> 4) : (WORD)(lad.x >> 4)) - x) * dir; if (lad.inside && !prey.him) o = 0; UWORD hurries = stage == VILLAGE && far > 125;
            if (hunting && luck() < (hurries ? WARPS * 3 : WARPS) && warps(x, dir, far, o)) { mind.x += dir * PX(WARP); mind.h = ground_at(mind.x >> 4); mind.step = 2; mind.turned = 1; mind.held = hurries ? STARES / 2 : STARES; foe.frame = walks(); break; }
        }
        { WORD go = lurches(), most = (far - (hunting == 1 && to_her > -REACH_DOWN ? NEAR_BY - 6 : 0)) << 4; if (go > most) go = most < 0 ? 0 : most; mind.x += dir * go; } foe.frame = walks(); x = mind.x >> 4;
        { WORD f = floor_under(x, mind.h + 6); if (f > mind.h - 6) mind.h = f; else { WORD on = floor_under(x + dir * 34, mind.h), below = floor_under(x + dir * 8, mind.h); go_to(B_FALL); mind.top = mind.h; mind.rise = on > below ? HOP_RISE : 0; mind.along = dir * (on > below ? PX(2.7) : FALL_ALONG); foe.frame = BF_DROP; } }
        break;
    case B_CLAW:
        if (!mind.at) mind.turned = 0; if (!mind.at) mind.pair = stage == VILLAGE && rules.on && !mind.mows && !mind.lunges && !prey.him;
        for (i = 0; i < 6 && mind.at >= claw_ends[i]; i++) {}
        if (i == 6 || (i > 3 && waits_for_him())) { mind.open = mind.shove = 0; mind.rest = mind.mows ? 4 : siege_hurries() ? CLAW_REST - 12 : CLAW_REST; mind.mows = 0; mind.struck = 0; go_to(B_GO); rests(); break; }
        if (i > 3 && mind.shove) { mind.shove = 0; if (ducks() && rules.life && far < 62 && !prey.him) { kicks(); break; } }   // she is still down
        if (i > 3 && mind.pair) { mind.pair = 0; if (her.mode != M_HIT && rules.life && far < NEAR_ENOUGH + 24 && !prey.him) { mind.struck = 0; go_to(B_OVER); foe.tough = RAISES + 1; foe.frame = BF_OVER; mind.left = d < 0; break; } }
        foe.frame = BF_CLAW + i; mind.at++;
        if (mind.lunges && i < 3 && far > NEAR_BY - 8) { WORD to = x + dir * LUNGES, f = floor_under(to, mind.h + 6); if (f > mind.h - 6 && !in_its_way(x, mind.h, dir, 14)) { mind.x = (LONG)to << 4; mind.h = f; } }
        if (i == 3) mind.lunges = 0, foe.tough = 0;                       // from here on it is open
        if (i == 3) { const struct Box *b = in_thorns(x + dir * 20, mind.h, 24); if (b) { cue(C_BRAMBLES); cut_bramble(b); } }
        if (i == 3 && !mind.struck) { mind.struck = 1; cue(C_BEAST_SWING); if (stabled() && x < DOOR && !stable.knocked) { cue(C_PARRY); bursts(BITS_LEFT, DOOR, mind.h + 38); break; } if (!cfg.demo && !mind.guards && far < NEAR_ENOUGH && (d < 0) == mind.left && to_her > -REACH_DOWN && to_her < 56) { if (rules.on && !prey.him && !her.air && (her.mode == M_CROUCH || her.mode == M_SLIDE)) { mind.ducked++; mind.shove = can_kick() && (mind.ducked > 1 || luck() < 130); break; } mind.ducked = 0; strikes(x); if (mind.scared) { mind.struck = 0; go_to(B_GO); } } }   // the picture before this one, with the claws out, is on show by now
        break;
    case B_HURT:
        for (i = 0; i < 3 && mind.at >= hurt_ends[i]; i++) {}
        if (i == 3) {
            go_to(B_GO); mind.turned = 0; rests(); if (rules.nerve > 0 && !mind.scared && hunting && had_enough()) { mind.answers = 0; springs_away(x, me, dir); break; } if (!mind.answers) break; mind.answers = 0;
            if (can_kick() && hunting && rules.nerve > 0 && !mind.scared && !prey.him && ducks() && far < 58 && to_her < 12 && to_her > -12 && luck() < 150) { kicks(); break; }
            if (hunting && rules.nerve > 0 && !mind.scared && vanishes(me, x, far, to_her)) break;
            if (rules.on && hunting && rules.nerve > 0 && !mind.scared && far < ANSWERS && to_her > -REACH_DOWN && to_her < 50) { mind.left = d < 0; mind.lunges = 1; mind.rest = 0; roars(); go_to(B_CLAW); } else if (foe.tough > 3) foe.tough = 3;
            break;
        }
        foe.frame = BF_HURT + i; mind.at++; mind.struck = mind.flings = mind.shots = mind.mows = mind.how = mind.pair = mind.shove = 0;
        if (i < 2) { WORD to = x - dir * 3; if (!(rules.fight == FIGHTING && (to < FIGHT_FROM || to > FIGHT_TO)) && floor_under(to, mind.h + 6) > mind.h - 6 && !in_its_way(x, mind.h, -dir, 12)) { mind.x = (LONG)to << 4; mind.h = floor_under(to, mind.h + 6); } }
        break;
    case B_CLIMB: {                                                       // beast_climb: which picture, how far the corner is above the bottom of it, and for how long it is on show. Two ways to start, then all the same
        static UWORD held; UWORD n = mind.at;
        if (n >= CLIMB_END) { mind.x = (LONG)(mind.edge + dir * OVER) << 4; mind.h = mind.top; go_to(B_GO); mind.turned = 0; rests(); held = 0; break; }
        const UBYTE *p = beast_climb[n]; mind.x = (LONG)mind.edge << 4; mind.h = climb_under(n, mind.top); if (p[0] == BF_LOW || p[0] == BF_HIGH) mind.h = (mind.h + mind.base) >> 1;
        foe.frame = p[0]; if (++held >= p[2]) { held = 0; mind.at = p[3]; } break; }
    case B_COIL:
        if (mind.how == OVERHEAD) {                                       // up to her on top of the stable: a warning, and then over her, out of the top of the picture and down behind her. Or at her with a swipe, if she stands too near the far end
            foe.frame = BF_LEAP; mind.left = d < 0; if (++mind.at <= ROOF_COIL) break; WORD room = d > 0 ? BACK_DOOR - 24 - me : me - DOOR - 24, up = roof_top() - mind.h; mind.how = 0; go_to(B_LEAP); rules.leaps++; cue(C_BEAST_JUMP); mind.top = mind.h;
            if (!on_top()) { mind.struck = 0; leaps(short_of(d), to_her); } else if (room < VAULT_ROOM) { mind.struck = 0; leaps(short_of(d), up); } else { mind.struck = mind.back = mind.vault = 1; mind.turn = 2; leaps(d + (d > 0 ? 1 : -1) * (room < VAULT_PAST ? room : VAULT_PAST), up); foe.tough = VAULT_FOR / 2 + 1; }
            foe.frame = BF_LEAP + 1; break; }
        if (mind.how == ROOFWARD) { foe.frame = BF_LEAP; if (++mind.at > ROOF_COIL) { go_to(B_UP); mind.how = 0; cue(C_BEAST_JUMP); leaps(mind.aim_x - x, mind.top - mind.h); foe.frame = BF_LEAP + 1; } break; }
        if (!mind.at) { mind.aim_x = prey.x; mind.aim_h = prey.h; }
        mind.turned = 0; i = mind.how == HIGH ? LUNGE_FOR : mind.how ? DIVE_FOR : COIL_FOR; foe.frame = BF_LEAP; if (rules.on) { if (far > 12) mind.left = d < 0; if (mind.how && (mind.at == 1 || (mind.how == DIVES && mind.at == i - 3))) { foe_flash = FIGURE_FLASH + 1; foe_warns = 1; } }
        if (mind.how) { if (++mind.at > i) {
#ifdef BOT
            tries[mind.how]++;
#endif
            go_to(B_LUNGE); rules.leaps++; cue(C_BEAST_JUMP); mind.struck = 0; mind.lift = 0; mind.run = mind.how == HIGH ? 999 : (UWORD)sizeof dive_step - 1; } break; }
        if (++mind.at > (rules.on ? COIL_FOR : 4)) { go_to(B_LEAP); rules.leaps++; cue(C_BEAST_JUMP); mind.struck = 0; mind.top = mind.h; mind.rise = LEAP_RISE; mind.along = dir * LEAP_ALONG; if (rules.on) {
#ifdef BOT
            tries[0]++; { volatile WORD *q = leapt[tries[0] & 127]; q[0] = mind.aim_h; q[1] = mind.aim_x - x; q[2] = mind.h; q[3] = prey.h; q[4] = d; q[5] = 0; q[6] = her.mode; }
#endif
            if (rules.state == R_LAST) leaps(d, to_her); else leaps(short_of(mind.aim_x - x), mind.aim_h - mind.h); } foe.frame = BF_LEAP + 1; }
        break;
    case B_LEAP: case B_FALL: {
        WORD f = stabled() && !mind.vault && mind.state == B_LEAP && mind.along > 0 && x > BACK_DOOR - 8 ? ground_at(x) : floor_under(x, mind.h + 12); const struct Box *b = in_its_way(x, mind.h, dir, 14); if (b && !(rules.on && mind.state == B_LEAP)) mind.along = 0;
        if (mind.rise < 0 && mind.h <= f) { if (mind.state == B_LEAP && rules.on && rules.state != R_LAST && !mind.struck) { cue(C_BEAST_SWING); rakes(x, dir, prey.h - f); } WORD fell = mind.top - f; mind.h = f; mind.spring = !mind.back ? LEAP_REST : mind.turn == 2 ? 0 : 16; if (mind.back && mind.turn == 1 && rules.fight == FIGHTING) mind.waves = 1; if (mind.state == B_LEAP || fell > 14) { go_to(B_LAND); cue(C_BEAST_LAND); foe.frame = BF_LAND; } else { go_to(B_GO); rests(); } mind.enters = 0; if (mind.vault) { mind.vault = 2; foe.tough = 6; } break; }
        UWORD claws = mind.state == B_LEAP && rules.on && !mind.back && !mind.enters; WORD left = mind.run - (WORD)mind.at;   // left: pictures until it lands. The arm goes back once it is over the top, and comes down as it lands
        foe.frame = mind.state == B_FALL ? BF_DROP : mind.at < 1 ? BF_LEAP + 1 : claws && left <= RAKES ? BF_AIR + 1 : claws && mind.at > 1 && (left <= RAKES + 4 || mind.at * 2 >= mind.run) ? BF_AIR : BF_LEAP + 2; mind.at++;
        if (claws && left == RAKES) cue(C_BEAST_SWING); if (claws && left < RAKES && !mind.struck && rules.state != R_LAST) rakes(x, dir, to_her);
        if (mind.state == B_LEAP && !mind.struck && !mind.guards && !cfg.demo && (!rules.on || rules.state == R_LAST) && far < 26 && to_her > (rules.state == R_LAST ? -70 : -40) && to_her < (rules.state == R_LAST ? 50 : 26)) { mind.struck = 1;
#ifdef BOT
            { volatile WORD *q = leap_log[rules.landed < 24 ? rules.landed : 23]; q[0] = leap_from[0]; q[1] = leap_from[1]; q[2] = leap_from[2]; q[3] = leap_from[3]; q[4] = mind.at * 2; q[5] = her.mode; q[6] = her.vx; q[7] = (WORD)(her.x >> 4) - CAVE * 256; }
#endif
            
#ifdef BOT
            hurts[0]++; { volatile WORD *q = leapt[tries[0] & 127]; q[5] = mind.at * 2; q[7] = her.h >> 4; q[8] = mind.h; q[9] = her.mode; }
#endif
            rules.landed++; if (prey.him) lad_hit(x); else hit(x); if (rules.on) mind.along = mind.scared ? -mind.along >> 2 : 0; }
        if (beast_solid() && mind.vault != 1) { WORD a = (WORD)(her.x >> 4) - x, b = (WORD)(lad.x >> 4) - x; if ((a * dir > 0 && a * dir < BODY && (her.h >> 4) < mind.h + BODY_TALL && (her.h >> 4) + TALL > mind.h) || (!lad.inside && b * dir > 0 && b * dir < BODY && lad.h < mind.h + BODY_TALL && lad.h + TALL > mind.h)) mind.along = 0; }   // it comes down in front of them
        break; }
    case B_LUNGE: {                                                       // down along the ground, or the same in the air: it rises first, hangs there with its head down, and shoots across. What counts is where it is seen, which is a picture behind
        static const UBYTE lifts_by[] = { 8, 19, 27 }; UWORD high = mind.how == HIGH, n = mind.at++, hits; WORD step, base = mind.h - mind.lift, to, f;
        if (high) {
            hits = n > HANGS && n <= mind.run + 1; if (mind.scared && mind.run > n) mind.run = n;
            if (n < HANGS) { step = 0; mind.lift = n < sizeof lifts_by ? lifts_by[n] : HIGH_LIFT; foe.frame = BF_DIVE + (n > 1); if (far > 12) mind.left = d < 0; if (n == HANGS - 4) { foe_flash = FIGURE_FLASH + 1; foe_warns = 1; } if (n == HANGS - 1) { mind.run = HANGS + (far + PAST) / HIGH_STEP; cue(C_BEAST_SWING); } }
            else if (n < mind.run) { step = HIGH_STEP; foe.frame = BF_DIVE + 2; }
            else { step = 6; mind.lift -= 11; if (mind.lift < 0) mind.lift = 0; foe.frame = BF_DIVE + 3; }
        } else { if (n >= sizeof dive_step) n = sizeof dive_step - 1; step = dive_step[n]; foe.frame = BF_DIVE + dive_pose[n]; hits = n > 1 && n <= DIVE_UP + 2; }
        dir = mind.left ? -1 : 1; to = x + dir * step; f = floor_under(to, base + 12);
        if (!mind.struck && hits) {
            WORD at = foe.x >> 4, h = foe.h, a = ((WORD)(her.x >> 4) - at) * dir, b = ((WORD)(lad.x >> 4) - at) * dir, up = (her.h >> 4) - h, tall = her.mode == M_SLIDE ? FLAT : her.mode == M_CROUCH ? LOW : TALL;
            if (a > -20 && a < 38 && !her.safe && her.mode != M_DOWN && rules.life && up < DIVE_TOP && up + tall > 0) { mind.struck = 1; rules.landed++; hit(at); if (!high && her.mode == M_HIT && !her.air) { her.air = 1; her.vy = PX(5.5); }   // up on its horns
#ifdef BOT
                hurts[mind.how]++;
#endif
            }
            else if (prey.him && b > -20 && b < 38 && lad.h - h < DIVE_TOP && lad.h + TALL > h && !lad_safe()) { mind.struck = 1; lad_hit(at); }
            if (mind.struck) { if (high) { if (mind.run > n + 1) mind.run = n + 1; } else if (mind.at < DIVE_UP) mind.at = DIVE_UP; }
        }
        UWORD stops = (step && in_its_way(x, base, dir, step + 12)) || f < base - 14 || (rules.fight == FIGHTING && step && (dir < 0 ? to < FIGHT_FROM : to > FIGHT_TO));
        if (stops && high) { to = x; f = floor_under(x, base + 12); if (f < base - 14) f = base; if (mind.run > n) mind.run = n; }   // it comes down where it is
        if (high ? n >= mind.run && !mind.lift : n >= mind.run || mind.scared || stops) { f = floor_under(x, base + 12); if (f < base - 14) f = base; mind.h = f; mind.lift = 0; go_to(B_LAND); cue(C_BEAST_LAND); foe.frame = BF_DIVE + 4; mind.spring = LEAP_REST; break; }
        mind.x = (LONG)to << 4; mind.h = f + mind.lift;
        break; }
    case B_OVER:                                                          // the second blow of a pair: from above, so there is no ducking it. But a parry of this one leaves it open
        if (mind.at < RAISES) { foe.tough = 2; foe.frame = BF_OVER; if (mind.at > 1 && far > NEAR_BY - 6) { WORD to = x + dir * 4, f = floor_under(to, mind.h + 6); if (f > mind.h - 6 && !in_its_way(x, mind.h, dir, 14)) { mind.x = (LONG)to << 4; mind.h = f; } } }
        else foe.frame = BF_OVER + 1, foe.tough = 0;
        if (mind.at++ == RAISES + 1) { cue(C_BEAST_SWING); if (!prey.him && far < SLAM_NEAR && (d < 0) == mind.left && to_her > -REACH_DOWN && to_her < 56) { mind.ducked = 0; strikes(x); } }
        if (mind.at > RAISES + SLAMS) { mind.rest = siege_hurries() ? CLAW_REST - 12 : CLAW_REST; go_to(B_GO); rests(); }
        break;
    case B_KICK:                                                          // she has stayed down for too long: its foot pushes her away. It hurts nobody
        foe.frame = BF_KICK + (mind.at >= KICKS && mind.at < KICKED - 2); mind.left = mind.at < KICKS ? d < 0 : mind.left;
        if (mind.at == KICKS + 1) { cue(C_BEAST_SWING); if (!prey.him && far < 66 && (d < 0) == mind.left && to_her > -20 && to_her < 40 && !her.air && her.mode <= M_SLIDE) { her.vx = mind.left ? -PUSH : PUSH; her.pushed = 20; if (her.mode == M_SLIDE) her.mode = M_CROUCH; her.hold = her.early = 0; cue(C_BEAST_LAND); star_at(me + (mind.left ? 10 : -10), (her.h >> 4) + 22); } }
        if (++mind.at > KICKED) { mind.rest = 8; mind.ducked = 0; go_to(B_GO); rests(); }
        break;
    case B_VANISH: {                                                      // its body goes, and then its skull. The skull and a raised claw come out of nothing on her other side, and then the rest of it, about to strike. mind.along: which side that is
        UWORD n = mind.at++;
        if (n < SKULL) { foe.frame = BF_GHOST; break; }
        if (n < NOTHING) { foe.frame = BF_GHOST; if (n < NOTHING - 1) break; WORD from = mind.along * NEAR_BY; if (rules.life && (other_side(me, me - from) || other_side(me, me + from))) { mind.x = (LONG)mind.aim_x << 4; mind.h = ground_at(mind.aim_x); } mind.left = me < (WORD)(mind.x >> 4); break; }   // if there is no room any more, it comes back where it was
        foe.frame = BF_GHOST + 1; if (n == NOTHING) roars(); if (n < CLAWS_IN) break;
        if (far > NEAR_ENOUGH + 30) { mind.rest = 4; go_to(B_GO); rests(); break; }   // she got away
        go_to(B_CLAW); mind.at = claw_ends[0] + 1; mind.pair = mind.struck = mind.lunges = 0; foe.frame = BF_CLAW + 1; foe.tough = 0;
        break; }
    case B_SKULL: {                                                       // its body goes, and the skull gapes at her while fog rises under it. Then it races along to the end of where she can go, either way, with the fog under it, whatever the view does meanwhile. Nothing stops it, and it is too tall to jump: she has to be up on the ledge. Its body comes back where it ends up
        UWORD n = mind.at++; WORD to, f; foe.frame = n < 4 ? BF_GHOST : BF_SKULL;
        if (n < SURGES && far > 12) mind.left = d < 0; if (n == SKULL_OUT) shrieks(); if (n == SKULL_OUT || n == SURGES) { foe_flash = FIGURE_FLASH + 1; foe_warns = 1; } if (n == SURGES) { mind.run = OPENS + SKULL_ON; cue(C_BEAST_SWING); }
        if (n < SKULL_OUT) { mind.along = 0; break; }
        if (n == SKULL_OUT + 4 && far + mind.back * 4 < SKULL_FAR) { mind.at = n; mind.back++; }   // each of these gives her as much time as 4 pixels do
        WORD by = n < OPENS ? skull_eases[n - SKULL_OUT] : SKULL_STEP; dir = mind.left ? -1 : 1;
        if (n >= mind.run) { mind.along = 0; foe.frame = BF_GHOST; if (n > mind.run + 2) { mind.how = mind.back = 0; mind.spring = LEAP_REST; go_to(B_LAND); foe.frame = BF_LAND; } break; }
        foe.frame = BF_SKULL + (by > 5); to = x + dir * by; f = ground_at(to);
        { WORD a = (me - (WORD)(foe.x >> 4)) * dir; if (by > 3 && !mind.struck && a > -30 && a < 34 && !her.safe && her.mode != M_DOWN && rules.life && (her.h >> 4) - ground_at(foe.x >> 4) < SKULL_TOP) { mind.struck = 1; rules.landed++; hit(foe.x >> 4); } }
        if (n < SURGES && (to < view_x + 24 || to > view_x + 292 || f != mind.h)) by = 0;   // no room to draw back
        else if (f > mind.h + 14 || f < mind.h - 14 || in_its_way(x, mind.h, dir, by + 8) || (dir < 0 ? to < GATE_BACK + 14 : to > GATE_LAST + 16)) { mind.along = 0; mind.run = n + 1; break; }
        mind.along = dir * PX(by) / 2;   // it moves in every update: see beast_moves()
        break; }
    case B_UP:                                                            // on its way up to a roof
        foe.frame = BF_LEAP + (mind.at++ < 1 ? 1 : 2); if (mind.rise < 0 && mind.h <= mind.top) { mind.h = mind.top; go_to(B_ROOF); mind.run = mind.step = mind.turned = 0; cue(C_BEAST_LAND); straw(x); foe.frame = BF_LAND; }
        break;
    case B_ROOF: {                                                        // along the roof until it is over where she is going to be, then a warning, and down it comes
        WORD run = her.vx, to = me + (prey.him ? 0 : (run >> 1)); if (to < mind.edge + 10) to = mind.edge + 10; if (to > mind.base - 10) to = mind.base - 10; mind.run++;
        if (stabled() && !mind.at && !prey.him && rules.life && housed((WORD)(her.x >> 4), her.h >> 4)) {   // she is right below, inside: it stalks back and forth over her head, and straw comes down under its feet
            WORD most = mind.left ? x - mind.edge - 20 : mind.base - 14 - x, go = lurches(); if (most <= 0) { mind.left ^= 1; go = 0; } else if (go > most << 4) go = most << 4;
            mind.x += mind.left ? -go : go; mind.run = 0; foe.frame = walks(); if (go && mind.held) straw(x); if (!mind.hush) { mind.hush = 90; cue(C_GROWL); } break; }
        if (mind.at) {
            foe.frame = BF_LEAP; mind.left = d < 0; if (mind.at == ROOF_WARNS - 4) straw(x + 8); if (mind.at == 2) { straw(x); mind.aim_x = me + (run >> 2); }
            if (++mind.at > ROOF_WARNS) { WORD go = mind.aim_x - x; if (go > 100) go = 100; if (go < -100) go = -100; go_to(B_LEAP); rules.leaps++; cue(C_BEAST_JUMP); mind.struck = 0; mind.top = mind.h; go = short_of(go); if (mind.base == BACK_DOOR && stabled() && x + go < BACK_DOOR + 16) go = BACK_DOOR + 16 - x; leaps(go, ground_at(x + go) - mind.h); foe.frame = BF_LEAP + 1; }
            break;
        }
        if ((to - x < 9 && x - to < 9) || mind.run > ROOF_LONG) { if (mind.base == BACK_DOOR && stabled()) mind.x = (LONG)(BACK_DOOR - 2) << 4; mind.at = 1; foe.frame = BF_LEAP; break; }
        mind.left = to < x; mind.x += mind.left ? -ROOF_PACE : ROOF_PACE; if (++mind.step >= LURCHES) mind.step = 0; foe.frame = BF_WALK + mind.step; if (!(mind.run & 3)) straw(x);
        break; }
    case B_THROW: {                                                       // one stick after another, or a whirl
        UWORD whirls = mind.flings == 2, ready = whirls ? STIR_FOR : mind.lunges ? AGAIN_FOR : HURL_FOR; if (far > 12 && mind.at < ready) mind.left = d < 0; dir = mind.left ? -1 : 1;
        mind.turned = 0; foe.frame = (whirls ? BF_STIR : mind.low ? BF_SKIM : BF_HURL) + (mind.at >= ready); if (whirls && (mind.at == 1 || mind.at == ready - 3)) { foe_flash = FIGURE_FLASH + 1; foe_warns = 1; }
        if (mind.at == ready && !whirls && !flat_enough(far, to_her)) { mind.lunges = mind.flings = mind.shots = 0; mind.rest = 4; go_to(B_GO); mind.step = 2; break; }   // she has got too steeply above it meanwhile
        if (mind.at == ready + 1) { cue(C_THROW); if (whirls) whirl_starts(x + dir * 26, mind.left); else if ((sticks[0].life != 0) + (sticks[1].life != 0) + burning() < STICKS) stick_starts(x + dir * (mind.low ? 32 : 26), mind.h + (mind.low ? 18 : 44), mind.left, mind.low); }
        if (++mind.at > ready + HURLED) { mind.lunges = 1; mind.at = 0; mind.low = to_her < 45 && !up_there(to_her) && low_one(); mind.shots++; if (whirls || !--mind.volley || !hunting || far < THROW_FROM - 20) {
            if (whirls && foe.tough > 3) foe.tough = 3; mind.rest = mind.shots > 2 ? THREE_REST : 4; if (mind.spring < mind.rest) mind.spring = mind.rest; if (mind.throws < mind.rest) mind.throws = mind.rest; mind.shots = mind.lunges = mind.flings = 0; go_to(B_GO); mind.step = 2; } }
        break; }
    case B_BURNT:                                                         // the torch: it reels as from any other blow, and gives ground
        for (i = 0; i < 3 && mind.at >= hurt_ends[i]; i++) {}
        if (i == 3 && rules.state == R_PLAY && stands_firm()) { if (!rules.life) rules.helped = 1; siege.on_her = SIEGE_FIRST; siege.stalks = 0; springs_away(x, me, dir); break; }   // he has saved her, but the fight goes on: it only springs back, and keeps its distance until she is up
        if (i == 3) { go_to(B_FLEE); foe.frame = BF_STAND; break; }
        foe.frame = BF_HURT + i; mind.at++; if (i < 2) { WORD to = x - dir * 3; if (!(rules.fight == FIGHTING && (to < FIGHT_FROM || to > FIGHT_TO)) && floor_under(to, mind.h + 6) > mind.h - 6 && !in_its_way(x, mind.h, -dir, 12)) { mind.x = (LONG)to << 4; mind.h = floor_under(to, mind.h + 6); } }
        break;
    case B_FLEE: {                                                        // away from her, or from his torch, at twice its usual pace, past anything in its way, until it is out of sight
        if (!mind.at++) mind.bolts = x > (mind.burned ? (WORD)(bro.x >> 4) : (WORD)(her.x >> 4)) && !(stage == VILLAGE && x > GATE - 400); mind.left = !mind.bolts; dir = mind.left ? -1 : 1;
        if (++mind.step >= LURCHES) mind.step = 0; mind.x += dir * PX(8.5);
        foe.frame = BF_WALK + mind.step; { WORD g = ground_at(mind.x >> 4); mind.h = mind.h > g + 10 ? mind.h - 10 : g; }
        break; }
    case B_LAND: foe.frame = mind.how == DIVES || mind.how == HIGH ? BF_DIVE + 4 : BF_LAND; if (++mind.at > (rules.on && !mind.back ? OPEN_FOR : 2)) { mind.how = 0; if (mind.back) mind.struck = 0; mind.back = mind.turned = mind.held = 0; mind.step = 2; if (mind.rest < 6) mind.rest = 6; go_to(B_GO); if (mind.vault) { mind.vault = 0; if (rules.life && !prey.him && far < ANSWERS && to_her > -REACH_DOWN && to_her < 50) { mind.left = d < 0; mind.lunges = 1; mind.rest = 0; go_to(B_CLAW); foe.tough = 40; } } } break;   // behind her now: it swipes at once, and blows glance off until it has
    }
}
static void hunts_him(void);                                               // see brother.h
static void beast_moves(UWORD t, UWORD hunting) {
    foe.ghost = 0; mind.unseen <<= 1; if (rules.helped) { hunting = 0; if (pressing()) mind.rest = mind.spring = mind.throws = GRACE; }        // he is helping her up: it keeps its distance, and for a moment after that
    WORD me = her.x >> 4, x = mind.x >> 4, d = x - me;
    if (rules.on) {
        if (rules.gone) { if (rules.state == R_PLAY && rules.life && !--rules.gone) { if (rules.left) { hunts_him(); foe.x = her.x - PX(1) * 900L; return; } else { rules.alone = 0; beast_returns(0, rules.fight != FIGHTING); } } else { if (rules.gone == NOTICE && rules.fight != FIGHTING && rules.life && rules.state == R_PLAY) cue(C_GROWL);  foe.x = her.x - PX(1) * 900L; return; } }   // it doesn't come back while she is down
        else if (mind.state == B_FLEE && rules.step != L_COMES && (x < view_x - 40 || x > view_x + 316 + 40)) { beast_goes(); return; }
        else if (mind.state == B_GO && rules.fight != FIGHTING && (d > 330 || d < -330)) { WORD n = rules.nerve, b = x - (WORD)(lad.x >> 4); if (rules.left && rules.life && rules.state == R_PLAY && (b < 0 ? -b : b) < (d < 0 ? -d : d)) { hunts_him(); foe.x = her.x - PX(1) * 900L; return; } beast_returns(d > 0, 0); rules.nerve = n; }   // left far behind: it catches up out of sight
        else if (stage == VILLAGE && siege.state == S_BEFORE && x > GATE_AT + 300 && !mind.enters) { siege.beyond = 1; beast_goes(); return; }   // behind the tower. It comes back from there. In the fight at the gate it never goes that far: see GATE_LAST
        x = mind.x >> 4; d = x - me;
    } else
    if (cfg.demo == 1 && t % DEMO < DEMO_ALONE) mind_starts((LONG)(me + 390) << 4);                      // out of sight at first, and every round of the demo is alike
    if ((d > 400 || d < -400) && mind.state == B_GO) { mind_starts((LONG)(d > 0 ? me + 230 : me > 280 ? me - 230 : 50) << 4); }   // left far behind: it comes back just out of sight
    if (mind.arrives) { hunting = 0; if (mind.state != B_GO && mind.state != B_ROAR && mind.state != B_CLIMB && mind.state != B_FALL && mind.state != B_LAND) mind.arrives = 0; }
    UWORD flies = mind.state == B_LEAP || mind.state == B_FALL || mind.state == B_UP;
    if (flies) beast_flies(); if (mind.state == B_SKULL && mind.at > SKULL_OUT) { mind.x += mind.along; mind.h = ground_at(mind.x >> 4); }
    if (mind.state == B_GO) {                                             // the nearer of the two. In the demo it would rather have him
        WORD a = d < 0 ? -d : d, b = x - (WORD)(bro.x >> 4); if (b < 0) b = -b; prey.him = hunting && !lad_safe() && (b < (rules.on ? a - 8 : a + 24) || (rules.on && !rules.life));
    }
    if (rules.on && !prey.him && mind.state == B_GO && !her.air && (her.h >> 4) - mind.h > 56 && bro.h - mind.h < 50 && hunting && !lad_safe()) prey.him = 1;
    if (rules.on && !prey.him && mind.state == B_GO && hunting && rules.life && rules.state == R_PLAY && !lad_safe() && housed(me, her.h >> 4) && !housed(bro.x >> 4, bro.h)) prey.him = 1;   // she is in the house, and he is alone outside
   // she is up out of its reach, so it goes for him
    if (besieged() && rules.life && rules.state == R_PLAY && mind.state < B_BURNT) { if (siege.on_her) siege.on_her--; if (mind.state == B_GO) prey.him = siege_prey(); }
    if (stable.camps && barn_side(me) != 1) stable.camps = 0;
    if (rules.fight == FIGHTING) prey.him = 0;                            // he is safe in the cave
    if (lad.inside == IN_THE_GATE) prey.him = 0;
    if (stabled() && rules.life) prey.him = 0;
    if (rules.life == 0 && waits_for_him()) prey.him = hunting = lad_blocked() != 0;   // it stands over her until he comes
    if (rules.state == R_LAST) prey.him = rules.falls != 0;               // the last blow: see journey.h
    prey.x = !prey.him ? me : lad.inside && !stabled() ? BARS : (WORD)(bro.x >> 4); prey.h = prey.him ? bro.h : her.h >> 4;
    if (rules.fight == FIGHTING && !prey.him && prey.h < 30 && prey.x > CAVE_LEFT + MOUTH && prey.x < CAVE_LEFT + CAVE_LONG - MOUTH) { hunting = 0; mind.guards = 1; prey.x = x < CAVE_LEFT + CAVE_LONG / 2 ? CAVE_LEFT - GUARDS : CAVE_LEFT + CAVE_LONG + GUARDS; } else mind.guards = 0;   // she is deep in the cave: it waits outside the end that is nearer to it
    const struct Box *in = rules.on && mind.state == B_GO && rules.state == R_PLAY && rules.life && !mind.arrives ? housed(prey.x, prey.h) : 0; if (in) { hunting = 0; prey.x = x < (in->x0 + in->x1) >> 1 ? in->x0 - WATCH - LURKS : in->x1 + WATCH + LURKS; if (stabled()) {
        WORD at = mind.x >> 4, up = mind.h > ground_at(at) + 60, to = up && stable.lurks < LURKS_FOR ? BACK_DOOR - 16 : me < BACK_DOOR - COMES_OUT ? BACK_DOOR + THROWS_IN : BACK_DOOR + STANDS_OFF; if (up && at >= to - 6) stable.lurks++; else if (!up) { stable.lurks = 0; if (at > BACK_DOOR) stable.camps++; }   // on the roof it waits right over the back door. If she doesn't come out, it goes down and throws under it
        prey.x = at < DOOR && !stable.knocked ? DOOR + WATCH : at < to - 6 ? to + WATCH : at > to + 6 ? to - WATCH : at; } }   // it can't get at them in the house, so it draws back from the door and waits
    if (!(t & 1)) { beast_thinks(prey.x, hunting); if (in && mind.state == B_GO && mind.step == 2 && !mind.held) mind.left = me < (WORD)(mind.x >> 4); }
    if (mind.state != B_GO && mind.state != B_CLAW) { const struct Box *b = in_thorns(mind.x >> 4, mind.h, 4); if (b) { cue(C_BRAMBLES); cut_bramble(b); } }   // it comes down in them, or runs off through them
    if (mind.x < PX(1) * 40L) mind.x = PX(1) * 40L; if (siege.state == S_WINDS && !mind.enters && mind.state != B_SKULL && mind.x > PX(1) * (LONG)GATE_LAST) mind.x = PX(1) * (LONG)GATE_LAST;   // no lunge or leap takes it out of the picture there
    foe.left = mind.left; mind.past_x[t & 3] = mind.x >> 4; mind.past_h[t & 3] = mind.h;
    if (mind.state == B_VANISH && mind.at > SKULL && mind.at <= NOTHING) mind.unseen |= 1; foe.ghost = mind.state == B_VANISH || mind.state == B_SKULL || mind.unseen & 4 ? 1 + (mind.unseen >> 2 & 1) : 0;   // nothing can hit it then. 2: there is nothing to see
    foe.x = (LONG)mind.past_x[(t + 2) & 3] << 4; foe.h = mind.past_h[(t + 2) & 3]; fog_step(t);
    { static UWORD bobs; if (mind.state != B_SKULL || mind.at <= SKULL_OUT) bobs = 0; else foe.h += part(bobs++) * 3 >> 4; }   // the skull floats up and down, once in 32 updates. The fog stays on the ground
}
