/* The program as it is on the disk: at the start of the expansion, with nothing else in the machine. */
OUTPUT_ARCH(m68k)
SECTIONS {
  . = 0xc00000;
  .text : { KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); }
  _program_end = .;
  .bss : { *(.bss .bss.* COMMON) . = ALIGN(4); }
  _end = .;
  /* builds with the test player are bigger, and need 1 MB of expansion in the emulator (--slow_memory=1024) */
  ASSERT(_end <= (DEFINED(late_log) ? 0xc90000 : 0xc80000), "too big for the expansion")
  /DISCARD/ : { *(.comment) *(.eh_frame) *(.note*) }
}
