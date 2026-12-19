"""Enter Scope from the first menu with physical keys, drive actual conversion events."""
from xt012 import *
class Live(Sim):
 def stub(self,c,ip,z,t):
  if ip==BIAS+0x79dc:
   c.reg_write(R0,self.inputs['adc'][c.reg_read(R0)])
   c.reg_write(PC,c.reg_read(LR))
  else:super().stub(c,ip,z,t)
def run(a,c,w,g,call,d,p,dr):
 assert get(c).direct==1 and g(MODE)==10 and g(MEM+72)==5
 c.mem_map(0x40010000,4096)
 pending=[]
 def send(u,ip,z,t):
  pending.append(u.reg_read(R0));u.reg_write(R0,1);u.reg_write(PC,u.reg_read(LR))
 c.hook_add(u.UC_HOOK_CODE,send,begin=BIAS+0xb07c,end=BIAS+0xb07c)
 for i,(adc,pins) in enumerate([(0,192),(560,192),(560,192)]+[(1500,64)]*15+[(1300,64)]*3+[(1500,64)]*43):
  w(NOW,i*5,4);a.inputs['adc']=[100+adc,100,100,100];w(0x40010808,pins,4)
  w(0x20018040,1);call(0xb168,0x20018040)
  while pending:
   assert pending.pop(0)==2
   w(0x20018040,2);call(0xb168,0x20018040)
  dr()
 assert get(c).dips==1 and get(c).maxV==48339 and g(0x20002a80)==176 and g(MEM+72)==5
 snap(a,'live_scope')
 p(4,6);snap(a,'live_poe');p(4,6);snap(a,'live_dips');p(0)
 assert g(MODE)==2 and g(MEM+73)==7 and not get(c).direct and not g(MEM+72)
if __name__=='__main__':
 a=Live([extra,home(7),4,run,end]);a.hw['physical']=True
 im,t=render(data,1,a,battery=(3950,0,0))
 ports(im,7)
 print(t['text'][-18:])
 (OUT/'xt8.json').write_text(json.dumps(dict(sha256=digest(data),cases=report),indent=2),'utf8')
