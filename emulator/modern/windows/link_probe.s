@ Red until all 16 distinct word pairs match, then green.
@ Yellow header identifies player 1, blue header identifies player 2.
.syntax unified
.arm
.global _start
_start:
 b entry
 .org 0xa0
 .ascii "LINK TEST   XLTE01"
 .byte 0x96
 .org 0xc0
entry:
 mov r0,#0x04000000
 ldr r1,=0x403
 strh r1,[r0]
 add r0,r0,#0x100
 mov r9,#0
 mov r6,#12
 bl delay
 strh r9,[r0,#0x34]
 ldr r7,=0x2003
 strh r7,[r0,#0x28]
 ldrh r4,[r0,#0x28]
 and r4,r4,#0x30
 cmp r4,#0x10
 ldreq r10,=0x7c00
 ldrne r10,=0x03ff
 mov r8,#0x1f
 bl paint
 mov r6,#90
 bl delay
exchange:
 add r1,r9,#0x5a00
 add r2,r9,#0xa500
 cmp r4,#0
 strheq r1,[r0,#0x2a]
 strhne r2,[r0,#0x2a]
 bne receive
 mov r6,#3
 bl delay
 orr r3,r7,#0x80
 strh r3,[r0,#0x28]
receive:
 ldrh r3,[r0,#0x28]
 tst r3,#0xc0
 bne receive
 ldrh r3,[r0,#0x20]
 cmp r3,r1
 bne receive
 ldrh r3,[r0,#0x22]
 cmp r3,r2
 bne receive
 add r9,r9,#1
 cmp r9,#16
 bne exchange
 ldr r8,=0x03e0
 bl paint
stop: b stop
delay:
 mov r5,#0x04000000
wait:
 ldrh r3,[r5,#6]
 cmp r3,#160
 bhs wait
next:
 ldrh r3,[r5,#6]
 cmp r3,#160
 blo next
 subs r6,r6,#1
 bne wait
 bx lr
paint:
 mov r11,#0x06000000
 ldr r12,=38400
fill:
 cmp r12,#30720
 strhhi r10,[r11],#2
 strhls r8,[r11],#2
 subs r12,r12,#1
 bne fill
 bx lr
 .ltorg
 .org 0x10000
