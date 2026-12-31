// Loads from the disk, in goes: the hints and credits while the title is shown, then what all the stages share, once, and then what belongs to the stage. The loader is ../../loader/src/disk.h.
// What the display, blitter and sound need goes to the top of chip memory and stays there: first what is shared, and the stage's below it. The rest goes in the expansion.
enum { FOREST, VILLAGE, STAGES };
#ifndef STAGE
#define STAGE FOREST                                              // where the game starts. To try the other one: F7, or make EXTRA=-DSTAGE=1
#endif
static UWORD stage = STAGE;
static const struct Place { UWORD sector, sections, tiles, back_h; ULONG packed, at_tiles, at_back, at_tables, at_map, at_music, at_voice; } places[STAGES] = {
    { SECTOR_FOREST, FOREST_SECTIONS, FOREST_TILES, FOREST_BACK_H, PACKED_FOREST, AT_FOREST_TILES, AT_FOREST_BACK, AT_FOREST_TABLES, AT_FOREST_MAP, AT_FOREST_MUSIC, AT_FOREST_VOICE },
    { SECTOR_VILLAGE, VILLAGE_SECTIONS, VILLAGE_TILES, VILLAGE_BACK_H, PACKED_VILLAGE, AT_VILLAGE_TILES, 0, AT_VILLAGE_TABLES, AT_VILLAGE_MAP, AT_VILLAGE_MUSIC, AT_VILLAGE_VOICE }
};
#define MOST(a, b) ((a) > (b) ? (a) : (b))
enum { MAP_WORDS = MOST(FOREST_SECTIONS, VILLAGE_SECTIONS) * SECTION_COLS * MAP_ROWS, FIRST_SECTOR = 32 * 11, STAGE_SECTOR = FIRST_SECTOR + HINT_SECTORS + TITLE_SECTORS, BACK_ROW = 92, SMOKE_ROW = 100, SMOKE_ROWS = 152, SMOKE_BYTES = SMOKE_ROW * SMOKE_ROWS, SMOKE_GAP = 8 };   // the forest's back layer is widened to 92 bytes a row, so it can wrap
#define EVEN __attribute__((aligned(4)))
enum { SOUND_BYTES = SAMPLE_BYTES + EFFECT_BYTES };                // the music, then the effects
static UBYTE hero_bin[HERO_BYTES] EVEN, hero_left_bin[HERO_BYTES] EVEN, brother_mem[BROTHER_BYTES] EVEN, music_bin[MUSIC_BYTES] EVEN; static UWORD map_bin[MAP_WORDS], beast_accents[ALL_LINES * 2];   // the lines of sprites 6 and 7: the beast's, her brother's, then the flame's
#define brother_accents (beast_accents + BEAST_LINES * 2)
#define flame_lines (brother_accents + BROTHER_LINES * 2)
static ULONG guard_bin[GUARD_BYTES / 4];                                   // what her sprites draw of her brother: see "guard" in main.c
static ULONG lent_bin[LENT_BYTES / 4];                                     // and what a spare pair shows of him: see "lend" there
static UBYTE soft_drums[DRUM_BYTES] EVEN;                                  // the drums at half the loudness, for the processor only. Made while loading
enum { MORE_BYTES = BEAST_FOREST_BYTES + BRAMBLES_BYTES };         // what only the forest needs: the whirl, how the beast winds up for it, and the sound of brambles. It goes right below the beast's other pictures, as do those that only the village needs
static UBYTE *const chip_samples = (UBYTE *)(0x80000 - ((SOUND_BYTES + 7) & ~7));
#define chip_beast (chip_samples - ((BEAST_BYTES + 7) & ~7))
#define chip_brambles (chip_beast - MORE_BYTES)
enum { FOG_BYTES = FOG_PICS * FOG_ALL * 4 };                       // the fog under the beast's racing skull. Only the processor reads it, but the expansion is short of room
#define fog_bin ((const UWORD *)(chip_beast - BEAST_VILLAGE_BYTES - FOG_BYTES))
// where the stage's own go: the tiles, the back layer, and in the village the smoke. That is in the same 64 KB as the back layer, so that the copper only changes half of each address
#define TILES_AT(n) (0x80000 - ((SOUND_BYTES + 7) & ~7) - ((BEAST_BYTES + 7) & ~7) - ((ULONG)(n) == FOREST_TILES ? (MORE_BYTES + 7) & ~7 : (BEAST_VILLAGE_BYTES + FOG_BYTES + 7) & ~7) - (n) * 96UL)
_Static_assert((ULONG)FOREST_TILES != VILLAGE_TILES, "TILES_AT() can't tell the stages apart");
#define BACK_AT(n, h) (TILES_AT(n) - (h) * (BACK_ROW * 2UL) - 8)
#define CHIP_SMOKE ((UBYTE *)(BACK_AT(VILLAGE_TILES, VILLAGE_BACK_H) - SMOKE_BYTES - SMOKE_GAP))
_Static_assert(((BACK_AT(VILLAGE_TILES, VILLAGE_BACK_H) - SMOKE_GAP) ^ (BACK_AT(VILLAGE_TILES, VILLAGE_BACK_H) + 128)) >> 16 == 0, "the top of the village's back layer crosses into another 64 KB: move something");
static UBYTE *chip_tiles, *chip_back; static UWORD tower_in; enum { T_OUT, T_COMES, T_IN };   // tower_in: has the tower been unpacked over the start of the village? See tower.h

// ---- a page of text, also used for the results ----
static UBYTE *const page = (UBYTE *)0x400; static UWORD page_at;
static void put(UWORD col, const char *s) { for (; *s; s++, col++) for (UWORD y = 0; y < 8; y++) page[(page_at + y) * 40 + col] = font_bin[((UBYTE)*s - 32) * 8 + y]; }
static void clear_page(void) { memset(page, 0, 9600 + 64); }
static void show_page(void) {
    UWORD *c = (UWORD *)(page + 9600); *c++ = 0x0e0; *c++ = 0; *c++ = 0x0e2; *c++ = 0x400; *c++ = 0xffff; *c++ = 0xfffe;
    hw.diwstrt = PAGE_TOP << 8 | 0x81; hw.diwstop = ((PAGE_TOP + 240) & 255) << 8 | 0xc1; hw.ddfstop = 0xd0;
    hw.bplcon0 = 0x1200; hw.bplcon1 = 0; hw.bpl1mod = 0; hw.ddfstrt = 0x38; hw.color[0] = 0x113; hw.color[1] = 0xeed;
    for (UWORD i = 0; i < 8; i++) hw.spr[i].ctl = 0;             // no leftover sprites, such as the system's mouse pointer
    hw.cop1lc = (ULONG)(page + 9600); hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_RASTER | DMAF_COPPER;
}

// ---- loading ----
extern void disk_int(void), blank_int(void);
static volatile struct { UWORD ms, errors; } loading;          // how long it took, for the results page
static UWORD asked;
#include "title.h"
__attribute__((used)) void blank_done(void) {                  // the vertical blank, while loading
    hw.intreq = INTF_VERTB; hw.intreq = INTF_VERTB; fields++; if (showing.on) hint_tick(); disk_tick();
    if (disk.trouble != asked) { UWORD at = page_at; asked = disk.trouble; page_at = 220; put(4, asked ? "Is the Umbrage disk in the drive?" : "                                 "); page_at = at; }
}
static void load_hints(UWORD pages, UWORD n) {                   // and the title, if there is someone to see it. n: which hint comes up without it
    hw.dmacon = 0x7fff; clear_page(); show_page(); if (pages) hw.color[0] = 0; asked = 0; disk_raw = (UBYTE *)0x4000;                  // chip memory that setup() will use later
    *(volatile APTR *)0x64 = (APTR)disk_int; *(volatile APTR *)0x6c = (APTR)blank_int; fields = 0; showing.on = 0;
    hw.intreq = 0x7fff; hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB | INTF_DSKBLK;
    disk_on(); spinning = 1; disk_start(FIRST_SECTOR, pages ? HINT_SECTORS * 512UL + PACKED_TITLE : PACKED_HINTS, packed);   // the picture is only needed with the title
    if (pages) n = front_pages(); while (disk.busy) {}
    n = stage == VILLAGE ? HINTS - 1 : n % (HINTS - 1);            // the village's gates have a hint of their own, the last
#ifdef HINT
    n = HINT;                                                      // to look at one of them: make EXTRA=-DHINT=2
#endif
    unpack(packed + hint_at[n], (UBYTE *)HINT_AT); show_hint();
}
static UWORD half_flip(UWORD x) { x = x >> 8 | x << 8; return (x >> 4 & 0x0f0f) | (x << 4 & 0xf0f0); }   // the beast is kept half flipped: see "Flipping" in Technical
static void half_flip_all(UBYTE *d, ULONG bytes) { UWORD *p = (UWORD *)d; for (UWORD n = bytes >> 1; n; n--, p++) *p = half_flip(*p); }
static void go(UWORD sector, ULONG bytes) { while (disk.busy) {} disk_start(STAGE_SECTOR + sector, bytes, packed); }   // one after another, all to the same place
static SMALL void load_shared(void) {                           // the sound, the heroine, the beast and her brother
    UBYTE *work = packed + ((PACKED_2 + 1023) & ~511);
    enum { FREE_TO = 0x80000 - SOUND_BYTES - BEAST_BYTES - 72, WORK = PACKED_AT + PACKED_2 + 1024 };
    _Static_assert(PACKED_AT + PACKED_1 + 1024 + ALL_LINES * 4UL <= 0x80000 - SOUND_BYTES - 8 && PACKED_AT + PACKED_1 + 1024 + UNSOUND_WORK <= 0x80000 - SOUND_BYTES - 8 && PACKED_2 < PACKED_1 && WORK + BEAST_BYTES <= FREE_TO && WORK + BROTHER_BYTES <= FREE_TO, "no room to unpack");
    go(SECTOR_1, PACKED_1);
    UBYTE *after = packed + ((PACKED_1 + 1023) & ~511);                    // free for now: the packed data ends before it, and the sound starts after it
    unsound(packed + AT_SAMPLES, chip_samples, SOUND_BYTES, after, (const UBYTE *volatile *)&disk.arrived); for (UWORD i = 0; i < DRUM_BYTES; i++) soft_drums[i] = (BYTE)chip_samples[DRUMS_AT + i] >> 1;
    unpack(packed + AT_RIGHT, hero_bin); heroine(hero_bin, 0, (ULONG *)after);
    { unpack(packed + AT_LINES, after); const UBYTE *s = after; UWORD *d = beast_accents; for (UWORD i = 0; i < ALL_LINES; i++, s++) { *d++ = *s << 8 | s[ALL_LINES]; *d++ = s[ALL_LINES * 2UL] << 8 | s[ALL_LINES * 3UL]; } }   // here, as the second part has no room to spare
    { unpack(packed + AT_GUARDS, after); UBYTE *d = (UBYTE *)guard_bin; for (UWORD i = 0; i < GUARD_BYTES / 4; i++) for (UWORD k = 0; k < 4; k++) *d++ = after[k * (GUARD_BYTES / 4) + i]; }
    { unpack(packed + AT_LENT, after); UBYTE *d = (UBYTE *)lent_bin; for (UWORD i = 0; i < LENT_BYTES / 4; i++) for (UWORD k = 0; k < 4; k++) *d++ = after[k * (LENT_BYTES / 4) + i]; }
    unpack(packed + AT_LEFT, hero_left_bin);
    go(SECTOR_2, PACKED_2); heroine(hero_left_bin, hero_bin, (ULONG *)after);
    unpack(packed + AT_BEAST, work); figures(work, chip_beast, beast_size, sizeof beast_size / 2); half_flip_all(chip_beast, beast_frames[BF_STICK].ofs);   // but not what it throws: that is drawn as it is
    unpack(packed + AT_BROTHER, work); figures(work, brother_mem, brother_size, BROTHER_FRAMES);
}
static SMALL void load_stage(UWORD first, UWORD asks) {          // first: what the stages share has to be loaded too. asks: waits for fire at the end
    UWORD start = fields; if (!spinning) disk_on(); spinning = 1; if (first) load_shared();
    tower_in = T_OUT; const struct Place *p = &places[stage]; go(p->sector, p->packed); UWORD n = p->tiles, h = p->back_h; UBYTE *work = packed + ((p->packed + 1023) & ~511);
    chip_tiles = (UBYTE *)TILES_AT(n); chip_back = (UBYTE *)BACK_AT(n, h);   // the tiles, then the back layer: each is unpacked below the ones that are already in place
#define FITS(n, h, bytes, more) _Static_assert(PACKED_AT + bytes + 1024 + (n) * 96UL <= TILES_AT(n) && PACKED_AT + bytes + 1024 + (h) * (BACK_W / 4) <= BACK_AT(n, h) - (more), "no room to unpack")
    FITS(FOREST_TILES, FOREST_BACK_H, PACKED_FOREST, 0); _Static_assert(PACKED_AT + PACKED_VILLAGE + 1024 + BEAST_VILLAGE_BYTES <= BACK_AT(VILLAGE_TILES, VILLAGE_BACK_H) - SMOKE_BYTES - SMOKE_GAP && PACKED_AT + PACKED_VILLAGE + 1024 + VILLAGE_SECTIONS * SECTION_COLS * MAP_ROWS * 2UL <= BACK_AT(VILLAGE_TILES, VILLAGE_BACK_H) - SMOKE_BYTES - SMOKE_GAP, "no room to unpack the village");
    const UBYTE *s = work; if (stage == VILLAGE) unpack(packed + p->at_tiles, chip_tiles); else unpack(packed + p->at_tiles, work);   // the village's are packed as they are, as there is no room for a copy of them
    if (stage == FOREST) for (UWORD q = 0; q < 3; q++) for (UWORD x = 0; x < 2; x++) s = down(s, chip_tiles + q * 2 + x, 6, n * 16);
    if (stage == FOREST) { s = work; unpack(packed + p->at_back, work); for (UWORD x = 0; x < BACK_W / 8; x++) for (UWORD q = 0; q < 2; q++, s += h) for (UWORD at = x; at < BACK_ROW; at += BACK_W / 8) down(s, chip_back + 2 + q * BACK_ROW + at, BACK_ROW * 2, h); }   // the village's is in its tables
    if (stage == VILLAGE) memset(CHIP_SMOKE, 0, SMOKE_BYTES + SMOKE_GAP + 2);
    if (stage == FOREST) { unpack(packed + AT_FOREST_SOUND, chip_brambles); UBYTE *d = chip_beast - BEAST_FOREST_BYTES; unpack(packed + AT_FOREST_MORE, work); figures(work, d, forest_more_size, sizeof forest_more_size / 2); half_flip_all(d, beast_frames[BF_WHIRL].ofs - beast_frames[BF_STIR].ofs); }
    else { UBYTE *d = chip_beast - BEAST_VILLAGE_BYTES; unpack(packed + AT_VILLAGE_MORE, work); figures(work, d, village_more_size, sizeof village_more_size / 2); half_flip_all(d, beast_frames[BF_FLY].ofs - beast_frames[BF_SKIM].ofs);
        unpack(packed + AT_VILLAGE_FOG, work); d = (UBYTE *)fog_bin; for (UWORD i = 0; i < FOG_BYTES / 4; i++) for (UWORD k = 0; k < 4; k++) *d++ = work[k * (FOG_BYTES / 4) + i]; }
    unpack(packed + p->at_tables, (UBYTE *)&tables);
    unpack(packed + p->at_music, music_bin); unpack(packed + p->at_voice, chip_samples + VOICE_AT);   // its own music, and the one sample that only it has
    unpack(packed + p->at_map, work); n = p->sections * (SECTION_COLS * MAP_ROWS); for (UWORD i = 0; i < n; i++) map_bin[i] = work[i] << 8 | work[i + n];
    while (disk.busy) {}
    disk_off(); spinning = 0; loading.ms = (ULONG)(UWORD)(fields - start) * 1000 / 60; loading.errors = disk.errors;
    if (asks) { words(192, 0, press_fire); fire_pressed(1); while (!fire_pressed(0)) {} }
    hw.intena = 0x7fff; hw.intreq = 0x7fff;
    hw.dmacon = 0x7fff; for (UWORD i = 0; i < 8; i++) hw.spr[i].ctl = 0;   // no trace of the hint's sprites
}
