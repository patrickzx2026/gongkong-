"""LPM-10A 2.0.9 TX. Derive a diagnostic build from the exact tested 002."""
import struct
import aap002 as parent
from aap002 import asm, NAME, ROOT, HERE, require, digest, version, LIMIT
LABEL=version(3)
OUT=HERE/LABEL
DEST=ROOT/('TX_'+LABEL)
RAM=0x20002c04
RING=0x27c0
OLD_END=0x5f324
# Leave 3 bytes before and 5 bytes after this aligned 56-byte reserved area.
# 0,2 min/max mV, 4 first,5 last,6 run,7 changes,8 refresh,9 active,
# 10..17 rolling trace,18..23 previous completed sessions (first,last).
# 24,26 differential A/B (raw). No change to FreeRTOS heap or stack reservations.
# All wrap points including the 750-sample lookback's wrap constant.
RANGES={
  0xbf1a:('movw r0,',0x2511),0xbf26:('cmp.w r1,',0x2800),
  0x11428:('cmp.w r0,',0x2800),0x11508:('mov.w r1,',0x2800),
  0x11628:('movw r0,',0x27ff),0x1164a:('cmp.w r0,',0x2800),
  0x11664:('movw r0,',0x27ff),0x138e6:('movw r4,',0x27ff),
  0x13908:('movw r4,',0x27ff)}
# Run after the stock measurement. No delay or additional logging in the hot path.
SAMPLER="""
    push {r4,lr}
    bl 0x1140c
    ldr r4, =0x20002c04
    ldr r1, =0x20002c41
    ldrb r2,[r1]
    ldrb r3,[r4,#9]
    cmp r2,#2
    beq powered
    cbz r3,doneoff
    ldr r0,[r4,#16]
    ldrh r1,[r4,#20]
    strh r1,[r4,#22]
    lsrs r0,r0,#16
    strh r0,[r4,#20]
    ldrh r0,[r4,#4]
    strh r0,[r4,#18]
    movs r0,#0
    strb r0,[r4,#9]
    b refresh
doneoff:
    pop {r4,pc}
powered:
    ldr r0,=0x200000b8
    ldrh r2,[r0]
    ldrh r12,[r0,#2]
    subs.w r2,r2,r12
    it mi
    rsbmi r2,r2,#0
    strh r2,[r4,#24]
    ldrh r2,[r0,#4]
    ldrh r12,[r0,#6]
    subs.w r2,r2,r12
    it mi
    rsbmi r2,r2,#0
    strh r2,[r4,#26]
    ldrh r2,[r0,#12]
    cbnz r3,ongoing
    strh r2,[r4]
    strh r2,[r4,#2]
    movs r0,#0
    str r0,[r4,#4]
    strh r0,[r4,#8]
    strh r0,[r4,#10]
    str r0,[r4,#12]
    strh r0,[r4,#16]
    ldrb r0,[r1,#5]
    strb r0,[r4,#4]
    movs r1,#1
    strb r1,[r4,#9]
    b record
ongoing:
    ldrh r0,[r4]
    cmp r2,r0
    it lo
    strhlo r2,[r4]
    ldrh r0,[r4,#2]
    cmp r2,r0
    it hi
    strhhi r2,[r4,#2]
    ldr r0,=0x40010808
    ldr r0,[r0]
    ubfx r0,r0,#6,#2
    adr r1,codes
    ldrb r0,[r1,r0]
    ldrb r1,[r4,#5]
    cmp r0,r1
    beq same
    ldrb r1,[r4,#7]
    cmp r1,#99
    it lo
    addlo r1,#1
    strb r1,[r4,#7]
record:
    strb r0,[r4,#5]
    movs r2,#0
    strb r2,[r4,#6]
    movs r1,#10
shift:
    ldrb r2,[r4,r1]
    strb r0,[r4,r1]
    mov r0,r2
    adds r1,#1
    cmp r1,#18
    blo shift
same:
    ldrb r0,[r4,#6]
    cmp r0,#8
    it lo
    addlo r0,#1
    strb r0,[r4,#6]
    ldrb r0,[r4,#8]
    adds r0,#1
    cmp r0,#128
    blo storetime
    movs r0,#0
    strb r0,[r4,#8]
refresh:
    ldr r0,=0x20000140
    ldrb r0,[r0]
    cmp r0,#10
    bne exit
    movs r0,#20
    movs r1,#0
    movs r2,#0
    bl 0x5654
exit:
    pop {r4,pc}
storetime:
    strb r0,[r4,#8]
    pop {r4,pc}
    .align 2
codes:
    .byte 8,4,6,3
    .ltorg
"""

# Insert 16 characters inside the horizontal wiring diagram, leave all eight
# pin labels and their voltages visible. The stock GUI owns the LCD.
POE_UI="""
    push {r4,r5,r6,r7,r8,lr}
    ldr r4,=0x20002c04
    ldrb r0,[r4,#9]
    ldrb r1,[r4,#28]
    strb r0,[r4,#28]
    orrs r1,r0
    beq.w done
    sub sp,#56
    mov r0,sp
    mov r1,r4
    movs r2,#28
    bl 0x172e
    mov r4,sp
    add r5,sp,#32
    movs r0,#0
    str r0,[r5,#16]
    movs r6,#0
    adr.w r7,rows
next:
    ldm r7!,{r0,r1,r2,r3}
    stm r5,{r0,r1,r2,r3}
    ldrb r0,[r4,#9]
    cmp r0,#0
    bne active
    ldr r0,=0x20202020
    str r0,[r5]
    str r0,[r5,#4]
    str r0,[r5,#8]
    str r0,[r5,#12]
    b draw
active:
    cmp r6,#4
    beq cls
    cmp r6,#5
    beq count
    cmp r6,#6
    beq trace
    cmp r6,#7
    beq prev
    add.w r0,r4,r6,lsl #1
    cmp r6,#2
    bhs extreme
    ldrh r0,[r0,#24]
    ldr r1,=132000
    muls r0,r1,r0
    lsrs r0,r0,#12
    b volt
extreme:
    ldrh r0,[r0,#-4]
volt:
    movs r1,#100
    udiv r0,r0,r1
    cmp.w r0,#1000
    blo inrange
    movs r0,#45
    strb r0,[r5,#10]
    strb r0,[r5,#11]
    strb r0,[r5,#13]
    b draw
inrange:
    movs r1,#10
    udiv r2,r0,r1
    mls r0,r1,r2,r0
    adds r0,#48
    strb r0,[r5,#13]
    mov r0,r2
    add r3,r5,#10
    b decimal
cls:
    ldrb r0,[r4,#4]
    adds r0,#48
    strb r0,[r5,#6]
    ldrb r0,[r4,#5]
    adds r0,#48
    strb r0,[r5,#8]
    ldrb r0,[r4,#6]
    cmp r0,#8
    blo draw
    ldr r0,=0x20204b4f
    str r0,[r5,#12]
    b draw
count:
    ldrb r0,[r4,#7]
    add r3,r5,#14
decimal:
    movs r1,#10
    udiv r2,r0,r1
    mls r0,r1,r2,r0
    adds r0,#48
    strb r0,[r3,#1]
    cbz r2,draw
    adds r2,#48
    strb r2,[r3]
    b draw
trace:
    movs r0,#0
    add r1,r4,#10
    add r2,r5,#15
tr:
    ldrb r3,[r1,r0]
    cbz r3,draw
    adds r3,#48
    strb r3,[r2]
    subs r2,#1
    adds r0,#1
    cmp r0,#8
    blo tr
    b draw
prev:
    add r1,r4,#18
    add r2,r5,#5
    movs r0,#3
pr:
    ldrb r3,[r1]
    cbz r3,draw
    adds r3,#48
    strb r3,[r2]
    ldrb r3,[r1,#1]
    adds r3,#48
    strb r3,[r2,#2]
    movs r3,#62
    strb r3,[r2,#1]
    adds r1,#2
    adds r2,#4
    subs r0,#1
    bne pr
draw:
    ldr r2,=0x20000190
    movw r0,#0x7fff
    cmp r6,#4
    bne tint
    movw r0,#0xffe0
    ldrb r3,[r4,#6]
    cmp r3,#8
    it hs
    movwhs r0,#0x87f0
tint:
    strh r0,[r2]
    movs r0,#16
    push {r0,r5}
    movs r0,#36
    movs r1,#20
    muls r1,r6,r1
    adds r1,#60
    movs r2,#128
    movs r3,#16
    bl 0xe7a8
    add sp,#8
    adds r6,#1
    cmp r6,#8
    blo.w next
    ldr r2,=0x20000190
    movw r0,#0xffff
    strh r0,[r2]
    add sp,#56
done:
    movw r0,#0x2105
    pop {r4,r5,r6,r7,r8,pc}
    .ltorg
    .align 2
rows:
"""
ROWS=('A          0.0 V','B          0.0 V','Min        0.0 V','Max        0.0 V',
      'Class 0>0   WAIT','Changes        0','Trace   ........','Prev  -   -   - ')

# Retain the single register 10 read of 002. ID read only on a successful
# result. The ordinary GUI text sender copies the string before returning.
SPEED="""
    push {r4,r5,r6,r7,r8,lr}
    sub sp,#80
    mov r4,sp
    mov r0,r4
    adr.w r1,rows
    movs r2,#78
    bl 0x172e
    ldr r6,=0x20000298
    ldrh r6,[r6,#2]
    movs r0,#2
    bl 0xec58
    lsls r7,r0,#16
    movs r0,#3
    bl 0xec58
    uxth r0,r0
    orrs r0,r7
    adr r1,ids
    movw r2,#0x11a
    cmp r0,r2
    beq known
    ldr r2,=0x4f51e91a
    subs r0,r0,r2
    cmp r0,#1
    bhi show
    adds r1,#4
known:
    ldr r0,[r1]
    str r0,[r4,#20]
    ubfx r0,r6,#10,#2
    cmp r0,#3
    bne show
    adr r0,mdi
    tst r6,#64
    it ne
    addne r0,#4
    ldr r0,[r0]
    str r0,[r4]
    movs r0,#17
    movs r1,#5
    bl flag
    tst r6,#8192
    beq nopause
    movs r0,#35
    movs r1,#2
    bl flag
    movs r0,#40
    movs r1,#3
    bl flag
nopause:
    lsrs r0,r6,#14
    cmp r0,#2
    bne show
    tst r5,#0x8000
    bne show
    mov r6,r5
    adr r0,roles
    tst r6,#0x4000
    it eq
    addeq r0,#8
    ldr r1,[r0]
    str r1,[r4,#44]
    ldrh r1,[r0,#4]
    strh r1,[r4,#48]
    movs r0,#57
    movs r1,#13
    bl flag
    movs r0,#61
    movs r1,#12
    bl flag
    uxtb r0,r6
    movs r1,#10
    movs r2,#76
digits:
    udiv r3,r0,r1
    mls r0,r3,r1,r0
    adds r0,#48
    strb r0,[r4,r2]
    mov r0,r3
    subs r2,#1
    cmp r2,#73
    bhi digits
show:
    movs r7,#223
loop:
    movs r0,#0
    bl 0x699c
    cmp r0,#9
    bne done
    movs r0,#16
    push {r0,r4}
    movs r0,#20
    mov r1,r7
    movw r2,#0x31a7
    movw r3,#0xffff
    bl 0x61a8
    add sp,#8
    adds r4,#26
    adds r7,#18
    movw r1,#277
    cmp r7,r1
    blo loop
done:
    add sp,#80
    pop {r4,r5,r6,r7,r8,pc}
flag:
    lsr.w r1,r6,r1
    lsls r1,r1,#31
    mov.w r1,#78
    it ne
    movne r1,#89
    strb r1,[r4,r0]
    bx lr
    .ltorg
    .align 2
ids:
    .ascii "85218531"
mdi:
    .ascii "MDI MDIX"
roles:
    .ascii "Master  Slave "
rows:
"""
SROWS=('----   Downshift -  ---- ','Pause RX:- TX:-   ------ ','RX L:- R:-   Idle Err ---')

def build():
    raw=parent.build()[0]
    require(digest(raw)=='74045219c7e9440608a917668656d385876764349f897e06319499bfb0a950b6','Wrong 002')
    b=bytearray(raw)
    for p in (0x87d9,0x8938):
        require(b[p]==50,'Version')
        b[p]=51
    def patch(p,old,new):
        a,c=asm(old,p),asm(new,p)
        require(len(a)==len(c)==4 and b[p:p+4]==a,f'Patch mismatch {p:x}')
        b[p:p+4]=c
    for p,(op,k) in RANGES.items():
        patch(p,op+str(k),op+str(k-64))
    parts={}
    end=0x5f1dc
    def add(key,source,tail=b''):
        nonlocal end
        p=(end+3)&~3
        parts[key]=p
        code=asm(source,p)+tail
        end=p+len(code)
        b[p:end]=code
    require(all(len(s)==16 for s in ROWS) and all(len(s)==25 for s in SROWS),'Row width')
    add('sample',SAMPLER)
    add('poe',POE_UI,''.join(ROWS).encode())
    add('speed',SPEED,parent.table(SROWS,26))
    source=parent.PEER.replace('    add sp, #8','    add sp, #8\n    bl '+hex(parts['speed']))
    source=source.replace('    bl 0x11ecc','''    ldr r0,=0x20000298
    ldrh r0,[r0,#2]
    lsrs r0,r0,#14
    cmp r0,#3
    bne normal
    movw r0,#0x31a7
    push {r0,r1}
    movs r0,#20
    movs r1,#223
    movs r2,#219
    movw r3,#274
    bl 0x55a8
    add sp,#8
normal:
    bl 0x11ecc''')
    add('peer',source,parent.table(parent.PEERS,24))
    patch(0xb17c,'bl 0x1140c',f'bl {parts["sample"]}')
    patch(0xac08,'movw r0,#0x2105',f'bl {parts["poe"]}')
    patch(0x4c56,'bl 0x5f1dc',f'bl {parts["peer"]}')
    require(end<=LIMIT,f'Out of page {end:#x}, {end-LIMIT} excess, {parts}')
    struct.pack_into('<II',b,36,end-4096,end-1)
    require(b[:36]==raw[:36] and b[44:0x1400]==raw[44:0x1400] and not any(b[end:]) and len(raw)==len(b),'Bounds')
    return bytes(b),parts,end
if __name__=='__main__':
    data,parts,end=build()
    print({k:hex(v) for k,v in parts.items()},hex(end),LIMIT-end,digest(data))
