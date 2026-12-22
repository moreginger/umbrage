# The first thing on the disk's program: takes the machine from the system, clears the variables and calls main.
    .section .start,"ax"
_start:
    move.w  #0x7fff,0xdff09a        | no interrupts, no DMA: the system is gone from here on
    move.w  #0x7fff,0xdff096
    move.w  #0x7fff,0xdff09c
    lea     1f(%pc),%a0
    move.l  %a0,0x80
    trap    #0
1:  move.w  #0x2700,%sr
    lea     0x7fffc,%sp
    lea     _program_end,%a0
    lea     _end,%a1
2:  clr.l   (%a0)+
    cmp.l   %a1,%a0
    bcs.s   2b
    jmp     main
