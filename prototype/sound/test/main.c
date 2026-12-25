// Unpacks every sound in cases.h on the A500 and times it. ../test.py reads the results from memory and checks them.
#include <exec/types.h>
#include <hardware/custom.h>
#define hw (*(volatile struct Custom *)0xdff000)
#include "../src/unsound.h"
#include "cases.h"
__attribute__((section(".data"))) volatile struct { ULONG magic, lines[CASES]; UWORD over; } res = { 0x554d5344, { 0 }, 0 };
static UWORD work[UNSOUND_WORK / 2];
static volatile ULONG passed;
__attribute__((interrupt)) void blank(void) { hw.intreq = 0x20; hw.intreq = 0x20; passed++; }
int main(void) {
    static const UBYTE *const everything = (const UBYTE *)0xffffffff; UBYTE *out = (UBYTE *)0xc00000;
    APTR *volatile vectors = 0; vectors[0x6c / 4] = (APTR)blank; hw.intreq = 0x7fff; hw.intena = 0xc020; __asm volatile("move.w #0x2000,%sr");
    for (UWORD i = 0; i < CASES; i++) {
        for (UWORD k = 0; k < 8; k++) out[samples[i] + k] = 0xa5;                                      // nothing may be written after the end
        ULONG from = passed * 263 + ((*(volatile ULONG *)0xdff004 >> 8) & 0x1ff); unsound(packed + at[i], out, samples[i], work, (const UBYTE *volatile *)&everything);
        res.lines[i] = passed * 263 + ((*(volatile ULONG *)0xdff004 >> 8) & 0x1ff) - from; out += samples[i] + 8;
    }
    res.over = 1; for (;;) {}
}
