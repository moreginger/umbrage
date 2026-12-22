// Reads the floppy without the system. It runs from interrupts, so the game can unpack one part while the next one loads.
//
//   disk_start(sector, bytes, where)    starts loading. "where" needs up to 511 spare bytes at the end, and can be any memory
//   disk.arrived                        everything below this address can be used. unpack() waits for it by itself
//   disk.busy                           not finished yet
//   disk.trouble                        nothing can be read: no disk, or the wrong one. It keeps trying, so the game only has to show a message
//
// It uses the disk and vertical blank interrupts and no timers: the music needs both of CIA B's.
enum { RAW = 12800, SECTORS = 11, MARGIN = 64, STEP = 48, SETTLE = 285 };         // in lines of the screen: 3 ms for each step, then 18 ms in all before reading
static volatile struct {
    UBYTE *arrived, *to; UWORD busy, trouble, track, first, last, need_first, need_last, got, tries, waiting, cylinder, moved; WORD side;
    ULONG errors, timeouts; UWORD fail_track, fail_times, fail_dead;            // the last three pretend sector 5 of a track is damaged, or the disk is missing, for testing
} disk;
static UBYTE *disk_raw;                                                         // chip memory
static volatile UWORD fields;

INLINE UWORD now(void) {                                                        // time in lines of the screen. Wraps after 4 seconds
    UWORD f, l; do { f = fields; l = (*(volatile ULONG *)0xdff004 >> 8) & 0x1ff; } while (f != fields); return f * 263 + l;
}
INLINE void wait_lines(UWORD n) { UBYTE l = hw.vhposr >> 8; while (n--) { while ((UBYTE)(hw.vhposr >> 8) == l) {} l = hw.vhposr >> 8; } }
#define DRIVE CIAB(1)                                                           // motor, four drives, side, direction, step
static void step(UWORD in) {
    if (in) DRIVE &= ~2; else DRIVE |= 2;
    DRIVE &= ~1; DRIVE |= 1; wait_lines(STEP);
}
static void home(void) { for (UWORD i = 0; i < 90 && (CIAA(0) & 0x10); i++) step(0); disk.cylinder = 0; }
static void move_to(UWORD track) {                                              // returns at once if only one step is needed: its time is waited out in read_track
    UWORD c = track >> 1; disk.side = track & 1;
    if (track & 1) DRIVE &= ~4; else DRIVE |= 4;
    if (c == disk.cylinder) return;
    if (c == disk.cylinder + 1) { DRIVE &= ~2; DRIVE &= ~1; DRIVE |= 1; disk.cylinder++; }
    else { wait_lines(SETTLE); while (disk.cylinder != c) { UWORD in = c > disk.cylinder; step(in); disk.cylinder += in ? 1 : -1; } }
    disk.moved = hw.vhposr >> 8 | 0x100;
}
static void read_track(void) {
    if (disk.moved) { wait_lines(SETTLE); disk.moved = 0; }
    hw.dsklen = 0x4000; hw.dskpt = disk_raw; hw.adkcon = 0x7f00; hw.adkcon = 0x9500; hw.dsksync = 0x4489; hw.intreq = INTF_DSKBLK; hw.dmacon = DMAF_SETCLR | DMAF_MASTER | DMAF_DISK;
    disk.waiting = 1; if (disk.fail_dead) { disk.fail_dead--; return; }
    hw.dsklen = 0x8000 | RAW / 2; hw.dsklen = 0x8000 | RAW / 2;
}
static UWORD call_head(const UWORD *p, UBYTE *track) {                          // which sector this is, or 99
    register const UWORD *a0 ASM("a0") = p; register ULONG d0 ASM("d0"); __asm volatile("jsr sector_head" : "+a"(a0), "=d"(d0) : : "d1", "a1", "cc", "memory");
    *track = d0 >> 16; return d0 >> 24 == 0xff && (UBYTE)(d0 >> 8) < SECTORS ? (UBYTE)(d0 >> 8) : 99;
}
static ULONG call_data(const UWORD *p, UBYTE *to) {
    register const UWORD *a0 ASM("a0") = p; register UBYTE *a1 ASM("a1") = to; register ULONG d0 ASM("d0"); __asm volatile("jsr sector_data" : "+a"(a0), "+a"(a1), "=d"(d0) : : "d1", "cc", "memory"); return d0;
}
__attribute__((used)) void disk_done(void) {                                    // a track has arrived
    hw.intreq = INTF_DSKBLK; if (!disk.waiting) return;
    hw.dsklen = 0x4000; disk.waiting = 0;
    UWORD track = disk.track, more = track < disk.last, t = now(); if (more) move_to(track + 1);        // the head moves on while this track is decoded
    UWORD damaged = track == disk.fail_track && disk.fail_times ? 5 : 99; if (damaged == 5) disk.fail_times--;
    UWORD a = track == disk.first ? disk.need_first : 0, b = track == disk.last ? disk.need_last : SECTORS - 1; const UWORD *p = (const UWORD *)disk_raw, *end = (const UWORD *)(disk_raw + RAW - 1080); UWORD all = 0;
    for (UWORD i = a; i <= b; i++) all |= 1 << i;
    while (p <= end && disk.got != all) {
        if (*p == 0x4489 || p == (const UWORD *)disk_raw) {
            while (*p == 0x4489) p++;
            if (p > end) break;
            UBYTE tr; UWORD s = call_head(p, &tr);
            if (s != 99 && s != damaged && tr == track) { if (s >= a && s <= b && !(disk.got >> s & 1) && !call_data(p, disk.to + (s - a) * 512)) disk.got |= 1 << s; p += 540; continue; }
        }
        p++;
    }
    if (disk.got == all) {
        disk.to += (b - a + 1) * 512; disk.got = disk.tries = disk.trouble = 0;
        if (!more) { disk.arrived = (UBYTE *)0x7fffffff; disk.busy = 0; return; }
        disk.arrived = disk.to - MARGIN; disk.track = track + 1;
    } else {
        disk.errors++; if (++disk.tries > 8) disk.trouble = 1;
        if (!(disk.tries & 3)) { wait_lines(SETTLE); home(); wait_lines(SETTLE); }                      // lost? Find track 0 and come back
        move_to(track);
    }
    if (disk.moved) { t = now() - t; if (t < SETTLE) wait_lines(SETTLE - t); disk.moved = 0; }           // usually over already
    read_track();
}
static void disk_tick(void) {                                                   // from the vertical blank: a second without data means there is no disk
    if (disk.waiting && ++disk.waiting > 60) { disk.waiting = 0; hw.dsklen = 0x4000; disk.timeouts++; disk.trouble = 1; home(); disk.moved = 1; move_to(disk.track); read_track(); }
}
static void disk_on(void) {                                                     // the motor needs about half a second
    DRIVE = 0xff; DRIVE = 0x7f; DRIVE = 0x77;
    for (UWORD i = 0; i < 10 && (CIAA(0) & 0x20); i++) wait_lines(1000);
    home(); wait_lines(SETTLE);
}
static void disk_off(void) { DRIVE = 0xff; DRIVE = 0xf7; DRIVE = 0xff; }
static void disk_start(UWORD sector, ULONG bytes, UBYTE *where) {
    UWORD end = sector + ((bytes + 511) >> 9) - 1; disk.arrived = where - MARGIN; disk.to = where; disk.got = disk.tries = disk.trouble = 0; disk.busy = 1;
    disk.track = disk.first = sector / SECTORS; disk.need_first = sector % SECTORS; disk.last = end / SECTORS; disk.need_last = end % SECTORS; move_to(disk.track); read_track();
}
