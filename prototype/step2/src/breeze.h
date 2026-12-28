// Leaves that stir as gusts go by, a candle that flickers, and grass that leans away from her feet. Leaves are tiles, swapped for others in the map and on the screen. Grass is drawn again in another pose.
// It is done while the processor would only be waiting for the beam, a column at a time, so it doesn't make an update late: what doesn't fit waits for the next.
enum { AT_ONCE = 11, STIR_LINES = 20, GUST = 128, GUST_LENGTH = 26, NEAR = 26 };   // at most this many columns in an update, each when there are this many lines to spare. A gust every 128 updates
static struct Rect before[8]; static UWORD before_n;            // where things were in the last picture. They may still be on the screen, waiting to be erased
static UWORD breeze_col;
static const UBYTE flicker[32] = { 0, 0, 1, 0, 0, 2, 0, 0, 0, 1, 0, 3, 2, 0, 0, 0, 0, 1, 2, 0, 0, 0, 0, 3, 0, 1, 0, 0, 2, 3, 0, 0 };   // the candle in the shrine. Each lasts 4 updates
static const UBYTE gust_pose[GUST_LENGTH] = { 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1, 1, 2, 2, 1, 1, 1 };
INLINE UWORD in_box(WORD x, WORD y, WORD tall, WORD bx, WORD by, WORD w, WORD h) { return x >= bx && x < bx + w && y + tall > by && y < by + h; }
static UWORD covered(const struct Layer *l, WORD x, WORD y, WORD tall) {     // part of a figure's clean patch, or under something small: leave it alone, or the figure would lose a piece
    for (UWORD i = 0; i < 2; i++) { const struct Patch *p = &behind[i]; if (in_box(x, y, tall, p->x, p->y, p->w, p->h)) return 1; }
    for (const struct Rect *r = l->rect, *e = r + l->rects; r != e; r++) if (in_box(x, y, tall, r->x, r->y, r->w, r->h)) return 1;
    for (const struct Rect *r = before, *e = r + before_n; r != e; r++) if (in_box(x, y, tall, r->x, r->y, r->w, r->h)) return 1;
    return 0;
}
// Brambles that have been cut look different at once, and so do gates and lamps. Where a figure stands in front, its clean patch is all that has to change, as that is drawn with it every time.
static void mend_part(struct Layer *l, WORD x, WORD y, WORD h, const struct Rect *r) {
    for (const struct Rect *e = l->rect + l->rects; r != e; r++) if (in_box(x, y, h, r->x, r->y, r->w, r->h)) {
        WORD low = r->y + r->h; if (y < r->y) mend_part(l, x, y, r->y - y, r + 1); if (y + h > low) mend_part(l, x, low, y + h - low, r + 1); return;
    }
    column(spot(l, x, y - l->y), l->split - (y - l->y), LINE, TOTAL, x, y, h);
}
static UWORD mended;                                             // a clean patch has changed, so its figure has to be drawn again
static void mend_scenery(struct Layer *l) {                     // one column. Only when everything else has been drawn
    static UWORD turn; struct Mend *m = mends; for (UWORD i = 0; i < 4 && !m->bits; i++) m = &mends[++turn & 3];
    if (!m->bits) m = mends; if (!m->bits) { mending = 0; return; }
    static UWORD n; do n = n + 1 & 15; while (!(m->bits >> n & 1)); WORD x = m->x + n; if (x < ring_x || x >= ring_x + RING) { m->bits &= ~(1 << n); return; }
    WORD y = m->y; UWORD h = m->h, again = 0; if (h) changes(x); else { UWORD i = x & (RING - 1), g = lawn[i]; h = grass_kinds[(g & 255) - 1].h; y = g >> 8; lean[i] = thorn[(UWORD)x >> 4 & (SLOTS - 1)]; }
    for (UWORD j = 0; j < 2; j++) { struct Patch *p = &behind[j]; if (x >= p->x && x < p->x + (WORD)p->w) { patch_column(p, x); mended = 1; } }
    if (x >= l->x && x < l->x + COLS && x < stale_x) {
        for (const struct Rect *r = l->rect, *e = r + l->rects; r != e; r++) if (!r->who && in_box(x, y, h, r->x, r->y, r->w, r->h)) again = 1;   // something small has saved what was there, and will put it back: so again next time
        mend_part(l, x, y, h, l->rect);
    }
    if (!again) m->bits &= ~(1 << n); else turn++;
}
static void breeze(struct Layer *l, const struct View *v, UWORD t, UWORD usual) {
    if (++breeze_col >= COLS) breeze_col = 0;
    WORD x = l->x + breeze_col; if (x < 0 || x >= stale_x || (!usual && breeze_col >= COLS - 2)) return;   // not usual: the hidden column on the right is about to be mended
    UWORD q = (section_at((UWORD)x >> 4) << 4) + (x & 15); const struct Move *m = tile_moves + move_first[q], *end = tile_moves + move_first[q + 1]; UWORD i = x & (RING - 1), g = lawn[i]; if (m == end && !g) return;
    UWORD gust = (UWORD)(t - x * 2) & (GUST - 1), wind = gust < GUST_LENGTH ? gust_pose[gust] : 0; UWORD *leaves = ring + muluw(i, MAP_ROWS);
    if (m != end) tile_setup();
    for (; m != end; m++) {
        if (m->why != BY_WIND) continue; if (works[(UWORD)x >> 4 & (SLOTS - 1)] & LAMP_DOWN) continue;   // in the village only lamps flicker
        UWORD pose = m->row < 9 && stage == FOREST ? wind : flicker[t >> 2 & 31]; WORD y = m->row << 4;   // only the candle is that low
        UWORD o = m->tile[pose] - window; if (leaves[m->row] == o || covered(l, x, y, 16)) continue;
        WORD b = beam(), line = y - v->y + TOP; if (b > line - 5 && b < line + 17) continue;   // the beam is there now
        leaves[m->row] = o; WORD left = l->split - (y - l->y); UBYTE *d = spot(l, x, y - l->y); const UBYTE *s = tiles + o;
        if (left > 0 && left < 16) { tile_part(d, s, left); tile_part(d + line_ofs[left] - TOTAL, s + left * 6, 16 - left); } else tile_part(d, s, 16);
    }
    if (!g || (g & 255) > BRAMBLE) return;
    const struct Kind *k = grass_kinds + (g & 255) - 1; WORD y = g >> 8, away = x * 16 + 8 - (WORD)(her.x >> 4), d = GROUND - (her.h >> 4) - y - k->up; UWORD pose = wind ? 1 : 0;
    if (away < NEAR && away > -NEAR && d > -8 && d < 4) pose = her.vx > 8 || her.vx < -8 ? (her.vx < 0 ? 2 : 3) : away < 0 ? 2 : 3;   // pushed aside by her
    if (k->at[pose] == k->at[lean[i]]) return;
    if (covered(l, x, y, k->h)) return;
    { WORD b = beam(), line = y - v->y + TOP; if (b > line - 5 && b < line + (WORD)k->h + 1) return; }
    lean[i] = pose; column(spot(l, x, y - l->y), l->split - (y - l->y), LINE, TOTAL, x, y, k->h);
}
