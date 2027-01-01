.hidden __mod0
.hidden __dyn
.hidden __bss
.hidden __end
.hidden __ehs
.hidden __ehe
.section .text.start,"ax"
.word 0
.word __mod0 - . + 4
.quad 0
.section .mod0,"a"
.global __mod0
__mod0: .ascii "MOD0"
.word __dyn - . + 4
.word __bss - . + 8
.word __end - . + 12
.word __ehs - . + 16
.word __ehe - . + 20
.word __end - . + 24
