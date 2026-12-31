// The fight at the stable, the first of the two buildings that stand across the way. Once she has let her brother in he shuts the front door behind him and hides behind the hay, torch and all: a red glow is all there is to see of him.
// He stays there until she has driven the beast off, which takes more blows than usual. It comes from the left, claws at the door, and then waits for her on the roof, over the back door, and drops on her as she comes out. If she stays in there with him, it goes down and throws low, in under that door.
// If she falls he comes out to her, and goes back into hiding once she is up. If his torch is out as he gets there, none of this happens: they have trouble enough.
static void lad_goes(WORD dir) {                                           // a step along the floor
    UWORD low = lad.h == ground_at(lad.x >> 4) && under_something(lad.x >> 4, lad.h); lad.left = dir < 0; if (++lad.step >= (low ? DUCKS : LIMPS)) lad.step = 0;
    bro.frame = (low ? RF_DUCK : RF_LIMP) + lad.step; lad.x += dir * (WORD)brother_stride[low]; lad.h = floor_under(lad.x >> 4, lad.h + 6);
}
static void stable_door(UWORD shut) {
    UBYTE *w = &works[DOOR >> 8 & (SLOTS - 1)]; if (shut) *w &= ~UNBARRED; else *w |= UNBARRED;
    boxes_at = -1; to_mend(DOOR >> 4, 15, 160 + MAP_PAD - ground_at(DOOR), 68); cue(C_BEAST_LAND);
}
static UWORD lad_stables(void) {                                           // what he does there, every second update. False if he does as he always does
    WORD x = lad.x >> 4, me = her.x >> 4; UWORD open = works[DOOR >> 8 & (SLOTS - 1)] & UNBARRED;
    if (!rules.on || rules.state != R_PLAY) { if (stable.state && stable.state != ST_DONE) { if (lad.inside) lad.x = PX(1) * (LONG)HAY; lad.inside = 0; stable.state = ST_DONE; } return 0; }
    switch (stable.state) {
    case ST_BEFORE:
        if (x > BACK_DOOR + 20) { stable.state = ST_DONE; return 0; }
        if (!open || !rules.life || lad.state != R_GO || lad.shaken || x < DOOR + 24 || x > BACK_DOOR - 8) return 0;
        if (!rules.torch) { stable.state = ST_DONE; return 0; }
        if (me < DOOR + 34 || me > x + LEASH - 20) { if (x < HAY - 4) return 0; lad.step = lad.going = lad.waits = 0; lad.left = 1; bro.frame = RF_IDLE + (++lad.at >> 4 & 1); return 1; }   // she is still outside, or has gone on without him: he waits for her by the hay
        if (!rules.gone && mind.state != B_BURNT && mind.state != B_FLEE && (WORD)(mind.x >> 4) > DOOR - 24) { mind.scared = mind.burned = mind.arrives = 0; cue(C_GROWL); go_to(B_FLEE); }   // it mustn't be shut in with them, or be behind the stable already: it runs off, and comes back from the left
        stable.state = ST_SHUTS; stable.at = 0; lad.going = lad.waits = lad.step = 0; rules.nerve = STABLE_HITS; rules.stung = 0; if (rules.gone > 60) rules.gone = 60; stable.knocked = stable.knocks = stable.lurks = 0;   // fall through
    case ST_SHUTS:
        if (!stable.at && x > DOOR + 28) { lad_goes(-1); return 1; }
        lad.left = 1; bro.frame = stable.at < 9 ? RF_REACH : RF_IDLE; if (stable.at == 5) stable_door(1); if (++stable.at > 12) { stable.state = ST_HIDES; stable.at = 0; } return 1;
    case ST_HIDES:
        if (!rules.life) { if (lad.inside) { lad.inside = 0; lad.at = lad.going = 0; bursts(BITS_RIGHT, HAY, lad.h + 24); } if (waits_for_him() || rules.helped) return 0; }   // out to her
        if (lad.inside) return 1;
        if (!rules.life || lad.state != R_GO || lad.shaken) return 0;       // he stays with her until she is on her feet
        if (!rules.torch) { stable.state = ST_WON; return 0; }              // there is no hiding any more
        if (x < HAY - 3 || x > HAY + 3) { lad_goes(x < HAY ? 1 : -1); return 1; }
        lad.left = 0; bro.frame = RF_LOW; if (++stable.at < 5) return 1;
        stable.at = 0; lad.inside = HIDDEN; lad.x = PX(1) * (LONG)HAY; lad.step = lad.going = lad.waits = lad.blocked = 0; bursts(BITS_LEFT, HAY, lad.h + 22); cue(C_BRAMBLES); return 1;
    default: if (lad.inside && siege.state == S_BEFORE) { lad.inside = 0; lad.at = lad.going = 0; bursts(BITS_RIGHT, HAY, lad.h + 24); } return 0;   // it is gone, and out he comes
    }
}
static void stable_step(void) {                                            // every update
    if (siege.state != S_BEFORE) return; UWORD on = stable.state == ST_HIDES && lad.inside && rules.torch;
    if (on != shines) { shines = on; to_mend((HAY - 20) >> 4, 31, 160 + MAP_PAD - ground_at(HAY), 68); }
}
