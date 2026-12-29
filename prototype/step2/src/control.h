// How the heroine moves and fights. Everything that sets the feel is in the list of settings below.
// Distances are in sixteenths of a pixel, times in updates (30 a second). Heights go up from the ground.
#define PX(n) ((WORD)((n) * 16))
enum {
    RUN_TOP = PX(4.25), RUN_GAIN = 9, RUN_STOP = 6, TURN = 12, BRACE = 10,   // running: top speed, and how fast it builds, fades and reverses, and how fast she stops to use a weapon
    AIR_GAIN = 12, AIR_FADE = 3,                                          // steering in the air
    JUMP = PX(7.7), RISE = 12, CUT = 30, HANG = 8, FALL = 17, FALL_TOP = PX(8),   // the pull downwards while rising, with the stick let go, near the top, and falling
    LATE_JUMP = 4, EARLY_JUMP = 4,                                        // a jump still counts this long after leaving a ledge, or this long before landing
    CRAWL = PX(1.25), SLIDE = PX(3.75), SLIDE_FADE = 1, SLIDE_END = PX(2), SLIDE_FROM = PX(2.75),
    AIM_HOLD = 4, DRAWN = 6, FULL = 20,                                   // charging: how long the aim stays once the stick is let go, the least that will shoot, and a full charge
    KEEP = 4, RECOVER = 8, BEND = 9,                                      // after letting go: how long the arrow stays on the string, how long she holds the pose, and how long the stick can turn the arrow
    ARROW = 38, ARROW_MORE = 39, ARROW_FALL = 2,                        // the arrow: its least speed, how much each update of charge adds (in sixteenths), and the pull downwards
    TAP = 5,                                                              // fire let go within this long is a tap, for the sickle. Any longer and she draws the bow
    STRIKE = 14, SWEPT = 6, REACH = 32, LUNGE = PX(3), GLIDE = 3,   // the sickle: how long a swipe takes, how much of that is the follow-through, its reach, the step into it, and how fast it slows her
    THORN_FAST = PX(1.25),                                                // pushing through brambles
    PARRY = 9, IN_TIME = 10, STICK_TIME = 6, TOO_SOON = 12,                                // the parry is a press of fire just before a blow lands: how long it takes, how long before the blow still counts, which is from when the beast's arm goes back, how long before a stick hits, and how long after that a new press doesn't, so hammering the button isn't a shield
    LEANS = 28, BREATH = 9,                                               // stopped by an obstacle: the least height she can lean on, and how long each of the 3 pictures of a breath lasts
    HURT = 14, SAFE = 30, THROWN = PX(3.5), TOSSED = PX(3), STEADY = 4,               // being hit: how long she can't act, how long nothing can hit her after that, how fast she is thrown back, how fast she goes up if she was in the air, and how fast she stops on the ground
    WHIRL = 11,                                                           // how long she takes to turn round at a run, for the pictures only
    HALF_WIDTH = 6, TALL = 44, LOW = 30, FLAT = 28,                       // her size standing, crouching and sliding
    CATCH = 14, ARMS = 50, SETTLE = 4, PULL = PX(10),                     // ledges: how near the edge must be, how far above her feet she can catch it, how long she hangs before she can climb or drop, and how fast she is drawn to the edge
    LEFT_END = 200, RIGHT_END = 31000
};
enum { STICK_RIGHT = 1, STICK_LEFT = 2, STICK_UP = 4, STICK_DOWN = 8, STICK_FIRE = 16, STICK_HIT = 32 };           // the last isn't on a joystick: something has hit her
enum { M_MOVE, M_CROUCH, M_SLIDE, M_CHARGE, M_SHOT, M_STRIKE, M_PARRY, M_LEDGE, M_HIT, M_HELP, M_DOWN };            // the last two: pulling her brother up, see brother.h, and fallen, see rules.h
enum { UP, RISING, LEVEL, FALLING, DOWN };                               // the order of the aiming poses
struct Shot { WORD x, y, vx, vy; UWORD life, bend, stuck, power; };              // x, y in pixels; the fractions are kept apart
static struct {
    LONG x; WORD h, vx, vy; UWORD left, mode, air, timer, charge, hold, flick, low, let_go, aim, kept, loosed, steer; UWORD late, early, was, landed, held, beaten; UWORD step, idle, frame, whirl; LONG edge; WORD top, base; UWORD unwinds, grip, safe, slashed, guard, stopped, braced, tumbles, knees, pushed;
} her;
static struct Shot shots[2]; static WORD shot_fx[2], shot_fy[2]; static UWORD shot_next, flash;
static struct Other { LONG x; WORD h; UWORD left, frame, walk, hurt, here, tough, ghost; } foe, bro;   // a moving target, and company. ghost: it isn't really there

static const UBYTE hang_frame[] = { 0, 1, 0, 2 }, heave[] = { 0, 1, 2, 1 };
static WORD toward(WORD v, WORD goal, WORD by) { if (v < goal) { v += by; return v > goal ? goal : v; } v -= by; return v < goal ? goal : v; }
static WORD ground_at(WORD x) {                                           // how high the ground is here. It is given at the edges of the columns, and straight in between
    const BYTE *p = rises + muluw(section_at((UWORD)x >> 8), SECTION_COLS + 1) + (x >> 4 & 15); WORD a = p[0], d = p[1] - a; return d ? a + ((WORD)mulsw(d, x & 15) >> 4) : a;
}
static void hit(WORD from); static UWORD parries(WORD from);
static WORD too_tall(const struct Box *b);                                // see village.h
static UWORD beside(const struct Box *b, WORD at) { return at + HALF_WIDTH > b->x0 && at - HALF_WIDTH < b->x1; }
INLINE UWORD hard(const struct Box *b) { return b->kind && b->kind != THORNS; }   // brambles only slow people down
static const struct Box *in_thorns(WORD at, WORD h, WORD far) {              // the brambles someone is in, or that are this near
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == THORNS && at > b->x0 - far && at < b->x1 + far && h < b->top - 8) return b;
    return 0;
}
static UWORD room(WORD tall) {                                            // could she be this tall here?
    WORD at = (WORD)(her.x >> 4), h = her.h >> 4;
    for (const struct Box *b = boxes; b != boxes_end; b++) if (hard(b) && beside(b, at) && h < b->top && h + tall > b->bottom) return 0;
    return 1;
}
static void stopped_by(const struct Box *b, WORD v) { WORD h = her.h >> 4; if (b->top - h >= LEANS && b->bottom - h < LEANS) her.stopped = v < 0 ? -v : v; }
static void against(WORD ahead, WORD tall) {                              // already touching something that way: she stays still, or her first step, less than a pixel, would look like a start
    WORD at = (WORD)(her.x >> 4), h = her.h >> 4;
    for (const struct Box *b = boxes; b != boxes_end; b++) if (hard(b) && !beside(b, at) && beside(b, at + ahead) && h < b->top && h + tall > b->bottom) { stopped_by(b, her.vx); her.vx = 0; return; }
}
// The beast is solid, to her and to her brother, unless it is running away. at, h, tall: someone's place and height. v: which way they are going. Gives how far they are moved out of it
enum { BODY = 22, BODY_TALL = 40, SHOVE = 3 };                            // how near its middle they can come, how much of its height is solid, and how fast someone already inside it is moved out: after a jump over it, for example
static UWORD beast_solid(void);
static UWORD shoved_all;                                                  // was that all the way out? If not, they may still get over it
static WORD shoved(WORD at, WORD h, WORD tall, WORD v) {
    WORD d = at - (WORD)(foe.x >> 4), in; if (d >= BODY || d <= -BODY || !beast_solid() || h >= foe.h + BODY_TALL || h + tall <= foe.h) return 0;
    in = BODY - (d < 0 ? -d : d); v = (v < 0 ? -v : v) + 15 >> 4; if (v < SHOVE) v = SHOVE; shoved_all = in <= v; if (!shoved_all) in = SHOVE; return d < 0 ? -in : in;
}
static void move(WORD tall) {                                             // moves her, and stops her at whatever is in the way
    WORD was = her.h >> 4; UWORD walks = !her.air && was == ground_at((WORD)(her.x >> 4)); if (rules.on && ((her.vx > 0 && (WORD)(her.x >> 4) > rules.to) || (her.vx < 0 && (WORD)(her.x >> 4) < rules.from))) her.vx = 0;
    if (in_thorns((WORD)(her.x >> 4), was, 2)) { if (her.vx > THORN_FAST) her.vx = THORN_FAST; else if (her.vx < -THORN_FAST) her.vx = -THORN_FAST; }
    her.x += her.vx;   // walks: on the ground itself, not on something. She doesn't leave her brother behind
    { WORD out = her.mode == M_DOWN ? 0 : shoved((WORD)(her.x >> 4), her.h >> 4, tall, her.vx); if (out) { if (shoved_all && (out < 0) == (her.vx > 0)) her.vx = 0; her.x += PX(1) * (LONG)out; } }
    if (her.x < PX(1) * (LONG)LEFT_END) { her.x = PX(1) * (LONG)LEFT_END; her.vx = 0; } if (her.x > PX(1) * (LONG)RIGHT_END) { her.x = PX(1) * (LONG)RIGHT_END; her.vx = 0; }
    WORD at = (WORD)(her.x >> 4); const struct Box *end = boxes_end;
    for (const struct Box *b = boxes; b != end; b++) if (hard(b) && beside(b, at) && was < b->top && was + tall > b->bottom) {
        WORD out = at < (b->x0 + b->x1) >> 1 ? b->x0 - HALF_WIDTH - at : b->x1 + HALF_WIDTH - at;
        her.x = ((her.x >> 4) + out) << 4; at += out; if ((out < 0) == (her.vx > 0)) { stopped_by(b, her.vx); her.vx = 0; }
    }
    WORD land = ground_at(at);
    if (!her.air) {                                                       // is there still something under her feet?
        if (walks || land >= was) { her.h = land << 4; return; }          // up and down the slopes
        UWORD on = 0; for (const struct Box *b = boxes; b != end; b++) if (b->kind != THORNS && !(her.tumbles && b->kind == LEDGE) && b->top == was && beside(b, at)) on = 1;
        if (!on) { her.air = 1; her.vy = 0; her.late = LATE_JUMP; }
        return;
    }
    her.h += her.vy; WORD now = her.h >> 4, stop = -1;
    if (her.vy <= 0) {
        if (now <= land) stop = land;
        for (const struct Box *b = boxes; b != end; b++) if (b->kind != THORNS && !(her.tumbles && b->kind == LEDGE) && was >= b->top && now <= b->top && b->top > stop && beside(b, at)) stop = b->top;
        if (stop >= 0) { her.h = stop << 4; her.air = 0; cue(C_LAND); her.landed = her.vy < -PX(5) ? 7 : 4; her.vy = 0; }
    } else if (now < land) her.h = land << 4;                             // jumping up a slope
    else for (const struct Box *b = boxes; b != end; b++) if (hard(b) && beside(b, at) && was + tall <= b->bottom && now + tall > b->bottom) { her.h = (b->bottom - tall) << 4; her.vy = 0; }
}

static void catch_ledge(WORD ahead) {                                     // in the air and pushing towards an edge that her hands can reach, she catches it
    WORD at = (WORD)(her.x >> 4), h = her.h >> 4;
    for (const struct Box *b = boxes; b != boxes_end; b++) {
        if (b->kind >= ROOTS) continue;                                   // nothing to hold on to
        WORD corner = ahead > 0 ? b->x0 : b->x1 - 1, off = ahead > 0 ? corner - at : at - corner; if (off < 0 || off > CATCH || h >= b->top || h < b->top - ARMS) continue;
        if (her.vy > PX(1) && (h > b->top - 32 || her.h + (LONG)her.vy * (her.vy - RISE) / (2 * RISE) >= PX(b->top))) continue;   // on the way up, only if this jump won't clear it
        LONG x = her.x; WORD y = her.h, clear; her.edge = (her.x >> 4) + corner - at; her.x = (her.edge + ahead * hero_path[HAULS][0]) << 4; her.h = b->top << 4; clear = room(TALL); her.x = x; her.h = y; if (!clear) continue;
        WORD by = (WORD)her.edge + ahead * hero_path[0][0], base = ground_at(by); for (const struct Box *q = boxes; q != boxes_end; q++) if (q->kind != THORNS && q->top <= h && q->top > base && beside(q, by)) base = q->top;   // what is under her, as there may be no room to hang at full length
        UWORD n = 0; while (n < HAULS - 1 && (hero_path[n][1] < h - b->top || b->top + hero_path[n][1] < base)) n++;   // the higher she is, the less there is to climb
        her.timer = n < 2 && b->top + hero_path[0][1] >= base ? 0 : n * HAUL_HOLD; her.top = b->top; her.base = base; her.grip = her.vx = her.vy = her.early = her.late = her.hold = her.whirl = her.landed = 0; her.left = ahead < 0; her.mode = M_LEDGE; return;
    }
}
static void climb(WORD ahead, UWORD up, UWORD down) {                     // hanging, and hauling herself up for as long as the stick is held up or towards the ledge. The other way lowers her again, and then she lets go
    if (her.left) ahead = -ahead;                                         // hero_path is where she is while she hangs, then in each pose, from the corner of the ledge
    if (her.grip < SETTLE) her.grip++;
    if (down || ahead < 0) {
        if (her.timer) { if (!--her.timer) her.grip = 0; if (her.top + hero_path[(her.timer + HAUL_HOLD - 1) / HAUL_HOLD][1] < her.base) { her.timer = 0; her.mode = M_MOVE; her.air = 1; her.x = (her.edge + (her.left ? -hero_path[0][0] : hero_path[0][0])) << 4; return; } }   // no room to hang from a low ledge, so she steps off
        else if (her.grip >= SETTLE) { her.mode = M_MOVE; her.air = 1; return; }
    } else if ((up || ahead > 0) && (her.timer || (her.grip >= SETTLE && (cue(C_EFFORT), 1))) && ++her.timer > HAUL_HOLD * HAULS) { her.timer = 0; her.mode = M_MOVE; her.air = her.held = her.low = her.idle = 0; her.x = (her.edge + (her.left ? -hero_path[HAULS][0] : hero_path[HAULS][0])) << 4; her.h = her.top << 4; return; }
    UWORD n = (her.timer + HAUL_HOLD - 1) / HAUL_HOLD; WORD d = ((her.edge + (her.left ? -hero_path[n][0] : hero_path[n][0])) << 4) - her.x;
    her.x += d > PULL ? PULL : d < -PULL ? -PULL : d; her.h = toward(her.h, (her.top + hero_path[n][1]) << 4, PULL);
}

static void shoot(void) {
    cue(C_LOOSE);
    static const BYTE way[5][2] = { { 0, 16 }, { 11, 11 }, { 16, 0 }, { 11, -11 }, { 0, -16 } };
    UWORD i = shot_next; shot_next ^= 1; struct Shot *s = &shots[i]; UWORD speed = ARROW + (her.charge * ARROW_MORE >> 4), f = her.frame; WORD x = hero_point[f][0];
    s->x = (her.x >> 4) + (her.left ? -x : x); s->y = (her.h >> 4) - hero_point[f][1]; shot_fx[i] = shot_fy[i] = 0;
    s->vx = (WORD)(way[her.aim][0] * speed) >> 4; if (her.left) s->vx = -s->vx; s->vy = (WORD)(way[her.aim][1] * speed) >> 4; s->life = 150; s->bend = BEND; s->stuck = 0; s->power = her.charge >= FULL ? FULL_ARROW : ANY_ARROW;
}
static UWORD pressing(void);
static void strike_beast(UWORD power) { foe.hurt = 1; foe_flash = FIGURE_FLASH; foe_warns = 0; if (pressing()) rules.stung++, power = 1; rules.nerve -= power; rules.hits++; }
static void blow_hits(UWORD power, UWORD sound, UWORD kind, WORD x, WORD h) {   // one of hers. Once a blow has hurt it, others glance off until it has answered
    if (rules.on && foe.tough) { cue(C_ARROW_WOOD); bursts(SPARKS, x, h); return; }
    cue(sound); bursts(kind, x, h); strike_beast(power);
}
enum { STICKS = 2 };
static struct Stick { WORD x, y, vx, vy, fy; UWORD life; } sticks[STICKS];
#include "village.h"
static void fly(UWORD stick) {                                            // the arrows, and the bend the stick gives them just after the shot
    for (UWORD i = 0; i < 2; i++) {
        struct Shot *s = &shots[i]; if (!s->life) continue; s->life--; if (s->stuck) continue;
        if (s->bend) {                                                    // it turns towards the stick, a sixteenth of its speed at a time, and keeps its speed
            s->bend--; WORD x = s->vx, y = s->vy, side = (stick & STICK_UP ? x : 0) - (stick & STICK_DOWN ? x : 0) - (stick & STICK_RIGHT ? y : 0) + (stick & STICK_LEFT ? y : 0);
            if (side > 24) { s->vx -= y >> 4; s->vy += x >> 4; } else if (side < -24) { s->vx += y >> 4; s->vy -= x >> 4; }
        }
        s->vy -= ARROW_FALL; WORD fx = shot_fx[i] + s->vx, fy = shot_fy[i] + s->vy; s->x += fx >> 4; s->y += fy >> 4; shot_fx[i] = fx & 15; shot_fy[i] = fy & 15;
        WORD far = s->x - (WORD)(her.x >> 4); if (far > 260 || far < -260 || s->y > 260) { s->life = 0; continue; }
        if (lamp_struck(s->x, s->y)) { s->life = 0; bursts(s->vx < 0 ? BITS_LEFT : BITS_RIGHT, s->x, s->y); continue; }
        if (s->y <= HIGHEST) { WORD g = ground_at(s->x); if (s->y <= g) { s->y = g; s->stuck = 1; cue(C_ARROW_WOOD); s->life = 24; continue; } }
        if (foe.here && !foe.ghost) { WORD d = s->x - (WORD)(foe.x >> 4); if (d > -30 && d < 30 && s->y < foe.h + 56 && s->y >= foe.h - 4) { s->life = 0; blow_hits(s->power, C_ARROW_HIT, s->vx < 0 ? BITS_RIGHT : BITS_LEFT, s->x, s->y + 6); continue; } }
        WORD at = s->x; for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind && at > b->x0 && at < b->x1 && s->y < b->top && s->y > b->bottom) { cue(C_ARROW_WOOD); s->stuck = 1; s->life = 24; break; }
    }
}
static UWORD shot_angle(const struct Shot *s) {                           // 0 to 15, from ahead and turning upwards
    WORD x = s->vx < 0 ? -s->vx : s->vx, y = s->vy < 0 ? -s->vy : s->vy; UWORD a = y * 5 < x ? 0 : y * 3 < x * 2 ? 1 : y * 2 < x * 3 ? 2 : y < x * 5 ? 3 : 4;
    if (s->vx < 0) a = 8 - a; return s->vy < 0 ? (16 - a) & 15 : a;
}

// ---- what the beast throws. Sticks (three shards of wood, drawn as one) are fast, and she can duck, jump or parry them. A whirl of leaves and thorns is big and slow, and can't be parried: she has to get up on something, or put rocks or her brother's torch in its way
enum { STICK_FAST = 7, STICK_HIGH = 41, STICK_LOW = 18, STICK_LIFE = 44, STICK_NEAR = 12, STICK_SLANT = 27 };   // in pixels: its speed, how high it aims above her feet, so ducking or a slide goes under it, and how high a low one does, which she has to parry or get over. How long it lasts, and how near it hits. STICK_SLANT: how fast it has to rise or fall to be drawn at a slant, in 16ths
enum { WHIRL_FAST = 3, WHIRL_HIGH = 46, WHIRL_LIFE = 130, WHIRL_NEAR = 17, WHIRL_FRONT = 14 };   // taller than she can jump. WHIRL_FRONT: how far ahead of its middle it breaks on something
static struct { WORD x, y, vx; UWORD life; } gale;
#ifdef BOT
static void wave_note(UWORD how);
#define WAVE_NOTE(how) wave_note(how)
#else
#define WAVE_NOTE(how)
#endif
static UWORD lad_meets(WORD from, WORD near, WORD low, WORD high);
static UWORD parries(WORD from);
static void whirl_starts(WORD x, UWORD left) { gale.x = x; gale.y = ground_at(x); gale.vx = left ? -WHIRL_FAST : WHIRL_FAST; gale.life = WHIRL_LIFE; rules.waves++; }
static void stick_starts(WORD x, WORD h, UWORD left, UWORD low) {
    struct Stick *s = sticks[0].life ? sticks + 1 : sticks; WORD d = (WORD)(her.x >> 4) - x, up = (her.h >> 4) + (low ? STICK_LOW : STICK_HIGH) - h; if (d < 0) d = -d;
    s->x = x; s->y = h; s->vx = left ? -STICK_FAST : STICK_FAST; s->vy = d > 16 ? (WORD)mulsw(up, STICK_FAST * 16) / d : 0; s->fy = 0; s->life = STICK_LIFE; rules.slashes++;
}
static void breaks(WORD x, WORD h, WORD vx) { bursts(vx < 0 ? BITS_RIGHT : BITS_LEFT, x, h); }   // into splinters
static void thrown_fly(void) {
    WORD me = her.x >> 4, h = her.h >> 4, tall = her.mode == M_SLIDE ? FLAT : her.mode == M_CROUCH ? LOW : TALL; UWORD open = her.mode != M_DOWN && !her.safe;
    if (gale.life) {
        gale.life--; WORD x = gale.x += gale.vx, y = gale.y = ground_at(x), front = x + (gale.vx < 0 ? -WHIRL_FRONT : WHIRL_FRONT), d = x - me;
        if (open && d < WHIRL_NEAR && d > -WHIRL_NEAR && h < y + WHIRL_HIGH - 4) { gale.life = 0; WAVE_NOTE(1); rules.drenched++; breaks(x, y + 26, gale.vx); hit(x - gale.vx * 6); }
        else if (lad_meets(x, 24, y, y + WHIRL_HIGH)) { gale.life = 0; WAVE_NOTE(2);
#ifdef BOT
            { extern volatile WORD whirl_log[8]; whirl_log[0]++; whirl_log[1] = rules.torch; whirl_log[2] = rules.updates; whirl_log[3] = rules.state; }
#endif
        }
        else for (const struct Box *q = boxes; q != boxes_end; q++) if (q->kind == SOLID && front > q->x0 && front < q->x1 && q->top > y + 8) { gale.life = 0; cue(C_BRAMBLES); breaks(front, y + 26, gale.vx); break; }   // it breaks on whatever is in its way, so it never gets into the cave
        if (x < view_x - 60 || x > view_x + 376) gale.life = 0;
    }
    for (struct Stick *s = sticks; s != sticks + STICKS; s++) {
        if (!s->life) continue; s->life--; WORD x = s->x += s->vx, y = s->fy + s->vy, d = x - me; s->y += y >> 4; s->fy = y & 15; y = s->y;
        if (y <= ground_at(x) + 3) s->life = 0;
        for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x > b->x0 && x < b->x1 && y < b->top && (y > b->bottom || b->x0 == CAVE_LEFT)) s->life = 0;   // nor does this
        if (!s->life) { cue(C_ARROW_WOOD); breaks(x, y, s->vx); continue; }
        if (lad_meets(x, 12, y - TALL, y)) { s->life = 0; continue; }
        if (!open || d >= STICK_NEAR || d <= -STICK_NEAR || y < h || y > h + tall) continue;
        s->life = 0; if (her.guard <= TOO_SOON + IN_TIME - STICK_TIME && her.guard > TOO_SOON) her.guard = TOO_SOON; if (parries(x - s->vx * 4)) breaks(x, y, s->vx); else hit(x - s->vx * 4);
    }
}
static void hit(WORD from) {                                              // from: where the blow comes from. She turns to face it and is thrown back, and loses her shot, her swing or her grip
    WORD away = (WORD)(her.x >> 4) < from ? -1 : 1; if (her.safe || her.mode == M_DOWN) return;
    cue(C_STUNNED); her_flash = HURT_FLASH; star_at((WORD)(her.x >> 4) - away * 10, (her.h >> 4) + 28); her.safe = HURT + SAFE; if (rules.on && rules.life && rules.state == R_PLAY && !--rules.life) her.tumbles = 1;   // the last blow: no branch holds her any more, so she falls out of the tree
    if (her.mode == M_LEDGE) { her.x = (her.edge + (her.left ? -hero_path[0][0] : hero_path[0][0])) << 4; her.air = 1; }   // off the ledge, on the side she was hanging from
    her.hold = her.early = her.late = her.landed = her.whirl = her.held = 0; her.left = away > 0; her.vx = away * THROWN;
    if (!her.air && (her.mode == M_CROUCH || her.mode == M_SLIDE) && !room(TALL)) { her.mode = M_CROUCH; her.low = 0; return; }   // no room to be thrown about in: she stays down, with her arms over her head
    if (her.air) her.vy = TOSSED;
    her.mode = M_HIT; her.timer = HURT + 1;
}
static UWORD parries(WORD from) {                                         // if fire was pressed just before a blow, she parries, whichever way the stick is
    if (!(her.guard > TOO_SOON && !her.air && !her.safe && her.mode != M_SLIDE && her.mode != M_LEDGE && room(TALL))) return 0;
    her.guard = her.hold = her.early = her.whirl = her.vx = 0; her.left = from < (WORD)(her.x >> 4); her.mode = M_PARRY; cue(C_PARRY); her.timer = PARRY + 1; flash = 3; { WORD x = (WORD)(her.x >> 4) + (her.left ? -20 : 20), h = (her.h >> 4) + 32; star_at(x, h); bursts(SPARKS, x, h); } return 1;
}
static void blow_lands(WORD from) { if (parries(from)) { if (foe.here) foe.hurt = 2; } else hit(from); }   // a blow from the beast. A parry does it no harm, but throws it off balance: see PARRY_REST
INLINE UWORD unseen(void) { return her.safe == SAFE - 1; }                 // a single flicker as she recovers, to hint that nothing can hit her for now
static void control(UWORD stick) {
    if (her.safe) her.safe--; if (her.pushed) her.pushed--; if (her.guard) her.guard--; her.stopped = 0;
    if (her.mode == M_DOWN && her.timer < 44 && (waits_for_him() || rules.state == R_LOST)) her.timer = 44;   // she can't get up yet, and lies there until the torch has been swung
    if (her.tumbles && her.mode == M_HIT && her.timer < 3) her.timer = 3;   // she falls all the way like that
    if (rules.on && !rules.life && her.mode != M_DOWN) { stick = 0; if (!her.air && (her.mode <= M_CROUCH || (her.mode == M_HIT && her.timer < HURT - 5))) { cue(C_FALLS); her.tumbles = 0; her.mode = M_DOWN; her.timer = DOWN_FOR; her.hold = her.early = her.landed = her.whirl = 0; rules.falls++; rules.most = UP_WITH; } }   // no hearts left: she falls
    if (stick & ~her.was & STICK_FIRE && !her.guard) her.guard = TOO_SOON + IN_TIME;
    if (stick & STICK_HIT) { blow_lands(foe.here ? foe.x >> 4 : (her.x >> 4) + (her.left ? -40 : 40)); stick &= ~STICK_HIT; }
    WORD ahead = (stick & STICK_RIGHT ? 1 : 0) - (stick & STICK_LEFT ? 1 : 0); UWORD up = stick & STICK_UP, down = stick & STICK_DOWN, fire = stick & STICK_FIRE;
    UWORD pressed = stick & ~her.was, busy = her.mode >= M_CHARGE; her.was = stick;
    if (pressed & STICK_UP && !busy && !her.hold) her.early = EARLY_JUMP + 1;
    if (her.early) her.early--; if (her.late) her.late--; if (her.landed) her.landed--; if (flash) flash--;

    if (her.mode == M_HELP) { if ((ahead && (ahead < 0) != her.left) || up) { her.mode = M_MOVE; busy = 0; } else { if (pressed & STICK_FIRE) her.mode = M_MOVE; fly(0); her.idle++; return; } }   // moving away from him, or fire: she lets go. That press does nothing else
    if (her.mode == M_LEDGE) {                                            // nothing else until she is up, or lets go
        if ((stick & 15) != her.loosed) her.steer = 1;
        climb(ahead, up, down); fly(her.steer ? stick : 0); her.idle++; her.frame = her.mode != M_LEDGE ? (her.air ? F_DROP : F_IDLE) : her.timer ? F_HAUL + (her.timer - 1) / HAUL_HOLD : F_HANG + hang_frame[her.idle >> 3 & 3]; return;
    }
    // ---- fire: a tap swings the sickle, a hold draws the bow
    if (pressed & STICK_FIRE && (!busy || (her.mode == M_SHOT && her.timer < 3) || (her.mode == M_STRIKE && her.timer <= SWEPT))) { her.hold = 1; her.flick = 0; }
    if (her.hold && stick & 15) her.flick = stick & 15;                   // where the stick was last pushed, so letting go of it and fire together still counts
    if (her.hold && (her.mode < M_CHARGE || her.mode == M_SHOT || (her.mode == M_STRIKE && her.timer <= SWEPT))) {
        if (fire && her.hold <= TAP) her.hold++;
        else if (her.mode >= M_SLIDE - 1 && her.mode <= M_SLIDE && !her.air && !room(TALL)) her.hold = 0;   // no room to stand up and use it
        else if (fire) { cue(C_DRAW); her.mode = M_CHARGE; her.charge = TAP; her.let_go = her.kept = her.hold = 0; her.aim = LEVEL; her.held = her.timer = 0; }
        else {
            WORD way = (her.flick & STICK_RIGHT ? 1 : 0) - (her.flick & STICK_LEFT ? 1 : 0); her.hold = her.held = 0; if (way) her.left = way < 0;
            cue(C_SWING); her.mode = M_STRIKE; her.timer = STRIKE + 1; her.beaten = her.slashed = 0;
            if (!her.air && (her.left ? her.vx > -LUNGE : her.vx < LUNGE)) her.vx = her.left ? -LUNGE : LUNGE;
        }
        busy = her.mode >= M_CHARGE;
    }
    if (her.mode == M_CHARGE) {
        if (ahead || up || down) her.timer = AIM_HOLD; else if (her.timer) her.timer--;
        if (!her.let_go && fire && (ahead || up || down || !her.timer)) {   // the stick only aims. Letting go of it and the button together keeps the aim
            if (ahead) her.left = ahead < 0;
            her.aim = up ? (ahead ? RISING : UP) : down ? (ahead ? FALLING : DOWN) : LEVEL; her.loosed = stick & 15;
        }
        if (!fire && !her.let_go) { her.let_go = 1; her.steer = 0; }
        if (her.charge < (her.let_go ? DRAWN : FULL) && ++her.charge == FULL) flash = 4;   // letting go early still finishes the shortest draw
        if (her.let_go && her.charge >= DRAWN && ++her.kept > KEEP) { shoot(); her.mode = M_SHOT; her.timer = RECOVER; }   // the arrow stays a moment, so the stick has time to move from the aim to the aftertouch
    } else if (her.mode >= M_SHOT && !--her.timer) { if (her.mode == M_DOWN) { rules.life = UP_WITH; her.safe = SAFE; rules.helped = 0; } her.mode = room(TALL) ? M_MOVE : M_CROUCH; busy = 0; }
    if (her.mode == M_STRIKE && her.timer > SWEPT && her.timer < STRIKE - 2 && !her.beaten && foe.here && !foe.ghost) {
        WORD d = (WORD)(foe.x >> 4) - (WORD)(her.x >> 4); if (her.left) d = -d; if (d > -16 && d < REACH + 30 && her.h < PX(foe.h + 70) && her.h > PX(foe.h - 40)) { her.beaten = 1; blow_hits(SWIPE, C_SICKLE_HIT, her.left ? BITS_RIGHT : BITS_LEFT, (WORD)(foe.x >> 4) + (her.left ? 8 : -8), foe.h + 46); }
    }
    if (her.mode == M_STRIKE && her.timer > SWEPT && her.timer < STRIKE - 2 && !her.slashed) for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == THORNS) {   // brambles: one swipe clears them
        WORD at = (WORD)(her.x >> 4), h = her.h >> 4, d = her.left ? at - b->x1 : b->x0 - at; if (d > -40 && d < REACH && h < b->top + 16 && h + TALL > b->bottom) { her.slashed = 1; cue(C_BRAMBLES); cut_bramble(b); break; }
    }

    // ---- moving
    busy = her.mode >= M_CHARGE; WORD tall = TALL, speed = her.vx < 0 ? -her.vx : her.vx;
    if (her.hold && !her.air && her.mode == M_MOVE) { down = 0; if (speed < PX(1)) ahead = 0; }   // she waits to see whether it's a tap or a hold
    if (her.air) {
        if (her.mode < M_CHARGE) her.mode = M_MOVE;
        if (!busy) {
            if (ahead) { if (speed <= RUN_TOP || (her.vx < 0) != (ahead < 0)) her.vx = toward(her.vx, ahead * RUN_TOP, AIR_GAIN); her.left = ahead < 0; } else her.vx = toward(her.vx, 0, AIR_FADE);
            if (!up) her.held = 0;                                        // letting go of the stick cuts the jump short
        }
        WORD v = her.vy; her.vy -= v > PX(1.5) ? (her.held || busy ? RISE : CUT) : v > -PX(1.5) ? HANG : FALL; if (her.vy < -FALL_TOP) her.vy = -FALL_TOP;
    } else if (busy) { if (her.mode == M_DOWN) tall = LOW; her.vx = toward(her.vx, 0, her.mode == M_STRIKE ? GLIDE : her.mode == M_HIT ? STEADY : BRACE); }
    else {
        if (her.mode == M_SLIDE) {
            her.vx = toward(her.vx, 0, SLIDE_FADE); speed = her.vx < 0 ? -her.vx : her.vx;
            if (speed < SLIDE_END || (!down && speed < RUN_TOP && room(TALL))) her.mode = down || !room(TALL) ? M_CROUCH : M_MOVE;
        } else if (down || (her.mode == M_CROUCH && !room(TALL))) {
            if (her.mode == M_MOVE && speed >= SLIDE_FROM) { her.mode = M_SLIDE; her.vx = toward(0, her.vx, SLIDE); her.left = her.vx < 0;   // never faster than she was running
                }
            else { her.mode = M_CROUCH; her.vx = toward(her.vx, ahead * CRAWL, RUN_STOP); if (her.pushed && (her.vx > CRAWL || her.vx < -CRAWL)) her.low = 0; else if (her.vx) { if (her.low < 3) her.low++; } else if (her.low) her.low--; if (ahead && !her.pushed) her.left = ahead < 0; }
        } else {
            her.mode = M_MOVE; her.low = 0;
            if (!ahead) her.vx = toward(her.vx, 0, RUN_STOP);
            else her.vx = toward(her.vx, ahead * RUN_TOP, her.vx && (her.vx < 0) != (ahead < 0) ? TURN : speed > RUN_TOP ? SLIDE_FADE : RUN_GAIN);
            if (ahead) {                                                  // she faces the new way at once, and slides to a stop with her back to where she was going
                if (her.left != (ahead < 0) && speed > PX(1)) her.whirl = WHIRL;
                her.left = ahead < 0;
            }
        }
        tall = her.mode == M_SLIDE ? FLAT : her.mode == M_CROUCH ? LOW : TALL;
    }
    if (her.early && !busy && (!her.air || her.late) && room(TALL)) { cue(C_JUMP); her.vy = JUMP; her.air = 1; her.late = her.early = 0; her.held = up != 0; her.mode = M_MOVE; tall = TALL; }
    if ((stick & 15) != her.loosed) her.steer = 1;                                // a stick still held where she aimed leaves the arrow alone
    if (ahead && !busy && !her.air) against(ahead, tall);
    move(tall); if (her.air && her.mode == M_MOVE && ahead && !down) catch_ledge(ahead);
    fly(her.mode == M_CHARGE || !her.steer ? 0 : stick);

    if (!her.stopped || her.air || her.mode != M_MOVE) her.braced = 0; else if (++her.braced > BREATH * 3) her.braced = 1;

    // ---- which picture
    if (her.whirl && (--her.whirl == 0 || !ahead || her.air || her.mode != M_MOVE)) her.whirl = 0;
    speed = her.vx < 0 ? -her.vx : her.vx; her.step = (UWORD)(her.step + speed) % (UWORD)(84 * PX(4)); her.idle++; UWORD f;
    if (her.mode == M_LEDGE) f = her.timer ? F_HAUL + (her.timer - 1) / HAUL_HOLD : F_HANG;
    else if (her.mode == M_CHARGE) {
        f = her.air ? F_AIR_BOW_UP + her.aim * 2 : F_BOW_UP + her.aim * 3 + (her.charge > 11);
    } else if (her.mode == M_SHOT) f = her.air ? F_AIR_BOW_UP + her.aim * 2 + 1 : F_BOW_UP + her.aim * 3 + 2;
    else if (her.mode == M_STRIKE) { UWORD n = her.timer; if (her.air) f = F_AIR_SICKLE + (n > STRIKE - 2 ? 0 : n > STRIKE - 3 ? 1 : n > STRIKE - 5 ? 2 : n > SWEPT ? 3 : 4); else { f = F_SICKLE_LEVEL + (n > STRIKE - 2 ? 0 : n > STRIKE - 3 ? 1 : n > STRIKE - 5 ? 2 : n > SWEPT ? 3 : n > SWEPT - 3 ? 4 : 5); her.unwinds = 8; } }
    else if (her.mode == M_HIT) { UWORD n = her.timer; f = her.air ? F_AIR_HIT + (n < HURT - 2) : F_HIT + (n > HURT - 3 ? 0 : n > 7 ? 1 : n > 4 ? 2 : 3); }
    else if (her.mode == M_DOWN) {                                        // off her feet, onto her back, and she lies there, breathing. Up on an elbow once it is gone
        UWORD n = DOWN_FOR - her.timer, stays = waits_for_him() || rules.state != R_PLAY;
        f = n < 4 ? F_FALL : n < 7 ? F_FALL + 1 : stays || her.timer >= 24 ? F_FALL + 2 + heave[her.idle >> 3 & 3] : her.timer >= 9 ? F_FALL + 5 : F_LOWER;
    }
    else if (her.mode == M_PARRY) f = F_PARRY + (her.timer < PARRY - 2) + (her.timer < PARRY - 5);
    else if (her.air) f = her.vy > PX(5) ? F_LEAP : her.vy > PX(1.5) ? F_LEAP + 1 : her.vy > -PX(2) ? (her.idle = 0, F_APEX + (her.vy < -PX(1))) : F_DROP + (her.idle / 3 & 3);
    else if (her.mode == M_SLIDE) {                                 // she bends, lands on her knees, leans right back, comes up as she slows, and bends again to get up, unless there is no room
        UWORD n = her.knees < 99 ? ++her.knees : 99; f = n < 3 ? F_BEND : speed < SLIDE_END + 5 && room(TALL) ? F_BEND : n < 8 ? F_SLIDE : speed > PX(2.9) ? F_SLIDE + 1 : F_SLIDE + 2;
    }
    else if (her.mode == M_CROUCH) f = her.low > 2 ? F_CRAWL + (her.step >> 5) % 12 : her.low ? F_LOWER : F_CROUCH + (her.idle >> 3 & 3);
    else {
        if (her.braced) { f = F_BRACE + (her.braced - 1) / BREATH; her.whirl = 0; }   // she rests against it, and doesn't push
        else if (her.unwinds && !ahead) f = F_SICKLE_LEVEL + (--her.unwinds > 3 ? 6 : 7);   // the swipe is over, and she turns back from it. For the pictures only: she can do anything meanwhile
        else if (her.landed && !ahead) f = F_LAND + (her.landed < 5) + (her.landed < 3);
        else if (her.whirl) f = F_TURN + (WHIRL - 1 - her.whirl) / 2;      // her hair whips over from one side to the other
        else if (!ahead && speed) f = speed > PX(2.5) ? F_TURN + 1 : speed > PX(1) ? F_TURN + 2 : F_SKID;
        else if (speed) { f = F_RUN + (her.step >> 6) % 14; }   // 14 poses, one for every 4 pixels: at full speed that is a new one every update
        else f = F_IDLE + (her.idle >> 3 & 7);
        if (f > F_IDLE + 7) her.idle = 0;                                // she always starts to stand from the same pose
    }
    if (her.mode != M_SLIDE) her.knees = 0;
    if (her.air || ahead || her.mode != M_STRIKE && her.mode != M_MOVE) her.unwinds = 0;
    her.frame = f;
}

// ---- the demo: every move in turn. Each line is a number of updates and where the stick is
#define R STICK_RIGHT
#define L STICK_LEFT
#define U STICK_UP
#define D STICK_DOWN
#define B STICK_FIRE
#define H STICK_HIT
static const UBYTE forest_demo[][2] = {
    // a fallen trunk: run, turn back and stop, up against the trunk, a hop, a full jump, then over the trunk
    { 30, 0 }, { 14, L }, { 12, R }, { 20, 0 }, { 48, R }, { 14, 0 }, { 13, L }, { 4, R }, { 24, 0 }, { 3, U }, { 24, 0 }, { 14, U }, { 20, 0 }, { 8, R | U }, { 18, R },
    // on top of it, back to the edge to pull her brother up: down, and the rest goes by itself
    { 7, 0 }, { 9, L }, { 22, 0 }, { 10, D }, { 47, 0 }, { 7, R }, { 12, 0 }, { 8, R }, { 14, R | U }, { 16, R },
    // brambles: they slow her down until she has cut them
    { 14, D }, { 24, R }, { 14, 0 }, { 3, B | R }, { 24, 0 }, { 3, B | R }, { 24, 0 },
    // up a slope, for the bow: all round, the arrow bent in flight, a shot from a jump
    { 60, R }, { 20, 0 }, { 22, B }, { 18, 0 }, { 2, B }, { 20, B | R | U }, { 18, 0 }, { 2, B }, { 20, B | U }, { 18, 0 }, { 22, B | L }, { 18, 0 }, { 22, B | R }, { 18, U }, { 20, 0 },
    { 6, R | U }, { 12, B | R }, { 20, R },
    // a hollow log to slide through, and to shelter in
    { 38, R }, { 34, R | D }, { 24, D }, { 34, R | D },
    // rocks: up onto the top one, for the sickle: across, two parries, and a hit on the ground and in the air
    { 18, R }, { 14, R | U }, { 12, R }, { 14, R | U }, { 11, L }, { 4, R }, { 20, 0 },
    { 3, B }, { 26, 0 }, { 3, B | R }, { 26, 0 }, { 3, B }, { 1, 0 }, { 1, H }, { 18, 0 }, { 3, B }, { 1, 0 }, { 1, H }, { 18, 0 },
    { 1, H }, { 40, 0 }, { 8, L | U }, { 1, H }, { 40, 0 },
    // and on at a run, over everything, to where the demo starts again
    { 42, R }, { 14, R | U }, { 69, R }, { 14, R | U }, { 47, R }, { 14, R | U }, { 12, R }, { 14, R | U },
    // brambles again: she waits in them for the others, then cuts them
    { 24, R }, { 100, 0 }, { 3, B | R }, { 22, 0 }, { 63, R }, { 14, R | U }, { 27, R }, { 14, R | U }, { 28, R }, { 14, R | U }, { 22, R }, { 14, R | U }, { 39, R }, { 6, 0 },
};
// The village: through its five sections, and then the same again. Each step lasts until she passes a place, counted from the first section, or for a number of updates
static const struct { WORD to; UBYTE n, stick; } village_demo[] = {
    { 0, 24, 0 }, { 186, 0, R }, { 0, 12, R | U }, { 238, 0, R }, { 0, 14, R | U }, { 354, 0, R }, { 0, 14, R | U }, { 0, 30, U }, { 470, 0, R }, { 0, 16, 0 },   // the rick, the shed, and the roof of the house
    { 0, 22, B | R }, { 0, 14, 0 }, { 650, 0, R }, { 0, 8, 0 }, { 0, 20, B | R }, { 0, 20, 0 },                                   // an arrow from the roof, and one in the street
    { 0, 3, B | L }, { 0, 18, 0 }, { 0, 3, B | L }, { 0, 20, 0 }, { 0, 3, B | L }, { 0, 20, 0 }, { 0, 3, B | L }, { 0, 16, 0 },   // the sickle
    { 920, 0, R }, { 0, 12, R | U }, { 1013, 0, R }, { 0, 14, R | U }, { 0, 34, U }, { 1106, 0, R }, { 0, 14, R | U }, { 1360, 0, R },    // up from the other rick, and over the hole in the roof
    { 0, 12, 0 }, { 0, 22, B | L }, { 0, 255, 0 }, { 0, 255, 0 }, { 0, 255, 0 }
};
#undef R
#undef L
#undef U
#undef D
#undef B
#undef H
static const UWORD demo_times[STAGES][3] = { { 1895, 1045, 380 }, { 640, 250, 200 } };   // how long it all takes, when the beast comes close, and how long it stays away at first
#define DEMO demo_times[stage][0]
#define DEMO_NEAR demo_times[stage][1]
#define DEMO_ALONE demo_times[stage][2]
static UWORD demo_stick(UWORD t) {
    if (cfg.demo > 1) { static UWORD seed, now; if (!t) seed = cfg.demo; if (!(t & 7)) { seed = seed * 25173 + 13849; now = seed >> 8 & 31; return seed >> 13 ? now : now | STICK_HIT; } return now; }   // test scripts: anything at all
    static UWORD at, n; static WORD from; if (!(t % DEMO)) { at = n = 0; from = START * 256 + t / DEMO * 1280; }
    if (stage == FOREST) { if (at < sizeof forest_demo / 2 && n >= forest_demo[at][0]) { at++; n = 0; } n++; return at < sizeof forest_demo / 2 ? forest_demo[at][1] : 0; }
    if (village_demo[at].to ? (WORD)(her.x >> 4) - from >= village_demo[at].to : n >= village_demo[at].n) { at++; n = 0; } n++; return village_demo[at].stick;
}

static void stable_step(void);
#include "beast.h"
#include "siege.h"
#include "brother.h"
static void others(UWORD t) { thrown_fly(); if (stage == VILLAGE) { lamp_falls(); siege_step(); stable_step(); } beast_moves(t, !cfg.demo || t % DEMO >= DEMO_NEAR); brother_moves(t); }   // in the demo the beast only watches at first
