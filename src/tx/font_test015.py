"""Exercise native 6x12/8x16 and mixed-language AAP labels through the LCD bus."""
from xt012 import *
from font015 import ROWS, BASE12, tables

def glyphs(a,c,w,g,call,d,p,dr):
 assert data[BASE12:BASE12+len(tables())]==tables()
 rows=[bytes(int(n) for n in values.split(',')) for values in re.findall(r'\{([\d,]+)\}',(HERE/'font010.h').read_text('utf8'))]
 assert len(rows)==66 and all(len(r)==16 and any(r) for r in rows)
 en=''.join(map(chr,range(32,127)))
 ru=''.join(map(chr,range(1040,1104)))+'Ёё'
 def draw(y,text,size,custom=False):
  ptr=0x20018100
  c.mem_write(ptr,text.encode('utf8')+b'\0')
  w(0x20000190,65535,4)
  w(0x20010840,0 if custom else size,4)
  if custom:
   w(MEM+74,1)
   call('txt',4,y,ptr,65535)
  else:
   w(0x20010844,ptr,4)
   call(0xe7a8,4,y,232,size)
  for j,ch in enumerate(text):
   expected=rows[ru.index(ch)] if ch in ru else bytes.fromhex(ROWS[ord(ch)-32][int(size==12)])
   for i,mask in enumerate(expected):
    x=4+j*(size//2)
    raw=a.lcd.pixels[240*(y+i)+x:240*(y+i)+x+size//2]
    assert raw==[65535 if mask & (128>>n) else 0 for n in range(size//2)],(size,x,y,i,ch,raw,mask)
 y=45
 for spec,size,custom in ((en,12,False),(en,16,False),(en,16,True),(ru,16,True),('Штекер [M] 1000 Mbps Ёё',16,True)):
  for k in range(0,len(spec),28):
   draw(y,spec[k:k+28],size,custom)
   y+=size
 print('LCD: 95 compact, 95 native, 95 mixed ASCII, 66 Cyrillic OK')

def russian(i):
 def op(a,c,w,g,call,d,p,dr):
  c.mem_map(0x40010000,4096)
  w(0x20002c48+0xa4,1);w(MEM+74,1)
  home(i)(a,c,w,g,call,d,p,dr)
  d(2)
  snap(a,'ru_tile%02d'%i)
  p(4)
  if i in (9,10):
   call('net_tick')
   for j,r in enumerate([0xbc00,0x6c02,0,0xbc40,0xbc40]):
    a.reg.update({0:0x1000,1:0x24,4:0x1e1,5:0x1e1,9:512,10:0x3801,14:6,17:r,21:0})
    w(NOW,(j+1)*500,4);call('net_tick')
   dr()
   for page in range(4):
    snap(a,f'ru_link{i}_{page}');p(1)
  if i==11:
   snap(a,'ru_system')
   p(4);snap(a,'sys_info_ru');p(1);snap(a,'ru_battery');p(0)
   p(2);p(4);snap(a,'native_settings_ru');p(0)
   p(2);p(4);snap(a,'ru_aap')
  assert g(MEM+74)
 return op
if __name__=='__main__':
 group=int(sys.argv[1])
 if group==0:trial('font_grid',glyphs)
 for i in range(3*group,3*group+3):trial('ru_open%02d'%i,extra,russian(i),end)
 (OUT/f'font{group}.json').write_text(json.dumps(dict(sha256=digest(data),cases=report),indent=2),'utf8')
