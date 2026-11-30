/* Independent ARM64 bare-metal host-VM capability test. No game code. */
.section .text
.global _start
_start:
    ldr x0, =0x09000000
    adr x1, message
1:
    ldrb w2, [x1], #1
    cbz w2, 3f
2:
    ldr w3, [x0, #0x18]
    tbnz w3, #5, 2b
    str w2, [x0]
    b 1b
3:
    movz x0, #8
    movk x0, #0x8400, lsl #16
    hvc #0
4:  wfe
    b 4b
message:
    .asciz "CV26_ARM64_MACHINE_EXECUTION_PASS\r\n"
