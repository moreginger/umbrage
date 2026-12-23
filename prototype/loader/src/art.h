// Unpacks art from the disk and puts it back in the game's order. unpack() waits by itself for what is still loading.
// "heights", FRAMES and TALLEST describe the heroine: the script that packs the art writes them.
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
#ifndef PAIRS
#define PAIRS(f) 3                                             // how many pairs of sprites each frame takes
#endif
static void heroine(UBYTE *d) {                                // she is unpacked where she ends up. Each frame is moved out of the way, then put back in the order the sprites need
    static ULONG one[TALLEST * 6];
    for (UWORD f = 0; f < FRAMES; f++) {
        UWORD h = heights[f], h4 = h * 4, n = PAIRS(f) * 2; ULONG *o = one; const ULONG *q = (const ULONG *)d; for (UWORD i = h * n; i; i--) *o++ = *q++;
        register const UBYTE *a0 ASM("a0") = (const UBYTE *)one;
        for (UWORD c = 0; c < n; c++) for (UWORD p = 0; p < 4; p++) {
            register UBYTE *a1 ASM("a1") = d + ((c & 6) + (p >> 1)) * h4 + (p & 1) * 2 + (c & 1); register ULONG d0 ASM("d0") = h >> 2;
            __asm volatile("jsr down4" : "+a"(a0), "+a"(a1), "+d"(d0) : : "cc", "memory");
        }
        d += h4 * n;
    }
}
