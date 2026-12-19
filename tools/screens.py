"""Update the curated English display set from one tested run."""
import sys,json,hashlib,os,shutil
from pathlib import Path
repo=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]).resolve()
os.environ['AAP_INPUTS']=str(Path(sys.argv[2]).resolve())
os.environ['AAP_ZIG']=os.environ.get('AAP_ZIG') or str(Path(__import__('ziglang').__file__).parent/('zig.exe' if os.name=='nt' else 'zig'))
sys.path.insert(0,str(folder/'tx'))
del sys.argv[1:]
from test_aap012 import *
assert data==(OUT/'candidate.dat').read_bytes()
assert digest(data)=='96cda4456b2e0a3f33a4b9bee326725b83142da89cef136daeb97ff4330c7a39'
def native():
 from probe_poe_002 import Sequence
 for k in ['speed','poe','about']:
  def job(c,run,d):
   c.mem_write(MEM+74,b'\0')
   if k=='speed':s=Scene(9,reg11=0xac4c,peer=(0x41e1,0x7812),phyid=0x11a)
   elif k=='length':s=Scene(7,cm=(2001,2025,2003,2060),unit=2)
   elif k in ['poe','sag','scope_back']:s=Sequence([(0,192),(560,192),(560,192)]+[(1500,64)]*8+[(1000,64)]+[(1500,64)]*52)
   else:
    state,msg={'about':(11,52),'options':(11,50),'scan':(5,9),'qc':(8,12),'flash':(6,30)}[k]
    c.mem_write(0x20000140,bytes([state,0,0,int(k=='about')]))
    q=Sim([])
    for x in [0x5654,0x137b8,0x13b28,0x828a]:
        c.hook_add(u.UC_HOOK_CODE,q.intercept,begin=BIAS+x,end=BIAS+x)
    for x in [0x13b8c,0x8244,0xcdb2]:
        c.hook_add(u.UC_HOOK_CODE,q.stub,begin=BIAS+x,end=BIAS+x)
    d(54);d(msg)
    while q.queue:d(*q.queue.popleft())
    return
   s(c,run,d)
   if k in ['sag','scope_back']:
    for key in [(4,6)]+([(0,3)] if k=='scope_back' else []):
     c.mem_write(0x20018000,bytes(key));c.reg_write(R0,0x20018000);c.reg_write(SP,0x20010840)
     run(0xc890,0xc894)
     while s.queue:d(*s.queue.popleft())
    require(c.mem_read(MEM+72,1)==bytes([5 if k=='sag' else 0]),'scope')
  im,t=render(data,1,job,battery=(3950,0,0))
  name='en_stock_'+k;frames[name]=im;im.save(OUT/(name+'.png'))
  report[name]=dict(hash=digest(im.tobytes()),stock_text=t['text'])
  print(name,t['text'][-6:],flush=True)


native()

for target in (repo/'docs/screens').glob('*.png'):
 source=OUT/target.name
 if not source.is_file():raise RuntimeError(target.name)
 if source.read_bytes()!=target.read_bytes():
  print('updated',target.name)
  shutil.copyfile(source,target)
