PHDRS { text PT_LOAD FLAGS(5); rodata PT_LOAD FLAGS(4); data PT_LOAD FLAGS(6); dynamic PT_DYNAMIC; }
SECTIONS {
 . = 0; __start = .;
 .text : { KEEP(*(.text.start)) *(.text .text.*) } :text
 . = ALIGN(0x1000);
 .mod0 : { KEEP(*(.mod0)) } :rodata
 .dynsym : { *(.dynsym) } :rodata
 .gnu.hash : { *(.gnu.hash) } :rodata
 .hash : { *(.hash) } :rodata
 .dynstr : { *(.dynstr) } :rodata
 .rela.dyn : { *(.rela.*) } :rodata
 .rodata : { *(.rodata .rodata.*) } :rodata
 .eh_frame_hdr : { __ehs = .; *(.eh_frame_hdr) __ehe = .; } :rodata
 . = ALIGN(0x1000);
 .data : { *(.data .data.*) } :data
 .init_array : { __ia = .; KEEP(*(.init_array .init_array.*)) __iae = .; } :data
 .dynamic : { __dyn = .; *(.dynamic) } :data :dynamic
 .got : { *(.got .got.*) } :data
 . = ALIGN(16); __bss = .;
 .bss : { *(.bss .bss.*) *(COMMON) } :data
 . = ALIGN(0x1000); __end = .;
 /DISCARD/ : { *(.comment) *(.note.*) *(.interp) }
}
