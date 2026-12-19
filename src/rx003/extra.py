from verify import *

def mock(e):
 def adc(u,a,n,d):
  u.reg_write(UC_ARM_REG_R0,2500)
  u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
 e.u.hook_add(UC_HOOK_CODE,adc,begin=BASE+0x1aa4,end=BASE+0x1aa4)
 def status(u,a,n,d):u.mem_write(0x4002200c,b'\0'*4)
 e.u.hook_add(UC_HOOK_CODE,status,begin=BASE+0x23c4,end=BASE+0x23c4)
def menu():
 e=Board();mock(e);e.call("startup")
 e.keys(pd=16384,n=1520,full=True);e.keys(n=300,full=True)
 for k in range(8):
  assert e.b(S+32)==k+1 and e.b(0x132)==k+1 and not e.b(0x130)
  e.press(0,32768)
  if k<6:assert e.b(S+23+k)==1
  if k==6:assert e.b(0x132)==3
  if k==7:
   assert not e.b(S+32) and e.b(0x139)==2 and not any(e.u.mem_read(RAM+S+22,7))
   break
  e.keys(n=1400,full=True);e.press(32768);e.keys(n=2020,full=True)
 assert not e.b(0x135) and not e.writes
 e=Board();mock(e);e.call('startup');e.press(32768)
 e.press(8192,16384)
 assert e.b(S+8)==2 and e.b(S+29)==3
 for i in range(5):
  e.b(S+25,i)
  stop=[5,10,15,30,0][i]*60000
  assert e.call('timeout',stop-1)==0
  if stop:
   assert e.call('timeout',stop)==1
   e.h(0x12e,0);e.call('timeout',stop-10000);assert e.b(0x132)==3 and e.h(0x12e)==1
  else:assert e.call('timeout',0x7fffffff)==0
 for i in range(3):
  e.b(S+27,i)
  assert e.call('sysgain',3600)==(3600>>i)
  e.b(0x48,2);assert e.call('sysgain',3600)==3600;e.b(0x48,0)
 e=Board();mock(e);e.call('startup');e.b(S+28,1);e.press(32768)
 assert e.h(0x12e)>0
 result['menu']=dict(items=8,timeout=5,gain=3,independent_pitch=True,reset=True,chirp=True)
def persistence():
 e=Board();mock(e)
 e.w(log,0x41500000|(255-27)<<8|27)
 e.call('startup');assert e.b(0x139)==3 and e.b(S+8)==4 and e.b(S+29)==4
 e.h(0x10a,1200)
 for i in range(1,256):
  e.b(S+23,i%2);e.b(S+25,i%5);e.b(S+26,i%2);e.b(S+29,i%5)
  e.b(S+30,i%3);e.b(0x130,i%4)
  e.call('save');assert len(e.writes)==i and e.writes[-1][0]==log+i*4
  if i%29==0:
   e.call('startup')
   assert e.b(S+23)==i%2 and e.b(S+25)==i%5 and e.b(S+29)==i%5 and e.b(S+30)==i%3 and e.b(S+31)==i%4
 erases=[]
 def erase(u,op,a,n,v,d):
  if v&64 and v&2:
   addr=e.r(0x40022014);assert addr==log
   erases.append(addr);u.mem_write(addr,b'\xff'*1024)
 e.u.hook_add(UC_HOOK_MEM_WRITE,erase,begin=0x40022010,end=0x40022010)
 e.b(S+23,0);e.b(S+26,1);e.b(S+30,2);e.call('save')
 assert erases==[log] and e.writes[-1][0]==log
 e=restore_board=e
 e.u.mem_write(RAM,bytes(0x1618));e.b(0x48,1);e.call('startup')
 assert not e.h(S+2) and e.b(S+22)==e.b(S+23)==0
 e.keys(n=100,full=True);e.call('savedMode');assert e.b(0x174)==2 and e.b(0x130)==3
 result['journal']=dict(legacy001=True,append=255,modeled_rollover=True,boot_mode='direct',lamp=3)
def profiles():
 e=Board();e.b(S+24,1)
 for i in range(2):e.signals(0,[1000]*48);e.keys()
 assert e.b(0x48)==1
 for i in range(8):e.signals(1,[1000]*64);e.keys()
 assert not e.b(0x48)
 e.b(S+22,5)
 for i in range(2):e.signals(0,[1000]*48);e.keys()
 assert e.b(0x48)==1
 e=Board()
 assert e.signals(0,dig(30))
 e=Board();e.b(S+23,1)
 assert not e.signals(0,dig(30))
 assert e.signals(0,dig(800))==e.b(S+37)>0 and e.h(S+44)>0
 assert not e.h(S+48)
 e.signals(0,[0,1000]*24)
 assert e.h(S+48)>0
 e=Board();vals=[400+800*((0x8b74>>(15-i%16))&1) for i in range(48)]
 for i in range(7):
  if i: vals[i]=1600-vals[i]
  e.signals(0,vals)
  assert e.b(S+33)==1 and e.b(S+35)==(3 if not i else 2 if i<=4 else 1)
 e.signals(0,dig(600));assert not e.b(S+33) and e.h(S+6)==295
 e.signals(0,vals);assert e.b(S+33)==1
 e.keys(n=550,full=True);assert e.h(S+46)>0 and not e.b(S+33)
 # NCV response across all profiles with simulated ADC input. No voltage calibration.
 response={}
 for p in range(4):
  e=Board();e.b(0x48,2);e.b(0x138,p)
  response[p]=[]
  for n in range(2):
   e.b(8,0);e.adc(sig(50,1100,0,64,40000/62));e.call(0x2f1c)
   response[p].append(e.b(0x10c))
  assert response[p][-1]
 result['rx_features']=dict(automatic=True,smart_to_digital=True,peak=True,noise=True,quality=3,lost=True,ncv=response)
if __name__=="__main__":
 package()
 for fn in (menu,persistence,profiles):
  fn();print(fn.__name__,'ok')
 (here/'extra.json').write_text(json.dumps(result,indent=2))
