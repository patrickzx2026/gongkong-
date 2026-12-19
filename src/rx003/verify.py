from pathlib import Path
from build import here,root,inputs,sha,BASE
stock,_=inputs()
import json,struct,math,random,zipfile,sys
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_MODE_MCLASS,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import *
from capstone import Cs,CS_ARCH_ARM,CS_MODE_MCLASS,CS_MODE_THUMB
layout=json.loads((here/'layout.json').read_text())
fw=(Path(sys.argv[1]) if len(sys.argv)>1 else here/'test.dat').read_bytes()
sym=layout['symbols']
RAM=0x20000000
S=0x5fc
log=0x801c000
PC=0x40011010
PD=0x40011410
TIM=0x40012c00
PWM=0x40000c40
result={}
def package():
 assert sha(fw)==layout['sha256']
 assert fw[:36]==stock[:36] and fw[44:4096]==bytes(4052)
 off,n,last=struct.unpack_from('<III',fw,32)
 assert last+1==off+n and n%4==0 and len(fw)==(last//4096+1)*4096
 assert not any(fw[last+1:]) and 0x8006800+n<=0x801c000
 assert fw[4096:4104]==stock[4096:4104]
 for v in struct.unpack_from('<82I',fw,4096)[1:]:
  assert not v or (0x8006800<v<BASE+last+1 and v&1)
 md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 for h,(t,l) in layout['branches'].items():
  i=int(h,16)
  ins=next(md.disasm(fw[i:i+4],BASE+i))
  assert ins.mnemonic==('bl' if l else 'b.w') and int(ins.op_str[1:],0)==BASE+int(t,16)
  assert 4096<=int(t,16)<last
 assert len(fw)==36864 and b'RX 3.0.1-aap-003' in fw
 result.update(sha256=sha(fw),payload=n,bytes=len(fw),hooks=len(layout['branches']))
class Board:
 def __init__(self,img=fw):
  self.u=u=Uc(UC_ARCH_ARM,UC_MODE_THUMB|UC_MODE_MCLASS)
  for a,n in [(0x8000000,0x20000),(RAM,0x2000),(0x40000000,0x30000),(0xe000e000,4096)]:u.mem_map(a,n)
  u.mem_write(0x8000000,b'\xff'*0x20000)
  u.mem_write(0x8006800,img[4096:])
  self.w(PC,65535);self.w(PD,65535)
  self.w(0xe000ed88,0xf00000)
  self.w(0x40010c14,0x10)
  self.w(0x40000c2c,1600)
  self.w(RAM+4,64000000)
  self.w(0x4002200c,0)
  self.b(8,1);self.b(0x139,2);self.b(S+10,0);self.b(S+17,1);self.h(0x6a,4095);self.h(0x6c,7)
  self.writes=[]
  u.hook_add(UC_HOOK_MEM_WRITE,lambda u,op,a,n,v,d:self.writes.append((a,n,v)),begin=0x8000000,end=0x801ffff)
 def w(self,a,v,n=4):self.u.mem_write(a,int(v).to_bytes(n,'little'))
 def r(self,a,n=4):return int.from_bytes(self.u.mem_read(a,n),'little')
 def b(self,i,v=None,n=1):
  if v is not None:self.w(RAM+i,v,n)
  return self.r(RAM+i,n)
 def h(self,i,v=None):return self.b(i,v,2)
 def call(self,fn,x=0,y=0):
  u=self.u;stop=0x8003000
  addr=BASE+(sym[fn] if isinstance(fn,str) else fn)
  for reg,val in [(UC_ARM_REG_R0,x&0xffffffff),(UC_ARM_REG_R1,y),(UC_ARM_REG_SP,RAM+0x1618),(UC_ARM_REG_LR,stop|1)]:
   u.reg_write(reg,val)
  try:
   u.emu_start(addr|1,stop,count=300000)
   assert u.reg_read(UC_ARM_REG_PC)==stop and u.reg_read(UC_ARM_REG_SP)==RAM+0x1618
  except Exception:
   print("fn",fn,"at",hex(u.reg_read(UC_ARM_REG_PC)));raise
  return u.reg_read(UC_ARM_REG_R0)
 def adc(self,values):self.u.mem_write(RAM+0x70,struct.pack('<%dH'%len(values),*values))
 def keys(self,pc=0,pd=0,n=1,full=False):
  self.w(PC,65535-pc);self.w(PD,65535-pd)
  for i in range(n):
   if full:
    self.w(TIM+16,1);self.w(TIM+12,1)
    self.call(0x52a4)
   else:self.call('tick',TIM)
 def press(self,pc=0,pd=0,n=50):
  self.keys(pc,pd,n,True);self.keys(n=25,full=True)
 def sound(self,n):
  out=[]
  for _ in range(n):
   self.call('tone');out.append(self.r(PWM,2))
  return out
 def signals(self,mode,values,partial=False):
  self.b(0x48,mode);self.b(S+10,mode)
  self.adc(values);self.b(8,int(partial));self.b(0x5d,len(values) if partial else 0)
  self.call(0x7958)
  return self.b(S+9)
def sig(hz,amp=600,ph=0,n=64,fs=40000/13):
 return [round(2048+amp*math.sin(2*math.pi*hz*i/fs+ph)) for i in range(n)]
def dig(amp=600,shift=0,n=48):
 return [400+amp*((0xb6b6>>((15-i-shift)%16))&1) for i in range(n)]
