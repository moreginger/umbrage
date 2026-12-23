# The boot block. Kickstart loads it and calls it with a1 = a disk request, a6 = exec. It loads the program into chip memory
# with the system's own disk routines, takes over the machine and moves the program into the expansion. SIZE comes from the Makefile.
LOAD = 0x58000
    .ascii  "DOS\0"
    .long   0, 880
    move.w  #2,28(%a1)              | read
    move.l  #(SIZE+511)/512*512,36(%a1)
    move.l  #LOAD,40(%a1)           | free this early, and the program has to end below the stack: tools/disk.py checks that
    move.l  #1024,44(%a1)
    jsr     -456(%a6)               | DoIO
    tst.l   %d0
    bne.s   fail
    move.w  #0x7fff,0xdff09a        | the system's own data is about to be overwritten, so nothing may call it again
    move.w  #0x7fff,0xdff096
    lea     1f(%pc),%a0
    move.l  %a0,0x80
    trap    #0
1:  move.w  #0x2700,%sr
    lea     0x7fffc,%sp
    lea     LOAD,%a0
    lea     0xc00000,%a1
    move.w  #(SIZE+3)/4-1,%d0
2:  move.l  (%a0)+,(%a1)+
    dbra    %d0,2b
    jmp     0xc00000
fail:
    moveq   #-1,%d0
    rts
