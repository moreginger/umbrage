// The stage: sections that follow each other for as long as the fight lasts. They are drawn and laid out in art/forest/forest.py.
// The map is a loop of 64 columns. Columns are copied in from their section as the view comes near, so the stage can be any length.
enum { BEHIND = 20, SLOTS = 128, START = 4 };        // BEHIND: columns kept to the left of the view. START: the slot she starts in
static WORD ring_x; static UBYTE order[SLOTS]; static UWORD order_n, order_seed;   // order: which section is in each slot, decided when it is first needed
static struct Box boxes[MOST_BOXES * 3], *boxes_end; static WORD boxes_at;
static UBYTE thorn[SLOTS];                          // how often she has cut the brambles in each slot. After two blows they are gone
static WORD mend_x; static UWORD mend;              // brambles that have to be drawn again: the first column, and a bit for each of the three: see breeze.h
static UWORD part_now(UWORD slot) { return cfg.music ? music.part : (slot >> 3) % 3; }   // the scenery follows the music: opening, middle, closing. With no fight yet, that is what moves both on
static UWORD section_at(UWORD slot) {
    if (slot >= SLOTS) slot = SLOTS - 1;
    while (order_n <= slot) {
        UWORD n = (order_n + SECTIONS - START) % SECTIONS;                  // the demo goes through them in turn
        if (cfg.demo != 1) { UWORD g = part_now(order_n), was = order_n ? order[order_n - 1] : SECTIONS; do { order_seed = order_seed * 25173 + 13849; n = (UWORD)(order_seed >> 8) % SECTIONS; } while (section_group[n] != g || n == was); }   // never the same one twice in a row
        order[order_n++] = n;
    }
    return order[slot];
}
static void ring_column(WORD x) {
    const ULONG *s = (const ULONG *)map_bin + (section_at((UWORD)x >> 4) * (SECTION_COLS * MAP_ROWS / 2)) + (x & 15) * (MAP_ROWS / 2); ULONG *d = (ULONG *)(ring + (x & (RING - 1)) * MAP_ROWS);
    for (UWORD i = 0; i < MAP_ROWS / 2; i++) d[i] = s[i];
    UWORD g = lawns[section_at((UWORD)x >> 4) * SECTION_COLS + (x & 15)]; lawn[x & (RING - 1)] = g; lean[x & (RING - 1)] = (g & 255) > BRAMBLE ? thorn[(UWORD)x >> 4 & (SLOTS - 1)] : 0;
}
static void ring_follow(WORD wx) {                              // wx: the first column of the view
    WORD x = wx - BEHIND; if (x < 0) x = 0;
    while (ring_x < x) { ring_column(ring_x + RING); ring_x++; } while (ring_x > x) ring_column(--ring_x);
}
static void ring_start(WORD wx) { ring_x = wx - BEHIND; if (ring_x < 0) ring_x = 0; for (WORD i = 0; i < RING; i++) ring_column(ring_x + i); }
static void boxes_near(WORD x) {                                // everything she could touch: her own section, and the ones on both sides
    WORD at = x >> 8; if (at == boxes_at) return; boxes_at = at; struct Box *d = boxes;
    for (WORD i = at ? at - 1 : 0; i <= at + 1; i++) { UWORD n = section_at(i); for (const struct Box *s = section_boxes + section_first[n], *e = section_boxes + section_first[n + 1]; s != e; s++) { if (s->kind == THORNS && thorn[i & (SLOTS - 1)] > 1) continue; *d = *s; d->x0 += i << 8; d->x1 += i << 8; d++; } }
    boxes_end = d;
}
static void cut_bramble(const struct Box *b) { UWORD i = b->x0 >> 8 & (SLOTS - 1); if (++thorn[i] > 1) boxes_at = -1; mend_x = b->x0 >> 4; mend = 7; }
