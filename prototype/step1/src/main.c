// Umbrage prototype, step 1: three figures over a scrolling, layered background on an NTSC Amiga 500 (1 MB).
// It takes over the whole machine and never returns to AmigaDOS. See ../README.md for the controls.
#include "support/gcc8_c_support.h"
#include <proto/exec.h>
#include <exec/execbase.h>
#include <hardware/custom.h>
#include <hardware/dmabits.h>
#include <hardware/intbits.h>

struct Frame { UWORD ofs; UBYTE words, h; BYTE dx, dy; };
#include "assets.h"

struct ExecBase *SysBase;
#define hw (*(volatile struct Custom *)0xdff000)
#define CIAA(r) (*(volatile UBYTE *)(0xbfe001 + (r) * 0x100))
#define CIAB(r) (*(volatile UBYTE *)(0xbfd000 + (r) * 0x100))
#define INLINE static inline __attribute__((always_inline))

// ---- settings: changed by the function keys, or by the test scripts before they start a run ----
enum { FLIP_STORED, FLIP_CPU, FLIP_BLIT, FLIP_COPY, FLIP_SPLIT, FLIP_HALF };       // both directions stored; mirrored while playing; stored, but the beast's left side waits in the expansion
// SPLIT: the heroine is stored both ways and only the other two are mirrored. HALF: the same, but their art is stored half mirrored, so each way needs half the work.
enum { SCREEN_SAFE, SCREEN_MASTER, SCREEN_ONE, SCREEN_LIST, SCREEN_TWO }; // two screens + master, one + master, one alone, one alone drawn from a list, two alone
#define TWO_SCREENS (cfg.screen == SCREEN_SAFE || cfg.screen == SCREEN_TWO)
enum { FOREST, TOWER };
#ifndef FEED
#define FEED 0                                                 // 2: the copper feeds sprite 6, which draws the flame. 4: sprite 7 as well
#endif
volatile struct { UWORD magic, script, bars, flip, screen, scene, ai, reserve, run, tick, over, hold, pace, s6, from; } cfg =
    { 0x5542, 1, 0, FLIP_HALF, SCREEN_LIST, FOREST, 40000 / 40, 1, 0, 0, 0, 0, 2, 0 };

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
    UBYTE h, l; do { h = CIAB(5); l = CIAB(4); } while (h != CIAB(5));
    return ~(h << 8 | l);
}
static void job(UWORD j) {
    UWORD t = timer(); acc[job_now] += t - job_last; job_last = t; job_now = j;
    if (cfg.bars) hw.color[0] = job_col[j];
}
INLINE UWORD beam(void) { return (*(volatile ULONG *)0xdff004 >> 8) & 0x1ff; }

// ---- chip memory: we own all of it, from just above the processor's vectors ----------------------
static ULONG chip_next;
static void *chip(ULONG n) {
    ULONG p = chip_next; chip_next += (n + 7) & ~7;
    if (chip_next > 0x80000) { stats.fault |= 1; return (void *)0x400; }
    return (void *)p;
}
static void copy(void *d, const void *s, ULONG bytes) {
    register const void *a0 ASM("a0") = s; register void *a1 ASM("a1") = d; register ULONG d0 ASM("d0") = (bytes + 3) >> 2;
    __asm volatile("jsr copy_fast" : "+a"(a0), "+a"(a1), "+d"(d0) : : "d1", "cc", "memory");
}

// ---- blitter -------------------------------------------------------------------------------------
INLINE void wait_blit(void) { (void)hw.dmaconr; while (hw.dmaconr & DMAF_BLTDONE) {} }
INLINE void blit_copy(void *d, const void *s, UWORD words, UWORD rows, WORD dmod, WORD smod) {
    wait_blit(); hw.bltcon0 = 0x09f0; hw.bltcon1 = 0; hw.bltafwm = hw.bltalwm = 0xffff;
    hw.bltapt = (APTR)s; hw.bltdpt = d; hw.bltamod = smod; hw.bltdmod = dmod; hw.bltsize = rows << 6 | words;
}

// ---- the front layer -------------------------------------------------------------------------------
// Each copy is a loop of memory. The view slides along it, so scrolling moves no pictures. A line of the picture
// is three rows of 44 bytes. The line that runs off the end carries on into a spare line (GUARD) after it.
enum { ROW = 44, LINE = ROW * 3, MAX_LINES = 272, GUARD = LINE, PAD = 8, COLS = 22, TOP = 22 };
struct Rect { WORD x, y; UBYTE w, h; UBYTE *save; UWORD who; };
struct Layer { UBYTE *mem; WORD x, y; UWORD start, split; UWORD rects; struct Rect rect[8]; };   // x in words, y in lines
static struct Layer screen[2], master;
static UWORD line_ofs[MAX_LINES + 1], LINES; static LONG TOTAL;      // 256 lines, or 272 so that a new row of tiles has room of its own
static const UBYTE *tiles; static const UWORD *map; static UWORD map_cols, map_rows;

static UWORD set_split(struct Layer *l) {                     // the first line that starts again at the bottom of memory; returns what is left over
    ULONG q = TOTAL + LINE - 1 - l->start; UWORD d = LINE; __asm__("divu.w %1,%0" : "+d"(q) : "d"(d) : "cc"); l->split = q; return q >> 16;
}
INLINE UBYTE *spot(const struct Layer *l, WORD x, WORD rel) {
    LONG o = (LONG)l->start + line_ofs[rel] + ((x - l->x) << 1); if (rel >= l->split) o -= TOTAL; return l->mem + o;
}
static void copy_area(struct Layer *to, const struct Layer *from, WORD x, WORD y, UWORD w, UWORD h) {   // from "from" to the same place in "to"
    WORD rel = y - to->y; LONG shift = from->mem - to->mem; WORD mod = ROW - w * 2;
    while (h) {
        UWORD n = rel < to->split && rel + h > to->split ? to->split - rel : h; UBYTE *p = spot(to, x, rel);
        blit_copy(p, p + shift, w, n * 3, mod, mod); rel += n; h -= n;
    }
}
INLINE void tile_setup(void) { wait_blit(); hw.bltcon0 = 0x09f0; hw.bltcon1 = 0; hw.bltafwm = hw.bltalwm = 0xffff; hw.bltamod = 0; hw.bltdmod = ROW - 2; }
INLINE void tile_part(UBYTE *d, const UBYTE *s, UWORD lines) { wait_blit(); hw.bltapt = (APTR)s; hw.bltdpt = d; hw.bltsize = (lines * 3) << 6 | 1; }
static void tile_column(struct Layer *l, WORD x) {
    UWORD c = (UWORD)x % map_cols, r = (UWORD)(l->y >> 4) % map_rows; const UWORD *m = map + c * map_rows + r, *end = map + (c + 1) * map_rows;
    UBYTE *d = l->mem + l->start + ((x - l->x) << 1); WORD left = l->split; tile_setup();
    for (WORD i = LINES >> 4; i; i--, d += LINE * 16, left -= 16) {
        const UBYTE *s = tiles + *m++; if (m == end) m -= map_rows;
        if (left == 0) d -= TOTAL;
        if (left > 0 && left < 16) { tile_part(d, s, left); d -= TOTAL; tile_part(d + line_ofs[left], s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
}
static void tile_row(struct Layer *l, WORD y) {                // a row can run off the end of memory and carry on at the start, like a column
    UWORD r = (UWORD)(y >> 4) % map_rows, c = (UWORD)l->x % map_cols; WORD rel = y - l->y, left = l->split - rel; UBYTE *d = spot(l, l->x, rel); tile_setup();
    const UWORD *m = map + muluw(c, map_rows) + r; UWORD whole = left <= 0 || left >= 16, more = whole ? 0 : line_ofs[left];
    for (UWORD i = COLS; i; i--, d += 2) {
        const UBYTE *s = tiles + *m; m += map_rows; if (++c == map_cols) { c = 0; m = map + r; }
        if (whole) tile_part(d, s, 16); else { tile_part(d, s, left); tile_part(d + more - TOTAL, s + left * 6, 16 - left); }
    }
}
enum { WRAP_AT = 100 * LINE };                                // start part-way round, so the join runs through the figures: the worst case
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
static UWORD pending, pending_row; static WORD pending_x, pending_y;                  // single screen: a column that waits until the old picture is gone
static void scroll_to(struct Layer *l, WORD x, WORD y, const struct Layer *from, UWORD single) {
    if (single && pending) { pending = 0; tile_column(l, pending_x); }
    while (l->x != x) {
        WORD d = x > l->x ? 1 : -1; slide_x(l, d); WORD c = d > 0 ? l->x + COLS - 1 : l->x;
        if (single && d > 0) { pending = 1; pending_x = c; }
        else if (single && from) {}                             // already done, before the burst
        else if (from) copy_area(l, from, c, l->y, 1, LINES); else tile_column(l, c);
    }
    while (l->y != y) {
        WORD d = y > l->y ? 1 : -1; slide_y(l, d); WORD r = d > 0 ? l->y + LINES - 16 : l->y;
        if (from) copy_area(l, from, l->x, r, COLS, 16); else tile_row(l, r);
    }
}

// ---- figures ---------------------------------------------------------------------------------------
struct Pose { const UBYTE *planes; UBYTE *mask; WORD x, y; UWORD w, h, who; UBYTE *mask3; };   // x, y: top left, from the feet
struct Figure {
    const struct Frame *frames; UWORD bytes; const UBYTE *right, *left; UWORD in_chip;      // artwork facing each way
    UBYTE *buf[2], *mask[2]; UWORD use; struct Pose pose[2]; UBYTE *save;
};
static struct Figure beast, brother; static struct Pose arrow, stone, flame[FLAME_FRAMES]; static UBYTE *small_save[4]; static struct { UBYTE *beast, *brother, *small[4]; } kept[2];
static UBYTE mirror[256];

static void flip_rows_cpu(UBYTE *d, const UBYTE *s, UWORD rows, UWORD words) {
    register const void *a0 ASM("a0") = s; register void *a1 ASM("a1") = d; register const void *a2 ASM("a2") = mirror;
    register ULONG d0 ASM("d0") = rows; register ULONG d1 ASM("d1") = words;
    __asm volatile("jsr flip_rows" : "+a"(a0), "+a"(a1), "+d"(d0), "+d"(d1) : "a"(a2) : "cc", "memory");
}
// Mirroring with the blitter. Each pass swaps neighbouring groups of bits: 8 at a time, then 4, 2 and 1. One pass does
// both directions at once: channel B runs a word ahead, so shifting it right by 16-n is the same as shifting left by n.
static const UWORD swap_mask[9] = { 0, 0x5555, 0x3333, 0, 0x0f0f, 0, 0, 0, 0x00ff };
INLINE void swap_setup(UWORD n) { wait_blit(); hw.bltcon0 = n << 12 | 0x0de4; hw.bltcon1 = (16 - n) << 12; hw.bltcdat = swap_mask[n]; hw.bltafwm = hw.bltalwm = 0xffff; }
static void swap_bits_to(UBYTE *d, const UBYTE *p, UWORD words, UWORD n) {   // needs a spare word before, and up to 63 after
    swap_setup(n); hw.bltamod = hw.bltbmod = hw.bltdmod = 0; hw.bltapt = (APTR)(p - 2); hw.bltbpt = (APTR)p; hw.bltdpt = d - 2;
    UWORD w = 32, r = (words + 32) >> 5; hw.bltsize = r << 6 | w;
}
static void swap_bits(UBYTE *p, UWORD words, UWORD n) { swap_bits_to(p, p, words, n); }
static void swap_columns(UBYTE *d, const UBYTE *s, UWORD w, UWORD rows, UWORD n) {   // one pass that reverses the word order as well
    WORD m = w * 2 - 2; swap_setup(n); hw.bltamod = hw.bltbmod = hw.bltdmod = m;
    for (UWORD i = 0; i < w; i++) {
        const UBYTE *a = s + i * 2; UBYTE *b = d + m - i * 2;
        wait_blit(); hw.bltapt = (APTR)(a - w * 2); hw.bltbpt = (APTR)a; hw.bltdpt = b - w * 2; hw.bltsize = (rows + 1) << 6 | 1;
    }
}
static void make_mask(UBYTE *m, const UBYTE *p, UWORD w, UWORD h) {
    wait_blit(); hw.bltcon0 = 0x0ffe; hw.bltcon1 = 0; hw.bltafwm = hw.bltalwm = 0xffff;
    hw.bltapt = (APTR)p; hw.bltbpt = (APTR)(p + w * 2); hw.bltcpt = (APTR)(p + w * 4); hw.bltdpt = m;
    hw.bltamod = hw.bltbmod = hw.bltcmod = w * 4; hw.bltdmod = 0; hw.bltsize = h << 6 | w;
}
// A new pose is prepared over two updates or more (cfg.pace) and shown on the next. Each update does some of these stages.
enum { S_COPY = 1, S_ONE = 2, S_TWO = 4, S_MASK = 8 };
static const UBYTE stages[2][5][4] = {                       // [who][pace][update]; the big blits of the two figures avoid each other
    { { 0 }, { 0 }, { 3, 12 }, { 3, 4, 8 }, { 3, 4, 8, 0 } }, { { 0 }, { 0 }, { 3, 12 }, { 1, 2, 12 }, { 1, 2, 4, 8 } } };
static void prepare(struct Figure *f, UWORD frame, UWORD left, UWORD st) {
    if (!st) return;
    UWORD half = !(st & S_ONE);                                  // the versions with two parts do the first at S_ONE and the second at S_MASK
    const struct Frame *a = f->frames + frame; UWORD n = f->use ^ 1, w = a->words, h = a->h, bytes = w * h * 6;
    struct Pose *p = f->pose + n; UBYTE *b = f->buf[n];
    const UBYTE *src = f->right + a->ofs; UWORD mode = cfg.flip;
    if (left && mode == FLIP_STORED) { src = f->left + a->ofs; left = 0; }
    if (mode == FLIP_HALF) {                                   // the art has had passes 8 and 4 already: undo them to face right, finish with 2 and 1 to face left
        if (!f->in_chip) { if (st & S_COPY) copy(b + bytes + 128, src, bytes); src = b + bytes + 128; }
        if (st & S_ONE) { if (left) swap_columns(b, src, w, h * 3, 2); else swap_bits_to(b, src, bytes >> 1, 8); }
        if (st & S_TWO) swap_bits(b, bytes >> 1, left ? 1 : 4);
        if (st & S_MASK) make_mask(f->mask[n], b, w, h);
        goto done;
    } else if (left && mode == FLIP_COPY) {
        UWORD k = bytes >> 3 << 2; src = f->left + a->ofs; if (!half) copy(b, src, k); else copy(b + k, src + k, bytes - k);
    } else if (!left) {
        if (f->in_chip) b = (UBYTE *)src; else if (!half) copy(b, src, bytes);
    } else if (mode == FLIP_CPU) {
        UWORD r = h * 3 / 2, k = r * w * 2; if (!half) flip_rows_cpu(b, src, r, w); else flip_rows_cpu(b + k, src + k, h * 3 - r, w);
    } else {
        if (!half) { if (!f->in_chip) { copy(b + bytes + 128, src, bytes); src = b + bytes + 128; } swap_columns(b, src, w, h * 3, 8); swap_bits(b, bytes >> 1, 4); }
        else { swap_bits(b, bytes >> 1, 2); swap_bits(b, bytes >> 1, 1); }
    }
    if (!(st & (S_ONE | S_MASK))) { if (!f->in_chip || left) return; b = (UBYTE *)src; }
    if (st & S_MASK) make_mask(f->mask[n], b, w, h);
done:
    p->planes = b; p->mask = f->mask[n]; p->w = w; p->h = h; p->y = a->dy; p->who = f == &brother ? 2 : 1;
}
static void set_side(struct Figure *f, UWORD frame, UWORD left) { const struct Frame *a = f->frames + frame; f->pose[f->use ^ 1].x = left ? 1 - a->dx - a->words * 16 : a->dx; }

static ULONG draw_started; INLINE ULONG beam_now(void) { UWORD f = fields, b = beam(); if (f != fields) { f = fields; b = beam(); } return (ULONG)f << 16 | b; }
static void draw_figure(struct Layer *l, const struct Pose *p, WORD px, WORD py, UBYTE *save) {
    WORD x = px + p->x, rel = py + p->y - l->y, h = p->h; const UBYTE *planes = p->planes, *mask = p->mask;
    UWORD sh = x & 15, w = p->w, bw = sh ? w + 1 : w, line = w * 6; WORD xw = x >> 4, cut = l->x - 1 - xw, room;
    if (rel < 0) { h += rel; planes -= rel * line; mask -= rel * w * 2; rel = 0; }
    if (rel + h > LINES) h = LINES - rel;
    if (cut > 0) { xw += cut; planes += cut * 2; mask += cut * 2; bw -= cut; w -= cut; }
    room = l->x + COLS - xw; if ((WORD)bw > room) bw = room;
    if ((WORD)bw <= 0 || h <= 0) return;
    struct Rect *r = l->rect + l->rects++; r->x = xw; r->y = rel + l->y; r->w = bw; r->h = h; r->save = save; r->who = p->who;
    UWORD con = sh << 12, last = bw > w ? 0 : 0xffff; WORD amod = p->w * 2 - bw * 2, bmod = line - bw * 2, dmod = LINE - bw * 2;
    if (save) {
        WORD q = rel; UWORD k = h;
        while (k) { UWORD n = q < l->split && q + k > l->split ? l->split - q : k; blit_copy(save, spot(l, xw, q), bw, n * 3, 0, ROW - bw * 2); save += n * bw * 6; q += n; k -= n; }
    }
    while (h) {
        UWORD n = rel < l->split && rel + h > l->split ? l->split - rel : h; UBYTE *d = spot(l, xw, rel);
        wait_blit(); hw.bltcon0 = con | 0x0fca; hw.bltcon1 = con; hw.bltafwm = 0xffff; hw.bltalwm = last;
        hw.bltamod = amod; hw.bltbmod = bmod; hw.bltcmod = hw.bltdmod = dmod;
        const UBYTE *b = planes;
        if (p->mask3) {
            hw.bltamod = hw.bltbmod = p->w * 2 - bw * 2; hw.bltcmod = hw.bltdmod = ROW - bw * 2; hw.bltapt = (APTR)(p->mask3 + (planes - p->planes)); hw.bltbpt = (APTR)b; hw.bltcpt = hw.bltdpt = d;
            hw.bltsize = (n * 3) << 6 | bw; rel += n; h -= n; planes += n * line; continue;
        }
        for (UWORD i = 0; i < 3; i++, d += ROW, b += p->w * 2) {
            wait_blit(); hw.bltapt = (APTR)mask; hw.bltbpt = (APTR)b; hw.bltcpt = hw.bltdpt = d; if (i == 2) draw_started = beam_now(); hw.bltsize = n << 6 | bw;
        }
        rel += n; h -= n; planes += n * line; mask += n * p->w * 2;
    }
}
// One screen: how many lines ahead of the beam did something finish? Less than none means it was seen half done.
static UWORD shown_from; static WORD spare_lines;
static void check_beam(WORD top) {
    if (cfg.screen != SCREEN_LIST) { wait_blit(); draw_started = beam_now(); }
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
static UWORD to_list;                                          // scenery goes on the list, not straight to the blitter
INLINE void column_part(UBYTE *d, const UBYTE *s, UWORD lines, UWORD con, WORD dmod) {
    if (to_list) { later_copy(d, s, 1, lines * 3, dmod, 0); op_end[-1].con = (ULONG)con << 16; return; }
    wait_blit(); hw.bltcon0 = con; hw.bltapt = (APTR)s; hw.bltdpt = d; hw.bltsize = (lines * 3) << 6 | 1; }
// Draws h lines of one column of scenery. The memory is a loop: "left" lines before it goes back by "total". Tiles that follow each other in memory go in one blit.
static void column(UBYTE *d, WORD left, UWORD line, UWORD total, WORD x, WORD y, UWORD h) {
    UWORD c = (UWORD)x % map_cols, r = (UWORD)(y >> 4) % map_rows, skip = y & 15; const UWORD *m = map + muluw(c, map_rows), *end = m + map_rows; m += r;
    wait_blit(); hw.bltcon1 = 0; hw.bltafwm = hw.bltalwm = 0xffff; hw.bltamod = 0; hw.bltdmod = line / 3 - 2; if (left <= 0) left = 0x7fff;
    while (h) {
        UWORD n = 16 - skip, o = *m++, con = 0x09f0, k; if (m == end) m -= map_rows; const UBYTE *s = tiles + o + skip * 6; skip = 0;
        if (o == blank) { con = 0x0100; while (n < h && *m == blank) { n += 16; if (++m == end) m -= map_rows; } }
        else for (UWORD next = o + 96; n < h && *m == next && next != blank; next += 96) { n += 16; if (++m == end) m -= map_rows; }
        if (n > h) n = h; h -= n; k = n;
        if (left < (WORD)n) { column_part(d, s, left, con, line / 3 - 2); s += left * 6; k = n - left; d += muluw(left, line); d -= total; left = 0x7fff; }
        column_part(d, s, k, con, line / 3 - 2); if (h) { d += muluw(k, line); left -= k; if (!left) { d -= total; left = 0x7fff; } }
    }
}
static void scroll_early(struct Layer *l, WORD x, WORD y, UWORD busy) {   // everything written here is out of sight, now and in the picture still being shown
    if (x < l->x) pending = 0; if (y < l->y) pending_row = 0;     // going back the way it came: the undrawn edge drops out again
    if (pending && (!busy || x > l->x)) { pending = 0; tile_column(l, pending_x); }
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
INLINE void patch_ready(const struct Patch *p) { wait_blit(); hw.bltcon0 = 0x09f0; hw.bltcon1 = 0; hw.bltafwm = hw.bltalwm = 0xffff; hw.bltamod = 0; hw.bltdmod = p->row - 2; }
static void patch_column(struct Patch *p, WORD x) {
    UWORD big = p->line * 16; const UWORD *m = map + muluw((UWORD)x % map_cols, map_rows), *end = m + map_rows; m += (UWORD)(p->y >> 4) % map_rows;
    UBYTE *d = p->mem + p->start + (x - p->x) * 2; WORD left = p->split; patch_ready(p);
    for (WORD i = p->h; i > 0; i -= 16, d += big, left -= 16) {
        const UBYTE *s = tiles + *m++; if (m == end) m -= map_rows;
        if (left == 0) d -= p->total;
        if (left > 0 && left < 16) { tile_part(d, s, left); d -= p->total; tile_part(d + muluw(left, p->line), s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
}
static void patch_row(struct Patch *p, WORD y) {
    UWORD c = (UWORD)p->x % map_cols, r = (UWORD)(y >> 4) % map_rows, rel = y - p->y; WORD left = p->split - rel; const UWORD *m = map + muluw(c, map_rows) + r;
    UBYTE *d = patch_spot(p, p->x, rel); patch_ready(p);
    for (UWORD i = p->w; i; i--, d += 2) {
        const UBYTE *s = tiles + *m; m += map_rows; if (++c == map_cols) { c = 0; m = map + r; }
        if (left > 0 && left < 16) { tile_part(d, s, left); tile_part(d + muluw(left, p->line) - p->total, s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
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
static struct Back { const UBYTE *from; UBYTE *to; UWORD mod, size; WORD bottom; } backs[8]; static UWORD back_n;
static struct Op *fast_undo(struct Op *o, const struct Back *end, UWORD n, WORD view_y);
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
static UWORD fast_things(struct Big **b, UBYTE ***save, UWORD i) {
    register const struct Where *a0 ASM("a0") = &in_layer; register void *a1 ASM("a1") = &things; register struct Big *a3 ASM("a3") = *b; register UBYTE **a4 ASM("a4") = *save; register UWORD d7 ASM("d7") = i;
    __asm volatile("jsr fast_things" : "+a"(a3), "+a"(a4), "+d"(d7) : "a"(a0), "a"(a1) : "d0", "d1", "d2", "d3", "d4", "d5", "d6", "a2", "cc", "memory"); *b = a3; *save = a4; return d7;
}
static struct Op *fast_undo(struct Op *o, const struct Back *end, UWORD n, WORD view_y) {   // turns the saving blits round, last first
    register struct Op *a2 ASM("a2") = o; register const struct Back *a3 ASM("a3") = end; register WORD d0 ASM("d0") = view_y; register UWORD d1 ASM("d1") = n;
    __asm volatile("jsr fast_undo" : "+a"(a2), "+a"(a3), "+d"(d1) : "d"(d0) : "d2", "cc", "memory"); return a2;
}
static struct Op *fast_old(struct Op *o, const struct Where *p, const struct Zone *was, const struct Zone *now, WORD gate) {   // gives back o itself if the old box isn't all there
    register const struct Where *a0 ASM("a0") = &in_layer, *a1 ASM("a1") = p; register struct Op *a2 ASM("a2") = o; register const struct Zone *a3 ASM("a3") = was, *a4 ASM("a4") = now; register ULONG d7 ASM("d7") = (ULONG)(UWORD)gate << 16;
    __asm volatile("jsr fast_old" : "+a"(a2), "+a"(a3), "+a"(a4) : "a"(a0), "a"(a1), "d"(d7) : "d0", "d1", "d2", "d3", "d4", "d5", "d6", "cc", "memory"); return a2;
}
static struct Op *fast_figure(struct Op *o, const struct Where *p, const struct Big *b, WORD view_y) {
    register const struct Where *a0 ASM("a0") = &in_layer, *a1 ASM("a1") = p; register struct Op *a2 ASM("a2") = o; register const struct Big *a3 ASM("a3") = b; register WORD d0 ASM("d0") = view_y;
    __asm volatile("jsr fast_figure" : "+a"(a2), "+a"(a3), "+d"(d0) : "a"(a0), "a"(a1) : "d1", "d2", "d3", "d4", "d5", "d6", "d7", "a4", "cc", "memory"); return a2;
}
#define ROOM (op_end < ops + 56)
static void later_erase_big(struct Layer *l, const struct Rect *r, UWORD rects, WORD view_y) {
    to_list = 1;
    for (; rects; rects--, r++) {
        gate(r->y + r->h, 0, view_y);
        if (r->x < drawn_x) scenery(l, drawn_x + COLS - 1, r->y - 1, 1, r->h + 1);   // a figure cut off at the left edge spills into the hidden column on the right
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
static void erase_all(struct Layer *l) {
    for (WORD i = l->rects - 1; i >= 0; i--) {
        struct Rect *r = l->rect + i;
        if (!r->save) { copy_area(l, &master, r->x, r->y, r->w, r->h); continue; }
        WORD q = r->y - l->y; UWORD k = r->h; const UBYTE *s = r->save;
        while (k) { UWORD n = q < l->split && q + k > l->split ? l->split - q : k; blit_copy(spot(l, r->x, q), s, r->w, n * 3, ROW - r->w * 2, 0); s += n * r->w * 6; q += n; k -= n; }
    }
    l->rects = 0;
}

// ---- the heroine: sprites ---------------------------------------------------------------------------
enum { SPR_BYTES = 6 * (HERO_MAXH * 4 + 8) + 72 };
static UBYTE *nothing, *hero_left, *hero_buf[2]; static UWORD hero_use, hero_h; static ULONG hero_key = ~0UL;
static void hero_pose(UWORD frame, UWORD left) {
    const struct Frame *f = hero_frames + frame; ULONG key = frame << 1 | left; if (key == hero_key) return; hero_key = key;
    UWORD n = hero_use ^ 1, h = f->h, size = h * 4; UBYTE *d = hero_buf[n]; const UBYTE *s = hero_bin + f->ofs; UWORD mode = cfg.flip;
    wait_blit();                          // the last mirroring may still be running
    if (left && mode != FLIP_CPU && mode != FLIP_BLIT) { s = hero_left + f->ofs; left = 0; }
    for (UWORD i = 0; i < 6; i++, s += size, d += size + 8) {
        UBYTE *t = d; if (left) t = hero_buf[n] + (4 - (i & ~1) + (i & 1)) * (size + 8);
        *(ULONG *)t = 0; *(ULONG *)(t + 4 + size) = 0;
        if (left && mode == FLIP_CPU) {
            register const void *a0 ASM("a0") = s; register void *a1 ASM("a1") = t + 4; register const void *a2 ASM("a2") = mirror; register ULONG d0 ASM("d0") = h >> 2;
            __asm volatile("jsr flip_hero" : "+a"(a0), "+a"(a1), "+d"(d0) : "a"(a2) : "d1", "cc", "memory");
        } else copy(t + 4, s, size);
    }
    if (left && mode == FLIP_BLIT) { UBYTE *b = hero_buf[n]; UWORD w = (size + 8) * 3; swap_bits(b, w, 8); swap_bits(b, w, 4); swap_bits(b, w, 2); swap_bits(b, w, 1); }
    hero_use = n; hero_h = h;
}

// ---- the copper list: sprites, picture addresses, then the same five instructions for each line -----
struct CopList { UWORD *mem, *planes, *scroll, *sprptr, *sprpos, *lines, *side; WORD back_y; UWORD *patched; UWORD patched_was; WORD fl_y, fl_h; };
static struct CopList list[2]; static UBYTE *back_chip; static UWORD *back_cols;
enum { BLOCK = 10 + FEED * 2, BACK_ROW = 72 };
#define REG(r) (offsetof(struct Custom, r))
static UWORD pat(UWORD i, UWORD k, UWORD w) { UWORD v = (i + 1) * (k ? 0x6b5d : 0x4a37) + w * 0x9e3b * (i + 3); v ^= v >> 7; return w ? v : v | 0x8001; }
static UWORD fl_spr[2][FLAME_FRAMES][16];
static void build_list(struct CopList *l) {
    UWORD *c = l->mem = chip(6000 + 240 * 4 * FEED); l->fl_y = -1; l->side = chip(64); l->back_y = -1; l->patched = 0;
    *c++ = 0x084; *c++ = (ULONG)l->side >> 16; *c++ = 0x086; *c++ = (ULONG)l->side;
    l->sprptr = c; for (UWORD i = 0; i < 16; i++) { *c++ = 0x120 + i * 2; *c++ = 0; }
    l->scroll = c + 1; *c++ = 0x102; *c++ = 0;
    l->planes = c; for (UWORD i = 0; i < 10; i++) { *c++ = 0x0e0 + i * 2; *c++ = 0; }
    *c++ = 20 << 8 | 0x41; *c++ = 0xfffe;                      // the sprites have loaded their empty headers: now place them by hand
    l->sprpos = c; for (UWORD i = 0; i < 8; i++) { *c++ = 0x140 + i * 8; *c++ = 0; *c++ = 0x142 + i * 8; *c++ = 0; }
    l->lines = c;
    for (UWORD i = 0; i < 240; i++) {
        *c++ = ((TOP - 1 + i) & 255) << 8 | 0xdf; *c++ = 0xfffe; *c++ = cfg.bars ? 0x1fe : 0x180; *c++ = sky_table[i];
        for (UWORD k = 0; k < 3; k++) { *c++ = 0x192 + k * 2; *c++ = 0; }
#if FEED                                                        // the words that scrolling takes from sprites 6 and 7. DATA goes last, because it switches the sprite on
        for (UWORD k = 0; k < FEED / 2; k++) { *c++ = 0x176 + k * 8; *c++ = cfg.s6 ? pat(i, k, 1) : 0; *c++ = 0x174 + k * 8; *c++ = cfg.s6 ? pat(i, k, 0) : 0; }
#endif
    }
    *c++ = ((TOP + 239) & 255) << 8 | 0xdf; *c++ = 0xfffe; *c++ = cfg.bars ? 0x1fe : 0x180; *c++ = 0; *c++ = 0xffff; *c++ = 0xfffe;
}
INLINE void put_ptr(UWORD *c, ULONG a) { c[1] = a >> 16; c[3] = a; }
struct View { WORD x, y, back_x, back_y; };
static WORD fl_x, fl_y; static UWORD fl_f, test_t;
static void patch_hero(struct CopList *l, WORD hx, WORD hy) {   // she is all sprites, so placing her takes only a few words of the list
    ULONG a = (ULONG)hero_buf[hero_use]; for (UWORD i = 0; i < 6; i++, a += hero_h * 4 + 8) put_ptr(l->sprptr + i * 4, a);
    UWORD *c = l->sprpos;
    for (UWORD i = 0; i < 6; i++, c += 4) {
        WORD x = hx + (i >> 1) * 16 + 128, y = hy + TOP, e = y + hero_h;
        if (x < 0 || x > 460 || y < TOP) x = y = e = 0;
        c[1] = y << 8 | (x >> 1 & 255); c[3] = e << 8 | 0x80 | (y >> 8 & 1) << 2 | (e >> 8 & 1) << 1 | (x & 1);
    }
}
static void patch_list(struct CopList *l, const struct Layer *s, const struct View *v) {
    WORD xw = ((v->x + 15) >> 4) - 1, bw = ((v->back_x + 15) >> 4) - 1, rel = v->y - s->y; static const UBYTE order[3] = { 0, 8, 16 };
    *l->scroll = (-v->x & 15) | (-v->back_x & 15) << 4;
    ULONG a = (ULONG)spot(s, xw, rel); for (UWORD i = 0; i < 3; i++, a += ROW) put_ptr(l->planes + order[i], a);
    a = (ULONG)back_chip + muluw(v->back_y, BACK_ROW * 2) + bw * 2; put_ptr(l->planes + 4, a); put_ptr(l->planes + 12, a + BACK_ROW);
    if (l->patched) { *l->patched = l->patched_was; l->patched[1] = 0xfffe; l->patched = 0; }
    WORD cut = s->split - rel;                                 // the line where the picture wraps round in memory
    if (cut > 0 && cut < 240) {
        UWORD *p = l->lines + cut * BLOCK, *c = l->side; ULONG back = (ULONG)(p + 2);
        l->patched = p; l->patched_was = p[0]; p[0] = 0x08a; p[1] = 0;
        *c++ = (l->patched_was & 0xff00) | 0xd9; *c++ = 0xfffe; a = (ULONG)spot(s, xw, s->split);
        for (UWORD i = 0; i < 3; i++, a += ROW) { *c++ = 0x0e0 + order[i]; *c++ = a >> 16; *c++ = 0x0e2 + order[i]; *c++ = a; }
        *c++ = 0x084; *c++ = back >> 16; *c++ = 0x086; *c++ = back; *c++ = 0x08a; *c++ = 0;
    }
    put_ptr(l->sprptr + 24, (ULONG)nothing); put_ptr(l->sprptr + 28, (ULONG)nothing);
#if FEED
    UWORD *c = l->sprpos + 24;
#endif
#if FEED
    if (cfg.s6) for (UWORD i = 0; i < FEED / 2; i++, c += 4) { WORD x = (i ? test_t * 11 + 100 : test_t * 7) % 304 + 128; c[1] = x >> 1; c[3] = x & 1; }
    else {
        WORD x = fl_x + 128; c[1] = x >> 1 & 255; c[3] = x & 1;
        UWORD *o = l->lines + BLOCK - FEED * 2 + 1;
        if (l->fl_y >= 0) { UWORD *q = o + l->fl_y * BLOCK; for (UWORD i = l->fl_h; i; i--, q += BLOCK) { q[0] = 0; q[2] = 0; } }
        l->fl_y = -1;
        if (fl_f < FLAME_FRAMES && fl_y > -16 && fl_y < 240 && x > 100 && x < 460) {
            WORD y = fl_y, n = 16; const UWORD *a = fl_spr[0][fl_f], *b = fl_spr[1][fl_f]; if (y < 0) { a -= y; b -= y; n += y; y = 0; } if (y + n > 240) n = 240 - y;
            l->fl_y = y; l->fl_h = n; UWORD *q = o + y * BLOCK; for (; n; n--, q += BLOCK) { q[0] = *b++; q[2] = *a++; }
        }
    }
#endif
    if (l->back_y != v->back_y) {                              // the back layer's colours move with it
        l->back_y = v->back_y;
        for (UWORD k = 0; k < 3; k++) blit_copy(l->lines + 5 + k * 2, back_cols + muluw(v->back_y, 3) + k, 1, 240, BLOCK * 2 - 2, 4);
    }
}

// ---- the scene: everything is worked out from the time, so each run is the same -----------------------
static WORD tri(UWORD t, UWORD period, WORD size) { UWORD p = t % period, h = period >> 1; if (p > h) p = period - p; return (UWORD)muluw(p, size) / h; }
static WORD hop(UWORD t, UWORD period, UWORD air, WORD size) { WORD p = t % period; if (p >= (WORD)air) return 0; return (UWORD)muluw(muluw(p, air - p), size * 4) / (UWORD)muluw(air, air); }
struct Actor { WORD x, y; UWORD left, frame; };
static WORD run_x(UWORD t) { UWORD c = t / 64, p = t % 64; return 400 + c * 64 + (p < 40 ? p * 4 : 160 - (p - 40) * 4); }   // 40 updates right, 24 left
static struct { WORD x, y, vy; UWORD left, frame; } joy;
static WORD climb_y(UWORD t) { UWORD c = t / 64, p = t % 64; return 20000 - c * 32 - (p < 36 ? p * 4 : 144 - (p - 36) * 4); }

static void actor(struct Actor *a, UWORD who, UWORD t) {       // 0 heroine, 1 beast, 2 brother
    UWORD step = who && cfg.pace != 2 ? (UWORD)t / cfg.pace : t >> 1, script = cfg.script; WORD cx = script ? run_x(t) : joy.x, gy = GROUND + 1;
    if (cfg.scene == TOWER) { cx = 176; gy = climb_y(t); }
    if (who == 0) {
        if (!script && cfg.scene == FOREST) { a->x = joy.x; a->y = gy - joy.y; a->left = joy.left; a->frame = joy.frame; return; }
        a->x = cx; a->y = gy - hop(t, 32, 24, 34); a->left = cfg.scene == TOWER ? t & 16 : t % 64 >= 40; a->frame = t % 32 < 24 && t % 96 >= 64 ? 9 : step % 8;
        if (t % 128 >= 104) a->frame = 8 + step % 7;
    } else if (who == 1) {
        a->x = cx - 44 + tri(t, 48, 88); a->y = gy - hop(t + 7, 48, 28, 44); a->left = t % 48 >= 24; a->frame = t % 144 < 112 ? step % 8 : 8 + step % 3;
    } else {
        a->x = cx + 52 - tri(t + 9, 40, 104); a->y = gy - hop(t + 20, 40, 20, 22); a->left = (t + 9) % 40 < 20; a->frame = t % 120 < 96 ? step % 8 : 8 + step % 3;
    }
}
static void camera(struct View *v, UWORD t) {
    WORD drift = tri(t, 64, 32);
    if (cfg.scene == TOWER) { v->x = drift; v->y = climb_y(t) - 170; v->back_x = 40 + (drift >> 1); v->back_y = drift >> 1; return; }
    v->x = (cfg.script ? run_x(t) : joy.x) - 160; v->y = cfg.script ? drift >> 1 : 16 - (joy.y >> 2);
    v->back_x = (v->x >> 1) % 240; v->back_y = v->y >> 1;
}

// ---- input --------------------------------------------------------------------------------------------
static UBYTE key_ack;
static UWORD key(void) {                                       // a newly pressed key, or 0xff
    if (key_ack) { CIAA(14) &= ~0x40; key_ack = 0; }
    if (!(CIAA(13) & 8)) return 0xff;
    UBYTE c = ~CIAA(12); c = c >> 1 | c << 7; CIAA(14) |= 0x40; CIAA(12) = 0; key_ack = 1; return c & 0x80 ? 0xff : c;
}
static void joystick(UWORD t) {
    UWORD d = hw.joy1dat; WORD right = d >> 1 & 1, left = d >> 9 & 1, up = (d >> 9 ^ d >> 8) & 1;
    WORD dx = right ? 4 : left ? -4 : 0; joy.x += dx; if (joy.x < 200) joy.x = 200; if (joy.x > 32000) joy.x = 32000;
    if (dx) joy.left = left; if (up && !joy.y) joy.vy = 11;
    joy.y += joy.vy; joy.vy--; if (joy.y <= 0) { joy.y = 0; joy.vy = 0; }
    joy.frame = joy.y ? 9 : dx ? (t >> 1) % 8 : 8;
}

// ---- start-up -------------------------------------------------------------------------------------------
static __attribute__((interrupt)) void vblank(void) { hw.intreq = INTF_VERTB; hw.intreq = INTF_VERTB; fields++; }
static void take_over(void) {
    Forbid(); Disable(); hw.intena = 0x7fff; hw.intreq = 0x7fff; hw.dmacon = 0x7fff;
    CIAA(13) = 0x7f; CIAB(13) = 0x7f; (void)CIAA(13); (void)CIAB(13);
    CIAB(14) = 0; CIAB(4) = 0xff; CIAB(5) = 0xff; CIAB(14) = 0x11;   // timer A runs freely, for measuring
    *(volatile APTR *)0x6c = (APTR)vblank;
}
static UBYTE hero_left_mem[HERO_BYTES], brother_left_mem[BROTHER_BYTES], beast_left_mem[BEAST_BYTES];
static UWORD half_flip(UWORD x) { x = x >> 8 | x << 8; return (x >> 4 & 0x0f0f) | (x << 4 & 0xf0f0); }
static void setup(void) {
    hw.dmacon = 0x7fff; chip_next = 0x400; hw.intena = 0x7fff; pending = 0;
    memset((void *)&stats, 0, sizeof stats); stats.fast_data = sizeof beast_bin + sizeof brother_bin + sizeof hero_bin + sizeof tiles_bin + sizeof back_bin + sizeof sound_bin;
    for (UWORD i = 0; i < 256; i++) { UBYTE m = 0; for (UWORD b = 0; b < 8; b++) if (i >> b & 1) m |= 128 >> b; mirror[i] = m; }
    back_n = 0; op_end = op_next = ops; stale_x = stale_y = 32767;   // nothing left over from the last run
    LINES = cfg.screen == SCREEN_LIST ? 272 : 256; TOTAL = (LONG)LINES * LINE; pending_row = 0;
    for (UWORD i = 0; i <= LINES; i++) line_ofs[i] = i * LINE;
    hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_BLITTER | DMAF_BLITHOG;
    UWORD stored = cfg.flip == FLIP_STORED, one = !TWO_SCREENS;
    // picture memory
    UWORD tower = cfg.scene == TOWER; UBYTE *t = chip(256 * 96); copy(t, tower ? ttiles_bin : tiles_bin, tower ? sizeof ttiles_bin : sizeof tiles_bin); tiles = t;
    for (blank = 0; blank < 256 * 96; blank += 96) { UWORD i = 0; while (i < 96 && !t[blank + i]) i++; if (i == 96) break; }
    map = (const UWORD *)(tower ? tmap_bin : map_bin); map_cols = tower ? TMAP_COLS : MAP_COLS; map_rows = tower ? TMAP_ROWS : MAP_ROWS;
    for (UWORD i = 0; i < (one ? 1 : 2); i++) screen[i].mem = (UBYTE *)chip(TOTAL + GUARD + PAD) + PAD;
    if (cfg.screen < SCREEN_ONE) master.mem = (UBYTE *)chip(TOTAL + GUARD + PAD) + PAD;
    back_chip = chip(BACK_H * BACK_ROW * 2 + 8); back_chip += 2;
    for (UWORD y = 0; y < BACK_H * 2; y++) for (UWORD x = 0; x < BACK_ROW; x++) back_chip[(ULONG)y * BACK_ROW + x] = back_bin[y * 30 + x % 30];
    back_cols = chip(sizeof back_table); memcpy(back_cols, back_table, sizeof back_table);
    build_list(&list[0]); build_list(&list[1]);
    // figures
    UBYTE *b = chip(BEAST_BYTES); copy(b, beast_bin, BEAST_BYTES);
    beast = (struct Figure){ .frames = beast_frames, .right = b, .in_chip = 1 }; brother = (struct Figure){ .frames = brother_frames, .right = brother_bin };
    if (stored || cfg.flip >= FLIP_COPY) {
        UBYTE *m = stored ? chip(BEAST_BYTES) : beast_left_mem; beast.left = m; brother.left = brother_left_mem; hero_left = hero_left_mem;
        for (UWORD i = 0; i < BEAST_FRAMES; i++) flip_rows_cpu(m + beast_frames[i].ofs, b + beast_frames[i].ofs, beast_frames[i].h * 3, beast_frames[i].words);
        for (UWORD i = 0; i < BROTHER_FRAMES; i++) flip_rows_cpu(brother_left_mem + brother_frames[i].ofs, brother_bin + brother_frames[i].ofs, brother_frames[i].h * 3, brother_frames[i].words);
        for (UWORD i = 0; i < HERO_FRAMES; i++) for (UWORD s = 0; s < 6; s++) {
            UWORD z = hero_frames[i].h * 4; const UBYTE *from = hero_bin + hero_frames[i].ofs + s * z; UBYTE *to = hero_left_mem + hero_frames[i].ofs + (4 - (s & ~1) + (s & 1)) * z;
            for (UWORD k = 0; k < z; k += 2) { to[k] = mirror[from[k + 1]]; to[k + 1] = mirror[from[k]]; }
        }
    }
    if (cfg.flip == FLIP_HALF) {
        for (UWORD i = 0; i < BEAST_BYTES / 2; i++) ((UWORD *)b)[i] = half_flip(((UWORD *)b)[i]);
        for (UWORD i = 0; i < BROTHER_BYTES / 2; i++) ((UWORD *)brother_left_mem)[i] = half_flip(((const UWORD *)brother_bin)[i]);
        brother.right = brother_left_mem;
    }
    UWORD bb = BEAST_MAXW * BEAST_MAXH * 6, rb = BROTHER_MAXW * BROTHER_MAXH * 6;
    for (UWORD i = 0; i < 2; i++) {                              // room for the poses in use, with slack around them for the blitter flip
        if (!stored) beast.buf[i] = (UBYTE *)chip(bb + 160) + 16;
        brother.buf[i] = (UBYTE *)chip(rb * 2 + 256) + 16; beast.mask[i] = chip(bb / 3); brother.mask[i] = chip(rb / 3); hero_buf[i] = (UBYTE *)chip(SPR_BYTES + 8) + 8;
    }
    if (cfg.screen == SCREEN_LIST) { patch_setup(&behind[0], BEAST_MAXW + 2, ((BEAST_MAXH + 30) & ~15) + PATCH_MORE); patch_setup(&behind[1], BROTHER_MAXW + 2, ((BROTHER_MAXH + 30) & ~15) + PATCH_MORE); }
    beast.save = brother.save = 0;
    if (cfg.screen == SCREEN_ONE) { beast.save = chip((BEAST_MAXW + 1) * BEAST_MAXH * 6); brother.save = chip((BROTHER_MAXW + 1) * BROTHER_MAXH * 6); }
    if (cfg.screen >= SCREEN_ONE) { for (UWORD i = 0; i < 4; i++) small_save[i] = chip(200); }
    else { small_save[0] = small_save[1] = small_save[2] = small_save[3] = 0; }
    if (cfg.screen == SCREEN_TWO) for (UWORD i = 0; i < 2; i++) {   // each screen remembers what was behind its own figures
        kept[i].beast = chip((BEAST_MAXW + 1) * BEAST_MAXH * 6); kept[i].brother = chip((BROTHER_MAXW + 1) * BROTHER_MAXH * 6); for (UWORD j = 0; j < 4; j++) kept[i].small[j] = i ? (UBYTE *)chip(200) : small_save[j];
    }
    UBYTE *s = chip(SMALL_BYTES), *m = chip(SMALL_BYTES); copy(s, small_bin, SMALL_BYTES);
    make_mask(m, s, 2, 5); make_mask(m + 32, s + 60, 1, 6);
    arrow = (struct Pose){ s, m, -16, -2, 2, 5 }; stone = (struct Pose){ s + 60, m + 32, -3, -3, 1, 6 };
    UBYTE *fl = chip(FLAME_BYTES), *fm = chip(FLAME_FRAMES * 32); copy(fl, flame_bin, FLAME_BYTES);
    for (UWORD i = 0; i < FLAME_FRAMES; i++, fm += 32) { const struct Frame *q = flame_frames + i; make_mask(fm, fl + q->ofs, 1, q->h); flame[i] = (struct Pose){ fl + q->ofs, fm, q->dx, q->dy, 1, q->h }; }
    for (UWORD i = 0; i < FLAME_FRAMES; i++) for (UWORD y = 0; y < 16; y++) { const UWORD *w = (const UWORD *)flame_bin + i * 48 + y * 3; UWORD m = w[0] | w[1] | w[2]; fl_spr[0][i][y] = m; fl_spr[1][i][y] = m & m << 1 & m >> 1; }
    for (UWORD i = 0; i < 2 + FLAME_FRAMES; i++) {             // masks with all three planes in them, so small things take one blit
        struct Pose *q = i == 0 ? &arrow : i == 1 ? &stone : &flame[i - 2]; UWORD *to = chip(q->w * q->h * 6); const UWORD *from = (const UWORD *)q->mask; q->mask3 = (UBYTE *)to; wait_blit();
        for (UWORD y = 0; y < q->h; y++, from += q->w) for (UWORD k = 0; k < 3; k++) for (UWORD x = 0; x < q->w; x++) *to++ = from[x];
    }
    nothing = chip(1200); memset(nothing, 0, 1200); hw.spr[6].dataa = hw.spr[6].datab = hw.spr[7].dataa = hw.spr[7].datab = 0;   // scrolling breaks sprites 6 and 7: keep them blank
    hero_key = ~0UL; hero_use = 0;
    // sound: four loops, always playing
    UBYTE *snd = chip(sizeof sound_bin); copy(snd, sound_bin, sizeof sound_bin);
    for (UWORD i = 0; i < 4; i++) { hw.aud[i].ac_ptr = (UWORD *)(snd + sounds[i][0]); hw.aud[i].ac_len = sounds[i][1]; hw.aud[i].ac_per = sounds[i][2]; hw.aud[i].ac_vol = sounds[i][3]; }
    // set aside what the full game would need, on top of the smaller amounts loaded here
    stats.chip_used = chip_next;
    if (cfg.reserve) { ULONG full = 65 * 1024L - BEAST_BYTES; if (stored) full *= 2; full += 160 * 1024L - sizeof sound_bin + 10 * 1024L; chip(full); }
    stats.chip_reserved = chip_next;
    // display
    hw.bplcon0 = 0x5600; hw.bplcon2 = 0x0024; hw.diwstrt = TOP << 8 | 0x81; hw.diwstop = ((TOP + 240) & 255) << 8 | 0xc1; hw.ddfstrt = 0x30; hw.ddfstop = 0xd0;
    hw.bpl1mod = LINE - 42; hw.bpl2mod = BACK_ROW * 2 - 42;
    for (UWORD i = 0; i < 32; i++) hw.color[i] = 0;
    for (UWORD i = 0; i < 7; i++) hw.color[i + 1] = pal_front[i];
    for (UWORD i = 0; i < 15; i++) hw.color[i + 17] = cfg.s6 && i > 11 ? (UWORD[]){ 0xf0f, 0x0f0, 0x0ff }[i - 12] : pal_hero[i];
    joy.x = 600; joy.y = joy.vy = 0;
}

// ---- results page ---------------------------------------------------------------------------------------
static UBYTE *page; static UWORD page_at;
static void put(UWORD col, const char *s) { for (; *s; s++, col++) for (UWORD y = 0; y < 8; y++) page[(page_at + y) * 40 + col] = font_bin[((UBYTE)*s - 32) * 8 + y]; }
static void num(UWORD col, ULONG v) { char b[12]; UWORD i = 11; b[11] = 0; do { b[--i] = '0' + v % 10; v /= 10; } while (v); put(col - (11 - i), b + i); }
static void results(void) {
    hw.dmacon = 0x7fff; wait_blit(); page = (UBYTE *)0x400; memset(page, 0, 9600 + 64); UWORD *c = (UWORD *)(page + 9600);
    page_at = 8; put(1, "UMBRAGE PROTOTYPE, STEP 1"); page_at = 26; put(1, "Percent of one update"); put(26, "Mean"); put(34, "Worst"); page_at = 40;
    ULONG n = stats.updates ? stats.updates : 1;               // an update is 23,890 ticks
    for (UWORD j = 0; j < J_WAIT; j++, page_at += 11) { put(1, job_name[j]); num(30, stats.sum[j] / n * 100 / 23890); num(39, stats.max[j] * 100UL / 23890); }
    put(1, "Everything"); num(30, stats.work_sum / n * 100 / 23890); num(39, stats.work_max * 100UL / 23890); page_at += 18;
    put(1, "Updates"); num(30, stats.updates); page_at += 11; put(1, "Late"); num(30, stats.late); page_at += 11;
    if (!TWO_SCREENS) { put(1, "Drawn too late (would flicker)"); num(39, stats.burst_late); page_at += 11; }
    put(1, "Chip memory with space set aside"); num(39, stats.chip_reserved); page_at += 18; put(1, "F1-F6 change the test. F10 runs it.");
    *c++ = 0x0e0; *c++ = 0; *c++ = 0x0e2; *c++ = 0x400; *c++ = 0xffff; *c++ = 0xfffe;
    hw.bplcon0 = 0x1200; hw.bplcon1 = 0; hw.bpl1mod = 0; hw.ddfstrt = 0x38; hw.color[0] = 0x113; hw.color[1] = 0xeed;
    hw.cop1lc = (ULONG)(page + 9600); hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_RASTER | DMAF_COPPER;
}
static UWORD handle_key(UWORD k) {                             // true if the test has to start again
    if (k == 0x50) cfg.script ^= 1; else if (k == 0x51) cfg.bars ^= 1; else if (k == 0x52) cfg.flip = (cfg.flip + 1) % 6;
    else if (k == 0x53) cfg.screen = (cfg.screen + 1) % 5; else if (k == 0x54) cfg.scene ^= 1;
    else if (k == 0x55) cfg.pace = cfg.pace == 4 ? 2 : cfg.pace + 1; else return k == 0x59;
    return 1;
}

static void ai_work(UWORD n) {
    static UWORD word = 7; register ULONG d0 ASM("d0") = n; register UWORD *a0 ASM("a0") = &word;
    if (d0) __asm volatile("jsr ai_load" : "+d"(d0), "+a"(a0) : : "d1", "d2", "d3", "cc");
}

// The stick is read as late as it can be, and the heroine placed at once. The camera and the others see where she went one update later.
enum { HERO_LINE = 150 };                                      // on one screen: after the high, small things and before the big ones
static volatile struct { ULONG sum; UWORD n, least, most, missed; } lag;   // lines from reading the stick to the start of the picture that shows it
static void hero_step(struct CopList *l, const struct View *v, UWORD t, UWORD last_flip) {
    UWORD was = job_now; job(J_HERO); ULONG at = beam_now(); UWORD f = (UWORD)(at >> 16) - last_flip, lines = f < 2 ? (2 - f) * 263 - (UWORD)at : 0;
    { lag.sum += lines; lag.n++; if (lines < lag.least) lag.least = lines; if (lines > lag.most) lag.most = lines; }
    struct Actor h; if (!cfg.script) joystick(t);
    actor(&h, 0, t); if (!(t & 1) || !cfg.script) hero_pose(h.frame, h.left != 0);
    const struct Frame *hf = hero_frames + h.frame; patch_hero(l, h.x + (h.left ? 1 - hf->dx - 48 : hf->dx) - v->x, h.y + hf->dy - v->y);
    if ((UWORD)(fields - last_flip) > 1) lag.missed++;
    job(was);
}

// ---- one run of the test ----------------------------------------------------------------------------------
static UWORD run(void) {                                       // returns true to start again straight away
    struct View v; struct Actor a; UWORD t = cfg.from, t0 = t, k = 0, last_flip, safe = TWO_SCREENS, len = cfg.run ? cfg.run : 9000;
    setup(); cfg.over = 0;
    camera(&v, t); WORD wx = cfg.scene == TOWER ? 0 : ((v.x + 15) >> 4) - 1, wy = cfg.scene == TOWER ? v.y & ~15 : 0;
    if (cfg.scene == FOREST) wx = ((v.x + 15) >> 4) - 1;
    if (cfg.screen < SCREEN_ONE) place(&master, wx, wy);
    place(&screen[0], wx, wy); if (safe) place(&screen[1], wx, wy);
    for (UWORD i = 0; i < 2; i++) { actor(&a, 1, t); prepare(&beast, a.frame, a.left, i ? 12 : 3); if (i) { set_side(&beast, a.frame, a.left); beast.use ^= 1; } }
    for (UWORD i = 0; i < 2; i++) { actor(&a, 2, t); prepare(&brother, a.frame, a.left, i ? 12 : 3); if (i) { set_side(&brother, a.frame, a.left); brother.use ^= 1; } }
    hero_pose(8, 0); patch_list(&list[0], &screen[0], &v); patch_hero(&list[0], 0, -99); memset((void *)&lag, 0, sizeof lag); lag.least = 999; wait_blit();
    hw.cop1lc = (ULONG)list[0].mem; hw.intreq = 0x7fff; hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB;
    while (beam() < 240) {} hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_RASTER | DMAF_COPPER | DMAF_BLITTER | DMAF_SPRITE | DMAF_AUDIO | DMAF_BLITHOG;
    last_flip = fields; while (fields == last_flip) {} last_flip = fields; k = 1;
    for (UWORD j = 0; j < JOBS; j++) acc[j] = 0; job_last = timer(); job_now = J_LOGIC;
    UWORD start = job_last; static struct { UWORD left, frame; } next_b, next_r;

    for (;; t++) {
        struct Layer *s = &screen[safe ? k : 0]; struct CopList *l = &list[k];
        cfg.tick = t; job(J_LOGIC);
        UWORD c = key(); if (c != 0xff && handle_key(c)) return 1; if (c == 0x45) return 0;
        if (cfg.script && t >= len) return 0;
        if (cfg.hold && t >= cfg.hold) { hw.intena = 0x7fff; cfg.over = 2; while (cfg.over == 2) {} hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB; last_flip = fields; job_last = start = timer(); }   // test scripts stop here to look
        camera(&v, t);
        if (cfg.scene == FOREST) wx = ((v.x + 15) >> 4) - 1; else wy = v.y & ~15;

        if (cfg.screen != SCREEN_LIST) { job(J_AI); ai_work(cfg.ai); }   // the version with a list fills its waiting time with this instead
        // the beast starts a pose on one update and the brother on the next, cfg.pace updates before it is shown
        UWORD pace = cfg.pace, pb = (UWORD)t % pace, pr = pb ? pb - 1 : pace - 1;
        job(J_BEAST);
        if (!pb) { if (t != t0) beast.use ^= 1; actor(&a, 1, t + pace); next_b.left = a.left; next_b.frame = a.frame; set_side(&beast, a.frame, a.left); }
        prepare(&beast, next_b.frame, next_b.left, stages[0][pace][pb]); if (cfg.flip != FLIP_CPU) wait_blit();
        job(J_BROTHER);
        if (!pr) { if ((UWORD)(t - t0) > 1) brother.use ^= 1; actor(&a, 2, t + pace); next_r.left = a.left; next_r.frame = a.frame; set_side(&brother, a.frame, a.left); }
        if (t != t0) prepare(&brother, next_r.frame, next_r.left, stages[1][pace][pr]); wait_blit();

        job(J_SCENERY); if (cfg.screen < SCREEN_ONE) { scroll_to(&master, wx, wy, 0, 0); wait_blit(); }
        struct Actor b, r; actor(&b, 1, t); actor(&r, 2, t);
        WORD tx = torch_tip[r.frame][0], ty = r.y + torch_tip[r.frame][1]; if (r.left) tx = -tx;   // the flame goes on the torch in the brother's hand
        fl_f = r.frame != 9 ? (t >> 1) & 3 : 99; fl_x = r.x + tx - 7 - v.x; fl_y = ty - 12 - v.y; test_t = t;
        WORD q[2]; UWORD stone_x[2]; WORD stone_y[2]; for (UWORD i = 0; i < 2; i++) { q[i] = t + i * 11; stone_x[i] = (UWORD)(((UWORD)q[i] % 70) * 6) % 140; stone_y[i] = hop(q[i], 24, 24, 50); }
        WORD low = 0, high = 239, was_high = 239; UWORD burst = timer();
        if (cfg.screen == SCREEN_LIST) {
            static WORD old_y; static struct Layer after; after.x = wx; after.y = wy;
            big_box(&after, &big[0], &beast.pose[beast.use], b.x, b.y); big_box(&after, &big[1], &brother.pose[brother.use], r.x, r.y); big_over = overlap(&big[0].now, &big[1].now);
            UWORD busy = 0, still = 1; static WORD rows_at;
            for (UWORD i = 0; i < 2; i++) if (big[i].now.h && patch_follow(&behind[i], &big[i].now)) { busy = 1; find_patch(i); }
            scroll_early(s, wx, wy, busy); wait_blit();
            // Can the blits that saved what was behind the small things simply be turned round? A place in the scenery keeps its address
            // while it is in the layer, unless the line where memory wraps has moved.
            WORD end_y = wy + LINES, end_x = wx + COLS, moved = s->y + s->split - rows_at; if (stale_y < end_y) end_y = stale_y; if (stale_x < end_x) end_x = stale_x;
            if (moved && moved != (WORD)LINES && moved != -(WORD)LINES) still = 0;
            else for (const struct Rect *q = s->rect, *e = q + s->rects; q != e; q++) if (!q->who && (q->x < wx || q->x + q->w > end_x || q->y < wy || q->y + q->h > end_y)) { still = 0; break; }
            job(J_COPPER); patch_list(l, s, &v);
            job(J_ERASE); op_end = op_next = ops; gate_passed = -999; play_from = last_flip; if (t == t0) old_y = v.y;
            static struct Big small[4]; UWORD n = !FEED && r.frame != 9 ? 4 : 3, touch[4]; static struct Rect was[8]; UWORD olds = 0;
            small[0].p = &arrow; small[0].x = v.x + 40 + muluw(t % 24, 10); small[0].y = v.y + 130; for (UWORD i = 0; i < 2; i++) { small[1 + i].p = &stone; small[1 + i].x = v.x + 90 + stone_x[i]; small[1 + i].y = v.y + 150 - stone_y[i]; }
            if (n == 4) { small[3].p = &flame[(t >> 1) & 3]; small[3].x = r.x + tx; small[3].y = ty; }
            find_layer(s); later_erase_small(s, old_y, still); back_n = 0;
            static struct Zone zone[12]; UWORD zones = 0, usual = 1; const struct Zone *now[2];   // where the big ones are, and then where they were
            for (UWORD i = 0; i < 2; i++) { const struct Rect *q = &big[i].now; now[i] = 0; if (q->h) { struct Zone *z = zone + zones++; now[i] = z; z->x = q->x; z->y = q->y; z->x2 = q->x + q->w; z->y2 = q->y + q->h; if (q->x < drawn_x) usual = 0; } }
            UWORD first_old = zones;
            for (const struct Rect *q = s->rect, *e = q + s->rects; q != e; q++) {
                if (q->x < drawn_x) usual = 0;                   // it spilled into the hidden column on the right
                if (q->who) { struct Zone *z = zone + zones++; z->x = q->x; z->y = q->y; z->x2 = q->x + q->w; z->y2 = q->y + q->h; was[olds++] = *q; }
            }
            if (!usual) { olds = 0; for (UWORD m = 0; m < s->rects; m++) if (s->rect[m].who || s->rect[m].x < drawn_x) was[olds++] = s->rect[m]; }
            UWORD first = !big_over && big[1].now.y < big[0].now.y; s->rects = 0;
            for (UWORD pass = 0; pass < 2; pass++) {             // small things that touch a big one, now or as it was, go after it
                if (usual) {
                    struct Big *b = small; UBYTE **save = small_save; things.zone = zone; things.zones = pass ? 0 : zones; things.view_y = v.y; things.n = n; things.todo = pass ? things.hits : 15; if (!pass) things.hits = 0;
                    for (UWORD i = 0; things.todo;) {
                        things.op = op_end; things.back = backs + back_n; things.rect = s->rect + s->rects; things.count = 0;
                        i = fast_things(&b, &save, i); op_end = things.op; back_n += things.count; s->rects += things.count; if (i == n) break;
                        big_box(s, b, b->p, b->x, b->y); const struct Rect *q = &b->now; UWORD hit = 0;
                        if (!pass && q->h) for (const struct Zone *z = zone; z != zone + zones; z++) if (q->x < z->x2 && z->x < q->x + q->w && q->y < z->y2 && z->y < q->y + q->h) { hit = 1; break; }
                        if (hit) things.hits |= 1 << i; else later_small(s, b, *save, v.y);
                        i++; b++; save++;
                    }
                } else for (UWORD i = 0; i < n; i++) {
                    struct Big *b = &small[i]; if (!pass) big_box(s, b, b->p, b->x, b->y); const struct Rect *q = &b->now; UWORD hit = pass && touch[i];
                    if (!pass) { hit = overlap(q, &big[0].now) || overlap(q, &big[1].now); for (UWORD m = 0; m < olds && !hit; m++) hit = was[m].x < drawn_x || overlap(q, &was[m]); touch[i] = hit; }
                    if (hit == pass) later_small(s, b, small_save[i], v.y);
                }
                if (pass) break;
                if (usual) for (UWORD m = 0; m < olds; m++) {
                    UWORD k = was[m].who - 1; gate(was[m].y + was[m].h, 0, old_y); struct Op *o = fast_old(op_end, &in_patch[k], &zone[first_old + m], big_over && k ? 0 : now[k], gate_now);
                    if (o != op_end && big[k].now.h) op_end = o; else later_erase_big(s, &was[m], 1, old_y);
                } else later_erase_big(s, was, olds, old_y);
                for (UWORD i = 0; i < 2; i++) { UWORD k = i ^ first, on = big_over && i; later_figure(s, &big[k], on ? 0 : &behind[k], on ? &in_layer : &in_patch[k], v.y); }
            }
            rows_at = s->y + s->split; old_y = v.y; drawn_x = s->x; stale_x = pending ? pending_x : 32767; stale_y = pending_row ? pending_y : 32767;
            shown_from = last_flip; spare_lines = 999; UWORD left = cfg.ai, turned = 0; job(J_AI);
            for (;;) {                                           // the rest of the update's work, with the drawing cutting in as the beam passes each thing. A game would use a copper interrupt
                UWORD f = fields - last_flip;
                if (!turned && (f > 1 || (f && beam() >= HERO_LINE))) { turned = 1; hero_step(l, &v, t, last_flip); hw.cop1lc = (ULONG)l->mem; }
                UWORD done = play(); if (!left && done && turned) break;
                if (!left) { if (job_now != J_WAIT) job(J_WAIT); continue; }
                WORD part = left, lines = 0; f = fields - last_flip;
                if (!f) lines = 263 + HERO_LINE - beam(); else if (!turned) lines = HERO_LINE - (WORD)beam(); else if (!done && f == 1) lines = op_next->gate + TOP + 1 - (WORD)beam(); else lines = 999;
                if (!done && f < 2) { WORD g = op_next->gate + TOP + 1 - (WORD)beam(); if (!f) g += 263; if (g < lines) lines = g; }
                if (lines < 100) { lines = lines < 1 ? 1 : lines; lines = lines * 8 + lines; if (lines < part) part = lines; }   // about 9 rounds to a line
                if (job_now != J_AI) job(J_AI); ai_work(part); left -= part;
            }
            wait_blit(); job(J_WAIT); check_marks();
        } else {
        if (!safe) {                                             // one screen: get the list ready, then wait for the beam to pass the figures
            struct Layer after = { .mem = s->mem, .x = wx, .y = wy }; after.start = start_of(wx, wy); set_split(&after);
            if (cfg.screen == SCREEN_MASTER) {                   // scenery that isn't visible yet can go in now. The master copy has it already
                job(J_SCENERY); if (pending) { copy_area(s, &master, pending_x, s->y, 1, LINES); pending = 0; }
                if (wx < s->x) copy_area(&after, &master, wx, wy, 1, LINES);
            }
            job(J_COPPER); patch_list(l, &after, &v); wait_blit(); hero_step(l, &v, t, last_flip);
            job(J_LOGIC);
            static WORD old_low, old_high; const struct Pose *pb = &beast.pose[beast.use], *pr = &brother.pose[brother.use];
            WORD nl = 0, nh = 239, ys[6] = { b.y + pb->y - v.y, r.y + pr->y - v.y, ty - 12 - v.y, 128, 147 - stone_y[0], 147 - stone_y[1] }, hs[6] = { pb->h, pr->h, 16, 5, 6, 6 };
            for (UWORD i = 0; i < 6; i++) { if (ys[i] + hs[i] > nl) nl = ys[i] + hs[i]; if (ys[i] < nh) nh = ys[i]; }
            was_high = t != t0 ? old_high : nh;
            low = nl > old_low ? nl : old_low; high = nh < old_high ? nh : old_high; if (t == t0) { low = nl; high = nh; } old_low = nl; old_high = nh;
            if (low > 239 || wy != s->y) low = 239; if (high < 0) high = 0;
            job(J_WAIT); while (fields == last_flip) {}
            while (fields == (UWORD)(last_flip + 1) && beam() < (UWORD)(low + TOP + 1)) {}
            hw.cop1lc = (ULONG)l->mem;
        }
        if (cfg.screen == SCREEN_TWO) { beast.save = kept[k].beast; brother.save = kept[k].brother; for (UWORD i = 0; i < 4; i++) small_save[i] = kept[k].small[i]; }
        burst = timer();
        shown_from = last_flip; spare_lines = 999;
        job(J_ERASE); erase_all(s); wait_blit(); if (!safe) check_beam(was_high);
        job(J_SCENERY); scroll_to(s, wx, wy, cfg.screen < SCREEN_ONE ? &master : 0, !safe); wait_blit();
        job(J_DRAW);
        for (UWORD pass = 0; pass < 2; pass++) {                 // one screen draws the small, high things first, because the beam reaches them first
            if (pass == !safe) {
                const struct Pose *pb = &beast.pose[beast.use], *pr = &brother.pose[brother.use];
                draw_figure(s, pb, b.x, b.y, beast.save); if (!safe) check_beam(b.y + pb->y - v.y);
                draw_figure(s, pr, r.x, r.y, brother.save); if (!safe) check_beam(r.y + pr->y - v.y);
                if (!FEED && r.frame != 9) { draw_figure(s, &flame[(t >> 1) & 3], r.x + tx, ty, small_save[3]); if (!safe) check_beam(ty - 12 - v.y); }
            } else {
                draw_figure(s, &arrow, v.x + 40 + t % 24 * 10, v.y + 130, small_save[0]);
                for (UWORD i = 0; i < 2; i++) draw_figure(s, &stone, v.x + 90 + stone_x[i], v.y + 150 - stone_y[i], small_save[1 + i]);
                if (!safe) check_beam(high);
            }
        }
        wait_blit();
        if (safe) { job(J_COPPER); patch_list(l, s, &v); wait_blit(); hero_step(l, &v, t, last_flip); hw.cop1lc = (ULONG)l->mem; }
        }
        job(J_WAIT);
        if (!safe) {                                             // did the drawing finish before the beam came back to the figures?
            UWORD d = timer() - burst; if (d > stats.burst_max) stats.burst_max = d;
            if ((UWORD)(t - t0) > 2) { if (spare_lines < stats.burst_slack || t == t0 + 3) stats.burst_slack = spare_lines; if (spare_lines < 0) stats.burst_late++; }
        }
        UWORD work = timer() - start, f = fields; if (!safe) work = 23890;   // the single-screen versions wait on purpose
        if (!safe) { ULONG w = 0; for (UWORD j = 0; j < J_WAIT; j++) w += acc[j]; work = w; }
        UWORD late = safe ? (UWORD)(f - last_flip) >= 2 : (UWORD)(f - last_flip) > 2 ;
        UWORD goal = last_flip + 2; if (late && safe) goal = f + 1; if (late && !safe) goal = f;
        while ((WORD)(fields - goal) < 0) {}
        job(J_WAIT);
        if ((UWORD)(t - t0) > 2) {                                             // the first updates include start-up work
            stats.updates++; stats.late += late; stats.work_sum += work; if (work > stats.work_max) { stats.work_max = work; stats.worst_at = t; }
            if ((UWORD)(fields - last_flip) > stats.longest) stats.longest = fields - last_flip;
            UWORD bk = work / 1493; stats.bucket[bk > 15 ? 15 : bk]++;
            for (UWORD j = 0; j < JOBS; j++) { stats.last[j] = acc[j]; stats.sum[j] += acc[j]; if (acc[j] > stats.max[j]) stats.max[j] = acc[j]; }
        }
        for (UWORD j = 0; j < JOBS; j++) acc[j] = 0;
        start = timer(); last_flip = fields; k ^= 1;
    }
}

int main(void) {
    SysBase = *(struct ExecBase **)4UL; take_over();
    for (;;) {
        if (run()) continue;
        hw.intena = 0x7fff; for (UWORD i = 0; i < 4; i++) hw.aud[i].ac_vol = 0;
        cfg.over = 1; results();
        for (;;) { UWORD k = key(), l = beam(); while (beam() == l) {} if (k != 0xff && handle_key(k) && k == 0x59) break; if (!cfg.over) break; }
    }
}
