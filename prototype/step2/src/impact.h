// What a blow looks like. Splinters fly off the beast, a parry throws a star and sparks, and whoever is hurt flashes.
// The splinters and sparks are small things in the front layer, one burst at a time. Their pictures are worked out at the start, so they take no room on the disk.
// The star is drawn by the heroine's third pair of sprites, so it has her colours. When her pose or the fog needs that pair, there is no star.
enum { BITS_RIGHT, BITS_LEFT, SPARKS, BURSTS };                            // splinters that fly right or left, and sparks that fly all ways
enum { BURST_FRAMES = 5, BURST_FOR = 12, BIT_COUNT = 6, SHARDS = 9, BURST_BYTES = 32 * 4 * 3, STAR_HIGH = 31, STARRY = 3, STAR_BYTES = 2 * (STAR_HIGH * 4 + 8), HURT_FLASH = 3, FIGURE_FLASH = 2 };
static struct { WORD x, h, along, up; UWORD kind, left; } burst;                      // where it is, and for how many more updates
static struct { WORD x, h; UWORD left; } star;
static UWORD foe_warns;                                                    // it is about to do something that can't be parried: its flash is orange
static UWORD her_flash, foe_flash, lad_flash;                              // for how many more updates each of them flashes
static struct Pose burst_pose[BURSTS * BURST_FRAMES]; static UBYTE *star_chip; static UWORD *flat_chip;

static void bursts(UWORD kind, WORD x, WORD h) { burst.kind = kind; burst.x = x; burst.h = h; burst.left = BURST_FOR; burst.along = kind == SPARKS ? 0 : kind == BITS_LEFT ? -4 : 4; burst.up = kind == SPARKS ? 0 : 5; }
static void star_at(WORD x, WORD h) { star.x = x; star.h = h; star.left = STARRY; }

// They are drawn with a byte for each pixel first, which is much quicker: what is lit covers what isn't, so the higher number stays, unless it has DOT_OVER. This used to take a second before every stage.
enum { DOT_INK = 1, DOT_BROWN, DOT_WOOD, DOT_TAN, DOT_OVER = 8 }; static UBYTE *dots;
static __attribute__((noinline)) void burst_dot(WORD x, WORD y, UWORD how) { if ((UWORD)x < 32 && (UWORD)y < 32) { UBYTE *q = dots + (y << 5) + x; if (*q < how || how & DOT_OVER) *q = how; } }
static __attribute__((noinline)) void burst_done(UWORD *p) {               // to the picture, then the mask with all three planes in it
    static const UBYTE colour[] = { 0, C_INK, C_BROWN, C_WOOD, C_TAN }; const UBYTE *q = dots;
    for (UWORD y = 0; y < 32; y++, p += 4) for (UWORD x = 0; x < 2; x++, p++) {
        UWORD a = 0, b = 0, c = 0, m = 0; for (UWORD bit = 0x8000; bit; bit >>= 1) { UWORD how = *q++; if (how) { UWORD k = colour[how & 7]; m |= bit; if (k & 1) a |= bit; if (k & 2) b |= bit; if (k & 4) c |= bit; } }
        p[0] = a; p[2] = b; p[4] = c; UWORD *n = p + BURST_BYTES / 2; n[0] = n[2] = n[4] = m;
    }
}
enum { THINGS = STICK_WAYS + WHIRL_TURNS + FLIES };
static struct Pose thrown_pose[THINGS];                                    // what the beast throws, then the brother's torch in the air. The pictures were loaded with its own, and each needs a mask
static __attribute__((noinline, optimize("Os"))) void thrown_setup(void) {
    for (UWORD k = 0; k < THINGS; k++) {
        if (k >= STICK_WAYS && (stage == FOREST) != (k < STICK_WAYS + WHIRL_TURNS)) continue;   // the whirl is only loaded in the forest, and the torch only in the village
        const struct Frame *f = beast_frames + BF_STICK + k; UWORD w = f->words, n = w * f->h; UWORD *p = (UWORD *)(chip_beast + f->ofs), *m = chip(n * 6); thrown_pose[k] = (struct Pose){ (UBYTE *)p, 0, f->dx, f->dy + (k < STICK_WAYS ? STICK_MIDDLE : 0), w, f->h, 0, (UBYTE *)m };
        for (UWORD y = f->h; y; y--, p += w * 3, m += w * 3) for (UWORD x = 0; x < w; x++) m[x] = m[x + w] = m[x + w * 2] = p[x] | p[x + w] | p[x + w * 2];
    }
}
static WORD part(WORD a) { static const BYTE up[9] = { 0, 3, 6, 9, 11, 13, 15, 16, 16 }; a &= 31; WORD v = a & 15; v = up[v > 8 ? 16 - v : v]; return a > 15 ? -v : v; }   // sine, in 16ths. 32 to a turn
static __attribute__((optimize("Os"))) void impact_setup(void) {
    static const BYTE shard[SHARDS][5] = {                                 // the way it points and flies (0 along, 8 up), speed, length, thickness in quarters of a pixel, and how it tumbles
        { 1, 17, 12, 11, 0 }, { 6, 20, 10, 10, -1 }, { 28, 18, 9, 9, -1 }, { 11, 19, 9, 9, 1 }, { 3, 25, 6, 5, -2 }, { 16, 16, 7, 7, -1 }, { 8, 26, 5, 4, 2 }, { 22, 15, 6, 5, 1 }, { 31, 28, 3, 4, 2 } };
    static const BYTE way[BIT_COUNT][2] = { { 28, 9 }, { -28, 11 }, { 18, 24 }, { -17, 26 }, { 24, -10 }, { -25, -8 } };   // how each spark sets off, in eighths of a pixel: along, and up
    thrown_setup();
    struct Pose *q = burst_pose; burst.left = star.left = her_flash = foe_flash = lad_flash = 0;
    for (UWORD k = 0; k < BURSTS; k++) for (UWORD f = 0; f < BURST_FRAMES; f++, q++) {
        UWORD *p = chip(BURST_BYTES * 2); dots = (UBYTE *)chip_next; memset(dots, 0, 1024); WORD t = f + 1;
        q->planes = (UBYTE *)p; q->mask3 = (UBYTE *)p + BURST_BYTES; q->x = q->y = -16; q->w = 2; q->h = 32;
        // Splinters: thin wedges, lit along the edge that faces up and dark below, with no outline. At first they are all in one place, like a flash.
        // The dark sides never cover a lit edge.
        if (k != SPARKS) for (UWORD i = 0; i < SHARDS; i++) {
            const BYTE *d = shard[i]; WORD a = d[0], spin = d[4], len = d[2], x, y; if (f == BURST_FRAMES - 1) { if (i % 3 == 2) continue; len -= len >> 2; }
            if (k == BITS_LEFT) { a = 16 - a; spin = -spin; }
            x = 256 + (part(a + 8) * d[1] * t >> 3); y = 256 - (part(a) * d[1] * t >> 3) + t * t * 5;   // its middle, in 16ths of a pixel
            WORD c = part(a + spin * f + 8), s = part(a + spin * f), side = c < 0 ? -1 : 1, acrossx = s * 2, acrossy = c * 2; if (side < 0) { acrossx = -acrossx; acrossy = -acrossy; }
            WORD alongx = -mulsw(c, len), alongy = -mulsw(s, len); UWORD all = len * 2, thick = d[3] * all;   // from here on only sums, as this used to be most of the wait before a stage starts
            for (UWORD n = 0; n < all; n++, alongx += c, alongy += s, thick -= d[3]) { UWORD wide = divuw(thick, all);   // from the thick end to the point
                WORD px = x + (alongx >> 1), py = y - (alongy >> 1), ax = 0, ay = 0;
                for (UWORD v = 0; v <= wide; v += 2, ax += acrossx, ay += acrossy) {
                    UWORD how = (v == 0 && n >= (UWORD)len >> 1) || (v == 2 && wide >= 10) ? DOT_TAN : v == 0 || v + 4 <= wide || wide < 6 ? DOT_WOOD : DOT_BROWN;
                    burst_dot((px + (ax >> 2)) >> 4, (py + (ay >> 2)) >> 4, how);
                } }
        }
        else for (UWORD i = 0; i < BIT_COUNT; i++) {
            if (f == BURST_FRAMES - 1 && i & 1) continue;                  // half of them are gone by the last picture
            WORD vx = way[i][0], vy = way[i][1], x = 16 + (vx * t >> 3), y = 16 - (vy * t >> 3) + (t * t * 2 >> 3), dx = vx > 6 ? -1 : vx < -6, dy = vy > 6 ? 1 : vy < -6 ? -1 : 0, far = f > 2 ? 2 : 4;   // a spark has a tail
            for (UWORD pass = 0; pass < 2; pass++) for (WORD n = 0; n < far; n++) {   // dark all round, so it shows against anything, then tan
                WORD px = x + dx * n, py = y + dy * n; if (pass) burst_dot(px, py, DOT_TAN | DOT_OVER); else for (WORD v = -1; v <= 1; v++) for (WORD u = -1; u <= 1; u++) burst_dot(px + u, py + v, DOT_INK | DOT_OVER);
            }
        }
        burst_done(p);
    }
    star_chip = chip(STAR_BYTES * STARRY); memset(star_chip, 0, STAR_BYTES * STARRY); static const UBYTE size[STARRY] = { 5, 8, 4 };
    for (UWORD f = 0; f < STARRY; f++) for (WORD y = 0; y < STAR_HIGH; y++) for (WORD x = 0; x < 15; x++) {   // two sprites together: the first has the low two bits of the colour
        WORD a = x < 7 ? 7 - x : x - 7, b = y < 15 ? 15 - y : y - 15, v = (a + 1) * (b + 2); if (v > size[f] * 2) continue;
        UWORD c = v > size[f] + 4 ? 13 : v > size[f] ? 14 : 15, *q = (UWORD *)(star_chip + f * STAR_BYTES + 4) + y * 2, *r = q + STAR_BYTES / 4, bit = 0x8000 >> x;
        if (c & 1) q[0] |= bit; if (c & 2) q[1] |= bit; r[0] |= bit; r[1] |= bit;
    }
    flat_chip = chip(96); for (UWORD i = 0; i < 48; i++) flat_chip[i] = i < 24 ? -(C_TAN >> (i >> 3) & 1) : -((stage == VILLAGE ? C_LEAF : C_FIRE) >> ((i >> 3) - 3) & 1);   // three rows, one for each plane: tan. Then the same for orange, which the village has in the place of the leaves. The forest's orange is grey there
}
static const struct Pose *burst_now(void) { UWORD age = BURST_FOR - burst.left; return burst_pose + burst.kind * BURST_FRAMES + (age < 2 ? age : age < 4 ? 2 : age < 7 ? 3 : 4); }
static void impact_step(void) { if (burst.left) { burst.left--; burst.x += burst.along; burst.h += burst.up; if (burst.kind != SPARKS) burst.up--; }   // the whole burst flies too, so it covers more ground than its picture
    if (foe_flash && !--foe_flash) foe_warns = 0; if (lad_flash) lad_flash--; }   // after a picture has been worked out
// Draws a figure as a plain shape: the blits that were just listed for it take their picture from three plain rows, again and again.
static void flat_figure(struct Op *o, UWORD warns) { for (; o != op_end; o++) if (o->planes == 3) { UWORD two = (o->size & 63) * 2; o->b = (UBYTE *)(flat_chip + (warns ? 24 : 0)); o->mods_cb = (o->mods_cb & 0xffff0000) | (UWORD)-two; o->bstep = 16; } }
// With her, late in the update: the star, and her own flash, white and then red.
static void impact_hero(struct CopList *l, const struct View *v) {
    static UWORD shown[2]; UWORD how = her_flash == HURT_FLASH ? 1 : her_flash ? 2 : 0, *p = shown + (l != list);
    if (her_flash) her_flash--;
    if (*p != how) { *p = how; UWORD *c = l->mem + 7; for (UWORD i = 0; i < 12; i++, c += 2) *c = how == 1 ? 0xfff : how ? (pal_hero[i] >> 1 & 0x777) + 0x800 : pal_hero[i]; }
    if (!star.left) return;
    UWORD f = STARRY - star.left--; if (hero_n > 4 || l->fogged) return;
    WORD x = star.x - v->x - 7 + 128, y = GROUND + 1 - star.h - 15 - v->y + TOP, e = y + STAR_HIGH; if (x < 100 || x > 440 || y < TOP) return;
    ULONG a = (ULONG)star_chip + f * STAR_BYTES; UWORD *c = l->sprpos + 16;
    for (UWORD i = 4; i < 6; i++, c += 4, a += STAR_BYTES / 2) { put_ptr(l->sprptr + i * 4, a); c[1] = y << 8 | (x >> 1 & 255); c[3] = e << 8 | 0x80 | (y >> 8 & 1) << 2 | (e >> 8 & 1) << 1 | (x & 1); }
}

// ---- where her brother is, once he has been left behind: an arrow at the edge of the picture on his side, with his torch behind it. It flashes on and off when the beast is after him ----
enum { POINT_HIGH = 23, POINT_FLAME = 13, POINT_AT = 178 };               // its lines, those above the handle of the torch, and how far down the picture its middle is
static const ULONG point_art[POINT_HIGH][2] = {                           // pointing left. For each line the low bits, then the high ones: 1 the edge, 2 the arrow, 3 the light on it
    { 0x0, 0x0 }, { 0x380000, 0x0 }, { 0x780000, 0x100000 }, { 0xf80000, 0x300000 }, { 0x1f80010, 0x700000 }, { 0x3f80028, 0xf00010 },
    { 0x7f80024, 0x1f00018 }, { 0xffffc44, 0x3f00038 }, { 0x1ffffc4a, 0x7fff83c }, { 0x3ffffc9a, 0xffff87c }, { 0x7ffffcba, 0x1ffff87c }, { 0x400004ba, 0x3ffff87c },
    { 0x60000474, 0x1ffff838 }, { 0x30000438, 0xffff800 }, { 0x18000428, 0x7fff810 }, { 0xc0ffc28, 0x3f00010 }, { 0x6080028, 0x1f00010 }, { 0x3080028, 0xf00010 },
    { 0x1880028, 0x700010 }, { 0xc80038, 0x300000 }, { 0x680000, 0x100000 }, { 0x380000, 0x0 }, { 0x0, 0x0 } };
static UWORD *point_chip, point_key;
static ULONG mirrored(ULONG v) { ULONG r = 0; for (UWORD i = 0; i < 32; i++) { r = r << 1 | (v & 1); v >>= 1; } return r; }
static const struct Pose *pointer(void) {                                 // it is only made again when it changes
    static struct Pose p; const UWORD right = rules.left == 2, key = 1 | right << 1 | (rules.torch != 0) << 2;
    if (key != point_key) {
        point_key = key; p = (struct Pose){ (UBYTE *)point_chip, 0, 0, -(POINT_HIGH >> 1), 2, POINT_HIGH, 0, (UBYTE *)(point_chip + POINT_HIGH * 6) };
        const UWORD two = stage == VILLAGE ? C_LEAF : C_FIRE, three = C_TAN; ULONG *d = (ULONG *)point_chip;
        for (UWORD y = 0; y < POINT_HIGH; y++) {
            ULONG a = point_art[y][0], b = point_art[y][1]; if (y < POINT_FLAME && !rules.torch) { a &= ~0xffUL; b &= ~0xffUL; } if (right) { a = mirrored(a); b = mirrored(b); }
            const ULONG edge = a & ~b, main = b & ~a, light = a & b; for (UWORD k = 0; k < 3; k++, d++) { *d = (C_INK >> k & 1 ? edge : 0) | (two >> k & 1 ? main : 0) | (three >> k & 1 ? light : 0); d[POINT_HIGH * 3] = a | b; }
        }
    }
    return &p;
}
