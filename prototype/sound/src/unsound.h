// Unpacks sound that ../sound.py packed. It is for GCC on a 68000, and needs only the Amiga's UBYTE, WORD, UWORD and ULONG. See ../README.md.
enum { UNSOUND_WORK = 4 * 2048 + 8 * 512, UNSOUND_HEADER = 16 + 512 };
// packed: at an even address. out: where the samples go. samples: how many, an even number. work: UNSOUND_WORK bytes at an even address, free again afterwards.
// loaded: where to find how far the packed data has got, so it can start before everything is there. It waits until 96 bytes past what it needs are in.
// When everything is there already, point it at an address that is higher than any memory.
static __attribute__((noinline)) void unsound(const UBYTE *packed, UBYTE *out, ULONG samples, void *work, const UBYTE *volatile *loaded) {
    while (*loaded < packed + UNSOUND_HEADER) {}
    const UBYTE *p = packed + 16; for (UWORD k = 0; k < 4; k++) {                                          // the code tables: each code fills every place that starts with it
        UBYTE length[256]; UWORD at[17] = { 0 }, sum = 0; for (UWORD v = 0; v < 256; p++) { UWORD l = *p >> 4; at[l]++; length[v++] = l; l = *p & 15; at[l]++; length[v++] = l; }
        for (UWORD l = 1; l <= 10; l++) { UWORD n = at[l] << (10 - l); at[l] = sum; sum += n; }           // where the codes of each length start
        for (UWORD v = 0; v < 256; v++) { UWORD l = length[v]; if (!l) continue; UWORD *t = (UWORD *)work + k * 1024 + at[l], n = 1024 >> l, x = l << 8 | v; at[l] += n; do *t++ = x; while (--n); }
    }
    UBYTE *g = (UBYTE *)work + 4 * 2048; for (UWORD k = 0; k < 16; k++) {                                                                     // a weight times every sample, 0 to 127 and then -128 to -1
        WORD weight = (BYTE)packed[k], sum = 32; for (UWORD x = 0; x < 256; x++) { if (x == 128) sum = 32 - 128 * weight; *g++ = sum >> 6; sum += weight; } }
    register const UBYTE *a0 __asm("a0") = packed + UNSOUND_HEADER; register UBYTE *a1 __asm("a1") = out; register void *a2 __asm("a2") = work; register void *a4 __asm("a4") = (UBYTE *)work + 4 * 2048;
    register const UBYTE *volatile *a3 __asm("a3") = loaded; register ULONG d0 __asm("d0") = samples;
    __asm volatile("jsr unsound_blocks" : "+a"(a0), "+a"(a1), "+d"(d0) : "a"(a2), "a"(a3), "a"(a4) : "d1", "cc", "memory");
}
