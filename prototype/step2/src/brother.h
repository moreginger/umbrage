// Her brother: he limps after her, walks low through tunnels, and waits at the foot of what he can't climb until she pulls him up.
// Like the beast, he has a new picture every second update, on the updates in between, and it is on show two updates later: bro.x and bro.h lag behind lad.x and lad.h by the same two.
enum {
    BESIDE = 40, LEAD = 64, TORCH_REACH = 38, START_AFTER = 14, STOP_AT = 4,                           // how far from her he likes to be, how far ahead of her he goes when the beast is behind her, and how far out of place he has to be before he sets off, and stops
    FOOT = 8, HEADROOM = 24,                                              // from an edge: where he waits. Less room than this under something, and he can't get through
    TUMBLE = PX(1.6), HARD = 14,                                          // walking off an edge: how fast he goes on, and from what height he doesn't stay on his feet
    ASK = 6, NEAR_EDGE = 28, DRAG = 9, LET_GO = 5,                        // the pull-up: how long down has to be held, how near the edge she has to be, how far he moves in each picture at most, and the pose from which he manages by himself
    STANDS = 26, WARDS = 125,                                              // when she has fallen: how far from her he stands, on the beast's side, and how near the beast has to be for the torch to drive it off from there
    HIDE_FROM = 170,                                                      // how far from where he hides he sets off for it
    HANGS_BACK = 10, HANGS_LONG = 36, HANGS_MOST = 54,                                     // when she has fallen: how long he hangs back, how long at most if the beast hasn't got to her, and how long if it isn't near enough to be hit
    KEEPS_OFF = 150, GIVES_WAY = 200,                                     // with the beast about he walks no nearer to it than this. Out of the picture he doesn't walk towards it at all, and if it is nearer than the second he goes on ahead
    MEETS = 62,                                                           // how near the beast has to be for the torch to be seen to hit it
    SWINGS = 6,                                                           // how many pictures the swing of the torch lasts
    HELPS = 75, HELPED = 60,                                              // how far off the beast has to be for him to simply help her up, and how long it leaves them alone then
    KNOCKED = 130                                                         // after a blow, how long the beast leaves him alone
};
static UWORD lad_hidden(void) { WORD x = lad.x >> 4, in = doomed() ? 14 : -2; return rules.on && stage == FOREST && x > CAVE_LEFT + in && x < CAVE_LEFT + CAVE_LONG - in && lad.h < 40; }   // in the cave: the beast is too big for it. But it can reach into the mouth when he comes out to her without a light
static UWORD lad_safe(void) { return lad.safe || lad_hidden() || stable.state == ST_SHUTS || (stabled() && lad.inside); }
static UWORD lad_blocked(void) { return lad.blocked; }
static void lad_starts(LONG x) { memset(&lad, 0, sizeof lad); lad.x = x; lad.h = floor_under(x >> 4, 127); for (UWORD i = 0; i < 4; i++) { lad.past_x[i] = x >> 4; lad.past_h[i] = lad.h; } bro.x = x; bro.h = lad.h; bro.frame = RF_IDLE; }
static void lad_falls(WORD along) { lad.state = R_FALL; lad.along = along; lad.rise = 0; lad.from = lad.h; lad.waits = 0; }
static void torch_strikes(WORD at) { WORD d = at - (WORD)(lad.x >> 4); lad.struck = d < MEETS && d > -MEETS; lad.swats = 0; cue(C_WARDS); rules.torch--; rules.flare = FLARE; lad.safe = KNOCKED; lad.left = at < (WORD)(lad.x >> 4); lad.shaken = lad.state == R_GO ? SHAKEN : SHAKEN - SWINGS * 2 - 2; }   // shaken: he swings it first, and then holds it out
static void lad_drops(UWORD thrown) { lad.state = R_DOWN; lad.at = thrown ? 0 : down_ends[DOWN_LANDS - 1]; lad.thrown = thrown; }   // he falls on his back. thrown: by a blow, which knocks him away from it
static void lad_flashes(WORD from) { lad_flash = FIGURE_FLASH + 1; if (!rules.on || !rules.torch) bursts(SPARKS, (WORD)(lad.x >> 4) + (from < (WORD)(lad.x >> 4) ? -14 : 14), lad.h + 34); }   // with the torch he strikes back, and that has its own sparks
static void lad_hit(WORD from) {                                          // a blow from the beast: it knocks him off his feet, and she loses her hold on him
    if (rules.on && rules.state != R_LOST) {
        if (rules.state == R_PLAY) {
            if (lad.inside) { cue(C_PARRY); bursts(SPARKS, BARS - 12, ground_at(BARS) + 34); return; }   // it only gets at the bars
            if (lad_safe()) return; lad_flashes(from);
#ifdef BOT
            { extern volatile WORD scare_log[8][6]; WORD *q = (WORD *)scare_log[rules.scares & 7]; q[0] = rules.updates; q[1] = lad.x >> 4; q[2] = lad.state * 10 + lad.waits; q[3] = mind.state; q[4] = (her.x >> 4) - (lad.x >> 4); q[5] = her.mode; }
#endif
#ifdef BOT
            if (came_n && !came[(came_n - 1) & 31][7]) came[(came_n - 1) & 31][7] = rules.updates;
#endif
            mind.scared = 1; rules.scares++; if (rules.torch) { torch_strikes(from); if (lad.state == R_PULL) lad_falls(0); return; }   // he strikes back with the torch, and it burns lower
            cue(C_STRUCK); mind.scared = 0; rules.state = R_LOST; rules.time = 0;
        }
        if (lad.state == R_PULL) lad.state = R_GO; lad.left = from < (WORD)(lad.x >> 4); lad_drops(1); return;
    }
    if (lad.safe) return; cue(C_STRUCK); lad_flashes(from); lad.safe = KNOCKED; lad.left = from < (WORD)(lad.x >> 4) ? 1 : 0;
    if (lad.state == R_PULL) lad_falls(0); else if (lad.state == R_GO) { lad_drops(1); lad.waits = 0; }
}
#ifdef BOT
static void wave_note(UWORD how) {
    if (!how) wave_n++; volatile WORD *q = (volatile WORD *)wave_log[wave_n < 12 ? wave_n : 11]; WORD x = (WORD)(her.x >> 4) - CAVE * 256; if (!how) { q[0] = rules.fought; q[1] = x; q[2] = her.h >> 4; q[3] = her.mode; q[4] = rules.torch; q[5] = 0; } else { q[5] = how; q[6] = x; q[7] = her.h >> 4; }
}
#endif
static UWORD lad_meets(WORD from, WORD near, WORD low, WORD high) {        // something the beast threw gets to him: his torch stops it, at no cost. Without one it is the end, unless he is in the cave
    WORD d = from - (WORD)(lad.x >> 4); if (d > near || d < -near || lad.h >= high || lad.h < low || lad.inside || lad_hidden()) return 0;
    if (!rules.torch && rules.on) { lad_hit(from); return 1; } cue(C_WARDS); rules.flare = FLARE; if (lad.shaken || lad.state != R_GO) bursts(SPARKS, from, lad.h + 28); if (!lad.shaken) { lad.left = from < (WORD)(lad.x >> 4); if (lad.state == R_GO) { lad.shaken = SHAKEN; lad.swats = lad.struck = 1; } }   // one swing of it, and he goes on
    return 1;
}
static const BYTE *pull_at(void) { return pull_path[lad.low && lad.n == 2 ? PULLS : lad.n]; }
static UWORD under_something(WORD x, WORD h) {                            // is there something low over him here, that he has to crouch for?
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x > b->x0 - 14 && x < b->x1 + 14 && b->bottom >= h + HEADROOM && b->bottom < h + TALL) return 1;
    return 0;
}
#include "stable.h"
static WORD keeps_off(WORD x, WORD to) {                                  // how far he goes, of the way he wants to, with the beast about. On the road to the tower and in the long fights it is all arranged differently
    if (!rules.on || rules.state != R_PLAY || !rules.life || rules.gone || mind.scared || mind.state >= B_BURNT || pressing() || besieged()) return to;
    WORD d = (WORD)(foe.x >> 4) - x, far = d < 0 ? -d : d; UWORD unseen = x < view_x - 12 || x > view_x + 324;
    if (unseen && d < 0 && to < GIVES_WAY - far && x - (WORD)(her.x >> 4) < LEASH - 30) return GIVES_WAY - far;   // only on ahead, and not so far that it holds her back
    return (to < 0) == (d < 0) && (unseen || far < KEEPS_OFF) ? 0 : to;
}
static void lad_thinks(void) {                                            // every second update
    if (stage == VILLAGE && (lad_stables() || (siege.state != S_BEFORE && lad_within()))) return;
    WORD x = lad.x >> 4, me = her.x >> 4, up = (her.h >> 4) - lad.h;
    switch (lad.state) {
    case R_GO: {
        WORD beast = (WORD)(foe.x >> 4) - me, side = foe.here ? (beast < 0 ? -1 : 1) : her.left ? -1 : 1, to = me - side * (rules.on && side < 0 ? LEAD : BESIDE) - x, dir = to < 0 ? -1 : 1; const struct Box *wall = 0;
        if (up > 20) {                                                    // she is up on something: he comes to the foot of it
            to = me - x; dir = to < 0 ? -1 : 1; if (to > -24 && to < 24) for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top == lad.h + up && beside(b, me)) { dir = x < (b->x0 + b->x1) >> 1 ? 1 : -1; to = dir * BESIDE; break; }
            if (rules.on && dir < 0) { to = me + LEAD - x; if (to < 0) to = 0; dir = 1; }   // never back up the way he came: on to the next thing
        }
        UWORD back = waits_for_him(), late = back && rules.lies > LIES_LONG; if (!back) lad.blocked = 0;
        if (back) {                                                       // she has fallen: he steps in between her and the beast, and wards it off with the torch, if it still burns. If not, it takes him
            WORD d = (WORD)(foe.x >> 4) - x, rise = foe.h - lad.h, spot = me + (d + x > me ? STANDS : -STANDS), high = rules.fight == FIGHTING || late ? 115 : 30, near, past; if (stage == FOREST && spot > CAVE_LEFT - 12 && spot < CAVE_LEFT + CAVE_LONG + 12) spot = me < CAVE_LEFT + CAVE_LONG / 2 ? CAVE_LEFT - 12 : CAVE_LEFT + CAVE_LONG + 12; spot -= x; near = spot < 5 && spot > -5 && up < high && up > -30; past = d + x > me ? x - me : me - x;
            if ((near || (me - x < 34 && x - me < 34 && up < 30 && up > -30)) && !mind.over && (d > HELPS || d < -HELPS)) { rules.helped = 1; lad.blocked = 0; lad.safe = HELPED; lad.left = me < x; if (her.timer > 30) her.timer = 30; bro.frame = RF_LOW; to = 0; back = 0; lad.waits = 0; break; }   // the beast hasn't got to her: he helps her up, and that costs nothing
            if (late || (!rules.torch && !lad_hidden() && (near || (d < BODY + 14 && d > -BODY - 14 && rise < 40 && rise > -40)))) { lad.blocked = 1; if (!rules.torch) lad.safe = 0; }   // now it comes for him
            if (lad.blocked && !rules.torch && !lad_hidden()) near = 1;
            UWORD waits = mind.over ? mind.over == 1 : rules.lies < (d < MEETS && d > -MEETS ? HANGS_LONG : HANGS_MOST); if (waits) lad.blocked = 0;   // he sets off almost at once, and strikes as soon as he is there
            if (rules.lies < HANGS_BACK && !mind.over) near = 1;
            to = near ? 0 : spot; dir = to ? (to < 0 ? -1 : 1) : d < 0 ? -1 : 1; if (near) lad.left = d < 0;
            if (rules.torch && (near ? rules.lies >= HANGS_BACK && d < WARDS && d > -WARDS : (past > STANDS - 12 || ((past > -8 || (d + x - me < BODY && d + x - me > -BODY)) && d < BODY + 8 && d > -BODY - 8)) && d < TORCH_REACH && d > -TORCH_REACH) && rise < high + 20 && rise > -40) {   // past: how far he is on the beast's side of her. If it stands right by her, he can't get past it, so he strikes from where he is
                mind.scared = 1; rules.scares++; rules.saves++; torch_strikes(foe.x >> 4); }
        }
        UWORD hides = !back && rules.on && rules.state == R_PLAY && rules.life && rules.fight != WON && x > HIDES - HIDE_FROM; if (hides) { to = HIDES - x; dir = to < 0 ? -1 : 1; }   // into the cave until the fight is over
        if (hides && rules.fight == FIGHTING && rules.torch && !lad_hidden() && !lad.shaken && !rules.gone && !mind.scared && mind.state < B_BURNT && !mind.back) { WORD d = (WORD)(foe.x >> 4) - x, rise = foe.h - lad.h; if (d * dir > 0 && d < TORCH_REACH && d > -TORCH_REACH && rise < 40 && rise > -40) { mind.scared = 1; rules.scares++; torch_strikes(foe.x >> 4); } }   // on his way back to the cave, he runs into it
        if (!back && !hides) { WORD went = to; to = keeps_off(x, to); if (to != went && to) dir = 1; }
        UWORD winds = !back && winds_gate(x); if (winds) { to = GAP - x; dir = to < 0 ? -1 : 1; if (to * dir > STOP_AT) lad.going = 1; }
        for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > lad.h + 4 && b->bottom < lad.h + HEADROOM) {
            WORD gap = dir > 0 ? b->x0 - x : x - b->x1; if (gap > -6 && gap <= FOOT) { wall = b; break; }
        }
        if (back) { if (wall) { lad.blocked = 1; wall = 0; to = 0; } }     // he can't get to her, so the beast comes for him
        else if (rules.on && dir < 0 && (wall || floor_under(x - 6, lad.h + 6) < lad.h - HARD)) { wall = 0; to = 0; }   // he doesn't climb, or drop, back towards the start
        if (rules.state == R_LAST || (rules.left && !back)) { wall = 0; to = 0; }   // at the shrine he stays where he is, and also if he has been left behind
        if (rules.on && rules.state == R_PLAY && !rules.life && !back && (rules.gone || rules.helped || mind.state >= B_BURNT) && me - x < 60 && x - me < 60) { wall = 0; to = 0; }   // he stays with her until she is up
        lad.waits = 0; if (lad.shaken) { lad.shaken = lad.shaken > 2 ? lad.shaken - 2 : 0; to = 0; if (lad.swats && lad.shaken < SHAKEN - SWINGS * 2) lad.shaken = 0; if (!lad.shaken) lad.swats = 0; }
        if (wall && wall->bottom == BARRED) { wall = 0; to = 0; }              // a building across the way is too high to pull him over: he waits at the door for her to open it
        if (wall && wall->top > too_tall(wall)) { wall = 0; to = 0; }
        if (wall) { lad.edge = dir > 0 ? wall->x0 : wall->x1; lad.top = wall->top; lad.dir = dir; if (up > 20 || to * dir > FOOT) lad.waits = 1; to = 0; }
        WORD off = to * dir; if (off > START_AFTER) lad.going = 1; else if (off < STOP_AT) lad.going = 0;
        UWORD low = under_something(x, lad.h) || (winds && to < 20 && to > -20); if (lad.going && floor_under(x + dir * 6, lad.h + 6) < lad.h - HARD && up > -4 && !back && (me - x) * dir < 8) lad.going = 0;   // he only goes over an edge if she is that way, or down there
        if (lad.going && in_thorns(x, lad.h, 6) && (lad.slow ^= 1)) break;   // brambles: at half his pace
        if (lad.going) {
            { WORD d = x - (WORD)(foe.x >> 4), n = d + dir * 3; if (beast_solid() && (d >= BODY || d <= -BODY) && n < BODY && n > -BODY && lad.h < foe.h + BODY_TALL && lad.h + TALL > foe.h) { lad.step = 0; lad.left = dir < 0; bro.frame = rules.torch ? RF_WARD : RF_LOW; break; } }   // the beast is in his way
            lad.left = dir < 0; if (++lad.step >= (low ? DUCKS : LIMPS)) lad.step = 0;
            bro.frame = (low ? RF_DUCK : RF_LIMP) + lad.step; lad.x += dir * (WORD)brother_stride[low]; x = lad.x >> 4;
            WORD f = floor_under(x, lad.h + 6); if (f > lad.h - 6) lad.h = f; else lad_falls(dir * TUMBLE);
        } else {
            WORD d = (WORD)(foe.x >> 4) - x; UWORD see = waits_for_him() || lad.shaken ? 200 : 90, threat = foe.here && d < (WORD)see && d > -(WORD)see; lad.step = 0; lad.left = threat ? d < 0 : lad.waits ? lad.dir < 0 : me < x;
            if (lad.shaken || waits_for_him()) threat = 1;
            if (winds && !lad.shaken && x > GAP - 6 && x < GAP + 6) { gate_shuts_in(); break; }
            WORD n = (SHAKEN - 2 - (WORD)lad.shaken) >> 1; if (lad.shaken && n < SWINGS && !low) { bro.frame = RF_SWING + (n < 1 ? 0 : lad.struck ? (n < 3 ? n + 2 : 5) : n < 3 ? 1 : 2); break; }   // drawn back, across, and down
            bro.frame = low || (threat && rules.on && !rules.torch && !lad.shaken) ? RF_LOW : threat ? RF_WARD : lad.waits ? RF_REACH : RF_IDLE + (++lad.at >> 4 & 1);
        }
        break; }
    case R_PULL: {
        if (her.mode != M_HELP && lad.n < LET_GO) { if (lad.low && lad.n == 2) { lad.state = R_GO; break; } lad_falls(-lad.dir * PX(.5)); break; }   // she let go before he had a foot on top
        const BYTE *p = pull_at(); if (++lad.at > (UWORD)p[0]) { lad.at = 1; if (++lad.n >= PULLS) { lad.state = R_GO; lad.h = lad.top; lad.at = 0; bro.frame = RF_IDLE; if (her.mode == M_HELP) her.mode = M_MOVE; break; } p = pull_at(); }
        lad.x = (LONG)toward(x, lad.edge + lad.dir * p[1], DRAG) << 4; lad.h = toward(lad.h, lad.top + p[2], DRAG); lad.left = lad.dir < 0; bro.frame = p == pull_path[PULLS] ? RF_REACH : RF_PULL + lad.n;
        break; }
    case R_FALL: {
        WORD f = floor_under(x, lad.h + 12); bro.frame = RF_DROP;
        if (lad.rise < 0 && lad.h <= f) { lad.h = f; lad.going = 0; if (lad.from - f > HARD) { lad_drops(0); bro.frame = RF_DOWN + DOWN_LANDS; } else { lad.state = R_GO; bro.frame = RF_IDLE; lad.at = 0; } }
        break; }
    case R_DOWN: {
        UWORD i = 0; while (i < DOWNS && lad.at >= down_ends[i]) i++; if (lad.thrown && i <= DOWN_LIES && lad.at - (i ? down_ends[i - 1] : 0) < 2) {   // each picture takes him further back, in two steps, unless there is something behind him, or nothing under him
            WORD dir = lad.left ? 1 : -1, by = (down_back[i] + (lad.at & 1)) >> 1, f = floor_under(x + dir * by, lad.h + 6); if (f > lad.h - 6 && !in_its_way(x, lad.h, dir, by + 6)) { lad.x += dir * PX(1) * (LONG)by; lad.h = f; }
        }
        lad.at += rules.state == R_PLAY && waits_for_him() ? 3 : 1;   // up at once when she has fallen
        if (rules.on && (rules.state == R_LOST || (rules.step == L_AFTER && rules.falls)) && i >= DOWN_LIES) { i = DOWN_LIES; lad.at = down_ends[DOWN_LIES] - 1; }   // he stays down
        if (i == DOWNS) { lad.state = R_GO; lad.at = 0; bro.frame = RF_IDLE; } else bro.frame = i == DOWN_KNEELS ? RF_LOW : RF_DOWN + i - (i > DOWN_KNEELS);
        break; }
    }
}
static void helps(void) { if (unbarring()) return;                                                 // her part in it. Holding down near an edge, with him at the foot of it, starts it. control() ends it
    WORD me = her.x >> 4; const UWORD others = STICK_LEFT | STICK_RIGHT | STICK_UP | STICK_FIRE;
    if (her.mode == M_HELP) {
        if (lad.state != R_PULL) { her.mode = M_MOVE; return; }
        UWORD n = lad.n; WORD want = lad.edge + lad.dir * pull_at()[3], far = want - me; her.x = (LONG)toward(me, want, 5) << 4; her.vx = 0; her.left = lad.dir > 0;
        her.frame = far > 5 || far < -5 ? F_LOWER : F_LIFT + (n < PULLS ? n : PULLS - 1); return;
    }
    if (!lad.waits || lad.state != R_GO || her.air || her.mode > M_CROUCH || !(her.was & STICK_DOWN) || her.was & others || (her.h >> 4) != lad.top) { lad.asked = 0; return; }
    WORD off = (me - lad.edge) * lad.dir; if (off < -HALF_WIDTH || off > NEAR_EDGE) { lad.asked = 0; return; }
    if (++lad.asked < ASK) return;
    lad.asked = lad.waits = 0; lad.state = R_PULL; lad.low = lad.top - lad.h < 40; lad.n = lad.low ? 2 : 0; lad.at = (UWORD)-5; cue(C_EFFORT); her.mode = M_HELP; her.vx = 0; her.hold = her.early = her.whirl = her.landed = 0;   // the first pose lasts a little longer, while she gets down on her knees
}
static void hunts_him(void) {                                             // he has been left behind, and the beast is after him instead of her. Nobody sees it. If she isn't back in time it costs a strike of his torch, or if that is out, his life
    rules.gone = 1; if (!rules.alone++) { mind.hush = 0; roars(); } if (rules.alone <= HUNTS) return;
    if (rules.torch) { rules.alone = 0; rules.scares++; torch_strikes((WORD)(lad.x >> 4) - BODY); cue(C_YELP); beast_goes(); return; }
    cue(C_STRUCK); rules.state = R_LOST; rules.time = 0; lad_drops(1);
}
static void brother_moves(UWORD t) {
    if (rules.left && waits_for_him()) { WORD x = rules.left == 1 ? view_x - 30 : view_x + 342; if (x < START * 256 - 100) x = START * 256 - 100; lad_starts((LONG)x << 4); rules.left = 0; }   // she has fallen: he has caught up out of sight, and comes to her
    WORD me = her.x >> 4, d = (WORD)(lad.x >> 4) - me; if (lad.safe) lad.safe--;
    if ((cfg.demo == 1 && t && t % DEMO == 0) || (!rules.on && (d > 330 || d < -330) && lad.state != R_PULL)) lad_starts((LONG)(d > 0 ? me + 225 : me > 280 ? me - 225 : 50) << 4);   // left far behind, he catches up out of sight
    if (lad.state == R_FALL) { lad.x += lad.along; WORD f = floor_under(lad.x >> 4, lad.h); lad.h += lad.rise >> 4; if (lad.h < f) lad.h = f; lad.rise -= WEIGHT; if (in_its_way(lad.x >> 4, lad.h, lad.along < 0 ? -1 : 1, 5)) lad.along = 0; }
    if (lad.state == R_GO && !lad.inside) { WORD x = lad.x >> 4, out = shoved(x, lad.h, TALL, 0); if (out && !in_its_way(x, lad.h, out < 0 ? -1 : 1, 4) && floor_under(x + out, lad.h + 6) > lad.h - 6) { lad.x += PX(1) * (LONG)out; lad.h = floor_under(x + out, lad.h + 6); } }
    if (t & 1) lad_thinks();
    helps();
    bro.left = lad.left; lad.past_x[t & 3] = lad.x >> 4; lad.past_h[t & 3] = lad.h; bro.x = (LONG)lad.past_x[(t + 2) & 3] << 4; bro.h = lad.past_h[(t + 2) & 3];
}
