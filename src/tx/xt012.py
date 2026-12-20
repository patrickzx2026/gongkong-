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
  if i==10:assert get(c).lp==5
  p(0)
  assert (g(MODE),g(MEM+72),g(MEM+73))==(2,0,i),(i,g(MODE),g(MEM+72),g(MEM+73))
  ports(a.lcd.image(),i)
 return op
def qual(a,c,w,g,call,d,p,dr):
 assert get(c).lp==5
 call('net_tick')
 for i in range(1,604):
  w(NOW,i*500,4)
  a.reg.update({17:0xbc40 if i>=300 else 0xbc00,10:0x3800+int(i%45==0),21:0})
  call('net_tick')
  assert a.queue.pop()==(0x79,0)
 v=get(c)
 assert a.trace.count(10)==603 and g(MEM+24,4)==13
 assert v.qtotal==13 and v.qvalid==301000 and v.qcross==1 and v.qpeak==1
 assert sum(v.minute)==3 and v.qbest==22000 and v.qerr==292500 and v.qprev
 assert sum(v.history5)==13 and len(v.history5)==60
 d(0x79);snap(a,'quality301')
 p(1);assert get(c).lp==0 and g(MEM+24,4)==13
 p(5);assert get(c).lp==5 and get(c).qtotal==13
 p(4,6)
 for i,(r,inc) in enumerate([(0xbc40,0),(0xbc40,5),(0xbc40,0),(0x6c40,7),(0,0)]):
  w(NOW,(604+i)*500,4);a.reg.update({17:r,10:0x3800+inc,21:1})
  call('net_tick')
  if i==0:assert get(c).qtotal==0 and g(MEM+24,4)==13 and a.actions==[0]
  if i==1:assert get(c).alert and get(c).qpeak==5
  dr()
 assert get(c).qtotal==5 and not get(c).qprev and g(MEM+24,4)==18 and g(MEM+28,4)==1
 snap(a,'quality_down')
 w(NOW,610000,4);a.reg[17]=0xbc00;a.reg[10]=0xffff;call('net_tick');dr()
 assert sum(get(c).minute)==0 and all(n==65535 for n in get(c).history5)
 w(MEM+74,1);p(4)
 assert get(c).mute==1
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
 elif group==6:trial('quality_ru',extra,home(10),4,qual,end)
 elif group==7:trial('phy_retry',extra,*nav(0),phy,end)
 (OUT/('xt'+str(group)+'.json')).write_text(json.dumps(dict(sha256=digest(data),cases=report),indent=2),'utf8')
if __name__=='__main__':test(int(sys.argv[-1]))
