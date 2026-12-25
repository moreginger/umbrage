# The parts of the loader that need to be fast. Registers are set up in art.h and disk.h.
    .text
    .globl sector_data, sector_head, unpack, down, down4, down4_mirror, disk_int, blank_int, sum
    .extern disk_done, blank_done
disk_int:
    movem.l %d0-%d7/%a0-%a6,-(%sp)
    jsr     disk_done
    movem.l (%sp)+,%d0-%d7/%a0-%a6
    rte
blank_int:
    movem.l %d0-%d1/%a0-%a1,-(%sp)
    jsr     blank_done
    movem.l (%sp)+,%d0-%d1/%a0-%a1
    rte

# a0 = just after the sync words. Returns the header (0xff, track, sector, sectors to the gap) in d0, or 0 if it is damaged
sector_head:
    movem.l %d2-%d4,-(%sp)
    move.l  #0x55555555,%d4
    moveq   #0,%d2
    moveq   #9,%d3
    move.l  %a0,%a1
1:  move.l  (%a1)+,%d1
    eor.l   %d1,%d2
    dbra    %d3,1b
    and.l   %d4,%d2
    move.l  (%a1)+,%d0
    move.l  (%a1)+,%d1
    and.l   %d4,%d0
    and.l   %d4,%d1
    add.l   %d0,%d0
    or.l    %d1,%d0
    cmp.l   %d0,%d2
    bne.s   2f
    move.l  (%a0),%d0
    move.l  4(%a0),%d1
    and.l   %d4,%d0
    and.l   %d4,%d1
    add.l   %d0,%d0
    or.l    %d1,%d0
    bra.s   3f
2:  moveq   #0,%d0
3:  movem.l (%sp)+,%d2-%d4
    rts

# a0 = just after the sync words, a1 = where the 512 bytes go. Returns 0 in d0 if they are right
sector_data:
    movem.l %d2-%d4,-(%sp)
    lea     48(%a0),%a0
    move.l  #0x55555555,%d4
    move.l  (%a0)+,%d2
    move.l  (%a0)+,%d1
    and.l   %d4,%d2
    and.l   %d4,%d1
    add.l   %d2,%d2
    or.l    %d1,%d2
    moveq   #63,%d3
1:
    .rept 2
    move.l  (%a0)+,%d0
    move.l  508(%a0),%d1
    and.l   %d4,%d0
    and.l   %d4,%d1
    eor.l   %d0,%d2
    eor.l   %d1,%d2
    add.l   %d0,%d0
    or.l    %d1,%d0
    move.l  %d0,(%a1)+
    .endr
    dbra    %d3,1b
    move.l  %d2,%d0
    movem.l (%sp)+,%d2-%d4
    rts

# ---- Unpacking ZX5 files (version 1 of the format, see ../zx5.c), while the rest may still be loading. a0 = packed, a1 = out, a3 = where to find how far the disk has got
# d0 = the bits, with a 1 after the last of them. d2, d5, d6 = the three offsets used last, as negative numbers. d1 = a length
    .macro getbit
    add.b   %d0,%d0
    bne.s   9f
    move.b  (%a0)+,%d0
    addx.b  %d0,%d0
9:
    .endm
    .macro arrived reg              | wait until the disk has got this far
4:  cmp.l   (%a3),\reg
    bhi.s   4b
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
unpack:
    movem.l %d2-%d6/%a2,-(%sp)
    moveq   #-128,%d0
    moveq   #-1,%d2
    moveq   #-1,%d5
    moveq   #-1,%d6
literals:
    arrived %a0
    bsr     gamma
    lea     (%a0,%d1.l),%a2
    arrived %a2
    copyrun %a0
    getbit
    bcs.s   other
again:
    bsr     gamma
    lea     (%a1,%d2.l),%a2
    copyrun %a2
    getbit
    bcc     literals
other:
    getbit
    bcs.s   fresh
    getbit
    bcs.s   1f
    exg     %d2,%d5
    bra.s   again
1:  move.l  %d6,%d4
    move.l  %d5,%d6
    move.l  %d2,%d5
    move.l  %d4,%d2
    bra.s   again
fresh:
    arrived %a0
    getbit
    scs     %d4
    bsr     gamma
    cmp.w   #256,%d1
    beq     over
    move.l  %d5,%d6
    move.l  %d2,%d5
    neg.w   %d1
    ext.l   %d1
    lsl.l   #8,%d1
    move.b  (%a0)+,%d1
    move.l  %d1,%d2
    moveq   #1,%d1
    tst.b   %d4
    bne.s   3f
1:  getbit
    addx.w  %d1,%d1
    getbit
    bcc.s   1b
3:  addq.w  #1,%d1
    lea     (%a1,%d2.l),%a2
    copyrun %a2
    getbit
    bcs     other
    bra     literals
over:
    movem.l (%sp)+,%d2-%d6/%a2
    rts
gamma:
    moveq   #1,%d1
    bra.s   2f
1:  getbit
    addx.w  %d1,%d1
2:  getbit
    bcc.s   1b
    rts

# ---- Putting the art back in the game's order ----
# a0 = a packed column, a1 = where its first byte goes, d1 = bytes from one line to the next, d0 = lines
down:
    subq.w  #1,%d0
1:  move.b  (%a0)+,(%a1)
    add.w   %d1,%a1
    dbra    %d0,1b
    rts
# The same for the heroine, whose sprites have 4 bytes from one line to the next. d0 = lines / 4
down4:
    subq.w  #1,%d0
1:  move.b  (%a0)+,(%a1)
    move.b  (%a0)+,4(%a1)
    move.b  (%a0)+,8(%a1)
    move.b  (%a0)+,12(%a1)
    lea     16(%a1),%a1
    dbra    %d0,1b
    rts
# a0 = data, d0 = words. A checksum, for the test
sum:
    movem.l %d2-%d3,-(%sp)
    move.l  %d0,%d2
    moveq   #0,%d0
    moveq   #0,%d1
    moveq   #0,%d3
1:  move.w  (%a0)+,%d1
    add.l   %d0,%d0
    bcc.s   2f
    addq.l  #1,%d0
2:  add.l   %d1,%d0
    subq.l  #1,%d2
    bne.s   1b
    movem.l (%sp)+,%d2-%d3
    rts

# like down4, but the data is what differs from the mirror image of a2. a3 = table of mirrored bytes
down4_mirror:
    movem.l %d2-%d3,-(%sp)
    moveq   #0,%d1
    subq.w  #1,%d0
1:  .irp k,0,4,8,12
    move.b  \k(%a2),%d1
    move.b  (%a3,%d1.w),%d2
    move.b  (%a0)+,%d3
    eor.b   %d3,%d2
    move.b  %d2,\k(%a1)
    .endr
    lea     16(%a1),%a1
    lea     16(%a2),%a2
    dbra    %d0,1b
    movem.l (%sp)+,%d2-%d3
    rts
