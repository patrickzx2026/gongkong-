"""Unicorn verification of patched 2.0.9 TX. No peripherals or host disks."""
from aap012 import *
from ports006 import slots
from render010 import render,BIAS,u,Image
from emulate_measurements_209 import Scene
from unicorn.arm_const import (UC_ARM_REG_R0 as R0, UC_ARM_REG_R1 as R1, UC_ARM_REG_R2 as R2,
 UC_ARM_REG_R3 as R3, UC_ARM_REG_LR as LR, UC_ARM_REG_SP as SP, UC_ARM_REG_PC as PC)
data,sym,sites=build()
if '--released' in sys.argv:
 disk=(DEST/NAME).read_bytes()
 require(disk==data,'Release mismatches reproducible build')
 data=disk
if '--check' in sys.argv:
 OUT=OUT/'recheck'
 OUT.mkdir(exist_ok=True)
report={}
frames={}
class Sim(Scene):
 def __init__(self,ops):
    super().__init__(2)
    self.ops=ops
    self.hw={}
    self.net=[]
    self.trace=[]
    self.reg={2:0,3:282}
    self.adc=[]
    self.actions=[]
 def stub(self,c,ip,z,a):
    p=ip-BIAS
    v=c.reg_read(R0)
    value=0
    if p in (0x8244,0x82b6):self.hw.setdefault('led',[]).append(v if p==0x8244 else 3)
    elif p==0x13b28:self.hw.setdefault("freed",[]).append(v)
    elif p==0x7a70:value=c.mem_read(0x20000043,1)[0]
    elif p==0xa26c:self.net.append(v)
    elif p==0x8c9c:
        turn=self.hw['runs'].pop(0)
        if turn:
            c.mem_write(0x20002a4c,struct.pack('<4H',*turn))
            c.mem_write(0x20000298,b'\x02')
            self.hw['commit']=True
            c.reg_write(PC,BIAS+sym['commit']+1)
            return
    elif p==0xec58:value=self.reg.get(v,0);self.trace.append(v)
    elif p==0x145a8:self.actions.append(v)
    elif p==0x79dc:value=self.adc.pop(0)
    elif p==0xcdb2:value=self.hw.get('gpio',0)
    elif p==0xbcb4:self.trace.append(('stock',list(c.mem_read(v,2))))
    c.reg_write(R0,value)
    c.reg_write(PC,c.reg_read(LR))
 def __call__(self,c,run,dispatch):
    def w(p,v,n=1):c.mem_write(p,int(v).to_bytes(n,'little'))
    def g(p,n=1):return int.from_bytes(c.mem_read(p,n),'little')
    def call(p,*args,stop=0x1198):
        if isinstance(p,str):p=sym[p]
        sp=0x20010840
        c.reg_write(SP,sp)
        c.reg_write(LR,(BIAS+stop)|1)
        for reg,v in zip((R0,R1,R2,R3),args):c.reg_write(reg,v)
        run(p,stop)
        require(c.reg_read(SP)==sp,hex(p))
        return c.reg_read(R0)
    def drain():
        n=0
        while self.queue:
            m,p=self.queue.popleft();dispatch(m,p);n+=1
            require(n<50,'loop')
    def press(b,e=3,now=True):
        c.mem_write(0x20018000,bytes([b,e]))
        call(0xc890,0x20018000,stop=0xc894)
        if now:drain()
    w(0x20000140,2);w(0x20000141,4)
    for p in (0x5654,0x137b8,0x828a):
        c.hook_add(u.UC_HOOK_CODE,self.intercept,begin=BIAS+p,end=BIAS+p)
    for p in (0xee64,0x8998,0x13b28,0x79dc,0xcdb2,0xec58,0x145a8,0xa26c,0x13b8c,0x8244,0x82b6,0xf460,0x10128,0x8c9c,0xbcb4):
        if p!=0xbcb4 or not self.hw.get("physical"):c.hook_add(u.UC_HOOK_CODE,self.stub,begin=BIAS+p,end=BIAS+p)
    if self.hw.get('physical'):
        c.hook_add(u.UC_HOOK_CODE,self.stub,begin=BIAS+0x8974,end=BIAS+0x8974)
    require(g(MEM,204)==0 and not any(c.mem_read(0x20002444,1536)),'startup')
    w(MEM+204,0xfacebeef,4)
    if battery in self.ops:c.hook_add(u.UC_HOOK_CODE,self.stub,begin=BIAS+0x7a70,end=BIAS+0x7a70)
    self.run=run
    dispatch(2)
    for op in self.ops:
        if callable(op):op(self,c,w,g,call,dispatch,press,drain)
        elif type(op)==tuple:press(*op)
        else:press(op)
    drain()
    require(g(MEM+204,4)==0xfacebeef,'RAM overrun')
    self.results.update(trace=self.trace,net=self.net,power=self.actions,ram=c.mem_read(MEM,204).hex())
def show(k,*ops,blob=None):
 scene=Sim(ops)
 im,t=render(blob or data,1,scene,battery=(3950,0,0))
 frames[k]=im;im.save(OUT/(k+'.png'))
 report[k]=dict(hash=digest(im.tobytes()),result=scene.results)
 print(k,flush=True)
 return scene
M=(4,6)
def first():
 def asset(a,c,w,g,call,d,p,dr):
    call(0xce84)
    call(0x6116,40,65,16,0)
 show('stock_image',asset,blob=(OLD/NAME).read_bytes())
 show('image',asset)
 require(frames['image'].crop((40,65,194,185)).tobytes()==frames['stock_image'].crop((40,65,194,185)).tobytes(),'RLE')
 show('tools',5,2,4)
 a=show('hold',M,(4,12),(4,8),(4,7),0,5,2,4)
 require(not a.trace and frames['hold'].tobytes()==frames['tools'].tobytes(),'hold')
 a=show('back',5,2,4,0)
 require(a.results['ram'][146:148]=='0b','short M')

def home(i):
 def go(a,c,w,g,call,d,p,dr):
    cur=g(MEM+73)
    pos=lambda v:(v//4*2+(v&1))
    diff=(pos(i)-pos(cur))%6
    for _ in range(min(diff,6-diff)):p(1 if diff<=3 else 5)
    if (i^cur)&2:p(2 if i&2 else 3)
    assert g(MEM+73)==i,(i,g(MEM+73))
 return go
def nav(i):
    n=[11,9,5,7,11,1][i]
    def sysrow(a,c,w,g,call,d,p,dr):
        from pro012 import get
        n=0 if i==0 else 2
        diff=(n-get(c).system)%3
        if diff:p(2 if diff==1 else 3)
        p(4)
    return [home(n),4]+([sysrow] if n==11 else [])
def link(a,c,w,g,call,d,p,dr):
    call('initial',1)
    for i,r in enumerate([0,0,0xac00,0x4c00,0,0,0xac00]):
        w(0x20000184,500*(i+1),4);a.reg.update({17:r,10:3,21:7});call('net_tick');dr()
    require(a.trace.count(10)==3 and a.trace.count(21)==3 and a.actions==[1,0],'monitor')
    require([g(MEM+i,4) for i in [12,16,20,24,28,32,36]]==[1000,1000,7,6,1,1,2],'counters')
def close(a,c,w,g,call,d,p,dr):
    p(0);call('net_tick');require(a.actions[-1]==1,'power down')
def start(a,c,w,g,call,d,p,dr):
    call('initial',1);w(0x20000184,7200000,4);w(0x200001e4,25840,4);w(0x200001e8,24032,4)
def diag(a,c,w,g,call,d,p,dr):
    a.hw['runs']=[(1980,2000,1910,2050),(2000,2000,2000,2050),(2000,2000,0,2050),(2100,2000,65535,2050)]
    require(a.net[-1]==0,'start')
    call('measure');dr()
    require(not a.hw['runs'] and g(MEM+50,2)==2000,'diag')
def scope(a,c,w,g,call,d,p,dr):
    w(0x20002a80,176);w(0x20002a82,2)
    c.mem_write(0x20002a84,bytes([0]*12+[20]*20+[70]*20+[30]*9+[72]*20+[48]*20+[75]*12+[90,100,122,135,150,168]+[190]*22+[180,170,160,169,180]+[190]*30))
def wire(rx=1,fault=None):
 def f(a,c,w,g,call,d,p,dr):
    w(0x20000010,rx)
    dest=[1,0,5,4,3,2,7,6,9]
    for j in range(9):
        for k in range(9):
            if k==j:continue
            val=[1655,1975,2319,2607,2935,3183,3391,3679,4095][j] if rx else (60 if k==dest[j] else 4095)
            if fault=='open':val=4095
            if fault=='dup' and j==2:val=1655
            a.adc.extend([0,0,4095,4095,4095]+[val]*6)
    p(4,3,False);p(4,3,False);dr()
    require(not a.adc and not g(0x20000011),'sample count')
    exp=[1,2,3,4,5,6,7,8,0] if rx else [2,1,6,5,4,3,8,7,0]
    if fault=='open':exp=[0]*9
    if fault=='dup':exp[0]=exp[2]=10
    require(list(c.mem_read(0x20000222,9))==exp,'map')
 return f
def flash(a,c,w,g,call,d,p,dr):
    w(0x20000140,6);w(0x20000299,2)
    for i in range(37):
        w(0x20000184,i*500,4);a.hw['gpio']=i>=28;call('net_tick')
    require(a.actions==[1,0,1,0,1,0],'backoff '+str(a.actions))
    for k in (5,6,7):
        w(0x20000140,k);w(0x2000015c,90,2);call('idle_task')
        require((g(0x2000015c,2)==0)==(k!=7),'autooff')
def demos():
    show('smart',flash)
    for name,pref in [('en_',[]),('ru_',nav(4)+[4,0,0])]:
        for i,k,ops in [(0,'info',[start,4]),(1,'link',[link]),(2,'diag',[4,diag]),(3,'scope',[scope,3]),(4,'settings',[]),(5,'rx',[wire()])]:
            show(name+k,*pref,*nav(i),*ops)
    show('power',*nav(1),link,close)
    show('switch',*nav(5),wire(0))
    show('open',*nav(5),wire(1,'open'))
    show('dup',*nav(5),wire(1,'dup'))
    show('ref',*nav(2),4,diag,1,0,*nav(4),3,3,4)

def saving(a,c,w,g,call,d,p,dr):
 mem=0x807f800
 c.mem_map(0x807f000,4096)
 record=bytearray((i*7%256 for i in range(200)))
 record[160:162]=bytes.fromhex('1897')
 record[165]=1
 c.mem_write(0x20002c48,bytes(record))
 lock=[]
 def stub(u,ip,z,t):
    v=u.reg_read(R0);off=ip-BIAS
    if off==0xc964:
        require(mem<=v<mem+204,'flash write')
        w(v,u.reg_read(R1),4)
    if off==0xc8ac:require(v==mem,'erase')
    if off==0xc950:lock.append(1)
    u.reg_write(R0,0);u.reg_write(PC,u.reg_read(LR))
 for x in (0xc9bc,0xc964,0xc8ac,0xc950,0x2cb8,0xa460):
    c.hook_add(u.UC_HOOK_CODE,stub,begin=BIAS+x,end=BIAS+x)
 for i in range(3):
    call(0x71ac)
    require(c.mem_read(mem,200)==record,'settings content')
    c.mem_write(0x20002c48,bytes(200))
    call(0x6f7c)
    require(c.mem_read(0x20002c48,200)==record,'load')
 require(len(lock)==3 and a.hw.get('freed')==[0x20002ff8+208*i for i in range(6)],str(a.hw))
def battery(a,c,w,g,call,d,p,dr):
    # Isolate AAP display debounce from the factory level hold.
    w(MEM+145,0)
    for i,level in enumerate([80,30,80,40,40,40]):
        w(0x20000043,level)
        got=call('gauge');require(got==[80,80,80,80,40,40][i],('battery filter',i,got,g(MEM+143),g(MEM+144)))
    w(0x20000041,20);p(4,6)
    require(a.trace==[('stock',[4,6])],'warning bypass')
    require(call('handle',4,0)==4,'suppressed battery')
def mcheck(a,c,w,g,call,d,p,dr):
    require(call('handle',4,0)==4,'poll suppressed')
def small():
 show('saving',saving)
 show('battery',battery)
 show('ru_home',*nav(4),4,0,0)
 show('ru_main',*nav(4),4,0,mcheck)
 show('t568a',*nav(4),2,1,0,0,*nav(5),wire(0))
 show('min_max',*nav(2),4,diag,1)
 show('scope_empty',*nav(3))
 show('scope_scroll',*nav(3),scope,3,3,4,5,5)

def native():
 from probe_poe_002 import Sequence
 for k in ['speed','length','poe','sag','scope_back','about','options','scan','qc','flash']:
  def job(c,run,d):
   c.mem_write(MEM+74,b'\1')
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
  name='ru_stock_'+k;frames[name]=im;im.save(OUT/(name+'.png'))
  report[name]=dict(hash=digest(im.tobytes()),stock_text=t['text'])
  print(name,t['text'][-6:],flush=True)


def limits(a,c,w,g,call,d,p,dr):
    require(g(MEM+76)==69,'default NVP')
    for raw,zero,nvp,v in [(2100,10,69,2000),(2000,0,50,1449),(100,20,99,0),(6900,0,99,9900)]:
        w(MEM+76,nvp);w(MEM+77,zero)
        require(call('adjust',raw)==v,'calibration')
    w(MEM+78,2);p(1)
    require(g(MEM+76)==99,'NVP max')
    w(MEM+76,50);p(5)
    require(g(MEM+76)==50,'NVP min')
    w(MEM+78,3);w(MEM+77,20);p(1)
    require(g(MEM+77)==20,'zero max')
    w(MEM+77,0);p(5)
    require(g(MEM+77)==0,'zero min')
    w(MEM+78,5);w(MEM+50,2000,2);w(MEM+52,220,2);p(4)
    require(g(MEM+76)==76,'REF')
def missed(a,c,w,g,call,d,p,dr):
    a.hw['runs']=[None,(0,0,0,0),None,None]
    call('measure');dr()
    require(not a.hw['runs'] and g(MEM+50,2)==0,'empty ref')
def no_id(a,c,w,g,call,d,p,dr):
    a.reg={2:65535,3:65535,17:0xac00};call('net_tick');call('net_tick');dr()
    require(a.trace==[2,3,2,3,17],'unidentified PHY extended reads')
def session(a,c,w,g,call,d,p,dr):
    p(4,3,False);w(0x20000140,2);dr()
    require(not a.adc and not g(0x20000011),'stale run')
    call(0x3394);dr()
    p(4,3,False);call(0x3394);dr()
    require(not g(0x20000012),'reuse across sessions')
    wire()(a,c,w,g,call,d,p,dr)
def extra():
 show('calibration',*nav(4),limits)
 show('unknown',*nav(1),no_id)
 show('timeouts',*nav(2),4,missed)
 show('stale_visit',*nav(5),session)
 show('menu_back',1,5)
 show('root')
 require(frames['root'].tobytes()==frames['menu_back'].tobytes(),'menu restore')
def all_cases():
 jobs=[first,demos,small,native,extra]
 if '--part' in sys.argv:
    i=int(sys.argv[-1]);jobs[i]()
    (OUT/('suite'+str(i)+'.json')).write_text(json.dumps(dict(sha256=digest(data),cases=report)),encoding='utf-8')
    return
 if '--join' in sys.argv:
    for i in range(len(jobs)):
        q=json.loads((OUT/('suite'+str(i)+'.json')).read_text(encoding='utf-8'))
        require(q['sha256']==digest(data),'part');report.update(q['cases'])
    for k in report:frames[k]=Image.open(OUT/(k+'.png')).copy()
    require(len(report)==47,'joined')
 else:
    for fn in jobs:fn()
 groups={'preview':['ru_main','ru_link','ru_diag','ru_stock_sag'],'cable':['ru_rx','switch','t568a','dup'],'more':['ru_home','ru_info','ru_settings','ru_stock_speed']}
 for name,group in groups.items():
    img=Image.new('RGB',(984,320),'#343942')
    for i,k in enumerate(group):img.paste(frames[k],(248*i,0))
    img.save(OUT/(name+'.png'))
 result=dict(sha256=digest(data),count=len(report),cases=report,symbols=sym,patches=sites)
 (OUT/'tests.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print('passed',len(report),digest(data))
if __name__=='__main__':all_cases()
