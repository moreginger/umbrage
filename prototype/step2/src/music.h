// Plays the stage's music, made by music/build.py: see music/forest/player.py for the data. The work of turning notes into sound chip settings was done on the PC,
// so a tick only copies what has changed. Two timers of CIA B run it: B ticks 50 times a second, whatever the screen does, and A switches new
// samples on about 0.7 ms after they were switched off, which is how long the sound chip needs to notice.
enum { TICK_LENGTH = 715909 / 50, OFF_LENGTH = 500 };
enum { P_OPENING, P_MIDDLE, P_CLOSING, PARTS };
enum { WAY_IN = 3, NO_BLOCK = 255 };                           // the two bars that lead from the opening to the tune
static const struct { UBYTE enter, back, last; } part_of[PARTS] = { { 2, 2, 1 }, { 4, 4, 7 }, { 8, 8, 11 } };   // the opening goes 0 1, then 2 1 for as long as it lasts
static volatile struct {
    const UBYTE *at; UWORD wait, off, looping; UBYTE block, part, want, on; const UBYTE *samples;
    UWORD ticks, worst; ULONG cost;                            // measuring: in 1/715909 s
} music;
static const struct Start *music_loop[4]; static UWORD echo_per;        // echo_per: what the echo should be playing at, while an effect has its channel
#include "voices.h"

static UBYTE music_next(void) {                                // a block has ended. Which one follows?
    UBYTE b = music.block, p = music.part;
    if (b == WAY_IN) { music.part = P_MIDDLE; return part_of[P_MIDDLE].enter; }
    if (cfg.demo && b == part_of[p].last && music.want == p) music.want = p == P_CLOSING ? P_OPENING : p + 1;   // nobody has asked for another part, so the demo moves on by itself
    if (music.want != p) { if (p == P_OPENING && music.want == P_MIDDLE) return WAY_IN; music.part = music.want; return part_of[music.want].enter; }
    return b == part_of[p].last ? part_of[p].back : b == 2 ? 1 : b + 1;
}
static void music_tick(void) {
    UWORD m = music.looping;                                   // samples that started on the last tick: say where they go back to
    if (m) { for (UWORD c = 0; c < 4; c++) if (m >> c & 1) { const struct Start *s = music_loop[c]; hw.aud[c].ac_ptr = (UWORD *)(music.samples + ((ULONG)s->loop << 1)); hw.aud[c].ac_len = s->loop_length; } music.looping = 0; }
    UWORD off = voices_tick();
    if (!cfg.music) goto end;
    if (music.wait) { music.wait--; goto end; }
    const UBYTE *p = music.at; UBYTE head = *p++;
    if (head == 0xf0) { music.block = music_next(); p = music_bin + music_block[stage][music.block]; head = *p++; }
    music.wait = head >> 4;
    volatile struct AudChannel *a = hw.aud;
    for (UWORD bit = 1; bit < 16; bit <<= 1, a++, head >>= 1) if (head & 1) {
        UBYTE x = *p++;
        if (bit == 8) {                                        // the echo: not heard while an effect has its channel, and back at its next note
            const struct Start *s = x & 128 ? &music_start[*p++] : 0; if (x & 64) echo_per = music_period[*p++]; if (voice[ECHO_VOICE].left) continue;
            if (s) { hw.dmacon = bit; off |= bit; music_loop[3] = s; a->ac_ptr = (UWORD *)(music.samples + ((ULONG)s->at << 1)); a->ac_len = s->length; }
            a->ac_vol = x & 63; a->ac_per = echo_per; continue;
        }
        if (bit == 1) {
            mix.vol = x & 63; if (x & 128) drum_starts(&music_start[*p]);
            if (mix.state == MIXING) { if (x & 128) p++; if (x & 64) p++; continue; }
        }
        if (bit == 4) {                                        // the bass: not heard while the shriek has its channel
            bass_vol = x & 63; if (x & 128) bass = &music_start[*p]; if (x & 64) bass_per = music_period[p[x >> 7]];
            if (wide) { p += (x >> 7) + (x >> 6 & 1); continue; }
        }
        a->ac_vol = x & 63;
        if (x & 128) { const struct Start *s = &music_start[*p++]; hw.dmacon = bit; off |= bit; music_loop[a - hw.aud] = s; a->ac_ptr = (UWORD *)(music.samples + ((ULONG)s->at << 1)); a->ac_len = s->length; }
        if (x & 64) a->ac_per = music_period[*p++];
    }
    music.at = p;
end:
    if (off) { music.off = off; music.looping = mix.state == MIXING ? off & ~1 : off; CIAB(14) = 0x08; CIAB(4) = OFF_LENGTH & 255; CIAB(5) = OFF_LENGTH >> 8; }   // once: writing the high half starts it
}
static __attribute__((interrupt)) void music_interrupt(void) {
    UBYTE why = CIAB(13); UWORD t = timer();
    if (why & 1) { if (music.off & 1 && mix.state == MIXING) { hw.intreq = INTF_AUD0; hw.intreq = INTF_AUD0; hw.intena = INTF_SETCLR | INTF_AUD0; } hw.dmacon = DMAF_SETCLR | music.off; music.off = 0; }
    if (why & 2) music_tick();
    t = timer() - t; music.cost += t; if (t > music.worst) music.worst = t;
    if (why & 2) music.ticks++;
    hw.intreq = INTF_EXTER; hw.intreq = INTF_EXTER;
}
static void music_silence(void) { CIAB(13) = 0x7f; CIAB(14) = 0; CIAB(15) = 0; hw.dmacon = DMAF_AUDIO; for (UWORD i = 0; i < 4; i++) hw.aud[i].ac_vol = 0; voices_stop(); }
static void music_resume(void) {
    (void)CIAB(13); CIAB(13) = 0x83; CIAB(6) = TICK_LENGTH & 255; CIAB(7) = TICK_LENGTH >> 8; CIAB(15) = 0x11;
}
static void music_play(UBYTE block) { music.at = music_bin + music_block[stage][block]; music.wait = music.off = music.looping = 0; music.block = block; }
static void music_start_up(const UBYTE *samples, UBYTE block) {
    music_silence(); CIAA(2) |= 2; CIAA(0) |= 2;               // the power light off, and with it the sound chip's second, duller filter
    *(volatile APTR *)0x78 = (APTR)music_interrupt; *(volatile APTR *)0x70 = (APTR)mix_interrupt; music.samples = samples; music.part = music.want = block < part_of[P_MIDDLE].enter ? P_OPENING : block < part_of[P_CLOSING].enter ? P_MIDDLE : P_CLOSING; music.ticks = music.worst = 0; music.cost = 0; music_play(block);
}
static void music_ask(void) { music.want = (music.part + 1) % PARTS; }   // the next part, at the end of these four bars
