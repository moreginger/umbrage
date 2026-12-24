// Loads the stage's art and music from the disk, once, before the first run. The loader is ../../loader/src/disk.h.
// What the display, blitter and sound need goes to the top of chip memory and stays there. The rest goes in the expansion.
enum { MAP_WORDS = SECTIONS * SECTION_COLS * MAP_ROWS, STAGE_SECTOR = 32 * 11, TILE_BYTES = TILES * 96, BACK_ROW = 92, BACK_BYTES = BACK_H * BACK_ROW * 2 };   // the back layer is widened to 92 bytes a row, so it can wrap
#define EVEN __attribute__((aligned(4)))
enum { SOUND_BYTES = SAMPLE_BYTES + EFFECT_BYTES };                // the music, then the effects
static UBYTE hero_bin[HERO_BYTES] EVEN, hero_left_bin[HERO_BYTES] EVEN, brother_mem[BROTHER_BYTES] EVEN, music_bin[MUSIC_BYTES] EVEN; static UWORD map_bin[MAP_WORDS];
static UBYTE soft_drums[DRUM_BYTES] EVEN;                                  // the drums at half the loudness, for the processor only. Made while loading
static UBYTE *const chip_samples = (UBYTE *)(0x80000 - ((SOUND_BYTES + 7) & ~7));
#define chip_beast (chip_samples - ((BEAST_BYTES + 7) & ~7))
#define chip_tiles (chip_beast - TILE_BYTES)
#define chip_back (chip_tiles - BACK_BYTES - 8)
#define CHIP_END ((ULONG)chip_back)                            // chip() stops here

// ---- a page of text, also used for the results ----
static UBYTE *const page = (UBYTE *)0x400; static UWORD page_at;
static void put(UWORD col, const char *s) { for (; *s; s++, col++) for (UWORD y = 0; y < 8; y++) page[(page_at + y) * 40 + col] = font_bin[((UBYTE)*s - 32) * 8 + y]; }
static void clear_page(void) { memset(page, 0, 9600 + 64); }
static void show_page(void) {
    UWORD *c = (UWORD *)(page + 9600); *c++ = 0x0e0; *c++ = 0; *c++ = 0x0e2; *c++ = 0x400; *c++ = 0xffff; *c++ = 0xfffe;
    hw.diwstrt = TOP << 8 | 0x81; hw.diwstop = ((TOP + 240) & 255) << 8 | 0xc1; hw.ddfstop = 0xd0;
    hw.bplcon0 = 0x1200; hw.bplcon1 = 0; hw.bpl1mod = 0; hw.ddfstrt = 0x38; hw.color[0] = 0x113; hw.color[1] = 0xeed;
    for (UWORD i = 0; i < 8; i++) hw.spr[i].ctl = 0;             // no leftover sprites, such as the system's mouse pointer
    hw.cop1lc = (ULONG)(page + 9600); hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_RASTER | DMAF_COPPER;
}

// ---- loading ----
extern void disk_int(void), blank_int(void);
static volatile struct { UWORD ms, errors; } loading;          // how long it took, for the results page
static UWORD asked;
__attribute__((used)) void blank_done(void) {                  // the vertical blank, while loading
    hw.intreq = INTF_VERTB; hw.intreq = INTF_VERTB; fields++; disk_tick();
    if (disk.trouble != asked) { asked = disk.trouble; put(4, asked ? "Is the Umbrage disk in the drive?" : "                                 "); }
}
static UWORD half_flip(UWORD x) { x = x >> 8 | x << 8; return (x >> 4 & 0x0f0f) | (x << 4 & 0xf0f0); }   // the beast and her brother are kept half flipped: see "Flipping" in Technical
static void half_flip_all(UBYTE *d, UWORD bytes) { UWORD *p = (UWORD *)d; for (UWORD n = bytes >> 1; n; n--, p++) *p = half_flip(*p); }
static void load_stage(void) {
    UBYTE *packed = (UBYTE *)0x8000, *work = packed + ((PACKED_2 + 1023) & ~511); disk_raw = (UBYTE *)0x4000;                  // chip memory that setup() will use later
    _Static_assert(BEAST_BYTES <= TILE_BYTES && BACK_H * (BACK_W / 4) <= TILE_BYTES, "the tiles should be what needs the most room to unpack");
    enum { FREE_TO = 0x80000 - SOUND_BYTES - BEAST_BYTES - TILE_BYTES - BACK_BYTES - 64 };
    _Static_assert(0x8000 + PACKED_1 + 512 <= 0x80000 - SOUND_BYTES - 8 && 0x8000 + PACKED_2 + 1024 + TILE_BYTES <= FREE_TO, "no room to unpack");
    clear_page(); page_at = 100; put(10, "UMBRAGE OF THE BEAST"); page_at = 116; put(15, "LOADING..."); page_at = 140; show_page();
    *(volatile APTR *)0x64 = (APTR)disk_int; *(volatile APTR *)0x6c = (APTR)blank_int; fields = 0;
    hw.intreq = 0x7fff; hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB | INTF_DSKBLK;
    disk_on(); disk_start(STAGE_SECTOR, PACKED_1, packed);                                     // the sound and the heroine. Then everything else, in the same place
    unpack(packed + AT_SAMPLES, chip_samples); { UBYTE v = 0, *p = chip_samples; for (ULONG n = SOUND_BYTES; n; n--) { v += *p; *p++ = v; } for (UWORD i = 0; i < DRUM_BYTES; i++) soft_drums[i] = (BYTE)chip_samples[DRUMS_AT + i] >> 1; }   // stored as the change from one to the next
    unpack(packed + AT_RIGHT, hero_bin); heroine(hero_bin); unpack(packed + AT_LEFT, hero_left_bin);
    while (disk.busy) {} disk_start(STAGE_SECTOR + SECOND_SECTOR, PACKED_2, packed); heroine(hero_left_bin);
    unpack(packed + AT_TILES, work); { const UBYTE *s = work; for (UWORD p = 0; p < 3; p++) for (UWORD x = 0; x < 2; x++) s = down(s, chip_tiles + p * 2 + x, 6, TILES * 16); }
    unpack(packed + AT_BEAST, work); figures(work, chip_beast, beast_size, BEAST_FRAMES); half_flip_all(chip_beast, BEAST_BYTES);
    unpack(packed + AT_BROTHER, work); figures(work, brother_mem, brother_size, BROTHER_FRAMES); half_flip_all(brother_mem, BROTHER_BYTES);
    unpack(packed + AT_BACK, work); const UBYTE *s = work; for (UWORD x = 0; x < BACK_W / 8; x++) for (UWORD p = 0; p < 2; p++, s += BACK_H) for (UWORD at = x; at < BACK_ROW; at += BACK_W / 8) down(s, chip_back + 2 + p * BACK_ROW + at, BACK_ROW * 2, BACK_H);
    unpack(packed + AT_MUSIC, music_bin);
    unpack(packed + AT_MAP, work); for (UWORD i = 0; i < MAP_WORDS; i++) map_bin[i] = work[i] << 8 | work[i + MAP_WORDS];
    while (disk.busy) {}
    disk_off(); loading.ms = (ULONG)fields * 1000 / 60; loading.errors = disk.errors; hw.intena = 0x7fff; hw.intreq = 0x7fff;
}
