# Time-critical routines. Called from C with registers set up in hw.h.
    .text
    .globl flip_rows, copy_fast, flip_hero, ai_load

# Work of a known size: 40 cycles a turn if the memory were free. d0 = turns, a0 = a word to read
    .balign 4
ai_load:
    subq.w  #1,%d0
1:  move.w  (%a0),%d1
    add.w   %d1,%d2
    lsl.w   #2,%d1
    sub.w   %d2,%d3
    cmp.w   %d3,%d2
    dbra    %d0,1b
    rts

# a0 = source, a1 = target, d0 = longwords. Copies 32 bytes at a time, then the rest.
    .balign 4
copy_fast:
    movem.l %d2-%d7/%a2-%a3,-(%sp)
    move.w  %d0,-(%sp)
    lsr.w   #3,%d0
    beq.s   2f
    subq.w  #1,%d0
    move.w  %d0,%a3
1:  movem.l (%a0)+,%d0-%d7
    movem.l %d0-%d7,(%a1)
    lea     32(%a1),%a1
    move.w  %a3,%d0
    subq.w  #1,%a3
    tst.w   %d0
    bne.s   1b
2:  move.w  (%sp)+,%d0
    and.w   #7,%d0
    beq.s   4f
    subq.w  #1,%d0
3:  move.l  (%a0)+,(%a1)+
    dbra    %d0,3b
4:  movem.l (%sp)+,%d2-%d7/%a2-%a3
    rts

# Mirrors rows of bitplane data. a0 = source, a1 = target, a2 = table of mirrored bytes, d0 = rows, d1 = words a row (1 to 8)
    .balign 4
flip_rows:
    movem.l %d2-%d4/%a3,-(%sp)
    move.w  %d1,%d2
    add.w   %d2,%d2                 | bytes a row
    moveq   #8,%d3
    sub.w   %d1,%d3
    lsl.w   #2,%d3
    move.w  %d3,%d4
    add.w   %d3,%d3
    add.w   %d4,%d3                 | 12 bytes of code a word: skip the ones not needed
    lea     2f(%pc,%d3.w),%a3
    moveq   #0,%d1
    subq.w  #1,%d0
    move.w  %d2,%d4
    add.w   %d4,%d4
    add.w   %d2,%a1
    jmp     (%a3)
1:  jmp     (%a3)
2:  .rept 8
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),-(%a1)
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),-(%a1)
    .endr
    add.w   %d4,%a1
    dbra    %d0,1b
    movem.l (%sp)+,%d2-%d4/%a3
    rts

# Mirrors one sprite of the heroine. a0 = source, a1 = target, a2 = table, d0 = groups of 4 lines
    .balign 4
flip_hero:
    subq.w  #1,%d0
    moveq   #0,%d1
1:
    .set    k,0
    .rept 8
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),k+1(%a1)
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),k(%a1)
    .set    k,k+2
    .endr
    lea     16(%a1),%a1
    dbra    %d0,1b
    rts
