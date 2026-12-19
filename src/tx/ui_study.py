import struct
from aap003 import build,require,digest,asm,LIMIT
def source():
    data=build()[0]
    require(digest(data)=='18037527436d4a4c3d9d1a5d31293e39d9a635b15c79882ff6f336beddc77b57','003 baseline')
    return data[:struct.unpack_from('<I',data,40)[0]+1]

def yellow(data):
    b=bytearray(data)
    def replace(p,old,new):
        a,c=asm(old,p),asm(new,p)
        require(len(a)==len(c)==4 and b[p:p+4]==a,f'unexpected {p:#x}')
        b[p:p+4]=c
    for p in (0xa5ec,0xa566):
        replace(p,'movw r0,#0xffff','movw r0,#0xffe0')
    # Restore the shared colour on both paths before other labels or pages.
    for p,original,op,tail in [(0xa686,'bl 0x7bf8','bl','b.w 0x7bf8'),
                              (0xa5d8,'pop.w {r2,r3,r4,r5,r6,r7,r8,pc}','b.w','pop.w {r2,r3,r4,r5,r6,r7,r8,pc}')]:
        replace(p,original,f'{op} {len(b)}')
        b.extend(asm('ldr r1,=0x20000190\nmovw r0,#0xffff\nstrh r0,[r1]\n'+tail+'\n.ltorg',len(b)))
    require(len(b)<=LIMIT,'page limit')
    return bytes(b)
