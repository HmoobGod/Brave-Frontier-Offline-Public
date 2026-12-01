.text
.global _start
.type _start,%function
_start:
 mov x29, xzr
 mov x30, xzr
 mov x0, sp
 sub sp, sp, #48
 stp xzr, xzr, [sp]
 stp xzr, xzr, [sp,#16]
 stp xzr, xzr, [sp,#32]
 mov x1, xzr
 adrp x2, main
 add x2,x2,:lo12:main
 mov x3, sp
 bl __libc_init
 brk #0
