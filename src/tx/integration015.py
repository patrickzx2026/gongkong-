from xt012 import *
def integration(a,c,w,g,call,d,p,dr):
 w(0x20002c48+0xa4,0)
 saving(a,c,w,g,call,d,p,dr)
 w(0x20002c48+0xa4,0)
 addr=0x807f800;ram=0x20002c48
 # TX 014 and factory data with the old Chinese selector share the same fallback.
 assert g(addr+165)==1
 w(addr+165,2);call(0x6f7c);assert g(ram+165)==1 and not g(MEM+74)
 w(ram+162,2);w(ram+163,5);w(ram+164,0);home(11)(a,c,w,g,call,d,p,dr);p(4);p(2);p(4)
 assert g(MODE)==11 and g(MODE+2)==1
 p(1)
 assert g(MODE)==11
 assert g(MEM+74)==1 and g(ram+165)==1
 snap(a,'native_ru')
 p(5);assert not g(MEM+74) and g(ram+165)==1
 snap(a,'native_en')
 p(1);p(0);p(2);p(4)
 assert g(MEM+72)==6 and g(MEM+74)
 p(1);assert not g(MEM+74)
 p(0);p(0);assert g(MODE)==2 and not g(MEM+72)
 before=g(MEM+73)
 p(4,6);assert g(MEM+72)==8
 p(4,12);p(4,8);p(4,7)
 assert not get(c).paused
 snap(a,'session_a')
 p(1);assert get(c).col==3
 p(5);assert get(c).col==2
 start=get(c).shape
 for _ in range(4):p(3)
 assert get(c).shape==start
 call('tick_mode');dr();assert get(c).line==1
 p(4);call('tick_mode');dr();assert get(c).line==1 and get(c).paused
 p(4);p(2);assert any(get(c).grid)
 def line():
  for i in range(14):w(x+State.grid.offset+4*i,0 if i<13 else 0x11110011,4)
  setx(w,'shape',3,2);setx(w,'col',2);setx(w,'line',13)
  call('settle')
 for i in range(10):
  line();assert get(c).score==get(c).best==i+1 and not any(get(c).grid)
 w(x+State.grid.offset,0x00011100,4)
 setx(w,'line',12);setx(w,'shape',3,2)
 call('settle');assert get(c).paused==2
 snap(a,'session_b');p(4);line();assert get(c).score==1 and get(c).best==10
 p(0);d(0xcc);assert not g(MEM+72) and g(MEM+73)==before
 # A new record, normal shutdown, then two successive boots.
 for k in range(2):
  call(0x71ac);setx(w,'best',0);call(0x6f7c)
  assert get(c).best==10 and g(ram+165)==1
 for n in (1,2,10,128,255):
  setx(w,'best',n);setx(w,'threshold',n%3)
  call(0x71ac);setx(w,'best',0);setx(w,'threshold',0);call(0x6f7c)
  assert get(c).best==n and get(c).threshold==n%3 and g(ram+165)==1
  for bit in range(8):
   w(addr+165,n^(1<<bit));setx(w,'best',0);call('read_settings',ram,addr,200)
   assert get(c).best==0 and g(ram+165)==1
  w(addr+165,n)
 print('OK',flush=True)
scene=Sim([extra,integration,end]);scene.hw['physical']=True
render(data,1,scene,battery=(3950,0,0))
