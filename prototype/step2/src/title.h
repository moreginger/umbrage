// What is shown before a stage: the title and the credits in turn, then a hint while the stage loads. tools/hints.py makes the hints and the credits.
// They come first on the disk, and load while the title is already there. Then the disk stops until fire is pressed.
struct Part { UWORD pic; WORD x, y; };
struct Step { UWORD time; struct Part part[2]; };
struct Hint { UWORD steps, edge; ULONG empty; char words[]; };
struct Picture { UWORD sprites, h; UBYTE data[]; };
enum { SAYS = 0xffff };                                         // in place of a step's time: the words change, for hints that take turns
enum { HINT_AT = 0x7200, PACKED_AT = (HINT_AT + HINT_BYTES + 511) & ~511, HINT_LIST = 0x2a00 };   // chip memory that setup() will use later. The packed files go from PACKED_AT on: these first, then the stage
#define hint ((struct Hint *)HINT_AT)
static UBYTE *const packed = (UBYTE *)PACKED_AT;
static struct { UWORD on, left; const struct Step *at; } showing;

static UWORD fire_pressed(UWORD afresh);                      // see "input" in main.c
static void wipe(void) { memset(page, 0, 9600); }                // clear_page() would take the copper's list too

// ---- the hint: she and what flies at her, or from her, are sprites, placed in the vertical blank ----
static UWORD *put_sprite(UWORD *c, const UBYTE *s) { c[1] = (ULONG)s >> 16; c[3] = (ULONG)s; return c + 4; }
static SMALL void words(UWORD down, UWORD pitch, const char *s);
static void hint_words(const char *s) { words(48, 14, s); }
static SMALL void hint_tick(void) {
    if (--showing.left) return;
    const struct Step *s = showing.at; if (!s->time) s = (const struct Step *)((UBYTE *)hint + hint->steps);
    if (s->time == SAYS) { UWORD at = page_at; memset(page + 48 * 40, 0, 22 * 40); hint_words((char *)hint + s->part[0].pic); page_at = at; if (!(++s)->time) s = (const struct Step *)((UBYTE *)hint + hint->steps); }   // the program may be writing somewhere else on the page just now
    showing.at = s + 1; showing.left = s->time; UWORD *c = (UWORD *)HINT_LIST + 2;                        // after the first wait
    for (const struct Part *p = s->part; p != s->part + 2; p++) if (p->pic) {
        struct Picture *q = (struct Picture *)((UBYTE *)hint + p->pic); UBYTE *d = q->data; UWORD y = p->y + PAGE_TOP, e = y + q->h, x = p->x + 0x81;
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
    hw.dmacon = 0x7fff; wipe(); hint_words(hint->words);
    for (UWORD y = SURFACE, w = hint->edge ? hint->edge >> 3 : 40; y < SURFACE + 24; y++) memset(page + y * 40, 0xff, w);
    UWORD *c = (UWORD *)HINT_LIST; *c++ = 0x0c01; *c++ = 0xfffe;                                         // hint_tick() has changed the next ones by then
    for (UWORD i = 0; i < 16; i++) { *c++ = 0x120 + i * 2; *c++ = 0; }
    *c++ = 0x0e0; *c++ = 0; *c++ = 0x0e2; *c++ = 0x400;
    for (UWORD i = 0; i < 6; i++) { *c++ = (PAGE_TOP + SURFACE + (i ? i * 5 - 1 : 0)) << 8 | 1; *c++ = 0xfffe; *c++ = 0x182; *c++ = i < 5 ? earth[i] : 0xeed; }
    *c++ = 0xffff; *c++ = 0xfffe;
    show_page(); hw.bplcon2 = 0x24; for (UWORD i = 0; i < 15; i++) hw.color[i + 17] = pal_hero[i];
    showing.at = (const struct Step *)((UBYTE *)hint + hint->steps); showing.left = 1; hint_tick(); showing.on = 1;
    hw.cop1lc = HINT_LIST; while (beam() < 240) {} hw.dmacon = DMAF_SETCLR | DMAF_SPRITE;
}

// ---- the title ----
static void twice(UWORD down, UWORD col, const char *s) {          // twice the size
    for (; *s; s++, col += 2) for (UWORD y = 0; y < 16; y++) { UWORD b = font_bin[((UBYTE)*s - 32) * 8 + (y >> 1)], w = 0; for (UWORD i = 0; i < 8; i++) w = w << 2 | (b & 0x80 ? 3 : 0), b <<= 1; page[(down + y) * 40 + col] = w >> 8; page[(down + y) * 40 + col + 1] = w; }
}
static UWORD spinning;                                         // the disk's motor
// The picture is 704x240 in high resolution, in two bitplanes. A third one has the words, and a fourth a dark edge round them, so that they can be read anywhere.
// Their colours start as the picture's own and change slowly, which fades them in. The words are drawn on the page, and each pixel there is two here.
enum { PICTURE_AT = 0x30000, PICTURE_ROW = 88, PLANE_BYTES = PICTURE_ROW * 240, WORDS_AT = PICTURE_AT + PLANE_BYTES * 2, EDGE_AT = WORDS_AT + PLANE_BYTES, PICTURE_WORK = EDGE_AT + PLANE_BYTES };   // chip memory
enum { WORDS_RED = 0xe43, WORDS_EDGE = 0x111, DIMMER = 20, WHOLE = 64, FIRST_WAIT = 130, NEXT_WAIT = 45, FADE_IN = 180, FADE_OUT = 60 };    // DIMMER: how much the picture fades behind the words, of 64. The times are in 1/60 s
_Static_assert(PACKED_AT + HINT_SECTORS * 512UL + PACKED_TITLE + 512 <= PICTURE_AT && PICTURE_WORK + PLANE_BYTES * 2 <= 0x54000, "no room for the title's picture");
static SMALL void load_picture(void) {
    const UBYTE *s = (UBYTE *)PICTURE_WORK; unpack(packed + HINT_SECTORS * 512UL, (UBYTE *)PICTURE_WORK);
    for (UWORD p = 0; p < 2; p++) for (UWORD x = 0; x < PICTURE_ROW; x++) s = down(s, (UBYTE *)PICTURE_AT + p * PLANE_BYTES + x, PICTURE_ROW, 240);
}
static SMALL void lay_words(void) {                            // from the page to the picture
    static const UBYTE wide[16] = { 0x00, 0x03, 0x0c, 0x0f, 0x30, 0x33, 0x3c, 0x3f, 0xc0, 0xc3, 0xcc, 0xcf, 0xf0, 0xf3, 0xfc, 0xff };
    memset((UBYTE *)WORDS_AT, 0, PLANE_BYTES * 2);
    const UBYTE *s = page; UBYTE *d = (UBYTE *)WORDS_AT + 4;
    for (UWORD y = 0; y < 240; y++, d += PICTURE_ROW - 80) for (UWORD x = 0; x < 40; x++, s++, d += 2) {
        ULONG b = *s; if (!b) continue;
        d[0] = wide[b >> 4]; d[1] = wide[b & 15]; b <<= 8; b |= b << 1 | b >> 1; b |= b << 1 | b >> 1;      // two pixels more on each side, which can reach the next letters
        UBYTE *e = d + PLANE_BYTES - PICTURE_ROW * 2 - 2; for (UWORD i = 0; i < 5; i++, e += PICTURE_ROW) { e[1] |= wide[b >> 16 & 15]; e[2] |= wide[b >> 12 & 15]; e[3] |= wide[b >> 8 & 15]; e[4] |= wide[b >> 4 & 15]; }
    }
}
static UWORD blend(UWORD a, UWORD b, UWORD t) {                   // t: how much of b, of 64
    UWORD c = 0; for (UWORD s = 0; s < 12; s += 4) c |= ((a >> s & 15) * (WHOLE - t) + (b >> s & 15) * t + 32) >> 6 << s; return c;
}
static SMALL void picture_colours(UWORD light, UWORD there) {   // light: how far the picture has come out of the dark. there: how far the words have
    static UWORD had = 0xffff; UWORD now = light << 8 | there, c[16]; if (now == had) return;
    had = now; for (UWORD i = 0; i < 16; i++) { UWORD p = pal_title[i & 3]; c[i] = blend(0, blend(p, i & 4 ? WORDS_RED : i & 8 ? WORDS_EDGE : blend(p, WORDS_EDGE, DIMMER), there), light); }
    for (UWORD f = fields; fields == f;) {}                      // above the picture
    for (UWORD i = 0; i < 16; i++) hw.color[i] = c[i];
}
static SMALL void show_picture(void) {
    UWORD *c = (UWORD *)HINT_LIST; for (UWORD i = 0; i < 4; i++) { ULONG a = PICTURE_AT + i * (ULONG)PLANE_BYTES; *c++ = 0x0e0 + i * 4; *c++ = a >> 16; *c++ = 0x0e2 + i * 4; *c++ = a; }
    *c++ = 0xffff; *c++ = 0xfffe; picture_colours(0, 0); for (UWORD f = fields; fields == f;) {}
    hw.cop1lc = HINT_LIST; hw.copjmp1 = 0; hw.bplcon0 = 0xc200; hw.bplcon1 = 0x77; hw.bplcon2 = 0; hw.bpl1mod = 0; hw.bpl2mod = 0;
    hw.ddfstrt = 0x30; hw.ddfstop = 0xd8; hw.diwstrt = PAGE_TOP << 8 | 0x70; hw.diwstop = ((PAGE_TOP + 240) & 255) << 8 | 0xd0;      // BPLCON1 moves it 14 pixels to the right, to the middle
}
static SMALL void title(void) { wipe(); twice(22, 13, "UMBRAGE"); twice(41, 8, "OF THE BEAST"); words(177, 0, press_fire); lay_words(); }
static SMALL UWORD front_pages(void) {                         // until fire is pressed: the picture, with the title for 8 seconds and the credits for 10, in turn. Gives a number that depends on when that was
    UWORD credits = 0, light = 0, there = 0, wait = FIRST_WAIT;
    load_picture(); while (disk.busy) {}
    hw.color[1] = 0;                                            // the page isn't to be seen from here on
    disk_off(); spinning = 0; unpack(packed + AT_CREDITS, (UBYTE *)HINT_AT); title(); show_picture(); UWORD since = fields; fire_pressed(1);
    while (!fire_pressed(0)) {
        UWORD age = fields - since; if (light < WHOLE) light = age < WHOLE ? age : WHOLE;
        UWORD end = wait + FADE_IN + (credits ? 600 : 480); there = WHOLE;
        if (age < wait) there = 0;
        else if (age < wait + FADE_IN) there = (age - wait) * WHOLE / FADE_IN;
        else if (age >= end + FADE_OUT) { there = 0; picture_colours(light, 0); credits ^= 1; if (credits) { wipe(); words(170, 14, (char *)HINT_AT); lay_words(); } else title(); since = fields; wait = NEXT_WAIT; continue; }
        else if (age >= end) there = WHOLE - (age - end) * WHOLE / FADE_OUT;
        picture_colours(light, there);
    }
    UWORD chance = timer() >> 1; while (light) { light = light > 4 ? light - 4 : 0; picture_colours(light, there); }
    wipe(); return chance;
}
