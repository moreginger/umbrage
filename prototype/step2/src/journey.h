// The course of a stage: how far along they are, the last blow at its end, and the page after it. The ones before are in title.h. The rules themselves are in rules.h.
#ifdef BOT
#include "bot.h"
#define BOT_OR(stick) (cfg.bot ? bot_stick() : (stick))
#else
#define BOT_OR(stick) (stick)
#endif
static UWORD flame_now(UWORD t) {                               // its pictures for each size of flame, the biggest first
    UWORD f = (t >> 1) % FLAMES; if (!rules.on) return f; if (rules.flare) return f;
    if (!rules.torch) return OUT;
    return (STRIKES - rules.torch) * FLAMES + f;
}
static UWORD last_stick(void) {                                 // what she does by herself at the end
    WORD d = (WORD)(her.x >> 4) - (WORD)(lad.x >> 4); if (rules.state != R_LAST || rules.step == L_CLEAR || rules.step == L_AFTER) return 0;
    if (rules.falls) return d < 26 && rules.step == L_QUIET ? STICK_RIGHT : 0;   // she has gone on past him, and is too far off
    if (stage && d > (her.left ? -20 : -14)) return STICK_LEFT;   // in the gateway she stands in front of him at once
    if (rules.step == L_LEAPS && d > -14) return STICK_LEFT;      // between it and him
    return 0;
}
#ifdef BOT
volatile WORD fall_log[60][8]; static UWORD fall_n;                    // while she lies there, every 4 updates
#endif
enum { TUNE_AT = 1050, BELLS_AT = 2120 };                       // the village's music: the tune comes with the fight at the stable, or on main street if there is none, and the bells ring behind the second house across the way
static UWORD tune_at(WORD x) { return x >= BELLS_AT ? P_CLOSING : x >= TUNE_AT || stable.state ? P_MIDDLE : P_OPENING; }
static UWORD rules_step(void) {                                 // every update. True when the stage is over
    WORD he = lad.x >> 4, she = her.x >> 4; UWORD now = slot_third((UWORD)she >> 8); rules.time++; if (rules.flare) rules.flare--;
    if (!waits_for_him()) rules.lies = 0; else if (++rules.lies > LIES_MOST) { rules.lies = 0; if (rules.torch) { mind.scared = 1; rules.scares++; torch_strikes(foe.x >> 4); } else { cue(C_STRUCK); rules.state = R_LOST; rules.time = 0; lad.state = R_DOWN; lad.at = 0; } }
#ifdef BOT
    if (rules.lies && !(rules.lies & 3) && fall_n < 60) { volatile WORD *q = fall_log[fall_n++]; q[0] = rules.lies; q[1] = she; q[2] = he; q[3] = lad.state * 100 + lad.waits * 10 + lad.blocked; q[4] = mind.x >> 4; q[5] = mind.state; q[6] = mind.over; q[7] = bro.frame % BROS; }
#endif
    if (now > rules.third) rules.third = now; now = stage ? tune_at((UWORD)she - START * 256) : rules.third; if (cfg.music && music.want < now) music.want = now;
    { WORD d = she - he, far = d < 0 ? -d : d; rules.left = !rules.on || rules.state != R_PLAY || lad.inside || pressing() || (rules.fight != WON && he > HIDES - HIDE_FROM) || far < (rules.left ? REJOINS : LEFT) ? 0 : d > 0 ? 1 : 2; rules.nears = rules.left && rules.gone && (rules.alone || rules.gone <= NOTICE); }
    if (pressing()) { rules.from = he - LEASH; rules.to = he + LEASH; } else { rules.from = 0; rules.to = rules.goal + 50; } if (rules.from < START * 256 - 40) rules.from = START * 256 - 40; if (rules.to > (WORD)rules.goal + 50) rules.to = rules.goal + 50;
    if (tower_in && rules.from < BACK_TO) rules.from = BACK_TO;
    if (siege.state >= S_WINDS) { if (rules.from < ARENA) rules.from = ARENA; }
    if (rules.fight != WON && rules.to > FIGHT_TO) rules.to = FIGHT_TO;
    if (rules.fight == FIGHTING) { rules.fought++; rules.from = FIGHT_FROM; rules.to = FIGHT_TO; if (rules.nerve <= 0) rules.fight = WON; }
    else if (!rules.fight && rules.state == R_PLAY && he > HIDES - 8 && he < HIDES + 8 && lad.state == R_GO && she > FIGHT_FROM && ((her.h >> 4) >= 30 || she < HIDES)) { rules.fight = FIGHTING; shrieks(); rules.nerve = FIGHT_HITS; if (rules.gone > 30) rules.gone = 30; mind.spring = 20; }   // he is hidden: now it is between her and the beast
    if (rules.state == R_PLAY) {
        rules.updates++;
        if (she >= (WORD)rules.goal - 40 && he >= (WORD)rules.goal - 30 && !her.air && her.h >> 4 == ground_at(she) && her.mode <= M_CROUCH && rules.life && lad.state == R_GO) { rules.state = R_LAST; rules.time = 0; rules.step = L_CLEAR; }
    } else if (rules.state == R_LOST) return rules.time > 80;
    else if (rules.state == R_LAST) {
        if (rules.step == L_CLEAR) { if (rules.gone) { rules.step = L_QUIET; rules.time = 0; } else rules.nerve = 0; }
        else if (rules.step == L_QUIET) { gale.life = sticks[0].life = sticks[1].life = 0; if (rules.time > 40) { rules.gone = 0; beast_returns(0, 0); mind.spring = 999; rules.step = L_COMES; } }   // from behind, the way they came
        else if (rules.step == L_COMES) { if (he - (WORD)(mind.x >> 4) < 150 || mind.state == B_CLAW) rules.step = L_LEAPS; }
        else if (rules.step == L_LEAPS) { if (mind.state == B_GO && he - (WORD)(mind.x >> 4) < 112) { go_to(B_COIL); mind.how = 0; }
            if (mind.struck && mind.state != B_COIL) { rules.step = L_AFTER; rules.time = 0; mind.scared = 0; } }
        else { if (!rules.falls && her.mode <= M_CROUCH && !her.air) { her.mode = M_DOWN; her.timer = DOWN_FOR; } if (rules.time == 8) rules.nerve = 0; if (rules.time > 110) return 1; }
    }
    return 0;
}

// ---- the pages ----
static void page_line(UWORD down, UWORD col, const char *s) { page_at = down; put(col, s); }
static void ending(void) {
    hw.dmacon = 0x7fff; wait_blit(); clear_page();
    if (rules.state == R_LOST) { page_line(60, 13, "HE IS LOST"); page_line(84, 5, "His torch was out when it came."); if (rules.alone) page_line(96, 5, "You had left him behind."); }
    else {
        words(48, 0, stage ? "YOU REACHED THE TOWER" : "YOU REACHED THE SHRINE");
        if (rules.falls) { page_line(84, 4, "You had fallen, and were too slow."); page_line(96, 4, "He took the blow, and is wounded."); if (stage == FOREST) page_line(108, 4, "His torch will last 2 blows, not 3."); }
        else { page_line(84, 4, "You never fell. You took the blow"); page_line(96, 4, "meant for him, and are wounded:"); page_line(108, 4, wound_name[stage]); }
    }
    page_line(140, 4, "Seconds"); num(30, rules.updates / 30); page_line(152, 4, "Torch left"); num(30, rules.torch); page_line(164, 4, "Times you drove it off"); num(30, rules.drove);
    words(192, 0, rules.state == R_LOST ? "Press fire to try again" : stage ? "Press fire to start again" : "Press fire to go on to the village"); show_page();
}
static void wait_fire(void) {
#ifdef BOT
    if (cfg.bot & 64) return;                                  // straight on to the next stage
#endif
    fire_pressed(1); while (!fire_pressed(0)) if (cfg.over == 4) return; }
