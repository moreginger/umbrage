// The end of the village. On the road up to the tower the beast already goes for her brother, and not only for her: see besieged(). Then the gate fight. Her brother winds up the big gate, which takes a while, and the beast comes again and again. It is after her at first, and for a while after every blow of hers.
// Left alone, it stops, looks at him and growls, and then it walks up to him. A blow turns it round, and so does standing in its way. If she falls he has to leave the winch, and the gate slips back a part of the way.
static UWORD siege_hurries(void) { return siege.state == S_WINDS && lifted >= LIFT_ALL / 2; }   // in the second half it rests for less long between blows
static UWORD siege_prey(void) {                                            // is it after him?
    if (siege.on_her || lad_safe() || mind.arrives) { siege.stalks = 0; return 0; }
    if (!siege.stalks) { WORD x = mind.x >> 4; if (x < view_x + 16 || mind.h > ground_at(x) + 4) return 0; cue(C_GROWL); mind.hush = 90; }
    if (siege.stalks < SIEGE_LOOKS) { siege.stalks++; return 0; } return 1;
}
static UWORD winds_gate(WORD x) { return stage == VILLAGE && rules.on && rules.state == R_PLAY && rules.life && siege.state < S_OPEN && x > GATE_AT - 90; }   // does he have work to do at the winch?
static UWORD he_winds(void) {                                              // every second update that he stands there. Gives his picture
    if (siege.state == S_BEFORE) { siege.state = S_WINDS; siege.falls = rules.falls; if (rules.gone > 90) rules.gone = 90; }
    if ((siege.wound += 2) >= WIND_FOR) siege.state = S_OPEN; return (siege.wound >> 2) % WINDS;
}
static UWORD out_of_sight(void) { return siege.state == S_SHUT && lifted < 36; }   // the two of them, once the gate comes down in front of them
static void siege_step(void) {
    if (siege.state == S_WINDS && siege.falls != rules.falls) { siege.falls = rules.falls; siege.wound = siege.wound > SLIPS ? siege.wound - SLIPS : 0; }
    if (siege.state == S_OPEN && rules.state == R_LAST && rules.step == L_AFTER && rules.time > 45) siege.state = S_SHUT;   // the last blow has been struck, and down it comes behind them
    UWORD want = siege.state == S_OPEN ? LIFT_ALL : siege.state == S_WINDS ? divuw((ULONG)siege.wound * WIND_STEPS, WIND_FOR) * (LIFT_ALL / WIND_STEPS) : 0; if (want == lifted) return;
    if (want > lifted) { lifted += 4; cue(C_DRAW); } else { lifted = lifted > want + 8 ? lifted - 8 : want; if (lifted == want) cue(C_BEAST_LAND); }
    boxes_at = -1; to_mend(GATE >> 4, 15, 160 - level_at(GATE >> 8), 72);
}
