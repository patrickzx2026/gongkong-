"""AAP 002 TX. Input is the preserved 001 builder applied to the verified FNIRSI ZIP."""
import struct
from aap209 import ROOT, HERE, NAME, build as base, require, digest, version, stock
from keystone import Ks, KS_ARCH_ARM, KS_MODE_THUMB

N = 2
LABEL = version(N)
DEST = ROOT / ('TX_' + LABEL)
OUT = HERE / LABEL
ORIGINAL_END = 0x5F0B8  # BIN, exclusive
LIMIT = 0x5F800  # do not enter the following 2 KiB page
ASM = Ks(KS_ARCH_ARM, KS_MODE_THUMB)


def asm(code, address):
    raw, _ = ASM.asm('.cpu cortex-m4\n.thumb\n' + code, addr=address)
    require(bool(raw), 'Empty assembly')
    return bytes(raw)


# Only the Meter selection (2) uses decimetres in the display's local array.
# The length task, input array in centimetres and conversions for inch/yard stay stock.
LENGTH = """
    ldr r1, =0x20000298
    ldrb r1, [r1, #12]
    cmp r1, #2
    beq metric
    b.w 0x10c60
metric:
    adds r0, #5
    movs r1, #10
    udiv r0, r0, r1
    bx lr
    .ltorg
"""

FORMAT = """
    ldr r12, =0x20000298
    ldrb.w r12, [r12, #12]
    cmp.w r12, #2
    beq metric
    b.w 0x138c
metric:
    cbz r3, missing
    push {r4, r5, r6, lr}
    mov r4, r0
    movs r6, #10
    udiv r5, r3, r6
    mls r6, r5, r6, r3
    mov r3, r5
    bl 0x138c
    adds r4, r4, r0
    movs r1, #46
    strb r1, [r4]
    adds r6, #48
    strb r6, [r4, #1]
    movs r1, #0
    strb r1, [r4, #2]
    adds r0, #2
    pop {r4, r5, r6, pc}
missing:
    adr r1, no_pair
    b.w 0x138c
    .align 2
no_pair:
    .asciz "%s = --"
    .ltorg
"""

# Replace just the Span Type value in both languages. Read the direction of each
# active group once. For code 5, label the higher-potential pins on both.
SPAN = """
    push {r4,r5,r6,lr}
    ldr r4, =0x20002c44
    ldrb r4, [r4]
    cmp r4, #1
    blo original
    cmp r4, #5
    bhi original
    cmp r4, #5
    bne index
    ldr r5, =0x200000b8
    ldrh r4, [r5, #0]
    ldrh r6, [r5, #2]
    cmp r4, r6
    beq uncertain
    mov.w r4, #5
    it lo
    addlo r4, #2
    ldrh r6, [r5, #4]
    ldrh r5, [r5, #6]
    cmp r6, r5
    beq uncertain
    it lo
    addlo r4, #1
    b index
uncertain:
    movs r4, #9
index:
    subs r4, #1
    adr r5, labels
    movs r6, #12
    mla r5, r4, r6, r5
    str r5, [sp, #20]
original:
    pop.w {r4,r5,r6,lr}
    b.w 0xe7a8
    .ltorg
    .align 2
labels:
"""
SPANS = ('A  +12 -36', 'A  +36 -12', 'B  +45 -78', 'B  +78 -45',
         'A+B +12 +45', 'A+B +12 +78', 'A+B +36 +45', 'A+B +36 +78', 'A+B')

# Executed only by the net task on its successful SPEED path, before PHY
# power-down. Use the existing message queue and the test-progress field.
# Do not read the PHY on GUI redraws or retry requests.
PEER = """
    push {r4,r5,r6,lr}
    bl 0x11ecc
    cmp r0, #0
    bne finish
    ldr r0, =0x20000298
    ldrh r0, [r0, #2]
    lsrs r0, r0, #14
    cmp r0, #3
    beq success
    movs r0, #5
    bl 0xec58
    uxth r4, r0
    movs r0, #10
    bl 0xec58
    uxth r5, r0
    movs r6, #0
    movw r0, #65535
    cmp r4, r0
    beq draw
    cmp r5, r0
    beq draw
    and r0, r4, #31
    cmp r0, #1
    bne draw
    tst r4, #0x4000
    beq draw
    tst r4, #0x60
    it ne
    addne r6, #1
    tst r4, #0x380
    it ne
    addne r6, #2
    tst r5, #0xc00
    it ne
    addne r6, #4
draw:
    movs r0, #0
    bl 0x699c
    cmp r0, #9
    bne success
    adr r0, choices
    movs r1, #24
    mla r1, r6, r1, r0
    movs r0, #16
    push {r0,r1}
    movs r0, #16
    movs r1, #67
    movw r2, #0x2105
    movw r3, #0xffff
    bl 0x61a8
    add sp, #8
success:
    movs r0, #0
finish:
    pop {r4,r5,r6,pc}
    .ltorg
    .align 2
choices:
"""
PEERS = ('Peer: unknown', 'Peer: 10 Mbps', 'Peer: 100 Mbps', 'Peer: 10/100 Mbps',
         'Peer: 1000 Mbps', 'Peer: 10/1000 Mbps', 'Peer: 100/1000 Mbps',
         'Peer: 10/100/1000 Mbps')


def table(labels, width, pad=False):
    require(all(len(s)<width for s in labels), 'Label too long')
    return b''.join((s.ljust(width-1) if pad else s).encode().ljust(width,b'\0') for s in labels)


def build():
    prev = base(1)
    require(digest(prev) ==
            'cd5f7cd0963aefdd293675746f5cbf768d19df0cfb54dfce54ea894530dcdd0c',
            '001 baseline mismatch')
    parent = base(N)
    require([i for i,(a,b) in enumerate(zip(parent,prev)) if a!=b] ==
            [0x87c4+21,0x892c+12], 'Unexpected build number delta')
    b = bytearray(parent)
    require(len(b)==393216 and not any(b[ORIGINAL_END:]),'Unexpected container tail')
    end = ORIGINAL_END
    parts = {}
    def append(key, code, tail=b''):
        nonlocal end
        start = (end+3)&~3
        part = asm(code,start)+tail
        end = start+len(part)
        require(end <= LIMIT, 'Code exceeds final app page')
        b[start:end] = part
        parts[key] = start
    append('length',LENGTH)
    append('format',FORMAT)
    append('span',SPAN,table(SPANS,12,True))
    append('peer',PEER,table(PEERS,24))
    sites = ((0x10F5C,0x10C60,'length'),(0x1101E,0x138C,'format'),
             (0xAE08,0xE7A8,'span'),(0xAE78,0xE7A8,'span'),(0x4C56,0x11ECC,'peer'))
    for pos, original, key in sites:
        require(b[pos:pos+4] == asm(f'bl {original:#x}',pos), f'Wrong call at {pos:#x}')
        patch = asm(f'bl {parts[key]:#x}',pos)
        require(len(patch)==4,'Unexpected Thumb size')
        b[pos:pos+4] = patch
    # Share the ASCII value path in both languages, keeping the localized headings.
    for pos, target in ((0xADA8,0xADDC), (0xAE1A,0xAE4C)):
        require(b[pos:pos+2] == asm(f'bne {target:#x}',pos), 'Span branch changed')
        b[pos:pos+2] = asm(f'b {target:#x}',pos)
    struct.pack_into('<II',b,36,end-4096,end-1)
    require(b[:36]==parent[:36] and b[44:0x1400]==parent[44:0x1400]
            and len(b)==len(prev) and not any(b[end:]),'Bad bounds')
    return bytes(b), parts, end
