# Unpacks sound that sound.py packed, on a 68000. Call it through unsound.h, which makes the tables first. The format is in ../README.md.
#   a0 = the packed blocks, after the header, at an even address      a1 = where the samples go
#   a2 = 4 tables of codes, 2,048 bytes each: for the next 10 bits, how many of them the code takes, then the error
#   a4 = 8 guesses, 512 bytes each: what the last sample adds, then what the one before it adds
#   d0 = how many samples, an even number      a3 = the address of a pointer: nothing from there on has been loaded yet
#
# While it runs:
#   d5 = the bits. They are kept turned, so that the next 10 are always bits 10 to 1: ready to look up in a table of words, without shifting
#   d2 = how many bits of d5 are used, less 21. From 0 up, its first 16 are done with, and the next word goes in their place. At least 10 are always left to look up
#   d4, d6 = the last two samples, which take turns to be the last      d0 = the mask for the look-up      d3 = the length of a code      d7 = pairs left in the block
#   a4 = pairs left in all      a5, a6 = the two halves of this block's guess
# Most of the time goes on turning d5: 8 cycles, and 2 more for each bit.
    .text
    .globl unsound_blocks
    .macro refill                   | after an add to d2
    bmi.s   8f
    swap    %d5
    ror.l   %d2,%d5
    move.w  (%a0)+,%d5
    rol.l   %d2,%d5
    swap    %d5
    sub.b   #16,%d2
8:
    .endm
    .macro sample last, older       | the new sample takes the place of the older one
    move.w  %d5,%d1
    and.w   %d0,%d1
    move.b  (%a2,%d1.w),%d3
    move.b  1(%a2,%d1.w),%d1
    add.b   (%a6,\older\().w),%d1
    add.b   (%a5,\last\().w),%d1
    move.b  %d1,\older
    move.b  %d1,(%a1)+
    rol.l   %d3,%d5
    add.b   %d3,%d2
    refill
    .endm
    .macro sample0                  | guess 0 is just the last sample, so it needs no tables
    move.w  %d5,%d1
    and.w   %d0,%d1
    move.b  (%a2,%d1.w),%d3
    add.b   1(%a2,%d1.w),%d4
    move.b  %d4,(%a1)+
    rol.l   %d3,%d5
    add.b   %d3,%d2
    refill
    .endm
unsound_blocks:
    movem.l %d2-%d7/%a2-%a6,-(%sp)
    move.l  %a4,-(%sp)
    move.l  %a2,-(%sp)
    lsr.l   #1,%d0
    move.l  %d0,%a4
1:  lea     8(%a0),%a5
    cmp.l   (%a3),%a5
    bhi.s   1b
    move.l  (%a0)+,%d5
    ror.l   #5,%d5                  | by 21: the first bit goes to bit 10
    swap    %d5
    moveq   #-21,%d2
    moveq   #0,%d3
    moveq   #0,%d4
    moveq   #0,%d6
    move.w  #0x7fe,%d0
block:
    lea     96(%a0),%a5             | a block takes 81 bytes at most, and up to 4 are read ahead
1:  cmp.l   (%a3),%a5
    bhi.s   1b
    move.w  %d5,%d1                 | 2 bits: which codes. 3 bits: which guess
    move.w  %d1,%d3
    and.w   #0x600,%d3
    lsl.w   #2,%d3
    move.l  (%sp),%a2
    add.w   %d3,%a2
    moveq   #0,%d3
    and.w   #0x1c0,%d1
    rol.l   #5,%d5
    addq.b  #5,%d2
    refill
    moveq   #31,%d7
    cmp.l   #32,%a4
    bcc.s   1f
    move.w  %a4,%d7
    subq.w  #1,%d7
1:  lsl.w   #3,%d1
    beq     last_only
    move.l  4(%sp),%a5
    add.w   %d1,%a5
    lea     256(%a5),%a6
1:  sample  %d4,%d6
    sample  %d6,%d4
    dbra    %d7,1b
    bra     done
last_only:
    sample0
    sample0
    dbra    %d7,last_only
    move.b  -2(%a1),%d6             | the next block may need it
done:
    sub.l   #32,%a4
    cmp.l   #0,%a4
    bgt     block
    addq.l  #8,%sp
    movem.l (%sp)+,%d2-%d7/%a2-%a6
    rts
