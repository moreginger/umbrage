// The sound effects. Up to two play at once. The first is added to the drums. The second takes the channel of the music's echo.
// The drums never change their speed, so a sound at another speed always takes the echo's channel. While an effect is added, the loud hits
// of the drums drop to half, which is as loud as the soft ones. That comes from a copy made while loading, and leaves the effects 80% of the range,
// so adding the two is all there is to do. See "Sound" in Technical.
enum { C_JUMP, C_LAND, C_DRAW, C_LOOSE, C_ARROW_HIT, C_ARROW_WOOD, C_SWING, C_SICKLE_HIT, C_BRAMBLES, C_PARRY, C_STUNNED, C_FALLS, C_WARDS, C_STRUCK, C_BEAST_SWING, C_BEAST_JUMP, C_PAIN, C_ROAR,
       C_BEAST_LAND, C_THROW, C_YELP, C_GROWL, C_EFFORT, C_SHRIEK, CUES };   // throw, yelp and growl are other recordings again, at another speed
enum { DRUM_SPEED = 428, TICK_BYTES = 167 };                               // the speed of the drums, and how much of a sample plays in one tick at that speed
static const struct Cue { UBYTE sound, volume, matters; UWORD speed; } cues[CUES] = {   // volume: only for the echo's channel. matters: which one wins when there are too many
    { X_JUMP, 64, 1, DRUM_SPEED }, { X_LAND, 64, 1, DRUM_SPEED }, { X_DRAW, 64, 2, DRUM_SPEED }, { X_LOOSE, 64, 2, DRUM_SPEED }, { X_ARROW_HIT, 64, 3, DRUM_SPEED }, { X_ARROW_WOOD, 64, 2, DRUM_SPEED },
    { X_SWING, 64, 2, DRUM_SPEED }, { X_SICKLE_HIT, 64, 3, DRUM_SPEED }, { X_BRAMBLES, 64, 2, DRUM_SPEED }, { X_PARRY, 64, 3, DRUM_SPEED }, { X_STUNNED, 64, 3, DRUM_SPEED }, { X_FALLS, 64, 4, DRUM_SPEED },
    { X_WARDS, 64, 4, DRUM_SPEED }, { X_STRUCK, 64, 4, DRUM_SPEED }, { X_BEAST_SWING, 64, 2, DRUM_SPEED }, { X_BEAST_JUMP, 64, 2, DRUM_SPEED }, { X_PAIN, 64, 3, DRUM_SPEED }, { X_ROAR, 64, 4, DRUM_SPEED },
    { X_BEAST_LAND, 64, 2, DRUM_SPEED }, { X_BEAST_SWING, 64, 2, 329 }, { X_PAIN, 58, 3, 317 }, { X_ROAR, 30, 2, 594 }, { X_CLIMB, 64, 1, DRUM_SPEED }, { X_SHRIEK, 64, 4, 430 } };
enum { DRUM_VOICE, ECHO_VOICE };
// The shriek is on two channels at once: the echo's, on the left, and the bass's, on the right. The copy on the right is a hair faster, so the note beats,
// and the two swing in loudness, one up as the other goes down. The bass carries on afterwards from where the music has got to.
enum { SHRIEK_RIGHT = 427, SWAY = 20 };                                    // the speed of the copy on the right, and how many ticks there and back takes
static const UBYTE sway[SWAY] = { 38, 46, 53, 59, 63, 64, 63, 59, 53, 46, 38, 30, 23, 17, 13, 12, 13, 17, 23, 30 };
static UWORD wide, bass_vol, bass_per; static const struct Start *bass;    // wide: for how many ticks it has had the bass's channel. The rest: what the bass should be playing
static volatile struct { const struct Cue *ask; UWORD left, cue, matters; } voice[2];   // left: ticks until it is over. ask: to be started at the next tick
enum { ALONE, MIXING, ENDING };                                            // the drums: played by the sound chip itself, mixed, and going back to the chip
enum { MIX_BYTES = 140, MIX_GROUP = 20 };
static struct {                                                            // the bytes left are counted in groups of 20
    const UBYTE *drum, *sound; UWORD drum_left, sound_left, vol, state, use, since, again; const struct Start *hit; UBYTE *buf[2];
    UWORD blocks, worst; ULONG cost;                                       // measuring, as for the music
} mix;
static UBYTE *nothing;                                                     // zeros, in chip memory
static const struct Start silent = { 0, 1, 0, 1 };

INLINE UBYTE *sound_of(UWORD n) { return n == X_BRAMBLES ? chip_brambles : (UBYTE *)chip_samples + SAMPLE_BYTES + ((ULONG)effects[n].at << 1); }   // the brambles are only there in the forest
static SMALL void cue(UWORD n) {                                           // called by the game, not by the interrupts
    if (n == C_BRAMBLES && stage != FOREST) return;
    const struct Cue *q = &cues[n]; UWORD v, fits = q->speed == DRUM_SPEED;
    if (n == C_LOOSE && voice[0].left && voice[0].cue == C_DRAW) v = 0;    // letting go ends the creak of the bow
    else if (n == C_LOOSE && voice[1].left && voice[1].cue == C_DRAW) v = 1;
    else if (fits && !voice[0].left) v = 0; else if (!voice[1].left) v = 1;
    else { v = !(fits && voice[0].matters <= voice[1].matters); if (voice[v].matters > q->matters) return; }
    voice[v].cue = n; voice[v].matters = q->matters; voice[v].left = 3 + divuw((ULONG)effects[q->sound].words * q->speed, 715909 * 5 / 50 / 2); voice[v].ask = q;
}
static SMALL void drum_starts(const struct Start *s) {                     // at every hit, so that the mixing can begin in the middle of one
    mix.hit = s; mix.since = 0; if (mix.state == MIXING) mix.again = 1; else if (mix.state) { mix.state = ALONE; hw.intena = INTF_AUD0; }
}
static SMALL void drum_from(ULONG at) { ULONG all = (ULONG)mix.hit->length << 1; mix.drum = music.samples + ((ULONG)mix.hit->at << 1) + at; mix.drum_left = at >= all ? 0 : divuw(all - at, MIX_GROUP); }
static SMALL void mix_block(UBYTE *to) {                                   // the next 140 bytes
    if (mix.again) { mix.again = 0; drum_from(0); }
    for (UWORD n = MIX_BYTES / MIX_GROUP; n;) {
        UWORD k = n; const UBYTE *d = nothing, *s = nothing;
        if (mix.drum_left) { d = mix.drum + (soft_drums - (music.samples + DRUMS_AT)); if (k > mix.drum_left) k = mix.drum_left; } if (mix.sound_left) { s = mix.sound; if (k > mix.sound_left) k = mix.sound_left; }
        { register UBYTE *a0 ASM("a0") = to; register const UBYTE *a1 ASM("a1") = s; register ULONG d0 ASM("d0") = k; register const UBYTE *a2 ASM("a2") = d; __asm volatile("jsr mix_fast" : "+a"(a0), "+a"(a1), "+d"(d0), "+a"(a2) : : "d1", "cc", "memory"); }
        UWORD b = k * MIX_GROUP; to += b; n -= k; if (mix.drum_left) { mix.drum_left -= k; mix.drum += b; } if (mix.sound_left) { mix.sound_left -= k; mix.sound += b; }
    }
}
static __attribute__((interrupt)) void mix_interrupt(void) {               // a block has just begun to play: get the next one ready
    __asm volatile("move.w #0x2600,%sr"); UWORD t = timer(); hw.intreq = INTF_AUD0; hw.intreq = INTF_AUD0; volatile struct AudChannel *a = hw.aud;
    if (mix.state == ENDING) { a->ac_vol = mix.vol; a->ac_ptr = (UWORD *)music.samples; a->ac_len = 1; mix.state = ALONE; hw.intena = INTF_AUD0; }   // the rest of the drum has begun, at its own loudness
    else if (!mix.sound_left && !mix.again) {                              // the effect is over: the sound chip plays the rest of the drum
        if (mix.drum_left) { a->ac_ptr = (UWORD *)mix.drum; a->ac_len = mix.drum_left * (MIX_GROUP / 2); } else { a->ac_ptr = (UWORD *)music.samples; a->ac_len = 1; }
        mix.state = ENDING;
    } else { UBYTE *b = mix.buf[mix.use]; mix.use ^= 1; mix_block(b); a->ac_ptr = (UWORD *)b; a->ac_len = MIX_BYTES / 2; }
    t = timer() - t; mix.cost += t; mix.blocks++; if (t > mix.worst) mix.worst = t;
}
static SMALL UWORD voices_tick(void) {                                     // starts what the game has asked for. Gives the channels to be switched on again
    UWORD off = 0; const struct Cue *q; if (mix.since < 999) mix.since++;
    for (UWORD v = 0; v < 2; v++) if (voice[v].left) voice[v].left--;
    if (wide && (voice[ECHO_VOICE].ask || !voice[ECHO_VOICE].left)) {      // the bass gets its channel back, in the part of its sample that repeats
        volatile struct AudChannel *a = hw.aud + 2; wide = 0; hw.dmacon = 4; off = 4; const struct Start *s = music_loop[2] = bass ? bass : &silent;
        a->ac_ptr = (UWORD *)(music.samples + ((ULONG)s->loop << 1)); a->ac_len = s->loop_length; if (bass) { a->ac_per = bass_per; a->ac_vol = bass_vol; }
    }
    if (wide) { hw.aud[3].ac_vol = sway[wide % SWAY]; hw.aud[2].ac_vol = sway[(wide + SWAY / 2) % SWAY]; wide++; }
    if ((q = voice[ECHO_VOICE].ask)) {
        voice[ECHO_VOICE].ask = 0; volatile struct AudChannel *a = hw.aud + 3; hw.dmacon = 8; off |= 8; music_loop[3] = &silent;
        a->ac_ptr = (UWORD *)sound_of(q->sound); a->ac_len = effects[q->sound].words; a->ac_per = q->speed; a->ac_vol = q->volume;
        if (q->sound == X_SHRIEK) { a->ac_vol = sway[0]; hw.dmacon = 4; off |= 4; music_loop[2] = &silent; wide = 1; a--; a->ac_ptr = (UWORD *)(music.samples + SAMPLE_BYTES) + effects[X_SHRIEK].at; a->ac_len = effects[X_SHRIEK].words; a->ac_per = SHRIEK_RIGHT; a->ac_vol = sway[SWAY / 2]; }
    }
    if ((q = voice[DRUM_VOICE].ask)) {
        voice[DRUM_VOICE].ask = 0; mix.sound = sound_of(q->sound); mix.sound_left = effects[q->sound].words / (MIX_GROUP / 2);
        if (mix.state != MIXING) {
            volatile struct AudChannel *a = hw.aud; hw.intena = INTF_AUD0; hw.dmacon = 1; off |= 1; music_loop[0] = 0;
            if (mix.hit) drum_from((ULONG)mix.since * TICK_BYTES & ~3); else mix.drum_left = 0;
            mix.state = MIXING; mix.again = 0; mix.use = 1; mix_block(mix.buf[0]); a->ac_ptr = (UWORD *)mix.buf[0]; a->ac_len = MIX_BYTES / 2; a->ac_per = DRUM_SPEED; a->ac_vol = 64;
        }
    }
    return off;
}
static SMALL void voices_stop(void) { hw.intena = INTF_AUD0; memset((void *)voice, 0, sizeof voice); mix.state = ALONE; mix.hit = 0; mix.again = mix.sound_left = 0; wide = 0; bass = 0; }
