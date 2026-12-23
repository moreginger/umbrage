// A test player, to find out whether a stage can be won and how hard it is. Only in builds made with -DBOT. cfg.bot is how good it is: 1 hardly fights, 2 makes many mistakes, 3 plays well.
volatile WORD scare_log[8][6];                                  // for each time he was reached: when, where he was, what he and the beast were doing, how far off she was, and what she was doing
static UWORD bot_seed, bot_keys, bot_for, bot_next, bot_nap;
static UWORD chance(UWORD of256) { bot_seed = bot_seed * 25173 + 13849; return (bot_seed >> 8) < of256; }
static UWORD bot_does(UWORD keys, UWORD n, UWORD then) { bot_keys = keys; bot_for = n; bot_next = then; return keys; }   // hold these for n updates, then these for one
static UWORD bot_stick(void) {
    static UWORD seen; if (!rules.updates || !bot_seed) { bot_seed = cfg.seed * 7 + 1; bot_for = bot_nap = seen = 0; }
    if (bot_for) { if (--bot_for) return bot_keys; return bot_next; }
    WORD me = her.x >> 4, h = her.h >> 4, he = lad.x >> 4, d = (WORD)(foe.x >> 4) - me, far = d < 0 ? -d : d; UWORD to = d < 0 ? STICK_LEFT : STICK_RIGHT, good = cfg.bot & 3, there = !rules.gone && far < 235 && mind.state < B_FEAR;
    if (her.air && her.mode <= M_CROUCH && lad.waits && h > lad.top - 8) { WORD off = (me - lad.edge) * lad.dir; if (off > -8 && off < 60) return off > 16 ? (lad.dir > 0 ? STICK_LEFT : STICK_RIGHT) : off < 0 ? (lad.dir > 0 ? STICK_RIGHT : STICK_LEFT) : 0; }   // comes down by the edge he needs help with
    if (her.mode == M_HELP) return 0; if (her.mode == M_LEDGE) return STICK_UP; if (her.mode > M_CROUCH || her.air) return her.air ? (her.left ? STICK_LEFT : STICK_RIGHT) : 0;
    if (slash.life && !slash.back && her.mode == M_MOVE) {             // the slash: parry it, or be hit
        static UWORD nap; if (slash.life > SLASH_LIFE - 3) nap = chance(good == 3 ? 50 : good == 2 ? 130 : 220);
        WORD a = slash.x - me; if (a < 0) a = -a; if (a < 90) { if (!nap && a < 34 && her.guard <= TOO_SOON) return bot_does(STICK_FIRE, 2, 0); if (!nap) return 0; }
    }
    if (there && far < 75 && h - foe.h < 56 && her.mode == M_MOVE) {
        if (mind.state == B_CLAW) {                                       // it holds its claws up first: parry just before they land
            UWORD left = claw_ends[2] * 2 - mind.at * 2; if (seen != 1) { seen = 1; bot_nap = chance(good == 3 ? 40 : good == 2 ? 130 : 230); }
            if (!bot_nap && left <= 5 && her.guard <= TOO_SOON) return bot_does(STICK_FIRE, 2, 0);
            return bot_nap ? to : 0;
        }
        seen = 0; if (her.guard) return 0; if (far > 48) return good == 1 ? STICK_RIGHT : 0; if (chance(good == 3 ? 90 : good == 2 ? 40 : 14)) return bot_does(STICK_FIRE | to, 3, to); return 0;
    }
    if (there && good > 1 && d < 0 && far > 60 && me > he - 16 && her.mode == M_MOVE && mind.h < h + 30) return STICK_LEFT;   // back, to stand between them
    if (there && good > 1 && far > 95 && (d < 0) == (me < he + 40) && her.mode == M_MOVE && chance(good == 3 ? 60 : 25)) return bot_does(STICK_FIRE | to | (far > 120 ? STICK_UP : 0), far > 170 ? 26 : 18, to);
    if (lad.waits && h == lad.top && (!there || far > 90 || good == 1)) { WORD off = (me - lad.edge) * lad.dir; if (her.vx > PX(1.5) || her.vx < -PX(1.5)) return 0; if (off < -3 || off > 14) return bot_does(off < 0 ? (lad.dir > 0 ? STICK_RIGHT : STICK_LEFT) : (lad.dir > 0 ? STICK_LEFT : STICK_RIGHT), 1, 0); return STICK_DOWN; }
    UWORD back = lad.waits && me > lad.edge + 14; UWORD on = back ? STICK_LEFT : STICK_RIGHT;   // he is stuck below something she has passed
    if (!lad.waits && me > he - 24 && h == ground_at(me) && room(TALL)) return 0;   // he goes first
    if (!room(TALL)) return STICK_DOWN | on;
    for (const struct Box *b = boxes; b != boxes_end; b++) {
        WORD gap = back ? me - b->x1 : b->x0 - me; if (b->kind == THORNS && gap > -20 && gap < 26 && h < b->top) return her.guard ? 0 : bot_does(STICK_FIRE | on, 3, 0);
        if (b->kind != LEDGE && gap > -4 && gap < 34 && b->top > h + 4 && b->bottom < h + TALL) { if (b->bottom >= h + FLAT) return STICK_DOWN | on; if (b->kind == SOLID) return bot_does(STICK_UP | on, 16, on); }
    }
    return on;
}
