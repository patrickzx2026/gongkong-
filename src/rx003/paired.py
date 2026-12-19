"""Cross-test the two images. No access to USB or hardware."""
from verify import *
import math,sys,hashlib
tx=(here.parent/'tx/2.0.9-aap-012/candidate.dat').read_bytes()
tbase=0x8009000
state=RAM+0x2b34
oldrx=(here.parent/'rx002/test.dat').read_bytes()
info={'tx':sha(tx),'rx':sha(fw)}
def wave(kind,ident=0,alt=0,n=1600,image=tx):
 e=Board()
 t=e.u
 t.mem_map(0x8020000,0x50000);t.mem_write(tbase,image)
 t.mem_map(RAM+0x2000,0x1e000)
 e.b(0x140,5);e.b(0xd4,1);e.b(0xd5,2 if kind==2 else 1)
 e.w(state+187,int(kind==3),1);e.w(state+188,ident,1);e.w(state+181,alt,1)
 t.reg_write(UC_ARM_REG_SP,RAM+0x10840)
 vals=[]
 for i in range(n):
  t.emu_start(tbase+0xf763,tbase+0xf766,count=1000)
  assert t.reg_read(UC_ARM_REG_PC)==tbase+0xf766
  p=e.r(0x40010804)&15
  assert p==((e.r(0x40010c04)>>20)&15) and p in (3,11)
  vals.append(int(p==11))
 return vals
def getword(bits):
 return int(''.join(map(str,bits[::50][:16])),2)
def shifted(bits,p):
 # Five equally spaced ADC inputs in the last part of each symbol. Use their
 # trimmed average, just like the normal receiver sampler.
 levels=[400+800*x for x in bits]
 out=[]
 for k in range(48):
  q=sorted(levels[(50*k+p+i)%800] for i in (29,34,39,44,49))
  out.append(sum(q[1:4])//3)
 return out
def run():
 words=[];compat=0;early=0;phaseCases=0
 for i in range(2):
  bits=wave(3 if i else 1,i-1 if i else 0,n=3210)
  word=getword(bits) if not i else int("".join(str(bits[round((j+.5)*80050/1616)]) for j in range(16)),2)
  assert all(b==((word>>(15-(t*1616//80050 if i else t//50)%16))&1) for t,b in enumerate(bits))
  if i:
   for reserved in range(1,8):
    assert wave(3,reserved,n=1600)==bits[:1600]
  words.append(word)
  print(i,hex(word),flush=True)
  for phase in range(800):
   if i:
    def tr(k):return 400+800*bits[int(phase+(k+1)*20*25.015625/101)]
    data=[sum(sorted(tr(10*j+s) for s in range(5,10))[1:4])//3 for j in range(48)]
   else:data=shifted(bits,phase)
   e=Board()
   if i:
    if e.signals(0,data[:24],True):early+=1
    assert not e.b(S+9),(i,phase,'false early')
   level=e.signals(0,data)
   assert level>0 and e.b(S+33)==i,(i,phase,level,e.b(S+33))
   phaseCases+=1
   if i and phase%50==0:
    for setting in (0,1):
     g=Board(oldrx);g.b(S+22,setting)
     assert g.signals(0,data) and g.b(S+33)==1
     compat+=1
  if i==1:
   e=Board()
   for _ in range(2):
    e.signals(0,data);e.keys(n=240,full=True)
   assert e.b(S+33)==1
   e.keys(n=295,full=True)
   assert not e.b(S+33) and e.h(S+46)>0
  if i==0:
   g=Board(oldrx);assert g.signals(0,shifted(bits,0))>0
 assert words==[0xb6b6,0x8b74] and not early
 info.update(words=[hex(w) for w in words],phaseCases=phaseCases,early_false=early,rx002_auto_or_1=compat,reserved_ignored=True)
 rates=[]
 for j in range(6):
  bits=wave(2,alt=j,n=1980)
  f=sum(bits[t-1]<bits[t] for t in range(1,len(bits)))*5
  rates.append(f)
  assert abs(f-[825,817,400,1000,2000,3000][j])<=6
  if j<2:
   v=[500+1000*bits[round(t*13*9900/40000)] for t in range(64)]
   for image in [fw,oldrx]:
    e=Board(image);assert e.signals(1,v)>0
  else:
   e=Board();e.b(0x174,1)
   for k in range(2):
    v=[500+1000*bits[round((t+512*k)*9900/24000)] for t in range(512)]
    e.u.mem_write(RAM+0x17c,struct.pack('<512H',*v));e.h(0x160,512);e.call(0x7958)
   print("Wide",f,e.h(0x168))
   assert abs(e.h(0x168)-f)<205
 info["analog_edge_rate_nominal_9900"]=rates
 print(info)
 (here/'paired.json').write_text(json.dumps(info,indent=2))
if __name__=='__main__':run()
