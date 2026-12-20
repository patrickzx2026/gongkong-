"""Additional independent offline checks for the TX 015 build."""
from pathlib import Path
w=Path(__file__).resolve().parent
from pathlib import Path
import struct, zipfile, json, hashlib, random, sys
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W/'libs'))
import capstone as cs, unicorn as uc
from unicorn.arm_const import (UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1, UC_ARM_REG_R2 as R2,
 UC_ARM_REG_R3 as R3, UC_ARM_REG_R5 as R5, UC_ARM_REG_R7 as R7, UC_ARM_REG_PC as PC, UC_ARM_REG_LR as LR, UC_ARM_REG_SP as SP)
if not __debug__: raise RuntimeError('Assertions required')
base=0x8009000
ram=0x20000000
def sha(x):return hashlib.sha256(x).hexdigest()
def u(x,p):return struct.unpack_from('<I',x,p)[0]
def h(x,p):return struct.unpack_from('<H',x,p)[0]
def p32(x):return struct.pack('<I',x)
class Device:
 def __init__(self,img):
  c=self.c=uc.Uc(uc.UC_ARCH_ARM,uc.UC_MODE_THUMB|uc.UC_MODE_MCLASS)
  c.mem_map(base,len(img));c.mem_write(base,img);c.mem_map(ram,0x20000)
  self.map=lambda i:i
  c.reg_write(SP,u(img,4096))
  end=base+self.map(0x12fd4)
  c.emu_start(base+0x1199,end,count=2000000)
  assert c.reg_read(PC)==end
  self.init=bytes(c.mem_read(ram,0x10858))
  self.charge=0
  for p in (0x28f0,0x287c,0x29dc,0x2a14,0x2a0c,0x13ae4,0x13b08,0x7bc8):
   addr=base+self.map(p)
   c.hook_add(uc.UC_HOOK_CODE,self.driver,user_data=p,begin=addr,end=addr)
  for p in (0x591c,0x5992):
   c.hook_add(uc.UC_HOOK_CODE,lambda cpu,*args:cpu.emu_stop(),begin=base+p,end=base+p)
 def driver(self,c,addr,size,p):
  n={0x28f0:4,0x287c:2,0x29dc:2,0x2a14:2,0x2a0c:1}.get(p,0)
  args=[c.reg_read(r) for r in (R0,R1,R2,R3)[:n]]
  v=0
  if p==0x7bc8:v=self.charge
  if p==0x2a14:
   v=int(self.ready==0)
   self.ready=max(0,self.ready-1)
  if p==0x2a0c:
   v=self.seq[self.reads];self.reads+=1;self.ready=self.delay
  self.trace.append([hex(p),*args,v])
  c.reg_write(R0,v);c.reg_write(PC,c.reg_read(LR))
 def call(self,p,seq,arg=0,delay=0):
  c=self.c;self.trace=[];self.reads=0;self.seq=seq;self.ready=self.delay=delay
  c.reg_write(SP,0x20010840);c.reg_write(LR,base+0x1199);c.reg_write(R0,arg)
  c.emu_start(base+self.map(p)+1,base+0x1198,count=30000)
  stop=c.reg_read(PC)-base
  assert c.reg_read(SP)==0x20010840
  if p==0x58f0:
   assert stop in (0x591c,0x5992),hex(stop)
   return stop==0x591c
  assert stop==0x1198,(hex(p),hex(stop))
  return c.reg_read(R0)

from aap209 import stock
old=stock()
aap=(W/'2.0.9-aap-015/baseline/LPM-10A_TX_V2.0.9_260907.bin').read_bytes()
o=W/'2.0.9-aap-015'
image=(o/'candidate.dat').read_bytes()
sym,sites=json.loads((o/'candidate.json').read_text())
assert len(image)==393216 and image[:0x1400]==aap[:0x1400]
assert image.count(b'2.0.9-aap-015')==2 and b'2.0.9-AAP-015' in image
assert b'2.0.9-aap-014' not in image and b'2.0.9-AAP-014' not in image
assert len([p for p,v in sites.items() if v=='8192 ring'])==11
d=Device(image); cpu=d.c
cpu.mem_write(0x2000015f,b'\x32')
cpu.mem_write(0x20000041,b'\xff')
assert d.call(sym['ram_size'],[])<=1536
assert not any(cpu.mem_read(ram+0x2444,1536))
history=[]
for tick,raw,expect in [(0,2300,False),(1000,1900,False),(1700,1900,False),(2000,1900,False),(3000,1900,True)]:
 cpu.mem_write(0x20000184,p32(tick))
 assert d.call(0x58f0,[raw]*12,delay=1)==expect
 assert d.reads==12
 assert h(bytes(cpu.mem_read(0x20002b34,196)),174)==raw*6600//4096
 history.append([tick,raw,d.reads,expect])
assert cpu.mem_read(0x20000041,1)==b'\x1e'
for raw,charger,expect in [(2016,0,0),(2017,0,1),(1900,1,1)]:
 d.charge=charger
 assert d.call(sym['battery_sample'],[raw]*12)==raw*6600//4096 and d.reads==12
 assert d.call(sym['cancel_battery'],[])==expect
rng=random.Random(9010)
for i in range(125):
 seq=[rng.randrange(4096) for _ in range(12)]
 assert d.call(0x7ba8,seq)==sum(sorted(seq[2:])[1:-1])//8*6600//4096 and d.reads==12
for start in (0x332ed,0x3c355):
 offset=start+8;pos=offset+192;s=bytearray()
 while len(s)<36960:
  tag=image[pos];pos+=1
  assert tag&127<96
  n=1
  if tag&128:n=image[pos];pos+=1
  assert n
  begin=offset+2*(tag&127)
  s.extend(image[begin:begin+2]*n)
 assert s==old[start+8:start+8+36960]
from font015 import BASE12, tables
assert image[0x453bd:BASE12]==aap[0x453bd:BASE12]
assert image[BASE12:BASE12+2660]==tables()
assert image[BASE12+2660:0x5f0b8]==aap[BASE12+2660:0x5f0b8]
# Real Thumb operations at ring endpoint, stock reset clear and capture across wrap.
def runpart(a,b):
 cpu.emu_start(base+a+1,base+b,count=100000)
 assert cpu.reg_read(PC)==base+b
cpu.mem_write(ram+0x2441,b'\x7e'*1539)
for idx in (0,8190,8191):
 cpu.mem_write(ram+0xc8,struct.pack('<H',idx))
 cpu.mem_write(ram+0xc4,b'\x00\xa5')
 runpart(0x1141a,0x11440)
 assert int.from_bytes(cpu.mem_read(ram+0xc8,2),'little')==(idx+1)%8192
 assert cpu.mem_read(ram+0x441+(idx+1)%8192,1)==b'\xa5'
runpart(0x11508,0x11518)
assert not any(cpu.mem_read(ram+0x441,8192))
assert cpu.mem_read(ram+0x2441,1539)==b'\x7e'*1539
ring=bytes(range(256))*32
cpu.mem_write(ram+0x441,ring)
for idx in [0,1,118,119,120,8191]:
 cpu.mem_write(ram+0xc8,struct.pack('<H',idx))
 cpu.reg_write(R0,1);cpu.reg_write(R1,0)
 from unicorn.arm_const import UC_ARM_REG_R4
 cpu.reg_write(UC_ARM_REG_R4,ram+0x2a44)
 runpart(0x5f720,0x5f768)
 assert cpu.mem_read(ram+0x2a84,120)==(ring+ring)[8192+idx-119:8192+idx+1]
assert cpu.mem_read(ram+0x2441,1539)==b'\x7e'*1539
r=dict(sha256=sha(image),ring=8192,wrap_checked=True,adc_block=history,random_adc=125,ram_bytes=d.call(sym['ram_size'],[]),rle_pixels=36960)
(o/'audit15.json').write_text(json.dumps(r,indent=2))
print(r)
