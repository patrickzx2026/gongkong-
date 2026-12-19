"""Run the original AAP extensions on a blank simulated MCU. No vendor input."""
import struct,sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS
from unicorn.arm_const import UC_ARM_REG_R0, UC_ARM_REG_LR, UC_ARM_REG_SP, UC_ARM_REG_PC

work=Path(sys.argv[1])
sys.path[:0]=[str(work/'tx'),str(work/'rx003')]
import aap012 as tx
import build as rx

def cpu():
    u=Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
    u.mem_map(0x08000000,0x80000)
    u.mem_map(0x20000000,0x20000)
    u.mem_map(0x40010000,0x1000)
    return u

def call(u,addr,arg=0):
    stop=0x08001000
    u.reg_write(UC_ARM_REG_R0,arg & 0xffffffff)
    u.reg_write(UC_ARM_REG_SP,0x20010840)
    u.reg_write(UC_ARM_REG_LR,stop|1)
    u.emu_start(addr|1,stop,count=50000)
    assert u.reg_read(UC_ARM_REG_PC)==stop
    assert u.reg_read(UC_ARM_REG_SP)==0x20010840
    return u.reg_read(UC_ARM_REG_R0)

code,symbols,ro=tx.compile_c()
assert tx.CODE+len(code)<=tx.STOP and tx.DATA+len(ro)<=tx.END
a=cpu()
a.mem_write(tx.BASE+tx.CODE,code)
a.mem_write(tx.BASE+tx.DATA,ro)
a.mem_write(tx.BASE+0x11b30,b'\x70\x47')  # stub the stock output-off routine
a.mem_write(0x20000140,b'\x05')
a.mem_write(0x200000d4,b'\x01\x01')
assert call(a,tx.BASE+symbols['ram_size'])<=1536
extension,rfunc,reuse=rx.compile_c()
assert len(extension)<=4096
b=cpu()
b.mem_write(rx.BASE+0x8000,extension)
b.mem_write(rx.BASE+0x4734,reuse)
for smart,word in enumerate([0xb6b6,0x8b74]):
    a.mem_write(tx.MEM+187,bytes([smart]))
    stream=[]
    for t in range(3210):
        call(a,tx.BASE+symbols['tone_tick'])
        p=a.mem_read(0x40010804,1)[0]&15
        assert p in [3,11] and p==a.mem_read(0x40010c06,1)[0]>>4
        chip=(t*1616//80050 if smart else t//50)%16
        assert (p==11)==bool(word & (1<<(15-chip)))
        stream.append(400 if p==3 else 1200)
    for shift in range(800):
        values=[]
        for j in range(48):
            if smart:
                v=[stream[shift+int((10*j+i+1)*20*25.015625/101)] for i in range(5,10)]
            else:
                v=[stream[shift+50*j+i] for i in (29,34,39,44,49)]
            values.append(sum(sorted(v)[1:4])//3)
        b.mem_write(0x20000070,struct.pack('<48H',*values))
        assert call(b,rx.BASE+rfunc['digital'],16)>0,(word,shift)
        assert b.mem_read(0x200005fc+34,1)[0]==smart
for volume,gain in enumerate([10,20,40,60,80,100]):
    b.mem_write(0x20000139,bytes([volume]))
    for sample in range(0,8192,31):
        val=call(b,rx.BASE+rfunc['direct'],sample)-1333
        assert 0<=val<=255*gain//100
        assert call(b,rx.BASE+rfunc['direct'],-sample)==1333-val
        if sample<=128:assert val==sample*gain//100
print("PASS: AAP-only build, TX and RX budgets, 1,600 signal phases, six Direct gains. No firmware image created.")
