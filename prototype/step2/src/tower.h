// The tower at the end of the village. Its tiles are kept packed, among the street's own. Halfway through the village they are unpacked over the tiles that only the first part of the street used, a few hundred bytes in each update, and from then on she can't go back there.
// The gate has 16 tiles of its own, which are drawn again whenever it moves: the archway, and in it the gate, further up by so many lines. The pictures for that come with the tower.
enum { TOWER_AT = 2560, TOWER_LATEST = TOWER_FROM - 420, BACK_TO = START * 256 + STREET_GONE + 400,   // where the left edge of the view is when it starts to unpack, where it all has to be there, and how far back she can go after that
    A_LITTLE = 448, LESS = 128, GATE_COLS = 4, GATE_LINES = 64,           // how many bytes in an update, and in one that has little time to spare
    MOON_AT = 3356, MOON_STEP = 10 };                     // where the golden light of the fires starts to fade, and how fast
static struct { ULONG bits; LONG last[3]; const UBYTE *from; UBYTE *to; } parcel;   // how far the unpacker has got. unpack_some() in fast.s knows this layout
static UWORD moon_at;                                      // how far the light has faded, and which of its lines are next
static void unpack_up_to(UBYTE *end) { register void *a0 ASM("a0") = &parcel; register UBYTE *d0 ASM("d0") = end; __asm volatile("jsr unpack_some" : "+a"(a0), "+d"(d0) : : "d1", "a1", "cc", "memory"); }
static void tower_follow(WORD x) {                                        // every update in the village. x: the left edge of the view
    WORD at = x - START * 256; if (tower_in == T_IN || cfg.demo == 1) return;
    if (tower_in == T_OUT) { if (at < TOWER_AT) return; tower_in = T_COMES; parcel.bits = 0x40; parcel.last[0] = parcel.last[1] = parcel.last[2] = -1; parcel.from = chip_tiles + TOWER_PACKED * 96UL; parcel.to = chip_tiles; }
    UBYTE *end = chip_tiles + TOWER_TILES * 96UL, *to = parcel.to + (busy ? LESS : A_LITTLE); if (to > end || at > TOWER_LATEST) to = end;
    unpack_up_to(to); if (parcel.to >= end) tower_in = T_IN;
}
static void gate_moves(void) {                                            // the gate's own tiles, as it is now
    if (tower_in != T_IN) return; volatile struct Custom *chips = wait_blit(); TWO(bltcon0) = 0x0fec0000; TWO(bltafwm) = ~0UL; TWO(bltamod) = 0; TWO(bltcmod) = 0;
    UBYTE *to = chip_tiles + GATE_TILES * 96UL, *bare = to + 16 * 96, *shows = bare + 16 * 96, *gate = shows + 16 * 96 + lifted * 6;
    for (UWORD i = 0; i < GATE_COLS; i++, to += GATE_LINES * 6, bare += GATE_LINES * 6, shows += GATE_LINES * 6, gate += GATE_LINES * 12) {
        chips = wait_blit(); chips->bltapt = (APTR)gate; chips->bltbpt = (APTR)bare; chips->bltcpt = (APTR)shows; chips->bltdpt = to; chips->bltsize = (GATE_LINES * 3) << 6 | 1;
    }
}
static UWORD fade_to(UWORD a, UWORD b, UWORD k) {                         // a colour, k eighths of the way from a to b
    UWORD c = 0; for (UWORD m = 0xf00, s = 8; m; m >>= 4, s -= 4) { WORD p = (a & m) >> s, q = (b & m) >> s; c |= (UWORD)(p + ((q - p) * (WORD)k >> 3)) << s; } return c;
}
static void moon_follow(WORD x) {                                         // the ash and the embers, 24 lines at a time
    WORD at = x - START * 256 - MOON_AT; UWORD k = at <= 0 ? 0 : at >= MOON_STEP * MOON_STEPS ? MOON_STEPS : (UWORD)at / MOON_STEP; if (k != moon) { moon = k; moon_at = 0; }
    if (moon_at >= MOONLIT) return; if (!moon_at) ash_top = fade_to(pal_front[(ASH_REG - 0x182) / 2], moon_top[0], k);
    for (UWORD n = 24; n && moon_at < MOONLIT; n--, moon_at++) { const UWORD *q = moonlit + moon_at * 2; front_cols[q[0] * 2 + 1] = fade_to(front_table[q[0] * 2 + 1], q[1], k); }
}
