from pathlib import Path
import os,subprocess,hashlib,zipfile,struct,json
here=Path(__file__).resolve().parent
root=Path(os.environ['AAP_INPUTS'])
def sha(d):return hashlib.sha256(d).hexdigest()
def get(z,n):
 with zipfile.ZipFile(root/z) as f:
  item,=[a for a in f.infolist() if a.filename.endswith(n)]
  if item.file_size>65536:raise ValueError('Unexpected receiver image size')
  return f.read(item)
def inputs():
 stock=get('LPM-10A_Firmware_V2.0.10.zip','LPM-10RX_V3.0.1_260807.bin')
 r3=get('Fnisi+LPM-10RX+by+shtaba09.zip','normal/UPDATE.bin')
 assert sha(stock)=='3a712aaffce97ab33c6b80e68438252ac6def1dbf379d224adb5b79b74ff9a86'
 assert sha(r3)=='e73f895e0261fd0017d0107db2fa2451d9b1dafe41965c848d7807222b2fb089'
 return stock,r3
BASE=0x8005800
def compile_c():
 env=os.environ.copy()
 for k in ['TEMP','TMP','ZIG_GLOBAL_CACHE_DIR','ZIG_LOCAL_CACHE_DIR','XDG_CACHE_HOME','HOME','USERPROFILE','LOCALAPPDATA','APPDATA']:
  p=here/'cache'/k;p.mkdir(exist_ok=True,parents=True);env[k]=str(p)
 def run(*cmd):subprocess.run([os.environ['AAP_ZIG'],*cmd],env=env,cwd=here,check=True)
 (here/'link.ld').write_text('''ENTRY(startup)
SECTIONS {
 . = 0x08009f34;
 .reuse : { *(.reuse*) }
 . = 0x0800d800;
 .app : { *(.text*) *(.rodata*) *(.data.rel.ro*) }
 .unsafe : { *(.bss*) *(.data*) *(COMMON) }
 /DISCARD/ : { *(.ARM.exidx*) *(.ARM.extab*) *(.comment*) }
}''',encoding='ascii')
 run('-cc1','-triple','thumbv7em-none-unknown-eabi','-target-cpu','cortex-m4','-Oz','-ffreestanding','-fno-builtin','-Wall','-Werror','-emit-obj','aap.c','-o','aap.o')
 run('ld.lld','-T','link.ld','aap.o','-o','aap.elf')
 e=(here/'aap.elf').read_bytes()
 u=lambda f,p:struct.unpack_from('<'+f,e,p)
 h=[u('10I',u('I',32)[0]+i*40) for i in range(u('H',48)[0])]
 def sec(i):return e[h[i][4]:h[i][4]+h[i][5]]
 def st(i,x):return sec(i)[x:].split(b'\0')[0].decode()
 s={}
 for i,r in enumerate(h):
  if st(u('H',50)[0],r[0])=='.reuse':
   reuse=sec(i);print('reclaimed',len(reuse));assert len(reuse)<=0x49d0-0x4734;continue
  if r[2]&2 and r[5]:
   assert st(u('H',50)[0],r[0])=='.app' and r[3]==BASE+0x8000
   data=sec(i)
  if r[1]==2:
   for j in range(0,r[5],16):
    x,v,size,t,_,index=u('IIIBBH',r[4]+j)
    if t&15==2:s[st(r[6],x)]=(v&~1)-BASE
 print('extension',len(data),'bytes', {k:hex(v) for k,v in s.items()})
 return data,s,reuse
def branch(at,to,link=True):
 d=to-at-4
 assert d%2==0 and abs(d)<0x100000
 return struct.pack('<HH',0xf000|((d>>12)&2047),(0xf800 if link else 0xb800)|((d>>1)&2047))
def build():
 stock,r3=inputs()
 code,s,reuse=compile_c()
 buf=bytearray(stock)
 # Apply the user's R3 deltas only within verified spans of this specific base.
 for l,h in [(0x1108,0x110c),(0x1a54,0x1a90),(0x1ae8,0x1c4c),(0x1d08,0x1d70),
             (0x2014,0x2072),(0x208c,0x2090),(0x21b2,0x21b6),(0x23c4,0x2464),
             (0x24fc,0x2528),(0x2548,0x25cc),(0x2c5c,0x2d96),(0x2e0e,0x2e12),
             (0x52d8,0x52dc),(0x5492,0x5496),(0x54bc,0x54c0),(0x55be,0x55c8),
             (0x5cb4,0x5ccc),(0x5f80,0x604c),(0x62a2,0x62a6),(0x62d2,0x62d6),(0x77e8,0x7ffc)]:
  buf[l:h]=r3[l:h]
 assert buf[0x1000:0x2f1c]==r3[0x1000:0x2f1c] and buf[0x303c:]==r3[0x303c:]
 assert buf[0x2f1c:0x303c]==stock[0x2f1c:0x303c]
 buf.extend(code)
 buf.extend(bytes(-len(buf)%4))
 entries={}
 def hook(at,dest,link=True):
  addr=s[dest] if isinstance(dest,str) else dest
  buf[at:at+4]=branch(at,addr,link)
  entries[hex(at)]=[hex(addr),link]
 def nop(l,h):
  assert (h-l)%2==0
  buf[l:h]=b'\x00\xbf'*((h-l)//2)
 hook(0x62a2,'startup')
 hook(0x5fe4,'save')
 hook(0x54bc,'tick')
 hook(0x7c50,'buttons')
 hook(0x79ca,'prelock')
 hook(0x7a04,'finelock')
 nop(0x7a08,0x7a0a)
 hook(0x7d3e,'battery')
 buf[0x7d42:0x7d44]=bytes.fromhex('0146') # mov r1,r0
 hook(0x7d44,0x7dc0,False)
 hook(0x62cc,0x7958) # WideScan dispatcher for either ordinary input mode
 hook(0x4730,'analyse',False)
 buf[0x4734:0x4734+len(reuse)]=reuse
 # Both ordinary analysis modes pass through 0x7958. Route its tail branch to 0x4730.
 buf[0x79b8:0x79bc]=bytes.fromhex('49f63170') # movw r0,0x9f31
 hook(0x62ae,'savedMode')
 # Original store + loop branch replaced by call. Main loop starts at 0x62b2.
 hook(0x52ca,'timeout')
 buf[0x52ce:0x52d4]=bytes.fromhex('002800bf00bf')
 buf[0x52d4:0x52d6]=bytes.fromhex('03d0') # beq 0x52de
 # Original 40 kHz IRQ: after incrementing the tick, synthesize independently.
 hook(0x559e,'tone')
 hook(0x55a2,0x55cc,False)
 nop(0x55a6,0x55cc)
 hook(0x787e,'wideTone')
 # WideScan gate uses phase used to generate the locked carrier; override with fresh output.
 buf[0x7882:0x7886]=bytes.fromhex('01460022') # duty -> r1, clear r2
 # 64 MHz / 2667 clocks: 23,997 Hz, matching R3's 512-sample spectral grid
 buf[0x603e:0x6042]=bytes.fromhex('40f66a20') # movw r0, #2666
 # Widen the ADC residual before the bounded soft limiter in direct().
 assert buf[0x78fe:0x7902]==bytes.fromhex('00f30800')
 buf[0x78fe:0x7902]=bytes.fromhex('00f30d00') # ssat r0,#14,r0
 hook(0x5cbc,'direct')
 nop(0x5cc0,0x5cc4)
 # Preserve NCV thresholds and the original full-scale audio warning path.
 hook(0x7f9c,'scaleAux')
 buf[0x2f1c:0x2ffe]=r3[0x2f1c:0x2ffe] # restore R3 NCV profiles

 # No R3 journal erase/write callsites remain reachable. Remove old entry for safety.
 buf[0x23e4:0x23e8]=bytes.fromhex('00207047')
 assert len(buf)<=0x9000
 end=len(buf)
 struct.pack_into('<III',buf,32,4096,end-4096,end-1)
 buf.extend(bytes(-end%4096))
 (here/'test.dat').write_bytes(buf)
 meta=dict(sha256=sha(buf),file_bytes=len(buf),payload=end-4096,symbols=s,branches=entries)
 (here/'layout.json').write_text(json.dumps(meta,indent=2))
 print(sha(buf),len(buf),'payload',end-4096,hex(BASE+end))
if __name__=='__main__':build()
