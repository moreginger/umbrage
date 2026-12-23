// Fog inside the earth, below the grass. The heroine's six sprites are finished with once the picture is below her feet, so there they draw wisps of fog.
// Two lines of the picture have a copper list of their own, which the main list jumps to, and which jumps back. It gives the sprites new pictures, places and colours.
// Each sprite then draws three pieces, one below the other, with nothing more to do: after each picture come the two words that say where the next one goes. Three sprites side by side make a wisp.
// The wisps scroll at half the speed of the ground, and drift slowly with the wind.
enum { FOG_ROWS = 2, FOG_MOVES = 17, FOG_ROW = 6 + FOG_MOVES * 2, FOG_ENTRY = 8, FOG_EXIT = 4, FOG_WIDE = 48 };
static UWORD fog_time; static WORD fog_x[6], fog_was;          // where each wisp is on the screen, in 16ths of a pixel, and where the view was
static const UWORD fog_start[6] = { 0, 150, 290, 80, 215, 20 }, fog_every[6] = { 384, 368, 400, 376, 392, 408 };   // where each one starts, and how far it is to the next one like it, in pixels
#ifndef FOG_SCROLL
#define FOG_SCROLL 8                                              // for each pixel the view moves, in 16ths of a pixel: 16 is with the ground, 0 is not at all
#endif
static const UBYTE fog_wind[6] = { 2, 3, 5, 3, 4, 6 };           // for each update, in 16ths of a pixel
static void fog_build(struct CopList *l) {                       // all that never changes
    UWORD *c = l->fog = chip((FOG_ENTRY + FOG_ROWS * FOG_ROW + FOG_EXIT) * 2); fog_time = 0;
    *c++ = 0x086; *c++ = (ULONG)l->side; *c++ = 0; *c++ = 0xfffe; for (UWORD i = 0; i < 2; i++) { *c++ = 0x1fe; *c++ = 0; }
    for (UWORD y = 0; y < FOG_ROWS; y++) {
        *c++ = 0xdf; *c++ = 0xfffe; *c++ = front_table[(FOG_TOP + y) * 2]; *c++ = front_table[(FOG_TOP + y) * 2 + 1]; *c++ = 0x41; *c++ = 0xfffe;   // by then the sprites have looked for more of her, and found nothing
        for (UWORD i = 0; i < 6; i++) { if (y) { *c++ = 0x140 + i * 8; *c++ = 0; *c++ = 0x142 + i * 8; *c++ = 0; } else { *c++ = 0x120 + i * 4; *c++ = 0; *c++ = 0x122 + i * 4; *c++ = 0; } }
        for (UWORD i = 0; i < 5; i++) { UWORD k = y * 5 + i; if (k < 9) { *c++ = 0x1a2 + k / 3 * 8 + k % 3 * 2; *c++ = fog_colours[k % 3]; } else { *c++ = 0x1fe; *c++ = 0; } }
    }
    *c++ = 0x086; *c++ = 0; *c++ = 0x08a; *c++ = 0;
    l->fog_at = -1; l->fog_now = 0;
}
static void fog_setup(void) {
    for (UWORD n = 0; n < 6; n++) fog_x[n] = fog_start[n] * 16;
    for (UWORD i = 0; i < 2; i++) { list[i].fog_art = chip(sizeof fog_words); copy((UBYTE *)list[i].fog_art, (const UBYTE *)fog_words, sizeof fog_words); }
}
INLINE UWORD *fog_row(struct CopList *l, UWORD y) { return l->fog + FOG_ENTRY + muluw(y, FOG_ROW * 2) / 2; }
static void fog_place(struct CopList *l, WORD at) {              // at: the line of the screen where those two lines are
    UWORD *c;
    if (l->fog_at >= 0) { c = line_at(l, l->fog_at - 1); c[6] = c[8] = 0x1fe; if (l->fog_at + FOG_ROWS < 240) line_at(l, l->fog_at + FOG_ROWS)[6] = 0x1fe; }
    l->fog_at = at; c = line_at(l, at - 1); c[6] = 0x086; c[7] = (ULONG)l->fog; c[8] = 0x08a; c[9] = 0;
    if (at + FOG_ROWS < 240) { c = line_at(l, at + FOG_ROWS) + 6; c[0] = 0x086; c[1] = (ULONG)l->side; }   // the picture may still have to wrap round below
    UWORD line = TOP + at - 1; l->fog[2] = (line & 255) << 8 | 0xd1; c = l->fog + FOG_ENTRY;
    for (UWORD y = 0; y < FOG_ROWS; y++, c += FOG_ROW) { *(UBYTE *)c = line++; *(UBYTE *)(c + 4) = line; }
}
static void fog_fill(struct CopList *l, const struct View *v) {  // both lists have their own copy of the pictures, so nothing changes while it is shown
    UWORD frame = (fog_time++ >> 4) % FOG_FRAMES, *art = l->fog_art + muluw(frame, FOG_PIECE * 6), *c = fog_row(l, 0) + 6, *p = c + FOG_ROW; WORD dx = v->x - fog_was; fog_was = v->x; if (dx > 32 || dx < -32) dx = 0;   // the demo starting again
    if (l->fog_now != art) { l->fog_now = art; for (UWORD i = 0; i < 6; i++) put_ptr(c + i * 4, (ULONG)(art + muluw(i, FOG_PIECE))); }
    for (UWORD n = 0; n < 6; n++) {
        UWORD g = n >= 3, b = g ? n - 3 : n, every = fog_every[n]; static UWORD y, *to;
        if (!b) { y = TOP + FOG_TOP + FOG_ROWS - v->y; to = art + (g ? FOG_PIECE * 3 : 0); }
        UWORD e = y + fog_high[n], end = e << 8 | (y >> 8) << 2 | (e >> 8) << 1, x; UWORD *q = to;
        WORD at16 = fog_x[n] - dx * FOG_SCROLL + fog_wind[n]; every <<= 4; if (at16 < -FOG_WIDE * 16) at16 += every; else if (at16 >= (WORD)every - FOG_WIDE * 16) at16 -= every;
        fog_x[n] = at16; x = (at16 >> 4) + 128;
        if (x < 448 - 32) {                                        // all three are on the screen, or close to it
            UWORD pos = y << 8 | (x >> 1), ctl = end | (x & 1);
            if (b) { *(ULONG *)q = (ULONG)pos << 16 | ctl; q += FOG_PIECE; pos += 8; *(ULONG *)q = (ULONG)pos << 16 | ctl; q += FOG_PIECE; pos += 8; *(ULONG *)q = (ULONG)pos << 16 | ctl; }
            else { UWORD *o = p + (g ? 13 : 1); o[0] = pos; o[2] = ctl; pos += 8; o[4] = pos; o[6] = ctl; pos += 8; o[8] = pos; o[10] = ctl; }
        } else for (UWORD i = 0; i < 3; i++, x += 16, q += FOG_PIECE) { UWORD at = x < 448 ? x : 0, pos = y << 8 | (at >> 1), ctl = end | (at & 1); if (b) { q[0] = pos; q[1] = ctl; } else { UWORD *o = p + (g * 3 + i) * 4; o[1] = pos; o[3] = ctl; } }
        to += fog_high[n] * 2 + (b ? 2 : 0); y = e + 1;
    }
}
