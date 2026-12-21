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
enum { SCREEN_SAFE, SCREEN_MASTER, SCREEN_ONE };            // two screens + master, one + master, one alone
enum { FOREST, TOWER };
#ifndef FEED
#define FEED 0                                                 // 2: the copper feeds sprite 6, which draws the flame. 4: sprite 7 as well
#endif
volatile struct { UWORD magic, script, bars, flip, screen, scene, ai, reserve, run, tick, over, hold, pace, s6; } cfg =
    { 0x5542, 1, 0, FLIP_HALF, SCREEN_SAFE, FOREST, 40000 / 40, 1, 0, 0, 0, 0, 2, 0 };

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
enum { ROW = 44, LINE = ROW * 3, LINES = 256, TOTAL = LINE * LINES, GUARD = LINE, PAD = 8, COLS = 22, TOP = 22 };
struct Rect { WORD x, y; UBYTE w, h; UBYTE *save; };
struct Layer { UBYTE *mem; WORD x, y; UWORD start, split; UWORD rects; struct Rect rect[8]; };   // x in words, y in lines
static struct Layer screen[2], master;
static UWORD line_ofs[LINES + 1];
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
    for (WORD i = 0; i < 16; i++, d += LINE * 16, left -= 16) {
        const UBYTE *s = tiles + *m++; if (m == end) m -= map_rows;
        if (left == 0) d -= TOTAL;
        if (left > 0 && left < 16) { tile_part(d, s, left); d -= TOTAL; tile_part(d + line_ofs[left], s + left * 6, 16 - left); }
        else tile_part(d, s, 16);
    }
}
static void tile_row(struct Layer *l, WORD y) {                // only used when the view moves up and down, so the row never wraps
    UWORD r = (UWORD)(y >> 4) % map_rows, c = (UWORD)l->x % map_cols; UBYTE *d = spot(l, l->x, y - l->y); tile_setup();
    for (WORD i = 0; i < COLS; i++, d += 2) { tile_part(d, tiles + map[c * map_rows + r], 16); if (++c == map_cols) c = 0; }
}
enum { WRAP_AT = 100 * LINE };                                // start part-way round, so the join runs through the figures: the worst case
static UWORD start_of(WORD x, WORD y) { return (muluw(y, LINE) + x * 2 + WRAP_AT) % TOTAL; }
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
static UWORD pending; static WORD pending_x;                  // single screen: a column that waits until the old picture is gone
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
struct Pose { const UBYTE *planes; UBYTE *mask; WORD x, y; UWORD w, h; };   // x, y: top left, from the feet
struct Figure {
    const struct Frame *frames; UWORD bytes; const UBYTE *right, *left; UWORD in_chip;      // artwork facing each way
    UBYTE *buf[2], *mask[2]; UWORD use; struct Pose pose[2]; UBYTE *save;
};
static struct Figure beast, brother; static struct Pose arrow, stone, flame[FLAME_FRAMES]; static UBYTE *small_save[4];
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
    p->planes = b; p->mask = f->mask[n]; p->w = w; p->h = h; p->y = a->dy;
}
static void set_side(struct Figure *f, UWORD frame, UWORD left) { const struct Frame *a = f->frames + frame; f->pose[f->use ^ 1].x = left ? 1 - a->dx - a->words * 16 : a->dx; }

static void draw_figure(struct Layer *l, const struct Pose *p, WORD px, WORD py, UBYTE *save) {
    WORD x = px + p->x, rel = py + p->y - l->y, h = p->h; const UBYTE *planes = p->planes, *mask = p->mask;
    UWORD sh = x & 15, w = p->w, bw = sh ? w + 1 : w, line = w * 6; WORD xw = x >> 4, cut = l->x - 1 - xw, room;
    if (rel < 0) { h += rel; planes -= rel * line; mask -= rel * w * 2; rel = 0; }
    if (rel + h > LINES) h = LINES - rel;
    if (cut > 0) { xw += cut; planes += cut * 2; mask += cut * 2; bw -= cut; w -= cut; }
    room = l->x + COLS - xw; if ((WORD)bw > room) bw = room;
    if ((WORD)bw <= 0 || h <= 0) return;
    struct Rect *r = l->rect + l->rects++; r->x = xw; r->y = rel + l->y; r->w = bw; r->h = h; r->save = save;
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
        for (UWORD i = 0; i < 3; i++, d += ROW, b += p->w * 2) {
            wait_blit(); hw.bltapt = (APTR)mask; hw.bltbpt = (APTR)b; hw.bltcpt = hw.bltdpt = d; hw.bltsize = n << 6 | bw;
        }
        rel += n; h -= n; planes += n * line; mask += n * p->w * 2;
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
static void patch_list(struct CopList *l, const struct Layer *s, const struct View *v, WORD hx, WORD hy) {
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
    a = (ULONG)hero_buf[hero_use]; for (UWORD i = 0; i < 6; i++, a += hero_h * 4 + 8) put_ptr(l->sprptr + i * 4, a);
    put_ptr(l->sprptr + 24, (ULONG)nothing); put_ptr(l->sprptr + 28, (ULONG)nothing);
    UWORD *c = l->sprpos;
    for (UWORD i = 0; i < 6; i++, c += 4) {
        WORD x = hx + (i >> 1) * 16 + 128, y = hy + TOP, e = y + hero_h;
        if (x < 0 || x > 460 || y < TOP) x = y = e = 0;
        c[1] = y << 8 | (x >> 1 & 255); c[3] = e << 8 | 0x80 | (y >> 8 & 1) << 2 | (e >> 8 & 1) << 1 | (x & 1);
    }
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
static WORD tri(UWORD t, UWORD period, WORD size) { UWORD p = t % period, h = period >> 1; if (p > h) p = period - p; return (WORD)(muluw(p, size) / h); }
static WORD hop(UWORD t, UWORD period, UWORD air, WORD size) { WORD p = t % period; if (p >= (WORD)air) return 0; return (WORD)(muluw(muluw(p, air - p), size * 4) / muluw(air, air)); }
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
    for (UWORD i = 0; i <= LINES; i++) line_ofs[i] = i * LINE;
    hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_BLITTER | DMAF_BLITHOG;
    UWORD stored = cfg.flip == FLIP_STORED, one = cfg.screen != SCREEN_SAFE;
    // picture memory
    UWORD tower = cfg.scene == TOWER; UBYTE *t = chip(256 * 96); copy(t, tower ? ttiles_bin : tiles_bin, tower ? sizeof ttiles_bin : sizeof tiles_bin); tiles = t;
    map = (const UWORD *)(tower ? tmap_bin : map_bin); map_cols = tower ? TMAP_COLS : MAP_COLS; map_rows = tower ? TMAP_ROWS : MAP_ROWS;
    for (UWORD i = 0; i < (one ? 1 : 2); i++) screen[i].mem = (UBYTE *)chip(TOTAL + GUARD + PAD) + PAD;
    if (cfg.screen != SCREEN_ONE) master.mem = (UBYTE *)chip(TOTAL + GUARD + PAD) + PAD;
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
    if (cfg.screen == SCREEN_ONE) { beast.save = chip((BEAST_MAXW + 1) * BEAST_MAXH * 6); brother.save = chip((BROTHER_MAXW + 1) * BROTHER_MAXH * 6); for (UWORD i = 0; i < 4; i++) small_save[i] = chip(200); }
    else { beast.save = brother.save = 0; small_save[0] = small_save[1] = small_save[2] = small_save[3] = 0; }
    UBYTE *s = chip(SMALL_BYTES), *m = chip(SMALL_BYTES); copy(s, small_bin, SMALL_BYTES);
    make_mask(m, s, 2, 5); make_mask(m + 32, s + 60, 1, 6);
    arrow = (struct Pose){ s, m, -16, -2, 2, 5 }; stone = (struct Pose){ s + 60, m + 32, -3, -3, 1, 6 };
    UBYTE *fl = chip(FLAME_BYTES), *fm = chip(FLAME_FRAMES * 32); copy(fl, flame_bin, FLAME_BYTES);
    for (UWORD i = 0; i < FLAME_FRAMES; i++, fm += 32) { const struct Frame *q = flame_frames + i; make_mask(fm, fl + q->ofs, 1, q->h); flame[i] = (struct Pose){ fl + q->ofs, fm, q->dx, q->dy, 1, q->h }; }
    for (UWORD i = 0; i < FLAME_FRAMES; i++) for (UWORD y = 0; y < 16; y++) { const UWORD *w = (const UWORD *)flame_bin + i * 48 + y * 3; UWORD m = w[0] | w[1] | w[2]; fl_spr[0][i][y] = m; fl_spr[1][i][y] = m & m << 1 & m >> 1; }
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
    if (cfg.screen) { put(1, "Drawn too late (would flicker)"); num(39, stats.burst_late); page_at += 11; }
    put(1, "Chip memory with space set aside"); num(39, stats.chip_reserved); page_at += 18; put(1, "F1-F6 change the test. F10 runs it.");
    *c++ = 0x0e0; *c++ = 0; *c++ = 0x0e2; *c++ = 0x400; *c++ = 0xffff; *c++ = 0xfffe;
    hw.bplcon0 = 0x1200; hw.bplcon1 = 0; hw.bpl1mod = 0; hw.ddfstrt = 0x38; hw.color[0] = 0x113; hw.color[1] = 0xeed;
    hw.cop1lc = (ULONG)(page + 9600); hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_RASTER | DMAF_COPPER;
}
static UWORD handle_key(UWORD k) {                             // true if the test has to start again
    if (k == 0x50) cfg.script ^= 1; else if (k == 0x51) cfg.bars ^= 1; else if (k == 0x52) cfg.flip = (cfg.flip + 1) % 6;
    else if (k == 0x53) cfg.screen = (cfg.screen + 1) % 3; else if (k == 0x54) cfg.scene ^= 1;
    else if (k == 0x55) cfg.pace = cfg.pace == 4 ? 2 : cfg.pace + 1; else return k == 0x59;
    return 1;
}

// One screen: how many lines ahead of the beam did something finish? Less than none means it was seen half done.
static UWORD shown_from; static WORD spare_lines;
static void check_beam(WORD top) {
    wait_blit(); UWORD f = fields; WORD line = beam(); if (f != fields) { f = fields; line = beam(); }
    f -= shown_from; WORD spare = top + TOP - line + (f == 1 ? 263 : f == 2 ? 0 : -263); if (spare < spare_lines) spare_lines = spare;
}

// ---- one run of the test ----------------------------------------------------------------------------------
static UWORD run(void) {                                       // returns true to start again straight away
    struct View v; struct Actor h, a; UWORD t = 0, k = 0, last_flip, safe = cfg.screen == SCREEN_SAFE, len = cfg.run ? cfg.run : 9000;
    setup(); cfg.over = 0;
    camera(&v, 0); WORD wx = cfg.scene == TOWER ? 0 : ((v.x + 15) >> 4) - 1, wy = cfg.scene == TOWER ? v.y & ~15 : 0;
    if (cfg.scene == FOREST) wx = ((v.x + 15) >> 4) - 1;
    if (cfg.screen != SCREEN_ONE) place(&master, wx, wy);
    place(&screen[0], wx, wy); if (safe) place(&screen[1], wx, wy);
    for (UWORD i = 0; i < 2; i++) { actor(&a, 1, 0); prepare(&beast, a.frame, a.left, i ? 12 : 3); if (i) { set_side(&beast, a.frame, a.left); beast.use ^= 1; } }
    for (UWORD i = 0; i < 2; i++) { actor(&a, 2, 0); prepare(&brother, a.frame, a.left, i ? 12 : 3); if (i) { set_side(&brother, a.frame, a.left); brother.use ^= 1; } }
    hero_pose(8, 0); patch_list(&list[0], &screen[0], &v, 0, -99); wait_blit();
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
        if (!cfg.script) joystick(t);
        camera(&v, t); actor(&h, 0, t);
        if (cfg.scene == FOREST) wx = ((v.x + 15) >> 4) - 1; else wy = v.y & ~15;

        job(J_AI);
        { static UWORD word = 7; register ULONG d0 ASM("d0") = cfg.ai; register UWORD *a0 ASM("a0") = &word;
          if (d0) __asm volatile("jsr ai_load" : "+d"(d0), "+a"(a0) : : "d1", "d2", "d3", "cc"); }
        job(J_HERO); if (!(t & 1) || !cfg.script) hero_pose(h.frame, h.left != 0);
        // the beast starts a pose on one update and the brother on the next, cfg.pace updates before it is shown
        UWORD pace = cfg.pace, pb = (UWORD)t % pace, pr = pb ? pb - 1 : pace - 1;
        job(J_BEAST);
        if (!pb) { if (t) beast.use ^= 1; actor(&a, 1, t + pace); next_b.left = a.left; next_b.frame = a.frame; set_side(&beast, a.frame, a.left); }
        prepare(&beast, next_b.frame, next_b.left, stages[0][pace][pb]); if (cfg.flip != FLIP_CPU) wait_blit();
        job(J_BROTHER);
        if (!pr) { if (t > 1) brother.use ^= 1; actor(&a, 2, t + pace); next_r.left = a.left; next_r.frame = a.frame; set_side(&brother, a.frame, a.left); }
        if (t) prepare(&brother, next_r.frame, next_r.left, stages[1][pace][pr]); wait_blit();

        job(J_SCENERY); if (cfg.screen != SCREEN_ONE) { scroll_to(&master, wx, wy, 0, 0); wait_blit(); }
        struct Actor b, r; actor(&b, 1, t); actor(&r, 2, t);
        const struct Frame *hf = hero_frames + h.frame; WORD hx = h.x + (h.left ? 1 - hf->dx - 48 : hf->dx) - v.x, hy = h.y + hf->dy - v.y;
        WORD tx = torch_tip[r.frame][0], ty = r.y + torch_tip[r.frame][1]; if (r.left) tx = -tx;   // the flame goes on the torch in the brother's hand
        fl_f = r.frame != 9 ? (t >> 1) & 3 : 99; fl_x = r.x + tx - 7 - v.x; fl_y = ty - 12 - v.y; test_t = t;
        WORD q[2]; for (UWORD i = 0; i < 2; i++) q[i] = t + i * 11;
        WORD low = 0, high = 239, was_high = 239;
        if (!safe) {                                             // one screen: get the list ready, then wait for the beam to pass the figures
            struct Layer after = { .mem = s->mem, .x = wx, .y = wy }; after.start = start_of(wx, wy); set_split(&after);
            if (cfg.screen == SCREEN_MASTER) {                   // scenery that isn't visible yet can go in now. The master copy has it already
                job(J_SCENERY); if (pending) { copy_area(s, &master, pending_x, s->y, 1, LINES); pending = 0; }
                if (wx < s->x) copy_area(&after, &master, wx, wy, 1, LINES);
            }
            job(J_COPPER); patch_list(l, &after, &v, hx, hy); wait_blit();
            job(J_LOGIC);
            static WORD old_low, old_high; const struct Pose *pb = &beast.pose[beast.use], *pr = &brother.pose[brother.use];
            WORD nl = 0, nh = 239, ys[6] = { b.y + pb->y - v.y, r.y + pr->y - v.y, ty - 12 - v.y, 128, 147 - hop(q[0], 24, 24, 50), 147 - hop(q[1], 24, 24, 50) }, hs[6] = { pb->h, pr->h, 16, 5, 6, 6 };
            for (UWORD i = 0; i < 6; i++) { if (ys[i] + hs[i] > nl) nl = ys[i] + hs[i]; if (ys[i] < nh) nh = ys[i]; }
            was_high = t ? old_high : nh;
            low = nl > old_low ? nl : old_low; high = nh < old_high ? nh : old_high; if (!t) { low = nl; high = nh; } old_low = nl; old_high = nh;
            if (low > 239 || wy != s->y) low = 239; if (high < 0) high = 0;
            job(J_WAIT); while (fields == last_flip) {}
            while (fields == (UWORD)(last_flip + 1) && beam() < (UWORD)(low + TOP + 1)) {}
            hw.cop1lc = (ULONG)l->mem;
        }
        UWORD burst = timer();
        shown_from = last_flip; spare_lines = 999;
        job(J_ERASE); erase_all(s); wait_blit(); if (!safe) check_beam(was_high);
        job(J_SCENERY); scroll_to(s, wx, wy, cfg.screen == SCREEN_ONE ? 0 : &master, !safe); wait_blit();
        job(J_DRAW);
        for (UWORD pass = 0; pass < 2; pass++) {                 // one screen draws the small, high things first, because the beam reaches them first
            if (pass == !safe) {
                const struct Pose *pb = &beast.pose[beast.use], *pr = &brother.pose[brother.use];
                draw_figure(s, pb, b.x, b.y, beast.save); if (!safe) check_beam(b.y + pb->y - v.y);
                draw_figure(s, pr, r.x, r.y, brother.save); if (!safe) check_beam(r.y + pr->y - v.y);
                if (!FEED && r.frame != 9) { draw_figure(s, &flame[(t >> 1) & 3], r.x + tx, ty, small_save[3]); if (!safe) check_beam(ty - 12 - v.y); }
            } else {
                draw_figure(s, &arrow, v.x + 40 + t * 10 % 240, v.y + 130, small_save[0]);
                for (UWORD i = 0; i < 2; i++) draw_figure(s, &stone, v.x + 90 + (UWORD)q[i] * 6 % 140, v.y + 150 - hop(q[i], 24, 24, 50), small_save[1 + i]);
                if (!safe) check_beam(high);
            }
        }
        wait_blit();
        if (safe) { job(J_COPPER); patch_list(l, s, &v, hx, hy); wait_blit(); hw.cop1lc = (ULONG)l->mem; }
        job(J_WAIT);
        if (!safe) {                                             // did the drawing finish before the beam came back to the figures?
            UWORD d = timer() - burst; if (d > stats.burst_max) stats.burst_max = d;
            if (t > 2) { if (spare_lines < stats.burst_slack || t == 3) stats.burst_slack = spare_lines; if (spare_lines < 0) stats.burst_late++; }
        }
        UWORD work = timer() - start, f = fields; if (!safe) work = 23890;   // the single-screen versions wait on purpose
        if (!safe) { ULONG w = 0; for (UWORD j = 0; j < J_WAIT; j++) w += acc[j]; work = w; }
        UWORD late = safe ? (UWORD)(f - last_flip) >= 2 : (UWORD)(f - last_flip) > 2;
        UWORD goal = last_flip + 2; if (late && safe) goal = f + 1; if (late && !safe) goal = f;
        while ((WORD)(fields - goal) < 0) {}
        job(J_WAIT);
        if (t > 2) {                                             // the first updates include start-up work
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
