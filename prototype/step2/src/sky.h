// The village's sky: smoke that rises and sways from what burns in the street, the picture of the crossing below it, and embers. The picture and all of its colours are from art/village/crossing.py.
// Down to line SPLIT - 3 both planes of the back layer show the same picture, which is one bitplane of smoke. Below it they show the crossing, which stays where it is on the screen.
// The copper moves the smoke line by line, and nothing is redrawn. It scrolls the back layer on odd lines, and when that passes 16 pixels, the modulo of the line before moves it by a word.
// Line SPLIT - 2 moves the second plane to the picture, and line SPLIT puts it in its place. Those three lines are the same dark as the sky. The third plane starts at line THIRD, as there is nothing in it above that.
// Every line of the water is one of the picture's, from the bottom up, or a streak. The modulo picks it, and the scroll moves it, so the river ripples without drawing anything.
enum { SMOKE_LINES = SPLIT - 2, PIC_ROW = 42, PIC_LINE = PIC_ROW * 3, PIC_AT = 7 << 4 };   // PIC_AT: the scroll that puts the picture in its place
static WORD ground_at(WORD x);
static UWORD risen, sway_at, sway_words[64 * BENDS];                                 // the line of the smoke's picture that is its top one now, and how far on the wind is
// Each plume belongs to something that burns. It winds like two waves, one twice as fast, whose speeds keep changing. So does its width, and its two edges are rough.
// It has a strip of its own, 64 pixels wide, where it goes on all the time. A new line starts every 4 updates and stays in its place there, and the lines before it are the ones above it. Its pixels appear a few at a time while it rises through AGES lines, first in the middle, so it is thin where it starts.
// The smoke's picture is a ring of SMOKE_ROWS lines that moves up a line every 4 updates, and goes with the street. When something that burns is about to come into view, the blitter copies its plume there, all of it at once. So it never has to grow while someone looks. When it has gone out of view it is taken away again, and its plume goes to the next one along the street.
enum { PLUMES = 4, AGES = 24, KEPT = 32, STRIP_LINES = 128, MIDDLE = 27, SKY_TOP = 4, CLOSE_BY = 8 };   // MIDDLE: where the smoke starts in the 64 pixels. The sway is 7 more, on average. SKY_TOP: the lowest v.y there is, so the line of the map that the ring starts at. CLOSE_BY: how far out of view it is copied
struct Plume { UBYTE source, shown; BYTE rough[2]; UWORD foot, word, at[4], by[4]; ULONG *strip, kept[KEPT][2]; };   // foot: the line of the ring's picture it starts at, from the top. word: where it is there
static struct Plume plume[PLUMES]; static ULONG *plume_strip[PLUMES], edge[65][2], appear[AGES][16], cone[AGES][2]; static UWORD smoke_seed, smoke_turn, smoke_row, first_source, *water_chip;   // smoke_row counts the lines that have been started
INLINE ULONG smoke_rnd(void) { UWORD s = smoke_seed; s ^= s << 7; s ^= s >> 9; s ^= s << 8; ULONG a = s; s ^= s << 7; s ^= s >> 9; s ^= s << 8; smoke_seed = s; return a << 16 | s; }
INLINE const ULONG *edge_at(WORD x) { return edge[x < 0 ? 0 : x > 64 ? 64 : x]; }
INLINE void plume_span(ULONG *to, WORD l, WORD r, ULONG f, ULONG g) { if (l < r) { const ULONG *m = edge_at(l), *n = edge_at(r); to[0] |= m[0] & ~n[0] & f; to[1] |= m[1] & ~n[1] & g; } }
static void plume_line(struct Plume *p) {                      // the next line of a plume
    ULONG *k = p->kept[smoke_row & (KEPT - 1)]; k[0] = k[1] = 0; ULONG g = smoke_rnd(); UWORD i = g & 3;
    static const UWORD usual[4] = { 480, 1000, 1150, 2100 }; p->by[i] = usual[i] + (WORD)(((WORD)(g >> 2 & 255) - 128) * (i & 1 ? 5 : 3));
    WORD wave[4]; for (i = 0; i < 4; i++) wave[i] = smoke_sine[(p->at[i] += p->by[i]) >> 10];
    WORD x = MIDDLE + ((wave[0] * 4 + wave[1] * 2) >> 7), w = smoke_from[p->source].size * (WORD)(256 + wave[2] + (wave[3] >> 1)) >> 6;   // eighths of a pixel
    for (i = 0; i < 2; i++) { WORD e = p->rough[i] + (WORD)(g >> 10 & 15) - 7 + (g >> 18 & 1); g >>= 4; e -= e >> 3; p->rough[i] = e; }
    WORD l = x - ((w + (w * p->rough[0] >> 5)) >> 3), r = x + ((w + (w * p->rough[1] >> 5)) >> 3); g = smoke_rnd(); ULONG h = smoke_rnd();
    plume_span(k, l - 5, r + 5, g & h & h >> 5, g & ~h & g >> 7); plume_span(k, l - 2, r + 2, g, h); plume_span(k, l, r, 0xffffffff, 0xffffffff);
}
// A line of the smoke's picture is 2 words, then 384 pixels, then the same again. The 2 words are the end of the 384. Of the last words of a line only the first 20 of the second 384 pixels' are ever seen, so a plume that runs over the end of the first ones can also be there twice: the other time it starts before its line, where nobody looks
INLINE UBYTE *ring_at(UWORD row) { return CHIP_SMOKE + muluw(row, SMOKE_ROW) + 4; }
INLINE WORD again(UWORD word) { return word < 20 ? 48 : -48; }
static void plume_show(struct Plume *p) {                      // copies all of it
    UWORD lines = p->foot + 1; if (lines > STRIP_LINES) lines = STRIP_LINES;
    UWORD to = p->foot + 1 - lines + risen, from = (smoke_row + 1 - lines) & (STRIP_LINES - 1); if (to >= SMOKE_ROWS) to -= SMOKE_ROWS; p->shown = 1;
    while (lines) {
        UWORD n = lines; if (n > SMOKE_ROWS - to) n = SMOKE_ROWS - to; if (n > STRIP_LINES - from) n = STRIP_LINES - from;
        UBYTE *d = ring_at(to) + p->word * 2; blit_copy(d, p->strip + from * 2, 4, n, SMOKE_ROW - 8, 0); blit_copy(d + again(p->word), p->strip + from * 2, 4, n, SMOKE_ROW - 8, 0);
        lines -= n; to += n; if (to == SMOKE_ROWS) to = 0; from = (from + n) & (STRIP_LINES - 1);
    }
}
static void plume_hide(struct Plume *p) {
    UBYTE *d = ring_at(0) + p->word * 2; p->shown = 0;
    for (UWORD i = 0; i < 2; i++, d += again(p->word)) { volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x01000000; TWO(bltafwm) = ~0UL; chips->bltdmod = SMOKE_ROW - 8; chips->bltdpt = d; chips->bltsize = SMOKE_ROWS << 6 | 4; }
}
static void plume_goes_to(struct Plume *p, UWORD s) {
    const struct Source *q = smoke_from + s; UWORD x = START * 256 + q->x; if (p->shown) plume_hide(p);
    p->source = s; p->word = (x - 34) / 16 % (BACK_W / 16); p->foot = GROUND - ground_at(x) - q->up - SKY_TOP; if (p->word == 19 || p->foot >= SMOKE_ROWS - 1) stats.fault |= 64;
}
static void smoke_follow(WORD x) {                             // the plumes go along with the view. x: its left edge
    while (first_source < SOURCES - PLUMES && x > START * 256 + ((smoke_from[first_source].x + smoke_from[first_source + PLUMES].x - 320) >> 1) + 8) { plume_goes_to(plume + (first_source & (PLUMES - 1)), first_source + PLUMES); first_source++; }
    while (first_source && x < START * 256 + ((smoke_from[first_source - 1].x + smoke_from[first_source - 1 + PLUMES].x - 320) >> 1) - 8) { first_source--; plume_goes_to(plume + (first_source & (PLUMES - 1)), first_source); }
    for (struct Plume *p = plume; p != plume + PLUMES; p++) if (p->shown) { WORD at = START * 256 + smoke_from[p->source].x - x; if (at < -26 - CLOSE_BY || at > 342 + CLOSE_BY) plume_hide(p); }   // first the ones that go, as another may need the same place
    for (struct Plume *p = plume; p != plume + PLUMES; p++) if (!p->shown) { WORD at = START * 256 + smoke_from[p->source].x - x; if (at > -24 - CLOSE_BY && at < 340 + CLOSE_BY) plume_show(p); }
}
static void smoke_step(void) {
    UWORD turn = smoke_turn++ & (PLUMES - 1);
    if (!turn) { smoke_row++; ULONG *c = (ULONG *)(ring_at(risen) - 4); if (++risen == SMOKE_ROWS) risen = 0; for (UWORD i = SMOKE_ROW / 4; i; i--) *c++ = 0; for (UWORD i = 0; i < PLUMES; i++) { ULONG *s = plume[i].strip + (smoke_row & (STRIP_LINES - 1)) * 2; s[0] = s[1] = 0; } }   // the line that was at the top is now the lowest
    struct Plume *p = plume + turn; plume_line(p); UWORD n = smoke_row, at = p->foot + risen; if (at >= SMOKE_ROWS) at -= SMOKE_ROWS;
    UBYTE *c = ring_at(at) + p->word * 2, *low = CHIP_SMOKE; const WORD by = again(p->word); const ULONG *in = cone[0]; const UWORD shown = p->shown;
    for (const ULONG *t = appear[0]; t < appear[AGES]; t += 48, in += 6) {   // every third line: the others have their turn when it has moved up
        const ULONG *k = p->kept[n & (KEPT - 1)]; ULONG m = t[n & 15], a = k[0] & m & in[0], b = k[1] & m & in[1], *s = p->strip + (n & (STRIP_LINES - 1)) * 2;
        a |= s[0]; s[0] = a; b |= s[1]; s[1] = b; if (shown) { ((ULONG *)c)[0] = a; ((ULONG *)c)[1] = b; ULONG *d = (ULONG *)(c + by); d[0] = a; d[1] = b; }
        n -= 3; c -= SMOKE_ROW * 3; if (c < low) c += SMOKE_BYTES;
    }
}
static SMALL void smoke_setup(void) {
    for (UWORD i = 0; i <= 64; i++) { edge[i][0] = i < 32 ? 0xffffffff >> i : 0; edge[i][1] = i <= 32 ? 0xffffffff : i < 64 ? 0xffffffff >> (i - 32) : 0; }
    memset(cone, 0, sizeof cone); for (UWORD i = 0; i < AGES; i++) plume_span(cone[i], MIDDLE - 3 - i, MIDDLE + 3 + i, 0xffffffff, 0xffffffff);
    for (UWORD i = 0; i < 64 * BENDS; i++) sway_words[i] = smoke_sway[i] << 4;
    smoke_seed = 0x3b1d;
    memset(appear, 0, sizeof appear); for (UWORD y = 0; y < 16; y++) for (ULONG bit = 1; bit; bit <<= 1) { ULONG g = smoke_rnd() ^ smoke_rnd() >> 7, a = ((g >> 21 ^ g >> 3) & 31) * (AGES - 2) >> 5, b = ((g >> 26 ^ g >> 12) & 31) * (AGES - 2) >> 5; if (b < a) a = b; for (; a < AGES; a++) appear[a][y] |= bit; }   // more of them early on
    for (UWORD i = 0; i < PLUMES; i++) plume_strip[i] = chip(STRIP_LINES * 8);
    water_chip = chip(sizeof ripple); memcpy(water_chip, ripple, sizeof ripple);
}
static SMALL void smoke_start(void) {                         // when it is known where the ground is. They are all there from the start
    memset(plume, 0, sizeof plume); for (UWORD i = 0; i < PLUMES; i++) { struct Plume *p = plume + i; p->strip = plume_strip[i]; memset(p->strip, 0, STRIP_LINES * 8); plume_goes_to(p, i); for (UWORD k = 0; k < 4; k++) p->at[k] = smoke_rnd(); }
    first_source = risen = smoke_turn = smoke_row = 0; for (UWORD i = 0; i < (STRIP_LINES + AGES) * PLUMES; i++) smoke_step();
}
// On each line, where the first of the two words that change is, the second, and the modulo
INLINE UWORD *back_slot(struct CopList *l, UWORD y) { return line_at(l, y) + 4; }
INLINE UWORD *step_slot(struct CopList *l, UWORD y) { return line_at(l, y) + 27; }
enum { SLOT_B = 9 };
static void patch_back(struct CopList *l, const struct View *v) {
    const UWORD front = -v->x & 15, add = front << 4 | front; UWORD bw = ((v->x + 15) >> 4) - 1; while (bw >= BACK_W / 16) bw -= BACK_W / 16;
    struct Moved *m = l->steps; while (m != l->moves) { m--; *m->at = m->was; }              // the modulos: first as they were without the changes below
    // The scroll of the back layer is the high half of the byte. What it has over 16 goes to the modulo of the line before
    const UWORD *w = sway_words + muluw(sway_at, BENDS), limit = 256 - add; UWORD c = *w++, over = c >= limit; *l->scroll = (UBYTE)(c + add);
    UWORD first = risen + v->y - SKY_TOP; if (first >= SMOKE_ROWS) first -= SMOKE_ROWS;
    ULONG smoke = (ULONG)ring_at(first) + bw * 2; if (over) smoke -= 2; put_ptr(l->planes + 4, smoke); put_ptr(l->planes + 12, smoke);
    { UBYTE *d = (UBYTE *)(back_slot(l, 1) + 1) + 1; UWORD n = BENDS - 1, now = over;   // one loop for the lines that stay below 16 pixels, and one for the others
      for (;;) {
          if (!now) { while (c = *w, c < limit) { w++; c += add; *d = c; d += BLOCK_S * 4; if (!--n) break; } } else { while (c = *w, c >= limit) { w++; c += add; *d = c; d += BLOCK_S * 4; if (!--n) break; } }
          if (!n) break; now ^= 1; UWORD *p = (UWORD *)(d - 1) - 5 - (BLOCK_S - 27); m->at = p; m->was = *p; m++; *p += now ? -2 : 2;
      } over = now; }
    UWORD y = SMOKE_ROWS - first, end = first + SMOKE_LINES;   // the line where the ring starts again
    if (y < SMOKE_LINES) { UWORD *p = step_slot(l, y - 1); m->at = p; m->was = *p; m++; *p -= SMOKE_BYTES; end -= SMOKE_ROWS; }
    const ULONG pic = (ULONG)back_chip; { UWORD *p = step_slot(l, SMOKE_LINES - 1); m->at = p; m->was = *p; m++; *p += (UWORD)(pic - ((ULONG)ring_at(0) + muluw(end, SMOKE_ROW) + bw * 2 - (over ? 2 : 0))); }   // to the picture, which can be in the next 64 KB: the modulo gets both planes there, and then the copper sets the low half of the address for the second one
    l->steps = m; back_slot(l, SPLIT - 2)[1] = pic + PIC_ROW; put_ptr(l->planes + 20, pic + (THIRD - (SPLIT - 2)) * PIC_LINE + PIC_ROW * 2); back_slot(l, SPLIT)[1] = PIC_AT | front;
    volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x09fc0000; TWO(bltafwm) = ~0UL; chips->bltbdat = front; chips->bltamod = 0; chips->bltdmod = BLOCK_S * 2 - 2;   // the water: how far each line is moved, together with the scroll of the front layer
    chips->bltapt = (APTR)(water_chip + muluw(cfg.tick >> 3 & 15, WATER_LINES)); chips->bltdpt = line_at(l, WATER_AT) + SLOT_B; chips->bltsize = WATER_LINES << 6 | 1;
}
// An ember is one pixel of sprite 6 or 7, above the figures: the copper places the sprite on the line before, gives it the pixel, and takes it away again.
// Each sprite's embers rise together, one behind the other, so two of them never want the same line. How far one has drifted depends on how high it is.
enum { EMBERS = 4, JUMPS = 16, EMBER_TOP = 3, EMBER_RUN = 192, OFF = 0x1fe0000 };   // EMBERS: for each sprite
static struct Rise { UWORD y, x; } rise[2][EMBERS];
static UWORD ember_seed; static BYTE *drift[2];
INLINE UWORD ember_rnd(void) { UWORD s = ember_seed; s ^= s << 7; s ^= s >> 9; s ^= s << 8; return ember_seed = s; }
static UWORD ember_x(void) { UWORD a = ember_rnd(); return 128 + (a & 255) + (a >> 9 & 63); }
static SMALL void embers_start(void) {
    ember_seed = 0x5a1d; for (UWORD k = 0; k < 2; k++) {
        drift[k] = chip(EMBER_TOP + EMBER_RUN + 4);
        for (UWORD i = 0; i < EMBERS; i++) { rise[k][i].y = EMBER_TOP + i * (EMBER_RUN / EMBERS) + ember_rnd() % (EMBER_RUN / EMBERS - 5); rise[k][i].x = ember_x(); }
        for (WORD y = 0; y < EMBER_TOP + EMBER_RUN + 4; y++) drift[k][y] = ember_swing[(k ? 128 : 64) + ((y * 3 >> k) & 63)] + ember_swing[y * (k ? 5 : 7) & 63] - ((EMBER_RUN - y) >> 3);   // the wind takes them to the left
    }
}
static void sky_step(UWORD t, UWORD over, UWORD busy) { if (!(t & (busy ? 3 : over))) smoke_step(); sway_at = t * 3 >> 4 & 63; }   // after a long update the smoke rises more slowly
static void embers_undo(struct CopList *l) {
    const struct Lit *q = l->lit, *e = l->lits; l->lits = l->lit; if (l->own) { *(ULONG *)l->own = OFF; l->own = 0; }
    for (; q != e; q++) { UBYTE *p = q->at; UWORD s = q->stride; *(ULONG *)p = OFF; p += s; *(UWORD *)(p + 6) = 0; *(UWORD *)(p + 10) = 0; }
}
INLINE struct Lit *embers_of(struct Lit *q, UBYTE *lines, UWORD low, UWORD red, const UWORD k) {
    struct Rise *e = rise[k]; const BYTE *way = drift[k]; UWORD up = k ? 1 : cfg.tick & 1; const ULONG place = k ? 0x1780000 : 0x1700000;
    for (UWORD n = EMBERS * 8; n; n -= 8, e++) {
        UWORD y = e->y - up; if (y < EMBER_TOP) { y += EMBER_RUN; e->x = ember_x(); } e->y = y; if (y >= low || !((y + n) & 28) || y - 1 == red) continue;   // it gutters now and then
        UWORD x = e->x + way[y]; if (x < 128 || x > 443) continue; UWORD bit = k ? 0xc000 : 0x8000; if (x & 1) bit >>= 1;   // the faster ones are nearer, and 2 pixels wide
        ULONG at = place | x >> 1;
        const UWORD s = BLOCK_S * 2; UBYTE *p = lines + slot_at[y - 1] + k * 12; *(ULONG *)p = at; q->at = p; q->stride = s; q++; p += s + 10; *(UWORD *)p = bit;
    }
    return q;
}
static void embers_draw(struct CopList *l) {
    // Their red is in the colour that the torch and the heroine's hair have as orange. The copper changes it back before the first of those
    WORD top = (l == list ? list[1] : list[0]).sprpos[1] >> 8, her_top = top ? top - TOP - JUMPS : 999; UWORD low = l->sw - 1, red = low + 1; if (low > LOW_LINES - 2) low = LOW_LINES - 2; UBYTE *lines = (UBYTE *)l->lines;
    if (her_top < EMBER_TOP) her_top = EMBER_TOP; if (her_top < (WORD)red) red = her_top; if (red > LOW_LINES - 2) red = LOW_LINES - 2;
    l->own = slots(l, red); l->own[0] = 0x1ba; l->own[1] = pal_hero[12];
    l->lits = embers_of(embers_of(l->lits, lines, low, red, 0), lines, low, 0xffff, 1);
}
