from pro012 import *
from PIL import ImageChops
def snap(a,key):
 im=a.lcd.image()
 im.save(OUT/(key+'.png'))
 report[key]=dict(hash=digest(im.tobytes()))
 return im
def ports(im,i):
 def green(x,y,w,h):
  return sum(im.getpixel((xx,yy))==(0,255,0) for xx in range(x,x+w) for yy in range(y,y+h))
 got=[green(103,2,36,9),green(232,70,5,33),green(232,186,5,33)]
 idx=0 if i==0 else 1 if i in (1,2) else 2 if i<11 else 3
 assert got==[145*(k==idx) for k in range(3)],(i,got)
 # Match both the outer cut and the gray pixel immediately inside it.
 black,panel,edge,on=(0,0,0),(49,53,58),(74,77,74),(0,255,0)
 for n in range(1,13):
  for y in (37-n,307+n):
   for x in range(n+1):
    for col in (x,239-x):
     assert im.getpixel((col,y))==(panel if x==n else black),(i,col,y)
 top=[edge,panel,black]+[on]*5+[black,black,panel,edge]
 assert [im.getpixel((120,y)) for y in range(3,15)]==(top if idx==0 else [black]*12),i
 for side,y in enumerate((86,202),1):
  if idx==side:
   band=[black,black,edge,panel,black,black]+[on]*5+[black,edge,black]
   assert [im.getpixel((x,y)) for x in range(226,240)]==band,(i,y)
  else:
   assert [im.getpixel((x,y)) for x in range(236,240)]==[black]*3+[panel],(i,y)
def walk(part):
 def traverse(a,c,w,g,call,d,p,dr):
  w(0x20002c48+0xa4,1);d(2)
  for i in range(4*part,4*part+4):
   print('tile',i,flush=True)
   home(i)(a,c,w,g,call,d,p,dr)
   ref=snap(a,'tile%02d'%i)
   ports(ref,i)
   for direction,other in [(1,(i+(3 if i&1 else 1))%12),(2,i|2),(3,i&~2),(5,(i+(11 if i&1 else 9))%12)]:
    p(direction);assert g(MEM+73)==other
    ports(a.lcd.image(),other)
    home(i)(a,c,w,g,call,d,p,dr)
    diff=ImageChops.difference(ref,a.lcd.image()).getbbox()
    assert not diff,(i,direction,diff)
 return traverse
def openit(i):
 def op(a,c,w,g,call,d,p,dr):
  c.mem_map(0x40010000,4096)
  w(0x20002c48+0xa4,1)
  home(i)(a,c,w,g,call,d,p,dr)
  p(4)
  assert (g(MODE),g(MEM+72))==[(5,0),(4,0),(8,0),(6,0),(7,0),(7,4),(10,0),(10,5),(9,0),(2,3),(2,3),(2,1)][i],(i,g(MODE),g(MEM+72))
  snap(a,'open%02d'%i)
  if i==11:
   p(2);p(4);assert g(MODE)==11
   snap(a,'factory_settings')
   p(0);assert (g(MODE),g(MEM+72),get(c).system)==(2,1,1)
   snap(a,'system_back')
  if i==7:
   assert get(c).direct
   p(4,6);assert get(c).sp==1
  if i in (9,10):assert get(c).lp==(i-9)*4
  p(0)
  assert (g(MODE),g(MEM+72),g(MEM+73))==(2,0,i),(i,g(MODE),g(MEM+72),g(MEM+73))
  ports(a.lcd.image(),i)
 return op
import unicorn as u
from unicorn.arm_const import UC_ARM_REG_SP,UC_ARM_REG_R0,UC_ARM_REG_LR,UC_ARM_REG_R5
def test_led(data):
 bias=0x8009000
 cpu=u.Uc(u.UC_ARCH_ARM,u.UC_MODE_THUMB|u.UC_MODE_MCLASS)
 cpu.mem_map(bias+4096,len(data)-4096)
 cpu.mem_write(bias+4096,data[4096:])
 cpu.mem_map(0x20000000,4096)
 cpu.mem_map(0x40010000,8192)
 writes=[]
 def gpio(c,kind,addr,size,value,user):
  assert size==4
  writes.append((addr,value))
 cpu.hook_add(u.UC_HOOK_MEM_WRITE,gpio,begin=0x40010000,end=0x40011fff)
 def run(start,stop,r,v,channel):
  writes.clear()
  cpu.reg_write(UC_ARM_REG_LR,bias+stop+1)
  cpu.reg_write(UC_ARM_REG_SP,0x20000f00)
  cpu.reg_write(r,v)
  cpu.emu_start(bias+start+1,bias+stop,count=150)
  assert writes==[(addr+4*(channel==i),bit) for i,(addr,bit) in enumerate([(0x40010c10,512),(0x40010c10,32768),(0x40011410,4)],1)],writes
 for i in range(4):run(0x8244,0x1198,UC_ARM_REG_R0,i,i)
 for r in range(2):run(0x3284,0x3294,UC_ARM_REG_R5,r,1+r)
 run(0x82b6,0x1198,UC_ARM_REG_R0,0,3)
 print("LED GPIO off, PB9, PB15, PD2, QC x2, restore OK")
 # Exercise the actual BL in the 1 ms scheduler, including its mode return.
 cpu.mem_map(0x20001000,0x3000)
 def put(addr,v,n=1):cpu.mem_write(addr,int(v).to_bytes(n,'little'))
 def field(key,v):put(x+getattr(State,key).offset,v)
 def step(m,ms,color):
  put(MODE,m);put(NOW,ms,4)
  before=len(writes)
  cpu.reg_write(UC_ARM_REG_SP,0x20000f00)
  cpu.reg_write(UC_ARM_REG_R0,0)
  cpu.emu_start(bias+0x13141,bias+0x13144,count=450)
  assert cpu.reg_read(UC_ARM_REG_R0)==m and cpu.reg_read(UC_ARM_REG_SP)==0x20000f00
  if color is None:assert len(writes)==before
  else:assert writes[-3:]==[(addr+4*(color==i),bit) for i,(addr,bit) in enumerate([(0x40010c10,512),(0x40010c10,32768),(0x40011410,4)],1)],(m,ms,color,writes[-3:])
 put(BAT,255)
 for i in [0,1,2,6]:
  put(MEM+72,i);step(2,0,3)
 put(MEM+72,0);step(11,0,3)
 step(5,0,3);put(SCAN,1);step(5,1,None);step(5,32,2);step(5,896,0);step(5,1024,2)
 for phase,color in ((1,3),(2,2),(3,0),(1,3)):
  put(MEM+91,phase);step(6,0,color)
 put(0x20000220,2);step(8,0,3);step(8,512,0)
 put(0x20000220,3);step(8,1024,None)
 for m in (7,9):
  idx=NET+(m==9)
  put(idx,1);step(m,0,3);step(m,512,0)
  put(idx,2 if m==7 else 3);field('ledResult',2);step(m,1024,2)
  field('ledResult',1);step(m,1056,1)
 put(MEM+72,4);put(MEM+94,1);step(7,512,0)
 put(MEM+94,0);field('diagLed',2);step(7,1024,2)
 field('diagLed',1);step(7,1056,1)
 put(MEM+72,0);put(0x20000011,1);step(4,0,3);step(4,512,0)
 put(0x20000011,0);put(0x20000012,1);field('ledResult',2);step(4,1024,2)
 field('running',1);step(4,1920,0);field('ledResult',1);step(4,1952,1)
 step(10,0,3);field('lastActive',1);step(10,32,2)
 put(MEM+72,5);step(10,896,0);step(10,1024,2)
 field('ledFault',1);step(10,1056,1)
 for n in range(1,17):step(10,1056+32*n,1)
 step(10,1600,2);field('lastActive',0);field('held',1);step(10,1632,1)
 put(MEM+72,0);step(2,1664,3)
 put(BAT,30);step(5,1696,None);put(BAT,255);step(0,0,None);step(1,0,None)
 print('LED scheduler, blink, fault hold, menu return and shutdown OK')
def qual(a,c,w,g,call,d,p,dr):
 def check_led(expected):
  saved=g(NOW,4)
  for n in range(32):
   w(NOW,0x10000+n*32,4);assert call('led_tick')==g(MODE)
  w(NOW,0x10400,4);call('led_tick');w(NOW,saved,4)
  assert a.hw['led'][-1]==expected,(expected,a.hw['led'][-8:])
 assert get(c).lp==4
 check_led(3)
 call('net_tick')
 def sample(i,inc=0,r=0xbc40,rx=0):
  w(NOW,i*500,4)
  a.reg.update({17:r,10:0x3800+inc,21:rx,0:0x1000,1:0x24})
  call('net_tick')
  assert a.queue.pop()==(0x79,0)
 for i in range(1,604):
  sample(i,int(i%45==0),0xbc40 if i>=300 else 0xbc00)
 v=get(c)
 assert a.trace.count(10)==603 and g(MEM+24,4)==13
 assert v.qtotal==13 and v.qvalid==301000 and v.qcross==1 and v.qpeak==1
 assert sum(v.minute)==3 and v.qbest==22000 and v.qerr==292500 and v.qprev
 assert sum(v.history5)==13 and len(v.history5)==60
 assert v.bursts==13 and list(v.store.errors.at)[:4]==[225,247,270,292]
 assert sum(x for x in v.store.errors.bins if x!=65535)==13
 d(0x79);check_led(2);snap(a,'quality_summary')
 p(1);snap(a,'quality301')
 assert get(c).lp==5
 p(2);snap(a,'quality15');assert get(c).scale==1
 p(2);snap(a,'quality1');assert get(c).scale==2
 p(2);assert get(c).scale==0
 p(1);snap(a,'quality_phy')
 p(1);snap(a,'quality_log')
 for _ in range(7):p(2)
 assert get(c).scroll==5
 p(1);assert get(c).lp==4 and g(MEM+24,4)==13
 p(5);assert get(c).lp==7 and get(c).qtotal==13
 p(1);p(4,6);assert get(c).qreset
 for i,(r,inc) in enumerate([(0xbc40,0),(0xbc40,5),(0xbc40,0),(0x6c40,7),(0,0)]):
  sample(604+i,inc,r,1)
  if i==0:assert get(c).qtotal==0 and g(MEM+24,4)==13 and a.actions==[0]
  if i==1:assert get(c).alert and get(c).qpeak==5
  d(0x79);check_led([2,1,2,3,1][i])
 v=get(c)
 assert v.qtotal==5 and not v.qprev and g(MEM+24,4)==18 and g(MEM+28,4)==1
 assert v.bursts==1 and v.store.errors.bins[0]==5 and v.events==0 and v.scroll==0
 snap(a,'quality_down')
 w(NOW,610000,4);a.reg[17]=0xbc00;a.reg[10]=0xffff;call('net_tick');dr()
 assert all(n==65535 for n in get(c).minute) and all(n==65535 for n in get(c).history5)
 # A gap is not a clean measurement. Wrap all three rings, then change sensitivity.
 sample(2500,0);d(0x79)
 assert get(c).qclean==0 and sum(n!=65535 for n in get(c).store.errors.bins)==1
 p(2);assert get(c).threshold==1
 sample(2501,19);assert not get(c).alert;d(0x79);check_led(2)
 sample(2502,20);assert get(c).alert;d(0x79);check_led(1)
 sample(2503,20);assert not get(c).alert;d(0x79);check_led(1)
 assert get(c).bursts==2 and get(c).store.errors.sum[1]==59
 p(2);assert get(c).threshold==2
 sample(2515,1);assert get(c).alert and get(c).bursts==3;d(0x79)
 sample(2516,255,rx=65535);d(0x79)
 assert get(c).clipped and get(c).qpeak==255
 snap(a,'quality_sat')
 w(MEM+74,1);p(4)
 assert get(c).qmute==1 and not get(c).mute
 sample(2517,30,0x6c40,65535);d(0x79);check_led(3);snap(a,'quality100')
 p(1);p(1);snap(a,'quality_phy100')
 sample(2518,0,0x2c00,4);d(0x79)
 assert not get(c).qprev and get(c).qtotal==320
 p(0);check_led(3);assert g(MEM+73)==10
 home(9)(a,c,w,g,call,d,p,dr);p(4)
 assert get(c).lp==0 and get(c).qmute and not get(c).mute
 call('net_tick')
 sample(2519,55);assert not get(c).alert
 d(0x79)
 check_led(2);assert get(c).events==1 and get(c).qtotal==320
 p(5);assert get(c).lp==3
 p(2);p(4);assert get(c).target==1 and get(c).mute and get(c).threshold==2
 sample(2520,0,0x2c00);d(0x79);check_led(1)
 sample(2521,0,0);d(0x79);check_led(1)
 sample(2522,0,0xffff);d(0x79);check_led(3)
 sample(2523,0,0x6c40);d(0x79);check_led(2)
 p(4,6);call('net_tick');dr()
 assert get(c).events==0 and get(c).qtotal==320 and not g(MEM+24,4)
 p(1);assert get(c).lp==0
 p(0);home(10)(a,c,w,g,call,d,p,dr);p(4);call('net_tick')
 assert get(c).qtotal==0 and get(c).bursts==0 and get(c).lp==4
 sample(2524,1);d(0x79);check_led(1)
 p(4);assert not get(c).qmute and get(c).mute
def phy(a,c,w,g,call,d,p,dr):
 assert g(MEM,4)==0 and get(c).retry==3
 a.reg[3]=0xffff
 for i in range(3):call('net_tick');dr()
 assert get(c).retry==0 and g(MEM,4)==0 and not a.actions
 a.reg[3]=282;p(4)
 call('net_tick');dr();assert g(MEM,4)==282 and get(c).retry==0
 assert a.trace==[2,3]*4
 snap(a,'recovered')
 a.reg[3]=0;call('initial',1);assert g(MEM,4)==282
def test(group):
 if group<3:trial('walk'+str(group),walk(group))
 elif group<6:
  for i in range(4*(group-3),4*(group-3)+4):trial('back%02d'%i,openit(i))
 elif group==6:
  test_led(data)
  trial('quality_ru',extra,home(10),4,qual,end)
 elif group==7:trial('phy_retry',extra,*nav(0),phy,end)
 (OUT/('xt'+str(group)+'.json')).write_text(json.dumps(dict(sha256=digest(data),cases=report),indent=2),'utf8')
if __name__=='__main__':test(int(sys.argv[-1]))
