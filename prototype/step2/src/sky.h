// The village's sky: smoke that rises, sways and stretches, a tower that grows, and embers. The colours are from art/village/village.py.
// Above line SPLIT both planes of the back layer show the same picture, which is one bitplane of smoke. Below it they show the houses.
// The copper moves the smoke line by line, and nothing is redrawn. Every line has a modulo, so a line of the picture can come twice, or be left out: that stretches it, and also takes it back to the start of its loop.
// The words that set a back colour do so on even lines, and on odd ones they scroll the back layer. When that passes 16 pixels, the modulo moves the line by a word.
// Line SPLIT - 2 is empty, and uses that word to move the second plane to the houses. From the next line on, those are scrolled into place.
enum { SMOKE_LINES = SPLIT - 2, LOOP = 64, SWAYS = LOOP + SMOKE_LINES / 2 + 1, STEPS = LOOP + SMOKE_LINES, SMOKE_MOD = SMOKE_ROW - 42 };
static UWORD risen, sway_at, stretch_at, stretch_time;                       // the line of the smoke's picture that is at the top, and where the two waves are
static UBYTE sway_bytes[SWAYS]; static UWORD *step_words; static struct { UBYTE n, at[8]; BYTE by[8]; } carry[16];   // for each of 16 places: the pairs of lines after which the scroll passes a word
// The smoke itself is made here, and never comes twice. Its picture is a ring of SMOKE_ROWS lines. It moves up a line every 4 updates, and then a new line starts at the bottom.
// Each plume winds like two waves, one twice as fast, whose speeds keep changing. So does its width, and its two edges are rough. A line of it is 64 pixels, worked out once.
// It starts as a thin wisp, and after a while it thins out again. Later on, another starts somewhere else.
// Its pixels appear a few at a time while it rises through AGES lines, so the smoke gets thicker out of nothing and isn't cut off anywhere. How high up that starts is different for each plume.
enum { PLUMES = 4, AGES = 24, LATEST = 12, KEPT = 64, WISP = 64 };
struct Plume { UBYTE size, late, word; BYTE rough[2]; WORD age, life, rest; UWORD at[4], by[4]; ULONG kept[KEPT][2]; };
static struct Plume plume[PLUMES]; static ULONG edge[65][2], appear[AGES][16]; static UWORD smoke_seed, smoke_turn, smoke_row;   // smoke_row counts the lines that have been started
INLINE ULONG smoke_rnd(void) { UWORD s = smoke_seed; s ^= s << 7; s ^= s >> 9; s ^= s << 8; ULONG a = s; s ^= s << 7; s ^= s >> 9; s ^= s << 8; smoke_seed = s; return a << 16 | s; }
INLINE const ULONG *edge_at(WORD x) { return edge[x < 0 ? 0 : x > 64 ? 64 : x]; }
static SMALL void plume_start(struct Plume *p) {
    ULONG g = smoke_rnd(); p->size = 6 + (g & 7); { UWORD up = g >> 3 & 31; p->late = up * up * LATEST >> 10; }   // most of them start low down
    p->life = 250 + (g >> 8 & 1023); p->age = 0; p->rest = AGES + LATEST + 4 + (g >> 17 & 255);   // about one in 900 lines runs out, for each of the four, so there is mostly one or none on its way up
    for (UWORD i = 0; i < 4; i++) { p->at[i] = smoke_rnd(); p->by[i] = 0; }
    for (UWORD tries = 12; tries; tries--) {                  // they may overlap, but not come out of the same fire
        WORD at = (smoke_rnd() >> 9 & 127) * 20 >> 7; if (at == 19) at = 20; UWORD ok = 1; p->word = at;
        for (struct Plume *q = plume; q != plume + PLUMES; q++) if (q != p && q->life) { WORD far = at - q->word; if (far < 0) far = -far; if (far > 12) far = 24 - far; if (far < 2) ok = 0; }
        if (ok) break;
    }
}
INLINE void plume_span(ULONG *to, WORD l, WORD r, ULONG f, ULONG g) { if (l < r) { const ULONG *m = edge_at(l), *n = edge_at(r); to[0] |= m[0] & ~n[0] & f; to[1] |= m[1] & ~n[1] & g; } }
static void plume_line(struct Plume *p) {                      // the next line of a plume
    ULONG *k = p->kept[smoke_row & (KEPT - 1)]; k[0] = k[1] = 0; if (++p->age >= p->life) { if (p->age >= p->life + p->rest) plume_start(p); return; }
    ULONG g = smoke_rnd(); UWORD i = g & 3;
    static const UWORD usual[4] = { 480, 1000, 1150, 2100 }; p->by[i] = usual[i] + (WORD)(((WORD)(g >> 2 & 255) - 128) * (i & 1 ? 5 : 3));
    WORD wave[4]; for (i = 0; i < 4; i++) wave[i] = smoke_sine[(p->at[i] += p->by[i]) >> 10];
    WORD x = 32 + ((wave[0] * 10 + wave[1] * 5) >> 7), left = p->life - p->age, w = p->size * (WORD)(256 + wave[2] + (wave[3] >> 1)) >> 6;   // eighths of a pixel
    if (p->age < WISP) w = w * p->age >> 6; if (left < WISP) w = w * left >> 6;
    for (i = 0; i < 2; i++) { WORD e = p->rough[i] + (WORD)(g >> 10 & 15) - 7 + (g >> 18 & 1); g >>= 4; e -= e >> 3; p->rough[i] = e; }
    WORD l = x - ((w + (w * p->rough[0] >> 5)) >> 3), r = x + ((w + (w * p->rough[1] >> 5)) >> 3); g = smoke_rnd(); ULONG h = smoke_rnd();
    plume_span(k, l - 5, r + 5, g & h & h >> 5, g & ~h & g >> 7); plume_span(k, l - 2, r + 2, g, h); plume_span(k, l, r, 0xffffffff, 0xffffffff);
}
static void smoke_step(void) {
    UWORD turn = smoke_turn++ & (PLUMES - 1), bottom = risen + SMOKE_LINES; if (bottom >= SMOKE_ROWS) bottom -= SMOKE_ROWS;   // the line below the lowest one that can be seen
    if (!turn) { smoke_row++; if (++risen == SMOKE_ROWS) risen = 0; if (++bottom == SMOKE_ROWS) bottom = 0; ULONG *c = (ULONG *)(CHIP_SMOKE + muluw(bottom, SMOKE_ROW)); for (UWORD i = SMOKE_ROW / 4; i; i--) *c++ = 0; }
    struct Plume *p = plume + turn; plume_line(p);
    WORD at = bottom - 1 - p->late; if (at < 0) at += SMOKE_ROWS; UBYTE *c = CHIP_SMOKE + muluw(at, SMOKE_ROW) + 4 + p->word * 2; UWORD n = smoke_row - p->late; UBYTE *low = CHIP_SMOKE; UWORD far = p->word > 18;   // a line of the picture is 2 words, then 384 pixels, then the same again. The 2 words are the end of the 384
    for (const ULONG *t = appear[0]; t < appear[AGES]; t += 48) {   // every third line: the others have their turn when it has moved up
        n--; const ULONG *k = p->kept[n & (KEPT - 1)]; ULONG m = t[n & 15], a = k[0] & m, b = k[1] & m;
        if (a) { a |= *(ULONG *)c; *(ULONG *)c = a; *(ULONG *)(c + 48) = a; } if (b) { b |= *(ULONG *)(c + 4); *(ULONG *)(c + 4) = b; *(ULONG *)(c + 52) = b; if (far) *(ULONG *)(c - 44) = b; }
        n -= 2; c -= SMOKE_ROW * 3; if (c < low) c += SMOKE_BYTES;
    }
}
static SMALL void smoke_setup(void) {
    step_words = chip(STEPS * 2);
    for (UWORD i = 0; i < SWAYS; i++) sway_bytes[i] = smoke_sway[i & 63] << 4;
    for (UWORD d = 0; d < 16; d++) { carry[d].n = 0; for (UWORD i = 0; i < LOOP; i++) { WORD by = ((d + smoke_sway[(i + 1) & 63]) >> 4) - ((d + smoke_sway[i]) >> 4); if (by) { if (carry[d].n == 8) stats.fault |= 64; else { carry[d].at[carry[d].n] = i; carry[d].by[carry[d].n++] = by * 2; } } } }
    for (UWORD i = 0; i < STEPS; i++) step_words[i] = SMOKE_MOD + (smoke_stretch[(i + 1) & 63] - smoke_stretch[i & 63]) * SMOKE_ROW;
    for (UWORD i = 0; i <= 64; i++) { edge[i][0] = i < 32 ? 0xffffffff >> i : 0; edge[i][1] = i <= 32 ? 0xffffffff : i < 64 ? 0xffffffff >> (i - 32) : 0; }
    smoke_seed = 0x3b1d;
    memset(appear, 0, sizeof appear); for (UWORD y = 0; y < 16; y++) for (ULONG bit = 1; bit; bit <<= 1) { ULONG g = smoke_rnd() ^ smoke_rnd() >> 7, a = ((g >> 21 ^ g >> 3) & 31) * (AGES - 2) >> 5, b = ((g >> 26 ^ g >> 12) & 31) * (AGES - 2) >> 5; if (b < a) a = b; for (; a < AGES; a++) appear[a][y] |= bit; }   // more of them early on
    memset(plume, 0, sizeof plume); for (UWORD i = 0; i < PLUMES; i++) { plume_start(plume + i); plume[i].age = !i ? plume[i].life - 200 : i < 3 ? muluw(plume[i].life, smoke_rnd() & 127) >> 8 : plume[i].life; }
    risen = smoke_turn = smoke_row = 0; for (UWORD i = 0; i < SMOKE_ROWS * PLUMES; i++) smoke_step();
}
// The valley and the houses behind the street. The picture is as long as the stage, and packed. The bitplanes only hold the columns in view and one more on each side.
// They are never moved: a line is STRIP_ROW bytes long, and further on in the stage the picture simply starts later in memory. Then a new column on the right takes the place of the one that has just gone out on the left, a line further down. So one word is drawn for each line and plane, every 64 pixels that she runs.
enum { STRIP_ROW = 46, STRIP_LINE = STRIP_ROW * 3, STRIP_HAS = STRIP_ROW / 2, STRIP_FROM = 8, STRIP_LEFT = 12, STRIP_MOST = 132 };   // the column at the start of memory, the first one of the picture, and the furthest one there is room for
static WORD strip_lo, strip_new; static UWORD strip_plane, strip_there;   // the first column that is there, the one being drawn, and how many of its planes are
static void strip_draw(WORD c, UWORD p) {
    WORD q = c - STRIP_LEFT; if (q < 0) q = 0; while (q >= STRIP_COLS) q -= STRIP_COLS;
    const UWORD *s = strip + strip_at[q * 3 + p]; UBYTE *d = back_chip + p * STRIP_ROW + (c - STRIP_FROM) * 2, *e = d + STRIP_ROWS * STRIP_LINE;
    while (d < e) { WORD n = *s++; if (n < 0) { n &= 0x7fff; UWORD v = *s++; do { *(UWORD *)d = v; d += STRIP_LINE; } while (--n); } else do { *(UWORD *)d = *s++; d += STRIP_LINE; } while (--n); }
}
static void strip_follow(WORD back_x) {                        // one plane of one column in each update
    WORD lo = ((back_x + 15) >> 4) - 2; if (lo < STRIP_FROM) lo = STRIP_FROM; if (lo > STRIP_MOST - STRIP_HAS) lo = STRIP_MOST - STRIP_HAS;
    if (!strip_there || lo > strip_lo + 2 || lo < strip_lo - 2) { strip_there = 1; strip_lo = lo; strip_plane = 0; for (WORD c = lo; c < lo + STRIP_HAS; c++) for (UWORD p = 0; p < 3; p++) strip_draw(c, p); return; }
    if (!strip_plane) { if (lo == strip_lo) return; strip_new = lo > strip_lo ? strip_lo + STRIP_HAS : strip_lo - 1; }
    strip_draw(strip_new, strip_plane); if (++strip_plane == 3) { strip_plane = 0; strip_lo += strip_new > strip_lo ? 1 : -1; }
}
INLINE UWORD *back_slot(struct CopList *l, UWORD y) { return line_at(l, y) + 4; }
INLINE UWORD *step_slot(struct CopList *l, UWORD y) { return line_at(l, y) + (y < B_AT ? 17 : 25); }
INLINE const UWORD *steps_in(UWORD *d, const UWORD *s, UWORD n, UWORD size) { do { d[0] = *s++; d[size] = *s++; d[size * 2] = *s++; d[size * 3] = *s++; d += size * 4; } while (--n); return s; }
// The scroll of the back layer is the high half of the low byte, so adding to it goes round by itself
INLINE const UBYTE *sways_in(UBYTE *d, const UBYTE *s, UWORD n, UWORD size, UBYTE add) {
#define SWAY(i) a = *s++; a += add; d[size * 2 * i] = a;
    UBYTE a; for (; n >= 4; n -= 4, d += size * 16) { SWAY(0) SWAY(1) SWAY(2) SWAY(3) SWAY(4) SWAY(5) SWAY(6) SWAY(7) } for (; n; n--, d += size * 4) { SWAY(0) SWAY(1) } return s;
}
static void patch_back(struct CopList *l, const struct View *v) {
    WORD at = ((v->back_x + 15) >> 4) - 1, bw = at; while (bw >= BACK_W / 16) bw -= BACK_W / 16; UWORD front = -v->x & 15, d = -v->back_x & 15; UBYTE add = d << 4 | front;
    UWORD *t = line_at(l, TALL_AT), *b = line_at(l, B_AT); struct Moved *m = l->steps;
    while (m != l->moves) { m--; *m->at = m->was; }              // the modulos: first as they were without the changes below
    if (l->stretch != stretch_at) {
        const UWORD *s = step_words + stretch_at; l->stretch = stretch_at; s = steps_in(l->lines + 17, s, TALL_AT / 4, BLOCK); s = steps_in(t + 17, s, (B_AT - TALL_AT) / 4, BLOCK_T); s = steps_in(b + 25, s, (SMOKE_LINES - B_AT) / 4, BLOCK_C); { UWORD *d = b + 25 + (SMOKE_LINES - B_AT - 2) * BLOCK_C; d[0] = *s++; d[BLOCK_C] = *s; }
    }
    { const UBYTE *w = sway_bytes + sway_at; *l->scroll = (UBYTE)(*w++ + add);   // the scroll, on odd lines. The front layer's part of it is the same on all of them
      w = sways_in((UBYTE *)(l->lines + BLOCK + 5) + 1, w, TALL_AT / 4, BLOCK * 2, add); w = sways_in((UBYTE *)(t + BLOCK_T + 5) + 1, w, (B_AT - TALL_AT) / 4, BLOCK_T * 2, add); w = sways_in((UBYTE *)(b + BLOCK_C + 5) + 1, w, (SMOKE_LINES - B_AT) / 4, BLOCK_C * 2, add); ((UBYTE *)(b + (SMOKE_LINES - B_AT - 1) * BLOCK_C + 5))[1] = *w + add; }
    for (UWORD i = 0; i < carry[d].n; i++) { UWORD y = ((carry[d].at[i] - sway_at) & 63) * 2; for (; y < SMOKE_LINES; y += LOOP * 2) { UWORD *p = step_slot(l, y); m->at = p; m->was = *p; m++; *p -= carry[d].by[i]; } }
    // The lowest line is always the newest one, however much the lines above it are stretched
    WORD off = risen - smoke_stretch[(SMOKE_LINES + stretch_at) & 63], first = off + smoke_stretch[stretch_at]; if (first < 0) { first += SMOKE_ROWS; off += SMOKE_ROWS; } else if (first >= SMOKE_ROWS) { first -= SMOKE_ROWS; off -= SMOKE_ROWS; }
    WORD y = SMOKE_ROWS - off - AHEAD_MOST, end = off + SMOKE_LINES + smoke_stretch[(SMOKE_LINES + stretch_at) & 63]; if (y < 1) y = 1;
    while (y < SMOKE_LINES && off + y + smoke_stretch[(y + stretch_at) & 63] < SMOKE_ROWS) y++;     // the line where the ring starts again
    if (y < SMOKE_LINES) { UWORD *p = step_slot(l, y - 1); m->at = p; m->was = *p; m++; *p -= SMOKE_BYTES; end -= SMOKE_ROWS; }
    ULONG smoke = (ULONG)CHIP_SMOKE + 4 + bw * 2, houses = (ULONG)back_chip + muluw(v->back_y - ABOVE, STRIP_LINE) + (at - STRIP_FROM) * 2;
    { UWORD *p = step_slot(l, SMOKE_LINES - 1); m->at = p; m->was = *p; m++; *p += (UWORD)(houses - STRIP_LINE * 2 - (smoke + muluw(end, SMOKE_ROW) - ((d + smoke_sway[(sway_at + SMOKE_LINES / 2) & 63]) >> 4) * 2)); }   // to the houses, which can be in the next 64 KB: the modulo gets both planes there, and then the copper sets the low half of the address for the second one
    l->steps = m;
    smoke += muluw(first, SMOKE_ROW); smoke -= ((d + smoke_sway[sway_at]) >> 4) * 2; put_ptr(l->planes + 4, smoke); put_ptr(l->planes + 12, smoke);
    back_slot(l, SPLIT - 2)[1] = houses - STRIP_LINE * 2 + STRIP_ROW; put_ptr(l->planes + 20, houses + (SKY_LINES - SPLIT) * STRIP_LINE + STRIP_ROW * 2); back_slot(l, SPLIT - 1)[1] = add;
}
// The tower: the copper changes the colour of the sky three or four times in a row, which it can only do at some places, 8 or 12 pixels apart. It gets taller as she goes on, and once it gets wider.
// On the road up to it, it slides off to the right, 16 pixels at a time so that it keeps its shape, and then she comes to the foot of it. That is in the front layer.
enum { LOWEST = 122 - ABOVE, WIDER = 84 - ABOVE, SLIDES = 5, SLIDE_AT = (START + VILLAGE_LENGTH - 1) * 256 - 1080, SLIDE_BY = 160, PAST_EDGE = 0xd9, BRINK = 2 };   // LOWEST: its top line at the start. WIDER: where it gets wider. SLIDES: after how many steps it is gone. With one more the copper would still be busy when the next line starts, and that line's left end would be black. and where the first one is, and how far apart they are. BRINK: in this step there is no time to change back to the sky after the tower and then to the black border, so the tower goes a little further, up to the edge of the picture. PAST_EDGE: what the copper does from here on can't be seen
static SMALL void tower_line(struct CopList *l, UWORD y, UWORD on) {
    UWORD *c = line_at(l, y) + (y < B_AT ? 18 : 26), sky = sky_table[y]; const UWORD *q = tower_table + (y - TALL_AT) * 2; UBYTE *at = (UBYTE *)c + 1; c += 3;
    if (!on || l->slid >= SLIDES) { *at = 1; c[0] = c[2] = c[4] = c[6] = sky; return; }
    UWORD x = 0x3c + (l->wide ? 120 : 122) + 1 + l->slid * 8 + (l->slid == BRINK ? 4 : 0); *at = x; c[0] = q[0]; if (l->wide) { c[2] = q[0]; c[4] = q[1]; } else { c[2] = q[1]; c[4] = sky; } c[6] = l->slid == BRINK ? q[1] : sky;
    for (UWORD i = 0; i < 4; i++) if (x + i * 4 >= PAST_EDGE) c[i * 2] = 0;   // or it would show in the border
}
static void tower_again(struct CopList *l) {                    // all of its lines at once, as quickly as that can be done
    if (l->slid >= SLIDES) { for (UWORD n = 0; n < 24 && l->tall < TOWER_FOOT; n++) tower_line(l, l->tall++, 0); return; }
    UWORD v[4], x = 0x3c + (l->wide ? 120 : 122) + 1 + l->slid * 8 + (l->slid == BRINK ? 4 : 0), y = l->tall; const UWORD *q = tower_table + (y - TALL_AT) * 2, *sky = sky_table + y;
    UWORD i = x + 4 >= PAST_EDGE ? 0 : l->wide ? 2 : 3, j = x + 8 >= PAST_EDGE ? 0 : l->wide ? 3 : 1, k = x + 12 >= PAST_EDGE ? 0 : l->slid == BRINK ? 3 : 1; v[0] = 0; UBYTE *c = (UBYTE *)(line_at(l, y) + (y < B_AT ? 18 : 26));
    for (; y < TOWER_FOOT; y++) { if (y == B_AT) c = (UBYTE *)(line_at(l, y) + 26); v[1] = *sky++; v[2] = *q++; v[3] = *q++; c[1] = x; *(UWORD *)(c + 6) = v[2]; *(UWORD *)(c + 10) = v[i]; *(UWORD *)(c + 14) = v[j]; *(UWORD *)(c + 18) = v[k]; c += y < B_AT ? BLOCK_T * 2 : BLOCK_C * 2; }
}
static SMALL void tower(struct CopList *l, WORD x) {
    UWORD top = LOWEST - (UWORD)(((ULONG)(UWORD)x * (LOWEST - TALL_AT)) >> 8) / VILLAGE_LENGTH, wide = top < WIDER, slid = x < SLIDE_AT ? 0 : (UWORD)(x - SLIDE_AT) / SLIDE_BY + 1; if (top < TALL_AT || top > LOWEST) top = TALL_AT; if (slid > SLIDES) slid = SLIDES;
    if (slid >= SLIDES) top = TOWER_FOOT; if (wide != l->wide || slid != l->slid || (slid >= SLIDES && l->tall < TOWER_FOOT)) { l->wide = wide; l->slid = slid; tower_again(l); if (slid >= SLIDES) return; }   // once it is out of the picture, it is taken away 24 lines at a time
    for (UWORD n = 0; l->tall > top && (!slid || n < 12); n++) tower_line(l, --l->tall, 1); while (l->tall < top) tower_line(l, l->tall++, 0);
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
static void sky_step(UWORD t, UWORD over, UWORD busy) { if (!(t & (busy ? 3 : over))) smoke_step(); sway_at = t * 3 >> 3 & 63; /* the stretching waits while the figures are on top of each other, as then there is the least time. After a long update the smoke rises more slowly as well */ if (!over && !busy) stretch_at = ++stretch_time >> 2 & 63; }
static void embers_undo(struct CopList *l) {
    const struct Lit *q = l->lit, *e = l->lits; l->lits = l->lit; if (l->own) { *(ULONG *)l->own = OFF; l->own = 0; }
    for (; q != e; q++) { UBYTE *p = q->at; UWORD s = q->stride; *(ULONG *)p = OFF; p += s; if (s == BLOCK_C * 2) { *(UWORD *)(p + 6) = 0; *(UWORD *)(p + 10) = 0; } else { *(ULONG *)p = OFF; *(ULONG *)(p + s) = OFF; } }
}
INLINE struct Lit *embers_of(struct Lit *q, UBYTE *lines, UWORD low, UWORD red, const UWORD k) {
    struct Rise *e = rise[k]; const BYTE *way = drift[k]; UWORD up = k ? 1 : cfg.tick & 1; const ULONG place = k ? 0x1780000 : 0x1700000, pixel = k ? 0x17c0000 : 0x1740000;
    for (UWORD n = EMBERS * 8; n; n -= 8, e++) {
        UWORD y = e->y - up; if (y < EMBER_TOP) { y += EMBER_RUN; e->x = ember_x(); } e->y = y; if (y >= low || !((y + n) & 28) || y - 1 == red) continue;   // it gutters now and then
        UWORD x = e->x + way[y]; if (x < 128 || x > 443) continue; UWORD bit = k ? 0xc000 : 0x8000; if (x & 1) bit >>= 1;   // the faster ones are nearer, and 2 pixels wide
        ULONG at = place | x >> 1;
        if (y >= B_AT + 1) {
            UBYTE *p = lines + slot_at[y - 1] + k * 12; *(ULONG *)p = at; q->at = p; q->stride = BLOCK_C * 2; q++; p += BLOCK_C * 2 + 10; *(UWORD *)p = bit; continue;
        }
        UWORD s = BLOCK * 2; if (y >= TALL_AT - 1) { if (y <= TALL_AT || y >= B_AT - 1) continue; s = BLOCK_T * 2; }
        UBYTE *p = lines + line_off[y - 1] + 16 + k * 4; q->at = p; q->stride = s; q++; *(ULONG *)p = at; p += s; *(ULONG *)p = pixel | bit; p += s; *(ULONG *)p = pixel;
    }
    return q;
}
static void embers_draw(struct CopList *l) {
    // Their red is in the colour that the torch and the heroine's hair have as orange. The copper changes it back before the first of those
    UWORD low = l->sw - 1, red = l->sw, her_top = (l == list ? list[1] : list[0]).sprpos[1] >> 8; if (low > SKY_LINES - 2) low = SKY_LINES - 2; UBYTE *lines = (UBYTE *)l->lines;
    if (her_top) { her_top = her_top > TOP + B_AT + JUMPS ? her_top - TOP - JUMPS : B_AT; if (her_top < red) red = her_top; } if (red > SKY_LINES - 2) red = SKY_LINES - 2;
    l->own = slots(l, red); l->own[0] = 0x1ba; l->own[1] = pal_hero[12];
    l->lits = embers_of(embers_of(l->lits, lines, low, red, 0), lines, low, 0xffff, 1);
}
