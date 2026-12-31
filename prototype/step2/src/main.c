// Umbrage prototype, step 2: the heroine's movement and weapons, on an NTSC Amiga 500 (1 MB). The engine is step 1's single screen, drawn from a list.
// It takes over the whole machine and never returns to AmigaDOS. See ../README.md for the controls.
#include "support/gcc8_c_support.h"
#include <hardware/custom.h>
#include <hardware/dmabits.h>
#include <hardware/intbits.h>

struct Frame { ULONG ofs; UBYTE words, h; BYTE dx, dy; };
#include "assets.h"
static struct Tables tables __attribute__((aligned(4)));        // of the stage that is loaded: see load.h
_Static_assert(sizeof tables == TABLE_BYTES, "convert.py lays them out differently");
#include "tunes.h"
#include "effects.h"
#include "stage.h"

struct ExecBase *SysBase;                                      // only for the support code: the system is never called
#define hw (*(volatile struct Custom *)0xdff000)
#define CIAA(r) (*(volatile UBYTE *)(0xbfe001 + (r) * 0x100))
#define CIAB(r) (*(volatile UBYTE *)(0xbfd000 + (r) * 0x100))
#define SMALL __attribute__((noinline, optimize("Os")))          // for what is called seldom: the boot block can only load so much
#define INLINE static inline __attribute__((always_inline))

// ---- settings: changed by the function keys, or by the test scripts before they start a run ----
volatile struct { UWORD magic, demo, bars, company, ai, run, tick, over, hold, spare, music, seed, bot; } cfg = { 0x5542, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0 };   // ai: uses up time, in units of 40 cycles, to test how much more would fit. 0 since 2026-12-27, when what was set aside for the beast's thinking was released. demo: 1 plays every move in turn, more than 1 moves the stick at random. company: the beast and her brother are there. spare: not used. music: 0 is off, and more than 1 starts from a later block. seed: picks the order of the sections, or 0 for a new one each time. bot: how well the test player in bot.h plays, or 0

// ---- measuring ---------------------------------------------------------------------------------
enum { J_AI, J_LOGIC, J_HERO, J_BEAST, J_BROTHER, J_SCENERY, J_ERASE, J_DRAW, J_COPPER, J_WAIT, JOBS };
static const char *const job_name[JOBS] = { "AI stand-in", "Logic", "Heroine pose", "Beast pose", "Brother pose", "New scenery", "Erase", "Draw figures", "Copper list", "Waiting" };
static const UWORD job_col[JOBS] = { 0x00a, 0x888, 0xf0f, 0x80f, 0x0a0, 0x0ff, 0xf80, 0xf00, 0xff0, 0x000 };
volatile struct {
    ULONG updates, late, sum[JOBS], work_sum; UWORD max[JOBS], work_max, burst_max; ULONG burst_late;
    WORD burst_slack; UWORD worst_at; ULONG chip_used, chip_reserved, fast_data; UWORD fault, longest, bucket[16], last[JOBS];
} stats;                                                     // times are in 1/715909 s: 5 memory slots each
static UWORD acc[JOBS], job_last, job_now;
static volatile UWORD fields;

INLINE UWORD timer(void) {                                   // counts up, wraps after about 90 ms
    UBYTE h, l; do { h = CIAA(7); l = CIAA(6); } while (h != CIAA(7));
    return ~(h << 8 | l);
}
static UWORD *job_acc = acc;                                 // where the time goes for the job that is running
static void job_time(UWORD j) {
    UWORD t = timer(); *job_acc += t - job_last; job_last = t; job_now = j; job_acc = acc + j;
    if (cfg.bars == 1) hw.color[0] = job_col[j];
}
// Looking at the timer for every job took 1.5% of an update. So usually only waiting is told apart from working, and what is counted for each job means nothing. With the timing bars on, or with cfg.bars at 2, which shows none, every job is timed
INLINE void job(UWORD j) { if (j == J_WAIT || job_now == J_WAIT || cfg.bars) job_time(j); else job_now = j; }
INLINE UWORD beam(void) { return (*(volatile ULONG *)0xdff004 >> 8) & 0x1ff; }

// ---- chip memory: we own all of it, from just above the processor's vectors ----------------------
static ULONG chip_next, chip_end;                             // what is loaded from the disk stays at the top: see load.h
static void *chip(ULONG n) {
    ULONG p = chip_next; chip_next += (n + 7) & ~7;
    if (chip_next > chip_end) { stats.fault |= 1; return (void *)0x400; }
    return (void *)p;
}
static void copy(void *d, const void *s, ULONG bytes) {
    register const void *a0 ASM("a0") = s; register void *a1 ASM("a1") = d; register ULONG d0 ASM("d0") = (bytes + 3) >> 2;
    __asm volatile("jsr copy_fast" : "+a"(a0), "+a"(a1), "+d"(d0) : : "d1", "cc", "memory");
}

// ---- blitter -------------------------------------------------------------------------------------
// Addresses counted from a register make shorter and faster code than whole ones, so the blitter's are given as "chips->"
#define TWO(r) (*(volatile ULONG *)&chips->r)                     // two registers at once
INLINE volatile struct Custom *wait_blit(void) { volatile struct Custom *chips; __asm("lea 0xdff000,%0" : "=a"(chips)); (void)chips->dmaconr; while (*(volatile UBYTE *)&chips->dmaconr & DMAF_BLTDONE >> 8) {} return chips; }
static void copy_longs(ULONG *d, const ULONG *s, UWORD n) { for (; n; n--) *d++ = *s++; }
INLINE void blit_copy(void *d, const void *s, UWORD words, UWORD rows, WORD dmod, WORD smod) {
    volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x09f00000; TWO(bltafwm) = ~0UL;
    chips->bltapt = (APTR)s; chips->bltdpt = d; chips->bltamod = smod; chips->bltdmod = dmod; chips->bltsize = rows << 6 | words;
}

// ---- the front layer -------------------------------------------------------------------------------
// Each copy is a loop of memory. The view slides along it, so scrolling moves no pictures. A line of the picture
// is three rows of 44 bytes. The line that runs off the end carries on into a spare line (GUARD) after it.
enum { ROW = 44, LINE = ROW * 3, MAX_LINES = 256, GUARD = LINE, PAD = 8, COLS = 22, TOP = 30, PAGE_TOP = 22 };
struct Rect { WORD x, y; UBYTE w, h; UBYTE *save; UWORD who; };
struct Layer { UBYTE *mem; WORD x, y; UWORD start, split; UWORD rects; struct Rect rect[8]; };   // x in words, y in lines
static struct Layer screen;
static UWORD line_ofs[MAX_LINES + 1], LINES; static LONG TOTAL;      // 32 more than the picture, so that a new row of tiles has room of its own
static const UBYTE *tiles; static const UWORD *map; static UWORD map_cols, map_rows;
#define TILE_AT(o) (tiles + ((ULONG)(UWORD)(o) << 1))           // the map holds half of where each tile starts, so that its numbers reach 128 KB

static UWORD set_split(struct Layer *l) {                     // the first line that starts again at the bottom of memory; returns what is left over
    ULONG q = TOTAL + LINE - 1 - l->start; UWORD d = LINE; __asm__("divu.w %1,%0" : "+d"(q) : "d"(d) : "cc"); l->split = q; return q >> 16;
}
INLINE UBYTE *spot(const struct Layer *l, WORD x, WORD rel) {
    LONG o = (LONG)l->start + line_ofs[rel] + ((x - l->x) << 1); if (rel >= l->split) o -= TOTAL; return l->mem + o;
}
INLINE void copy_setup(UWORD dmod) { volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x09f00000; TWO(bltafwm) = ~0UL; TWO(bltamod) = dmod; }   // for tile_part()
INLINE void tile_setup(void) { copy_setup(ROW - 2); }
INLINE void tile_part(UBYTE *d, const UBYTE *s, UWORD lines) { volatile struct Custom *chips = wait_blit(); chips->bltapt = (APTR)s; chips->bltdpt = d; chips->bltsize = (lines * 3) << 6 | 1; }
// Grass is laid over the tiles whenever a column of them is drawn, so it covers the foot of whatever stands behind it.
enum { RING = 64 };                                            // the map is a loop of this many columns: see sections.h
static UWORD ring[RING * MAP_ROWS], lawn[RING]; static UBYTE lean[RING];   // lawn: the top line and the kind of grass in each column, or 0. lean: the pose it is in
static UBYTE *grass_art; static UWORD to_list;                 // to_list: scenery goes on the list, not straight to the blitter
static void later_grass(UBYTE *d, const UBYTE *mask, const UBYTE *art, UWORD lines, WORD dmod);
INLINE void grass_part(UBYTE *d, const UBYTE *mask, const UBYTE *art, UWORD lines, WORD dmod) {
    if (to_list) { later_grass(d, mask, art, lines, dmod); return; }
    volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x0fca0000; TWO(bltafwm) = ~0UL; TWO(bltamod) = (UWORD)dmod; TWO(bltcmod) = (ULONG)(UWORD)dmod << 16;
    chips->bltapt = (APTR)mask; chips->bltbpt = (APTR)art; chips->bltcpt = d; chips->bltdpt = d; chips->bltsize = (lines * 3) << 6 | 1;
}
// Lays the grass of one column on lines y to y + h, which start at d. The memory is a loop: "left" lines before it goes back by "total".
static void lay_grass(UBYTE *d, WORD left, UWORD line, UWORD total, WORD x, WORD y, WORD h) {
    UWORD i = x & (RING - 1), g = lawn[i]; if (!g) return;
    const struct Kind *k = grass_kinds + (g & 255) - 1; WORD from = (g >> 8) - y, n = k->h; UWORD skip = 0; if (from < 0) { skip = -from; n += from; from = 0; } if (from + n > h) n = h - from; if (n <= 0) return;
    const UBYTE *mask = grass_art + k->at[lean[i]] * 2 + skip * 6, *art = mask + k->h * 6; if (from) d += muluw(from, line); if (from >= left) { d -= total; left = 0x7fff; } else left -= from;
    if (left < n) { grass_part(d, mask, art, left, line / 3 - 2); d += muluw(left, line); d -= total; mask += left * 6; art += left * 6; n -= left; }
    grass_part(d, mask, art, n, line / 3 - 2);
}
static void tile_column(struct Layer *l, WORD x) {
    UWORD c = (UWORD)x % map_cols, r = (UWORD)(l->y >> 4) % map_rows; const UWORD *m = map + c * map_rows + r, *end = map + (c + 1) * map_rows;
    UBYTE *d = l->mem + l->start + ((x - l->x) << 1); WORD left = l->split; tile_setup();
    for (WORD i = LINES >> 4; i; i--, d += LINE * 16, left -= 16) {
        const UBYTE *s = TILE_AT(*m++); if (m == end) m -= map_rows;
        if (left == 0) d -= TOTAL;
        if (left > 0 && left < 16) { tile_part(d, s, left); d -= TOTAL; tile_part(d + line_ofs[left], s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
    lay_grass(l->mem + l->start + ((x - l->x) << 1), l->split, LINE, TOTAL, x, l->y, LINES);
}
static void tile_row(struct Layer *l, WORD y) {                // a row can run off the end of memory and carry on at the start, like a column. The only rows it draws are at the very top of the map, far above the grass
    UWORD r = (UWORD)(y >> 4) % map_rows, c = (UWORD)l->x % map_cols; WORD rel = y - l->y, left = l->split - rel; UBYTE *d = spot(l, l->x, rel); tile_setup();
    const UWORD *m = map + muluw(c, map_rows) + r; UWORD whole = left <= 0 || left >= 16, more = whole ? 0 : line_ofs[left];
    for (UWORD i = COLS; i; i--, d += 2) {
        const UBYTE *s = TILE_AT(*m); m += map_rows; if (++c == map_cols) { c = 0; m = map + r; }
        if (whole) tile_part(d, s, 16); else { tile_part(d, s, left); tile_part(d + more - TOTAL, s + left * 6, 16 - left); }
    }
}
enum { WRAP_AT = 248 * LINE };                                  // where in memory the first picture starts. The line where it wraps round has a black dash at its left end where the sky shows through, so with this it always falls below the street or the grass: from line 200 of the screen down, through the whole climb in the village
static UWORD start_of(WORD x, WORD y) { return (muluw(y, LINE) + x * 2 + WRAP_AT) % (ULONG)TOTAL; }
static void place(struct Layer *l, WORD x, WORD y) {           // start afresh at a new spot
    l->x = x; l->y = y; l->start = start_of(x, y); l->rects = 0; set_split(l);
    for (WORD i = 0; i < COLS; i++) tile_column(l, x + i);
}
static void slide_x(struct Layer *l, WORD dir) {              // move the view one word; the new column is still to be drawn
    wait_blit();
    if (dir > 0) {
        l->start += 2; l->x++; if (l->start == TOTAL) l->start = 0;
        if (set_split(l) == LINE - 1) copy(l->mem, l->mem + TOTAL, LINE);     // the spare line's turn has come: move it to the start
    } else {
        if (set_split(l) == LINE - 1) copy(l->mem + TOTAL, l->mem, LINE);
        l->start = l->start ? l->start - 2 : TOTAL - 2; l->x--; set_split(l);
    }
}
static void slide_y(struct Layer *l, WORD dir) {
    LONG s = l->start + dir * 16 * LINE; if (s < 0) s += TOTAL; if (s >= TOTAL) s -= TOTAL; l->start = s; l->y += dir * 16; set_split(l);
}
static UWORD spilled;                                         // a figure cut off at the left edge has spilled into the hidden column on the right. It is drawn again before it comes into view, like a new one
static UWORD pending, pending_row; static WORD pending_x, pending_y;                  // single screen: a column that waits until the old picture is gone
// ---- figures ---------------------------------------------------------------------------------------
struct Pose { const UBYTE *planes; UBYTE *mask; WORD x, y; UWORD w, h, who; UBYTE *mask3; };   // x, y: top left, from the feet
struct Figure {
    const struct Frame *frames; const UBYTE *art; UWORD in_chip;      // in_chip: the beast's, stored half mirrored. Her brother's is in the expansion, for either way he faces, as it is drawn
    UBYTE *buf[2], *mask[2]; UWORD use; struct Pose pose[2];
};
enum { SMALL_ONES = 5 };                                       // small things: two arrows, two sticks or a whirl, and a burst
static struct Figure beast, brother; static struct Pose arrow[SMALLS]; static UBYTE *small_save[SMALL_ONES];

// Mirroring with the blitter. Each pass swaps neighbouring groups of bits: 8 at a time, then 4, 2 and 1. One pass does
// both directions at once: channel B runs a word ahead, so shifting it right by 16-n is the same as shifting left by n.
static const UWORD swap_mask[9] = { 0, 0x5555, 0x3333, 0, 0x0f0f, 0, 0, 0, 0x00ff };
INLINE volatile struct Custom *swap_setup(UWORD n) { volatile struct Custom *chips = wait_blit(); chips->bltcon0 = n << 12 | 0x0de4; chips->bltcon1 = (16 - n) << 12; chips->bltcdat = swap_mask[n]; TWO(bltafwm) = ~0UL; return chips; }
static void swap_bits_to(UBYTE *d, const UBYTE *p, UWORD words, UWORD n) {   // needs a spare word before, and up to 63 after
    volatile struct Custom *chips = swap_setup(n); TWO(bltamod) = 0; chips->bltbmod = 0; chips->bltapt = (APTR)(p - 2); chips->bltbpt = (APTR)p; chips->bltdpt = d - 2;
    chips->bltsize = (words + 32) >> 5 << 6 | 32;
}
static void swap_bits(UBYTE *p, UWORD words, UWORD n) { swap_bits_to(p, p, words, n); }
static void swap_columns(UBYTE *d, const UBYTE *s, UWORD w, UWORD rows, UWORD n) {   // one pass that reverses the word order as well
    WORD m = w * 2 - 2; UWORD size = (rows + 1) << 6 | 1; volatile struct Custom *chips = swap_setup(n); chips->bltamod = chips->bltbmod = chips->bltdmod = m;
    for (d -= 2; w; w--, s += 2, d -= 2) { wait_blit(); chips->bltapt = (APTR)(s - m - 2); chips->bltbpt = (APTR)s; chips->bltdpt = d; chips->bltsize = size; }   // it starts a row early
}
static void make_mask(UBYTE *m, const UBYTE *p, UWORD w, UWORD h) {
    volatile struct Custom *chips = wait_blit(); UWORD two = w * 2; TWO(bltcon0) = 0x0ffe0000; TWO(bltafwm) = ~0UL;
    chips->bltapt = (APTR)p; chips->bltbpt = (APTR)(p += two); chips->bltcpt = (APTR)(p + two); chips->bltdpt = m;
    chips->bltamod = chips->bltbmod = chips->bltcmod = two * 2; chips->bltdmod = 0; chips->bltsize = h << 6 | w;
}
// A new pose is prepared over two updates and shown on the next. Each update does some of these stages.
enum { S_COPY = 1, S_ONE = 2, S_TWO = 4, S_MASK = 8 };
static void prepare(struct Figure *f, UWORD frame, UWORD left, UWORD st) {
    const struct Frame *a = f->frames + frame; UWORD n = f->use ^ 1, w = a->words, h = a->h, bytes = w * h * 6; struct Pose *p = f->pose + n; UBYTE *b = f->buf[n]; const UBYTE *src = f->art + a->ofs;
    if (!f->in_chip) { if (st & S_COPY) copy(b, src, bytes); st &= S_MASK; }
    // the beast's art has had passes 8 and 4 already: undo them to face right, finish with 2 and 1 to face left
    if (st & S_ONE) { if (left) swap_columns(b, src, w, h * 3, 2); else swap_bits_to(b, src, bytes >> 1, 8); }
    if (st & S_TWO) swap_bits(b, bytes >> 1, left ? 1 : 4);
    if (st & S_MASK) make_mask(f->mask[n], b, w, h);
    p->planes = b; p->mask = f->mask[n]; p->w = w; p->h = h; p->y = a->dy; p->who = f == &brother ? 2 : 1;
}
static void set_side(struct Figure *f, UWORD frame, UWORD left) { const struct Frame *a = f->frames + frame; f->pose[f->use ^ 1].x = left ? 1 - a->dx - a->words * 16 : a->dx; }

static ULONG draw_started; INLINE ULONG beam_now(void) { UWORD f = fields, b = beam(); if (f != fields) { f = fields; b = beam(); } return (ULONG)f << 16 | b; }
// One screen: how many lines ahead of the beam did something finish? Less than none means it was seen half done.
static UWORD shown_from; static WORD spare_lines;
static void check_beam(WORD top) {
    UWORD f = draw_started >> 16; WORD line = draw_started;
    f -= shown_from; WORD spare = top + TOP - line + (f == 1 ? 263 : f == 2 ? 0 : -263); if (spare < spare_lines) spare_lines = spare;
}

// ---- a list of blits, worked out ahead of time, so that once the beam has passed there is only blitting left to do ----
// Each waits for the beam to pass "gate" in the picture shown after play_from. "top" is where the beam must not have come back to, or NO_TOP.
#define NO_TOP 0x7fff
struct Op { WORD gate; UWORD planes; ULONG con, masks; const UBYTE *c, *b, *a; UBYTE *d; ULONG mods_ad; UWORD size; WORD top; ULONG mods_cb; UWORD cstep, bstep, mark_field; ULONG mark_beam; };   // fast.s knows this layout. planes 0: a plain copy, which needs only a, d, mods_ad, size and top
static struct Op ops[64], *op_end = ops, *op_next = ops; static WORD gate_now, gate_passed; static UWORD play_from;
#define PAIR(h, l) ((ULONG)(UWORD)(h) << 16 | (UWORD)(l))
INLINE struct Op *new_op(void) { struct Op *o = op_end; if (o == ops + 63) stats.fault |= 2; else op_end = o + 1; o->gate = gate_now; o->planes = 1; o->top = NO_TOP; return o; }
static void later_copy(void *d, const void *s, UWORD words, UWORD rows, WORD dmod, WORD smod) {
    struct Op *o = new_op(); o->con = 0x09f00000; o->masks = 0xffffffff; o->a = s; o->d = d; o->mods_ad = PAIR(smod, dmod); o->size = rows << 6 | words;
}
static UWORD play(void) {                                      // does whatever the beam allows; true when the list is finished
    struct Op *o = op_next, *end = op_end; if (o == end) return 1;
    UWORD done = 1;
    do {
        if (o->gate > gate_passed) { UWORD f = fields - play_from; if (!f || (f == 1 && (WORD)beam() <= o->gate + TOP)) { done = 0; break; } gate_passed = o->gate; }
        if (job_now != J_DRAW) job(J_DRAW);
        { register struct Op *a0 ASM("a0") = o; register volatile UWORD *a1 ASM("a1") = &fields; __asm volatile("jsr play_op" : : "a"(a0), "a"(a1) : "d0", "d1", "d2", "d3", "d4", "d5", "d6", "d7", "a2", "cc", "memory"); }
    } while (++o != end);
    op_next = o; return done;
}
static void check_marks(void) {                               // afterwards: was every figure's last blit under way before the beam came back to it?
    for (const struct Op *o = ops; o != op_end; o++) if (o->top != NO_TOP) { draw_started = (ULONG)o->mark_field << 16 | ((o->mark_beam >> 8) & 0x1ff); check_beam(o->top); }
}
// ---- one screen, no master copy: the layer is 16 lines taller, and each big figure has a small clean patch of scenery behind it ----
static UWORD blank;                                            // the empty tile
static void later_grass(UBYTE *d, const UBYTE *mask, const UBYTE *art, UWORD lines, WORD dmod) {
    struct Op *o = new_op(); o->con = 0x0fca0000; o->masks = 0xffffffff; o->c = d; o->b = art; o->a = mask; o->d = d; o->mods_ad = PAIR(0, dmod); o->mods_cb = PAIR(dmod, 0); o->size = (lines * 3) << 6 | 1;
}
INLINE void column_part(UBYTE *d, const UBYTE *s, UWORD lines, UWORD con, WORD dmod) {
    if (to_list) { later_copy(d, s, 1, lines * 3, dmod, 0); op_end[-1].con = (ULONG)con << 16; return; }
    volatile struct Custom *chips = wait_blit(); chips->bltcon0 = con; chips->bltapt = (APTR)s; chips->bltdpt = d; chips->bltsize = (lines * 3) << 6 | 1; }
// Draws h lines of one column of scenery. The memory is a loop: "left" lines before it goes back by "total". Tiles that follow each other in memory go in one blit.
static void column(UBYTE *d, WORD left, UWORD line, UWORD total, WORD x, WORD y, UWORD h) {
    UWORD c = (UWORD)x % map_cols, r = (UWORD)(y >> 4) % map_rows, skip = y & 15; const UWORD *m = map + muluw(c, map_rows), *end = m + map_rows; m += r;
    copy_setup(line / 3 - 2); if (left <= 0) left = 0x7fff;
    UBYTE *top = d; WORD top_left = left; UWORD all = h;
    while (h) {
        UWORD n = 16 - skip, o = *m++, con = 0x09f0, k; if (m == end) m -= map_rows; const UBYTE *s = TILE_AT(o) + skip * 6; skip = 0;
        if (o == blank) { con = 0x0100; while (n < h && *m == blank) { n += 16; if (++m == end) m -= map_rows; } }
        else for (UWORD next = o + 48; n < h && *m == next && next != blank; next += 48) { n += 16; if (++m == end) m -= map_rows; }
        if (n > h) n = h; h -= n; k = n;
        if (left < (WORD)n) { column_part(d, s, left, con, line / 3 - 2); s += left * 6; k = n - left; d += muluw(left, line); d -= total; left = 0x7fff; }
        column_part(d, s, k, con, line / 3 - 2); if (h) { d += muluw(k, line); left -= k; if (!left) { d -= total; left = 0x7fff; } }
    }
    lay_grass(top, top_left, line, total, x, y, all);
}
static void scroll_early(struct Layer *l, WORD x, WORD y, UWORD busy) {   // everything written here is out of sight, now and in the picture still being shown
    if (x < l->x) pending = 0; if (y < l->y) pending_row = 0;     // going back the way it came: the undrawn edge drops out again
    if (pending && (x > l->x || (!busy && !spilled))) { pending = 0; tile_column(l, pending_x); }
    if (pending_row && (!busy || y > l->y)) { pending_row = 0; tile_row(l, pending_y); }
    while (l->x != x) {
        WORD d = x > l->x ? 1 : -1; wait_blit(); UWORD *edge = (UWORD *)(l->mem + LINE - 2), keep = *edge;
        slide_x(l, d); if (d > 0) { *edge = keep; if (pending) tile_column(l, pending_x); pending = 1; pending_x = l->x + COLS - 1; } else tile_column(l, l->x);
    }
    while (l->y != y) {
        WORD d = y > l->y ? 1 : -1; slide_y(l, d); if (d > 0) { if (pending_row) tile_row(l, pending_y); pending_row = 1; pending_y = l->y + LINES - 16; } else tile_row(l, l->y);
    }
}
static void scenery(struct Layer *l, WORD x, WORD y, WORD w, WORD h) {
    WORD cut = l->x - x; if (cut > 0) { x += cut; w -= cut; } cut = l->y - y; if (cut > 0) { y += cut; h -= cut; }
    if (x + w > l->x + COLS) w = l->x + COLS - x; if (y + h > l->y + (WORD)LINES) h = l->y + LINES - y;
    if (h <= 0) return;
    WORD q = y - l->y; for (; w > 0; w--, x++) column(spot(l, x, q), l->split - q, LINE, TOTAL, x, y, h);
}
// A patch is a small layer of its own, a loop of memory that slides along with the figure, so only the tiles that come into it are drawn.
#ifndef PATCH_MORE
#define PATCH_MORE 16                                          // extra lines, so a hop doesn't draw the same rows again and again
#endif
struct Patch { UBYTE *mem; WORD x, y; UWORD w, h, row, line, total, start, split; };   // x, w in words; y, h in lines
static struct Patch behind[2]; static WORD drawn_x, stale_x, stale_y;
static void patch_split(struct Patch *p) { ULONG q = p->total + p->line - 1 - p->start; UWORD d = p->line; __asm__("divu.w %1,%0" : "+d"(q) : "d"(d) : "cc"); p->split = q; }
static void patch_setup(struct Patch *p, UWORD w, UWORD h) {
    p->w = w; p->h = h; p->row = w * 2; p->line = w * 6; p->total = muluw(p->line, h); p->mem = (UBYTE *)chip(p->total + p->line + 8) + 8; p->x = -1000;
}
INLINE UBYTE *patch_spot(const struct Patch *p, WORD x, UWORD rel) { UBYTE *d = p->mem + p->start + muluw(rel, p->line) + (x - p->x) * 2; if (rel >= p->split) d -= p->total; return d; }
INLINE void patch_ready(const struct Patch *p) { copy_setup(p->row - 2); }
static void patch_column(struct Patch *p, WORD x) {
    UWORD big = p->line * 16; const UWORD *m = map + muluw((UWORD)x % map_cols, map_rows), *end = m + map_rows; m += (UWORD)(p->y >> 4) % map_rows;
    UBYTE *d = p->mem + p->start + (x - p->x) * 2; WORD left = p->split; patch_ready(p);
    for (WORD i = p->h; i > 0; i -= 16, d += big, left -= 16) {
        const UBYTE *s = TILE_AT(*m++); if (m == end) m -= map_rows;
        if (left == 0) d -= p->total;
        if (left > 0 && left < 16) { tile_part(d, s, left); d -= p->total; tile_part(d + muluw(left, p->line), s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
    lay_grass(p->mem + p->start + (x - p->x) * 2, p->split, p->line, p->total, x, p->y, p->h);
}
static void patch_row(struct Patch *p, WORD y) {
    UWORD c = (UWORD)p->x % map_cols, r = (UWORD)(y >> 4) % map_rows, rel = y - p->y; WORD left = p->split - rel; const UWORD *m = map + muluw(c, map_rows) + r;
    UBYTE *d = patch_spot(p, p->x, rel); patch_ready(p);
    for (UWORD i = p->w; i; i--, d += 2) {
        const UBYTE *s = TILE_AT(*m); m += map_rows; if (++c == map_cols) { c = 0; m = map + r; }
        if (left > 0 && left < 16) { tile_part(d, s, left); tile_part(d + muluw(left, p->line) - p->total, s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
    for (UWORD i = 0; i < p->w; i++) lay_grass(patch_spot(p, p->x + i, rel), left > 0 ? left : 0x7fff, p->line, p->total, p->x + i, y, 16);
}
static void patch_slide(struct Patch *p, WORD d) {
    wait_blit(); patch_split(p); UWORD *a = (UWORD *)p->mem, *b = (UWORD *)(p->mem + p->total), n = p->line / 2;
    if (d > 0) { p->start += 2; p->x++; if (p->start == p->total) p->start = 0; if (!(p->start % p->line)) while (n--) *a++ = *b++; }
    else { if (!(p->start % p->line)) while (n--) *b++ = *a++; p->start = p->start ? p->start - 2 : p->total - 2; p->x--; }
    patch_split(p);
}
static UWORD patch_follow(struct Patch *p, const struct Rect *r) {
    UWORD busy = 0; WORD x = r->x, x2 = x + r->w, y = r->y & ~15, y2 = (r->y + r->h + 15) & ~15;
    if (x <= p->x - p->w || x >= p->x + p->w || y <= p->y - p->h || y >= p->y + p->h) { p->x = x; p->y = y; p->start = 0; patch_split(p); for (UWORD i = 0; i < p->w; i++) patch_column(p, x + i); return 1; }
    while (x < p->x) { busy = 1; patch_slide(p, -1); patch_column(p, p->x); }
    while (x2 > p->x + p->w) { busy = 1; patch_slide(p, 1); patch_column(p, p->x + p->w - 1); }
    UWORD step = p->line * 16;
    while (y < p->y) { busy = 1; p->y -= 16; p->start = p->start < step ? p->start + p->total - step : p->start - step; patch_split(p); patch_row(p, p->y); }
    while (y2 > p->y + p->h) { busy = 1; p->y += 16; p->start += step; if (p->start >= p->total) p->start -= p->total; patch_split(p); patch_row(p, p->y + p->h - 16); }
    return busy;
}
static void put_back(struct Layer *l, const struct Rect *r, const struct Patch *p) {   // the part of an old rectangle that is still in the layer
    WORD x = r->x, y = r->y, w = r->w, h = r->h, cut = l->x - x; UWORD full = r->w * 2;
    if (!p && drawn_x - x > cut) cut = drawn_x - x;             // the view has moved left, and that column has been drawn since: what was saved there is out of date
    if (cut > 0) { x += cut; w -= cut; } cut = l->y - y; if (cut > 0) { y += cut; h -= cut; }
    if (x + w > l->x + COLS) w = l->x + COLS - x; if (y + h > l->y + (WORD)LINES) h = l->y + LINES - y;
    if (!p && x + w > stale_x) w = stale_x - x; if (!p && y + h > stale_y) h = stale_y - y;
    if (w <= 0 || h <= 0) return;
    if (!p) {
        const UBYTE *src = r->save + (x - r->x) * 2 + muluw(y - r->y, full * 3);
        while (h) { UWORD q = y - l->y, n = h; if (q < l->split && q + n > l->split) n = l->split - q; later_copy(spot(l, x, q), src, w, n * 3, ROW - w * 2, full - w * 2); y += n; h -= n; if (h) src += muluw(n, full * 3); }
        return;
    }
    while (h > 0) {
        UWORD q = y - l->y, k = y - p->y, n = h; if (q < l->split && q + n > l->split) n = l->split - q; if (k < p->split && k + n > p->split) n = p->split - k;
        later_copy(spot(l, x, q), patch_spot(p, x, k), w, n * 3, ROW - w * 2, p->row - w * 2); y += n; h -= n;
    }
}
// A big figure is drawn together with the clean scenery behind it, box over box, so it is never missing from the screen. Only the part of its old box
// that sticks out from the new one is erased.
struct Big { const struct Pose *p; WORD x, y; struct Rect now; };
static struct Big big[2]; static UWORD big_over;               // big_over: the second is in front of the first, so it needs a real erase and a real mask
static UWORD overlap(const struct Rect *a, const struct Rect *b) { return a->h && b->h && a->x < b->x + b->w && b->x < a->x + a->w && a->y < b->y + b->h && b->y < a->y + a->h; }
static void big_box(const struct Layer *l, struct Big *b, const struct Pose *p, WORD px, WORD py) {
    WORD x = px + p->x, y = py + p->y, x2, y2 = y + p->h; b->p = p; b->x = px; b->y = py; UWORD w = x & 15 ? p->w + 1 : p->w; x >>= 4; x2 = x + w;
    if (x < l->x - 1) x = l->x - 1; if (x2 > l->x + COLS) x2 = l->x + COLS; if (y < l->y) y = l->y; if (y2 > l->y + (WORD)LINES) y2 = l->y + LINES;
    b->now.x = x; b->now.y = y; b->now.w = x2 > x ? x2 - x : 0; b->now.h = x2 > x && y2 > y ? y2 - y : 0; b->now.who = p->who;
}
static void clean(struct Layer *l, WORD x, WORD y, WORD w, WORD h, const struct Patch *p) {
    if (w <= 0 || h <= 0) return;
    if (x < p->x || y < p->y || x + w > p->x + (WORD)p->w || y + h > p->y + (WORD)p->h) { scenery(l, x, y, w, h); return; }
    struct Rect r = { x, y, w, h, 0, 0 }; put_back(l, &r, p);
}
static void gate(WORD bottom, UWORD slots, WORD view_y) {     // at most 128 slots a line are free, so the blitter can start this early without overtaking the beam
    WORD low = bottom - view_y; if (low > 235) low = 235; gate_now = low - (WORD)(slots >> 7);
}
static struct Back { const UBYTE *from; UBYTE *to; UWORD mod, size; WORD bottom; } backs[12]; static UWORD back_n;
INLINE struct Op *fast_undo(struct Op *o, const struct Back *end, UWORD n, WORD view_y);
static void later_erase_small(struct Layer *l, WORD view_y, UWORD still) {   // still: everything is where it was, so turn round the blits that did the saving
    if (still) { if (back_n) op_end = fast_undo(op_end, backs + back_n, back_n, view_y); return; }
    for (WORD i = l->rects - 1; i >= 0; i--) { const struct Rect *r = l->rect + i; if (!r->who) { gate(r->y + r->h, muluw(r->h, r->w * 6), view_y); put_back(l, r, 0); } }
}
// The common cases are in fast.s (which must keep a5: the compiler may have its stack frame there), which knows these layouts and those of Op, Big, Pose and Back. Anything unusual takes the C route.
struct Where { UBYTE *base; WORD y; UWORD split; ULONG total; UWORD line, row; WORD x, x2, y2; };   // base: where word 0 of the first line would be
static struct Where in_layer, in_patch[2];
static void find_layer(const struct Layer *l) {
    struct Where *w = &in_layer; WORD x = l->x, y = l->y; w->base = l->mem + l->start - (LONG)x * 2; w->y = y; w->split = l->split; w->total = TOTAL; w->line = LINE; w->row = ROW; w->x = x; w->x2 = x + COLS; w->y2 = y + LINES;
}
static void find_patch(UWORD i) {                              // only needed when it has slid
    const struct Patch *p = &behind[i]; struct Where *w = &in_patch[i]; WORD x = p->x, y = p->y; w->base = p->mem + p->start - (LONG)x * 2; w->y = y; w->split = p->split; w->total = p->total; w->line = p->line; w->row = p->row; w->x = x; w->x2 = x + p->w; w->y2 = y + p->h;
}
struct Zone { WORD x, y, x2, y2; };
static struct { struct Op *op; struct Back *back; struct Rect *rect; const struct Zone *zone; UWORD zones; WORD view_y; UWORD n, hits, todo, count; } things;
// Small things from number i on: works out each box, puts off (in "hits") what touches a zone, and lists the rest. Stops at one that is cut off or in two pieces.
INLINE UWORD fast_things(struct Big **b, UBYTE ***save, UWORD i) {
    register const struct Where *a0 ASM("a0") = &in_layer; register void *a1 ASM("a1") = &things; register struct Big *a3 ASM("a3") = *b; register UBYTE **a4 ASM("a4") = *save; register UWORD d7 ASM("d7") = i;
    __asm volatile("jsr fast_things" : "+a"(a3), "+a"(a4), "+d"(d7) : "a"(a0), "a"(a1) : "d0", "d1", "d2", "d3", "d4", "d5", "d6", "a2", "cc", "memory"); *b = a3; *save = a4; return d7;
}
INLINE struct Op *fast_undo(struct Op *o, const struct Back *end, UWORD n, WORD view_y) {   // turns the saving blits round, last first
    register struct Op *a2 ASM("a2") = o; register const struct Back *a3 ASM("a3") = end; register WORD d0 ASM("d0") = view_y; register UWORD d1 ASM("d1") = n;
    __asm volatile("jsr fast_undo" : "+a"(a2), "+a"(a3), "+d"(d1) : "d"(d0) : "d2", "cc", "memory"); return a2;
}
INLINE struct Op *fast_old(struct Op *o, const struct Where *p, const struct Zone *was, const struct Zone *now, WORD gate) {   // gives back o itself if the old box isn't all there
    register const struct Where *a0 ASM("a0") = &in_layer, *a1 ASM("a1") = p; register struct Op *a2 ASM("a2") = o; register const struct Zone *a3 ASM("a3") = was, *a4 ASM("a4") = now; register ULONG d7 ASM("d7") = (ULONG)(UWORD)gate << 16;
    __asm volatile("jsr fast_old" : "+a"(a2), "+a"(a3), "+a"(a4) : "a"(a0), "a"(a1), "d"(d7) : "d0", "d1", "d2", "d3", "d4", "d5", "d6", "cc", "memory"); return a2;
}
INLINE struct Op *fast_figure(struct Op *o, const struct Where *p, const struct Big *b, WORD view_y) {
    register const struct Where *a0 ASM("a0") = &in_layer, *a1 ASM("a1") = p; register struct Op *a2 ASM("a2") = o; register const struct Big *a3 ASM("a3") = b; register WORD d0 ASM("d0") = view_y;
    __asm volatile("jsr fast_figure" : "+a"(a2), "+a"(a3), "+d"(d0) : "a"(a0), "a"(a1) : "d1", "d2", "d3", "d4", "d5", "d6", "d7", "a4", "cc", "memory"); return a2;
}
#define ROOM (op_end < ops + 56)
static void later_erase_big(struct Layer *l, const struct Rect *r, UWORD rects, WORD view_y) {
    to_list = 1;
    for (; rects; rects--, r++) {
        gate(r->y + r->h, 0, view_y);
        if (!r->who) continue;
        const struct Rect *n = &big[r->who - 1].now; const struct Patch *p = &behind[r->who - 1]; WORD x = r->x, y = r->y, x2 = x + r->w, y2 = y + r->h;
        if (!n->h || (big_over && r->who == 2) || !overlap(r, n)) { clean(l, x, y, r->w, r->h, p); continue; }
        WORD nx2 = n->x + n->w, ny2 = n->y + n->h;
        if (y < n->y) { clean(l, x, y, r->w, n->y - y, p); y = n->y; } if (y2 > ny2) { clean(l, x, ny2, r->w, y2 - ny2, p); y2 = ny2; }
        if (x < n->x) clean(l, x, y, n->x - x, y2 - y, p); if (x2 > nx2) clean(l, nx2, y, x2 - nx2, y2 - y, p);
    }
    to_list = 0;
}
// With a patch the figure is drawn along with the scenery behind it; without one it is masked onto what is there.
// Small things have a mask with all three planes in it, so each is a single blit.
static void later_small(struct Layer *l, const struct Big *b, UBYTE *save, WORD view_y) {
    const struct Rect *r = &b->now; if (!r->h) return; struct Rect *keep = l->rect + l->rects++; *keep = *r; keep->save = save;
    const struct Pose *f = b->p; WORD fx = b->x + f->x, y = r->y;
    { UWORD q = y - l->y, h = r->h, words = r->w, split = l->split;
      if (h == f->h && r->x == fx >> 4 && words == f->w + ((fx & 15) != 0) && (q >= split || q + h <= split)) {   // all of it is there and in one piece, as it nearly always is
        WORD low = y + h - view_y; if (low > 235) low = 235;
        UWORD two = words * 2, wide = f->w * 2, dm = ROW - two, am = wide - two, size = (h * 3) << 6 | words, con = (UWORD)(fx << 12); UBYTE *d = spot(l, r->x, q);
        struct Op *o = op_end; if (o >= ops + 62) { stats.fault |= 2; return; } op_end = o + 2;
        o->gate = low; o->planes = 1; o->con = 0x09f00000; o->masks = 0xffffffff; o->a = d; o->d = save; o->mods_ad = (ULONG)dm << 16; o->size = size; o->top = NO_TOP; o++;
        o->gate = low; o->planes = 1; o->con = (ULONG)(con | 0x0fca) << 16 | con; o->masks = con ? 0xffff0000 : 0xffffffff; o->c = d; o->b = f->planes; o->a = f->mask3; o->d = d;
        o->mods_cb = (ULONG)dm << 16 | am; o->mods_ad = (ULONG)am << 16 | dm; o->size = size; o->top = y - view_y;
        struct Back *k = backs + back_n++; k->from = save; k->to = d; k->mod = dm; k->size = size; k->bottom = y + h;
        return;
      } }
    WORD cut = (r->x - (fx >> 4)) * 2, top = y - (b->y + f->y); UWORD sh = fx & 15, bw = r->w, wide = f->w * 2, h = r->h, two = bw * 2;
    gate(y + h, 0, view_y); if (top) cut += muluw(top, wide * 3);
    const UBYTE *planes = f->planes + cut, *mask = f->mask3 + cut; ULONG con = (ULONG)(sh << 12 | 0x0fca) << 16 | sh << 12, masks = r->x - (fx >> 4) + (WORD)bw > (WORD)f->w ? 0xffff0000 : 0xffffffff;
    while (h) {
        UWORD q = y - l->y, n = h; if (q < l->split && q + n > l->split) n = l->split - q; UBYTE *d = spot(l, r->x, q); UWORD size = (n * 3) << 6 | bw;
        struct Op *o = new_op(); o->con = 0x09f00000; o->masks = 0xffffffff; o->a = d; o->d = save; o->mods_ad = PAIR(ROW - two, 0); o->size = size; struct Back *k = backs + back_n++; k->from = save; k->to = d; k->mod = ROW - two; k->size = size; k->bottom = r->y + r->h;
        o = new_op(); o->con = con; o->masks = masks; o->c = o->d = d; o->b = planes; o->a = mask; o->mods_cb = PAIR(ROW - two, wide - two); o->mods_ad = PAIR(wide - two, ROW - two); o->size = size; o->top = r->y - view_y;
        y += n; h -= n; if (h) { UWORD k = muluw(n, wide * 3); planes += k; mask += k; save += muluw(n, two * 3); }
    }
}
static void later_figure(struct Layer *l, const struct Big *b, const struct Patch *p, const struct Where *place, WORD view_y) {
    const struct Rect *r = &b->now; if (!r->h) return; struct Rect *keep = l->rect + l->rects++; *keep = *r;
    if (ROOM) { op_end = fast_figure(op_end, place, b, view_y); return; }
    const struct Pose *f = b->p; WORD fx = b->x + f->x, y = r->y, cut = r->x - (fx >> 4), top = y - (b->y + f->y); UWORD sh = fx & 15, bw = r->w, line = f->w * 6, h = r->h;
    gate(y + h, muluw(h, bw * 4), view_y);
    const UBYTE *planes = f->planes + cut * 2, *mask = f->mask + cut * 2; if (top) { planes += muluw(top, line); mask += muluw(top, f->w * 2); }
    ULONG con = (ULONG)(sh << 12 | 0x0fca) << 16 | sh << 12, masks = cut + bw > f->w ? 0xffff0000 : 0xffffffff, cb = PAIR((p ? p->line : LINE) - bw * 2, line - bw * 2), ad = PAIR(f->w * 2 - bw * 2, LINE - bw * 2);
    while (h) {
        UWORD q = y - l->y, k = 0, n = h; if (q < l->split && q + n > l->split) n = l->split - q; if (p) { k = y - p->y; if (k < p->split && k + n > p->split) n = p->split - k; }
        struct Op *o = new_op(); o->con = con; o->masks = masks; o->d = spot(l, r->x, q); o->c = p ? patch_spot(p, r->x, k) : o->d; o->b = planes; o->a = mask; o->mods_cb = cb; o->mods_ad = ad;
        o->size = n << 6 | bw; o->planes = 3; o->cstep = p ? p->row : ROW; o->bstep = f->w * 2; o->top = r->y - view_y;
        y += n; h -= n; if (h) { planes += muluw(n, line); mask += muluw(n, f->w * 2); }
    }
}
#include "../../loader/src/disk.h"
#include "../../loader/src/art.h"
#include "../../sound/src/unsound.h"
#include "load.h"
#include "music.h"
enum { START = 4 };                                            // the section she starts in
#include "rules.h"
#include "sections.h"

// ---- the heroine: sprites ---------------------------------------------------------------------------
static UBYTE *nothing, *hero_buf[2]; static UWORD hero_use, hero_h, hero_n; static ULONG hero_key = ~0UL, hero_in[2]; static const struct Run *hero_run;
static void hero_pose(UWORD frame, UWORD left) {
    const struct Frame *f = hero_frames + frame; ULONG key = (ULONG)frame << 1 | left; UWORD way = hero_way[key]; if (key == hero_key && !way) return; hero_key = key;
    UWORD n = hero_use ^ 1, h = f->h, size = h * 4; hero_use = n; hero_h = h; hero_n = f->words * 2; hero_run = way ? hero_runs + way : 0;   // most frames are narrow enough for two pairs of sprites, or the pairs move sideways part-way down
    if (hero_in[n] == key) return; hero_in[n] = key;               // the moves are in among her picture, and change with her place. So it needs both copies, one of them on show
    UBYTE *d = hero_buf[n]; const UBYTE *s = (left ? hero_left_bin : hero_bin) + f->ofs;
    for (UWORD i = f->words * 2; i; i--, s += size, d += size + 8) { *(ULONG *)d = 0; *(ULONG *)(d + 4 + size) = 0; copy(d + 4, s, size); }
}

// ---- the copper list: sprites, picture addresses, then the same five instructions for each line -----
// sw: the line where sprites 6 and 7 change from the sky to the figures. was_y, was_e: the lines the beast's sprite and the brother's took. moved: the words that place them, to undo
struct CopList { UWORD glow, *ember, *ash, turn; WORD sw, was_y[2], was_e[2]; const UWORD *extra; UWORD *moved[56]; WORD fog_y, fog_e; UWORD fogged, **last, *mem, *planes, *scroll, *sprptr, *sprpos, *lines, *side; WORD back_y, front_y; UWORD *patched; UWORD patched_was; struct Lit { UBYTE *at; UWORD stride; } lit[40], *lits; struct Moved { UWORD *at, was; } moves[48], *steps; UWORD *own; UWORD *pips, pips_show; WORD pips_at; UWORD pips_row; };
static struct CopList list[2]; static UBYTE *back_chip; static UWORD *back_cols, *front_cols;
enum { EDGES = 4, BACK_MOD = BACK_ROW * 2 - 42, SMOKE_MOD = SMOKE_ROW - 42 };
#ifndef EDGE_R
#define EDGE_R 0xdd
#define EDGE_S 0xdb
#define EDGE_L 0x3f
#endif
// The lines come in five lengths, in words. The first three show some sky, so only they have to change it. In the forest:
//   16 words    wait for the right edge, black, a back colour, a front colour, two words for the stars and moon, wait for the left edge, the sky. So the borders are black
//   24          from B_AT down, where the beast and brother can be: the same, but six words for sprites 6 and 7
//   34          from SUN_AT down: and one more wait, then four colours of the sky one after another, that draw the sun. See convert.py
// In the village they all have 28, down to where the hearts can start, and the picture's lines a few more for the changes along them: wait for the right edge, black, a back colour or something else for the back layer, a front colour, another one for the back layer, the six words, wait for the left edge, the sky, and the modulo of the back layer. See crossing.py and sky.h
// MID_BLOCK, down to where the hearts can start: wait, a back colour, a front colour, and the six words. LOW_BLOCK has room for two words, which they use.
enum { PIPS_AT = 232, PIP_ROWS = 2 };                          // in the front layer: the two lines that set up the hearts, which start just below. See pips.h
enum { SKY_LINES = SKY_ENDS, LOW_LINES = PIPS_AT - ABOVE - 18, B_AT = 72 - ABOVE, SUN_AT = 139 - ABOVE, BLOCK_S = 28, NO_LINE = 999, MID_BLOCK = 18, LOW_BLOCK = 10, FOREST_LIST = 10888, VILLAGE_LIST = 12400 + EXTRA_PAIRS * 4 };
static const struct Lay { UWORD from[2], size[3]; } lays[1] = { { { B_AT, SUN_AT }, { 16, 24, 34 } } };   // the lines where the length changes, and the lengths. The village's are from its tables
static UWORD line_off[PIC_LINES + 1];                                    // in bytes from the first line
INLINE UWORD *line_at(const struct CopList *l, UWORD i) {
    return (UWORD *)((UBYTE *)l->lines + line_off[i]);
}
#define REG(r) (offsetof(struct Custom, r))
static struct { UWORD frame, left; WORD x, y; } acc_b, acc_r;     // the poses on show, and where their feet are on the screen
static WORD fl_x, fl_y; static UWORD fl_f;                      // the torch flame: where it is on the screen, and which picture
static SMALL void build_list(struct CopList *l);
static UWORD star_def[PIC_LINES][3];                                 // what sprite 6 would be given on each line for the stars: place, high, low
// the six words: place, high, low for sprite 6, then for sprite 7. Low goes last, because it switches the sprite on
static const UWORD slot_reg[6] = { 0x170, 0x176, 0x174, 0x178, 0x17e, 0x17c };
static struct Star { UWORD at, bits, y; } star_play[STARS + 2];   // in the order they flicker, and where the first of each one's words is
static UWORD slot_at[PIC_LINES];                                     // in bytes from the first line
INLINE UWORD *slots(const struct CopList *l, UWORD i) { return (UWORD *)((UBYTE *)l->lines + slot_at[i]); }
INLINE UWORD sky_end(void) { return stage == VILLAGE ? LOW_LINES : SKY_LINES; }   // from this line on, black is the colour of the sky
INLINE WORD first_slot(void) { return stage == VILLAGE ? 2 : B_AT + 2; }          // the first line where the beast's and the brother's sprites can start
static UBYTE line_words[PIC_LINES], same_to[PIC_LINES];            // how long each line is, and where the next length starts: the blitter does lines of one length at a time
INLINE UWORD stride(UWORD i) { return line_words[i]; }
INLINE UWORD seg_end(UWORD i) { return same_to[i]; }
static SMALL void measure_lines(void) {
    for (WORD i = PIC_LINES - 1; i >= 0; i--) {
        const UWORD *f = lays[0].from; line_words[i] = i >= LOW_LINES ? LOW_BLOCK : i >= sky_end() ? MID_BLOCK : stage == VILLAGE ? BLOCK_S + line_pairs[i] * 2 : lays[0].size[i < f[0] ? 0 : i < f[1] ? 1 : 2];
        same_to[i] = i == PIC_LINES - 1 || line_words[i] != line_words[i + 1] ? i + 1 : same_to[i + 1];
    }
}
struct View { WORD x, y, back_x, back_y, front_y, hop; };      // front_y: the first of the front layer's colours. hop: the part of y that is from how high up she is: 16 on the ground, and less further up. The rest follows the road uphill
INLINE void put_ptr(UWORD *c, ULONG a) { c[1] = a >> 16; c[3] = a; }
#include "pips.h"
INLINE UWORD *six_words(struct CopList *l, UWORD *c, UWORD i) { slot_at[i] = (UBYTE *)c - (UBYTE *)l->lines; for (UWORD k = 0; k < 6; k++) { *c++ = k % 3 ? slot_reg[k] : 0x1fe; *c++ = 0; } return c; }
static UWORD *forest_line(struct CopList *l, UWORD *c, UWORD i, UWORD sky) {   // what follows the first wait, down to where the sky ends. sky: the register for its colour
    *c++ = sky; *c++ = 0; for (UWORD k = 0; k < 2; k++) { *c++ = 0x1fe; *c++ = 0; }
    if (i < B_AT) for (UWORD k = 0; k < 4; k++) *c++ = heavens_table[i * 4 + k];
    else {
        UWORD *q = c, *def = star_def[i]; def[0] = def[1] = def[2] = 0; if (i < 130 - ABOVE) for (UWORD k = 0; k < 4; k += 2) for (UWORD j = 0; j < 3; j++) if (heavens_table[i * 4 + k] == slot_reg[j]) def[j] = heavens_table[i * 4 + k + 1];
        c = six_words(l, c, i); if (def[0]) q[0] = slot_reg[0]; for (UWORD k = 0; k < 3; k++) q[k * 2 + 1] = def[k];
    }
    *c++ = ((TOP + i) & 255) << 8 | EDGE_L; *c++ = 0xfffe; *c++ = sky; *c++ = i < SKY_LINES - 1 ? sky_table[i] : 0;
    if (i >= SUN_AT) { const UWORD *q = sun_table + (i - SUN_AT) * 5; *c++ = ((TOP + i) & 255) << 8 | (*q ? *q : 1); *c++ = 0xfffe; for (UWORD k = 1; k < 5; k++) { *c++ = *q ? sky : 0x1fe; *c++ = q[k]; } }
    return c;
}
static UWORD *village_line(struct CopList *l, UWORD *c, UWORD i, UWORD sky) {
    *c++ = sky; *c++ = 0; *c++ = back_table[(i + ABOVE) * 2]; *c++ = back_table[(i + ABOVE) * 2 + 1]; *c++ = 0x1fe; *c++ = 0; *c++ = i >= WATER_AT && i < WATER_AT + WATER_LINES ? 0x102 : words_b[i * 2]; *c++ = words_b[i * 2 + 1];
    c = six_words(l, c, i); *c++ = ((TOP + i) & 255) << 8 | EDGE_L; *c++ = 0xfffe; *c++ = sky; *c++ = sky_table[i]; *c++ = 0x10a; *c++ = i < SPLIT - 2 ? SMOKE_MOD : row_mod[i - (SPLIT - 2)];
    for (UWORD n = line_pairs[i]; n; n--) { UWORD w = *l->extra++; *c++ = w & 1 ? w + (TOP << 8) : w; *c++ = *l->extra++; } return c;
}
static SMALL void build_list(struct CopList *l) {
    UWORD size = stage ? VILLAGE_LIST : FOREST_LIST, *c = l->mem = chip(size), sky = cfg.bars == 1 ? 0x1fe : 0x180; l->side = chip(64); l->back_y = l->front_y = -1; l->patched = 0; l->turn = l->glow = 0;
    l->sw = NO_LINE; l->fog_y = l->fog_e = 0; l->fogged = 0; l->was_y[0] = l->was_y[1] = l->was_e[0] = l->was_e[1] = 0; l->last = l->moved; *c++ = 0x104; *c++ = stage ? 0x23 : 0x1b; l->lits = l->lit; l->steps = l->moves; l->own = 0;   // the embers go behind the front layer and in front of the back one
    *c++ = 0x084; *c++ = (ULONG)l->side >> 16; *c++ = 0x086; *c++ = (ULONG)l->side; { for (UWORD i = 0; i < 12; i++) { *c++ = 0x1a2 + i * 2; *c++ = pal_hero[i]; } }   // the hearts change these, and impact.h
    l->ember = 0; for (UWORD i = 0; i < 7; i++) { *c++ = 0x182 + i * 2; if (stage == VILLAGE && 0x182 + i * 2 == EMBER_REG) l->ember = c; if (stage == VILLAGE && 0x182 + i * 2 == ASH_REG) l->ash = c; *c++ = pal_front[i]; }   // the front colours as they are at the top
    for (UWORD i = 0; i < 3; i++) { *c++ = 0x192 + i * 2; *c++ = stage ? strip_top[i] : back_top[i]; }
    if (stage == VILLAGE) { *c++ = 0x1ba; *c++ = 0xe10; *c++ = 0x10a; *c++ = SMOKE_MOD; *c++ = 0x100; *c++ = 0x5600; }   // the embers' red, and the first line of smoke. Not before the heroine's colours, as impact.h counts from the top
    l->sprptr = c; for (UWORD i = 0; i < 16; i++) { *c++ = 0x120 + i * 2; *c++ = 0; }
    l->scroll = c + 1; *c++ = 0x102; *c++ = 0;
    l->planes = c; for (UWORD i = 0; i < 10; i++) { *c++ = 0x0e0 + i * 2; *c++ = 0; }
    *c++ = 20 << 8 | 0x41; *c++ = 0xfffe;                      // the sprites have loaded their empty headers: now place them by hand
    l->sprpos = c; for (UWORD i = 0; i < 8; i++) { *c++ = 0x140 + i * 8; *c++ = 0; *c++ = 0x142 + i * 8; *c++ = 0; }
    if (stage == VILLAGE) { *c++ = 0x174; *c++ = 0; *c++ = 0x17c; *c++ = 0; }   // switches sprites 6 and 7 on, with nothing in them
    measure_lines(); l->extra = line_extra; l->lines = c; const UWORD lines = PIC_LINES, low = LOW_LINES;
    for (UWORD i = 0; i < lines; i++) {
        line_off[i] = (UBYTE *)c - (UBYTE *)l->lines; *c++ = ((TOP - 1 + i) & 255) << 8 | EDGE_R; *c++ = 0xfffe;
        if (i < sky_end()) { c = stage ? village_line(l, c, i, sky) : forest_line(l, c, i, sky); continue; }
        for (UWORD k = i < low ? 2 : 4; k; k--) { *c++ = 0x1fe; *c++ = 0; } if (i < low) c = six_words(l, c, i);
    }
    line_off[lines] = (UBYTE *)c - (UBYTE *)l->lines; *c++ = ((TOP + PIC_LINES - 1) & 255) << 8 | EDGE_R; *c++ = 0xfffe; *c++ = sky; *c++ = 0; *c++ = 0xffff; *c++ = 0xfffe;
    if (stage == FOREST) for (UWORD i = 0; i < STARS + 2; i++) { const UWORD *s = stars + ((i + STARS - 2) * 11 % STARS) * 2; star_play[i].at = line_off[s[0]] + (s[0] < B_AT ? 18 : 22); star_play[i].bits = s[1]; star_play[i].y = s[0]; }
    if ((UBYTE *)c - (UBYTE *)l->mem > size) stats.fault |= 8;
    { pips_build(l); if (((ULONG)l->mem ^ (chip_next - 1)) >> 16) stats.fault |= 4; }   // it leaves the top half of COP2LC alone, so all of this has to be in the same 64 KB
}
// Places a joined pair. The copper sets its first place. If it moves sideways further down, the words for that are in its picture, in place of a line that is empty
static const struct Run *place_pair(UWORD *c, UBYTE *d, UWORD step, const struct Run *r, WORD x, WORD y) {
    for (UWORD first = 1; ; first = 0, r++) {
        WORD at = x + r->x, a = y + r->from, e = y + r->to; if (at < 0 || at > 460) at = 0;
        UWORD pos = a << 8 | (at >> 1 & 255), ctl = e << 8 | 0x80 | (a >> 8 & 1) << 2 | (e >> 8 & 1) << 1 | (at & 1);
        if (first) { c[1] = c[5] = pos; c[3] = c[7] = ctl; } else { ULONG both = (ULONG)pos << 16 | ctl, *q = (ULONG *)(d + r->from * 4); *q = both; *(ULONG *)((UBYTE *)q + step) = both; }   // the line before its first
        if (!r->more) return r + 1;
    }
}
static void patch_hero(struct CopList *l, WORD hx, WORD hy) {   // she is all sprites, so placing her takes only a few words of the list
    ULONG a = (ULONG)hero_buf[hero_use]; UWORD step = hero_h * 4 + 8, *p = l->sprptr, *c = l->sprpos; WORD x = hx + 128, y = hy + TOP, e = y + hero_h, shown = e > TOP;
    if (y < TOP) { if (shown) a += (TOP - y) * 4; y = TOP; }                // the part of her above the picture: her sprites start further down
    UWORD top = y << 8, end = e << 8 | 0x80 | (y >> 8 & 1) << 2 | (e >> 8 & 1) << 1;
    for (UWORD i = 0; i < 6; i += 2, p += 8, c += 8, x += 16) {   // a pair of sprites at a time, in the same place
        if (i < hero_n) { put_ptr(p, a); a += step; put_ptr(p + 4, a); a += step; } else { put_ptr(p, (ULONG)nothing); put_ptr(p + 4, (ULONG)nothing); }
        if (x < 0 || x > 460 || !shown || i >= hero_n) { c[1] = c[5] = 0; c[3] = c[7] = 0x80; } else { c[1] = c[5] = top | x >> 1; c[3] = c[7] = end | (x & 1); }
    }
    if (hero_run && y >= TOP && x > -48 && x < 508) { const struct Run *r = place_pair(l->sprpos, hero_buf[hero_use], step, hero_run, hx + 128, y); place_pair(l->sprpos + 8, hero_buf[hero_use] + step * 2, step, r, hx + 128, y); }
}
// While she lies there, she needs her sprites only for the lowest lines. Above those, the same sprites draw the orange, gold and cream of her brother, over the picture of him that the blitter draws anyway. His own sprite only reaches 16 pixels of each line.
// So nothing changes where he can't have them. Each sprite has his lines first, then the words that move it to her, then hers.
enum { GUARD_COL = GUARD_MAXH + 40 + 3, GUARD_LEAST = 12 };    // the room for each sprite, in long words, and the fewest lines worth doing
static ULONG *guard_buf[2]; static ULONG guard_key[2];
static void patch_guard(struct CopList *l) {
    UWORD n = acc_r.frame % BROS, k = l != list, w; if (n == RF_WARD) n = GF_WARD; else if (n == RF_SWING) n = GF_SWING; else if (n > RF_SWING + 2) n += GF_HIT - RF_SWING - 3; else return;
    if (acc_r.left) n += GUARD_PICS; const struct Frame *f = guard_frames + n; UWORD *c = l->sprpos; WORD her_y = c[1] >> 8 | (c[3] & 4) << 6, x = acc_r.x + 128 + (acc_r.left ? 1 - f->dx - (f->words << 4) : f->dx), y = acc_r.y + f->dy + TOP, rows = her_y - 1 - y;
    if (!her_y || y < TOP || rows < GUARD_LEAST || hero_h > 40) return; if (rows > (WORD)f->h) rows = f->h;
    ULONG *d = guard_buf[k], key = hero_key << 16 | n << 8 | (UWORD)rows; w = f->words * 2;
    if (guard_key[k] != key) {
        guard_key[k] = key; const ULONG *s = (const ULONG *)((UBYTE *)guard_bin + f->ofs), *h = (const ULONG *)hero_buf[hero_use];
        for (UWORD i = 0; i < w; i++, h += hero_h + 2, d += GUARD_COL) {
            *d = 0; if (i & 1) { for (WORD j = 0; j < rows; j++) { ULONG v = s[j]; d[j + 1] = v | v << 16 | v >> 16; } s += f->h; } else copy_longs(d + 1, s, rows);   // the second sprite of a pair has the two high bits, which are both on in his three colours
            ULONG *q = d + rows + 2; if (i < hero_n) { copy_longs(q, h + 1, hero_h); q += hero_h; } *q = 0;
        }
        d = guard_buf[k];
    }
    WORD e = y + rows; for (UWORD i = 0; i < w; i++, c += 4, d += GUARD_COL) {
        WORD at = x + (i >> 1) * 16; if (at < 0 || at > 460) at = 0; ((UWORD *)(d + rows + 1))[0] = c[1]; ((UWORD *)(d + rows + 1))[1] = c[3]; put_ptr(l->sprptr + i * 4, (ULONG)d);
        c[1] = y << 8 | (at >> 1 & 255); c[3] = e << 8 | (i & 1) << 7 | (y >> 8 & 1) << 2 | (e >> 8 & 1) << 1 | (at & 1);
    }
}
// Whenever she needs only two pairs, the third shows her brother in the colours he was drawn in, 16 pixels wide. The blitter draws all of him underneath in the colours he shares with the beast, so there is always something there when she takes it back
enum { LENT_COL = LENT_MAXH + 2 }; static ULONG *lent_buf[2]; static UWORD lent_key[2], lad_flat; static ULONG lent_n;   // lad_flat: he is drawn as a plain shape, for a flash
static void lend(struct CopList *l) {
    const struct Lent *q = lent + acc_r.frame; UWORD k = l != list, n = q->n; WORD x = acc_r.x + 128, y = acc_r.y + q->dy + TOP;
    if (!n || x < 90 || x > 480 || y < TOP || y + (WORD)n >= TOP + l->pips_at) return; ULONG *d = lent_buf[k];
    if (lent_key[k] != acc_r.frame) { lent_key[k] = acc_r.frame; const ULONG *s = lent_bin + q->at; for (UWORD i = 0; i < 2; i++, s += n, d += LENT_COL) { *d = 0; copy(d + 1, s, n * 4); d[n + 1] = 0; } d = lent_buf[k]; }
    put_ptr(l->sprptr + 16, (ULONG)d); put_ptr(l->sprptr + 20, (ULONG)(d + LENT_COL)); place_pair(l->sprpos + 16, (UBYTE *)d, LENT_COL * 4, lent_runs + q->run, x, y); lent_n++;
}
// ---- the beast's sprite and the brother's: numbers 7 and 6 -----
// Scrolling stops the chipset loading them, so the copper gives them their words on every line. Above the figures they draw the stars and moon.
// The beast's draws the skull and horns, then slides over to the light on the arm and leg. The brother's draws the torch flame, then the shirt. Where he doesn't need it, it is a second one for the beast, beside the first.
// If a spare pair of the heroine's shows him in his own colours, he doesn't need the shirt either: see "lend".
static UWORD *acc_chip[3], *flame_chip, lends; static ULONG acc_key[3]; static UBYTE backwards[256];   // the pose on show, where the blitter can read it: three words a line, high, the register for low, low
static void acc_lines(struct CopList *l, UWORD who, WORD y, WORD n, const UWORD *s) {
    if (n <= 0) return;
    volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x09f00000; TWO(bltafwm) = ~0UL; chips->bltamod = 0; chips->bltapt = (APTR)s;   // it carries on from one part to the next by itself
    UBYTE *base = (UBYTE *)l->lines + (who ? 6 : 18); const UBYTE *to = same_to + y, *words = line_words + y; const UWORD *at = slot_at + y;
    for (;;) {
        WORD k = *to - y; if (k > n) k = n; UBYTE *d = base + *at; UWORD m = *words * 2 - 6, size = k << 6 | 3; wait_blit();
        chips->bltdpt = d; chips->bltdmod = m; chips->bltsize = size; n -= k; if (n <= 0) return; y += k; to += k; words += k; at += k;
    }
}
static const UWORD *acc_pose(UWORD who, const UWORD *from, UWORD lines, ULONG key) {
    if (acc_key[who] == key) return acc_chip[who];
    acc_key[who] = key; wait_blit(); UWORD *d = acc_chip[who], n = lines >> 2; for (UWORD k = lines & 3; k; k--) { *d = *from++; d += 2; *d++ = *from++; }   // the register in between is already there
    for (; n; n--) { *d = *from++; d += 2; *d++ = *from++; *d = *from++; d += 2; *d++ = *from++; *d = *from++; d += 2; *d++ = *from++; *d = *from++; d += 2; *d++ = *from++; } return acc_chip[who];
}
static void acc_blank(struct CopList *l, UWORD who, WORD y, WORD e) { const UWORD *at = slot_at + y; UBYTE *base = (UBYTE *)l->lines + (who ? 6 : 18); for (WORD k = e - y; k > 0; k--) { UWORD *q = (UWORD *)(base + *at++); q[0] = 0; q[2] = 0; } }
INLINE void acc_move(struct CopList *l, UBYTE *base, ULONG reg, WORD y, WORD x) { UWORD *q = (UWORD *)(base + slot_at[y]); if (x < 50 || x > 232) x = 0; *(ULONG *)q = reg | (UWORD)x; *l->last++ = q; }
static void acc_draw(struct CopList *l, WORD y, WORD e, const UWORD *s, const struct Accent *a, WORD x) {   // her brother's. e: where it has to stop
    UBYTE *base = (UBYTE *)l->lines; ULONG reg = 0x1700000; const WORD *m = &a->move[0].line; WORD y0 = y, x0 = 0, t;
    if (y < first_slot()) { s += (first_slot() - y) * 3; y = first_slot(); } if (y >= e) return;
    while (t = y0 + *m, t <= y) { x0 = m[1]; m += 2; }
    acc_move(l, base, reg, y, x + x0); for (; t < e; m += 2, t = y0 + *m) acc_move(l, base, reg, t, x + m[1]);
    acc_lines(l, 1, y, e - y, s);
}
static const UWORD *bone_pose(UWORD k, const struct Bone *b, UWORD left, WORD aside, ULONG key) {   // k: 0 the first, 2 the second. aside: that one has to be a pixel further right (1) or left (-1), as its odd or even place is her brother's
    if (acc_key[k] == key) return acc_chip[k]; acc_key[k] = key; wait_blit(); const UWORD *from = beast_accents + b->at * 2; UWORD *d = acc_chip[k], n = b->n;
    if (left) { register const UWORD *a0 ASM("a0") = from; register UWORD *a1 ASM("a1") = d; register const UBYTE *a2 ASM("a2") = backwards; register UWORD d0 ASM("d0") = n; __asm volatile("jsr turn_lines" : "+a"(a0), "+a"(a1), "+d"(d0) : "a"(a2) : "d1", "cc", "memory"); }
    else for (; n; n--) { *d = *from++; d += 2; *d++ = *from++; }
    if (aside) { d = acc_chip[k]; for (n = b->n; n; n--, d += 3) if (aside > 0) { d[0] >>= 1; d[2] >>= 1; } else { d[0] <<= 1; d[2] <<= 1; } }
    return acc_chip[k];
}
static void bone_draw(struct CopList *l, UWORD who, WORD y, WORD from, WORD e, const UWORD *s, const struct Bone *b, WORD x, UWORD left) {   // the part of one of the beast's sprites between two lines. who: which sprite, as above
    if (y > from) from = y; if (y + b->n < e) e = y + b->n; if (from < first_slot()) from = first_slot(); if (from >= e) return;
    UBYTE *base = (UBYTE *)l->lines + (who ? 0 : 12); const ULONG reg = who ? 0x1700000 : 0x1780000; const struct Move2 *m = bone_moves + b->moves; WORD at = from; if (left) x -= 8;
    while (m[1].line != 255 && y + m[1].line <= from) m++;
    for (; m->line != 255; m++) { WORD t = y + m->line; if (t > at) at = t; if (at >= e) break; acc_move(l, base, reg, at, left ? x - m->x : x + m->x); }
    acc_lines(l, who, from, e - from, s + (from - y) * 3);
}
static void star_line(struct CopList *l, UWORD y, UWORD on) { UWORD *q = slots(l, y); q[0] = on && star_def[y][0] ? 0x170 : 0x1fe; q[1] = star_def[y][0]; q[3] = on ? star_def[y][1] : 0; q[5] = on ? star_def[y][2] : 0; }
// The fog under the beast's skull: four sprites side by side. The two at the front are the pair that is otherwise lent to her brother. The two behind are 6 and 7, on the lines below the skull and the torch flame.
// Its shades take the place of six of the heroine's colours, from just above it down. There is little of those below her waist. The words that place sprites 6 and 7 are free on most lines, so the colours go there.
// When she needs the third pair herself, as she crawls or falls, 6 and 7 draw the front instead, and there is nothing behind.
static struct { WORD x, y; UWORD up, left, pic; } acc_f; static UWORD *fog_chip; static UWORD fog_key;   // where it is on the screen
static void fog_lines(UWORD *d, UWORD low, UWORD high, UWORD step, const UWORD *s, UWORD n, UWORD left) {   // one of its sprites. low, high: where the two halves of a line go
    if (left) for (; n; n--, d += step) { UWORD a = *s++, b = *s++; d[low] = backwards[a & 255] << 8 | backwards[a >> 8]; d[high] = backwards[b & 255] << 8 | backwards[b >> 8]; }
    else for (; n; n--, d += step) { d[low] = *s++; d[high] = *s++; }
}
INLINE const UWORD *fog_part(UWORD i) { return fog_bin + (muluw(acc_f.pic, FOG_ALL) + (i < 2 ? i * FOG_TALL : FOG_TALL * 2 + (i - 2) * FOG_LOW)) * 2; }   // 0 and 1: the front, the foremost last. 2 and 3: behind
INLINE WORD fog_at(UWORD i) { WORD o = FOG_AHEAD - 64 + (i < 2 ? 32 + i * 16 : (i - 2) * 16); return acc_f.x + 128 + (acc_f.left ? -15 - o : o); }
static void fog_front(struct CopList *l) {                       // with her, late in the update
    UWORD k = l != list, key = 0x8000 | acc_f.pic << 7 | acc_f.up << 1 | acc_f.left, n = acc_f.up; ULONG *d = lent_buf[k]; WORD y = acc_f.y - n + 1 + TOP, e = acc_f.y + 1 + TOP;
    if (lent_key[k] != key) { lent_key[k] = key; for (UWORD i = 0; i < 2; i++) { ULONG *q = d + i * LENT_COL; q[0] = 0; fog_lines((UWORD *)(q + 1), 0, 1, 2, fog_part(i), n, acc_f.left); q[n + 1] = 0; } }
    UWORD *c = l->sprpos + 16; for (UWORD i = 0; i < 2; i++, c += 4, d += LENT_COL) {
        WORD at = fog_at(i); if (at < 90 || at > 460) at = 0; put_ptr(l->sprptr + 16 + i * 4, (ULONG)d); c[1] = y << 8 | (at >> 1 & 255); c[3] = e << 8 | (y >> 8 & 1) << 2 | (e >> 8 & 1) << 1 | (at & 1);
    }
}
static void fog_place(struct CopList *l, WORD y, UWORD k, UWORD reg, UWORD v) { UWORD *q = slots(l, y) + k * 6; q[0] = reg; q[1] = v; *l->last++ = q; }   // k: which of a line's two places
static void fog_behind(struct CopList *l, WORD from) {           // from: the first line it can have
    UWORD all = hero_n > 4, i0 = all ? 0 : 2, high = all ? FOG_TALL : FOG_LOW, short_by = FOG_TALL - acc_f.up; WORD n = (WORD)high - (WORD)short_by, y = acc_f.y - n + 1, e = acc_f.y + 1; const UWORD odd = fog_at(i0) & 1;
    if (n > 0 && y < from) { n -= from - y; } if (n > 0) {
        y = e - n; UWORD key = 0x8000 | all << 14 | acc_f.pic << 1 | acc_f.left; if (fog_key != key) { fog_key = key; wait_blit(); for (UWORD i = 0; i < 2; i++) fog_lines(fog_chip + i * FOG_TALL * 3, 2, 0, 3, fog_part(i0 + i), high, acc_f.left); }
        UWORD skip = y - (acc_f.y + 1 - (WORD)(high - short_by));
        fog_place(l, y - 3, 0, 0x1ba, fog_shades[0]); fog_place(l, y - 3, 1, 0x1bc, fog_shades[1]); fog_place(l, y - 2, 0, 0x1be, fog_shades[2]); fog_place(l, y - 1, 0, 0x172, odd); fog_place(l, y - 1, 1, 0x17a, odd);
        for (UWORD i = 0; i < 2; i++) { WORD at = fog_at(i0 + i) >> 1; acc_move(l, (UBYTE *)l->lines + i * 12, i ? 0x1780000 : 0x1700000, y, at); acc_lines(l, !i, y, n, fog_chip + (i * FOG_TALL + skip) * 3); }
        fog_place(l, e, 0, 0x1ba, pal_hero[12]); fog_place(l, e, 1, 0x1bc, pal_hero[13]); fog_place(l, e + 1, 0, 0x1be, pal_hero[14]); l->fog_y = y; l->fog_e = e;
    }
    if (all) return; l->fogged = 1; WORD at = acc_f.y - acc_f.up; for (UWORD i = 0; i < 6 && at > first_slot(); at--) for (UWORD k = 0; k < 2 && i < 3; k++) { UWORD *q = slots(l, at) + k * 6; if (*q == 0x1fe) fog_place(l, at, k, 0x1b2 + i * 2, fog_shades[i]), i++; else continue; if (i == 3) return; }
}
static void accents(struct CopList *l) {
    { UWORD **p = l->moved, **last = l->last; while (p != last) **p++ = 0x1fe; l->last = l->moved; }
    WORD oy[2], oe[2]; for (UWORD i = 0; i < 2; i++) { oy[i] = l->was_y[i]; oe[i] = l->was_e[i]; l->was_y[i] = l->was_e[i] = 0; }
    if (l->fog_e) { acc_blank(l, 0, l->fog_y, l->fog_e); acc_blank(l, 1, l->fog_y, l->fog_e); } l->fog_y = l->fog_e = 0; l->fogged = 0;
    const WORD LOW = LOW_LINES; WORD old = l->sw; if (old < NO_LINE) { UWORD *q = slots(l, old); q[6] = 0x1fe; q[7] = 0; q[8] = 0x17e; q[9] = 0; q[10] = 0x17c; q[11] = 0; }
    const UWORD ir = acc_r.frame * 2 + (acc_r.left != 0), left = acc_b.left != 0; const struct Bone *b1 = beast_bones + acc_b.frame * 2, *b2 = b1 + 1; const struct Accent *ar = &brother_accent[ir];
    WORD yb = acc_b.y + b1->dy, eb = yb + b1->n, y2 = acc_b.y + b2->dy, e2 = y2 + b2->n, yr = acc_r.y + ar->dy, er = yr + ar->n, yf = fl_y;   // lines of the list
    WORD xb = acc_b.x + 128 + left, xr = acc_r.x + 128 + ar->odd, on_b = xb > 60 && xb < 500 && b1->n, on_r = xr > 60 && xr < 500; if (!cfg.company) on_b = on_r = 0;
    if (eb > LOW - 1) eb = LOW - 1; if (e2 > LOW - 1) e2 = LOW - 1; if (er > LOW - 1) er = LOW - 1;   // the line after each one's last has to be there too, to turn its sprite off
    static const struct Accent still = { .move = { { 0, 0 }, { 999, 0 } } }; UWORD lit = on_r && fl_f != OUT, shirt = on_r && !(on_b && lends && lit); WORD ef = yf + 16, gap = yr > LOW - 1 ? LOW - 1 : yr; if (ef > gap) ef = gap;   // when he is down on the ground, the flame can reach the last line too
    const UWORD foggy = acc_f.up && cfg.company && acc_f.x > -70 && acc_f.x < 390 && acc_f.y < LOW - 4 && acc_f.y - FOG_TALL > first_slot() + 8; WORD from = 0;
    if (foggy) { from = on_b ? eb : 0; if (lit && ef > from) from = ef; from += 3; WORD y = acc_f.y + 1 - (hero_n > 4 ? FOG_TALL : FOG_LOW) + FOG_TALL - acc_f.up; if (y > acc_f.y + 1) y = acc_f.y + 1; if (y < from) y = from; y -= 3; if (er > y) er = y; if (e2 > y) e2 = y; if (er <= yr) shirt = 0; }   // what else those two sprites draw stops above it
    WORD top = on_b ? yb < y2 || !b2->n ? yb : y2 : NO_LINE; if (on_r && (lit ? yf : yr) < top) top = lit ? yf : yr; if (foggy && acc_f.y - (WORD)acc_f.up - 5 < top) top = acc_f.y - acc_f.up - 5; if (top < first_slot()) top = first_slot();
    WORD sw = top > LOW - 2 ? NO_LINE : top - 1; l->sw = sw;
    if (stage == FOREST && (old < 113 - ABOVE || sw < 113 - ABOVE)) for (WORD y = old < sw ? old : sw; y < 113 - ABOVE; y++) star_line(l, y, y < sw);
    if (sw == NO_LINE) on_b = on_r = lit = shirt = 0;
    // what each sprite draws on which lines, from the top down: the beast's first, and then for the other one the flame, the shirt and the beast's second in what is left
    struct Part { WORD y, e; UWORD what; } part[6], *p = part, *q; enum { FLAME, SHIRT, BONES }; const WORD first = first_slot();
    #define PART(from, to, is) { WORD a_ = (from), e_ = (to); if (a_ < first) a_ = first; if (a_ < e_) *p++ = (struct Part){ a_, e_, is }; }
    { WORD at = on_b && b2->n ? y2 : 999, end = on_b ? e2 : -999;
      if (lit) { PART(at, end < yf ? end : yf, BONES) PART(yf, ef, FLAME) if (at < ef) at = ef; }
      if (shirt) { PART(at, end < yr ? end : yr, BONES) PART(yr, er, SHIRT) if (at < er) at = er; }
      PART(at, end, BONES) }
    WORD a0 = on_b ? yb < first ? first : yb : 0, e0 = on_b ? eb : 0; if (a0 >= e0) a0 = e0 = 0;
    if (e0 <= oy[0] || a0 >= oe[0]) acc_blank(l, 0, oy[0], oe[0]); else { if (oy[0] < a0) acc_blank(l, 0, oy[0], a0); if (e0 < oe[0]) acc_blank(l, 0, e0, oe[0]); }   // blank what the last ones leave uncovered
    { WORD at = oy[1]; for (q = part; q != p; q++) { WORD e = q->y < oe[1] ? q->y : oe[1]; if (at < e) acc_blank(l, 1, at, e); if (at < q->e) at = q->e; } if (at < oe[1]) acc_blank(l, 1, at, oe[1]); }
    l->was_y[0] = a0; l->was_e[0] = e0; l->was_y[1] = p == part ? 0 : part[0].y; l->was_e[1] = p == part ? 0 : p[-1].e;
    const UWORD odd = lit || shirt ? xr & 1 : xb & 1; const WORD aside = (xb & 1) - odd;
    if (on_b) bone_draw(l, 0, yb, yb, eb, bone_pose(0, b1, left, 0, acc_b.frame * 2 + left), b1, xb >> 1, left);
    for (q = part; q != p; q++) {
        if (q->what == FLAME) acc_draw(l, yf, ef, flame_chip + fl_f * 48, &still, (fl_x + 128) >> 1);
        else if (q->what == SHIRT) acc_draw(l, yr, er, acc_pose(1, brother_accents + ar->at, ar->n, ir), ar, xr >> 1);
        else bone_draw(l, 1, y2, q->y, q->e, bone_pose(2, b2, left, aside, (acc_b.frame * 2 + left) * 4 + 1 + aside), b2, xb >> 1, left);
    }
    if (foggy && sw < NO_LINE) fog_behind(l, from);
    if (sw < NO_LINE) { UWORD *q = slots(l, sw); q[6] = 0x104; q[7] = 0x24; q[8] = 0x17a; q[9] = xb & 1; q[10] = 0x172; q[11] = odd; }
}
// The embers in the village glow brighter and dimmer. They have one colour, which changes on some of the lines, so those are all there is to change in the table: an eighth of them in each update. The lamps' orange stays as it is, and the beast's claws glow with them
enum { BUSY = 19800 };                                         // 83% of an update
static UWORD moon, ash_top; enum { MOON_STEPS = 8 }; static UWORD fade_to(UWORD a, UWORD b, UWORD k);   // the light: see tower.h
static UWORD busy;                                             // the last update took long, so what can wait does: the embers' glow, some of the smoke and the colours
static UWORD glow, ember_top, glow_n; enum { GLOW_LINES = PIC_LINES / 4, GLOWS = 128, SHADES = 5 }; static UWORD glow_at[GLOWS], glow_in[SHADES][GLOWS / 8][8];   // which colours in the table, and each of them in every brightness
static UWORD glowing(UWORD c, UWORD k) { UWORD r = (c >> 8) + (k >> 1), g = (c >> 4 & 15) + k; if (r > 15) r = 15; return r << 8 | g << 4 | (c & 15); }
static SMALL void glow_setup(void) {                           // the street can be higher, so the table goes on past its end
    enum { WAS = sizeof front_table / 4, ALL = WAS + 64 }; front_cols = chip(ALL * 4); memcpy(front_cols, front_table, sizeof front_table); for (UWORD i = WAS; i < ALL; i++) { front_cols[i * 2] = 0x1fe; front_cols[i * 2 + 1] = 0; }
    glow = glow_n = 0; memset(glow_at, 0, sizeof glow_at); ember_top = pal_front[(EMBER_REG - 0x182) / 2]; if (stage == VILLAGE) for (UWORD i = 0; i < WAS; i++) if (front_table[i * 2] == EMBER_REG && (front_table[i * 2 + 1] & 0xf0) < 0x40) { if (glow_n == GLOWS) { stats.fault |= 128; break; } for (UWORD k = 0; k < SHADES; k++) glow_in[k][0][glow_n] = glowing(front_table[i * 2 + 1], k); glow_at[glow_n++] = i * 4 + 2; }
}
static void glow_step(UWORD t) {
    static const UBYTE up[8] = { 0, 1, 2, 3, 4, 3, 2, 1 }; UWORD k = up[glow & 7], at = (t & 7) * (GLOWS / 8), n = GLOWS / 8; const UWORD *q = glow_at + at, *c = glow_in[k][0] + at; UBYTE *to = (UBYTE *)front_cols;
    do { UWORD d = *q++; if (!d) break; *(UWORD *)(to + d) = *c++; } while (--n);
    if ((t & 7) == 7) { if (stage == VILLAGE) ember_top = moon < MOON_STEPS ? fade_to(pal_front[(EMBER_REG - 0x182) / 2], moon_top[1], moon) : glowing(moon_top[1], k); glow++; }
}
#include "tower.h"
static UWORD twinkling;
static void twinkle(struct CopList *l) {                        // every other update one star flickers, and the one before last is bright again. Both lists get the same change
    UWORD i = twinkling >> 1; static UWORD odd; const struct Star *s = star_play + i;       // the one before last is two back
    if (++twinkling == STARS * 2) { twinkling = 0; odd++; }
    { UWORD *c = (UWORD *)((UBYTE *)l->lines + s->at), b = s->bits; if ((WORD)s->y < l->sw) { c[0] = b; c[2] = b; } if (s->y >= B_AT) star_def[s->y][1] = star_def[s->y][2] = b; }
    s += 2; { UWORD *c = (UWORD *)((UBYTE *)l->lines + s->at), b = (i + odd) >> 1 & 1 ? s->bits : 0; if ((WORD)s->y < l->sw) { c[0] = b; c[2] = 0; } if (s->y >= B_AT) { star_def[s->y][1] = b; star_def[s->y][2] = 0; } }
}
#include "sky.h"
static SMALL void line_colours(struct CopList *l, UWORD word, const UWORD *s, UWORD y, UWORD end) {   // a register and its colour for every line from y to end, from a table. word: where they go in the upper lines
    while (y < end) { UWORD e = seg_end(y); if (e > end) e = end; blit_copy(line_at(l, y) + word - (y < sky_end() ? 0 : 2), s + y * 2, 2, e - y, stride(y) * 2 - 4, 0); y = e; }
}
enum { UNDER = 16, RISES = 20 }; static WORD ground_at(WORD x);
static void patch_list(struct CopList *l, const struct Layer *s, const struct View *v) {
    if (l->patched) { *l->patched = l->patched_was; l->patched[1] = 0xfffe; l->patched = 0; }
    WORD xw = ((v->x + 15) >> 4) - 1, rel = v->y - s->y; static const UBYTE order[3] = { 0, 8, 16 };
    ULONG a = (ULONG)spot(s, xw, rel); for (UWORD i = 0; i < 3; i++, a += ROW) put_ptr(l->planes + order[i], a);
    if (stage == FOREST) {
        WORD bw = ((v->back_x + 15) >> 4) - 1; *l->scroll = (-v->x & 15) | (-v->back_x & 15) << 4;
        a = (ULONG)back_chip + muluw(v->back_y, BACK_ROW * 2) + bw * 2; put_ptr(l->planes + 4, a); put_ptr(l->planes + 12, a + BACK_ROW);
        twinkle(l);
    } else { patch_back(l, v); embers_undo(l); }
    accents(l); if (stage == VILLAGE) embers_draw(l);
    WORD low = pips_line(v); if (l->pips_at != low || l->pips_row != low) pips_place(l, low); pips_fill(l);
    wait_blit(); WORD cut = s->split - rel;                                 // the line where the picture wraps round in memory
    if (cut > 0 && cut < PIC_LINES) {
        UWORD *p = cut >= low && cut < low + PIP_ROWS ? pip_row(l, cut - low) : line_at(l, cut), *c = l->side; ULONG back = (ULONG)(p + 2);
        l->patched = p; l->patched_was = p[0]; p[0] = 0x08a; p[1] = 0;
        *c++ = (l->patched_was & 0xff00) | (EDGES ? EDGE_S : 0xd9); *c++ = 0xfffe; if (EDGES) { *c++ = 0x180; *c++ = 0; } a = (ULONG)spot(s, xw, s->split);
        for (UWORD i = 0; i < 3; i++, a += ROW) { *c++ = 0x0e2 + order[i]; *c++ = a; }   // the whole layer is in one 64 KB
        if (!EDGES) { *c++ = 0x084; *c++ = back >> 16; } *c++ = 0x086; *c++ = back; *c++ = 0x08a; *c++ = 0;
    }
    pip_row(l, PIP_ROWS)[1] = cut == low + PIP_ROWS ? (ULONG)l->side : (ULONG)line_at(l, low + PIP_ROWS);
    put_ptr(l->sprptr + 24, (ULONG)nothing); put_ptr(l->sprptr + 28, (ULONG)nothing);
    // When the view moves up or down, the colours of both layers move with it. That is slow, so only one of them does in an update, and the other follows in this list's next one
    const WORD front = v->front_y; UWORD fresh = stage == FOREST && l->back_y != v->back_y, other = l->front_y != front; if (busy && l->front_y != -1 && ++l->turn & 1) fresh = other = 0; else if (fresh && other && l->back_y != -1) { l->turn++; if (l->turn & 1) fresh = 0; else other = 0; } if (fresh) {                              // the back layer's colours move with it
        l->back_y = v->back_y;
        line_colours(l, 4, back_cols + v->back_y * 2, 0, PIC_LINES);
    } else if (stage == FOREST && l->back_y != v->back_y) line_at(l, EYES - l->back_y)[3] = back_cols[EYES * 2 + 3];   // they are still to come. The eyes' line is orange, which would show on the brush next to it, so until then it has the colour of the line below
    const UWORD first = 0, lines = PIC_LINES; if (other) { l->front_y = front; line_colours(l, 6, front_cols + front * 2, first, lines); }
    else if (stage == VILLAGE && !fresh && !busy && (++l->turn & 3) == 0) { line_colours(l, 6, front_cols + front * 2, l->glow < first ? first : l->glow, l->glow + GLOW_LINES); l->glow += GLOW_LINES; if (l->glow == lines) l->glow = 0; }   // the embers' glow, some lines at a time, over and over
    if (l->ember) { *l->ember = ember_top; *l->ash = ash_top; }
}

// ---- the scene ----------------------------------------------------------------------------------------
struct Actor { WORD x, y; UWORD left, frame; };
#include "impact.h"
#include "control.h"
#include "breeze.h"
static void actor(struct Actor *a, UWORD who) {               // 1 beast, 2 brother
    if (who == 1) { a->y = GROUND + 1 - foe.h; a->x = foe.x >> 4; a->left = foe.left; a->frame = foe.frame; if (foe.ghost == 2) a->x = -2000; } else { a->y = GROUND + 1 - bro.h; a->x = bro.x >> 4; a->left = bro.left; a->frame = bro.frame + (bro.left ? BROS : 0); }   // he has his own pictures for facing left
    if (!cfg.company || (who == 2 && (out_of_sight() || lad.inside == HIDDEN))) a->x = -2000;                            // out of sight
}
// The view keeps her and the beast in the picture, with room to shoot at it. "look" is how far ahead of her its middle is.
enum { AHEAD = 24, SHARE = 45, SIGHT = 88, SEEN = 235, LOST = 275 };        // with no beast about, she sees a little more ahead. SHARE: the most the view gives up to the beast while she moves, and SIGHT while she aims or stands to face it. Beyond LOST it is let go, and nearer than SEEN picked up again
// The view doesn't copy her every jerk. Below, in sixteenths of a pixel for each update:
enum { VIEW_GAIN = 20, SLACK_GAIN = 3, SLACK_TOP = 40, SLACK_MOST = PX(48),  // how fast it takes up a change of her speed. When she is moved by something else, such as a climb or a pull, it lets her go ahead, by SLACK_MOST at most, and then makes that up
    LOOK_GAIN = 8, LOOK_TOP = PX(2), AIM_TOP = PX(5), FIGHT_TOP = PX(5),     // how fast it starts to look elsewhere, and how fast it then goes, also while she aims and in the long fights
    HOP_GAIN = 4, HOP_TOP = PX(1.5), HOP_LEAST = PX(1) };                    // how it goes up and down with her. Its last steps are a pixel in every update, as each costs less if the next follows at once
static struct Glide { WORD last, speed, slack, makes_up, looks, look, hop, hops, part; UWORD held; } glide;   // look: how far ahead of her the middle of the view is. slack: how far the view is ahead of where it would be if it copied her
INLINE WORD ease(WORD speed, WORD far, WORD top, WORD gain) { far = (WORD)(far * 3) >> 4; return toward(speed, far > top ? top : far < -top ? -top : far, gain); }   // the next speed of something that is this far from where it should be. It starts and stops gently
static UWORD stays_on, turned_in;           // the last swap of the copper lists came too late for its picture, so the other list is on the screen until that one ends. And the picture it came in
static WORD climbed;                      // how far the view has gone up with the road. UNDER: how much more of the wall under the street the village shows than the forest does of its earth, for the cellars
static SMALL void view_starts(WORD ahead) { memset(&glide, 0, sizeof glide); glide.look = ahead * 16; glide.last = (WORD)her.x; view_x = (WORD)(her.x >> 4) + ahead - 160; if (stage == VILLAGE) climbed = ground_at(view_x + 160); }
// The layer has 32 lines more than the picture, so its first can stay as it is while the view moves by up to 32
static WORD first_row(WORD now, WORD y) { while (y < now) now -= 16; while (y > now + 31) now += 16; return now; }
static void camera(struct View *v) {
    register struct Glide *g = &glide; __asm__("" : "+a"(g));               // through a register the settings are quicker to reach, and GCC would undo that if it knew
    const LONG x = her.x; const WORD me = x >> 4, vx = her.vx; WORD d = (WORD)(foe.x >> 4) - me, far = d < 0 ? -d : d, want = her.left ? -AHEAD : AHEAD, top = LOOK_TOP; UWORD mode = her.mode;
    if (!foe.here || far > LOST) g->held = 0; else if (far < SEEN) g->held = 1;
    if (rules.state == R_LAST) want = -AHEAD;
    else if (mode == M_CHARGE || mode == M_SHOT) { want = her.left ? -SIGHT : SIGHT; top = AIM_TOP; }   // an angled shot goes about 230 pixels
    else if (g->held) {
        UWORD still = vx < 16 && vx > -16 && her.left == (d < 0); WORD most = still ? SIGHT : SHARE;   // her back is to it: she needs to see what she is running into
        want = d >> 1; if (want > most) want = most; else if (want < -most) want = -most;
    }
    const WORD moved = (WORD)x - g->last; g->last = x; WORD speed = g->speed, slack = g->slack, back = g->makes_up;
    UWORD at_gate = siege.state == S_WINDS; if (rules.fight == FIGHTING || at_gate) {
        const WORD last = at_gate ? GATE_VIEW : FIGHT_VIEW, first = at_gate ? GATE_BACK : FIGHT_BACK; WORD to = foe.here ? me + (d >> 1) - 160 : me - 160; if (to > me - 40) to = me - 40; if (to < me - 280) to = me - 280; if (to > last) to = last; if (to < first) to = first;
        WORD goes = ease(speed + g->looks + back, (to - view_x) << 4, FIGHT_TOP, LOOK_GAIN), part = g->part + goes; view_x += part >> 4; part &= 15; g->part = part;
        g->speed = speed = toward(speed, vx, VIEW_GAIN); g->look = (WORD)(((LONG)(view_x + 160) << 4) + part - x); g->slack = g->makes_up = 0; g->looks = goes - speed;
    } else {   // the view stays near the cave in the long fight, and moves on from there afterwards
        if (slack | back || moved != vx || (UWORD)(vx - speed + VIEW_GAIN) > VIEW_GAIN * 2) {   // otherwise it simply goes along with her, as it mostly does
            speed = toward(speed, vx, VIEW_GAIN); slack += speed - moved; WORD to = -slack >> 4; back = toward(back, to > SLACK_TOP ? SLACK_TOP : to < -SLACK_TOP ? -SLACK_TOP : to, SLACK_GAIN); slack += back;
            if (slack > SLACK_MOST) slack = SLACK_MOST; else if (slack < -SLACK_MOST) slack = -SLACK_MOST;
            else if (slack < 16 && slack > -16 && back < 4 && back > -4 && speed == vx) slack = toward(slack, back = 0, 1);
            g->slack = slack; g->makes_up = back; g->speed = speed;
        } else g->speed = vx;
        WORD look = g->look, looks = g->looks; if (mode == M_STRIKE || mode == M_HIT) want = look >> 4;
        want = (want << 4) - look; if (looks || (UWORD)want > 5) { g->looks = looks = ease(looks, want, top, LOOK_GAIN); g->look = look += looks; }
        WORD to = (WORD)((x + (look + slack + 8)) >> 4) - 160;
        if (stage == VILLAGE) { WORD was = view_x, most = was + ((GATE_VIEW - was + 3) >> 2); if (to > most) { g->look = look - ((to - most) << 4); to = most; } }   // it slows down before the last place it can go
        view_x = to;
    }
    v->x = view_x; WORD h = ((her.h >> 4) - ground_at(me)) >> 2, high = stage == FOREST ? 8 : RISES, hop = g->hop; if (h < 0) h = 0; if (h > high) h = high;
    WORD rise = (h << 4) - hop; if (rise) {
        WORD hops = g->hops; if (rise <= HOP_LEAST && rise >= -HOP_LEAST) { hop += rise; hops = 0; }
        else { WORD to = (WORD)(rise * 3) >> 4; if (rise > 0) { if (to < HOP_LEAST) to = HOP_LEAST; else if (to > HOP_TOP) to = HOP_TOP; } else if (to > -HOP_LEAST) to = -HOP_LEAST; else if (to < -HOP_TOP) to = -HOP_TOP; hops = toward(hops, to, HOP_GAIN); hop += hops; }
        g->hops = hops; g->hop = hop; h = (hop + 8) >> 4; if (h < 0) h = 0; if (h > high) h = high;
    }
    v->hop = 16 - h; v->y = v->hop + ABOVE + MAP_PAD; WORD road = 0; if (stage == VILLAGE) { WORD to = road = ground_at(v->x + 160), far = to - climbed; climbed = far > 24 || far < -24 ? to : toward(climbed, to, 2); // It rises with her up to the roofs, by RISES at most. The map's top is nearer on the hill, so there and at the tower it rises by 8
        WORD most = 16 + ABOVE + UNDER + MAP_PAD - climbed - 4; if (most > RISES) most = RISES; if (h > most) h = most; v->hop = 16 - h; v->y = v->hop + ABOVE + UNDER + MAP_PAD - climbed; }   // the edge of the street stays where it is on the screen
    v->back_x = v->x >> 2; if (stage == FOREST) { static WORD from; WORD at = v->back_x - from; while (at >= BACK_W) { at -= BACK_W; from += BACK_W; } while (at < 0) { at += BACK_W; from -= BACK_W; } v->back_x = at; }   // what is left over after dividing by BACK_W, without the slow division v->back_y = ABOVE + (v->hop >> 1); v->front_y = v->y - MAP_PAD; v->front_y += road;
}

// ---- input --------------------------------------------------------------------------------------------
static UBYTE key_ack, key_down;                                 // key_down: the arrow keys and the space bar work as a joystick too
static UWORD key(void) {                                       // a newly pressed key, or 0xff
    if (key_ack) { CIAA(14) &= ~0x40; key_ack = 0; }
    if (!(CIAA(13) & 8)) return 0xff;
    UBYTE c = ~CIAA(12); c = c >> 1 | c << 7; CIAA(14) |= 0x40; CIAA(12) = 0; key_ack = 1;
    UBYTE k = c & 0x7f, bit = k == 0x4e ? STICK_RIGHT : k == 0x4f ? STICK_LEFT : k == 0x4c ? STICK_UP : k == 0x4d ? STICK_DOWN : k == 0x40 ? STICK_FIRE : 0;
    if (c & 0x80) key_down &= ~bit; else key_down |= bit;
    return c & 0x80 ? 0xff : c;
}
static UWORD joystick(void) {
    UWORD d = hw.joy1dat; return (d >> 1 & 1) | (d >> 9 & 1) << 1 | ((d >> 9 ^ d >> 8) & 1) << 2 | ((d >> 1 ^ d) & 1) << 3 | (CIAA(0) & 0x80 ? 0 : STICK_FIRE) | key_down;
}
static SMALL UWORD fire_pressed(UWORD afresh) {                  // it has to be let go first. It looks once a picture. afresh: start again, as if it were held
    static UWORD was; if (afresh) { was = 1; key_down = 0; return 0; }
#ifdef BOT
    { static UWORD n; if (cfg.bot & 64 && !(++n & 63)) return 1; }   // presses it by itself
#endif
    while (beam() >= 128) {} while (beam() < 128) {} key(); UWORD f = joystick() & STICK_FIRE, now = f && !was; was = f; return now;
}

// ---- start-up -------------------------------------------------------------------------------------------
static __attribute__((interrupt)) void vblank(void) { hw.intreq = INTF_VERTB; hw.intreq = INTF_VERTB; fields++; }
static void take_over(void) {
    hw.intena = 0x7fff; hw.intreq = 0x7fff; hw.dmacon = 0x7fff;
    CIAA(13) = 0x7f; CIAB(13) = 0x7f; (void)CIAA(13); (void)CIAB(13);
    CIAB(14) = CIAB(15) = 0;                                     // both timers of CIA B are for the music
    CIAA(15) = 0; CIAA(6) = 0xff; CIAA(7) = 0xff; CIAA(15) = 0x11;   // timer B of CIA A runs freely, for measuring. Its timer A would disturb the keyboard
    *(volatile APTR *)0x6c = (APTR)vblank;
}
static SMALL void guard_setup(void) { for (UWORD i = 0; i < 2; i++) { guard_buf[i] = (ULONG *)chip(GUARD_COL * 6 * 4); guard_key[i] = ~0UL; lent_buf[i] = (ULONG *)chip(LENT_COL * 8); lent_key[i] = 0xffff; } fog_chip = stage == VILLAGE ? chip(FOG_TALL * 12) : 0; fog_key = 0; if (fog_chip) for (UWORD i = 0; i < FOG_TALL * 2; i++) fog_chip[i * 3 + 1] = i < FOG_TALL ? 0x174 : 0x17c; }
static SMALL void flame_setup(void) {                          // each picture of the flame three times: upright, and leaning to the left and to the right
    UWORD *d = flame_chip = chip(FLAME_LINES * 18); for (UWORD k = 0; k < 3; k++) for (UWORD i = 0; i < FLAME_LINES; i++, d += 3) {
        const UWORD *s = flame_lines + i * 2; UWORD up = 15 - (i & 15), by = up * up / 48; d[1] = 0x174; for (UWORD j = 0; j < 2; j++) d[j * 2] = !k ? s[j] : k == 1 ? s[j] << by : s[j] >> by; }
}
static SMALL void setup(void) {
    hw.dmacon = 0x7fff; chip_next = 0x400; chip_end = stage ? (ULONG)CHIP_SMOKE - 8 : (ULONG)chip_back; hw.intena = 0x7fff; pending = spilled = 0; key_down = 0;
    memset((void *)&stats, 0, sizeof stats); stats.fast_data = sizeof brother_mem + sizeof hero_bin + sizeof hero_left_bin + sizeof music_bin + sizeof map_bin + sizeof beast_accents + sizeof guard_bin + sizeof lent_bin + sizeof tables;
    back_n = 0; op_end = op_next = ops; stale_x = stale_y = 32767;   // nothing left over from the last run
    LINES = MAX_LINES; TOTAL = (LONG)LINES * LINE; pending_row = 0;
    for (UWORD i = 0; i <= LINES; i++) line_ofs[i] = i * LINE;
    hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_BLITTER | DMAF_BLITHOG;
    // Picture memory and the two lists each have to be in one 64 KB. In the village, what is between the lists fills most of the rest of the first
    if (stage == FOREST) { build_list(&list[0]); build_list(&list[1]); if ((chip_next ^ (chip_next + TOTAL + GUARD + PAD)) >> 16) chip_next = (chip_next | 0xffff) + 1; }
    screen.mem = (UBYTE *)chip(TOTAL + GUARD + PAD) + PAD; if (stage == VILLAGE) { build_list(&list[0]); smoke_setup(); }
    guard_setup(); if (stage == FOREST) { back_cols = chip(sizeof back_table); memcpy(back_cols, back_table, sizeof back_table); } glow_setup(); flame_setup();   // the flame is here because in the village there is a gap after it, up to the next 64 KB
    if (stage == VILLAGE) { if ((chip_next ^ (chip_next + VILLAGE_LIST + 64 + 512)) >> 16) chip_next = (chip_next | 0xffff) + 1; build_list(&list[1]); }
    pips_setup();
    tiles = chip_tiles; for (blank = 0; blank < places[stage].tiles * 48U; blank += 48) { const UBYTE *t = TILE_AT(blank); UWORD i = 0; while (i < 96 && !t[i]) i++; if (i == 96) break; }
    map = ring; map_cols = RING; map_rows = MAP_ROWS;
    back_chip = chip_back + (stage == FOREST ? 2 : 0); if (stage == VILLAGE) memcpy(back_chip, crossing, PIC_ROWS * PIC_LINE);
    if (stage == FOREST) { grass_art = chip(GRASS_BYTES * 2); const UWORD *from = grass_art_bin;   // the mask three times over, then the picture. grass_art_bin has only the picture
      for (UWORD k = 0; k < KINDS; k++) for (UWORD i = 0, done = 0xffff; i < 4; i++) { if (grass_kinds[k].at[i] == done || (i == 1 && grass_kinds[k].at[1] == grass_kinds[k].at[3])) continue; done = grass_kinds[k].at[i];
          UWORD h = grass_kinds[k].h; const UWORD *s = from + done / 2; UWORD *m = (UWORD *)(grass_art + done * 2), *a = m + h * 3; for (UWORD y = 0; y < h; y++, s += 3) { UWORD q = s[0] | s[1] | s[2]; *m++ = q; *m++ = q; *m++ = q; *a++ = s[0]; *a++ = s[1]; *a++ = s[2]; } } }
    // figures
    beast = (struct Figure){ .frames = beast_frames, .art = chip_beast, .in_chip = 1 }; brother = (struct Figure){ .frames = brother_frames, .art = brother_mem };
    UWORD bb = BEAST_MAXW * BEAST_MAXH * 6, rb = BROTHER_MAXW * BROTHER_MAXH * 6;
    for (UWORD i = 0; i < 2; i++) {                              // room for the poses in use, with slack around them for the blitter flip
        beast.buf[i] = (UBYTE *)chip(bb + 160) + 16;
        brother.buf[i] = chip(rb); beast.mask[i] = chip(bb / 3); brother.mask[i] = chip(rb / 3); hero_buf[i] = (UBYTE *)chip(SPR_BYTES + 8) + 8;
    }
    { patch_setup(&behind[0], BEAST_MAXW + 2, ((BEAST_MAXH + 30) & ~15) + PATCH_MORE); patch_setup(&behind[1], BROTHER_MAXW + 2, (BROTHER_MAXH + 30) & ~15); }   // for him the swing of the torch is so much higher than the rest that they have the extra lines anyway
    shine_chip = chip(SHINE_LINES * 12); shine_at = 999; for (UWORD i = 0; i < SMALL_ONES; i++) small_save[i] = chip(stage == FOREST ? (WHIRL_WORDS + 1) * 6 * WHIRL_ROWS : MOST(3 * 32, 2 * SHINE_LINES) * 6);   // the largest is the whirl, or in the village a burst or the torchlight
    point_chip = chip(POINT_HIGH * 24); point_key = 0;
    UBYTE *ar = chip(ARROW_BYTES), *am = chip(SMALLS * 32); copy(ar, arrows_bin, ARROW_BYTES);
    for (UWORD i = 0; i < SMALLS; i++, ar += 96, am += 32) { make_mask(am, ar, 1, 16); arrow[i] = (struct Pose){ ar, am, -8, -8, 1, 16 }; }
    for (UWORD i = 0; i < SMALLS; i++) {         // masks with all three planes in them, so small things take one blit
        struct Pose *q = &arrow[i]; UWORD *to = chip(q->w * q->h * 6); const UWORD *from = (const UWORD *)q->mask; q->mask3 = (UBYTE *)to; wait_blit();
        for (UWORD y = 0; y < q->h; y++, from += q->w) for (UWORD k = 0; k < 3; k++) for (UWORD x = 0; x < q->w; x++) *to++ = from[x];
    }
    for (UWORD i = 0; i < 3; i++) { acc_chip[i] = chip(ACCENT_LINES * 6); for (UWORD k = 0; k < ACCENT_LINES; k++) acc_chip[i][k * 3 + 1] = i ? 0x174 : 0x17c; acc_key[i] = ~0UL; } lends = 0; for (UWORD i = 0; i < 256; i++) { UWORD v = half_flip(i) >> 8; v = (v >> 2 & 0x33) | (v << 2 & 0xcc); backwards[i] = (v >> 1 & 0x55) | (v << 1 & 0xaa); } impact_setup(); for (UWORD i = 0; i < 2; i++) mix.buf[i] = chip(MIX_BYTES);
    nothing = chip(1200); memset(nothing, 0, 1200); hw.spr[6].dataa = hw.spr[6].datab = hw.spr[7].dataa = hw.spr[7].datab = 0;   // scrolling breaks sprites 6 and 7: keep them blank
    hero_key = hero_in[0] = hero_in[1] = ~0UL; hero_use = 0;
    music_start_up(chip_samples, cfg.music ? cfg.music - 1 : 0);
    // set aside what the full game would need, on top of the smaller amounts loaded here
    stats.chip_used = chip_next + 0x80000 - chip_end;
    { ULONG full = 160 * 1024L - SOUND_BYTES + 10 * 1024L; chip(full); }
    stats.chip_reserved = chip_next + 0x80000 - chip_end;
    // display
    hw.bplcon0 = 0x5600; hw.bplcon2 = 0x1b; hw.diwstrt = TOP << 8 | (EDGES ? 0x84 : 0x81); hw.diwstop = ((TOP + PIC_LINES) & 255) << 8 | (EDGES ? 0xbc : 0xc1); hw.ddfstrt = 0x30; hw.ddfstop = 0xd0;   // with black borders the picture is 312 pixels wide, to end where the copper can change the sky
    hw.bpl1mod = LINE - 42; hw.bpl2mod = BACK_MOD;
    for (UWORD i = 0; i < 32; i++) hw.color[i] = 0;
    for (UWORD i = 0; i < 7; i++) hw.color[i + 1] = pal_front[i];
    for (UWORD i = 0; i < 15; i++) hw.color[i + 17] = pal_hero[i];
    memset(&her, 0, sizeof her); memset(shots, 0, sizeof shots); memset(sticks, 0, sizeof sticks); gale.life = 0; memset(&foe, 0, sizeof foe); memset(&bro, 0, sizeof bro); flash = 0;
    if (stage == VILLAGE) { embers_start(); }
    rules_start(); her.x = PX(1) * (START * 256L + (stage == VILLAGE && !cfg.spare ? -86 : 80));   // in the village, before the grain store
#ifdef BOT
    if (cfg.bot & 8) { her.x += PX(1) * (LENGTH - 2) * 256L; rules.fight = WON; }      // near the end, to look at it
    if (stage == VILLAGE && cfg.spare) { her.x += PX(1) * (cfg.spare & 15) * 256L; }   // to begin further on
    if (cfg.bot & 256) her.x += PX(1) * (CAVE - START - 1) * 256L;   // near the cave
    if (cfg.bot & 16) rules.falls = 1;                           // as if she had fallen
    if (cfg.bot & 128) rules.life = 1;                           // nearly down
    if (cfg.bot & 32) rules.torch = 0;                           // as if his torch were out
#endif
    foe.x = her.x + PX(1) * 130L; bro.x = her.x - PX(1) * 50L; order_n = 0; memset(thorn, 0, sizeof thorn); memset(works, 0, sizeof works); memset(mends, 0, sizeof mends); mending = lifted = 0; village_starts(); memset(&fog, 0, sizeof fog); order_seed = cfg.demo ? cfg.demo : cfg.seed ? cfg.seed : (UWORD)(fields ^ beam() ^ timer()); boxes_at = -1; boxes_near(her.x >> 4); foe.here = cfg.company; mind_starts(foe.x); lad_starts(bro.x); foe.left = mind.left = 1;
    moon = moon_at = 0; ash_top = pal_front[(ASH_REG - 0x182) / 2]; if (stage == VILLAGE) { tower_follow((WORD)(her.x >> 4) - 160); smoke_start(); }
    if (rules.on) {                                              // in the forest the beast is already there, behind them, roaring
        her.x += PX(1) * 56L; her.h = floor_under(her.x >> 4, 127) << 4; mind_starts(her.x - PX(1) * 110L); lad_starts(her.x + PX(1) * 48L);
        if (stage == VILLAGE) { rules.gone = QUIET; foe.x = her.x - PX(1) * 900L; }   // nowhere to be seen for a while
        else { mind.edge = ROARS; go_to(B_ROAR); foe.left = mind.left = 0; foe.frame = BF_ROAR; }
    }
    view_starts(rules.on && stage == FOREST ? -SHARE : AHEAD);
}

// ---- results page ---------------------------------------------------------------------------------------
static void num(UWORD col, ULONG v) { char b[12]; UWORD i = 11; b[11] = 0; do { b[--i] = '0' + v % 10; v /= 10; } while (v); put(col - (11 - i), b + i); }
static SMALL void results(void) {
    hw.dmacon = 0x7fff; wait_blit(); clear_page();
    page_at = 8; put(1, "UMBRAGE PROTOTYPE, STEP 2"); page_at = 26; put(1, "Percent of one update"); put(26, "Mean"); put(34, "Worst"); page_at = 40;
    ULONG n = stats.updates ? stats.updates : 1;               // an update is 23,890 ticks
    for (UWORD j = 0; j < J_WAIT; j++, page_at += 11) { put(1, job_name[j]); num(30, stats.sum[j] / n * 100 / 23890); num(39, stats.max[j] * 100UL / 23890); }
    put(1, "Everything"); num(30, stats.work_sum / n * 100 / 23890); num(39, stats.work_max * 100UL / 23890); page_at += 18;
    put(1, "Updates"); num(30, stats.updates); page_at += 11; put(1, "Late"); num(30, stats.late); page_at += 11;
    put(1, "Drawn too late (would flicker)"); num(39, stats.burst_late); page_at += 11;
    put(1, "Chip memory with space set aside"); num(39, stats.chip_reserved); page_at += 11;
    put(1, "Loading time, ms"); num(30, loading.ms); page_at += 18; put(1, "F1-F3 change the test. F10 runs it.");
    show_page();
}
#include "journey.h"
static UWORD blow;                                             // F4 hits her
static UWORD other_stage;                                      // F7 goes to the other stage
static UWORD handle_key(UWORD k) {                             // true if the test has to start again
    if (k == 0x50) cfg.demo = !cfg.demo; else if (k == 0x51) cfg.bars ^= 1; else if (k == 0x52) cfg.company ^= 1; else if (k == 0x53) { blow = STICK_HIT; return 0; } else if (k == 0x54) { music_ask(); return 0; } else if (k == 0x56) { other_stage = 1; torches = STRIKES; return 1; }
    else if (k == 0x55) { cfg.music = !cfg.music; music_silence(); music_play(music.block); music_resume(); return 0; } else return k == 0x59;
    return 1;
}

static void ai_work(UWORD n) {
    static UWORD word = 7; register ULONG d0 ASM("d0") = n; register UWORD *a0 ASM("a0") = &word;
    if (d0) __asm volatile("jsr ai_load" : "+d"(d0), "+a"(a0) : : "d1", "d2", "d3", "cc");
}

// The stick is read as late as it can be, and the heroine placed at once. The camera and the others see where she went one update later.
enum { HERO_LINE = 142 };                                      // on one screen: after the high, small things and before the big ones
static volatile struct { ULONG sum; UWORD n, least, most, missed; } lag;   // lines from reading the stick to the start of the picture that shows it
static void hero_step(struct CopList *l, const struct View *v, UWORD t, UWORD last_flip) {
    UWORD was = job_now; job(J_HERO); ULONG at = beam_now(); UWORD f = (UWORD)(at >> 16) - last_flip, lines = f < 2 ? (2 - f) * 263 - (UWORD)at : 0;
    { lag.sum += lines; lag.n++; if (lines < lag.least) lag.least = lines; if (lines > lag.most) lag.most = lines; }
    control(rules.on && rules.state != R_PLAY ? last_stick() : (cfg.demo ? demo_stick(t) : BOT_OR(joystick())) | blow); blow = 0; hero_pose(her.frame, her.left != 0);
    ULONG were = lent_n; const struct Frame *hf = hero_frames + her.frame; patch_hero(l, (WORD)(her.x >> 4) + (her.left ? 1 - hf->dx - (hf->words << 4) : hf->dx) - v->x, unseen() || out_of_sight() ? -99 : GROUND + 1 - (her.h >> 4) + hf->dy - v->y); if (her.mode == M_DOWN && her.frame > F_FALL + 1 && (!lad.shaken || lad.struck) && !lad.inside) patch_guard(l); else if (hero_n < 5 && l->fogged) fog_front(l); else if (hero_n < 5 && !her_flash && !lad_flat && cfg.company) lend(l); lends = lent_n != were; impact_hero(l, v);
    { static UWORD was; UWORD c = flash ? 0xfff : pal_hero[14]; if (c != was && !l->fogged) hw.color[31] = was = c; }   // a full charge glints. The fog changes this colour part-way down
    if ((UWORD)(fields - last_flip) > 1) lag.missed++;
    job(was);
}

// ---- one run of the test ----------------------------------------------------------------------------------
static UWORD run(void) {                                       // returns 1 to start again straight away, 2 at the end of the stage, and 0 to show the results
    struct View v; struct Actor a; UWORD t = 0, k = 0, last_flip; const UWORD t0 = 0;
    setup(); cfg.over = 0; camera(&v); if (stage == VILLAGE) smoke_follow(v.x); WORD wx = ((v.x + 15) >> 4) - 1, wy = first_row(16, v.y); ring_start(wx); place(&screen, wx, wy);
    for (UWORD i = 0; i < 2; i++) { actor(&a, 1); prepare(&beast, a.frame, a.left, i ? 12 : 3); if (i) { set_side(&beast, a.frame, a.left); beast.use ^= 1; } }
    for (UWORD i = 0; i < 2; i++) { actor(&a, 2); prepare(&brother, a.frame, a.left, i ? 12 : 3); if (i) { set_side(&brother, a.frame, a.left); brother.use ^= 1; } }
    hero_pose(F_IDLE, 0); patch_list(&list[0], &screen, &v); patch_hero(&list[0], 0, -99); memset((void *)&lag, 0, sizeof lag); lag.least = 999; wait_blit();
    hw.cop1lc = (ULONG)list[0].mem; hw.intreq = 0x7fff; hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB | INTF_EXTER;
    while (beam() < 240) {} hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_RASTER | DMAF_COPPER | DMAF_BLITTER | DMAF_SPRITE | DMAF_BLITHOG;
    music_resume(); stays_on = 0;
    last_flip = fields; while (fields == last_flip) {} last_flip = fields; k = 1;
    for (UWORD j = 0; j < JOBS; j++) acc[j] = 0; job_last = timer(); job_now = J_LOGIC; job_acc = acc + J_LOGIC;
    static struct { UWORD left, frame; } next_b, next_r, shown_r, shown_b; UWORD same_b = 0, same_r = 0;   // same: the next pose is the one on show, so there is nothing to prepare

    for (;; t++) {
        struct Layer *s = &screen; struct CopList *l = &list[k];
        cfg.tick = t; job(J_LOGIC);
        UWORD c = key(); if (c != 0xff && handle_key(c)) return 1; if (c == 0x45) return 0;
        if (cfg.run && t >= cfg.run) return 0;
        if (cfg.hold && t >= cfg.hold) { hw.intena = 0x7fff; cfg.over = 2; while (cfg.over == 2) {} hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB | INTF_EXTER; last_flip = fields; job_last = timer(); }   // test scripts stop here to look
        boxes_near(her.x >> 4); others(t); if (rules.on && rules_step()) return 2; camera(&v); wx = ((v.x + 15) >> 4) - 1; wy = first_row(wy, v.y); ring_follow(wx); if (stage == VILLAGE) { tower_follow(v.x); job(J_COPPER); moon_follow(v.x); sky_step(t, big_over, busy); smoke_follow(v.x); if (!busy) glow_step(t); }
        // the beast starts a pose on one update and the brother on the next, two updates before it is shown
        UWORD pb = t & 1, pr = pb ^ 1;
        job(J_BEAST);
        if (!pb) { if (t != t0 && !same_b) beast.use ^= 1; shown_b = next_b; actor(&a, 1); same_b = t != t0 && a.left == next_b.left && a.frame == next_b.frame; if (!same_b) { next_b.left = a.left; next_b.frame = a.frame; set_side(&beast, a.frame, a.left); } }
        if (!same_b) prepare(&beast, next_b.frame, next_b.left, pb ? S_TWO | S_MASK : S_COPY | S_ONE); wait_blit();
        job(J_BROTHER);
        if (!pr) { if ((UWORD)(t - t0) > 1 && !same_r) brother.use ^= 1; shown_r = next_r; actor(&a, 2); same_r = t > 1 && a.left == next_r.left && a.frame == next_r.frame; if (!same_r) { next_r.left = a.left; next_r.frame = a.frame; set_side(&brother, a.frame, a.left); } }
        if (t != t0 && !same_r) prepare(&brother, next_r.frame, next_r.left, pr ? S_TWO | S_MASK : S_COPY | S_ONE); wait_blit();

        job(J_SCENERY);
        struct Actor b, r; actor(&b, 1); actor(&r, 2);
        WORD tx = torch_tip[shown_r.frame % BROS][0], ty = r.y + torch_tip[shown_r.frame % BROS][1]; if (shown_r.left) tx = -tx;   // the flame goes on the torch in the brother's hand, in the pose that is on show
        fl_f = torch_tip[shown_r.frame % BROS][1] < -90 ? OUT : flame_now(t); if (fl_f != OUT && shown_r.frame % BROS >= RF_LIMP && shown_r.frame % BROS < RF_LIMP + LIMPS) fl_f += FLAME_FRAMES * (shown_r.left ? 2 : 1);   // in the swing his own sprite has the fire in it. As he walks it leans back
         fl_x = r.x + tx - 7 - v.x; fl_y = ty - 15 - v.y; acc_b.frame = shown_b.frame; acc_b.left = shown_b.left; acc_b.x = b.x - v.x; acc_b.y = b.y - v.y; acc_r.frame = shown_r.frame; acc_r.left = shown_r.left; acc_r.x = r.x - v.x; acc_r.y = r.y - v.y; acc_f.up = fog.up; if (fog.up) { acc_f.x = fog.x - v.x; acc_f.y = GROUND + 1 - fog.h - v.y; acc_f.left = fog.left; acc_f.pic = fog.pic; }
        {
            static WORD old_y; static struct Layer after; after.x = wx; after.y = wy;
            big_box(&after, &big[0], &beast.pose[beast.use], b.x, b.y); big_box(&after, &big[1], &brother.pose[brother.use], r.x, r.y); big_over = overlap(&big[0].now, &big[1].now);
            UWORD busy = 0, still = 1; static WORD rows_at;
            for (UWORD i = 0; i < 2; i++) if (big[i].now.h && patch_follow(&behind[i], &big[i].now)) { busy = 1; find_patch(i); }
            if (stays_on) while (fields == turned_in) {}         // this list is still on the screen. Changing it now would undo the jump that wraps the picture round, and show other memory under the street
            scroll_early(s, wx, wy, busy); wait_blit();
            // Can the blits that saved what was behind the small things simply be turned round? A place in the scenery keeps its address
            // while it is in the layer, unless the line where memory wraps has moved.
            WORD end_y = wy + LINES, end_x = wx + COLS, moved = s->y + s->split - rows_at; if (stale_y < end_y) end_y = stale_y; if (stale_x < end_x) end_x = stale_x;
            if (moved && moved != (WORD)LINES && moved != -(WORD)LINES) still = 0;
            // Nor does a big figure have to be drawn again if it is just as it was, which is about half the time, as each has a new pose and place every other update.
            static struct Big last[2]; static UWORD flat[2]; UWORD keep[2] = { 0, 0 }, flashes[2] = { foe_flash, lad_flash }, in_place = still; const struct Rect *old[2] = { 0, 0 };
            for (const struct Rect *q = s->rect, *e = q + s->rects; q != e; q++) {
                UWORD stays = in_place && !(q->x < wx || (q->x < drawn_x && wx < drawn_x) || q->x + q->w > end_x || q->y < wy || q->y + q->h > end_y);
                if (!q->who) { if (!stays) still = 0; continue; }
                if (q->x == wx - 1 && wx == drawn_x) stays = in_place && q->x + q->w <= end_x && q->y >= wy && q->y + q->h <= end_y;   // cut off at the left, and the view is where it was
                UWORD i = q->who - 1; const struct Big *b = &big[i], *a = &last[i]; const struct Rect *r = &b->now; old[i] = q;
                keep[i] = stays && r->x == q->x && r->y == q->y && r->w == q->w && r->h == q->h && b->p == a->p && b->x == a->x && b->y == a->y && !flashes[i] && !flat[i] && !mended;
            }
            if (keep[0] != keep[1]) { UWORD i = keep[1]; if (big_over || (old[i ^ 1] && overlap(old[i ^ 1], &big[i].now))) keep[i] = 0; }   // the other one is drawn or erased over it
            mended = 0; for (UWORD i = 0; i < 2; i++) { last[i] = big[i]; flat[i] = flashes[i]; } lad_flat = flashes[1];
            job(J_COPPER); patch_list(l, s, &v);
            job(J_ERASE); op_end = op_next = ops; gate_passed = -999; play_from = last_flip; if (t == t0) old_y = v.y;
            static struct Big small[SMALL_ONES]; UWORD n = 2; static struct Rect was[8]; UWORD olds = 0;
            for (UWORD i = 0; i < 2; i++) { const struct Shot *q = &shots[i]; if (!q->life) { small[i].x = -2000; continue; } small[i].p = &arrow[shot_angle(q)]; small[i].y = GROUND + 1 - q->y; small[i].x = small[i].y - 16 >= v.y ? q->x : -2000; }   // the top 8 lines are for scenery only, and the beam is back there too soon
            if (gale.life) { small[n].p = &thrown_pose[STICK_WAYS + (gale.vx < 0 ? 3 - (t >> 1 & 3) : t >> 1 & 3)]; small[n].y = GROUND + 1 - gale.y; small[n++].x = gale.x; }
            else if (stage == VILLAGE) {
                if (dropped.falls) { small[n].p = &thrown_pose[STICK_WAYS + WHIRL_TURNS + (siege.along < 0 ? t >> 1 & 3 : 3 - (t >> 1 & 3))]; small[n].y = GROUND + 1 - dropped.h; small[n++].x = dropped.x; }
            }
            if (!gale.life) for (const struct Stick *q = sticks; q != sticks + STICKS; q++) if (q->life && n < SMALL_ONES - 1) { small[n].p = &thrown_pose[(q->vx < 0 ? 3 : 0) + (q->vy > STICK_SLANT ? 0 : q->vy < -STICK_SLANT ? 2 : 1)]; small[n].y = GROUND + 1 - q->y; small[n].x = small[n].y - 22 >= v.y ? q->x : -2000; n++; }
            if (burst.left && !gale.life && n < SMALL_ONES) { small[n].p = burst_now(); small[n].y = GROUND + 1 - burst.h; small[n].x = small[n].y - 24 >= v.y ? burst.x : -2000; n++; }
            if (stage == VILLAGE && shines && siege.state != S_BEFORE && gate_still()) for (UWORD i = 0; i < 2; i++) if (!shots[i].life) { small[i].p = torchlight(); small[i].x = GATE_AT + SHINE_X; small[i].y = GROUND - level_at(GATE_AT >> 8); break; }   // it takes the place of an arrow. If both are in the air it is out for a moment
            { UWORD k = 0; for (UWORD i = 0; i < n; i++) if (small[i].x > -2000) { if (k != i) small[k] = small[i]; k++; } n = k; }   // only those that are there
            if (rules.left && !(rules.nears && rules.time & 8) && n < SMALL_ONES) { small[n].p = pointer(); small[n].x = rules.left == 2 ? v.x + 272 : v.x + 8; small[n++].y = v.y + POINT_AT; }
            if (!n && !back_n && (big[0].now.h ? keep[0] : !old[0]) && (big[1].now.h ? keep[1] : !old[1])) { before_n = s->rects; copy(before, s->rect, sizeof(struct Rect) * before_n); things.hits = 0; goto listed; }   // nothing at all has changed
            for (UWORD i = 1; i < n; i++) for (UWORD j = i; j && small[j].y < small[j - 1].y; j--) { struct Big q = small[j]; small[j] = small[j - 1]; small[j - 1] = q; }   // highest first: the beam comes back to it soonest
            find_layer(s); later_erase_small(s, old_y, still); back_n = 0;
            static struct Zone zone[12]; before_n = s->rects; copy(before, s->rect, sizeof(struct Rect) * before_n);   // for breeze.h
            UWORD zones = 0; const struct Zone *now[2];   // where the big ones are, and then where they were
            for (UWORD i = 0; i < 2; i++) { const struct Rect *q = &big[i].now; now[i] = 0; if (q->h && !keep[i]) { struct Zone *z = zone + zones++; now[i] = z; z->x = q->x; z->y = q->y; z->x2 = q->x + q->w; z->y2 = q->y + q->h; } }
            UWORD first_old = zones;
            for (const struct Rect *q = s->rect, *e = q + s->rects; q != e; q++) {
                if (q->who && !keep[q->who - 1]) { struct Zone *z = zone + zones++; z->x = q->x; z->y = q->y; z->x2 = q->x + q->w; z->y2 = q->y + q->h; was[olds++] = *q; }
            }
            UWORD first = !big_over && big[1].now.y < big[0].now.y; s->rects = 0;
            things.hits = 0;
            for (UWORD pass = 0, todo = (1 << n) - 1; ; pass++) {             // small things that touch a big one, now or as it was, go after it: straight after the first if they are clear of the second, as the beam may be close behind
                if (todo) {
                    struct Big *b = small; UBYTE **save = small_save; things.zone = zone; things.zones = pass ? 0 : zones; things.view_y = v.y; things.n = n; things.todo = todo;
                    for (UWORD i = 0; things.todo;) {
                        things.op = op_end; things.back = backs + back_n; things.rect = s->rect + s->rects; things.count = 0;
                        i = fast_things(&b, &save, i); op_end = things.op; back_n += things.count; s->rects += things.count; if (i == n) break;
                        big_box(s, b, b->p, b->x, b->y); const struct Rect *q = &b->now; UWORD hit = 0;
                        if (!pass && q->h) for (const struct Zone *z = zone; z != zone + zones; z++) if (q->x < z->x2 && z->x < q->x + q->w && q->y < z->y2 && z->y < q->y + q->h) { hit = 1; break; }
                        if (hit) things.hits |= 1 << i; else later_small(s, b, *save, v.y);
                        i++; b++; save++;
                    }
                }
                if (pass == 2) break;
                if (pass) things.hits &= ~todo;
                else for (UWORD m = 0; m < olds; m++) {
                    UWORD k = was[m].who - 1; gate(was[m].y + was[m].h, 0, old_y); struct Op *o = fast_old(op_end, &in_patch[k], &zone[first_old + m], big_over && k ? 0 : now[k], gate_now);
                    if (o != op_end && big[k].now.h) op_end = o; else later_erase_big(s, &was[m], 1, old_y);
                }
                { UWORD k = pass ^ first, on = big_over && pass; struct Op *o = op_end; if (keep[k]) s->rect[s->rects++] = big[k].now; else later_figure(s, &big[k], on ? 0 : &behind[k], on ? &in_layer : &in_patch[k], v.y); if (k ? lad_flash : foe_flash) flat_figure(o, !k && foe_warns); }
                todo = things.hits; if (pass || !todo) continue;
                if (big_over) { todo = 0; continue; }
                const struct Rect *q = &big[first ^ 1].now; const struct Big *b = small;
                for (UWORD i = 1; i < 1 << n; i += i, b++) if (todo & i) {   // only one that is higher than the second is in a hurry
                    WORD y = b->y + b->p->y, x; if (!q->h) continue; if (y < q->y) { if (y + (WORD)b->p->h <= q->y) continue; x = b->x + b->p->x; if (x >= (q->x + q->w) * 16 || x + b->p->w * 16 <= q->x * 16) continue; }
                    todo &= ~i;
                }
            }
            listed: spilled = 0; for (const struct Rect *q = s->rect, *e = q + s->rects; q != e; q++) if (q->x < s->x) spilled = 1;
            if (spilled) { pending = 1; pending_x = s->x + COLS - 1; }
            impact_step(); rows_at = s->y + s->split; old_y = v.y; drawn_x = s->x; stale_x = pending ? pending_x : 32767; stale_y = pending_row ? pending_y : 32767;
            shown_from = last_flip; spare_lines = 999; UWORD left = cfg.ai, turned = 0, stir = AT_ONCE; job(J_AI);
            for (;;) {                                           // the rest of the update's work, with the drawing cutting in as the beam passes each thing. A game would use a copper interrupt
                UWORD f = fields - last_flip;
                if (!turned && (f > 1 || (f && beam() >= HERO_LINE))) { turned = 1; hero_step(l, &v, t, last_flip); hw.cop1lc = (ULONG)l->mem; turned_in = fields; stays_on = (UWORD)(turned_in - last_flip) > 1; if (stays_on && beam() < 16) { hw.copjmp1 = 0; stays_on = 0; } }
                // Just too late for the start of the picture: start this list now. If it is later than that, the last one stays on, and the next update waits for the end of the picture before it changes it
                UWORD done = play(); if (!left && done && turned) break;
                if (!left) {                                       // nothing left but waiting for the beam: time for the leaves and grass
                    if (stir) {
                        WORD lines = 999; f = fields - last_flip; if (!turned) lines = HERO_LINE - (WORD)beam() + (f ? 0 : 263);
                        if (!done) { WORD g = op_next->gate + TOP + 1 - (WORD)beam(); if (!f) g += 263; if (f < 2 && g < lines) lines = g; }
                        if (f < 2 && lines > STIR_LINES) { if (job_now != J_WAIT) job(J_WAIT); breeze(s, &v, t); stir--; continue; }   // it counts as waiting, as it gives way to everything else
                    }
                    if (job_now != J_WAIT) job(J_WAIT); continue;
                }
                WORD part = left, lines = 0; f = fields - last_flip;
                if (!f) lines = 263 + HERO_LINE - beam(); else if (!turned) lines = HERO_LINE - (WORD)beam(); else if (!done && f == 1) lines = op_next->gate + TOP + 1 - (WORD)beam(); else lines = 999;
                if (!done && f < 2) { WORD g = op_next->gate + TOP + 1 - (WORD)beam(); if (!f) g += 263; if (g < lines) lines = g; }
                if (lines < 100) { lines = lines < 1 ? 1 : lines; lines = lines * 8 + lines; if (lines < part) part = lines; }   // about 9 rounds to a line
                if (job_now != J_AI) job(J_AI); ai_work(part); left -= part;
            }
            if (mending && (UWORD)(fields - last_flip) < 3) { job(J_SCENERY); mend_scenery(s); }   // one column, now that everything is drawn. It can run a little into the next update
            wait_blit(); job(J_WAIT); check_marks();
        }
        job(J_WAIT);
        {                                                        // did the drawing finish before the beam came back to the figures?
            if ((UWORD)(t - t0) > 2) { if (spare_lines < stats.burst_slack || t == t0 + 3) stats.burst_slack = spare_lines; if (spare_lines < 0) stats.burst_late++; }
        }
        UWORD work = 0, f = fields; for (const UWORD *q = acc; q != acc + J_WAIT;) work += *q++;
        UWORD late = (UWORD)(f - last_flip) > 2, goal = last_flip + 2; if (late) goal = f;
        while ((WORD)(fields - goal) < 0) {}
        job(J_WAIT);
        if ((UWORD)(t - t0) > 2) {                                             // the first updates include start-up work
            stats.updates++; stats.late += late;
#ifdef BOT
            if (late) { extern volatile WORD late_log[16][20]; static UWORD ln; volatile WORD *q = late_log[ln++ & 15]; q[0] = t; q[1] = work >> 8; q[2] = shown_b.frame; q[3] = (gale.life != 0) + (sticks[0].life != 0) * 2 + (sticks[1].life != 0) * 4 + (shots[0].life != 0) * 8 + (shots[1].life != 0) * 16 + (burst.left != 0) * 32; q[4] = big_over; q[5] = mind.state; q[6] = her.mode; q[7] = foe_flash; for (UWORD i = 0; i < JOBS; i++) q[8 + i] = acc[i] / 239; }
#endif
 stats.work_sum += work; if (work > stats.work_max) { stats.work_max = work; stats.worst_at = t; }
            if ((UWORD)(fields - last_flip) > stats.longest) stats.longest = fields - last_flip;
            UWORD bk = work / 1493; stats.bucket[bk > 15 ? 15 : bk]++;
            { UWORD *q = acc, *most = (UWORD *)stats.max, *now = (UWORD *)stats.last; ULONG *sum = (ULONG *)stats.sum; do { UWORD a = *q++; *now++ = a; *sum++ += a; if (a > *most) *most = a; most++; } while (q != acc + JOBS); }
        }
        busy = work > BUSY;
        for (UWORD *q = acc; q != acc + JOBS;) *q++ = 0;
        last_flip = fields; k ^= 1;
    }
}

__attribute__((used)) void game(void) {
    UWORD someone = !cfg.demo && !cfg.run && !cfg.hold && !cfg.bot; take_over(); load_hints(someone, 0); load_stage(1, someone); take_over();
    for (;;) {
        if (tower_in) { UWORD n = timer() >> 1; load_hints(0, n); load_stage(0, 0); take_over(); }   // the tower is where the start of the village was
        UWORD how = run(); if (how == 1 && !other_stage) continue;
        hw.intena = 0x7fff; music_silence();
        if (how == 2) { ending(); cfg.over = 3; wait_fire(); cfg.over = 0; if (rules.state == R_LOST) continue; other_stage = 1; torches = rules.falls && stage == FOREST ? STRIKES - 1 : STRIKES; }   // lost: again, with as much of a torch as before
        if (other_stage) { UWORD n = timer() >> 1; other_stage = 0; stage ^= 1; load_hints(0, n); load_stage(0, someone); take_over(); continue; }   // there are only two so far
        cfg.over = 1; results();
        for (;;) { UWORD k = key(), l = beam(); while (beam() == l) {} if (k != 0xff && handle_key(k) && k == 0x59) break; if (!cfg.over) break; }
    }
}
extern void enter(void);
int main(void) { enter(); return 0; }                          // to game(), with a stack of our own. The system's may be in memory we are about to use
