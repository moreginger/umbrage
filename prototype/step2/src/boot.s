# The boot block. Kickstart loads it and calls it with a1 = a disk request, a6 = exec. It loads the program into chip memory
# with the system's own disk routines, takes over the machine and moves the program into the expansion. SIZE comes from the Makefile.
# Before that it checks the machine, and says so if the game can't run on it. "The wrong kind of Amiga" in Technical says why.
LOAD = 0x54000
    .ascii  "DOS\0"
    .long   0, 880
    move.l  %a1,%a2                 | the system's routines leave a2 to a4 alone
    lea     needed(%pc),%a3
1:  move.l  (%a3)+,%d0
    beq.s   region
    move.l  %d0,%a1
    jsr     -534(%a6)               | TypeOfMem: 0 if there is none
    tst.l   %d0
    bne.s   1b
    bra.s   sorry
region:                             | NTSC or PAL? Newer machines can be switched from one to the other, so try that before giving up
    moveq   #3,%d2
1:  bsr.s   lines
    bcs.s   load
    move.w  #0,0xdff1dc             | BEAMCON0: NTSC. The oldest chips don't have it, and nothing happens
    dbra    %d2,1b                  | it can take a picture or two to work
sorry:
    lea     intuition(%pc),%a1
    moveq   #0,%d0
    jsr     -552(%a6)               | OpenLibrary
    move.l  %d0,%a6
1:  moveq   #0,%d0
    lea     message(%pc),%a0
    moveq   #HIGH,%d1
    jsr     -90(%a6)                | DisplayAlert, until a mouse button is pressed
    bra.s   1b                      | there is nothing to go on to, so say it again
lines:                              | counts the lines of a picture, 263 or 313. Carry set: NTSC
    move.w  #0x4000,0xdff09a        | no interrupts, so that no line goes by unseen
1:  bsr.s   line
    cmp.w   #200,%d0
    bcc.s   1b
2:  bsr.s   line
    cmp.w   #288,%d0
    bcc.s   3f
    cmp.w   %d0,%d1                 | back at the top?
    bls.s   2b
    bsr.s   line                    | look again: the line is read in two halves, so 255 can look like 0 as it turns into 256
    cmp.w   #200,%d0
    bcc.s   2b
3:  move.w  #0xc000,0xdff09a
    cmp.w   #288,%d0
    rts
line:                               | d0 = the line the beam is on, d1 = what it was the time before
    move.w  %d0,%d1
    move.l  0xdff004,%d0
    lsr.l   #8,%d0
    and.w   #0x1ff,%d0
    rts
load:
    move.l  %a2,%a1
    move.w  #2,28(%a1)              | read
    move.l  #(SIZE+511)/512*512,36(%a1)
    move.l  #LOAD,40(%a1)           | free this early, and the program has to end below the stack: tools/disk.py checks that
    move.l  #1024,44(%a1)
    jsr     -456(%a6)               | DoIO
    tst.l   %d0
    bne.s   fail
    move.w  #0x7fff,0xdff09a        | the system's own data is about to be overwritten, so nothing may call it again
    move.w  #0x7fff,0xdff096
    move.w  #0,0xdff1dc             | NTSC again, in case the system has changed it back
    lea     1f(%pc),%a0
    move.l  %a0,0x80
    trap    #0
1:  move.w  #0x2700,%sr
    lea     0x7fffc,%sp
    lea     move(%pc),%a0           | newer Kickstarts can put this boot block in the expansion, so the loop that fills it has to run from somewhere else
    lea     0x7ff00,%a1
    moveq   #(moved-move)/2-1,%d0
1:  move.w  (%a0)+,(%a1)+
    dbra    %d0,1b
    lea     LOAD,%a0
    lea     0xc00000,%a1
    move.w  #(SIZE+3)/4-1,%d0
    jmp     0x7ff00
move:
    move.l  (%a0)+,(%a1)+
    dbra    %d0,move
    jmp     0xc00000
moved:
fail:
    moveq   #-1,%d0
    rts
needed:                             | near the end of the chip memory, and near both ends of the expansion: the system keeps a little for itself
    .long   0x70000, 0xc10000, 0xc78000, 0
HIGH = 62
.macro say x, y, more, text:vararg  | a line of the message: where it goes, on a screen 640 wide, and whether another follows
    .byte   (\x)>>8, (\x)&255, \y
    .asciz  \text
    .byte   \more
.endm
# at most 56 letters a line: Kickstart 1.3 writes them 10 dots wide here, and later ones 8
message:
    say     40, 18, 1, "UMBRAGE OF THE BEAST CANNOT RUN ON THIS AMIGA"
    say     40, 38, 1, "It needs an NTSC Amiga, at 60 Hz, with 512 KB of memory"
    say     40, 50, 0, "and the 512 KB expansion."
intuition:
    .asciz  "intuition.library"
    .even
