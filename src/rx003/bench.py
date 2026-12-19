"""Regression cases for RX 003 using physical instruction offsets for the old image."""
from verify import *
from paired import wave,tx
from extra import mock
old=(here.parent/'rx002/test.dat').read_bytes()

def migration():
 # Write each record through the actual RX 002 save path and boot RX 003.
 prev=json.loads((here.parent/'rx002/layout.json').read_text())
 assert sha(old)==prev['sha256']
 for ident in range(9):
  x=Board(old);mock(x);x.call(prev['symbols']['startup'])
  cfg=bytes([ident,1,1,3,1,2,1,4,2,3])
  x.u.mem_write(RAM+S+22,cfg)
  x.b(0x139,5);x.b(S+8,1);x.b(0x130,3);x.h(0x10a,1200)
  x.call(prev['symbols']['save']);assert len(x.writes)==1
  e=Board();mock(e);e.w(log,x.r(log));e.call('startup')
  assert e.u.mem_read(RAM+S+22,10)==bytes([0])+cfg[1:]
  assert (e.b(0x139),e.b(S+8))==(5,1)
  e.call('savedMode');assert e.b(0x174)==2 and e.b(0x130)==3
  e.h(0x10a,1200);e.call('save');assert not e.writes
  e.b(0x139,4);e.call('save');assert len(e.writes)==1 and e.writes[0][0]==log+4
  assert (e.r(log+4)&0xffffff)//30%9==0
  e.call('startup');assert e.b(0x139)==4
 result['migration']=dict(old_records=9,no_spurious_writes=True,preserve_all_other_fields=True)
def detection():
 for k,img in enumerate([old,fw]):
  e=Board(img);bad=dig()
  bad[:16]=[1400-x for x in bad[:16]]
  assert bool(e.signals(0,bad))==(k==0)
  e=Board(img)
  for _ in range(12):
   assert not e.signals(0,[400]*10+[4000]+[400]*37)
  assert bool(e.signals(0,dig(16)))==bool(k)
  e=Board(img);mock(e);e.b(S+23,1)
  assert e.signals(0,dig(800))
  e.keys(n=240,full=True)
  e.signals(0,dig(150))
  e.keys(n=100,full=True)
  assert bool(e.b(S+9))==(k==0)
  e.keys(n=280,full=True)
  assert e.h(0x6a)>0 and e.signals(0,dig(150))
 e=Board();e.b(S+23,1);e.signals(0,dig(800))
 e.h(0x6a,0);assert not e.signals(0,dig(800)) and e.h(S+50)==0
 e.h(0x6a,4095);assert e.signals(0,dig(150))
 result['isolate']=dict(peak=800,adjacent=150,adjacent_not_held_at_ms=340,reacquire_ms=620,knob_reset=True)
 result['noise']=dict(inverted_16_of_48_rejected=True,weak_after_impulses=True)
def live():
 for v,gain in enumerate([10,20,40,60,80,100]):
  e=Board();e.b(0x139,v)
  last=0
  for x in [*range(260),*range(260,8192,31),8191]:
   out=e.call('direct',x)-1333
   assert last<=out<=min(x,255)*gain//100
   assert e.call('direct',-x)==1333-out
   if x<=128:assert out==x*gain//100
   last=out
 def stream(img,amp):
  e=Board(img);e.b(0x174,2);e.b(0x177,1);e.b(0x139,5)
  a=[]
  for adc in sig(1000,amp,0,2400,24000):
   e.w(0x40020834,1);e.w(0x40020800,32);e.w(0x4002084c,adc)
   e.call(0x77e8);a.append(e.r(PWM,2)-1333)
  assert not e.writes
  return a[-240:]
 assert stream(old,40)==stream(fw,40)
 a,b=[stream(i,600) for i in [old,fw]]
 assert all((u>0)==(v>0) for u,v in zip(a,b))
 assert len(set(b))>len(set(a)) and max(map(abs,b))<255
 assert sum(v<=0<w for v,w in zip(b[-1:]+b,b))==10
 result['direct']=dict(gain_steps=6,weak_equal=True,input_hz=1000,old_last_period=a[-24:],new_last_period=b[-24:])
def stream():
 bits=wave(3,n=3210)
 times=[]
 for offset in [0,19,32,49]:
  e=Board();e.call('startup');e.b(0x10c,0);e.h(S+2,0)
  e.w(0x40000c0c,1)
  def adc(u,a,n,d):
   assert u.reg_read(UC_ARM_REG_R1)==1
   t=e.r(RAM+0x100)-1
   u.reg_write(UC_ARM_REG_R0,400+800*bits[offset+int(t*25.015625/101)])
   u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
  e.u.hook_add(UC_HOOK_CODE,adc,begin=BASE+0x1aa4,end=BASE+0x1aa4)
  irq=(e.r(0x8006800+66*4)&~1)-BASE
  for j in range(260):
   for i in range(40):
    e.w(0x40000c10,1);e.call(irq)
   e.call(0x7958);e.keys(full=True)
   if e.b(0x10c):break
  assert e.b(S+33)==1 and 230<j+1<=250 and not e.writes,(offset,j+1)
  times.append(j+1)
 result['smart_irq']=dict(tx=sha(tx),first_ms=times)
if __name__=='__main__':
 for fn in (package,migration,detection,live,stream):
  fn();print(fn.__name__,'ok',flush=True)
 (here/'bench.json').write_text(json.dumps(result,indent=2))
