// The stage: sections that follow each other, in a new order each time, until the shrine. They are drawn and laid out in art/forest/forest.py and art/village/street.py.
// The map is a loop of 64 columns. Columns are copied in from their section as the view comes near, so the stage can be any length.
enum { BEHIND = 20, SLOTS = 128, VILLAGE_DEMO = 5 };                  // BEHIND: columns kept to the left of the view. VILLAGE_DEMO: the demo of the village only goes through this many of its sections
static WORD ring_x; static UBYTE order[SLOTS]; static UWORD order_n, order_seed;   // order: which section is in each slot, decided when it is first needed
static struct Box boxes[MOST_BOXES * 3], *boxes_end; static WORD boxes_at;
static UBYTE thorn[SLOTS];                          // whether the brambles in each slot have been cut. One blow clears them
static UBYTE works[SLOTS]; enum { UNBARRED = 1, LAMP_DOWN = 2 };   // what has changed in each slot of the village: its door has been opened, its lamp shot down
static UWORD lifted;                                // how far up the village gate is, in lines
static UWORD shines;                                // does her brother's torch light up the inside of the tower?
static UWORD *shine_chip, shine_at;                  // its light in the gateway, and how far up the gate was when that was worked out
static struct Mend { WORD x, y; UWORD h, bits; } mends[4];           // scenery that has changed and has to be drawn again: the first column, a bit for each column from there, and its lines. No lines: brambles, which know their own. See breeze.h
static UWORD mending;                               // is there any?
static void to_mend(WORD x, UWORD bits, WORD y, UWORD h) {
    struct Mend *m = mends; for (UWORD i = 0; i < 4; i++) if (mends[i].bits && mends[i].x == x && mends[i].y == y) { m = &mends[i]; m->bits |= bits; return; } while (m != mends + 3 && m->bits) m++;
    m->x = x; m->bits = bits; m->y = y; m->h = h; mending = 1;
}
enum { ROCKS = 6, BRANCHES = 7, BIG_TREE = 10, RISE_ROCK = 2 };     // RISE_ROCK: where it starts, as the beast has open sky behind it there. The cave, and the sections on either side of it. They are always in the same place, for the long fight
static __attribute__((noinline)) void order_up_to(UWORD slot) {
    while (order_n <= slot) {
        UWORD many = places[stage].sections, all = stage == VILLAGE ? VILLAGE_DEMO : many, n = (order_n + all * START - START) % all;   // the demo goes through them in turn
        if (cfg.demo == 1) {}
        else if (stage == VILLAGE) {                                    // a few kinds of place, one after another. Those with a number of their own are always there: the grain store, the barn across the way, the way up into the village, the house across the street, the square, the wagon, the road up to the tower, its gate, and nothing but its wall beyond. The ground has to go on at the same height from one to the next
            static const UBYTE kind[VILLAGE_LENGTH] = { 0x91, 0x90, 0, 0x87, 0x88, 1, 0x89, 1, 1, 0x8a, 0x8e, 0x8c, 0x8d, 0x8b }; WORD i = order_n - START; UWORD g = i < 0 ? 0x91 : i >= VILLAGE_LENGTH ? 0x8f : kind[i], was = i > 0 ? order[order_n - 1] : many;
            if (g & 0x80) n = g & 0x7f; else do { order_seed = order_seed * 25173 + 13849; n = (UWORD)(order_seed >> 8) % many; } while (section_group[n] != g || n == was);   // never the same one twice in a row
        } else { UWORD g = slot_third(order_n), was = order_n ? order[order_n - 1] : many; do { order_seed = order_seed * 25173 + 13849; n = (UWORD)(order_seed >> 8) % (many - 1); } while (section_group[n] != g || n == was || (n == BRANCHES && order_n == CAVE - 2)); if (order_n >= CAVE - 1 && order_n <= CAVE + 1) n = order_n == CAVE ? ROCKS : order_n < CAVE ? BRANCHES : BIG_TREE; if (order_n == START && !cfg.demo) n = RISE_ROCK; if (order_n == START + LENGTH - 1) n = many - 1; }   // never the same one twice in a row. The last section is the shrine, and it is only at the end
        order[order_n++] = n;
    }
}
INLINE UWORD section_at(UWORD slot) { if (slot >= SLOTS) slot = SLOTS - 1; if (order_n <= slot) order_up_to(slot); return order[slot]; }
INLINE WORD level_at(UWORD slot) { return rises[muluw(section_at(slot), SECTION_COLS + 1)]; }   // how high the ground is at the start of a section
static void changes(WORD x) {                                    // the tiles of this column that aren't as they were drawn
    UWORD slot = (UWORD)x >> 4 & (SLOTS - 1), q = (section_at(slot) << 4) + (x & 15), w = works[slot], *to = ring + (x & (RING - 1)) * MAP_ROWS;
    for (const struct Move *m = tile_moves + move_first[q], *end = tile_moves + move_first[q + 1]; m != end; m++) {
        if (m->why == BY_WIND) continue;
        if (m->why == BY_OPENING || m->why == BY_BREAKING) { if (w & (m->why == BY_OPENING ? UNBARRED : LAMP_DOWN)) to[m->row] = m->tile[1] - window; continue; }
        if (m->why == BY_LIGHTING) { to[m->row] = m->tile[shines] - window; continue; }
        WORD in = (GROUND - lifted - level_at((UWORD)x >> 4) - (m->row << 4) >> 2);   // how far down in this tile the gate's lower end is, in steps of 4 lines. We see it from straight in front, so it is level. A tile has 10 pictures: without the gate, 6 with its points, and 4 for its bars, which come again every 16 lines
        if (m->why == BY_LIFTING) { if (in >= 0 && in < 4) to[m->row] = m->tile[in] - window; } else if (m->why == BY_LIFTING_FULL) { if (in >= 6) to[m->row] = m->tile[in & 3] - window; } else if (in < 0 || in == 4 || in == 5) to[m->row] = m->tile[in < -1 ? 0 : in < 0 ? 1 : in - 2] - window;
    }
}
static void ring_column(WORD x) {
    const ULONG *s = (const ULONG *)map_bin + (section_at((UWORD)x >> 4) * (SECTION_COLS * MAP_ROWS / 2)) + (x & 15) * (MAP_ROWS / 2); ULONG *d = (ULONG *)(ring + (x & (RING - 1)) * MAP_ROWS);
    for (UWORD i = 0; i < MAP_ROWS / 2; i++) d[i] = s[i];
    if (window) { UWORD *w = (UWORD *)d; for (UWORD i = 0; i < MAP_ROWS; i++) w[i] -= window; }
    UWORD g = lawns[section_at((UWORD)x >> 4) * SECTION_COLS + (x & 15)]; lawn[x & (RING - 1)] = g; lean[x & (RING - 1)] = (g & 255) > BRAMBLE ? thorn[(UWORD)x >> 4 & (SLOTS - 1)] : 0; if (stage == VILLAGE) changes(x);
}
static void ring_follow(WORD wx) {                              // wx: the first column of the view
    WORD x = wx - BEHIND; if (x < 0) x = 0;
    while (ring_x < x) { ring_column(ring_x + RING); ring_x++; } while (ring_x > x) ring_column(--ring_x);
}
static void ring_start(WORD wx) { ring_x = wx - BEHIND; if (ring_x < 0) ring_x = 0; for (WORD i = 0; i < RING; i++) ring_column(ring_x + i); }
// The village has more tiles than the map has numbers for, which reach 64 KB. So the map sees a part of them, and that part moves on while only the square and the wagon after it are in view. Theirs are in both parts.
// Then the street's own tiles are out of reach, and the tower's within it. Nothing is copied: the numbers in the map change instead, and they wrap round. It goes back again if she does.
static void window_follow(WORD x, WORD wx) {
    enum { SQUARE = (START + 9) * 256 }; if (window ? x >= SQUARE + 48 : x < SQUARE + 112) return;
    if (cfg.demo == 1) return; UWORD to = window ? 0 : VILLAGE_WINDOW; blank += window - to; window = to; tiles = chip_tiles + to; ring_start(wx);
    behind[0].x = behind[1].x = -1000;                              // the clean patches reach further than the view, so they are drawn afresh
}
static void boxes_near(WORD x) {                                // everything she could touch: her own section, and the ones on both sides
    WORD at = x >> 8; if (at == boxes_at) return; boxes_at = at; struct Box *d = boxes;
    for (WORD i = at ? at - 1 : 0; i <= at + 1; i++) { UWORD n = section_at(i); for (const struct Box *s = section_boxes + section_first[n], *e = section_boxes + section_first[n + 1]; s != e; s++) { if (s->kind == THORNS && thorn[i & (SLOTS - 1)]) continue; if (s->bottom == BARRED && works[i & (SLOTS - 1)] & UNBARRED) continue; *d = *s; d->x0 += i << 8; d->x1 += i << 8; d++; } }
    boxes_end = d;
}
static void cut_bramble(const struct Box *b) { UWORD i = b->x0 >> 8 & (SLOTS - 1); if (!thorn[i]) thorn[i] = 1; boxes_at = -1; to_mend(b->x0 >> 4, 7, 0, 0); }
