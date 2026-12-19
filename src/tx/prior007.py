from test_aap012 import *
from aap004 import MEM
from probe_poe_002 import Sequence
from emulate_measurements_209 import NET,GPIO_A
class Nav:
    def __init__(self,mode,keys=(),tests=(),events=(),wrap=False,**args):
        self.mode,self.keys,self.tests,self.events,self.wrap,self.args=mode,keys,tests,events,wrap,args
        self.results={}
    def __call__(self,cpu,run,dispatch):
        def write(p,fmt,*a):cpu.mem_write(p,struct.pack('<'+fmt,*a))
        def get(p,n=1):return int.from_bytes(cpu.mem_read(p,n),'little')
        def call(a,b=0x1198,args=(),sp=0x20010840):
            cpu.reg_write(SP,sp)
            cpu.reg_write(LR,(BIAS+b)|1)
            for reg,v in zip((R0,R1,R2,R3),args):cpu.reg_write(reg,v)
            run(a,b)
            require(cpu.reg_read(SP)==sp,f'SP return {a:x}')
        def drain():
            cnt=0
            while s.queue:
                m,p=s.queue.popleft()
                dispatch(m,p)
                cnt+=1
                require(cnt<80,'GUI loop')
        def stub(uc,ip,size,user):
            if ip-BIAS==0xa26c:self.results.setdefault('actions',[]).append(uc.reg_read(R0))
            uc.reg_write(R0,0)
            uc.reg_write(PC,uc.reg_read(LR))
        def press(which):
            cpu.mem_write(0x20018500,bytes([which,3]))
            call(0xc890,0xc894,[0x20018500])
            drain()
            return get(MEM)
        def collect(raw):
            sp=0x200107c0
            for i,v in enumerate(raw):
                write(sp+0x1c,'I',i)
                write(sp+0x4c+2*i,'H',v)
                call(0x97e2,0x97ea,sp=sp)
                require(cpu.reg_read(R0)==v,'Raw read altered')
            write(NET,'B',2)
            call(0x9eac,0x9eb6)
            drain()
        require(bytes(cpu.mem_read(MEM,240))==bytes(240),'startup not zeroed')
        cpu.mem_write(MEM-3,b'abc')
        cpu.mem_write(MEM+240,b'guard')
        for p in (0x6bf8,0xa26c,0x8974):
            cpu.hook_add(u.UC_HOOK_CODE,stub,begin=BIAS+p,end=BIAS+p)
        mode=self.mode
        if mode==10 and self.events:
            s=Sequence(self.events)
            if self.wrap:write(0x200000c8,'H',RING-60)
        else:
            s=Scene(mode,**self.args)
        s(cpu,run,dispatch)
        self.results.update(s.results)
        if mode==10 and self.events:
            self.results['steps']=s.rows
            self.results['reads']=s.samples
            self.results['wave']=list(cpu.mem_read(MEM+64,get(MEM+60)))
            self.results['ring_index']=get(0x200000c8,2)
            self.results['state']=list(cpu.mem_read(0x20002c04,29))
        for test in self.tests:collect(test)
        for key in self.keys:
            if key=='refresh':
                dispatch(0x14)
                drain()
            elif key=='reset':
                call(0x69b4,args=[2])
                require(get(MEM)==get(MEM+1)==get(MEM+16)==0,'Exit leak')
            elif key=='retry':
                write(NET+1,'B',1)
                call(0x473e,0x4742)
                drain()
            elif key=='late':
                write(0x20000140,'B',7)
                dispatch(0x49)
                drain()
            else:
                self.results.setdefault('pages',[]).append(press(key))
        require(cpu.mem_read(MEM-3,3)==b'abc' and cpu.mem_read(MEM+240,5)==b'guard','Guard overwritten')
        self.results.update(active=get(MEM),count=get(MEM+16),raw=list(struct.unpack('<20H',cpu.mem_read(MEM+20,40))))
