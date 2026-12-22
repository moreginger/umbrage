// Loader test for Umbrage: loads one stage's art from a floppy without the system, unpacks it as it arrives, checks it and shows the times.
#include <exec/types.h>
#include <hardware/custom.h>
#include <hardware/dmabits.h>
#include <hardware/intbits.h>
#define hw (*(volatile struct Custom *)0xdff000)
#define CIAA(r) (*(volatile UBYTE *)(0xbfe001 + (r) * 0x100))
#define CIAB(r) (*(volatile UBYTE *)(0xbfd000 + (r) * 0x100))
#define INLINE static inline __attribute__((always_inline))
#define ASM __asm
#include "gen.h"
#include "disk.h"
extern void disk_int(void), blank_int(void);
enum { T_MOTOR, T_HERO, T_LIT, T_REBUILD, T_REST, T_DISK, TIMES };
__attribute__((section(".data"))) volatile struct { ULONG magic; UWORD over, bad, runs; UWORD ms[TIMES]; ULONG errors, timeouts; UWORD fail_track, fail_times, fail_dead, hold; } res = { 0x554d4252, 0, 0, 0, {0}, 0, 0, 0, 0, 0, 0 };

// memory, all fixed: nothing else is running
#define CHIP(a) ((UBYTE *)(a))
enum { STAGE_SECTOR = 40 * 2 * 11 };
static UBYTE *const screen = CHIP(0x10000), *const raw = CHIP(0x14000), *const lit = CHIP(0x18000), *const beast = CHIP(0x28000), *const brother = CHIP(0x2d000), *const tiles = CHIP(0x30000), *const back = CHIP(0x38000), *const map = CHIP(0x3c000), *const work = CHIP(0x40000);
static UBYTE *const right = (UBYTE *)0xc00000, *const left = (UBYTE *)0xc00000 + OUT_RIGHT, *const packed = (UBYTE *)0xc00000 + OUT_RIGHT + OUT_LEFT;
static UBYTE mirror[256]; static volatile ULONG disk_time; static ULONG started;

void *memcpy(void *d, const void *s, unsigned long n) { UBYTE *a = d; const UBYTE *b = s; while (n--) { *a++ = *b++; ASM volatile("" : "+a"(a), "+a"(b)); } return d; }     // the empty line keeps the two pointers apart: see check.py
void *memset(void *d, int c, unsigned long n) { UBYTE *a = d; while (n--) *a++ = c; return d; }
static ULONG clock(void) { UWORD f, l; do { f = fields; l = (*(volatile ULONG *)0xdff004 >> 8) & 0x1ff; } while (f != fields); return (ULONG)f * 263 + l; }
__attribute__((used)) void blank_done(void) { hw.intreq = INTF_VERTB; hw.intreq = INTF_VERTB; fields++; if (!disk.busy && !disk_time) disk_time = clock(); disk_tick(); }

static void unpack(const UBYTE *s, UBYTE *d) {
    register const UBYTE *a0 ASM("a0") = s; register UBYTE *a1 ASM("a1") = d; register volatile void *a3 ASM("a3") = &disk.arrived;
    __asm volatile("jsr unpack" : "+a"(a0), "+a"(a1) : "a"(a3) : "d0", "d1", "cc", "memory");
}
static const UBYTE *down(const UBYTE *s, UBYTE *d, UWORD step, UWORD lines) {
    register const UBYTE *a0 ASM("a0") = s; register UBYTE *a1 ASM("a1") = d; register ULONG d0 ASM("d0") = lines, d1 ASM("d1") = step;
    __asm volatile("jsr down" : "+a"(a0), "+a"(a1), "+d"(d0), "+d"(d1) : : "cc", "memory"); return a0;
}
static const UBYTE *picture(const UBYTE *s, UBYTE *d, UWORD bytes, UWORD planes, UWORD lines) {     // from columns to interleaved bitplanes
    for (UWORD x = 0; x < bytes; x++) for (UWORD p = 0; p < planes; p++) s = down(s, d + p * bytes + x, bytes * planes, lines);
    return s;
}
static void figures(const UBYTE *s, UBYTE *d, const UBYTE *size, UWORD n) { while (n--) { UWORD w = *size++ * 2, h = *size++; s = picture(s, d, w, 3, h); d += w * 3 * h; } }
static void rebuild_heroine(void) {                             // "left" holds her as packed. Each frame is moved out of the way, then drawn both ways and lit
    UBYTE *r = right, *l = left; const UBYTE *m = lit; static ULONG one[TALLEST * 6];
    for (UWORD f = 0; f < FRAMES; f++) {
        UWORD h = heights[f], h4 = h * 4; ULONG *o = one; const ULONG *q = (const ULONG *)l; for (UWORD i = h * 6; i; i--) *o++ = *q++;
        const UBYTE *s = (const UBYTE *)one;
        for (UWORD c = 0; c < 6; c++) for (UWORD p = 0; p < 4; p++) {
            register const UBYTE *a0 ASM("a0") = s; register UBYTE *a1 ASM("a1") = r + ((c & 6) + (p >> 1)) * h4 + (p & 1) * 2 + (c & 1), *a2 ASM("a2") = l + ((4 - (c & 6)) + (p >> 1)) * h4 + (p & 1) * 2 + (~c & 1);
            register const UBYTE *a3 ASM("a3") = mirror; register ULONG d0 ASM("d0") = h >> 2; __asm volatile("jsr both" : "+a"(a0), "+a"(a1), "+a"(a2), "+d"(d0) : "a"(a3) : "d1", "cc", "memory"); s = a0;
        }
        for (UWORD way = 0; way < 2; way++) for (UWORD c = 0; c < 6; c++) {
            UBYTE *at = (way ? l : r) + (c & 6) * h4 + (c & 1); register const UBYTE *a0 ASM("a0") = m; register UBYTE *a1 ASM("a1") = at, *a2 ASM("a2") = at + h4;
            register const UBYTE *a3 ASM("a3") = lit_change; register ULONG d0 ASM("d0") = h; __asm volatile("jsr light" : "+a"(a0), "+a"(a1), "+a"(a2), "+d"(d0) : "a"(a3) : "d1", "cc", "memory"); m = a0;
        }
        r += h * 24; l += h * 24;
    }
}

// ---- a screen of text ----
static const UBYTE font[] = {
#embed "../../step2/build/font.bin"
};
static UWORD copper[] = { 0x100, 0x1200, 0x102, 0, 0x104, 0, 0x108, 0, 0x92, 0x38, 0x94, 0xd0, 0x8e, 0x2c81, 0x90, 0xf4c1, 0xe0, 1, 0xe2, 0, 0x180, 0x213, 0x182, 0xeca, 0xffff, 0xfffe };
static UWORD row;
static void text(UWORD x, const char *s) { UBYTE *d = screen + row * 400 + x; for (; *s; s++, d++) for (UWORD i = 0; i < 8; i++) d[i * 40] = font[(*s - 32) * 8 + i]; }
static void number(UWORD x, ULONG v) { char b[12]; WORD i = 11; b[i] = 0; UWORD n = v > 65535 ? 65535 : v; do { b[--i] = '0' + n % 10; n /= 10; } while (n); text(x - (11 - i), b + i); }
static void line(const char *s, ULONG v, const char *unit) { text(2, s); number(30, v); text(31, unit); row++; }
static UWORD ms(ULONG lines) { return lines * 1017 / 16000; }            // a line is 63.56 microseconds
static void check(const char *s, const UBYTE *p, ULONG n, ULONG want) {
    register const UBYTE *a0 ASM("a0") = p; register ULONG d0 ASM("d0") = n >> 1; __asm volatile("jsr sum" : "+a"(a0), "+d"(d0) : : "d1", "cc", "memory"); ULONG got = d0;
    text(2, s); if (got == want) text(24, "all right"); else { text(24, "WRONG"); res.bad++; } row++;
}
static void mark(UWORD i) { res.ms[i] = ms(clock() - started); }

int main(void) {
    CIAA(13) = 0x7f; CIAB(13) = 0x7f; for (UWORD i = 0; i < 256; i++) { UBYTE m = 0; for (UWORD b = 0; b < 8; b++) if (i >> b & 1) m |= 128 >> b; mirror[i] = m; }
    memset(screen, 0, 8000); UWORD *c = (UWORD *)0x8000; memcpy(c, copper, sizeof copper);
    *(volatile APTR *)0x64 = (APTR)disk_int; *(volatile APTR *)0x6c = (APTR)blank_int; disk_raw = raw;
    hw.cop1lc = (ULONG)c; hw.copjmp1 = 0; hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_COPPER | DMAF_RASTER; hw.intena = INTF_SETCLR | INTF_INTEN | INTF_VERTB | INTF_DSKBLK; ASM volatile("move.w #0x2000,%%sr" : : : "cc");
    for (;;) {
        memset(screen, 0, 8000); row = 1; text(2, "UMBRAGE LOADER TEST"); row += 2; text(2, "Loading..."); while (res.hold) {}
        disk_time = 1; res.bad = 0; disk.errors = disk.timeouts = 0; disk.fail_track = res.fail_track; disk.fail_times = res.fail_times; disk.fail_dead = res.fail_dead;
        for (UBYTE *p = right; p < packed + PACKED; p += 4) *(ULONG *)p = 0xdeadbeef;                   // so nothing is left from the last run
        fields = 0; started = clock(); disk_on(); mark(T_MOTOR); disk_start(STAGE_SECTOR, PACKED, packed); disk_time = 0;
        unpack(packed + AT_HERO, left); mark(T_HERO); unpack(packed + AT_LIT, lit); mark(T_LIT); rebuild_heroine(); mark(T_REBUILD);
        unpack(packed + AT_BEAST, work); figures(work, beast, beast_size, BEASTS); unpack(packed + AT_BROTHER, work); figures(work, brother, brother_size, BROTHERS);
        unpack(packed + AT_BACK, work); picture(work, back, 30, 2, BACK_H); unpack(packed + AT_MAP, work); for (UWORD i = 0; i < SIZE_MAP; i++) ((UWORD *)map)[i] = work[i] * 96;
        unpack(packed + AT_TILES, work); const UBYTE *s = work; for (UWORD p = 0; p < 3; p++) for (UWORD x = 0; x < 2; x++) s = down(s, tiles + p * 2 + x, 6, TILES * 16);
        mark(T_REST); while (!disk_time) {} res.ms[T_DISK] = ms(disk_time - started); disk_off(); res.errors = disk.errors; res.timeouts = disk.timeouts;
        text(2, "          "); check("Heroine, right", right, OUT_RIGHT, SUM_RIGHT); check("Heroine, left", left, OUT_LEFT, SUM_LEFT); check("Beast", beast, OUT_BEAST, SUM_BEAST); check("Brother", brother, OUT_BROTHER, SUM_BROTHER);
        check("Tiles", tiles, OUT_TILES, SUM_TILES); check("Back layer", back, OUT_BACK, SUM_BACK); check("Map", map, OUT_MAP, SUM_MAP); row++;
        line("Motor and first track", res.ms[T_MOTOR], "ms"); line("Disk finished", res.ms[T_DISK], "ms"); line("Heroine unpacked", res.ms[T_LIT], "ms"); line("Heroine rebuilt", res.ms[T_REBUILD], "ms"); line("Everything ready", res.ms[T_REST], "ms");
        line("Tracks read again", res.errors, ""); row++; text(2, "Fire to load it again");
        res.runs++; res.over = 1; while (res.over && (CIAA(0) & 0x80)) {} res.over = 0;
    }
}
