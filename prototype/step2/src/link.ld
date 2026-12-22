/* The program as it is on the disk: at the start of the expansion, with nothing else in the machine. */
OUTPUT_ARCH(m68k)
SECTIONS {
  . = 0xc00000;
  .text : { KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); }
  _program_end = .;
  .bss : { *(.bss .bss.* COMMON) . = ALIGN(4); }
  _end = .;
  ASSERT(_end <= 0xc80000, "too big for the expansion")
  /DISCARD/ : { *(.comment) *(.eh_frame) *(.note*) }
}
