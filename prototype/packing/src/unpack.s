    .text
    .globl unz, unl4, unshr
# ---- bit-level LZ: a0 = packed, a1 = out
    .macro getbit
    add.b   %d0,%d0
    bne.s   9f
    move.b  (%a0)+,%d0
    addx.b  %d0,%d0
9:
    .endm
    .macro copyrun src
    cmp.w   #16,%d1
    bcs.s   7f
    move.w  %d1,%d3
    lsr.w   #3,%d3
    subq.w  #1,%d3
6:  .rept 8
    move.b  (\src)+,(%a1)+
    .endr
    dbra    %d3,6b
    and.w   #7,%d1
    beq.s   8f
7:  subq.w  #1,%d1
5:  move.b  (\src)+,(%a1)+
    dbra    %d1,5b
8:
    .endm
unz:
    movem.l %d2-%d4/%a2,-(%sp)
    moveq   #-128,%d0
    moveq   #-1,%d2
zlit:
    bsr     gamma
    copyrun %a0
    getbit
    bcs     zneu
    bsr     gamma
    lea     (%a1,%d2.l),%a2
    copyrun %a2
    getbit
    bcc.s   zlit
zneu:
    bsr     gamma
    cmp.w   #256,%d1
    beq.s   zend
    neg.w   %d1
    ext.l   %d1
    lsl.l   #7,%d1
    moveq   #0,%d4
    move.b  (%a0)+,%d4
    lsr.b   #1,%d4
    bcs.s   2f
    add.l   %d4,%d1
    move.l  %d1,%d2
    moveq   #1,%d1
1:  getbit
    addx.w  %d1,%d1
    getbit
    bcc.s   1b
    bra.s   3f
2:  add.l   %d4,%d1
    move.l  %d1,%d2
    moveq   #1,%d1
3:  addq.w  #1,%d1
    lea     (%a1,%d2.l),%a2
    copyrun %a2
    getbit
    bcs     zneu
    bra     zlit
zend:
    movem.l (%sp)+,%d2-%d4/%a2
    rts
gamma:
    moveq   #1,%d1
    bra.s   2f
1:  getbit
    addx.w  %d1,%d1
2:  getbit
    bcc.s   1b
    rts

# ---- byte-aligned LZ (LZ4 blocks): a0 = packed, a1 = out, d0 = packed bytes
unl4:
    movem.l %d2-%d5/%a2-%a3,-(%sp)
    lea     (%a0,%d0.l),%a3
    moveq   #0,%d2
    moveq   #15,%d5
4:  move.b  (%a0)+,%d2
    move.w  %d2,%d1
    lsr.w   #4,%d1
    beq.s   l4m
    cmp.w   %d5,%d1
    bne.s   2f
1:  moveq   #0,%d3
    move.b  (%a0)+,%d3
    add.w   %d3,%d1
    addq.b  #1,%d3
    beq.s   1b
2:  copyrun %a0
    cmp.l   %a3,%a0
    bcc.s   l4e
l4m:
    moveq   #0,%d3
    move.b  1(%a0),%d3
    lsl.w   #8,%d3
    move.b  (%a0),%d3
    addq.l  #2,%a0
    neg.l   %d3
    lea     (%a1,%d3.l),%a2
    move.w  %d2,%d1
    and.w   %d5,%d1
    cmp.w   %d5,%d1
    bne.s   2f
1:  moveq   #0,%d3
    move.b  (%a0)+,%d3
    add.w   %d3,%d1
    addq.b  #1,%d3
    beq.s   1b
2:  addq.w  #4,%d1
    copyrun %a2
    cmp.l   %a3,%a0
    bcs     4b
l4e:
    movem.l (%sp)+,%d2-%d5/%a2-%a3
    rts

# ---- range coder with adaptive contexts (Shrinkler data): a0 = packed, a1 = out
unshr:
    movem.l %d2-%d7/%a3-%a6,-(%sp)
    move.l  %a0,%a4
    move.l  %a1,%a5
    moveq   #0,%d2
    moveq   #1,%d3
    moveq   #1,%d4
    ror.l   #1,%d4
    move.w  #1535,%d6
1:  move.w  #0x8000,-(%sp)
    dbra    %d6,1b
    lea     2(%sp),%a3
    moveq   #0,%d6
slit:
    addq.b  #1,%d6
1:  bsr.s   rbit
    addx.b  %d6,%d6
    bcc.s   1b
    move.b  %d6,(%a5)+
    bsr.s   kind
    bcc.s   slit
    moveq   #-1,%d6
    bsr.s   rbit
    bcc.s   soff
slen:
    moveq   #4,%d6
    bsr.s   number
1:  move.b  (%a5,%d5.l),(%a5)+
    subq.l  #1,%d7
    bne.s   1b
    bsr.s   kind
    bcc.s   slit
soff:
    moveq   #3,%d6
    bsr.s   number
    moveq   #2,%d5
    sub.l   %d7,%d5
    bne.s   slen
    lea     3072(%sp),%sp
    movem.l (%sp)+,%d2-%d7/%a3-%a6
    rts
kind:
    move.l  %a5,%d1
    moveq   #1,%d6
    and.l   %d1,%d6
    lsl.w   #8,%d6
    bra.s   rbit
number:
    lsl.w   #8,%d6
1:  addq.b  #2,%d6
    bsr.s   rbit
    bcs.s   1b
    moveq   #1,%d7
    subq.b  #1,%d6
2:  bsr.s   rbit
    addx.l  %d7,%d7
    subq.b  #2,%d6
    bcc.s   2b
    rts
rread:
    add.l   %d4,%d4
    bne.s   1f
    move.l  (%a4)+,%d4
    addx.l  %d4,%d4
1:  addx.w  %d2,%d2
    add.w   %d3,%d3
rbit:
    tst.w   %d3
    bpl.s   rread
    lea     (%a3,%d6.l),%a1
    add.l   %d6,%a1
    move.w  (%a1),%d1
    lsr.w   #4,%d1
    sub.w   %d1,(%a1)
    add.w   (%a1),%d1
    mulu.w  %d3,%d1
    swap    %d1
    sub.w   %d1,%d2
    bcs.s   2f
    sub.w   %d1,%d3
    rts
2:  add.w   #0xfff,(%a1)
    move.w  %d1,%d3
    add.w   %d1,%d2
    rts

    .globl cols, lightf
# a0 = packed column, a1 = right-facing target, a2 = left-facing target, a3 = mirror table, d0 = lines / 4
cols:
    move.l  %d2,-(%sp)
    moveq   #0,%d1
    subq.w  #1,%d0
1:
    .irp k,0,4,8,12
    move.b  (%a0)+,%d1
    move.b  %d1,\k(%a1)
    move.b  (%a3,%d1.w),\k(%a2)
    .endr
    lea     16(%a1),%a1
    lea     16(%a2),%a2
    dbra    %d0,1b
    move.l  (%sp)+,%d2
    rts
    .macro solid pa,pb,r
    move.l  (\pa),\r
    or.l    (\pb),\r
    move.l  \r,%d7
    swap    %d7
    or.w    %d7,\r
    .endm
    .macro colour pa,pb,m,r
    moveq   #0,\r
    move.w  (\pa),%d2
    and.w   \m,%d2
    beq.s   3f
    addq.w  #1,\r
3:  move.w  2(\pa),%d2
    and.w   \m,%d2
    beq.s   3f
    addq.w  #2,\r
3:  move.w  (\pb),%d2
    and.w   \m,%d2
    beq.s   3f
    addq.w  #4,\r
3:  move.w  2(\pb),%d2
    and.w   \m,%d2
    beq.s   3f
    addq.w  #8,\r
3:
    .endm
    .macro pixels e,pa,pb,qa,qb
    tst.w   \e
    beq     9f
1:  move.w  \e,%d0
    neg.w   %d0
    and.w   \e,%d0
    eor.w   %d0,\e
    colour  \pa,\pb,%d0,%d1
    cmp.b   32(%a6),%d1
    bne.s   2f
    move.w  %d0,%d7
    add.w   %d7,%d7
    bcs.s   4f
    colour  \pa,\pb,%d7,%d6
    bra.s   5f
4:  moveq   #1,%d7
    colour  \qa,\qb,%d7,%d6
5:  tst.b   16(%a6,%d6.w)
    bne.s   8f
2:  move.b  (%a6,%d1.w),%d2
    beq.s   8f
    lsr.b   #1,%d2
    bcc.s   6f
    eor.w   %d0,(\pa)
6:  lsr.b   #1,%d2
    bcc.s   6f
    eor.w   %d0,2(\pa)
6:  lsr.b   #1,%d2
    bcc.s   6f
    eor.w   %d0,(\pb)
6:  lsr.b   #1,%d2
    bcc.s   8f
    eor.w   %d0,2(\pb)
8:  tst.w   \e
    bne     1b
9:
    .endm
# a0 = a frame as six sprites, d0 = lines, a1 = tables: colour changes, which colours are skin, the dark colour
lightf:
    movem.l %d2-%d7/%a2-%a6,-(%sp)
    move.l  %a1,%a6
    move.w  %d0,%d1
    lsl.w   #2,%d1
    lea     (%a0,%d1.w),%a1
    lea     (%a1,%d1.w),%a2
    lea     (%a2,%d1.w),%a3
    lea     (%a3,%d1.w),%a4
    lea     (%a4,%d1.w),%a5
    move.w  %d0,-(%sp)
0:  solid   %a0,%a1,%d0
    solid   %a2,%a3,%d1
    solid   %a4,%a5,%d2
    move.w  %d0,%d3
    move.w  %d1,%d4
    move.w  %d2,%d5
    lsr.w   #1,%d3
    roxr.w  #1,%d4
    roxr.w  #1,%d5
    and.w   %d0,%d3
    and.w   %d1,%d4
    and.w   %d2,%d5
    add.w   %d2,%d2
    addx.w  %d1,%d1
    addx.w  %d0,%d0
    not.w   %d0
    not.w   %d1
    not.w   %d2
    and.w   %d0,%d3
    and.w   %d1,%d4
    and.w   %d2,%d5
    pixels  %d3,%a0,%a1,%a0,%a1
    pixels  %d4,%a2,%a3,%a0,%a1
    pixels  %d5,%a4,%a5,%a2,%a3
    addq.l  #4,%a0
    addq.l  #4,%a1
    addq.l  #4,%a2
    addq.l  #4,%a3
    addq.l  #4,%a4
    addq.l  #4,%a5
    subq.w  #1,(%sp)
    bne     0b
    addq.l  #2,%sp
    movem.l (%sp)+,%d2-%d7/%a2-%a6
    rts

    .section .rodata
    .macro blob name file
    .balign 4
    .globl \name, \name\()_end
\name: .incbin "\file"
\name\()_end:
    .balign 4
    .endm
    blob hero_z "hero.z"
    blob beast_z "beast.z"
    blob brother_z "brother.z"
    blob tiles_z "tiles.z"
    blob back_z "back.z"
    blob hero_l4 "hero.l4"
    blob beast_l4 "beast.l4"
    blob brother_l4 "brother.l4"
    blob beast_shr "beast.shr"
    blob tiles_shr "tiles.shr"
