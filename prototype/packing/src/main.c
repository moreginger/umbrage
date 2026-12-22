#include "support/gcc8_c_support.h"
#include <proto/exec.h>
#include <exec/execbase.h>
#include <hardware/custom.h>
#include <hardware/dmabits.h>
#include "gen.h"
struct ExecBase *SysBase;
#define hw (*(volatile struct Custom *)0xdff000)
#define CIAB(r) (*(volatile UBYTE *)(0xbfd000 + (r) * 0x100))
extern const UBYTE hero_z[],beast_z[],brother_z[],tiles_z[],back_z[],hero_l4[],hero_l4_end[],beast_l4[],beast_l4_end[],brother_l4[],brother_l4_end[],beast_shr[],tiles_shr[];
volatile struct { UWORD over, bad; ULONG t[16], sum[16]; } res = {0,0,{0},{0}};
static ULONG now(void) { UBYTE a,b,c,d; do { b=CIAB(7); a=CIAB(6); d=CIAB(5); c=CIAB(4); } while (b!=CIAB(7)||a!=CIAB(6)||d!=CIAB(5)); return ~((ULONG)b<<24|(ULONG)a<<16|d<<8|c); }
static ULONG sum(const UBYTE *p, ULONG n) { ULONG s=0; const UWORD *w=(const UWORD*)p; for(n>>=1;n;n--) s=(s<<1)+(s>>31)+*w++; return s; }
static UWORD k; static ULONG t0;
static void begin(void){ t0=now(); }
static void end(const UBYTE*p,ULONG n){ res.t[k]=now()-t0; if(p) res.sum[k]=sum(p,n); k++; }
static void U(void(*f)(void),const UBYTE*s,UBYTE*d,ULONG n){ register const UBYTE*a0 ASM("a0")=s; register UBYTE*a1 ASM("a1")=d; register ULONG d0 ASM("d0")=n; register void*a3 ASM("a3")=f; __asm volatile("jsr (%3)":"+a"(a0),"+a"(a1),"+d"(d0):"a"(a3):"d1","cc","memory"); }
extern void unz(void),unl4(void),unshr(void);
static UBYTE mirror[256];
extern void cols(void),lightf(void);
static UBYTE tab[34];
static void lit(UBYTE*p,UWORD h){ register UBYTE*a0 ASM("a0")=p; register UBYTE*a1 ASM("a1")=tab; register ULONG d0 ASM("d0")=h; __asm volatile("jsr lightf":"+a"(a0),"+a"(a1),"+d"(d0)::"d1","cc","memory"); }
static void hero(const UBYTE *s, UBYTE *r, UBYTE *l) {
    for(UWORD i=0;i<16;i++){ tab[i]=i^sun[i]; tab[16+i]=skin[i]; } tab[32]=DARK;
    for (UWORD f=0; f<FRAMES; f++) { UWORD h=heights[f], h4=h*4;
        for (UWORD w=0;w<3;w++) for (UWORD c=0;c<2;c++) for (UWORD p=0;p<4;p++) {
            register const UBYTE*a0 ASM("a0")=s; register UBYTE*a1 ASM("a1")=r+(2*w+(p>>1))*h4+(p&1)*2+c; register UBYTE*a2 ASM("a2")=l+(2*(2-w)+(p>>1))*h4+(p&1)*2+(1-c); register const UBYTE*a3 ASM("a3")=mirror; register ULONG d0 ASM("d0")=h>>2;
            __asm volatile("jsr cols":"+a"(a0),"+a"(a1),"+a"(a2),"+d"(d0):"a"(a3):"d1","cc","memory"); s=a0; }
        lit(r,h); lit(l,h); r+=h*24; l+=h*24;
    }
}
int main(void) {
    SysBase = *(struct ExecBase **)4UL; UBYTE *work=AllocMem(121000,MEMF_CHIP), *r=AllocMem(120192,MEMF_FAST), *l=AllocMem(120192,MEMF_FAST);
    if(!r||!l||!work){res.bad=1;res.over=1;for(;;);}
    Forbid(); hw.intena=0x7fff; hw.dmacon=0x7fff; (void)CIAB(13);
    CIAB(14)=0; CIAB(15)=0; for(UWORD i=4;i<8;i++) CIAB(i)=0xff; CIAB(15)=0x51; CIAB(14)=0x11;
    for (UWORD i=0;i<256;i++) { UBYTE m=0; for (UWORD b=0;b<8;b++) if(i>>b&1) m|=128>>b; mirror[i]=m; }
    begin(); U(unz,hero_z,work,0); end(work,120192);
    begin(); hero(work,r,l); end(r,120192); k--; res.sum[15]=sum(l,120192); k++;
    begin(); U(unl4,hero_l4,work,hero_l4_end-hero_l4); end(work,120192);
    begin(); U(unz,beast_z,work,0); end(work,19440);
    begin(); U(unl4,beast_l4,work,beast_l4_end-beast_l4); end(work,19440);
    begin(); U(unshr,beast_shr,work,0); end(work,19440);
    begin(); U(unz,brother_z,work,0); end(work,5676);
    begin(); U(unz,tiles_z,work,0); end(work,22752);
    begin(); U(unshr,tiles_shr,work,0); end(work,22752);
    begin(); U(unz,back_z,work,0); end(work,15360);

    res.over=1; for(;;);
}
