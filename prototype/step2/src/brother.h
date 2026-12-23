// Her brother: he limps after her, crouches through tunnels, and waits at the foot of what he can't climb until she pulls him up.
// Like the beast, he has a new picture every second update, on the updates in between, and it is on show two updates later: bro.x and bro.h lag behind lad.x and lad.h by the same two.
enum {
    BESIDE = 40, START_AFTER = 14, STOP_AT = 4,                           // how far from her he likes to be, and how far out of place he has to be before he sets off, and stops
    FOOT = 8, HEADROOM = 24,                                              // from an edge: where he waits. Less room than this under something, and he can't get through
    TUMBLE = PX(1.6), HARD = 14,                                          // walking off an edge: how fast he goes on, and from what height he doesn't stay on his feet
    ASK = 6, NEAR_EDGE = 28, DRAG = 9, LET_GO = 4,                        // the pull-up: how long down has to be held, how near the edge she has to be, how far he moves in each picture at most, and the pose from which he manages by himself
    KNOCKED = 130                                                         // after a blow, how long the beast leaves him alone
};
enum { R_GO, R_PULL, R_FALL, R_DOWN };
static struct { LONG x; WORD h, along, rise, edge, top, dir, from; UWORD state, at, n, low, left, step, going, waits, safe, asked; WORD past_x[4], past_h[4]; UWORD past_n[4]; } lad;
static UWORD lad_safe(void) { return lad.safe; }
static void lad_starts(LONG x) { memset(&lad, 0, sizeof lad); lad.x = x; lad.h = floor_under(x >> 4, 127); for (UWORD i = 0; i < 4; i++) { lad.past_x[i] = x >> 4; lad.past_h[i] = lad.h; } bro.x = x; bro.h = lad.h; bro.frame = RF_IDLE; }
static void lad_falls(WORD along) { lad.state = R_FALL; lad.along = along; lad.rise = 0; lad.from = lad.h; lad.waits = 0; }
static void lad_hit(WORD from) {                                          // a blow from the beast: it knocks him off his feet, and she loses her hold on him
    if (lad.safe) return; lad.safe = KNOCKED; lad.left = from < (WORD)(lad.x >> 4) ? 1 : 0;
    if (lad.state == R_PULL) lad_falls(0); else if (lad.state == R_GO) { lad.state = R_DOWN; lad.at = lad.waits = 0; }
}
static const BYTE *pull_at(void) { return pull_path[lad.low && lad.n == 2 ? PULLS : lad.n]; }
static UWORD under_something(WORD x, WORD h) {                            // is there something low over him here, that he has to crouch for?
    for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && x > b->x0 - 14 && x < b->x1 + 14 && b->bottom >= h + HEADROOM && b->bottom < h + TALL) return 1;
    return 0;
}
static void lad_thinks(void) {                                            // every second update
    WORD x = lad.x >> 4, me = her.x >> 4, up = (her.h >> 4) - lad.h;
    switch (lad.state) {
    case R_GO: {
        WORD beast = (WORD)(foe.x >> 4) - me, side = foe.here ? (beast < 0 ? -1 : 1) : her.left ? -1 : 1, to = me - side * BESIDE - x, dir = to < 0 ? -1 : 1; const struct Box *wall = 0;
        if (up > 20) {                                                    // she is up on something: he comes to the foot of it
            to = me - x; dir = to < 0 ? -1 : 1; if (to > -24 && to < 24) for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top == lad.h + up && beside(b, me)) { dir = x < (b->x0 + b->x1) >> 1 ? 1 : -1; to = dir * BESIDE; break; }
        }
        for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == SOLID && b->top > lad.h + 4 && b->bottom < lad.h + HEADROOM) {
            WORD gap = dir > 0 ? b->x0 - x : x - b->x1; if (gap > -6 && gap <= FOOT) { wall = b; break; }
        }
        lad.waits = 0;
        if (wall) { lad.edge = dir > 0 ? wall->x0 : wall->x1; lad.top = wall->top; lad.dir = dir; if (up > 20 || to * dir > FOOT) lad.waits = 1; to = 0; }
        WORD off = to * dir; if (off > START_AFTER) lad.going = 1; else if (off < STOP_AT) lad.going = 0;
        UWORD low = under_something(x, lad.h); if (lad.going && floor_under(x + dir * 6, lad.h + 6) < lad.h - HARD && up > -4 && (me - x) * dir < 8) lad.going = 0;   // he only goes over an edge if she is that way, or down there
        if (lad.going) {
            lad.left = dir < 0; if (++lad.step >= (low ? DUCKS : LIMPS)) lad.step = 0;
            bro.frame = (low ? RF_DUCK : RF_LIMP) + lad.step; lad.x += dir * (WORD)brother_stride[low]; x = lad.x >> 4;
            WORD f = floor_under(x, lad.h + 6); if (f > lad.h - 6) lad.h = f; else lad_falls(dir * TUMBLE);
        } else {
            WORD d = (WORD)(foe.x >> 4) - x; UWORD threat = foe.here && d < 90 && d > -90; lad.step = 0; lad.left = threat ? d < 0 : lad.waits ? lad.dir < 0 : me < x;
            bro.frame = low ? RF_LOW : threat ? RF_WARD : RF_IDLE + (++lad.at >> 4 & 1);
        }
        break; }
    case R_PULL: {
        if (her.mode != M_HELP && lad.n < LET_GO) { if (lad.low && lad.n == 2) { lad.state = R_GO; break; } lad_falls(-lad.dir * PX(.5)); break; }   // she let go before he had a foot on top
        const BYTE *p = pull_at(); if (++lad.at > (UWORD)p[0]) { lad.at = 1; if (++lad.n >= PULLS) { lad.state = R_GO; lad.h = lad.top; lad.at = 0; bro.frame = RF_IDLE; if (her.mode == M_HELP) her.mode = M_MOVE; break; } p = pull_at(); }
        lad.x = (LONG)toward(x, lad.edge + lad.dir * p[1], DRAG) << 4; lad.h = toward(lad.h, lad.top + p[2], DRAG); lad.left = lad.dir < 0; bro.frame = p == pull_path[PULLS] ? RF_REACH : RF_PULL + lad.n;
        break; }
    case R_FALL: {
        WORD f = floor_under(x, lad.h + 12); bro.frame = RF_DROP;
        if (lad.rise < 0 && lad.h <= f) { lad.h = f; if (lad.from - f > HARD) { lad.state = R_DOWN; bro.frame = RF_DOWN; } else { lad.state = R_GO; bro.frame = RF_IDLE; } lad.at = lad.going = 0; }
        break; }
    case R_DOWN: {
        UWORD i = 0; while (i < 4 && lad.at >= down_ends[i]) i++; lad.at++;
        if (i == 4) { lad.state = R_GO; lad.at = 0; bro.frame = RF_IDLE; } else bro.frame = RF_DOWN + i;
        break; }
    }
}
static void helps(void) {                                                 // her part in it. Holding down near an edge, with him at the foot of it, starts it. control() ends it
    WORD me = her.x >> 4; const UWORD others = STICK_LEFT | STICK_RIGHT | STICK_UP | STICK_FIRE;
    if (her.mode == M_HELP) {
        if (lad.state != R_PULL) { her.mode = M_MOVE; return; }
        UWORD n = lad.n; WORD want = lad.edge + lad.dir * pull_at()[3], far = want - me; her.x = (LONG)toward(me, want, 5) << 4; her.vx = 0; her.left = lad.dir > 0;
        her.frame = far > 5 || far < -5 ? F_LOWER : F_LIFT + (n < PULLS ? n : PULLS - 1); return;
    }
    if (!lad.waits || lad.state != R_GO || her.air || her.mode > M_CROUCH || !(her.was & STICK_DOWN) || her.was & others || (her.h >> 4) != lad.top) { lad.asked = 0; return; }
    WORD off = (me - lad.edge) * lad.dir; if (off < -HALF_WIDTH || off > NEAR_EDGE) { lad.asked = 0; return; }
    if (++lad.asked < ASK) return;
    lad.asked = lad.waits = 0; lad.state = R_PULL; lad.low = lad.top - lad.h < 40; lad.n = lad.low ? 2 : 0; lad.at = (UWORD)-5; her.mode = M_HELP; her.vx = 0; her.hold = her.early = her.whirl = her.landed = 0;   // the first pose lasts a little longer, while she gets down on her knees
}
static void brother_moves(UWORD t) {
    WORD me = her.x >> 4, d = (WORD)(lad.x >> 4) - me; if (lad.safe) lad.safe--;
    if ((cfg.demo == 1 && t && t % DEMO == 0) || ((d > 330 || d < -330) && lad.state != R_PULL)) lad_starts((LONG)(d > 0 ? me + 225 : me > 280 ? me - 225 : 50) << 4);   // left far behind, he catches up out of sight
    if (lad.state == R_FALL) { lad.x += lad.along; WORD f = floor_under(lad.x >> 4, lad.h); lad.h += lad.rise >> 4; if (lad.h < f) lad.h = f; lad.rise -= WEIGHT; if (in_its_way(lad.x >> 4, lad.h, lad.along < 0 ? -1 : 1, 5)) lad.along = 0; }
    if (t & 1) lad_thinks();
    helps();
    bro.left = lad.left; lad.past_x[t & 3] = lad.x >> 4; lad.past_h[t & 3] = lad.h; bro.x = (LONG)lad.past_x[(t + 2) & 3] << 4; bro.h = lad.past_h[(t + 2) & 3];
}
