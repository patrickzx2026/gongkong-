from features012 import *
import re,ctypes as ct
from probe_poe_002 import Sequence
class Event(ct.Structure):
 _fields_=[('time',ct.c_uint32),('delay',ct.c_uint32),('speed',ct.c_uint16),('prior',ct.c_uint16)]
class Dip(ct.Structure):
 _fields_=[('at',ct.c_uint32),('duration',ct.c_uint32),('high',ct.c_uint16),('low',ct.c_uint16)]
class Errors(ct.Structure):
 _fields_=[('bins',ct.c_uint16*60),('at',ct.c_uint32*9),('sum',ct.c_uint32*9)]
class LinkStore(ct.Union):
 _fields_=[('log',Event*16),('errors',Errors)]
fields=[]
for st in (HERE/'state010.h').read_text('utf8').split('typedef struct {')[-1].split('} Extra;')[0].strip().split(';'):
 if not st.strip():continue
 t,rest=st.strip().split(None,1)
 for field in rest.split(','):
  typ={'U':ct.c_uint32,'H':ct.c_uint16,'B':ct.c_uint8,'LinkStore':LinkStore,'Dip':Dip}[t]
  for size in re.findall(r'\[(\d+)\]',field):typ=typ*int(size)
  fields.append((field.split('[')[0],typ))
class State(ct.Structure):_fields_=fields
x=0x20002444
def get(c):return State.from_buffer_copy(c.mem_read(x,ct.sizeof(State)))
def setx(w,key,v,n=1):w(x+getattr(State,key).offset,v,n)
def extra(a,c,w,g,call,d,p,dr):
 assert call('ram_size')==ct.sizeof(State)<=1536
 assert get(c).cached==3950 and get(c).bmax==3950 and not get(c).tests and not get(c).events
 w(x-2,0xbeef,2);w(x+1532,0xf00dcafe,4)
def end(a,c,w,g,call,d,p,dr):
 assert g(x-2,2)==0xbeef and g(x+1532,4)==0xf00dcafe
def memtest(a,c,w,g,call,d,p,dr):
 saving(a,c,w,g,call,d,p,dr)
 rec=bytes(c.mem_read(0x20002c48,200))
 def tweak():
  for off,v in [(74,1),(75,1),(76,87),(77,12),(181,5)]:w(MEM+off,v)
  setx(w,'target',2);setx(w,'mute',1)
 def blank():
  for off in (74,75,76,77,181):w(MEM+off,0)
  setx(w,'target',0);setx(w,'mute',0)
 tweak();call(0x71ac);blank();call(0x6f7c)
 assert bytes(c.mem_read(0x20002c48,200))==rec
 assert [g(MEM+i) for i in [74,75,76,77,181]]==[1,1,87,12,5] and get(c).target==2 and get(c).mute==1
 addr=0x807f800+200;word=g(addr,4)
 for bad in [0,0xffffffff]+[word^(1<<i) for i in range(32)]:
  blank();w(addr,bad,4);call('read_settings',0x20002c48,addr-200,200)
  assert get(c).target==0 and not g(MEM+76)
 for level in range(3):
  for mute in range(2):
   tweak();setx(w,'threshold',level);setx(w,'qmute',mute)
   call('pack_settings',addr-200,0x20002c48,200)
   blank();setx(w,'threshold',0);setx(w,'qmute',0)
   call('read_settings',0x20002c48,addr-200,200)
   assert get(c).target==2 and get(c).mute and get(c).threshold==level and get(c).qmute==mute
 print('RAM',ct.sizeof(State),'invalid settings rejected',flush=True)
def second(a,c,w,g,call,d,p,dr):
 assert g(0x200000e8+17*4,4)==BIAS+0x3c355
 call(0xce84)
 call(0x6116,40,65,17,0)
def power(a,c,w,g,call,d,p,dr):
 a.hw['input'][0x7ba8]=3890
 for i in range(68):
  w(NOW,i*5000,4);a.hw['input'][0x7ba8]=3800+abs(i%40-20)*12
  call('gauge');call('battery_sample')
 assert get(c).bn==64 and get(c).bmax==4040
 p(1)
def wireloop(a,c,w,g,call,d,p,dr):
 def feed(error=-1):
  for j,v in enumerate([1655,1975,2319,2607,2935,3183,3391,3679,4095]):
   a.adc.extend([4095 if j==error else v]*88)
 p(2);assert get(c).kind==1
 feed();p(4);assert get(c).running and get(c).tests==1
 p(4);assert not get(c).running
 p(2);assert get(c).kind==2
 feed();p(4);assert get(c).running and get(c).tests==1 and not get(c).failed
 feed(2);w(NOW,1500,4);d(4);dr()
 assert get(c).failed==1 and get(c).fail[2]==1 and not get(c).fail[8]
 feed();w(NOW,3000,4);d(4);dr()
 p(4);assert get(c).tests==3 and get(c).failed==1 and not a.adc and not get(c).running
def check_wire_bars():
 from render010 import rgb
 for standard in ('B','A'):
  prefix=[] if standard=='B' else [*nav(4),2,1,0,0]
  orange,green=0xfc20,0x3667
  first,second=(orange,green) if standard=='B' else (green,orange)
  colors=[first,first,second,0x249f,0x249f,second,0xb32a,0xb32a,0xad55]
  for mode,ops in [('cable',[wire(1)]),('repeat',[2]),('wiggle',[wireloop])]:
   key=mode+standard
   if key=='wiggleB':
    key='wiggle'  # Already exercised by the intermittent-contact test.
   else:
    trial(key,extra,*prefix,*nav(5),*ops,end)
   x,y,width,pitch=(35,84,79,20) if mode=='cable' else (30,82,29,18)
   for pin,col in enumerate(colors,1):
    row=y+(pin-1)*pitch
    for dy in range(8):
     for dx in range(width):
      white=pin in (1,3,5,7) and 1<=dy<=6 and (dx-1)%14<7
      expected=rgb(0xffff if white else col)
      assert frames[key].getpixel((x+dx,row+dy))==expected,(key,pin,dx,dy)
def lp(page):
 def op(a,c,w,g,call,d,p,dr):
  a.reg.update({0:0x1000,1:0x24,4:0x1e1,5:0x1e1,9:512,10:0x7403,14:6})
  for i,val in enumerate([0,0,0xac4c,0x6c02,0,0,0xac4c]):
   w(NOW,i*500,4);a.reg[17]=val;a.reg[21]=i+1;call('net_tick')
  assert get(c).events==4 and get(c).rxDelta==4 and g(MEM+24,4)==6
  assert [get(c).store.log[i].speed for i in range(4)]==[1000,100,0,1000]
  assert get(c).eee==6 and get(c).ours==6 and a.trace.count(10)==3 and a.trace.count(14)==4
  dr()
  for i in range(page):p(1)
  if page==3:p(2);p(4);assert get(c).target==1 and get(c).mute==1
 return op
def tdr(a,c,w,g,call,d,p,dr):
 a.reg[31]=0x1234
 p(3);assert get(c).autoDiag
 assert call('tdr_status',0x84,0x20018020)==0x1234 and get(c).tdr==0x1234
 a.hw['runs']=[(1980,2000,840,2050)]*4;call('measure');dr();p(2)
 assert get(c).raw and get(c).diagLed==1
 w(NOW,2000,4);d(4);dr();assert g(MEM+94)==1
 assert call('tdr_status',0x84,0x20018020)==0x1234
 a.hw['runs']=[(1980,2000,840,2050)]*4;call('measure');dr();p(4);assert not get(c).autoDiag and get(c).diagLed==1
def pulse(a,c,w,g,call,d,p,dr):
 call(0xa194,6);dr();w(NET+1,2);d(31);dr()
 for i in range(1,5):
  p(1);assert get(c).pattern==i
  p(3)
  a.hw['gpio']=1;w(MEM+91,2);w(MEM+44,0,4);w(MEM+168,i,4)
  high=[0,1000,1000,3500,1500][i];delay=[0,4000,4000,3000,1500][i]
  for stamp,ph in [(high-1,2),(high,3),(high+delay-1,3),(high+delay,1)]:
   w(NOW,stamp,4);call('net_tick');assert g(MEM+91)==ph,(i,stamp,g(MEM+91))
  dr()
 assert get(c).pause==1
def run_poe(page,replug=False):
 def job(c,run,d):
  pre=[(0,192),(560,192),(560,192)];ok=[(1500,64)]*12
  s=Sequence(pre+ok+[(1300,64)]*3+ok+(pre+ok if replug else []))
  def time(cpu,addr,z,user):
   cpu.mem_write(NOW,struct.pack('<I',100+len(s.rows)*5))
  c.hook_add(u.UC_HOOK_CODE,time,begin=BIAS+sym['sample'],end=BIAS+sym['sample'])
  c.mem_write(x+1532,b'ABCD');s(c,run,d)
  v=get(c);assert v.dips==int(not replug) and v.restarts==int(replug)
  assert v.minV==(48339 if replug else 41894) and v.maxV==48339
  assert v.dt[120]==5 and v.dt[0]==65535
  assert int.from_bytes(c.mem_read(MEM+140,2),'little')==(0 if replug else 13)
  assert v.ledFault
  if not replug:assert v.sag[v.di].duration==15
  for i in range(page+1):
   c.mem_write(0x20018000,bytes([4,6]));c.reg_write(R0,0x20018000);c.reg_write(SP,0x20010840)
   run(0xc890,0xc894)
   while s.queue:d(*s.queue.popleft())
  assert get(c).sp==page and c.mem_read(x+1532,4)==b'ABCD'
 im,t=render(data,1,job,battery=(3950,0,0))
 key='pro_poe'+str(page);im.save(OUT/(key+'.png'));report[key]=dict(hash=digest(im.tobytes()),text=t['text'][-30:])
 print(key,t['text'][-16:],flush=True)
def group(i):
 if i==0:
  trial('persist',extra,memtest,end)
  show('orig17',second,blob=(OLD/NAME).read_bytes());show('rle17',second)
  assert frames['orig17'].crop((40,65,194,185)).tobytes()==frames['rle17'].crop((40,65,194,185)).tobytes()
  trial('battery9',extra,*nav(0),power,end)
 elif i==1:
  trial('wiggle',extra,*nav(5),wireloop,end)
  check_wire_bars()
  trial('pulse',extra,pulse,end)
 elif i==2:
  for j in [1,2]:trial('link9_'+str(j),extra,*nav(1),lp(j),end)
 elif i==3:
  for j in [3,0]:trial('link9_'+str(j),extra,*nav(1),lp(j),end)
 elif i==4:
  trial('tdr',extra,*nav(2),tdr,end)
 elif i==5:
  for j in range(3):run_poe(j,j==0)
 (OUT/('pro'+str(i)+'.json')).write_text(json.dumps(dict(sha256=digest(data),cases=report),indent=2),'utf8')
if __name__=='__main__':group(int(sys.argv[-1]))
