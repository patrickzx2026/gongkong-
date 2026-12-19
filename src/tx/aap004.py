"""TX 2.0.9-aap-004. All offsets are BIN-relative. Export only via test_aap004."""
import re, json, struct
from aap003 import parent,ROOT,HERE,NAME,version,asm,require,digest,RANGES,build as previous,DEST as OLD
from ui_study import source,yellow
import capstone
BASE=0x08009000
CS=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_THUMB|capstone.CS_MODE_MCLASS)
LABEL=version(4)
OUT=HERE/LABEL
DEST=ROOT/('TX_'+LABEL)
RING=0x2600
MEM=0x20002a44
START=0x5f4b8
CAP=0x61000

# 0 page (0 or mode), 1 speed valid, 2:3 PHY status, 4:5 gigabit,
# 6 PHY family, 7 advertised mask, 8..15 raw draft, 16 count,17 index,
# 20..59 five completed raw results, 60 wave count,61 powered,62 generation,
# 63 last rendered generation, 64..239 frozen waveform.
SAMPLE="""
    push {r4,r5,r6,lr}
    bl 0x5f1dc
    ldr r4,=0x20002a44
    ldr r0,=0x20002c04
    ldrb r0,[r0,#9]
    ldrb r1,[r4,#61]
    strb r0,[r4,#61]
    cmp r0,#0
    beq done
    ldr r0,=0x200000c8
    ldrh r2,[r0]
    ldr r3,=0x20000441
    add r5,r4,#64
    cbnz r1,after
    movs r0,#0
    strb r0,[r4,#60]
    subs r2,#119
    it mi
    addmi.w r2,r2,#0x2600
before:
    ldrb r6,[r3,r2]
    strb r6,[r5,r0]
    adds r2,#1
    cmp.w r2,#0x2600
    it hs
    movhs r2,#0
    adds r0,#1
    cmp r0,#120
    blo before
    b publish
after:
    ldrb r0,[r4,#60]
    cmp r0,#176
    bhs done
    ldrb r6,[r3,r2]
    strb r6,[r5,r0]
    adds r0,#1
    cmp r0,#176
    beq publish
    strb r0,[r4,#60]
    b done
publish:
    strb r0,[r4,#60]
    ldrb r0,[r4,#62]
    adds r0,#1
    strb r0,[r4,#62]
    ldrb r0,[r4]
    cmp r0,#10
    bne done
    movs r0,#20
    movs r1,#0
    movs r2,#0
    bl 0x5654
done:
    pop {r4,r5,r6,pc}
    .ltorg
"""
RAW="""
    ldrh.w r0,[r1,r0,lsl #1]
    ldr r2,=0x20002a4c
    ldr r3,[sp,#28]
    strh.w r0,[r2,r3,lsl #1]
    bx lr
    .ltorg
"""
# Only commit the final attempt, immediately before sending the Length result.
COMMIT="""
    push {r0,r1,r2,r4}
    ldr r4,=0x20002a44
    ldrb r0,[r4,#17]
    add.w r1,r4,r0,lsl #3
    ldr r2,[r4,#8]
    str r2,[r1,#20]
    ldr r2,[r4,#12]
    str r2,[r1,#24]
    adds r0,#1
    cmp r0,#5
    it hs
    movhs r0,#0
    strb r0,[r4,#17]
    ldrb r0,[r4,#16]
    cmp r0,#5
    it lo
    addlo r0,#1
    strb r0,[r4,#16]
    pop {r0,r1,r2,r4}
    b.w 0x5654
    .ltorg
"""
RESET="""
    ldr r1,=0x20002a44
    movs r2,#0
    strh r2,[r1]
    strh r2,[r1,#16]
    push {r2,r3,r4,r5,r6,lr}
    mov r4,r0
    b.w 0x69b8
    .ltorg
"""
# 0xC890 is the sole event task caller. Key click 2/3 is unbound here.
# All original actions including power and exit continue to the stock dispatcher.
KEY="""
    ldrb r1,[r0,#1]
    cmp r1,#3
    bne normal
    ldr r1,=0x20000140
    ldrb r1,[r1]
    cmp r1,#7
    beq check
    cmp r1,#9
    beq check
    cmp r1,#10
    bne normal
check:
    ldrb r2,[r0]
    cmp r2,#2
    beq switch
    cmp r2,#3
    beq switch
    cmp r1,#7
    bne normal
    cbz r2,normal
    ldr r2,=0x20002a44
    ldrb r2,[r2]
    cmp r2,#7
    bne normal
    push {r0,lr}
    movs r0,#0x57
    movs r1,#0
    movs r2,#0
    bl 0x5654
    pop.w {r0,lr}
normal:
    b.w 0xbcb4
switch:
    push {r4,lr}
    mov r4,r1
    bl 0x5638
    cbnz r0,skip
    add r0,r4,#64
    movs r1,#0
    movs r2,#0
    bl 0x5654
skip:
    bl 0x6bf8
    pop {r4,pc}
    .ltorg
"""
# Speed snapshot. Reuse 002 mask validation. No calls to the obsolete display.
SPEED="""
    push {r4,r5,r6,r7,r8,lr}
    ldr r7,=0x20002a44
    movs r0,#0
    strb r0,[r7,#1]
    ldr r0,=0x20000298
    ldrh r0,[r0,#2]
    strh r0,[r7,#2]
    lsrs r0,r0,#14
    cmp r0,#3
    bne read
    bl 0x11ecc
    pop {r4,r5,r6,r7,r8,pc}
read:
""" + parent.PEER.split('    beq success')[1].split('draw:')[0]+"""
draw:
    strh r5,[r7,#4]
    strb r6,[r7,#7]
    movs r0,#2
    bl 0xec58
    lsls r4,r0,#16
    movs r0,#3
    bl 0xec58
    uxth r0,r0
    orrs r0,r4
    movs r1,#1
    movw r2,#0x11a
    cmp r0,r2
    beq id
    ldr r2,=0x4f51e91a
    subs r0,r0,r2
    movs r1,#2
    cmp r0,#1
    it hi
    movhi r1,#0
id:
    strb r1,[r7,#6]
    ldr r0,=0x20000140
    ldrb r0,[r0]
    cmp r0,#9
    bne done
    movs r0,#1
    strb r0,[r7,#1]
    movs r0,#0x59
    movs r1,#0
    movs r2,#0
    bl 0x5654
done:
    movs r0,#0
    pop {r4,r5,r6,r7,r8,pc}
    .ltorg
"""
RETRY="""
    ldr r0,=0x20002a44
    ldrb r1,[r0,#1]
    cbz r1,original
    movs r1,#0
    strh r1,[r0]
    push {r4,lr}
    movs r0,#0x5a
    movs r2,#0
    bl 0x5654
    pop.w {r4,lr}
original:
    b.w 0x12590
    .ltorg
"""


# LCD calls only from the GUI task. x/y are pixels, colours RGB565.
TEXT="""
    push {r4,lr}
    ldr r4,=0x20000190
    strh r3,[r4]
    movw r3,#0x2105
    strh r3,[r4,#2]
    movs r3,#16
    push {r3,r4}
    str r0,[sp,#4]
    mov r0,r1
    mov r1,r2
    movs r2,#208
    bl 0xe7a8
    add sp,#8
    pop {r4,pc}
    .ltorg
"""
CLEAR="""
    push {r4,lr}
    movw r0,#0x2105
    push {r0,r1}
    movs r0,#6
    movs r1,#55
    movs r2,#229
    movw r3,#308
    bl 0xdfc8
    movw r0,#0x4a69
    str r0,[sp]
    movs r0,#17
    movs r1,#87
    movs r2,#215
    mov r3,r1
    bl 0xdfc8
    movs r0,#17
    movw r1,#274
    movs r2,#215
    mov r3,r1
    bl 0xdfc8
    add sp,#8
    pop {r4,pc}
"""
# r0 unsigned; r1 x, r2 y, r3 0 integer, 1 decimetres or tenths of a volt
NUMBER="""
    push {r4,r5,r6,lr}
    sub sp,#16
    add r4,sp,#15
    movs r5,#0
    strb r5,[r4]
    movs r5,#10
digit:
    udiv r6,r0,r5
    mls r0,r6,r5,r0
    adds r0,#48
    strb r0,[r4,#-1]!
    mov r0,r6
    cbz r3,whole
    movs r6,#46
    strb r6,[r4,#-1]!
    movs r3,#0
    b digit
whole:
    cmp r0,#0
    bne digit
    mov r0,r4
    movw r3,#0xffff
    bl @text
    add sp,#16
    pop {r4,r5,r6,pc}
"""

# The stock dispatcher loads its queue byte from the same SP on entry.
GUI="""
    ldrb.w r0,[sp,#8]
    cmp r0,#0x14
    beq poe
    cmp r0,#0x47
    beq toggle
    cmp r0,#0x49
    beq toggle
    cmp r0,#0x4a
    beq toggle
    cmp r0,#0x57
    beq close_len
    cmp r0,#0x59
    beq results
    cmp r0,#0x5a
    beq retry
    bx lr
poe:
    ldr r1,=0x20002a44
    ldrb r2,[r1]
    cmp r2,#10
    it ne
    bxne lr
    ldrb r2,[r1,#62]
    ldrb r3,[r1,#63]
    cmp r2,r3
    beq ignore
    push {r4,r5,r6,lr}
    mov r4,r1
    b graph
ignore:
    movs r0,#255
    bx lr
retry:
    ldr r1,=0x20000140
    ldrb r1,[r1]
    cmp r1,#9
    bne ignore
    push {r4,r5,r6,lr}
    bl @erase
    movs r0,#0x1d
    b back
results:
    ldr r1,=0x20000140
    ldrb r1,[r1]
    cmp r1,#9
    bne ignore
    push {r4,r5,r6,lr}
    ldr r4,=0x20002a44
    movs r1,#0
    strb r1,[r4]
    b speed
close_len:
    ldr r1,=0x20002a44
    ldrb r1,[r1]
    cmp r1,#7
    bne ignore
    movs r0,#0x47
toggle:
    ldr r1,=0x20000140
    ldrb r1,[r1]
    subs r0,#64
    cmp r0,r1
    bne ignore
    push {r4,r5,r6,lr}
    ldr r4,=0x20002a44
    ldr r5,=0x20000298
    ldrb r2,[r4]
    cmp r0,#9
    beq toggle_speed
    cmp r0,#10
    beq toggle_poe
    cmp r2,#7
    beq home_len
    ldrb r1,[r5]
    cmp r1,#2
    bne exit
    ldrb r1,[r4,#16]
    cbz r1,exit
    strb r0,[r4]
    bl @cable
    b restore
home_len:
    movs r0,#0
    strb r0,[r4]
    bl @erase
    movs r0,#0x19
    b back
toggle_poe:
    cmp r2,#10
    beq home_poe
    strb r0,[r4]
graph:
    ldrb r0,[r4,#62]
    strb r0,[r4,#63]
    bl @wave
    b restore
home_poe:
    movs r0,#0
    strb r0,[r4]
    bl @erase
    movs r0,#0x13
    b back
toggle_speed:
    cmp r2,#9
    it eq
    moveq r0,#0
    ldrb r1,[r4,#1]
    cbz r1,exit
    strb r0,[r4]
speed:
    ldrb r1,[r4,#1]
    cbz r1,exit
    bl @link
restore:
    ldr r0,=0x20000190
    movw r1,#0xffff
    strh r1,[r0]
    movw r1,#0x2105
    strh r1,[r0,#2]
exit:
    movs r0,#255
back:
    strb.w r0,[sp,#24]
    pop {r4,r5,r6,pc}
    .ltorg
"""
ERASE="""
    push {r4,lr}
    movw r0,#0x31a7
    push {r0,r1}
    movs r0,#6
    movs r1,#55
    movs r2,#229
    movw r3,#308
    bl 0xdfc8
    add sp,#8
    pop {r4,pc}
"""
# Static strings are stored once. Right-hand columns use short value strings.
W=0xffff
Y=0xffe0
C=0x7fff
G=0x87f0
M=0xbdf7
LABEL_DRAW="""
    sub.w r0,lr,#1
    ldrb r1,[r0,#2]
    ldrb r2,[r0,#3]
    ldrh r0,[r0]
    lsrs r3,r0,#12
    adr.w r12,palette
    ldrh.w r3,[r12,r3,lsl #1]
    tst.w r0,#2048
    it ne
    addne.w r2,r2,#256
    ubfx r0,r0,#0,#11
    ldr r12,=0x080684b8
    add r0,r12
    add.w lr,lr,#4
    b.w @text
    .align 2
palette:
    .hword 0xffff,0xffe0,0x7fff,0x87f0,0xbdf7
    .ltorg
"""
def display(x,y,c=W):
    return f'movs r1,#{x}\nmovs r2,#{y}\nmovw r3,#{c}\nbl @text\n'
def draw(s,x,y,c=W):
    require(x+len(s)*8<=227,'Overflow '+s)
    return f'bl @label_draw\n.hword %({s})% + {([W,Y,C,G,M].index(c)<<12)+((y>>8)<<11)}\n.byte {x},{y&255}\n'
def num(x,y,point=0):
    return f'movs r1,#{x}\nmovs r2,#{y}\nmovs r3,#{point}\nbl @number\n'
def pick(reg,bit,yes,no,x,y):
    return f'ldr r0,={{{no}}}\ntst.w {reg},#{1<<bit}\nit ne\nldrne r0,={{{yes}}}\n'+display(x,y)
def option(reg,vals,x,y,c=W):
    return f'ldr r1,=[{"|".join(vals)}]\nldr.w r0,[r1,{reg},lsl #2]\n'+display(x,y,c)

def link():
    s="""push {r4,r5,r6,r7,r8,lr}
    bl @clear
    ldr r4,=0x20002a44
    ldrh r5,[r4,#2]
    ldrh r6,[r4,#4]
    movs r7,#0
    ldrb r0,[r4,#6]
    cbz r0,valid
    ubfx r0,r5,#10,#2
    cmp r0,#3
    bne valid
    movs r7,#1
    lsrs r0,r5,#14
    cmp r0,#2
    bne valid
    tst r6,#0x8000
    it eq
    moveq r7,#2
valid:
    ldrb r0,[r4]
    cmp r0,#9
    bne summary
    b.w @details
summary:
"""
    s+=draw('LINK TEST',17,64,C)+draw('1/2',190,64,C)
    s+='lsrs r0,r5,#14\n'+option('r0',['10 Mbps','100 Mbps','1000 Mbps','Unknown'],18,103,G)
    s+=pick('r5',13,'Full duplex','Half duplex',114,103)
    s+=draw('Peer (Mbps)',17,134,M)+'ldrb r0,[r4,#7]\n'
    s+=option('r0',['Unknown','10','100','10 / 100','1000','10 / 1000','100 / 1000','10 / 100 / 1000'],17,154,C)
    for i,k in enumerate(['Downshift','Crossover','Idle errors']): s+=draw(k,17,185+27*i,M)
    s+='cmp r7,#0\nbeq no_link\n'
    s+=pick('r5',5,'Yes','No',163,185)+pick('r5',6,'MDIX','MDI',163,212)
    s+='cmp r7,#2\nbne no_idle\nuxtb r0,r6\n'+num(163,239)+'b footer\nno_link:\n'
    s+=draw('--',163,185)+draw('--',163,212)+'no_idle:\n'+draw('--',163,239)
    s+='footer:\n'+draw('M Test  UP/DN Details',17,284,C)+'pop {r4,r5,r6,r7,r8,pc}\n.ltorg\n'
    return s
def details():
    s=''
    s+=draw('LINK DETAILS',17,64,C)+draw('2/2',190,64,C)
    for i,k in enumerate(['PHY','Clock role','Local RX','Remote RX','Pause receive','Pause send']):s+=draw(k,17,97+28*i,M)
    s+='ldrb r0,[r4,#6]\n'+option('r0',['Unknown','YT8521','YT8531'],155,97)
    s+='cmp r7,#2\nbne nogig\n'
    for i,(bit,a,b) in enumerate([(14,'Master','Slave'),(13,'OK','Fault'),(12,'OK','Fault')]):
        s+=pick('r6',bit,a,b,155,125+28*i)
    s+='b pause\nnogig:\n'+''.join(draw('--',155,y) for y in (125,153,181))
    s+='pause:\ncmp r7,#0\nbeq nopause\ntst r5,#8192\nbeq nopause\n'
    s+=pick('r5',2,'On','Off',155,209)+pick('r5',3,'On','Off',155,237)+'b foot2\nnopause:\n'
    s+=draw('--',155,209)+draw('--',155,237)+'foot2:\n'+draw('M Test  UP/DN Back',17,284,C)
    return s+'pop {r4,r5,r6,r7,r8,pc}\n.ltorg\n'


def cable():
    s="""push {r4,r5,r6,r7,r8,r9,r10,lr}
    sub sp,#16
    bl @clear
    ldr r4,=0x20002a44
    ldrb r7,[r4,#16]
"""
    s+=draw('PAIR LENGTHS',17,64,C)+draw('2/2',190,64,C)
    s+=draw('Pair',17,96,M)+draw('Median',76,96,M)+draw('Range',156,96,M)
    s+=draw('Metres',17,239,M)+draw('Tests',115,239,M)+'mov r0,r7\n'+num(170,239)+draw('/5',180,239,M)
    s+=draw('M Test  UP/DN Back',17,284,C)
    s+="""
    movs r5,#0
    movs r6,#123
pair:
    ldr r1,=[1-2|3-6|4-5|7-8]
    ldr.w r0,[r1,r5,lsl #2]
    movs r1,#17
    mov r2,r6
    movw r3,#0xffe0
    bl @text
    add.w r8,r4,r5,lsl #1
    movs r0,#0
    mov r9,sp
    mov.w r10,#0
next:
    add.w r1,r8,r0,lsl #3
    ldrh r1,[r1,#20]
    cbz r1,skip
    adds r2,r1,#1
    lsls r2,r2,#16
    beq skip
    mov r2,r10
sort:
    cbz r2,insert
    subs r3,r2,#1
    ldrh.w r3,[r9,r3,lsl #1]
    cmp r1,r3
    bhs insert
    strh.w r3,[r9,r2,lsl #1]
    subs r2,#1
    b sort
insert:
    strh.w r1,[r9,r2,lsl #1]
    add.w r10,r10,#1
skip:
    adds r0,#1
    cmp r0,r7
    blo next
    cmp.w r10,#0
    beq empty
    lsr.w r0,r10,#1
    ldrh.w r1,[r9,r0,lsl #1]
    tst.w r10,#1
    bne odd
    subs r0,#1
    ldrh.w r0,[r9,r0,lsl #1]
    adds r1,r0
    lsrs r1,#1
odd:
    adds r0,r1,#5
    movs r2,#10
    udiv r0,r0,r2
    movs r1,#76
    mov r2,r6
    movs r3,#1
    bl @number
    cmp.w r10,#2
    blo no_range
    sub.w r0,r10,#1
    ldrh.w r0,[r9,r0,lsl #1]
    ldrh.w r1,[r9]
    subs r0,r0,r1
    adds r0,#5
    movs r2,#10
    udiv r0,r0,r2
    movs r1,#156
    mov r2,r6
    movs r3,#1
    bl @number
    b advance
empty:
    ldr r0,={--}
    movs r1,#76
    mov r2,r6
    movw r3,#0xbdf7
    bl @text
no_range:
    ldr r0,={--}
    movs r1,#156
    mov r2,r6
    movw r3,#0xbdf7
    bl @text
advance:
    adds r6,#27
    adds r5,#1
    cmp r5,#4
    blo.w pair
    add sp,#16
    pop {r4,r5,r6,r7,r8,r9,r10,pc}
    .ltorg
"""
    return s

def wave():
    s="""push {r4,r5,r6,r7,r8,lr}
    bl @clear
    ldr r4,=0x20002a44
"""
    s+=draw('STARTUP VOLTAGE',17,64,C)+draw('2/2',190,64,C)+draw('UP/DN Back',74,284,C)
    s+="""
    ldrb r5,[r4,#60]
    cmp r5,#0
    bne captured
"""
    s+=draw('Awaiting PoE',48,152,Y)+'pop {r4,r5,r6,r7,r8,pc}\ncaptured:\n'
    s+='mov r0,r5\n'+num(17,243)+draw('samples',49,243,M)+draw('V',203,243,Y)
    s+="""
    add r4,r4,#64
    subs r0,r5,#1
    ldrb r0,[r4,r0]
    movs r1,#64
    muls r0,r1,r0
    adds r0,#12
    movs r1,#25
    udiv r0,r0,r1
"""
    s+=num(155,243,1)
    for v in (0,20,40,60): s+=draw(str(v),13,219-2*v,M)
    s+="""
    movw r0,#0x4249
    push {r0,r1}
    movs r6,#107
grid:
    movs r0,#34
    mov r1,r6
    movs r2,#212
    mov r3,r6
    bl 0xdfc8
    adds r6,#40
    cmp r6,#227
    bls grid
    movw r0,#0xffe0
    str r0,[sp]
    movs r6,#0
    movs r7,#227
plot:
    ldrb r1,[r4,r6]
    lsls r1,#6
    adds r1,#62
    movs r2,#125
    udiv r1,r1,r2
    rsb r1,r1,#227
    mov r3,r7
    cmp r6,#0
    it eq
    moveq r3,r1
    mov r7,r1
    cmp r1,r3
    bls sorted
    mov r1,r3
    mov r3,r7
sorted:
    add r0,r6,#35
    mov r2,r0
    bl 0xdfc8
    adds r6,#1
    cmp r6,r5
    blo plot
    add sp,#8
    pop {r4,r5,r6,r7,r8,pc}
    .ltorg
"""
    return s

def build():
    require(BASE+CAP<0x0807f000,"capacity")
    old=source()
    mod=yellow(old)
    b=bytearray(mod[:START]).ljust(CAP,b'\0')
    sites={}
    parts={}
    end=START
    def patch(p,old_ins,new_ins):
        a,c=asm(old_ins,p),asm(new_ins,p)
        require(len(a)==4 and b[p:p+4]==a and len(c)==4,f'Unexpected hook {p:x}')
        b[p:p+4]=c
        sites[p]=new_ins
    for p,(op,k) in RANGES.items():
        patch(p,op+str(k-64),op+str(k-0x200))
    for p in (0x87d9,0x8938):
        require(b[p]==51,'Version')
        b[p]=52
    def add(name,value):
        nonlocal end
        p=(end+3)&~3
        end=p+len(value)
        require(end<=CAP,f'Too long {end:x}')
        b[p:end]=value
        parts[name]=p
        return p
    # Relocate the two colour restoration stubs from the preview.
    add('yellow',mod[len(old):])
    for p,op in [(0xa686,'bl'),(0xa5d8,'b.w')]:
        _,_,_,v=next(CS.disasm_lite(mod[p:p+4],p))
        target=int(v[1:],0)
        require(len(old)<=target<len(mod),'Yellow target')
        addr=parts['yellow']+target-len(old)
        b[p:p+4]=asm(f'{op} {addr}',p)
        sites[p]=f'{op} {addr}'
    # Regenerate PC-relative branch to the stock language accessor.
    patch_site=parts['yellow']+8
    require(next(CS.disasm_lite(mod[len(old)+8:len(old)+12],len(old)+8))[2:] == ('b.w','#0x7bf8'),'Language jump')
    b[patch_site:patch_site+4]=asm('b.w 0x7bf8',patch_site)
    units=dict(sample=SAMPLE,raw=RAW,commit=COMMIT,reset=RESET,key=KEY,speed=SPEED,
               retry=RETRY,text=TEXT,label_draw=LABEL_DRAW,clear=CLEAR,erase=ERASE,number=NUMBER,
               details=details(),link=link(),wave=wave(),cable=cable(),gui=GUI)
    pool={}
    def string(s):
        if s not in pool:
            nonlocal end
            val=s.encode('ascii')+b'\0'
            pool[s]=BASE+end
            b[end:end+len(val)]=val
            end+=len(val)
        return pool[s]
    def references(m):
        return hex(string(m.group(1)))
    def table(m):
        items=m.group(1).split('|')
        buf=b''.join(struct.pack('<I',string(k)) for k in items)
        return hex(BASE+add('lut'+str(len(parts)),buf))
    for k in units:
        units[k]=re.sub(r'%\((.*?)\)%',lambda m:str(string(m.group(1))-BASE-START),units[k])
        units[k]=re.sub(r'(?<==)\{([^{}\n]+)\}',references,units[k])
        units[k]=re.sub(r'(?<==)\[([^\[\]\n]+)\]',table,units[k])
    require(end-START<2048,'Text pool')
    for k,src in units.items():
        p=(end+3)&~3
        src=re.sub(r'@(\w+)',lambda m:hex(parts[m.group(1)]),src)
        try:
            code=asm(src,p)
        except Exception as e:
            raise RuntimeError(k) from e
        # Keystone miscalculates absolute BL displacements after embedded data.
        # Walk the instruction stream independently, skipping packed labels.
        if k in ('link','details','cable','wave'):
            calls=[int(v,0) for v in re.findall(r'(?m)^\s*bl\s+(0x[0-9a-f]+|[0-9]+)',src)]
            buf=bytearray(code)
            i=0
            while calls:
                a,n,t,v=next(CS.disasm_lite(buf[i:i+4],p+i))
                if t=='bl':
                    target=calls.pop(0)
                    buf[i:i+4]=asm(f'bl {target}',a)
                    if target==parts['label_draw']:
                        n+=4
                i+=n
            code=bytes(buf)
        require(add(k,code)==p,'Layout')
    for p,orig,k,op in [(0xb17c,'bl 0x5f1dc','sample','bl'),(0x97e6,'ldrh.w r0,[r1,r0,lsl #1]','raw','bl'),
                         (0x9eb2,'bl 0x5654','commit','bl'),(0x69b4,'push {r2,r3,r4,r5,r6,lr}\nmov r4,r0','reset','b.w'),
                         (0xc890,'bl 0xbcb4','key','bl'),(0x4c56,'bl 0x5f634','speed','bl'),
                         (0x473e,'bl 0x12590','retry','bl'),(0x66c4,'ldrb.w r0,[sp,#8]','gui','bl')]:
        patch(p,orig,f'{op} {parts[k]}')
    # A stock GUI re-entry must not restore the former two Speed rows.
    patch(0x11ea8,'bl 0x11ecc','nop\nnop')
    end=(end+3)&~3
    struct.pack_into('<II',b,36,end-4096,end-1)
    return bytes(b[:(end+4095)&~4095]),parts,end,sites
if __name__=='__main__':
    data,parts,end,sites=build()
    print({k:hex(v) for k,v in parts.items() if not k.startswith(('str','lut'))},hex(end),len(data),digest(data))
