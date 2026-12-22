OUTPUT_ARCH(m68k)
SECTIONS {
  . = 0x60000;
  .text : { KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) . = ALIGN(4); }
  _program_end = .;
  .bss : { *(.bss .bss.* COMMON) . = ALIGN(4); }
  _end = .;
  /DISCARD/ : { *(.comment) *(.eh_frame) *(.note*) }
}
