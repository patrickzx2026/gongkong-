"""Regression TX-011-01. Exercise the real key routes. Count buzzer requests only."""
from xt012 import *
volume=0x20002cec
events=[]
def run(a,c,w,g,call,d,p,dr):
 c.mem_map(0x40012000,4096)
 w(volume,0)
 seen=[]
 def trace(cpu,ip,size,ctx):
  if ip-BIAS==0x8974:seen.append(cpu.reg_read(R0))
 c.hook_add(u.UC_HOOK_BLOCK,trace,begin=BIAS+0x8974,end=BIAS+0x8974)
 def key(label,k,count=1,event=3):
  seen.clear();p(k,event)
  assert seen==[100]*count,(label,seen)
  events.append([label,g(MODE),g(MEM+72),g(volume),len(seen)])
 home(11)(a,c,w,g,call,d,p,dr)
 key('System muted',4,0)
 key('Settings row muted',2,0)
 key('Settings muted',4,0)
 key('stock Light',2)
 key('stock Volume',2)
 key('Volume on',1)
 assert g(volume)==1
 key('return from Settings',0)
 assert (g(MODE),g(MEM+72),get(c).system,g(volume))==(2,1,1,1)
 key('System down',2)
 key('AAP Settings',4)
 key('AAP row',2)
 key('back to System',0)
 key('back to Home',0)
 key('home right',1)
 key('home left',5)
 key('hold M home',4,0,6)
 key('repeat home',1,0,12)
 w(volume,0);p(0);w(volume,1)
 assert g(volume)==1
 home(11)(a,c,w,g,call,d,p,dr)
 w(volume,0)
 key('System muted again',4,0)
 key('System cursor muted',2,0)
 key('exit muted',0,0)
 key('home muted',1,0)
 key('hold M muted',4,0,6)
 p(0)
 w(volume,1)
 home(0)(a,c,w,g,call,d,p,dr)
 key('enter Scan',4)
 key('Scan mode',2)
 key('Scan info hold',4,0,6)
 key('Scan info close',4,0,6)
 assert g(volume)==1
scene=Sim([run]);scene.hw['physical']=True
render(data,1,scene,battery=(3950,0,0))
(OUT/'sound.json').write_text(json.dumps(dict(sha256=digest(data),events=events,scope='Buzzer routine calls, no physical audio'),indent=2))
print('PASS',len(events),'key events')
