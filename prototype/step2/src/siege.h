// The end of the village. On the road up to the tower the beast already goes for her brother, and not only for her: see besieged(). Then the gate fight. Her brother crawls into the tower through a hole in the wall and winds up the gate from inside, which takes a while. Her blows don't drive the beast off here, as at the cave. It is after her at first, and for a while after every blow of hers.
// Left alone, it stops, listens and growls, and then it walks up to the gate and claws at the bars. While it is near them he keeps quiet and doesn't wind. A blow turns it round, and so does standing in its way.
// If she falls the gate slips back a part of the way, and he looks out of the hole and throws his torch at the beast. He only has the one. Once it is gone he has to come out to her without it.
static UWORD siege_hurries(void) { return siege.state == S_WINDS && lifted >= LIFT_ALL / 2; }   // in the second half it rests for less long between blows
static UWORD siege_prey(void) {                                            // is it after him?
    if (siege.on_her || lad_safe() || mind.arrives) { siege.stalks = 0; return 0; }
    if (!siege.stalks) { WORD x = mind.x >> 4; if (x < view_x + 16 || mind.h > ground_at(x) + 4) return 0; cue(C_GROWL); mind.hush = 90; }
    if (siege.stalks < SIEGE_LOOKS) { siege.stalks++; return 0; } return 1;
}
static UWORD winds_gate(WORD x) { return stage == VILLAGE && rules.on && rules.state == R_PLAY && rules.life && siege.state < S_OPEN && x > GATE_AT - 90; }   // does he have a gate to open?
static void gate_shuts_in(void) {                                          // he is through the hole
    lad.inside = HIDDEN; lad.at = lad.going = lad.waits = lad.shaken = lad.blocked = lad.step = 0; if (siege.state != S_BEFORE) return;
    siege.state = S_WINDS; siege.falls = rules.falls; rules.stung = 0; if (rules.gone > 90) rules.gone = 90;
}
static void lobs(void) {                                                   // his torch, in an arc that comes down on the beast
    WORD d = (WORD)(foe.x >> 4) - (WORD)(lad.x >> 4); d += d < 0 ? 12 : -12; WORD n = 14 + ((d < 0 ? -d : d) >> 4); rules.torch = 0; cue(C_THROW);
    dropped.falls = 1; dropped.x = lad.x >> 4; dropped.h = lad.h + 40; dropped.v = -(9 * n >> 1); siege.x = lad.x; siege.along = d * 16 / n; siege.thrown = n;
}
static void torch_flies(void) {                                            // every update that it is in the air
    if (!dropped.falls) return; dropped.v += 9; dropped.h -= dropped.v >> 4; siege.x += siege.along; dropped.x = siege.x >> 4; WORD g = ground_at(dropped.x); if (siege.thrown) siege.thrown--; if (siege.thrown && dropped.h > g) return;
    dropped.falls = 0; cue(C_WARDS); cue(C_ARROW_WOOD); bursts(SPARKS, dropped.x, dropped.h > g + 8 ? dropped.h : g + 8); siege.breaks = 6; foe_flash = FIGURE_FLASH;   // it goes to pieces on the beast: sparks, then splinters
    if (rules.state == R_PLAY && !rules.gone) { mind.scared = 1; rules.scares++; if (!rules.life) rules.saves++; }
}
static UWORD lad_within(void) {                                            // what he does in the tower, every second update. False if he isn't in it, or comes out
    if (!lad.inside) return 0; if (rules.state != R_PLAY) { lad.inside = 0; return 0; }
    if (siege.state == S_OPEN) {                                           // up it is: he stands in the gateway
        if (lad.inside != IN_THE_GATE) { lad.inside = IN_THE_GATE; lad.x = PX(1) * (LONG)INSIDE; lad.h = ground_at(INSIDE); for (UWORD i = 0; i < 4; i++) { lad.past_x[i] = INSIDE; lad.past_h[i] = lad.h; } }
        lad.left = 1; bro.frame = RF_IDLE + (++lad.at >> 4 & 1); return 1;
    }
    if (lad.inside == LOOKS_OUT) {
        UWORD n = lad.at++; if (n == LOB_AT) lobs(); if (n >= LOBS) lad.inside = HIDDEN; bro.frame = n < 3 ? RF_SWING : n <= LOB_AT ? RF_SWING + 1 : RF_LOW; return 1;
    }
    if (waits_for_him()) {
        if (rules.torch) { if (mind.over == 2 || rules.lies > LIES_LONG) { lad.inside = LOOKS_OUT; lad.at = 0; lad.left = foe.x < lad.x; } }
        else if (!dropped.falls) { lad.inside = 0; return 0; }             // he has nothing left to throw
        return 1;
    }
    if (!rules.life) return 1; WORD d = BARS - (WORD)(foe.x >> 4); UWORD near = !rules.gone && d < HEARS && d > -HEARS;
    if (near != siege.hushed) { siege.hushed = near; if (near) cue(C_EFFORT); }   // a shout, and then not a sound
    if (!near && (siege.wound += 2) >= WIND_FOR) { siege.state = S_OPEN; rules.nerve = nerve_of[2]; } return 1;   // from now on she can drive it off again
}
static UWORD gate_still(void) { for (UWORD i = 0; i < 4; i++) if (mends[i].bits && mends[i].x == GATE >> 4) return 0; return 1; }   // what is under a small thing can't be drawn again, so the light goes out for the moment that the gate moves
static const struct Pose *torchlight(void) {                               // his torch on the left wall inside the gate, without what the bars cover: a gap between two bars and then a bar, of which only the edge is lit
    static struct Pose p; if (shine_at != lifted) {
        shine_at = lifted; p = (struct Pose){ (UBYTE *)shine_chip, 0, 0, -SHINE_LINES, 1, SHINE_LINES, 0, (UBYTE *)(shine_chip + SHINE_LINES * 3) }; UWORD *d = shine_chip; const UWORD *s = shine_art;
        for (WORD z = SHINE_LINES - 1 - lifted, n = SHINE_LINES; n; n--, z--, d += 3) { UWORD a = *s++; if (z >= 12 && (UWORD)(z - 12) % 19 < 6) a = 0; else if (z >= 2) a &= 0xf81f; for (UWORD k = 0; k < 3; k++) { d[k] = C_LEAF >> k & 1 ? a : 0; d[k + SHINE_LINES * 3] = a; } }   // the embers' colour, and then the mask
    }
    return &p;
}
static UWORD out_of_sight(void) { return siege.state == S_SHUT && lifted < 36; }   // the two of them, once the gate comes down in front of them
static void siege_step(void) {
    if (siege.breaks && !--siege.breaks) bursts(siege.along < 0 ? BITS_RIGHT : BITS_LEFT, dropped.x, burst.h);
    UWORD on = lad.inside == HIDDEN && rules.torch && siege.state == S_WINDS && !siege.hushed && rules.state == R_PLAY; if (siege.state != S_BEFORE && on != shines) { shines = on; to_mend((GAP - 12) >> 4, 7, 160 + MAP_PAD - level_at(GAP >> 8), 72); }   // he covers it up when the beast is near
    if (siege.state == S_WINDS && siege.falls != rules.falls) { siege.falls = rules.falls; siege.wound = siege.wound > SLIPS ? siege.wound - SLIPS : 0; }
    if (siege.state == S_OPEN && rules.state == R_LAST && rules.step == L_AFTER && rules.time > 45) siege.state = S_SHUT;   // the last blow has been struck, and down it comes behind them
    if (siege.state == S_WINDS) rules.nerve = FIGHT_HITS;
    UWORD want = siege.state == S_OPEN ? LIFT_ALL : siege.state == S_WINDS ? divuw((ULONG)siege.wound * WIND_STEPS, WIND_FOR) * (LIFT_ALL / WIND_STEPS) : 0; if (want == lifted) return;
    if (want > lifted) { lifted += 4; cue(C_DRAW); } else { lifted = lifted > want + 8 ? lifted - 8 : want; if (lifted == want) cue(C_BEAST_LAND); }
    gate_moves(); boxes_at = -1; to_mend(GATE >> 4, 15, 160 + MAP_PAD - level_at(GATE >> 8), 72);
}
