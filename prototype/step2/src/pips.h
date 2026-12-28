// Her life, as hearts, real ones with their great vessels, in the earth below the grass. The heroine's sprites are finished with once the picture is below her feet, so there four of them draw a heart each.
// Two lines of the picture have a copper list of their own, which the main list jumps to, and which jumps back. It gives the sprites new pictures, places and colours.
enum { PIP_HIGH = 13, PIP_LEFT = 14, PIP_STEP = 15, PIP_MOVES = 17, PIP_ROW = 6 + PIP_MOVES * 2, PIP_ENTRY = 8, PIP_EXIT = 4, PIP_WORDS = PIP_HIGH * 2 + 2 };
enum { P_FULL, P_EMPTY, P_BROKEN, P_KINDS };
static const UWORD pip_colours[3] = { 0x101, 0xd23, 0xfba };   // the edge, the heart and the light on it. An empty one is only an outline, in red, and a broken one is dark and split
static const UWORD pip_words[P_KINDS][PIP_WORDS] = {           // two words a line, then two that say there is no more
    { 0x6700, 0x0, 0xded0, 0x6700, 0x9338, 0x6cd0, 0x9288, 0x6c70, 0x4330, 0x3cc0, 0xc210, 0x7de0, 0xc188, 0x7ef0, 0x8088, 0x7ff0, 0x8048, 0x7ff0, 0x4048, 0x3ff0, 0x3008, 0xff0, 0xc10, 0x3e0, 0x3e0, 0x0, 0x0, 0x0 },
    { 0x0, 0x6700, 0x0, 0x98d0, 0x0, 0x9328, 0x0, 0x9288, 0x0, 0x4330, 0x0, 0x8210, 0x0, 0x8108, 0x0, 0x8008, 0x0, 0x8008, 0x0, 0x4008, 0x0, 0x3008, 0x0, 0xc10, 0x0, 0x3e0, 0x0, 0x0 },
    { 0x6700, 0x0, 0xffd0, 0x0, 0xfff8, 0x0, 0xfef8, 0x0, 0x7df0, 0x0, 0xfcf0, 0x0, 0xf9f8, 0x0, 0xfcf8, 0x0, 0xfef8, 0x0, 0x7df8, 0x0, 0x3cf8, 0x0, 0xef0, 0x0, 0x3e0, 0x0, 0x0, 0x0 }
};
INLINE WORD pips_line(const struct View *v) { WORD hop = v->hop; return PIPS_AT - ABOVE - (hop < 8 ? 8 : hop); }   // they move with the picture, but never so low that they go off the bottom
static UWORD *pip_chip;
static void pips_build(struct CopList *l) {                      // all that never changes
    UWORD *c = l->pips = chip((PIP_ENTRY + PIP_ROWS * PIP_ROW + PIP_EXIT) * 2);
    *c++ = 0x086; *c++ = (ULONG)l->side; *c++ = 0; *c++ = 0xfffe; for (UWORD i = 0; i < 2; i++) { *c++ = 0x1fe; *c++ = 0; }
    for (UWORD y = 0; y < PIP_ROWS; y++) {
        *c++ = 0xdf; *c++ = 0xfffe; *c++ = front_table[(PIPS_AT + y) * 2]; *c++ = front_table[(PIPS_AT + y) * 2 + 1]; *c++ = 0x41; *c++ = 0xfffe;   // by then the sprites have looked for more of her, and found nothing
        for (UWORD i = 0; i < 6; i++) { if (y) { *c++ = 0x140 + i * 8; *c++ = 0; *c++ = 0x142 + i * 8; *c++ = 0; } else { *c++ = 0x120 + i * 4; *c++ = 0; *c++ = 0x122 + i * 4; *c++ = 0; } }
        for (UWORD i = 0; i < 5; i++) { UWORD k = y * 5 + i; if (k < 6) { *c++ = 0x1a2 + k / 3 * 8 + k % 3 * 2; *c++ = pip_colours[k % 3]; } else { *c++ = 0x1fe; *c++ = 0; } }
    }
    *c++ = 0x086; *c++ = 0; *c++ = 0x08a; *c++ = 0;
    l->pips_at = -1; l->pips_show = 0xffff;
}
static void pips_setup(void) { pip_chip = chip(sizeof pip_words); copy(pip_chip, pip_words, sizeof pip_words); }
INLINE UWORD *pip_row(struct CopList *l, UWORD y) { return l->pips + PIP_ENTRY + muluw(y, PIP_ROW * 2) / 2; }
static void pips_place(struct CopList *l, WORD at) {             // at: the line of the screen where those two lines are
    UWORD *c;
    const UWORD low = low_from(), was = l->pips_row, row = at + l->up;   // on the hill they are among the lines that have six words for the figures, the first four of which they borrow
    if (l->pips_at >= 0 && was != row) { c = line_at(l, was - 1); c[6] = 0x1fe; c[7] = 0; c[8] = was - 1 < low ? slot_reg[1] : 0x1fe; c[9] = 0; if (l->pips_at + PIP_ROWS < PIC_LINES) { c = line_at(l, was + PIP_ROWS); c[6] = 0x1fe; c[7] = 0; } }
    l->pips_at = at; l->pips_row = row; c = line_at(l, row - 1); c[6] = 0x086; c[7] = (ULONG)l->pips; c[8] = 0x08a; c[9] = 0;
    if (at + PIP_ROWS < PIC_LINES) { c = line_at(l, row + PIP_ROWS) + 6; c[0] = 0x086; c[1] = (ULONG)l->side; }   // the picture may still have to wrap round below
    UWORD line = TOP + at - 1; l->pips[2] = (line & 255) << 8 | 0xd1; c = l->pips + PIP_ENTRY;
    for (UWORD y = 0; y < PIP_ROWS; y++, c += PIP_ROW) { *(UBYTE *)c = line++; *(UBYTE *)(c + 4) = line; }
    UWORD y = TOP + at + PIP_ROWS, e = y + PIP_HIGH; c = pip_row(l, 1) + 7;   // the hearts themselves
    for (UWORD i = 0; i < LIVES; i++, c += 4) { UWORD x = 128 + PIP_LEFT + i * PIP_STEP; c[0] = y << 8 | x >> 1; c[2] = e << 8 | (y >> 8) << 2 | (e >> 8) << 1 | (x & 1); }
}
static void pips_fill(struct CopList *l) {                       // only when something has changed
    UWORD show = rules.on ? rules.life | rules.most << 4 : 0x100; if (l->pips_show == show) return; l->pips_show = show;
    UWORD *c = pip_row(l, 0) + 6; for (UWORD i = 0; i < 6; i++) put_ptr(c + i * 4, i >= LIVES || !rules.on ? (ULONG)nothing : (ULONG)(pip_chip + (i < rules.life ? P_FULL : i < rules.most ? P_EMPTY : P_BROKEN) * PIP_WORDS));
}
