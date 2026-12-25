// What is shown before a stage: the title and the credits in turn, then a hint while the stage loads. tools/hints.py makes the hints and the credits.
// They come first on the disk, and load while the title is already there. Then the disk stops until fire is pressed.
struct Part { UWORD pic; WORD x, y; };
struct Step { UWORD time; struct Part part[2]; };
struct Hint { UWORD steps, edge; ULONG empty; char words[]; };
struct Picture { UWORD sprites, h; UBYTE data[]; };
enum { HINT_AT = 0x7200, PACKED_AT = (HINT_AT + HINT_BYTES + 511) & ~511, HINT_LIST = 0x2a00 };   // chip memory that setup() will use later. The packed files go from PACKED_AT on: these first, then the stage
#define hint ((struct Hint *)HINT_AT)
static UBYTE *const packed = (UBYTE *)PACKED_AT;
static struct { UWORD on, left; const struct Step *at; } showing;

static UWORD fire_pressed(UWORD afresh);                      // see "input" in main.c
static void wipe(void) { memset(page, 0, 9600); }                // clear_page() would take the copper's list too

// ---- the hint: she and what flies at her, or from her, are sprites, placed in the vertical blank ----
static UWORD *put_sprite(UWORD *c, const UBYTE *s) { c[1] = (ULONG)s >> 16; c[3] = (ULONG)s; return c + 4; }
static SMALL void hint_tick(void) {
    if (--showing.left) return;
    const struct Step *s = showing.at; if (!s->time) s = (const struct Step *)((UBYTE *)hint + hint->steps);
    showing.at = s + 1; showing.left = s->time; UWORD *c = (UWORD *)HINT_LIST + 2;                        // after the first wait
    for (const struct Part *p = s->part; p != s->part + 2; p++) if (p->pic) {
        struct Picture *q = (struct Picture *)((UBYTE *)hint + p->pic); UBYTE *d = q->data; UWORD y = p->y + TOP, e = y + q->h, x = p->x + 0x81;
        for (UWORD i = 0; i < q->sprites; i++, d += q->h * 4 + 8) {
            ((UWORD *)d)[0] = y << 8 | x >> 1; ((UWORD *)d)[1] = e << 8 | 0x80 | (y >> 8) << 2 | (e >> 8) << 1 | (x & 1); c = put_sprite(c, d); if (i & 1) x += 16;
        }
    }
    while (c != (UWORD *)HINT_LIST + 2 + 32) c = put_sprite(c, (UBYTE *)&hint->empty);
}
static SMALL void words(UWORD down, UWORD pitch, const char *s) {             // several lines of them, each centred
    for (page_at = down; ; page_at += pitch) {
        UWORD n = 0; while (s[n] && s[n] != '\n') n++;
        for (UWORD i = 0; i < n; i++) { char one[2] = { s[i], 0 }; put((40 - n) / 2 + i, one); }
        if (n & 1) for (UWORD y = 0; y < 8; y++) for (UWORD x = 39, q = (page_at + y) * 40; x; x--) page[q + x] = page[q + x] >> 4 | page[q + x - 1] << 4;      // half a letter to the right
        s += n; if (!*s++) return;
    }
}
static const char press_fire[] = "Press fire to start";
static SMALL void show_hint(void) {
    static const UWORD earth[5] = { 0x859, 0x547, 0x436, 0x325, 0x224 };                                     // it fades out downwards
    hw.dmacon = 0x7fff; wipe(); words(48, 14, hint->words);
    for (UWORD y = SURFACE, w = hint->edge ? hint->edge >> 3 : 40; y < SURFACE + 24; y++) memset(page + y * 40, 0xff, w);
    UWORD *c = (UWORD *)HINT_LIST; *c++ = 0x0c01; *c++ = 0xfffe;                                         // hint_tick() has changed the next ones by then
    for (UWORD i = 0; i < 16; i++) { *c++ = 0x120 + i * 2; *c++ = 0; }
    *c++ = 0x0e0; *c++ = 0; *c++ = 0x0e2; *c++ = 0x400;
    for (UWORD i = 0; i < 6; i++) { *c++ = (TOP + SURFACE + (i ? i * 5 - 1 : 0)) << 8 | 1; *c++ = 0xfffe; *c++ = 0x182; *c++ = i < 5 ? earth[i] : 0xeed; }
    *c++ = 0xffff; *c++ = 0xfffe;
    show_page(); hw.bplcon2 = 0x24; for (UWORD i = 0; i < 15; i++) hw.color[i + 17] = pal_hero[i];
    showing.at = (const struct Step *)((UBYTE *)hint + hint->steps); showing.left = 1; hint_tick(); showing.on = 1;
    hw.cop1lc = HINT_LIST; while (beam() < 240) {} hw.dmacon = DMAF_SETCLR | DMAF_SPRITE;
}

// ---- the title ----
static void twice(UWORD down, UWORD col, const char *s) {          // twice the size
    for (; *s; s++, col += 2) for (UWORD y = 0; y < 16; y++) { UWORD b = font_bin[((UBYTE)*s - 32) * 8 + (y >> 1)], w = 0; for (UWORD i = 0; i < 8; i++) w = w << 2 | (b & 0x80 ? 3 : 0), b <<= 1; page[(down + y) * 40 + col] = w >> 8; page[(down + y) * 40 + col + 1] = w; }
}
static SMALL void title(void) {
    wipe(); twice(72, 13, "UMBRAGE"); twice(96, 8, "OF THE BEAST"); words(168, 0, press_fire); asked = 0;
}
static UWORD spinning;                                         // the disk's motor
static SMALL UWORD front_pages(void) {                         // until fire is pressed. The title for 8 seconds, then the credits for 10. Gives a number that depends on when that was
    UWORD credits = 0, since = fields; fire_pressed(1);
    while (!fire_pressed(0)) {
        if (disk.busy) continue;
        if (spinning) { disk_off(); spinning = 0; unpack(packed + AT_CREDITS, (UBYTE *)HINT_AT); }
        if ((UWORD)(fields - since) < (credits ? 600 : 480)) continue;
        since = fields; credits ^= 1; if (credits) { wipe(); words(100, 14, (char *)HINT_AT); asked = 0; } else title();
    }
    UWORD chance = timer() >> 1; wipe(); asked = 0; return chance;
}
