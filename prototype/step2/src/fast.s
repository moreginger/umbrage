# Time-critical routines. Called from C with registers set up in hw.h.
    .text
    .globl enter, copy_fast, ai_load

# Takes the machine from the system, whoever started us, and goes to game() with its own stack
enter:
    move.w  #0x7fff,0xdff09a
    lea     1f(%pc),%a0
    move.l  %a0,0x80
    trap    #0
1:  move.w  #0x2700,%sr
    lea     stack_end,%sp
    move.w  #0x2000,%sr
    jmp     game
    .bss
    .balign 4
    .space  4096
stack_end:
    .text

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

# a0 = source, a1 = target, d0 = longwords, less than 65536. Copies 48 bytes at a time, then the rest.
    .balign 4
copy_fast:
    sub.w   #12,%d0
    bcs.s   2f
    movem.l %d2-%d7/%a2-%a6,-(%sp)
1:  movem.l (%a0)+,%d1-%d7/%a2-%a6
    movem.l %d1-%d7/%a2-%a6,(%a1)
    lea     48(%a1),%a1
    sub.w   #12,%d0
    bcc.s   1b
    movem.l (%sp)+,%d2-%d7/%a2-%a6
2:  not.w   %d0                     | how many of the 11 below to leave out
    add.w   %d0,%d0
    jmp     3f(%pc,%d0.w)
3:  .rept 11
    move.l  (%a0)+,(%a1)+
    .endr
    rts

# play_op: a0 = struct Op (main.c), a1 = the field counter. Starts its blits, one or three, and notes where the beam was at the start of the last.
        .globl  play_op
play_op:
        tst.w   2(%a0)
        beq.s   play_copy
        movem.l 4(%a0),%d0-%d6             | con, masks, C, B, A, D, modulos of A and D
        move.l  36(%a0),%d7               | modulos of C and B
        lea     0xdff040,%a2
        tst.w   -62(%a2)
1:      btst    #6,-62(%a2)              | dmaconr: blitter busy
        bne.s   1b
        movem.l %d0-%d5,(%a2)
        move.l  %d7,32(%a2)
        move.l  %d6,36(%a2)
        cmp.w   #1,2(%a0)
        beq.s   4f
        moveq   #0,%d0
        move.w  40(%a0),%d0               | from plane to plane
        moveq   #0,%d1
        move.w  42(%a0),%d1
        moveq   #44,%d6
        moveq   #1,%d7
2:      move.w  32(%a0),24(%a2)
        add.l   %d0,%d2
        add.l   %d1,%d3
        add.l   %d6,%d5
3:      btst    #6,-62(%a2)
        bne.s   3b
        movem.l %d2-%d5,8(%a2)
        dbra    %d7,2b
4:      move.w  (%a1),44(%a0)
        move.l  -60(%a2),46(%a0)          | vposr
        move.w  32(%a0),24(%a2)
        rts
play_copy:
        movem.l 20(%a0),%d2-%d5           | A, D, modulos, size and top
        lea     0xdff040,%a2
        tst.w   -62(%a2)
1:      btst    #6,-62(%a2)
        bne.s   1b
        moveq   #-1,%d1
        move.l  #0x09f00000,%d0
        movem.l %d0-%d1,(%a2)
        move.l  %d4,36(%a2)
        movem.l %d2-%d3,16(%a2)
        swap    %d5
        move.w  %d5,24(%a2)
        rts

# Building the list. a0 = where the layer is, a1 = where the clean patch is, a2 = the next free struct Op: 50 bytes each. Where: base, y, split, total, line, row.

# The parts of a figure's old box that stick out from its new one, as plain copies from the patch. a3 = struct Box, d7 = gate and 0.
        .globl  fast_edges
fast_edges:
        move.l  %a5,-(%sp)
        move.l  (%a0),%a4                 | a4, a5 = where word 0 of the first line would be, in the layer and in the patch
        move.w  2(%a3),%d1
        move.w  6(%a3),%d3
        move.w  6(%a0),%d2
        add.w   4(%a0),%d2                | the line where the layer's memory starts again
        cmp.w   %d2,%d3
        ble.s   1f
        cmp.w   %d2,%d1
        blt     split_layer
        sub.l   8(%a0),%a4
1:      move.l  (%a1),%a5
        move.w  6(%a1),%d2
        add.w   4(%a1),%d2
        cmp.w   %d2,%d3
        ble.s   2f
        cmp.w   %d2,%d1
        blt     split_patch
        sub.l   8(%a1),%a5
2:      bsr.s   edges
        move.l  (%sp)+,%a5
        rts
# It goes over the end of one of the loops: do it in two halves. Whatever is left of the old box below the line is done on its own.
split_patch:
split_layer:
        lea     -16(%sp),%sp
        move.w  (%a3),(%sp)               | the top half: x, y, x2, line
        move.w  %d1,2(%sp)
        move.w  4(%a3),4(%sp)
        move.w  %d2,6(%sp)
        move.w  8(%a3),8(%sp)
        move.w  12(%a3),12(%sp)
        move.w  %d2,2(%a3)                | the bottom half
        move.w  10(%a3),%d0
        move.w  14(%a3),%d4
        cmp.w   %d2,%d0                   | top half: the new box, kept within it
        ble.s   1f
        move.w  %d2,10(%sp)
        bra.s   2f
1:      move.w  %d0,10(%sp)
        move.w  %d2,10(%a3)
2:      cmp.w   %d2,%d4
        bge.s   3f
        move.w  %d4,14(%sp)
        move.w  %d2,14(%a3)
        bra.s   4f
3:      move.w  %d2,14(%sp)
4:      move.l  %a3,-(%sp)
        lea     4(%sp),%a3
        bsr     fast_edges
        move.l  (%sp)+,%a3
        lea     16(%sp),%sp
        move.l  (%sp)+,%a5
        bra     fast_edges

edges:  move.w  2(%a3),%d1
        move.w  10(%a3),%d3
        sub.w   %d1,%d3
        ble.s   1f
        move.w  (%a3),%d0
        move.w  4(%a3),%d2
        sub.w   %d0,%d2
        move.w  10(%a3),2(%a3)
        bsr.s   piece
1:      move.w  14(%a3),%d1
        move.w  6(%a3),%d3
        sub.w   %d1,%d3
        ble.s   2f
        move.w  (%a3),%d0
        move.w  4(%a3),%d2
        sub.w   %d0,%d2
        move.w  %d1,6(%a3)
        bsr.s   piece
2:      move.w  (%a3),%d0
        move.w  8(%a3),%d2
        sub.w   %d0,%d2
        ble.s   3f
        move.w  2(%a3),%d1
        move.w  6(%a3),%d3
        sub.w   %d1,%d3
        ble.s   4f
        bsr.s   piece
3:      move.w  12(%a3),%d0
        move.w  4(%a3),%d2
        sub.w   %d0,%d2
        ble.s   4f
        move.w  2(%a3),%d1
        move.w  6(%a3),%d3
        sub.w   %d1,%d3
        bgt.s   piece
4:      rts
# One rectangle: d0-d3 = x, y, w, h
piece:  move.w  %d1,%d4
        sub.w   4(%a0),%d4
        mulu.w  12(%a0),%d4
        add.l   %a4,%d4
        sub.w   4(%a1),%d1
        mulu.w  12(%a1),%d1
        add.l   %a5,%d1
        add.w   %d0,%d0
        ext.l   %d0
        add.l   %d0,%d4
        add.l   %d0,%d1
        move.w  %d3,%d6
        add.w   %d6,%d6
        add.w   %d3,%d6
        lsl.w   #6,%d6
        or.w    %d2,%d6
        swap    %d6
        move.w  #0x7fff,%d6
        add.w   %d2,%d2
        move.w  14(%a1),%d5
        sub.w   %d2,%d5
        swap    %d5
        move.w  14(%a0),%d5
        sub.w   %d2,%d5
        move.l  %d7,(%a2)
        movem.l %d1/%d4-%d6,20(%a2)
        lea     50(%a2),%a2
        rts

# A big figure and the scenery behind it. a3 = struct Big, d0 = the top line of the view. With a1 = a0 it is masked onto what is there.
        .globl  fast_figure
fast_figure:
        move.l  %a5,-(%sp)
        move.l  (%a3),%a4
        moveq   #0,%d3
        moveq   #0,%d4
        move.b  12(%a3),%d3
        move.b  13(%a3),%d4
        move.w  %d4,%d5
        mulu.w  %d3,%d5
        lsr.w   #5,%d5
        move.w  10(%a3),%d6
        sub.w   %d0,%d6
        move.w  %d6,34(%a2)
        add.w   %d4,%d6
        cmp.w   #235,%d6
        ble.s   1f
        move.w  #235,%d6
1:      sub.w   %d5,%d6
        move.w  %d6,(%a2)
        move.w  #3,2(%a2)
        move.w  4(%a3),%d1
        add.w   8(%a4),%d1
        move.w  %d1,%d2
        asr.w   #4,%d2
        ror.w   #4,%d1
        and.w   #0xf000,%d1
        move.w  %d1,6(%a2)
        or.w    #0x0fca,%d1
        move.w  %d1,4(%a2)
        move.w  8(%a3),%d7
        sub.w   %d2,%d7                   | words cut off at the left
        move.w  %d7,%d5
        add.w   %d3,%d5
        cmp.w   12(%a4),%d5
        sle     %d5
        ext.w   %d5
        move.w  #-1,8(%a2)
        move.w  %d5,10(%a2)
        add.w   %d3,%d3
        move.w  12(%a4),%d6
        add.w   %d6,%d6
        move.w  14(%a1),40(%a2)
        move.w  %d6,42(%a2)
        move.w  %d6,%d5
        sub.w   %d3,%d5
        move.w  %d5,28(%a2)
        add.w   %d6,%d5
        add.w   %d6,%d5
        move.w  %d5,38(%a2)
        move.w  12(%a0),%d5
        sub.w   %d3,%d5
        move.w  %d5,30(%a2)
        move.w  12(%a1),%d5
        sub.w   %d3,%d5
        move.w  %d5,36(%a2)
        lsr.w   #1,%d3
        move.w  10(%a3),%d1
        move.w  %d1,%d5
        sub.w   6(%a3),%d5
        sub.w   10(%a4),%d5               | lines cut off at the top
        move.l  4(%a4),%a5
        move.l  (%a4),%a4
        add.w   %d7,%d7
        add.w   %d7,%a4
        add.w   %d7,%a5
        tst.w   %d5
        beq.s   2f
        mulu.w  %d6,%d5
        add.l   %d5,%a5
        add.l   %d5,%a4
        add.l   %d5,%a4
        add.l   %d5,%a4
2:      move.w  8(%a3),%d0
        add.w   %d0,%d0
3:      move.w  %d4,%d2                   | d0 = x in bytes, d1 = y, d3 = words, d4 = lines left, d6 = bytes in a row of the figure
        move.w  %d1,%d5
        sub.w   4(%a0),%d5
        move.w  %d1,%d7
        sub.w   4(%a1),%d7
        cmp.w   6(%a0),%d5
        bcc.s   4f
        move.w  6(%a0),%a3
        sub.w   %d5,%a3
        cmp.w   %a3,%d2
        ble.s   4f
        move.w  %a3,%d2
4:      cmp.w   6(%a1),%d7
        bcc.s   5f
        move.w  6(%a1),%a3
        sub.w   %d7,%a3
        cmp.w   %a3,%d2
        ble.s   5f
        move.w  %a3,%d2
5:      move.l  (%a0),%a3
        cmp.w   6(%a0),%d5
        bcs.s   6f
        sub.l   8(%a0),%a3
6:      mulu.w  12(%a0),%d5
        add.l   %d5,%a3
        add.w   %d0,%a3
        move.l  %a3,24(%a2)
        move.l  (%a1),%a3
        cmp.w   6(%a1),%d7
        bcs.s   7f
        sub.l   8(%a1),%a3
7:      mulu.w  12(%a1),%d7
        add.l   %d7,%a3
        add.w   %d0,%a3
        move.l  %a3,12(%a2)
        move.l  %a4,16(%a2)
        move.l  %a5,20(%a2)
        move.w  %d2,%d5
        lsl.w   #6,%d5
        or.w    %d3,%d5
        move.w  %d5,32(%a2)
        lea     50(%a2),%a2
        add.w   %d2,%d1
        sub.w   %d2,%d4
        beq.s   8f
        mulu.w  %d6,%d2
        add.l   %d2,%a5
        add.l   %d2,%a4
        add.l   %d2,%a4
        add.l   %d2,%a4
        move.l  -50(%a2),(%a2)
        move.l  -46(%a2),4(%a2)
        move.l  -42(%a2),8(%a2)
        move.l  -22(%a2),28(%a2)
        move.w  -16(%a2),34(%a2)
        move.l  -14(%a2),36(%a2)
        move.l  -10(%a2),40(%a2)
        bra     3b
8:      move.l  (%sp)+,%a5
        rts

# Small things. a0 = the layer, a1 = things (main.c), a3 = struct Big, a4 = where its save area is kept, d7 = its number.
# Stops with d7 at one that is cut off by the layer's edge or by the end of the layer's memory.
        .globl  fast_things
fast_things:
        movem.l %a5-%a6,-(%sp)
next:   cmp.w   20(%a1),%d7
        beq     stuck
        move.w  24(%a1),%d0
        btst    %d7,%d0
        beq     skip
        move.l  (%a3),%a5
        move.w  4(%a3),%d1
        add.w   8(%a5),%d1
        move.w  %d1,%d6                   | d6 = left edge in pixels
        move.w  12(%a5),%d2
        moveq   #15,%d3
        and.w   %d1,%d3
        beq.s   1f
        addq.w  #1,%d2
1:      asr.w   #4,%d1                    | d1, d2 = x, w in words
        cmp.w   16(%a0),%d1
        blt     stuck
        move.w  %d1,%d3
        add.w   %d2,%d3
        cmp.w   18(%a0),%d3
        bgt     stuck
        move.w  6(%a3),%d4
        add.w   10(%a5),%d4               | d4, d5 = first line, and the one after the last
        cmp.w   4(%a0),%d4
        blt     stuck
        move.w  %d4,%d5
        add.w   14(%a5),%d5
        cmp.w   20(%a0),%d5
        bgt     stuck
        move.w  16(%a1),%d0
        beq.s   4f
        move.l  12(%a1),%a6
2:      cmp.w   (%a6),%d3                 | does it touch a zone?
        ble.s   3f
        cmp.w   2(%a6),%d5
        ble.s   3f
        cmp.w   4(%a6),%d1
        bge.s   3f
        cmp.w   6(%a6),%d4
        bge.s   3f
        move.w  22(%a1),%d0
        bset    %d7,%d0
        move.w  %d0,22(%a1)
        bra     skip
3:      addq.l  #8,%a6
        subq.w  #1,%d0
        bne.s   2b
4:      move.w  %d4,%d3
        sub.w   4(%a0),%d3
        move.l  (%a0),%a6
        cmp.w   6(%a0),%d3
        bcs.s   5f
        sub.l   8(%a0),%a6
        bra.s   6f
5:      add.w   14(%a5),%d3
        cmp.w   6(%a0),%d3
        bhi     stuck
        sub.w   14(%a5),%d3
6:      mulu.w  12(%a0),%d3
        add.l   %d3,%a6
        add.w   %d1,%a6
        add.w   %d1,%a6                   | a6 = where it goes
        move.l  8(%a1),%a2                | remember the rectangle
        move.w  %d1,(%a2)+
        move.w  %d4,(%a2)+
        move.b  %d2,(%a2)+
        move.b  15(%a5),(%a2)+
        move.l  (%a4),(%a2)+
        clr.w   (%a2)+
        move.l  %a2,8(%a1)
        addq.w  #1,26(%a1)
        move.w  14(%a0),%d0
        sub.w   %d2,%d0
        sub.w   %d2,%d0                   | d0 = screen modulo
        move.w  14(%a5),%d3
        move.w  %d3,%d1
        add.w   %d3,%d3
        add.w   %d1,%d3
        lsl.w   #6,%d3
        or.w    %d2,%d3                   | d3 = size
        move.l  4(%a1),%a2                | and the blit that will put the scenery back
        move.l  (%a4),(%a2)+
        move.l  %a6,(%a2)+
        move.w  %d0,(%a2)+
        move.w  %d3,(%a2)+
        move.w  %d5,(%a2)+
        move.l  %a2,4(%a1)
        move.w  18(%a1),%d1
        sub.w   %d1,%d4
        sub.w   %d1,%d5
        cmp.w   #235,%d5
        ble.s   7f
        move.w  #235,%d5
7:      swap    %d5
        clr.w   %d5
        move.l  (%a1),%a2
        move.l  %d5,(%a2)                 | save
        move.l  %a6,20(%a2)
        move.l  (%a4),24(%a2)
        move.w  %d0,28(%a2)
        clr.w   30(%a2)
        move.w  %d3,32(%a2)
        move.w  #0x7fff,34(%a2)
        lea     50(%a2),%a2
        addq.w  #1,%d5
        move.l  %d5,(%a2)+                | draw
        moveq   #-1,%d5
        ror.w   #4,%d6
        and.w   #0xf000,%d6
        beq.s   8f
        clr.w   %d5
8:      move.w  %d6,%d1
        or.w    #0x0fca,%d1
        move.w  %d1,(%a2)+
        move.w  %d6,(%a2)+
        move.l  %d5,(%a2)+
        move.l  %a6,(%a2)+
        move.l  (%a5),(%a2)+
        move.l  18(%a5),(%a2)+
        move.l  %a6,(%a2)+
        move.w  12(%a5),%d1
        sub.w   %d2,%d1
        add.w   %d1,%d1                   | d1 = artwork modulo
        move.w  %d1,(%a2)+
        move.w  %d0,(%a2)+
        move.w  %d3,(%a2)+
        move.w  %d4,(%a2)+
        move.w  %d0,(%a2)+
        move.w  %d1,(%a2)+
        lea     10(%a2),%a2
        move.l  %a2,(%a1)
skip:   lea     20(%a3),%a3
        addq.l  #4,%a4
        addq.w  #1,%d7
        bra     next
stuck:  movem.l (%sp)+,%a5-%a6
        rts

# Put the scenery behind the small things back. a3 = just after the last struct Back, d1 = how many, d0 = the top line of the view
        .globl  fast_undo
fast_undo:
        lea     -14(%a3),%a3
        move.w  12(%a3),%d2
        sub.w   %d0,%d2
        cmp.w   #235,%d2
        ble.s   1f
        move.w  #235,%d2
1:      swap    %d2
        clr.w   %d2
        move.l  %d2,(%a2)
        move.l  (%a3),20(%a2)
        move.l  4(%a3),24(%a2)
        clr.w   28(%a2)
        move.l  8(%a3),30(%a2)            | modulo and size
        move.w  #0x7fff,34(%a2)
        lea     50(%a2),%a2
        subq.w  #1,%d1
        bne.s   fast_undo
        rts

# A big figure's old box, a3, less its new one, a4 (0 if it can't cover any of the old one). Only if all of the old box is in the layer and in the patch.
        .globl  fast_old
fast_old:
        movem.w (%a3),%d0-%d3
        cmp.w   16(%a0),%d0
        blt.s   9f
        cmp.w   4(%a0),%d1
        blt.s   9f
        cmp.w   18(%a0),%d2
        bgt.s   9f
        cmp.w   20(%a0),%d3
        bgt.s   9f
        cmp.w   16(%a1),%d0
        blt.s   9f
        cmp.w   4(%a1),%d1
        blt.s   9f
        cmp.w   18(%a1),%d2
        bgt.s   9f
        cmp.w   20(%a1),%d3
        bgt.s   9f
        move.l  %a4,%d4
        beq.s   1f
        movem.w (%a4),%d4-%d6/%a4
        cmp.w   %d2,%d4
        bge.s   1f
        cmp.w   %d3,%d5
        bge.s   1f
        cmp.w   %d0,%d6
        ble.s   1f
        cmp.w   %d1,%a4
        bgt.s   2f
1:      move.w  %d0,%d4                   | no overlap: all of it
        move.w  %d3,%d5
        move.w  %d2,%d6
        move.w  %d3,%a4
2:      movem.w %d0-%d6/%a4,-(%sp)
        move.l  %sp,%a3
        bsr     fast_edges
        lea     16(%sp),%sp
9:      rts

    .section .text.mix_fast,"ax"
# Adds an effect to the drums, 4 bytes at a time. Both are stored quiet enough that the sum can't go over. A byte can change its neighbour by 1,
# which can't be heard. a0 = where to, a1 = effect, a2 = drum, d0 = groups of 20 bytes
    .globl mix_fast
    .balign 4
mix_fast:
    subq.w  #1,%d0
1:  .rept 5
    move.l  (%a1)+,%d1
    add.l   (%a2)+,%d1
    move.l  %d1,(%a0)+
    .endr
    dbra    %d0,1b
    rts

# Unpacks a part of a ZX5 file (version 1 of the format, see ../../loader/zx5.c), and can carry on later: see tower.h. a0 = struct parcel: the bits, the three offsets used last, packed, out. d0 = where to stop, which it passes by at most one run
# It always stops after a run that was copied from what is there already. The first time, the bits start with a 0, as if there had been one
    .macro getbit
    add.b   %d0,%d0
    bne.s   9f
    move.b  (%a0)+,%d0
    addx.b  %d0,%d0
9:
    .endm
    .macro run src
    subq.w  #1,%d1
5:  move.b  (\src)+,(%a1)+
    dbra    %d1,5b
    .endm
| The lines of one of the beast's sprites, turned round to face left. a0: from, two words a line. a1: to, three words a line, of which the middle one is there already. a2: what each byte is backwards. d0: how many
    .globl  turn_lines
turn_lines:
    moveq   #0,%d1
    subq.w  #1,%d0
1:  move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),1(%a1)
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),(%a1)
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),5(%a1)
    move.b  (%a0)+,%d1
    move.b  (%a2,%d1.w),4(%a1)
    addq.l  #6,%a1
    dbra    %d0,1b
    rts
    .globl  unpack_some
unpack_some:
    movem.l %d2-%d7/%a2-%a3,-(%sp)
    move.l  %a0,%a3
    move.l  %d0,%d7
    movem.l (%a3),%d0/%d2/%d5/%d6/%a0-%a1
some:
    cmp.l   %d7,%a1
    bcc     some_done
    getbit
    bcs.s   some_other
    bsr     some_length
    run     %a0
    getbit
    bcs.s   some_other
some_again:
    bsr     some_length
    lea     (%a1,%d2.l),%a2
    run     %a2
    bra.s   some
some_other:
    getbit
    bcs.s   some_fresh
    getbit
    bcs.s   1f
    exg     %d2,%d5
    bra.s   some_again
1:  move.l  %d6,%d4
    move.l  %d5,%d6
    move.l  %d2,%d5
    move.l  %d4,%d2
    bra.s   some_again
some_fresh:
    getbit
    scs     %d4
    bsr     some_length
    cmp.w   #256,%d1
    beq.s   some_done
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
    run     %a2
    bra     some
some_done:
    movem.l %d0/%d2/%d5/%d6/%a0-%a1,(%a3)
    movem.l (%sp)+,%d2-%d7/%a2-%a3
    rts
some_length:
    moveq   #1,%d1
    bra.s   2f
1:  getbit
    addx.w  %d1,%d1
2:  getbit
    bcc.s   1b
    rts
