// A test player, to find out whether a stage can be won and how hard it is. Only in builds made with -DBOT. cfg.bot is how good it is: 1 hardly fights, 2 makes many mistakes, 3 plays well.
volatile WORD scare_log[8][6];                                  // for each time he was reached: when, where he was, what he and the beast were doing, how far off she was, and what she was doing
volatile WORD whirl_log[8];                                      // whirls that got to her brother: how many, and for the last one the torch, when, and the state of the game
volatile WORD late_log[16][20];                                 // for each late update: when, how long it took, the beast's picture, which small things were about, and what else was going on
volatile UWORD show_n;                                          // where it is in showing one attack
static UWORD bot_seed, bot_keys, bot_for, bot_next, bot_nap;
static UWORD chance(UWORD of256) { bot_seed = bot_seed * 25173 + 13849; return (bot_seed >> 8) < of256; }
static UWORD bot_does(UWORD keys, UWORD n, UWORD then) { bot_keys = keys; bot_for = n; bot_next = then; return keys; }   // hold these for n updates, then these for one
static UWORD s_high(const struct Stick *q) { return q->y > (her.h >> 4) + LOW; }   // would it go over her if she ducked?
static UWORD bot_stick(void) {
    if (cfg.bot & 512 && rules.fight == FIGHTING) {                    // stands still on one of the perches, to see whether the beast can reach her there
        static const WORD perch[12][2] = { { -170, 64 }, { -110, 96 }, { -30, 80 }, { 80, 96 }, { 150, 96 }, { 225, 80 }, { 160, 56 }, { 310, 80 }, { 390, 64 }, { 40, 0 }, { 230, 0 }, { 422, 48 } };
        if (rules.fought < 3) { her.x = PX(1) * (LONG)(CAVE * 256 + perch[cfg.seed % 12][0]); her.h = PX(perch[cfg.seed % 12][1]); her.air = her.vx = her.vy = 0; her.mode = M_MOVE; }
        if (cfg.bot & 0x4000 && rules.fought == 90) { rules.life = 0; rules.torch = cfg.bot >> 12 & 3; }   // knocked out there, with this much of the torch left
        return cfg.seed == 60 && room(TALL) ? STICK_DOWN | STICK_RIGHT : cfg.seed == 60 && her.x < PX(1) * (CAVE * 256L + 155) ? STICK_DOWN | STICK_RIGHT : cfg.seed == 60 ? STICK_DOWN : 0;
    }
    if (cfg.bot & 4 && cfg.spare >> 4) {                               // shows one attack over and over, from the same place each time, to film it: 1 claws, 2 a stick, 3 a whirl, 4 a leap, 5 a high lunge, 6 the dive, 8 the kick, 9 vanishing, 10 a low stick, 11 the skull
        UWORD n = show_n, k = cfg.spare >> 4; const LONG at = stage == VILLAGE ? START * 256L + 300 : CAVE * 256L; if (stage != VILLAGE && rules.fight != FIGHTING) return 0; rules.gone = 0; if (stage == VILLAGE && rules.nerve > 0) { lad.x = PX(1) * (at - 130); lad.safe = 9; } rules.life = rules.most; rules.nerve = FIGHT_HITS; her.safe = 0; mind.spring = mind.throws = 90; mind.rest = 90; mind.turn = 0;
        if (n == 0) { her.x = PX(1) * (at + 60); her.h = 0; her.vx = her.vy = her.air = 0; her.mode = M_MOVE; her.left = 1; mind_starts(PX(1) * (at + (k == 1 || k > 7 ? k > 9 ? -60 : 14 : k == 6 ? -40 : -60))); gale.life = sticks[0].life = sticks[1].life = 0; }
        if (k == 7) {                                                      // the beast on the right leaps at her outside the cave, and she runs and slides in to the left. Nothing should hit her in there
            if (n == 0) { her.x = PX(1) * (at + 262 + cfg.seed * 4); her.left = 1; mind_starts(PX(1) * (at + 262 + cfg.seed * 4 + 90 + (cfg.seed & 3) * 20)); mind.left = foe.left = 1; }
            if (n == 24) { mind.how = 0; go_to(B_COIL); }
            show_n = n > 98 ? 0 : n + 1; return n < 26 || n > 90 ? 0 : her.x > PX(1) * (at + 236) ? STICK_LEFT : STICK_LEFT | STICK_DOWN;
        }
        if (n && n < 24 && k != 7) { mind.x = PX(1) * (at + (k == 1 || k > 7 ? k > 9 ? -60 : 14 : k == 6 ? -40 : -60)); mind.state = B_GO; }
        if (n == 24) { mind.at = mind.back = 0; if (k == 1) go_to(B_CLAW); else if (k == 8) go_to(B_KICK); else if (k == 9) { mind.along = 1; go_to(B_VANISH); } else if (k == 11) { mind.run = 999; mind.struck = 0; go_to(B_SKULL); } else if (k == 10) { mind.flings = mind.volley = mind.low = 1; go_to(B_THROW); } else if (k < 4) { mind.flings = k - 1; mind.low = 0; mind.volley = 1; go_to(B_THROW); } else { mind.how = k - 4; go_to(B_COIL); } }
        show_n = n > (k == 11 ? 190 : 98) ? 0 : n + 1; return k == 6 || k == 8 ? STICK_DOWN : 0;
    }
    if (cfg.bot & 4 && rules.fight == FIGHTING) {                      // plays the long fight as Tim does: waits on the ground at the foot of a tree, and climbs as soon as the beast crouches. Her hearts never run out
        static const WORD from[3][2] = { { 4, -1 }, { 86, 1 }, { 236, -1 } }; static UWORD ups; UWORD k = (rules.leaps + cfg.seed) % 3; WORD at = her.x >> 4, h = her.h >> 4, o = CAVE * 256 + from[k][0] - at;
        rules.life = rules.most; rules.nerve = FIGHT_HITS; if (mind.state == B_GO && !mind.spring && foe.x - her.x < PX(56) && her.x - foe.x < PX(56)) { rules.stung = STUNG; mind.turn = 1; } if (her.mode == M_LEDGE) return STICK_UP; if (ups) { ups--; return ups > 24 ? STICK_UP | (from[k][1] > 0 ? STICK_RIGHT : STICK_LEFT) : STICK_UP; }
        if (her.air || her.mode > M_CROUCH) return 0; if (h > 30) return mind.state == B_COIL || mind.state == B_LEAP || mind.state == B_LUNGE || mind.state == B_LAND ? 0 : STICK_DOWN | (o < 0 ? STICK_LEFT : STICK_RIGHT);
        if (mind.state == B_COIL && mind.at >= 5 && mind.at < 8 && o < 14 && o > -14) { ups = 40; return STICK_UP; }
        return o > 5 ? STICK_RIGHT : o < -5 ? STICK_LEFT : 0;
    }
    if (cfg.bot & 0x8000) { if (rules.updates < 3) rules.torch = cfg.bot >> 12 & 3; if (cfg.bot & 1024) rules.throws = WHIRL_EVERY; if (cfg.bot & 1024 && (gale.life || sticks[0].life || sticks[1].life)) her.safe = 2; return rules.updates < (cfg.bot & 1024 ? 100 + (cfg.seed & 15) * 12 : 130) ? STICK_RIGHT : STICK_DOWN; }   // only ducks, so what the beast throws goes on to her brother
    if (cfg.bot & 2048 && !rules.gone && her.mode <= M_CROUCH && !her.air && mind.state < B_BURNT) {   // swings once, ducks what comes back, and swings again
        WORD d = (WORD)(foe.x >> 4) - (WORD)(her.x >> 4); if (d > -80 && d < 80 && (mind.state == B_CLAW || mind.state == B_HURT || foe.tough)) return mind.state == B_CLAW && mind.at > 9 && her.mode == M_CROUCH ? 0 : STICK_DOWN;
    }
    if (cfg.bot & 1024 && !rules.gone && her.mode <= M_CROUCH && !her.air) {   // only walks up to the beast and swings, over and over, to see whether that is enough
        static UWORD n; WORD d = (WORD)(foe.x >> 4) - (WORD)(her.x >> 4); UWORD to = d < 0 ? STICK_LEFT : STICK_RIGHT; if (d > -150 && d < 150 && mind.state < B_BURNT) return d > 46 || d < -46 ? to : ++n & 3 ? to | STICK_FIRE : to;
    } else if (cfg.bot & 2048 && her.mode == M_STRIKE) return STICK_DOWN;
    else if (cfg.bot & 1024 && her.mode == M_STRIKE) { static UWORD k; return ++k & 3 ? STICK_FIRE : 0; }
    static UWORD seen; if (!rules.updates || !bot_seed) { bot_seed = cfg.seed * 7 + 1; bot_for = bot_nap = seen = 0; }
    if (bot_for) { if (--bot_for) return bot_keys; return bot_next; }
    WORD me = her.x >> 4, h = her.h >> 4, he = lad.x >> 4, up = h - ground_at(me), d = (WORD)(foe.x >> 4) - me, far = d < 0 ? -d : d; UWORD to = d < 0 ? STICK_LEFT : STICK_RIGHT, good = cfg.bot & 3, there = !rules.gone && far < 235 && mind.state < B_BURNT;
    if (her.air && her.mode <= M_CROUCH && lad.waits && h > lad.top - 8) { WORD off = (me - lad.edge) * lad.dir; if (off > -8 && off < 60) return off > 16 ? (lad.dir > 0 ? STICK_LEFT : STICK_RIGHT) : off < 0 ? (lad.dir > 0 ? STICK_RIGHT : STICK_LEFT) : 0; }   // comes down by the edge he needs help with
    if (her.mode == M_HELP) return unbars ? STICK_LEFT : 0; if (her.mode == M_LEDGE) return STICK_UP; if (her.mode > M_CROUCH || her.air) return her.air ? (her.left ? STICK_LEFT : STICK_RIGHT) : 0;
    if (rules.fight == FIGHTING && ((mind.state == B_THROW && mind.flings == 2) || gale.life)) {   // the whirl: up onto the nearest thing
        static UWORD sleeps, was; UWORD n = rules.waves + (mind.state == B_THROW && mind.flings == 2 && mind.at <= STIR_FOR + 1); if (was != n) { was = n; sleeps = chance(good == 3 ? 20 : good == 2 ? 90 : 200); }
        if (!sleeps && her.mode == M_MOVE) {
            static const WORD from[3][2] = { { 4, -1 }, { 86, 1 }, { 236, -1 } }; WORD at = me - CAVE * 256, best = 999, way = 1; if (h > 44) return 0;
            for (UWORD i = 0; i < 3; i++) { WORD o = from[i][0] - at; if ((o < 0 ? -o : o) < (best < 0 ? -best : best)) { best = o; way = from[i][1]; } }
            return best > 5 ? STICK_RIGHT : best < -5 ? STICK_LEFT : bot_does(STICK_UP | (way > 0 ? STICK_RIGHT : STICK_LEFT), 16, STICK_UP);
        }
    }
    if (rules.fight != FIGHTING && gale.life && rules.torch && her.mode <= M_CROUCH) {   // the whirl in the chase: round behind him, as his torch stops it
        static UWORD sleeps, was; if (was != rules.waves) { was = rules.waves; sleeps = chance(good == 3 ? 20 : good == 2 ? 90 : 200); } WORD to_him = he - me; if (!sleeps && (gale.vx > 0 ? gale.x < me && to_him > -24 : gale.x > me && to_him < 24)) { if (h == ground_at(me) && room(TALL) && !in_its_way(me, h, gale.vx, 40)) return gale.vx > 0 ? STICK_RIGHT : STICK_LEFT; }
    }
    for (const struct Stick *q = sticks; q != sticks + STICKS; q++) if (q->life && (her.mode == M_MOVE || her.mode == M_CROUCH)) {   // a stick: parry it, or duck
        static UWORD nap; if (q->life > STICK_LIFE - 3) nap = chance(good == 3 ? 40 : good == 2 ? 130 : 220) ? 2 : chance(120);
        WORD a = (q->x - me) * (q->vx < 0 ? 1 : -1); if (a < -14 || a > 80 || nap == 2) continue;
        if (nap && s_high(q)) return STICK_DOWN; if (a < 40 && her.guard <= TOO_SOON) return bot_does(STICK_FIRE, 2, 0); return 0;
    }
    if (there && mind.state == B_OVER && far < 75) {                     // the second blow: it can only be parried, or stepped away from
        static UWORD nap; if (mind.at < 2) nap = chance(good == 3 ? 50 : good == 2 ? 140 : 230); WORD left = (RAISES + 2 - (WORD)mind.at) * 2; if (nap || left < 0) return 0; return left <= 5 && her.guard <= TOO_SOON ? bot_does(STICK_FIRE, 2, 0) : 0;
    }
    if (there && mind.state == B_ROOF && mind.at > 6 && up < 40 && far < 60) return me > (mind.edge + mind.base) >> 1 ? STICK_RIGHT : STICK_LEFT;   // it is about to drop
    if (there && ((mind.state == B_COIL && mind.how) || mind.state == B_LUNGE || mind.state == B_SKULL)) {   // a lunge: down for the high one. Over the dive
        static UWORD miss; if ((mind.state == B_COIL || mind.state == B_SKULL) && mind.at < 2) miss = chance(good == 3 ? 30 : good == 2 ? 110 : 210); if (miss || (mind.state == B_COIL && mind.at < 6)) return 0;
        if (mind.state == B_SKULL) {                                      // up on the ledge of the tower, by its corner
            WORD corner = GATE_AT + 52; if (her.mode == M_LEDGE) return STICK_UP; if ((her.h >> 4) - ground_at(me) > 60) return 0; if (her.air) return STICK_RIGHT | STICK_UP;
            return me > corner - 12 ? STICK_LEFT : me < corner - 30 ? STICK_RIGHT : bot_does(STICK_RIGHT | STICK_UP, 14, STICK_RIGHT);
        }
        if (mind.how == HIGH) return STICK_DOWN; if (her.mode == M_CROUCH) return 0;
        UWORD away = d < 0 ? STICK_RIGHT : STICK_LEFT; if (mind.state == B_LUNGE && far < 90 && far > 20) return bot_does(STICK_UP | away, 12, away); return away;
    }
    if (there && (mind.state == B_COIL || mind.state == B_LEAP) && her.mode == M_MOVE) {   // it is going to leap, which can't be parried: run as it sets off, away from it, or under it at the end of the way
        static UWORD late, way; if (mind.state == B_COIL && mind.at < 3) late = chance(good == 3 ? 30 : good == 2 ? 100 : 200) ? 99 : 7 + (chance(128) ? 2 : 0), way = 0;
        if (late == 99 || (mind.state == B_COIL && mind.at < late)) return 0; if (her.guard) return 0;
        if (!way) { WORD on = d < 0 ? 1 : -1, end = on > 0 ? rules.to - me : me - rules.from; if (rules.fight == FIGHTING && h < 40) { WORD rocks = on > 0 ? CAVE_LEFT - me : me - CAVE_LEFT - 124; if (rocks > -10 && rocks < end) end = rocks; } way = (end < 70 && far > 60) == (on > 0) ? STICK_LEFT : STICK_RIGHT; }   // away from it, or under it if there is no room. It keeps to that
        return way;
    }
    if (there && mind.state == B_LAND && far > 40 && far < 80 && her.mode == M_MOVE) return to;   // while it recovers
    if (there && far < 75 && h - foe.h < 56 && her.mode == M_MOVE) {
        if (mind.state == B_CLAW) {                                       // it holds its claws up first: parry just before they land
            UWORD left = claw_ends[2] * 2 - mind.at * 2; if (seen != 1) { seen = 1; bot_nap = chance(good == 3 ? 40 : good == 2 ? 130 : 230); }
            if (!bot_nap && left <= 5 && her.guard <= TOO_SOON) return bot_does(STICK_FIRE, 2, 0);
            return bot_nap ? to : 0;
        }
        seen = 0; if (her.guard) return 0; if (far > 48) return good == 1 ? STICK_RIGHT : 0; if (good == 3 && foe.tough) return 0; if (chance(good == 3 ? 90 : good == 2 ? 40 : 14)) return bot_does(STICK_FIRE | to, 3, to); return 0;
    }
    if (there && rules.fight != FIGHTING && good > 1 && d < 0 && far > 60 && me > he - 16 && her.mode == M_MOVE && mind.h < h + 30) return STICK_LEFT;   // back, to stand between them
    if (there && good > 1 && far > 95 && ((d < 0) == (me < he + 40) || rules.fight == FIGHTING) && her.mode == M_MOVE && (rules.fight != FIGHTING || mind.spring > 10 || mind.state == B_LAND) && chance(good == 3 ? 60 : 25)) return bot_does(STICK_FIRE | to | (far > 120 ? STICK_UP : 0), far > 170 ? 26 : 18, to);
    if (lad.waits && h == lad.top && (!there || far > 90 || good == 1)) { WORD off = (me - lad.edge) * lad.dir; if (her.vx > PX(1.5) || her.vx < -PX(1.5)) return 0; if (off < -3 || off > 14) return bot_does(off < 0 ? (lad.dir > 0 ? STICK_RIGHT : STICK_LEFT) : (lad.dir > 0 ? STICK_LEFT : STICK_RIGHT), 1, 0); return STICK_DOWN; }
    if (stage == VILLAGE) {
        if (siege.state < S_OPEN && he > GATE_AT - 60) { WORD off = GAP - 80 - me; if (off > 16 || off < -16) { if (h == ground_at(me)) return off < 0 ? STICK_LEFT : STICK_RIGHT; } else return 0; }   // guards him while he winds
        const struct Box *g = 0; for (const struct Box *b = boxes; b != boxes_end; b++) if (b->bottom == BARRED && he < b->x0 && b->x0 - he < 60) g = b;
        if (g && me > g->x1 && up < 40) { WORD off = me - g->x0 - 160; return off > -26 && off < 40 ? STICK_LEFT | STICK_DOWN : STICK_LEFT; }   // back in under the other door, and up to this one
        if (g && up < 15) {                                              // the roof is too high from the ground: up onto what stands next to it first
            static UWORD backs; const struct Box *q = 0; for (const struct Box *b = boxes; b != boxes_end; b++) if (b->kind == LEDGE && b->x1 <= g->x0 + 2 && b->x1 > g->x0 - 40 && b->top < g->top - 20) q = b;
            if (q) { WORD off = q->x0 - me; if (off < 16) backs = 1; if (off > 26) backs = 0; if (backs) return STICK_LEFT; return off < 34 ? bot_does(STICK_UP | STICK_RIGHT, 12, STICK_RIGHT) : STICK_RIGHT; }
        }
        if (g) { if (up > 40) return me > g->x0 + 170 ? STICK_LEFT : STICK_RIGHT; if (g->x0 - me > 0 && g->x0 - me < 30) return bot_does(STICK_UP | STICK_RIGHT, 16, STICK_RIGHT); return STICK_RIGHT; }
    }
    UWORD back = lad.waits && me > lad.edge + 14; UWORD on = back ? STICK_LEFT : STICK_RIGHT; if (rules.fight == FIGHTING) { WORD off = CAVE * 256 + 10 - me; if (h > 44 && there && mind.state == B_GO && !mind.waves) return d < 0 ? STICK_LEFT : STICK_RIGHT; back = off < 0; on = back ? STICK_LEFT : STICK_RIGHT; if ((off < 30 && off > -30) || there) return room(TALL) ? 0 : STICK_DOWN | on; }   // he is stuck below something she has passed
    if (rules.fight != FIGHTING && !lad.waits && !housed(me, h) && me > he - 24 && h == ground_at(me) && room(TALL)) return 0;   // he goes first
    if (!room(TALL)) return STICK_DOWN | on;
    for (const struct Box *b = boxes; b != boxes_end; b++) {
        WORD gap = back ? me - b->x1 : b->x0 - me; if (b->kind == THORNS && gap > -20 && gap < 26 && h < b->top && chance(200)) return her.guard ? 0 : bot_does(STICK_FIRE | on, 3, 0);
        if (b->kind != LEDGE && gap > -4 && gap < 34 && b->top > h + 4 && b->bottom < h + TALL) { if (b->bottom >= h + FLAT) return STICK_DOWN | on; if (b->kind == SOLID) return bot_does(STICK_UP | on, 16, on); }
    }
    return on;
}
