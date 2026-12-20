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
assert digest(data)=='b8336c7983b941ce8e20cc04839e8558dcf649aaef3322e427bfa73f38966ff7'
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


def factory_screen(mode, *events):
    """Run the original menu and tool handlers with synthetic hardware inputs."""
    def job(cpu, run, dispatch):
        scene = Scene(mode)
        def hook(offset, handler):
            addr = BIAS + offset
            cpu.hook_add(u.UC_HOOK_CODE, handler, begin=addr, end=addr)

        for offset in (0x5654, 0x137b8, 0x13b28, 0x828a, 0x13b8c, 0x8244, 0xcdb2, 0x13b8):
            hook(offset, scene.intercept)
        cpu.mem_write(0x20000140, bytes([mode, 4 if mode == 2 else 0, 0, 0]))
        if mode == 2:
            cpu.mem_write(0x20002c48 + 0xa4, b'\x01')
            for offset in (0x62fc, 0x10818, 0x58dc, 0x633c):
                cpu.reg_write(SP, 0x20010858)
                cpu.reg_write(LR, (BIAS + 0x1100) | 1)
                cpu.reg_write(R0, 0)
                run(offset, 0x1100)
            return
        if mode == 4:
            # Straight-through cable, open shield. Feed the same reference
            # levels as test_aap012.wire(), leaving the stock map logic intact.
            levels = (1655, 1975, 2319, 2607, 2935, 3183, 3391, 3679, 4095)
            cpu.mem_write(0x20000010, b'\x01')
            def pin(uc, ip, size, user):
                if uc.reg_read(R1) == 0:
                    scene.inputs['adc'] = {4: levels[uc.reg_read(R0)], 5: 3950}
                scene.intercept(uc, ip, size, user)
            hook(0xf460, pin)
            hook(0x79dc, scene.intercept)
            hook(0x10128, scene.intercept)
        if mode == 6:
            cpu.mem_write(0x20000299, b'\x02')
        dispatch(54)
        for event in events:
            dispatch(event)
            while scene.queue:
                dispatch(*scene.queue.popleft())
    return job

def comparison():
    from render010 import load_stock
    factory = load_stock('2.0.9')
    lengths = (1250, 1270, 1240, 1260)
    screens = {
        'menu': factory_screen(2),
        'wire': factory_screen(4, 15, 17, 17),
        'scan': factory_screen(5, 9),
        'flash': factory_screen(6, 30, 31),
        'length': Scene(7, cm=lengths, unit=2),
        'speed': Scene(9, reg11=0xac4c),
        'poe': Scene(10, adc=(1600, 100, 100, 100), gpio=0x40, standard=2, protocol=2),
        'settings': factory_screen(11, 50),
    }
    for name, scene in screens.items():
        im, _ = render(factory, 1, scene, battery=(3950, 0, 0))
        im.save(OUT / ('fnirsi_' + name + '.png'))
    im, _ = render(data, 1, Scene(7, cm=lengths, unit=2), battery=(3950, 0, 0))
    im.save(OUT / 'aap_length.png')
    return ['fnirsi_' + name + '.png' for name in screens] + ['aap_length.png']

native()
new_screens = comparison() + ['repeatA.png', 'tile06.png']

screens_dir = repo/'docs/screens'
for target in sorted(set(screens_dir.glob('*.png')) | {screens_dir / name for name in new_screens}):
 # Keep the existing manual illustration keys stable across the split.
 source=OUT/{'link9_2.png':'quality_phy.png','link9_3.png':'link9_2.png',
             'link9_4.png':'link9_3.png'}.get(target.name,target.name)
 if not source.is_file():raise RuntimeError(target.name)
 if not target.exists() or source.read_bytes()!=target.read_bytes():
  print('updated',target.name)
  shutil.copyfile(source,target)
