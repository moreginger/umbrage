// Not in the game yet: it waits for stage 3, and nothing includes it. See art/aurora/README.md for how to connect it.
// The aurora, for the tower. It does for that stage what sky.h does for the village. The pictures, tables and a model of all this are in art/aurora/aurora.py.
// Lines 0 to SPLIT - 3 of the screen show a picture of AUR_PLANES bitplanes that doesn't scroll. Below it is the back layer, as in the village.
// Two curtains hang in it. Each is a row of joints, 8 pixels apart, with a height and a brightness that waves and noise move. Between two joints goes a strip of 8 pixels, drawn in advance for each pair of brightnesses and each slope.
// A column of 16 pixels is put together out of sight and then copied in, while the processor would only be waiting for the beam, so when there is less time the aurora moves more slowly. It moves on a step each time all 21 columns have been drawn, and the steps are always the same size.
// A few streaks drift along the curtains. Each fades in, moves for a while, and fades away, sooner if the curtain does so there. Then another comes somewhere else.
// The colours drift as well: the copper's are changed a few lines at a time, so a change runs down the screen.
enum { SMOKE_LINES = SPLIT - 2, AUR_ROW = 42, AUR_LINE = AUR_ROW * AUR_PLANES, AUR_MOD = AUR_LINE - AUR_ROW, AUR_WORDS = 21, AUR_LOW = AUR_ROWS - 4, STRIP = AUR_TALL * AUR_PLANES * 2 };
#ifndef AUR_MOST
#define AUR_MOST 5                                               // the most columns in an update
#endif
static UWORD line_aur[AUR_ROWS + 1];
static UWORD aur_at, aur_left, aur_phase[12], aur_across[AUR_WORDS][12]; static UBYTE aur_from[AUR_WORDS], aur_to[AUR_WORDS]; static UBYTE *aur_buf;   // aur_left: how many columns may still be drawn in this update. aur_from, aur_to: the lines of each that have something in them. aur_phase: where each wave is now, and aur_across what to add to that for each column
static const UBYTE *aur_strip[AUR_NONE + 2];
volatile struct { ULONG columns, updates, ticks; UWORD none, most; } aur_stats;   // ticks: as in stats, the time all the columns took
struct Hung { WORD top; UWORD strip[2]; WORD down[2]; };          // one curtain in one column. top: its first line. strip: the left one and the right one. down: how many lines of each are left out at the top
// The edges of a curtain at the three joints of the column, and the strips that go between them. False if it isn't there at all
INLINE UWORD hang(struct Hung *h, const UWORD k, UWORD w) {
    const UWORD *p = aur_phase + k * 6, *x = aur_across[w] + k * 6, *q = aur_moves + k * 18, *cloud = aur_clouds + k * 256; const BYTE *wave = aur_waves + k * 768; const WORD *lean = aur_edges + k * AUR_JOINTS + w * 2;
    UWORD a = p[0] + x[0], b = p[1] + x[1], c = p[2] + x[2], d = p[3] + x[3], e = p[4] + x[4], f = p[5] + x[5]; WORD edge[3]; const UBYTE *lit[3];   // lit: its row of the table of brightnesses, at its place in it
#define JOINT(i) edge[i] = (lean[i] + wave[a >> 8] + wave[256 + (b >> 8)] + wave[512 + (c >> 8)] + 4) >> 3 << 1; lit[i] = aur_level + cloud[d >> 8] + aur_rays[e >> 8] + aur_rays[256 + (f >> 8)];
#define ALONG a += q[0]; b += q[3]; c += q[6]; d += q[9]; e += q[12]; f += q[15];
    JOINT(0) ALONG JOINT(1) ALONG JOINT(2)
    WORD n = edge[1] - edge[0], m; if (n > 4) n = 4; else if (n < -4) n = -4; edge[1] = edge[0] + n; m = edge[2] - edge[1]; if (m > 4) m = 4; else if (m < -4) m = -4;
    UWORD g = (n < 0 ? -n : n) >> 1, i; i = lit[0][g] * AUR_LEVELS + lit[1][g]; h->strip[0] = aur_strip_at[i * 5 + (n >> 1) + 2];
    g = (m < 0 ? -m : m) >> 1; i = lit[1][g] * AUR_LEVELS + lit[2][g]; h->strip[1] = aur_strip_at[i * 5 + (m >> 1) + 2];
    if (n > 0) { h->top = edge[1] - AUR_UP; h->down[0] = n; h->down[1] = 0; } else { h->top = edge[0] - AUR_UP; h->down[0] = 0; h->down[1] = -n; }   // they start at the lower one's top. The lines of the other above that are empty, and so are those after its end, as another strip's top follows
    return h->strip[0] != AUR_NONE || h->strip[1] != AUR_NONE;
}
// The streaks. wide: which of the two pictures. drop: how far it reaches below the curtain. light: how bright it is now, 0 for not there. life: how many more rounds before it fades
static struct Streak { WORD x, speed, top; UWORD light, life, wide, drop, col, shift; } streaks[AUR_STREAKS];   // x, speed: in 64ths of a pixel. col: its first column, or 99
static UWORD aur_random, aur_round, aur_due;
static UWORD aur_chance(void) { UWORD r = aur_random; r ^= r << 7; r ^= r >> 9; r ^= r << 8; return aur_random = r; }
// Once for each time all of the picture is drawn: the curtains and the streaks move on
static void aur_move(void) {
    aur_due = 0; aur_round++; for (UWORD i = 0; i < 12; i++) aur_phase[i] += aur_moves[i * 3 + 1];
    for (UWORD n = 0; n < AUR_STREAKS; n++) {
        struct Streak *s = streaks + n; UWORD k = n & 1, fresh = 0;
        if (!s->light) {
            if (s->life) { s->life--; s->col = 99; continue; }            // while it isn't there, life is how long until the next one
            UWORD r = aur_chance(); s->x = 512 + muluw(r & 255, 77); s->speed = 28 + (r >> 8 & 31); if (k) s->speed = -s->speed; r = aur_chance(); s->wide = (r & 3) == 0; s->drop = (r >> 4 & 3) + (r >> 6 & 3); fresh = 1;   // all of a curtain's go the way that its light does: to the right in the first, to the left in the second
        } else s->x += s->speed;
        UWORD x = s->x >> 6; if (s->x < 0 || x >= 328) { s->light = 0; s->life = 20; s->col = 99; continue; }
        UWORD i = (x + 3) >> 3, w = i >> 1, q = (x + 3) & 7; const UWORD *p = aur_phase + k * 6, *o = aur_across[w] + k * 6, *m = aur_moves + k * 18; const BYTE *wave = aur_waves + k * 768; const WORD *lean = aur_edges + k * AUR_JOINTS + w * 2;
        UWORD a = p[0] + o[0], b = p[1] + o[1], c = p[2] + o[2]; WORD e[3];
        for (UWORD j = 0; j < 3; j++) { e[j] = (lean[j] + wave[a >> 8] + wave[256 + (b >> 8)] + wave[512 + (c >> 8)] + 4) >> 3 << 1; if (j) { WORD d = e[j] - e[j - 1]; if (d > 4) e[j] = e[j - 1] + 4; else if (d < -4) e[j] = e[j - 1] - 4; } a += m[0]; b += m[3]; c += m[6]; }
        UWORD cloud = aur_clouds[k * 256 + ((UWORD)(p[3] + o[3] + (i & 1 ? m[9] : 0)) >> 8)] / 20, most = cloud / 3;
        if (fresh) { if (most < 3) { s->life = 3; s->col = 99; continue; } s->light = 1; s->life = 10 + (aur_chance() & 15); }   // only where there is a curtain to be seen
        else { if (s->life) s->life--; if (!s->life) most = 0; if ((aur_round + n) & 1) { if (s->light < most) s->light++; else if (s->light > most) s->light--; if (!s->light) { s->life = 8 + (aur_chance() & 31); s->col = 99; continue; } } }
        s->top = e[i & 1] + ((e[(i & 1) + 1] - e[i & 1]) * (WORD)q >> 3) + (s->drop * s->light >> 2) - AUR_UP;   // it reaches down as it gets brighter
        s->col = x >> 4; s->shift = x & 15;
    }
}
// Two strips share a word. When one is in the wrong half, the blitter shifts it 8 pixels. From the right half to the left one it ends up a word later, so it starts a word further on
enum { AUR_STEP = AUR_PLANES * 2 };
INLINE const UBYTE *strip_from(const struct Hung *h, UWORD i, UWORD skip) { return aur_strip[h->strip[i]] + (h->down[i] + skip) * AUR_STEP + (!i && h->strip[0] & 1 ? 2 : 0); }
static void aur_column(void) {
    UWORD w = aur_at; aur_at += 8; if (aur_at >= AUR_WORDS) aur_at -= AUR_WORDS; if (!aur_at) aur_due = 1;   // neighbours are not drawn one after the other
    struct Hung one, two; UWORD first = hang(&one, 0, w), second = hang(&two, 1, w); WORD low = AUR_LOW, high = 0, y1 = 0, z1 = 0, y2 = 0, z2 = 0;
    if (first) { y1 = one.top < 0 ? 0 : one.top; z1 = one.top + AUR_TALL; if (z1 > AUR_LOW) z1 = AUR_LOW; low = y1; high = z1; }
    if (second) { y2 = two.top < 0 ? 0 : two.top; z2 = two.top + AUR_TALL; if (z2 > AUR_LOW) z2 = AUR_LOW; if (y2 < low) low = y2; if (z2 > high) high = z2; }
    const struct Streak *here[AUR_STREAKS]; UWORD found = 0;
    for (UWORD n = 0; n < AUR_STREAKS; n++) {
        const struct Streak *s = streaks + n; if (s->col != w && (s->col + 1 != w || s->shift <= 8)) continue;
        here[found++] = s; WORD y = s->top < 0 ? 0 : s->top, z = s->top + AUR_TALL; if (z > AUR_LOW) z = AUR_LOW; if (y < low) low = y; if (z > high) high = z;
    }
    WORD a = low < aur_from[w] ? low : aur_from[w], b = high > aur_to[w] ? high : aur_to[w]; aur_from[w] = low; aur_to[w] = high; if (a >= b) return;
    volatile struct Custom *chips = wait_blit(); UBYTE *to = CHIP_SMOKE + line_aur[a] + w * 2;
    TWO(bltafwm) = ~0UL; TWO(bltamod) = 0; TWO(bltcmod) = 0;                 // the last one is for B as well
#define SIZE(from, to) (((to) - (from)) * AUR_PLANES << 6 | 1)
    if (first) {                                                         // both strips of the first curtain at once: C holds a mask that says which one
        const UBYTE *l = strip_from(&one, 0, y1 - one.top), *r = strip_from(&one, 1, y1 - one.top);
        TWO(bltcon0) = 0x0de40000 | (one.strip[0] & 1 ? 0x80000000 : 0) | (one.strip[1] & 1 ? 0 : 0x8000); chips->bltcdat = 0xff00; chips->bltbpt = (APTR)r; chips->bltapt = (APTR)l; chips->bltdpt = aur_buf + y1 * AUR_STEP; chips->bltsize = SIZE(y1, z1);
        if (a < y1) { wait_blit(); TWO(bltcon0) = 0x01000000; chips->bltdpt = aur_buf + a * AUR_STEP; chips->bltsize = SIZE(a, y1); }
        if (z1 < b) { wait_blit(); TWO(bltcon0) = 0x01000000; chips->bltdpt = aur_buf + z1 * AUR_STEP; chips->bltsize = SIZE(z1, b); }
    } else { TWO(bltcon0) = 0x01000000; chips->bltdpt = aur_buf + a * AUR_STEP; chips->bltsize = SIZE(a, b); }
    if (second) {                                                        // the second is laid over it, a strip at a time. The other one goes straight to the screen
        const UBYTE *l = strip_from(&two, 0, y2 - two.top), *r = strip_from(&two, 1, y2 - two.top); UBYTE *mid = aur_buf + y2 * AUR_STEP; UWORD size = SIZE(y2, z2);
        wait_blit(); if (two.strip[0] & 1) { TWO(bltcon0) = 0x8bfa0000; TWO(bltafwm) = 0x00ff00ff; } else { TWO(bltcon0) = 0x0bfa0000; TWO(bltafwm) = 0xff00ff00; }
        chips->bltcpt = mid; chips->bltapt = (APTR)l; chips->bltdpt = mid; chips->bltsize = size;
        wait_blit(); if (two.strip[1] & 1) { TWO(bltcon0) = 0x0bfa0000; TWO(bltafwm) = 0x00ff00ff; } else { TWO(bltcon0) = 0x8bfa0000; TWO(bltafwm) = 0xff00ff00; }
        chips->bltcpt = mid; chips->bltapt = (APTR)r;
        if (found) { chips->bltdpt = mid; chips->bltsize = size; goto all; }
        chips->bltdmod = AUR_ROW - 2; chips->bltdpt = CHIP_SMOKE + line_aur[y2] + w * 2; chips->bltsize = size;
        wait_blit(); TWO(bltcon0) = 0x09f00000; TWO(bltafwm) = ~0UL;
        if (z2 < b) { chips->bltapt = aur_buf + z2 * AUR_STEP; chips->bltdpt = CHIP_SMOKE + line_aur[z2] + w * 2; chips->bltsize = SIZE(z2, b); }
        if (a < y2) { wait_blit(); chips->bltapt = aur_buf + a * AUR_STEP; chips->bltdpt = to; chips->bltsize = SIZE(a, y2); }
    } else {
all:    for (UWORD n = 0; n < found; n++) {                                  // the streaks go over both. The bits that belong to the other column are masked out. The right part is done backwards, as the blitter then shifts to the left
            const struct Streak *s = here[n]; WORD y = s->top < 0 ? 0 : s->top, z = s->top + AUR_TALL; if (z > AUR_LOW) z = AUR_LOW; UWORD h = s->shift, m; if (y >= z) continue;
            const UBYTE *from = chip_strips + AUR_STREAK_AT + muluw((s->wide ? AUR_LEVELS - 1 : 0) + s->light - 1, STRIP) + (y - s->top) * AUR_STEP; UBYTE *mid = aur_buf + y * AUR_STEP;
            wait_blit();
            if (s->col == w) { TWO(bltcon0) = (ULONG)(h << 12 | 0x0bfa) << 16; m = 0xffff << h; }
            else { TWO(bltcon0) = (ULONG)((16 - h) << 12 | 0x0bfa) << 16 | 2; m = (1 << h) - 1; UWORD last = (z - y) * AUR_STEP - 2; from += last; mid += last; }
            chips->bltafwm = m; chips->bltalwm = m; chips->bltcpt = mid; chips->bltapt = (APTR)from; chips->bltdpt = mid; chips->bltsize = SIZE(y, z);
        }
        wait_blit(); TWO(bltcon0) = 0x09f00000; TWO(bltafwm) = ~0UL; chips->bltdmod = AUR_ROW - 2; chips->bltapt = aur_buf + a * AUR_STEP; chips->bltdpt = to; chips->bltsize = SIZE(a, b); }
    aur_stats.columns++;
}
INLINE UWORD aur_piece(void) { if (!aur_left) return 0; UWORD from = timer(); if (aur_due) aur_move(); else { aur_left--; aur_column(); wait_blit(); } from = timer() - from; aur_stats.ticks += from; if (from > aur_stats.most) aur_stats.most = from; return 1; }   // true if it did something
static void sky_step(UWORD t, UWORD busy) { (void)t; (void)busy; aur_stats.updates++; if (aur_left == AUR_MOST) aur_stats.none++; aur_left = AUR_MOST; }
// ---- shooting stars ----
#ifndef MET_SCENE
#define MET_SCENE 0                                              // 1: she stands still while the large one falls, to try it out as a scene
#endif
// They are sprites 6 and 7, in the lines above the beast and the brother, who need those sprites from their own top line down. How low a star can go is worked out for each update from where they and the heroine are: the copper gives each sprite a place and 16 pixels on every line, so a tail is a slanting row of short pieces. The colours are the heroine's cream and gold, and a red that is her orange lower down: the copper changes it.
// All of them come from one point beyond the top right corner, as in a real shower, so no two have quite the same slope. The large one breaks into four.
enum { MET_X = 430, MET_Y = -60, MET_ROWS = 128, MET_LOW = 118, MET_ROOM = 110, MET_MOST = 5, MET_GAP = 180, MET_BREAK = 58 };   // where they all come from. The lowest line, when nobody is in the way. The room the large one waits for. The least time between two. Where the large one breaks
#ifndef MET_LARGE
#define MET_LARGE 700                                            // for the test: the update when the large one comes. In the tower the last fight has to call meteor_large
#endif
static struct Meteor { WORD x, slope, first, y, speed, len; UWORD step, wide, less, life, fade, slow; } meteors[MET_MOST];   // x: where it started, in 64ths of a pixel. slope: the same, for each line. first: the line where it started. y, speed: in 8ths of a line. step: 7 * 256 / len. wide: the width behind the head, in 256ths of a pixel, and less: how much of that goes on each line. slow: how many more updates each step of the fading takes
static UWORD met_count, met_wait, met_large, met_time, met_flare, met_odd; static WORD met_flare_x, met_flare_y, met_from[2], met_to[2]; static UWORD met_both[2]; static UBYTE met_used[MET_ROWS];
static const UWORD met_bits[14][2] = { { 0xffff, 0xffff }, { 0xffff, 0xffff }, { 0xffff, 0x5555 }, { 0xffff, 0xaaaa }, { 0xffff, 0 }, { 0xffff, 0 }, { 0xaaaa, 0x5555 }, { 0x5555, 0xaaaa }, { 0, 0xffff }, { 0, 0xffff }, { 0, 0xaaaa }, { 0, 0x5555 }, { 0, 0x8888 }, { 0, 0x2222 } };   // from the head to the end of the tail: the high and the low word, on even lines and on odd ones
static const UWORD met_faint[14][2] = { { 0xffff, 0xffff }, { 0xffff, 0xffff }, { 0xffff, 0 }, { 0xffff, 0 }, { 0xaaaa, 0x5555 }, { 0x5555, 0xaaaa }, { 0, 0xffff }, { 0, 0xffff }, { 0, 0xeeee }, { 0, 0xbbbb }, { 0, 0xaaaa }, { 0, 0x5555 }, { 0, 0x8888 }, { 0, 0x4444 } };   // the same for a small one: it is red sooner
static const UWORD met_ones[2][16] = { { 0, 0x8000, 0xc000, 0xe000, 0xf000, 0xf800, 0xfc00, 0xfe00, 0xff00, 0xff80, 0xffc0, 0xffe0, 0xfff0, 0xfff8, 0xfffc, 0xfffe }, { 0, 0x4000, 0x6000, 0x7000, 0x7800, 0x7c00, 0x7e00, 0x7f00, 0x7f80, 0x7fc0, 0x7fe0, 0x7ff0, 0x7ff8, 0x7ffc, 0x7ffe, 0x7fff } };   // so many pixels, from an even place or an odd one
// One piece, up to 30 pixels wide. q: the line's six words. A line has room for two of 15
INLINE void met_piece(UWORD *q, UBYTE *used, WORD x, WORD w, const UWORD *m) {
    x += 128 - (w >> 1); if (x < 100 || x > 450) return;
    do { UWORD n = w > 15 ? 15 : w; if (*used == 2) return; UWORD *p = *used ? q : q + 6; ++*used; UWORD b = met_ones[x & 1][n]; *(ULONG *)p = (p == q ? 0x1700000 : 0x1780000) | x >> 1; p[3] = b & m[0]; p[5] = b & m[1]; x += n; w -= n; } while (w > 0);
}
static void met_new(struct Meteor *m, WORD x, WORD y, WORD slope, WORD speed, UWORD len, UWORD life, UWORD large) { UWORD steep = slope < 0 ? -slope : slope; m->x = x; m->first = y; m->y = y << 3; m->slope = slope; m->speed = speed; m->len = len; m->step = (UWORD)1792 / len; m->life = life; m->fade = m->slow = 0; m->wide = steep * (large ? 12 : 4) + (large ? 768 : 384); m->less = large ? m->wide / len : 0; }
static WORD met_slope(WORD x, WORD y) { return (WORD)((x - MET_X) * 64) / (WORD)(y - MET_Y); }
static void meteor_large(void) { met_new(meteors, 310 * 64, 1, met_slope(310, 1), 7, 46, 199, 1); met_count = 1; met_large = 1; }
static void meteor_setup(void) { met_count = met_large = met_time = met_flare = 0; met_wait = 60; met_from[0] = met_from[1] = MET_ROWS; met_to[0] = met_to[1] = 0; }
static WORD met_her = 150;                                       // her top line on the screen, from hero_step
// Before the figures are drawn: what this list showed goes from every line that they or the heroine need, and all of it if it isn't one small star. Then the red changes back to orange, a little above her
static UWORD met_red[2] = { 999, 999 }; static WORD met_clip; static UBYTE met_was[2][MET_ROWS];   // met_was: 1 more than the level that each line of a small one shows, 0 for none
static void meteor_clear(struct CopList *l, WORD sw) {
    UWORD i = l != list, *top = slots(l, 0); if (met_red[i] != 999) { UWORD r = met_red[i], *q = top + muluw(r, BLOCK); if (r < B_AT) { q[0] = 0x170; q[1] = aur_stars[r * 3]; } else { q[0] = 0x1fe; q[1] = 0; } }
    WORD red = met_her - 16; if (red > sw) red = sw; if (red > SKY_LINES - 2) red = SKY_LINES - 2; if (red < 2) red = 2; while (red < B_AT && aur_stars[red * 3]) red--;   // 16: she can be higher by the time this is shown. A line with a star has no room
    met_clip = red < MET_ROWS ? red : MET_ROWS;
    WORD y = met_from[i], to = met_to[i]; UWORD all = met_both[i] || met_large || !met_count; if (!all && y < met_clip) y = met_clip;
    if (y < to) {
        UWORD *q = top + muluw(y, BLOCK); const UWORD *s = aur_stars + y * 3; UBYTE *w = met_was[i] + y; met_to[i] = y;
        for (; y < to; y++, q += BLOCK) { if (y < B_AT) { q[1] = *s++; q[3] = *s++; q[5] = *s++; q[6] = 0x178; } else { q[0] = q[6] = 0x1fe; q[1] = q[3] = q[5] = 0; } q[7] = q[9] = q[11] = 0; *w++ = 0; }
    }
    if (all || met_from[i] >= met_to[i]) { met_from[i] = MET_ROWS; met_to[i] = 0; }
    met_red[i] = red; UWORD *q = top + muluw(red, BLOCK); q[0] = 0x1ba; q[1] = pal_hero[12];
}
static void meteor_step(struct CopList *l) {
    UWORD i = l != list; WORD clip = met_clip, low = clip - 2;     // clip: the first line that isn't free. low: where a star should burn out, over everybody's heads
    if (low > MET_LOW) low = MET_LOW;
    if (met_time < MET_LARGE) met_time++; else if (met_time == MET_LARGE && !met_count && low >= MET_ROOM) { met_time++; meteor_large(); }
    if (!met_count) {
        if (met_wait) met_wait--;
        else if (low >= 40) { UWORD r = aur_chance(); WORD x = 140 + (muluw(r & 255, 200) >> 8), y = 1 + (r >> 8 & 15); met_new(meteors, x * 64, y, met_slope(x, y), 6 + (r >> 12 & 3), 22 + (r >> 13), 32 + (aur_chance() & 31), 0); meteors[0].fade = 5; meteors[0].slow = 1; met_count = 1; met_wait = MET_GAP + (aur_chance() & 255); }
    }
    WORD from, to; UWORD *top = slots(l, 0);
    if (!met_count) return;
    met_both[i] = met_large;
    if (!met_large) {                                            // a small one is alone, so sprite 7 will do, and it goes faster
        struct Meteor *m = meteors; WORD y = m->y >> 3, n = y - m->first + 1, x = m->x + (WORD)(m->slope * (y - m->first)) + 8192, slope = m->slope; UWORD at = m->fade << 8, wide = m->wide >> 8, step = m->step, *q = top + muluw(y, BLOCK) + 6; if (n > m->len) n = m->len;
        WORD end = y - n + 1, last = met_from[i]; if (last > end) last = end; while (y >= clip) { y--; x -= slope; q -= BLOCK; at += step; }
        if (y >= last) {                                         // only the lines that look different from what this list showed last. A tail stays where it is
            met_from[i] = end; met_to[i] = y + 1; UBYTE *was = met_was[i] + y;
            for (; y >= last; y--, x -= slope, q -= BLOCK, at += step, was--) {
                UBYTE v = y < end || at >= 0x700 ? 0 : (at >> 8) + 1; if (v == *was) continue; *was = v; if (!v) { q[3] = q[5] = 0; continue; }
                UWORD p = (UWORD)x >> 6; const UWORD *k = met_faint[(v - 1) * 2 + (y & 1)]; if (p < 100 || p > 450) p = 0; UWORD b = met_ones[p & 1][wide]; *(ULONG *)q = 0x1780000 | p >> 1; q[3] = b & k[0]; q[5] = b & k[1];
            }
        }
        met_odd++; if (m->life && m->y < low << 3) { m->life--; m->y += m->speed; if (m->fade && met_odd & 1) m->fade--; } else if (!(met_odd & 3) && ++m->fade > 6) met_count = 0;   // it fades in, and out
        return;
    }
    memset(met_used, 0, sizeof met_used); from = MET_ROWS; to = 0;
    if (met_flare) {                                             // the flash as it breaks
        WORD r = (met_flare >> 1) + 1, y = met_flare_y - r; UWORD *q = top + muluw(y, BLOCK); if (y < from) from = y; if (met_flare_y + r >= to) to = met_flare_y + r + 1;
        for (WORD d = -r; d <= r; d++, y++, q += BLOCK) if (y < clip) met_piece(q, met_used + y, met_flare_x, d ? (r - (d < 0 ? -d : d)) * 2 + 1 : r * 4 + 3, met_bits[(met_flare < 4 ? 4 : 0) + (y & 1)]); met_flare--;
    }
    struct { UWORD *q; WORD x, y; UWORD at, wide, left; } now[MET_MOST], *h = now;
    for (UWORD pass = 0; pass < 2; pass++) {                     // the heads first, as a line only has room for two pieces
        const struct Meteor *m = meteors; h = now;
        for (UWORD k = met_count; k; k--, m++, h++) {
            if (!pass) {
                WORD y = m->y >> 3, n = y - m->first + 1; if (n > m->len) n = m->len; if (m->fade > 6) n = 0; h->left = n; if (!n) continue;
                h->y = y; h->x = m->x + (WORD)(m->slope * (y - m->first)); h->q = top + muluw(y, BLOCK); h->at = m->fade << 8; h->wide = m->wide; while (n && y >= clip) { n--; y--; h->x -= m->slope; h->q -= BLOCK; h->at += m->step; h->wide -= m->less; } h->y = y; h->left = n; if (!n) continue; if (y >= to) to = y + 1; if (y - n + 1 < from) from = y - n + 1;
                if (met_large == 1) { static const UBYTE ball[4] = { 13, 11, 9, 5 }; UWORD *q = h->q; for (UWORD d = 0; d < 4 && y + 1 + (WORD)d < clip; d++) { q += BLOCK; met_piece(q, met_used + y + 1 + d, h->x >> 6, ball[d], met_bits[(d > 2 ? 4 : 0) + ((y + 1 + d) & 1)]); } if (y + 5 > to) to = y + 5; }   // the lower half of its head
            }
            UWORD n = h->left; if (!n) continue; if (!pass && n > 4) n = 4; h->left -= n;
            WORD x = h->x, y = h->y, slope = m->slope; UWORD at = h->at, wide = h->wide, step = m->step, less = m->less, *q = h->q; UBYTE *used = met_used + y;
            for (; n; n--) {
                UWORD level = at >> 8; if (level > 6) { h->left = 0; break; }
                UWORD w = wide >> 8; if (met_large == 1 && !pass && w < 7 + n * 2) w = 7 + n * 2;
                met_piece(q, used, x >> 6, w, met_bits[level * 2 + (y & 1)]);
                x -= slope; y--; used--; q -= BLOCK; at += step; wide -= less;
            }
            h->x = x; h->y = y; h->at = at; h->wide = wide; h->q = q;
        }
    }
    if (to > clip) to = clip; met_from[i] = from; met_to[i] = to; UWORD some = met_flare;
    for (UWORD k = 0; k < met_count; k++) {                      // they move
        struct Meteor *m = meteors + k; if (m->life && m->y < low << 3) { m->life--; m->y += m->speed; } else if (m->fade < 7 && !(met_odd & m->slow)) m->fade++;
        if (m->fade < 7) some = 1;
    }
    met_odd++;
    if (met_large == 1 && meteors[0].y >= MET_BREAK << 3) {      // the large one's tail stays where it is, and fades
        static const UBYTE part[4][4] = { { 34, 9, 28, 60 }, { 58, 8, 24, 48 }, { 84, 6, 18, 36 }, { 122, 5, 14, 42 } };   // each one's slope in 64ths of the large one's, its speed, the length of its tail, and how long it lasts
        struct Meteor *was = meteors + 4; *was = meteors[0]; WORD y = was->y >> 3, x = was->x + (WORD)(was->slope * (y - was->first)); was->life = 0; was->slow = 3; met_flare_x = x >> 6; met_flare_y = y; met_flare = 6; met_large = 2; met_count = 5;
        for (UWORD k = 0; k < 4; k++) { met_new(meteors + k, x, y, (WORD)(was->slope * part[k][0]) >> 6, part[k][1], part[k][2], part[k][3], 0); meteors[k].slow = 3; }
    }
    if (!some) { met_count = 0; met_large = 0; }
}
static UWORD turn_time, turn_line, turn_step;
static SMALL void smoke_setup(void) {
    turn_time = turn_line = turn_step = 0; meteor_setup();
    memset(streaks, 0, sizeof streaks); aur_random = 0x5eed; aur_round = 0; aur_due = 0; for (UWORD i = 0; i < AUR_STREAKS; i++) { streaks[i].col = 99; streaks[i].life = i * 9; }
    aur_buf = (UBYTE *)chip(AUR_ROWS * AUR_PLANES * 2 + 16) + 8; aur_at = 0; for (UWORD i = 0; i < 12; i++) { aur_phase[i] = aur_moves[i * 3 + 2]; for (UWORD w = 0; w < AUR_WORDS; w++) aur_across[w][i] = muluw(w * 2, aur_moves[i * 3]); } for (UWORD i = 0; i < AUR_NONE + 2; i++) aur_strip[i] = chip_strips + muluw(i >> 1, STRIP); for (UWORD i = 0; i <= AUR_ROWS; i++) line_aur[i] = i * AUR_LINE; memset((void *)&aur_stats, 0, sizeof aur_stats);
    for (UWORD i = 0; i < AUR_WORDS; i++) { aur_from[i] = 0; aur_to[i] = AUR_ROWS; } for (UWORD i = 0; i < AUR_WORDS; i++) aur_column(); wait_blit(); aur_stats.columns = 0;
}
INLINE UWORD *back_slot(struct CopList *l, UWORD y) { return line_at(l, y) + 4; }
INLINE UWORD *step_slot(struct CopList *l, UWORD y) { return line_at(l, y) + 25; }
// AUR_LINES lines in each update, the same ones in both lists before it goes on to the next
enum { AUR_LINES = 8, AUR_TURN = 84, AUR_TURNED = SPLIT - 8 };      // a new step of the colours after so many updates, so all of them take 45 seconds. AUR_TURNED: a multiple of 8, and nearly nothing hangs below it
static void aur_turn(struct CopList *l) {
    const UWORD *s = aur_turned + muluw(turn_step, AUR_ROWS * 2) + turn_line * 2; UWORD y = turn_line;
    for (UWORD n = AUR_LINES; n; n--, y++) { UWORD *c = line_at(l, y); c[5] = *s++; c[25] = *s++; }
    if (++turn_time >= AUR_TURN) { turn_time = 0; if (++turn_step == AUR_TURNS) turn_step = 0; }
    if (l != list) { turn_line = y == AUR_TURNED ? 0 : y; }
}
static void patch_back(struct CopList *l, const struct View *v) {
    WORD bw = ((v->back_x + 15) >> 4) - 1; UWORD front = -v->x & 15, d = -v->back_x & 15; *l->scroll = front; aur_turn(l);
    ULONG pic = (ULONG)CHIP_SMOKE, houses = (ULONG)back_chip + muluw(v->back_y, BACK_ROW * 2) + bw * 2;
    put_ptr(l->planes + 4, pic); put_ptr(l->planes + 12, pic + AUR_ROW); if (AUR_PLANES == 3) put_ptr(l->planes + 20, pic + AUR_ROW * 2);
    *step_slot(l, SMOKE_LINES - 1) = houses - BACK_ROW * 4 - (pic + (SMOKE_LINES - 1) * AUR_LINE + AUR_ROW);   // to the back layer. Then the copper sets the low half of the address for its second plane
    back_slot(l, SPLIT - 2)[1] = houses - BACK_ROW * 3; back_slot(l, SPLIT - 1)[1] = d << 4 | front;
}
