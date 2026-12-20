"""Build 015 from the checked 004 core, verifying the intermediate image hashes."""
from aap004 import build as prior,BASE,NAME,HERE,ROOT,asm,digest,require,CS,version
import struct,os,subprocess,itertools,json,sys
OUT=HERE/version(15)
DEST=HERE.parent/'dist/tx'
OLD=OUT/'baseline'
ICON=0x332ed
CODE=0x33b80
STOP=0x3c355
DATA=0x3cc00
END=0x453bd
MEM=0x20002b34
OUT.mkdir(exist_ok=True)
def compile_c():
    zig=os.environ['AAP_ZIG']
    env=os.environ.copy()
    for k in ['TEMP','TMP','ZIG_GLOBAL_CACHE_DIR','ZIG_LOCAL_CACHE_DIR','XDG_CACHE_HOME','HOME','USERPROFILE','LOCALAPPDATA','APPDATA']:
        p=HERE/'cache012'/k
        p.mkdir(exist_ok=True,parents=True)
        env[k]=str(p)
    def run(*cmd):subprocess.run([zig,*cmd],env=env,cwd=OUT,check=True)
    (OUT/'link.ld').write_text('''ENTRY(keys)
SECTIONS {
 . = %d;
 .app : { *(.text*) }
 . = %d;
 .const : { *(.rodata*) *(.data.rel.ro*) }
 .unsafe : { *(.bss*) *(.data*) *(COMMON) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) }
}'''%(BASE+CODE,BASE+DATA),encoding='ascii')
    run('-cc1','-triple','thumbv7em-none-unknown-eabi','-target-cpu','cortex-m4','-Oz','-ffreestanding','-fno-builtin','-Wall','-Werror','-Wno-deprecated-non-prototype','-emit-obj','../tools012.c','-o','tools.o')
    run('ld.lld','-T','link.ld','tools.o','-o','tools.elf')
    elf=(OUT/'tools.elf').read_bytes()
    require(elf[:6]==b'\x7fELF\x01\x01','ELF')
    u=lambda f,p:struct.unpack_from('<'+f,elf,p)
    a,=u('I',32)
    n,m=u('HH',48)
    h=[u('10I',a+i*40) for i in range(n)]
    def sec(i):return elf[h[i][4]:h[i][4]+h[i][5]]
    def st(i,x):return sec(i)[x:].split(b'\0')[0].decode()
    names=[st(m,l[0]) for l in h]
    require('.unsafe' not in names and h[names.index('.app')][3]==BASE+CODE,names)
    si=names.index('.symtab')
    syms={st(h[si][6],x):(p&~1)-BASE for x,p,z,t,o,ndx in struct.iter_unpack('<IIIBBH',sec(si)) if t&15==2}
    require(h[names.index('.const')][3]==BASE+DATA,'const');return sec(names.index('.app')),syms,sec(names.index('.const'))

def extra_data():
    return {0xa1cc:(b'\x01\x20',b'\x02\x20'),0xa894:(b'Standard Type',b'Standard'+bytes(5)),0xa8a4:(b'Span Type',b'Span'+bytes(5)),
        0x5fe56:(asm('adds r0,r1,#5; movs r2,#10; udiv r0,r0,r2',0x5fe56),asm('mov r0,r1; nop; nop; nop',0x5fe56)),
        0x5fe7c:(asm('adds r0,#5; movs r2,#10; udiv r0,r0,r2',0x5fe7c),asm('nop; nop; nop; nop',0x5fe7c))}
def packed(pixels):
    # Palette of up to 96 RGB565 entries. A high bit introduces a run count.
    colors={}
    runs=bytearray()
    for color,group in itertools.groupby(pixels):
        idx=colors.setdefault(color,len(colors))
        n=sum(1 for _ in group)
        while n:
            count=min(n,255)
            runs.append(idx if count==1 else idx+128)
            if count!=1:runs.append(count)
            n-=count
    require(len(colors)<=96,'palette overflow')
    return struct.pack('<'+'H'*len(colors),*colors).ljust(192,b'\0')+runs

def build():
    orig,f,end,_=prior()
    require(digest(orig)=='1f72798eb6e13460b1a345473130dc967ac277e491e56113c37814fcabf05077','004')
    OLD.mkdir(exist_ok=True)
    (OLD/NAME).write_bytes(orig)
    old=orig
    b=bytearray(orig)
    from font015 import BASE12, tables
    fonts=tables()
    require(digest(orig[BASE12:BASE12+len(fonts)])=='cd1aa04353ddea3dc1f70f05fc6fbef3ade2a6c8f08415cd8e261d31431b5213','stock LCD fonts')
    b[BASE12:BASE12+len(fonts)]=fonts
    code,s,ro=compile_c()
    print('app',len(code),STOP-CODE-len(code),'data',len(ro),END-DATA-len(ro),flush=True)
    rle=packed(struct.unpack_from('<18480H',orig,ICON+8))
    require(ICON+8+len(rle)<=CODE and CODE+len(code)<=STOP,'image budget')
    b[ICON+8:CODE]=rle.ljust(CODE-ICON-8,b'\0')
    b[CODE:STOP]=code.ljust(STOP-CODE,b'\0')
    r2=packed(struct.unpack_from('<18480H',orig,STOP+8))
    require(STOP+8+len(r2)<=DATA and DATA+len(ro)<=END and STOP+8+36960==END,'second image')
    b[STOP+8:DATA]=r2.ljust(DATA-STOP-8,b'\0')
    b[DATA:END]=ro.ljust(END-DATA,b'\0')
    print('const',len(ro),'free',END-DATA-len(ro))
    sites={}
    def hook(p,old,name,op='bl'):
        a=asm(old,p)
        require(len(a)==4 and b[p:p+4]==a,(hex(p),old,b[p:p+4].hex()))
        target=s[name] if isinstance(name,str) else name
        c=asm(f'{op} {target}',p)
        require(next(CS.disasm_lite(c,BASE+p))[2:]==(op,hex(BASE+target).join(['#',''])),name)
        b[p:p+4]=c
        sites[p]=name
    for p in (0x6160,0x6174):hook(p,'bl 0xde4c','image')
    hook(0xc890,'bl '+str(f['key']),'keys')
    hook(0x66c4,'bl '+str(f['gui']),'gui_entry')
    for p,target,k in [(0xbab0,0x145a8,'initial'),(0xbc06,0x699c,'net_tick'),(0x1312c,0x699c,'tick_mode'),
          (0x6b5a,0x6ba0,'idle_task'),(0x45c8,0x4dbc,'endflash'),(0x9eb2,f['commit'],'commit'),
          (0xbbd2,0x8c9c,'measure'),(0xb17c,f['sample'],'sample')]:
        hook(p,'bl '+str(target),k)
    require(b[0x1311c:0x13120]==asm('mov.w r1,#1000',0x1311c),'tick')
    b[0x1311c:0x13120]=asm('mov.w r1,#500',0x1311c)
    sites[0x1311c]='500ms'
    hook(0x7a34,'bl 0xfef8','battery_adc')
    hook(0x3398,'bl 0x69b4','new_cable')
    hook(0x6914,'bl 0x5b80','stock_frame')
    hook(0x6776,'bl 0x58dc',0x58dc) # remove AAP Tools shortcut
    hook(0x6772,'bl 0x633c','home_tiles')
    hook(0x6792,'bl 0x633c','home_tiles')
    hook(0x109be,'bl 0x5104','top_port')
    hook(0x58f0,'bl 0x7a70','gauge')
    for p,target,k in [
        (0x58fc,0x7ba8,'battery_sample'),(0x4f88,0x7bc8,'cancel_battery'),
        (0x466a,0xa144,'unit_change'),(0x4672,0xa144,'unit_change'),
        (0x10e50,0x10b4c,'units'),(0xa238,0x10b4c,'units'),
        (0x10f5c,0x5f0b8,'convert'),(0x1101e,0x5f0d4,'length_format'),
        (0x1109a,0x61a8,'suffix'),(0x110d8,0x61a8,'suffix'),
        (0x5fe64,0x5f9f0,'detail_length'),(0x5fe8a,0x5f9f0,'detail_length'),
        (0xf762,0xb93c,'tone_tick'),(0xb73c,0x139c0,'tone_right'),
        (0xb59e,0xb400,'scan_entry'),(0xb36e,0xb400,'scan_options'),(0xb374,0xb380,'scan_frame'),
        (0xa1fa,0xa26c,'flash_init'),(0xa256,0x4cc8,'flash_ui'),
        (0x4ec0,0x617c,'flash_refresh'),(0x4eea,0x55a8,'flash_refresh')]:
        hook(p,'bl '+str(target),k)
    hook(0xe7a8,'push.w {r3-r10,lr}','localize','b.w')
    hook(0x7254,'bl 0x1698','saved')
    hook(0x692a,'bl 0x8708','about')
    hook(0x467e,'bl 0x8488','option')
    hook(0x468c,'bl 0x810c','language')
    hook(0x4694,'bl 0x810c','language')
    hook(0x74b2,'ldrb.w r0,[r0,#0xa5]','selector')
    hook(0x752c,'bl 0xe96c','language_label')
    hook(0x74d0,'bl 0xe7a8','language_label')
    hook(0x7eea,'bl 0xe7a8','language_label')
    hook(0x7114,'mov r0,r5\npop {r3-r7,pc}','loaded','b.w')
    edits={}
    edits[0x8918]=(b'https://t.me/tlk888\0',b'github.com/tlk888'.ljust(20,b'\0'))
    hook(0x10a86,'strb.w r0,[r1,#0xa5]','factory_language')
    for p in (0x87d8,0x8937):edits[p]=(b'04',b'15')
    for p in (0x59ee,0x59f2,0x59fa,0x59fe,0x5a0a,0x5a10,0x5a1a,0x5a20,0x5a2c,0x5a32):
        assert 176<=orig[p]<=215
        edits[p]=(orig[p:p+1],bytes([orig[p]+20]))
    for p in (0x630e,0x632a,0x6330):edits[p]=(bytes([32]),bytes([4]))
    from aap003 import RANGES
    for p,(op,k) in list(RANGES.items())+[(0x5f736,('addmi.w r2,r2,',0x2800)),(0x5f740,('cmp.w r2,',0x2800))]:
        op=op.replace('addmi.w','add.w')
        require(b[p:p+4]==asm(op+str(k-512),p),hex(p))
        a=asm(op+str(k-2048),p)
        require(len(a)==4,'ring');b[p:p+4]=a;sites[p]='8192 ring'
    hook(0x7a72,'bl 0x7ba8','gauge_mv')
    hook(0x722a,'bl 0x17b8','pack_settings')
    hook(0x707e,'bl 0x17b8','read_settings')
    hook(0x13140,'bl 0x699c','led_tick')
    for p in (0x4ec6,0x4ef0,0x113cc):hook(p,'bl 0x8244','defer_led')
    for p in (0x4c60,0x49fa,0x10ffe,0x11006):
        hook(p,'bl 0x8244','net_result')
    hook(0x92e4,'bl 0xfe40','tdr_status')
    for k in ['key','gui','sample','commit']:
        require(hex(BASE+f[k]+1) in (HERE/'tools012.c').read_text(encoding='utf-8'),k)
    require(b[:0x1400]==orig[:0x1400] and len(b)==len(orig),'container changed')
    allow=set(range(ICON+8,STOP))|set(range(STOP+8,END))|{0x87d9,0x8938}
    allow.update(range(BASE12,BASE12+len(fonts)))
    for p in sites:allow.update(range(p,p+4))
    for p,(before,after) in {**extra_data(),**edits}.items():
        require(len(before)==len(after) and b[p:p+len(before)]==before,p)
        b[p:p+len(after)]=after
        allow.update(range(p,p+len(after)))
    allow.update((0x87d8,0x8937))
    require(all(v==old[i] or i in allow for i,v in enumerate(b)),'Unexpected change outside patch sites')
    print('code',len(code),'free',STOP-CODE-len(code),digest(b),flush=True)
    return bytes(b),s,sites
if __name__=='__main__':build()
