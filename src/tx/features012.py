"""Drive the TX 014 Thumb image with scripted physical key events and synthetic GPIO/ADC."""
from test_aap012 import *
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from time import perf_counter
MODE=0x20000140
NOW=0x20000184
UNIT=0x200002a4
BAT=0x20000041
PB=0x40010c04
PA=0x40010804
SCAN=0x200000d4
NET=0x20000298
def trial(name,*ops):
 t0=perf_counter()
 scene=Sim(ops)
 scene.hw['physical']=True
 im,t=render(data,1,scene,battery=(3950,0,0))
 im.save(OUT/(name+'.png'))
 frames[name]=im
 report[name]=dict(hash=digest(im.tobytes()),result=scene.results,text=t['text'])
 print(name,round(perf_counter()-t0,1),t['text'][-9:],flush=True)
 return t['text']
def power_test(a,c,w,g,call,d,p,dr):
 st=a.hw['input']
 stopped=[]
 def power(cpu,ip,z,t):
    stopped.append(cpu.reg_read(R0));cpu.reg_write(PC,cpu.reg_read(LR))
 c.hook_add(u.UC_HOOK_CODE,power,begin=BIAS+0xd8c4,end=BIAS+0xd8c4)
 def read(v,ms,charge=0):
    w(NOW,ms,4);st[0x7ba8]=v;st[0x7bc8]=charge;d(4)
    return g(BAT)
 for i,v in enumerate([3140,3550,3149,3149,3150,3100,3149]):
    require(read(v,1000*i)==255,'premature shutdown')
 require(read(3100,6001)==255,'UI refresh counted twice')
 require(read(3149,7000)==30,'three low readings')
 require(read(3249,8000)==30,'hysteresis')
 call(0x4f60);require(g(BAT)==29,'29')
 read(3250,9000);call(0x4f60);dr()
 require(g(BAT)==255 and g(MEM+176,2)==1,'recover')
 for i in range(3):require(read(3100,10000+i*1000)==(30 if i==2 else 255),'second series')
 st[0x7bc8]=1;call(0x4f60);dr()
 require(g(BAT)==255 and g(MEM+176,2)==2,'charging')
 for i in range(3):require(read(3000,14000+i*1000)==(30 if i==2 else 255),'third series')
 for i in range(29):call(0x4f60)
 require(not stopped and g(BAT)==1,'early off')
 call(0x4f60);require(stopped==[3] and g(BAT)==0,'no shutdown')
 w(BAT,255);read(3820,50000)
 require(g(MEM+172,2)==3000,'minimum')
 a.results['battery']=['single glitch','redraw','3150','3249','3250','charging','30 ticks','power_off(3)']
def scanner(alt=0,kind=1,check=False):
 def run(a,c,w,g,call,d,p,dr):
    c.mem_map(0x40010000,4096)
    w(PA,0x76543213,4);w(PB,0x893bcdef,4)
    w(MEM+181,alt)
    call(0xb342);dr()
    if kind==2:p(2)
    p(4)
    require(g(SCAN)==1 and g(SCAN+1)==kind,'selection')
    def step():
        call(0xf762,stop=0xf766)
        a1=g(PA,4);b1=g(PB,4)
        require((a1&~15)==0x76543210 and (b1&~0xf00000)==0x890bcdef,'adjacent bits')
        require((a1&15) in (3,11) and (a1&15)==((b1>>20)&15),'carrier')
        return int((a1&15)==11)
    n=1600 if check else 12
    out=[step() for _ in range(n)]
    expected=[(0xb6b6>>(15-(i//50)%16))&1 if kind==1 else int((i*33)%400<200 if alt else i%12<6) for i in range(n)]
    require(out==expected,'chip edges')
    if check:
        step()
        require(c.reg_read(UC_ARM_REG_PRIMASK)==0,'IRQ mask')
        w(NOW,8500,4);p(0);require(not step() and not g(SCAN),'pause')
        w(NOW,10000,4);p(4);require(step()==1,'resume')
        p(2 if kind==1 else 3);require(step()==1 and g(SCAN+1)==3-kind,'toggle')
        p(2);step()
    w(NOW,66500,4);d(11);dr()
    a.results.update(ticks=n,carrier_high=sum(out),mode=kind,alt=alt)
 return run
def flasher(stop):
 def run(a,c,w,g,call,d,p,dr):
    call(0xa194,6);dr()
    w(NET+1,2);d(31);dr()
    for i in range(stop+1):
        w(NOW,i*500,4);a.hw['gpio']=i>=2 and i not in (6,7)
        call('net_tick');dr()
    require(g(MEM+91)==(1 if stop<2 else 2 if stop<5 or stop>=8 else 3),('phase',g(MEM+91)))
    require(g(MEM+168,4)==int(stop>=5),'cycle counter')
    if stop>=2:require(g(MEM+164,4)==(500 if stop>=8 else 1000),'time')
    if stop==8:
        p(0);require(g(MODE)==2,'flash exit')
        d(0x7b)
 return run
def picker(a,c,w,g,call,d,p,dr):
 call(0xa194,7);dr()
 require(g(UNIT)==2,'metres default')
 for key,expect in [(1,1),(1,0),(1,2),(5,0),(5,1),(5,2)]:
    p(key);require(g(UNIT)==expect,('units',key,expect,g(UNIT)))
 for j in [2,1,0]:
    w(UNIT,j)
    for cm in [0,1,100,1245,1250,25000,60000,65535]:
        expect=0 if cm==65535 else ((cm+5)//10 if j==2 else cm if j==1 else (cm*100+127)//254)
        require(call('convert',cm)==expect,'conversion')
 w(UNIT,2)
def return_to(i):
 def run(a,c,w,g,call,d,p,dr):
    idx=[11,9,5,7,11,1][i]
    assert g(MEM+73)==idx
    p(0)
    assert (g(MODE),g(MEM+72),g(MEM+73))==(2,int(idx==11),idx),(i,g(MODE),g(MEM+72),g(MEM+73))
    if i==1:call('net_tick')
    if idx==11:
        p(0);assert g(MEM+73)==11 and not g(MEM+72)
 return run
def direct(a,c,w,g,call,d,p,dr):
 call(0x3394);dr();p(0)
 require(g(MODE)==2 and not g(MEM+72),'HOME')
def basic():
 trial('battery007',power_test,*nav(0))
 trial('scan_d',scanner(0,1,True))
 trial('scan_a',scanner(0,2,True))
 trial('scan_817',scanner(1,2,True))
 for i in (0,2,5,8):trial('flash'+str(i),flasher(i))
 trial('default',picker)
def menus():
 for i in range(6):
    trial('return'+str(i),*nav(i),return_to(i))
 trial('direct',direct)
 trial('analog_setting',*nav(4),3,4)
def measurements():
 import prior007 as pr
 for j,k,n in [(2,'M','12.5'),(1,'CM','1250'),(0,'IN','492')]:
    for page in [1,2]:
        name='unit_'+k+str(page)
        trialset=[(1250,1270,0,1240),(1250,1290,65535,1250)]
        scene=pr.Nav(7,keys=[2] if page==2 else [],tests=trialset if page==2 else [],unit=j,cm=(1250,1270,0,25000))
        im,t=render(data,1,scene,battery=(3950,0,0))
        print(name,t['text'][-20:],flush=True)
        require(any(n==v or ' = '+n in v for v in t['text'][-12:]),name)
        im.save(OUT/(name+'.png'));frames[name]=im
        report[name]=dict(hash=digest(im.tobytes()),text=t['text'])
if __name__=='__main__':
 groups=sys.argv[1:] or ['basic','menus','measurements']
 for key in groups:
    globals()[key]()
    (OUT/('checks_'+key+'.json')).write_text(json.dumps(dict(sha256=digest(data),cases=report),indent=2),'utf8')
    report.clear()
