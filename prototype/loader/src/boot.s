# The boot block. Kickstart loads it and calls it with a1 = a disk request, a6 = exec. It loads the program with the
# system's own disk routines, and the program then takes over the machine.
    .ifndef SIZE
    .set    SIZE, 8192              | bytes to load
    .endif
    .ascii  "DOS\0"
    .long   0, 880
    move.w  #2,28(%a1)              | read
    move.l  #SIZE,36(%a1)
    move.l  #0x60000,40(%a1)        | the middle of chip memory: free this early
    move.l  #1024,44(%a1)
    jsr     -456(%a6)               | DoIO
    tst.l   %d0
    bne.s   fail
    jmp     0x60000
fail:
    moveq   #-1,%d0
    rts
