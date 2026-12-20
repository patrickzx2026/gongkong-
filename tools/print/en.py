"""Build the EN print set with ReportLab. Run on Windows with local font files."""
lang='en'
pages=20
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
import json
from pypdf import PdfReader
d=Path(__file__).resolve().parent
shots=d.parents[1]/'docs'/'screens'
out=d.parents[1]/'docs'/'pdf'/lang
out.mkdir(parents=True,exist_ok=True)
for f,fn in zip('RBSL',['segoeui','segoeuib','seguisb','segoeuisl']):
 fm.registerFont(TTFont(f,'C:/Windows/Fonts/'+fn+'.ttf'))
N='#102B3C';T='#006F6A';A='#FFAD30';K='#1B3546';G='#455F70';W='#FFFFFF';P='#E4F5F1';D='#C9D9DE';Y='#FFF2D8';O='#913F09';L='#F1F6F8';C='#64E6CD';R='#AF3228'
issues=[]; imgs=[]; files=[]; pn=0
def start(name,w,h,title):
 global c,H,X,file
 X=w;H=h;file=out/name;files.append(file)
 c=canvas.Canvas(str(file),pagesize=(w*mm,h*mm),pageCompression=1,invariant=1)
 c.setTitle(title+'  |  LPM-10A  ·  AAP');c.setAuthor('LPM-10A  /  AAP');c.setCreator('AAP · Field guides')
 c.setSubject('AAP | LPM-10A | TX 015 + RX 003')
 c.setViewerPreference('PrintScaling','None')
def b(x,y,w,h,col=N,r=0):
 c.setFillColor(HexColor(col));c.roundRect(x*mm,(H-y-h)*mm,w*mm,h*mm,r*mm,stroke=0,fill=1)
def dot(x,y,r,col):
 c.setFillColor(HexColor(col));c.circle(x*mm,(H-y)*mm,r*mm,stroke=0,fill=1)
def path(pts,col,width=.4,fill=False):
 p=c.beginPath();p.moveTo(pts[0][0]*mm,(H-pts[0][1])*mm)
 for x,y in pts[1:]:p.lineTo(x*mm,(H-y)*mm)
 c.setLineWidth(width*mm);c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col))
 if fill:p.close()
 c.drawPath(p,stroke=not fill,fill=fill)
def line(x,y,x1,y1,col=D,w=.3):path([(x,y),(x1,y1)],col,w)
def length(s,z,f):return fm.stringWidth(s,f,z)/mm
def t(x,y,s,z=11,f='R',col=K,w=None,a='l'):
 s=str(s)
 for ch in s:
  if ord(ch) not in fm.getFont(f).face.charWidths: issues.append((pn,'glyph',f,ch))
 size=length(s,z,f)
 if w and size>w+.05:issues.append((pn,'width',round(size-w,1),s))
 x-=size*{'c':.5,'r':1,'l':0}[a]
 if x<-.01 or x+size>X+.01 or y<0 or y+z/mm>H+.1:issues.append((pn,'bounds',s))
 c.setFillColor(HexColor(col));c.setFont(f,z)
 c.drawString(x*mm,(H-y)*mm-z*.79,s)
def wrap(s,w,z,f):
 res=[]
 for para in s.split('\n'):
  buf=''
  for word in para.split(' '):
   new=(buf+' '+word).strip()
   if buf and length(new,z,f)>w:res.append(buf);buf=word
   else:buf=new
  res.append(buf)
 return res
def para(x,y,s,w=178,z=11,ld=5.25,col=K,f='R',limit=0):
 lines=wrap(s,w,z,f)
 for n,m in enumerate(lines):t(x,y+ld*n,m,z,f,col,w)
 y+=ld*len(lines)
 if limit and y>limit+.15:issues.append((pn,'height',round(y-limit,2),s[:30]))
 return y
def screen(n,x,y,w,frame=True):
 p=shots/(n+'.png')
 imgs.append(n)
 h=w*4/3
 if frame:b(x-1.6,y-1.6,w+3.2,h+3.2,N,2.4)
 c.drawImage(str(p),x*mm,(H-y-h)*mm,w*mm,h*mm)
def tag(x,y,s,col=T):t(x,y,s,9,'B',col)
def title(y,s):t(16,y,s,16,'B',N,178)
def page(category,name,lead):
 global pn
 if pn:c.showPage()
 pn+=1;code='p%02d'%pn;c.bookmarkPage(code);c.addOutlineEntry('%02d   %s'%(pn,name),code)
 if pn==1:return
 b(16,12,4,4,T,.6);b(17.2,13.2,1.6,1.6,W)
 t(23,12,'LPM-10A     /     AAP',9.4,'B',N)
 t(194,12,category.upper(),9.4,'B',T,a='r')
 line(16,20,194,20)
 t(15.6,25,name,25,'B',N,179)
 para(16,38,lead,178,11.6,5.25,G,limit=49)
 line(16,280,194,280);t(16,284,'TX  2.0.9-aap-015      /      RX  3.0.1-aap-003',9,'S',G)
 t(194,283.2,f'{pn:02d}   /   {pages}',10,'B',T,a='r')
def note(y,head,s,warning=False,end=273):
 bg,fg=(Y,O) if warning else (P,T)
 b(16,y,178,end-y,bg,1.4);b(16,y,1.35,end-y,A if warning else T)
 t(21,y+3.7,head,11,'B',fg,169)
 para(21,y+10.2,s,168,10.6,4.9,N,limit=end-1)
def step(x,y,i,head,s,w=113,h=27):
 dot(x+3.5,y+2.6,3.55,T);t(x+3.5,y+.95,i,9.3,'B',W,a='c')
 t(x+10,y,head,12,'B',N,w-10)
 para(x+10,y+6.6,s,w-10,10.8,4.96,limit=y+h)
def trio(names,caps,y=55,w=47):
 for i,n in enumerate(names):
  mid=44+61*i
  screen(n,mid-w/2,y,w)
  t(mid,y+w*4/3+4.4,caps[i],10,'B',T,59,'c')
def table(y,heads,widths,rows,h=15,z=10.6,ld=4.8):
 assert sum(widths)==178
 b(16,y,178,9,N,1.1);x=16
 for s,w in zip(heads,widths):
  t(x+3,y+2.6,s,9.3,'B',W,w-5);x+=w
 y+=9
 for i,row in enumerate(rows):
  hh=h[i] if isinstance(h,list) else h
  if i%2==0:b(16,y,178,hh,L)
  x=16
  for j,(s,w) in enumerate(zip(row,widths)):
   f='B' if j==0 else 'R'
   dy=(hh-len(wrap(s,w-5,z,f))*ld)/2+.4
   if dy<.45:issues.append((pn,'table',dy,s[:30]))
   para(x+3,y+dy,s,w-5,z,ld,T if j==0 else K,f)
   x+=w
  y+=hh;line(16,y,194,y)
 return y
def block(x,y,head,s,w=85,h=30):
 t(x,y,head,12,'B',T,w)
 para(x,y+6.7,s,w,10.8,5.05,limit=y+h)
def arr(x,y,w,col=T):
 line(x,y,x+w-1,y,col,.65);path([(x+w-3,y-1.8),(x+w,y),(x+w-3,y+1.8)],col,0,True)
def split(y,l,r):
 block(16,y,*l);block(109,y,*r)
# Firmware icons. Clip the original unselected display pixels at print time.
def ico(i,x,y,s):
 if i==15:
  b(x,y,s,s,N,s*.18)
  path([(x+s*dx,y+s*dy) for dx,dy in [(0.23,.31),(.77,.31),(.6,.55),(.6,.82),(.4,.82),(.4,.55)]],C,0,True)
  for ox in [-1,0,1]:line(x+s*(.5+.14*ox),y+s*.24,x+s*(.5+.2*ox),y+s*.12,C,s*.04)
  return
 if i<12:
  name='tile%02d'%(4*(i//4)+(1 if i%4==0 else 0))
  u,v,span=61+(i%2)*118,106+(i%4//2)*137,72
 else:
  name='system_back' if i==12 else 'open11'
  u,v,span=43,89+76*(i-12),54
 c.saveState()
 p=c.beginPath();p.roundRect(x*mm,(H-y-s)*mm,s*mm,s*mm,s*mm*.16);c.clipPath(p,stroke=0,fill=0)
 sc=s/span
 c.drawImage(str(shots/(name+'.png')),(x+s/2-u*sc)*mm,(H-y-s/2-(320-v)*sc)*mm,240*sc*mm,320*sc*mm)
 c.restoreState()
def link(y,h,idx,x=16,w=178):
 c.linkRect('', 'p%02d'%idx,(x*mm,(297-y-h)*mm,(x+w)*mm,(297-y)*mm),relative=0,thickness=0)
def rich(x,y,s,z=6.6,maxw=80,fg=N,key=T,f='R'):
 left=x
 for j,word in enumerate(s.split('|')):
  if not word:continue
  if j%2:
   ww=length(word,z-.35,'B')+1.65
   b(x,y-.35,ww,z*.3528+.5,key,.55)
   t(x+ww/2,y+.04,word,z-.35,'B',W,a='c')
   x+=ww
  else:
   t(x,y,word,z,f,fg);x+=length(word,z,f)
 if x-left>maxw+.02:issues.append((pn,'rich',round(x-left-maxw,1),s))
def head(s,u,n):
 b(3.2,3.2,83.6,9.3,N,1.4)
 b(5.3,5.75,1,4.2,A,.4)
 t(8,5.35,s,8.7,'B',W)
 t(84.5,6.1,'LPM-10A   /   '+u+'     •     '+n+' / 2',6.3,'B',C,a='r')
def strip(y,s,tail='',h=6.2):
 b(3.2,y,83.6,h,P,1)
 t(5,y+1.3,s,7,'B',T)
 if tail:t(85,y+1.52,tail,6.35,'S',N,a='r')
def section(x,y,name):
 t(x,y,name,6.7,'B',T)
def minirow(i,x,y,title,desc,desc2):
 ico(i,x,y+.55,7.2)
 t(x+8.7,y,title,6.85,'B',N,32.2)
 rich(x+8.7,y+3.46,desc,6.3,32.1)
 rich(x+8.7,y+6.6,desc2,6.3,32.1)
def colorrow(i,x,y,ww,hh):
 if i%2==0:b(x,y,ww,hh,L,.5)

start('01_LPM-10A_AAP_015_003_EN.pdf',210,297,'TX 015 and RX 003 field guide')
page('','Field guide','')
b(0,0,210,62,N)
b(16,12,6,6,A,1);b(17.7,13.7,2.6,2.6,N)
t(26,13,'AAP     /     FIELD GUIDE',10.8,'B',W)
t(194,13,'SMART SCAN     /     EN',10.8,'B',C,a='r')
line(16,24,194,24,'#365262')
t(15,29,'LPM-10A',42,'B',W)
t(16,48,'Cable tracing and diagnostics',20,'S',C)
c.drawImage(str(shots.parent/'artwork/LPM-10A-kit.png'),14*mm,53*mm,182*mm,182*mm,mask='auto')
b(54.7,120,33.9,51,N)
screen('tile00',54.77,122.4,33.8,False)
b(0,244,210,53,N)
for mid,u,v in [(79,'TRANSMITTER   /   TX','2.0.9-aap-015'),(144,'RECEIVER   /   RX','3.0.1-aap-003')]:
 b(mid-5,244,10,1.3,A)
 t(mid,251,u,10,'B',C,a='c');t(mid,258,v,18,'B',W,a='c')
line(16,273,194,273,'#365262')
t(16,280,'Firmware by A.A. Penkovskiy     •     @tlk888',9.7,'S',W)
t(194,280,'Custom firmware',9.7,'S',W,a='r')

page('Overview   /   Contents','What AAP adds','AAP builds on stock TX 2.0.9 and RX 3.0.1. Select a row to jump to the corresponding section.')
rows=[
('TX menu','Stock tool tiles','12 tiles across three pages. A green bar identifies the jack before you open a tool.','03'),
('Tracing','Basic tracing','Smart Scan with one code, six Analog frequencies and Isolate for tracing in bundles.','04–05'),
('RX controls','Scan, light and NCV keys','Volume, individual tones, WideScan, live audio in Direct and eight menu items.','06–07'),
('Wire map','Continuity test','T568A/B maps and repeated tests. Wiggle RX records intermittent contacts.','08–09'),
('Length','Metres, yards and inches','M, CM, IN. Five-test history, four readings per run, pair comparison and calibration.','10–11'),
('Ethernet','Link speed and port flashing','Negotiation details, five Flash patterns, outage log and gigabit error chart.','12–15'),
('PoE','Voltage and class','Class history, startup chart with cursors, summary and a log of the last six dips.','16–17'),
('System','Settings and battery','Saved settings, voltage history and filtering of brief voltage dips before shutdown.','18–19'),
('Checks','By symptom','Steps to take when a signal or reading is missing.','20')]
table(55,['Task','Stock firmware','AAP firmware','Page'],[35,40,84,19],rows,[20,20,20,20,20,20,20,20,14],10.1,4.52)
for i,r in enumerate(rows):link(64+i*20,20 if i<8 else 14,int(r[3][:2]))
note(245,'Reading the examples','The screenshots come from the TX 015 emulator. The examples use simulated readings.')
page('TX   /   Navigation','Main menu and jacks','Use the arrows to select a tile. Press [M] to open the tool and [Power] to return to the tile. While Scan is transmitting, the first press of [Power] stops the signal.')
trio(['tile00','tile05','tile10'],['1   /   Trace and test','2   /   Length and power','3   /   Link and system'])
for k,idx in enumerate([4,10,12]):link(54,77,idx,17+61*k,54)
title(137,'Where to connect the cable')
table(150,['Green bar','Transmitter jack','Tools'],[43,53,82],[
('Top','Top edge','Scan in all transmit modes'),
('Upper right','Upper side','Cable Test and QC Test'),
('Lower right','Lower side','Flash, Length, Cable Diag, PoE, PoE Scope, Speed, Link Monitor and Link Quality'),
('No bar','No cable needed','System → System Info, Settings, AAP Settings')],[14,14,19,15],10.3)
split(226,('Tile labels','XT marks stock tools with extra features. AAP marks new tools.'),('LED below the screen','Blue indicates waiting or measuring, green success and red a fault. The LED blinks during continuous tests.'))
t(16,261,'System settings and language',11,'B',T);t(194,261,'Go to page 18  →',11,'B',T,a='r');link(257,13,18)
page('TX + RX   /   Tracing','Scan • choose a signal','Start with a known cable. Check that the probe picks up Digital first. Change one setting at a time to distinguish a weak signal from a setup error.')
screen('scan_a',18,55,53)
step(81,55,1,'Connect the transmitter','Open Scan. Plug the cable into the top jack indicated by the green bar.')
step(81,80,2,'Select a tracing mode','Use ↑ ↓ to select the row. In Analog, use ← → to change frequency. In Digital and Smart Scan, these keys show signal details.')
step(81,107,3,'Start transmitting','Press [M]. The timer at the top shows minutes and seconds of transmission. Press [M] again to pause.')
table(134,['Transmitter','Receiver','When to use it'],[52,38,88],[
('Digital','Digital','Quick check on a familiar cable.'),
('Smart Scan • Auto','Digital','Tracing a cable in a bundle. See page 5 for sensitivity settings.'),
('Analog • 825 or 817 Hz','Analog','Compare two nearby frequencies with the probe dial in the same position.'),
('Analog • 400, 1000, 2000 or 3000 Hz','WideScan','Try additional frequencies. Hold [SCAN] on RX for at least 0.6 s.')],[12,15,15,16],10.4)
screen('analogdiag',18,209,43)
block(70,208,'Hold [M] to view GENERATOR','Hold again to return to Scan. In this example CARRIER is about 454 kHz, MODULATION is 400 Hz and RX MODE recommends WideScan.',124,31)
block(70,242,'Tracing frequency and probe tone','The probe sets the pitch of Digital and Analog alerts. Select a tone on RX. In Direct, the pitch follows the received signal.',124,32)

page('TX + RX   /   Smart Scan','Find a cable in a bundle','Select Smart Scan on TX and Digital on RX. All transmitters in this version use one code. The receiver recognises it automatically.')
screen('smart_auto',18,55,53)
step(81,55,1,'Start the signal','Use the top jack. Press [M] and check for RUN at the bottom of the display.')
step(81,81,2,'Narrow down the group','Start in Locate. Move slowly along the bundle. As the probe approaches the cable, the beeps get faster and the SCAN flashes last longer.')
step(81,109,3,'Isolate the cable','Select Isolate in RX menu item 1. Find the strongest signal, then compare adjacent cables at the same distance.')
title(139,'How Isolate works')
b(16,151,178,42,L,2)
for i,(key,hgt,cap) in enumerate([('1',8,'Weak response'),('2',21,'Strong signal'),('3',6,'Nearby pickup')]):
 x=46+59*i
 for j in range(5):b(x-13+5.4*j,179-hgt*(1-abs(2-j)*.12),4.4,hgt*(1-abs(2-j)*.12),T if i==1 else '#89A4B3',.55)
 t(x,183,cap,10,'B',N,54,'c')
line(76,168.5,190,168.5,O,.45)
t(187,162,'Raised threshold',9.4,'B',O,a='r')
split(200,('Peak hold • 0.6 seconds','A strong signal raises the threshold to half its amplitude if the threshold was lower. Move away for about a second to start a new search.'),('Signal loss','A low tone indicates lost Smart Scan lock. It sounds about 0.53 s after the last frame in Locate and 0.30 s in Isolate.'))
note(239,'What Auto means on TX','Smart Scan uses one code. RX menu item 2 controls a separate search that alternates Digital and Analog when the signal disappears. You can leave it off for Smart Scan. When two kits are in use nearby, run one transmitter at a time.',True)
page('RX   /   Controls','Using the probe','The probe gives feedback through sound and the SCAN LED. The shortcuts below apply outside the audio menu. The next page describes the menu controls.')
title(54,'Tap [SCAN] to change mode')
for i,(s,desc) in enumerate([('Digital','Digital code and Smart Scan'),('Analog','825 or 817 Hz modulation'),('Direct','Hear the signal pitch')]):
 x=16+i*62;b(x,65,54,22,N,2);t(x+27,68,s,13,'B',C,a='c');t(x+27,77,desc,9.7,'S',W,52,'c')
 if i!=2:arr(x+55,76,6)
path([(167,87),(167,92),(43,92),(43,88)],T,.5);path([(41,89),(45,89),(43,86.8)],T,0,True)
para(16,97,'Hold [SCAN] for at least 0.6 s to enter WideScan. Tap [SCAN] to clear the lock or hold it to exit. The probe searches for a frequency without displaying a numeric value.',limit=114)
title(116,'Sound, light and battery check')
table(127,['Buttons','Action'],[57,121],[
('Light + SCAN','Raise volume. Hold the light button and immediately press the second key.'),
('Light + NCV','Lower volume. The six amplitude steps are 10, 20, 40, 60, 80 and 100%.'),
('Light + Power','Cycle through 600, 1000, 1500, 2000 and 2500 Hz. Digital and Analog store separate tones.'),
('Tap Light','Bright → low → pulse → off. After 5 s the next press turns the light off.'),
('Power while tracing','Check charge. One to five green flashes correspond to 3.55 / 3.69 / 3.79 / 3.91 / 4.05 V. Below 3.55 V the LED flashes red.')],[12,12,16,16,18],10.6)
split(215,('Signal strength','Closer to the cable, beeps speed up and SCAN flashes last longer. The probe skips some flashes if the code is hard to read.'),('NCV button','Press repeatedly to select a profile. Count the beeps. 1 Normal, 2 Sensitive, 3 Stable, 4 Localization. Press SCAN to return to tracing.'))
note(250,'NCV limits','All four profiles use experimental thresholds. Silence or an unlit LED cannot confirm that a circuit is safe to touch.',True)
page('RX   /   Settings','Audio menu • 8 items','In Digital or Analog, hold the light button alone for 1.5 s and release. One beep opens item 1. Wait for each series of beeps to finish and release the keys between presses.')
for i,(s,v) in enumerate([('SCAN','Next item'),('NCV','Change value'),('Power','Repeat value'),('Light','Exit menu')]):
 x=16+45*i;b(x,54,43,19,P,1);t(x+21.5,57,s,11.5,'B',T,a='c');t(x+21.5,65,v,9.8,'S',N,42,'c')
table(79,['Item','After NCV or a short press of Power'],[54,124],[
('1    Sensitivity','1 — Locate for tracing. 2 — Isolate with a raised threshold and peak hold for up to 0.6 s.'),
('2    Auto search','1 — off. 2 — alternate Digital and Analog when the signal disappears.'),
('3    Timer','1 / 2 / 3 / 4 / 5 beeps select 5 / 10 / 15 / 30 minutes or no timeout. A warning sounds 10 seconds before shutdown.'),
('4    Startup','1 — short beep. 2 — silent startup.'),
('5    System sound','1 — normal. 2 — half. 3 — quarter. NCV alerts keep their own level.'),
('6    Mode change','1 — silent. 2 — beep.'),
('7    Build number','Press Power. Three short beeps identify RX 003.'),
('8    Reset','NCV resets the settings immediately and closes the menu. Press Light to exit without resetting.')],[17,17,17,14,17,14,14,17],10.6)

block(16,219,'Example • select Isolate','Enter the menu and wait for one beep. At item 1, press Power. If you hear one beep, press NCV and wait for two. If you already hear two, Isolate is active. Press Light to exit.',178,29)
note(249,'Save settings','With sufficient charge, hold Power for a normal shutdown. The receiver retains volume, mode and other settings across updates. It ignores the old probe number.')
page('TX   /   Cable Test','Wire map and pinout','Plug the near end into the upper side jack on TX. Connect the far end to RX to check the wire map. Open Cable Test on the first menu page.')
trio(['en_rx','dup','open'],['Straight through','Ambiguous map','No connection'],54,45)
para(16,132,'Before starting, use ← → to choose RX or Switch. Press [M] to test and again to repeat. With the test stopped, use ↑ ↓ to select the test mode (page 9).',178,11,5.1,limit=150)
table(152,['Field','Reading the display'],[42,136],[
('Pin / End / ADC','Near pin, far-end contact and median of 11 ADC readings. Green indicates matching pin numbers. Yellow indicates a different pin.'),
('X   /   S','X means no contact. On an unshielded cable this is normal for the shield row S.'),
('?   /   SC','A question mark indicates an ambiguous or duplicate pin. SC means a low signal and a possible short. Check again with RX.')],[16,13,15],10.3)
title(211,'Colours by pin number')
colors=['#EC7618','#158349','#1766BB','#815547']
for row,seq in enumerate([[0,0,1,2,2,1,3,3],[1,1,0,2,2,0,3,3]]):
 y=227+row*10;t(16,y+1,'T568B' if not row else 'T568A',11,'B',N)
 for i,j in enumerate(seq):
  x=45+18.7*i;col=colors[j];b(x,y,16,6,col,.7)
  if i%2==0:
   for m in range(3):b(x+2+5*m,y+.4,2,5.2,W)
  if not row:t(x+8,y-5.2,str(i+1),9,'B',G,a='c')
note(249,'Avoid a misleading result','WIRES changes the colour guide. Switch mode displays the path with the lowest reading. Port electronics affect the result. Use RX to verify the pinout.',True)

page('TX   /   Cable Test and QC Test','Catch an intermittent contact','Disconnect both ends from network equipment. Connect one end to the upper side jack on TX and the other to RX. Open Cable Test and use ↑ ↓ while the test is stopped.')
trio(['open01','wiggle','open02'],['Single test','Wiggle RX  •  pin 3','QC Test  •  crimp'])
step(16,136,1,'Repeat RX • look for a recurring fault','Press [M] to start. The tester compares each map with a straight-through pinout. A crossover cable will show consistent differences.',178,24)
step(16,161,2,'Wiggle RX • move the connector','Check one end at a time. Leave RX connected. The tester also compares the map with the first reading, including shield S. Press [M] to pause. Hold [M] to clear results.',178,24)
step(16,186,3,'Read the result','The middle screen shows three cycles (ALL) and one failure (FAIL). Pin 3 recovered. END matches FIRST, while ERR retains one deviation. A brief break between samples may go undetected.',178,26)
block(16,214,'QC Test • check wire order','Compare the wires with T568B, matching the connector orientation in the drawing. After crimping again, repeat the wire map test with RX.',178,27)
note(246,'Audible alerts','In repeat modes, ← → toggle alerts shared by Cable Test and Link Monitor. Key volume in Settings is a separate control.')
page('TX   /   Length','Length of each pair','Open Length for a quick measurement. Plug the cable into the lower side jack. Use the second page to compare repeated tests.')
trio(['unit_M1','unit_CM2','unit_IN1'],['M  •  metres','CM  •  history in cm','IN  •  inches'])
step(16,138,1,'Use ← → to choose the unit','Length opens in metres. In the Unit row M means metres. Press the [M] button below the screen to measure. Switching to CM changes the display unit only.',178,22)
step(16,162,2,'Repeat the measurement','Use ↑ or ↓ to open the second page. Tests shows the number of manual readings in the five-test window. Press [M] for another reading.',178,22)
step(16,186,3,'Compare Median and Range','In the middle example, pair 3–6 has a median of 1280 cm and a range of 20 cm. The length is about 12.8 m, with 0.2 m between the highest and lowest readings. A dash means no valid result.',178,24)
title(212,'One length in three units')
for i,s in enumerate(['12.5 m','1250 cm','≈ 492 inches']):
 x=16+i*62;b(x,224,54,15,P,1.5);t(x+27,228,s,15,'B',T,a='c')
 if i!=2:arr(x+55,231,6)
note(248,'When to use Cable Diag','If readings vary, one pair disappears or you need to allow for a known adapter length, run a series of four measurements. Cable Diag keeps its own statistics.')

page('TX   /   Cable Diag','Repeatability and pair spread','Use the lower side jack. Press [M] and wait for 4/4. Press ↑ for repeat mode and [M] to stop after the series. Use ← → to switch views and ↓ to open Pair spread.')
trio(['en_diag','min_max','tdr'],['Median and range','Minimum and maximum','Pair spread'],54,45)
split(132,('Pair 1–2 • N = 4','Four valid readings. The range is 21.00 − 19.80 = 1.20 m. The tester flags a range above 0.50 m with an exclamation mark.'),('Pair 4–5 • N = 2','Only two of four readings were valid. This also triggers the flag. The tester excludes zero and 65535. Dashes indicate no valid data.'))

title(166,'Reading Pair spread')
para(16,178,'The calculation requires at least three pairs with three valid readings each. DELTA M is the difference from the median of the qualifying pairs. A yellow flag means the difference exceeds both 2 m and 10% of the median.',178,11,5.1,limit=197)
b(16,201,178,32,P,1.3)
t(21,205,'Example  •  pair 4–5',11,'B',T)
para(21,213,'On the right, pair 4–5 measured 8.40 m against a median of 19.90 m. The difference is −11.50 m. Inspect the connectors and repeat the test. MAX–MIN shows the total spread across pairs.',168,10.6,4.9,limit=231)
note(241,'Where to calibrate','Find NVP and ZERO in System → AAP Settings (page 18). EXT 84 RAW shows a PHY register word. Its values for opens and shorts remain unverified. Reflection distance alone cannot identify the type of fault.',True)
page('TX   /   Ethernet','Speed and Link Monitor','Speed shows a single negotiation. If the connection drops intermittently, open Link Monitor and leave it running until the next event.')
for x,img in [(18,'en_stock_speed'),(111,'en_link')]:screen(img,x,55,50)
for x,rows in [(73,[('1000 Mbps','Speed'),('Full duplex','Duplex'),('Peer','Port modes'),('MDIX','Crossover')]),(166,[('DROPS','Drops'),('RECONNECTS','Reconnects'),('DOWN MS','Downtime'),('SESSION S','Session, s')])]:
 for i,(l,v) in enumerate(rows):
  y=57+i*16;t(x,y,l,9.5,'B',T);para(x,y+5,v,34 if x==73 else 28,9.4,4.35,G)
split(131,('Speed • lower jack','Press [M]. The peer advertises 10, 100 and 1000 Mbps. The link negotiated 1000 Mbps full duplex. File transfer speed requires a separate test.'),('Link Monitor • session','The tester polls every 500 ms. This example shows one drop and one recovery. Downtime after the first connection totals 1000 ms.'))
table(166,['Field','Interpretation'],[48,130],[
('Downshift','Indicates a lower speed during negotiation. Check other evidence before attributing it to a cable fault.'),
('Speed • ↑ ↓','Page 2 shows the PHY family, role, receiver status and Pause. Both pages use the same reading. Press [M] to repeat.'),
('Negotiation, ms','Time to establish the link. Speed changes counts changes in the negotiated rate.'),
('Uptime, %','Percentage of time with an active link. Drops and Reconnects count outages and recoveries.')],[16,18,16,19],10.4)
note(249,'Investigate occasional outages','Repeat with another cable on the same port. Compare Drops and Downtime over equal periods. Outages shorter than the polling interval may go undetected.')

page('TX   /   Flash','Find a switch port','Plug the line into the lower side jack on TX. Open Flash and start the cycle. Look for a switch port whose LED repeatedly goes dark and lights up again.')
trio(['flash0','flash2','flash5'],['WAITING  •  waiting','LINK UP  •  connected','LINK OFF  •  pause'],54,46)
title(135,'The Normal cycle')
b(16,147,178,38,L,1.5)
for x,w,bg,s,desc in [(21,68,A,'Wait for link','Up to 4, 8 or 16 s'),(90,51,T,'Link up','About 1.5 s'),(142,47,N,'Pause','About 1 s')]:
 b(x,153,w,10,bg);t(x+w/2,156,s,10,'B',N if bg==A else W,a='c');t(x+w/2,166,desc,10,'S',N,a='c')
path([(165,173),(165,178),(55,178),(55,174)],G,.45);path([(53,175),(57,175),(55,172)],G,0,True)

split(191,('CYCLES and LINK MS','CYCLES increments when the link enters the pause. LINK MS shows the time in milliseconds until the tester detected the link.'),('Choose a pattern • ← →','Normal runs one cycle at a time. Double and Triple group two or three flashes together. Groups are separated by a 4 s pause.'))
para(16,225,'Select Slow for a slower pattern. In Custom, use ↑ ↓ to set a pause from 1 to 9 s in 0.5 s steps. If WAITING persists, check the connection in Speed.',178,11,5.25,limit=245)
note(248,'Why the dot and the switch LED can differ','The dot follows the local link state on TX, sampled every 500 ms. The switch controls its LED independently, so the flashes may differ in timing.',True)

page('TX   /   Link Monitor','Link status and event log','Connect the cable to the lower side jack. Open Link Monitor and use ← → to change pages. The tester polls every 500 ms. Press [Power] to end the session.')
trio(['link9_1','link9_3','link9_4'],['2/4  •  events','3/4  •  port modes','4/4  •  speed target'])
table(135,['Page','What to check'],[48,130],[
('1/4   Summary','Speed, duplex, drop count and downtime. See page 12 for an example.'),
('2/4   Events','Use ↑ ↓ to scroll through the last 16 events. DOWN marks an outage, UP a connection and the diamond a speed change. WAIT MS on a new UP event shows the downtime.'),
('3/4   Modes','Compare speeds and duplex advertised by the tester (LOCAL) and the port (PEER). Check Pause and energy-efficient Ethernet (EEE) below.'),
('4/4   Target','Use ↑ ↓ to select Auto, 100 or 1000 Mbps. This sets the alert threshold. The two ports negotiate the speed.'),
('Alerts','Press [M] to toggle sound. Hold [M] to reset statistics. The LED turns red on a link drop or when speed falls below the target.')],[16,21,17,18,20],10.1,4.65)
note(245,'Example • DOWN and UP in the log','Read from the bottom up. The link started at 1000 Mbps and fell to 100 Mbps. After an outage, it took 1000 ms to recover at 1000 Mbps.')
page('TX   /   Link Quality','Gigabit link errors','Open the separate Link Quality tile. Connect a gigabit line to the lower side jack. Use ← → to change pages. Press [Power] to end the session.')
trio(['quality_summary','quality301','quality_log'],['1/4  •  summary','2/4  •  chart','4/4  •  log'])
table(135,['Page','What to check'],[48,130],[
('1/4   Summary','IDLE counts errors. Clean and Best show the current and longest error-free intervals in seconds. RX ER + is a separate counter. Use ↑ ↓ to set an alert at 1, 5 or 20 errors per poll.'),
('2/4   Chart','Use ↑ ↓ to select 1, 5 or 15 minutes. A column covers 1, 5 or 15 seconds. Green means zero errors, yellow shows errors and a gap indicates missing data.'),
('3/4   PHY','Check speed, MDI/MDIX, polarity and receiver status at both ends.'),
('4/4   Log','The top rows show PHY registers and the drop count. Scroll through recent bursts with ↑ ↓. Each entry gives the start time in seconds and the IDLE count.'),
('Alerts','Press [M] to toggle sound. Hold [M] to reset Link Quality statistics.')],[21,21,15,20,15],10.1,4.65)
note(245,'Example • 13 IDLE errors in 301 seconds','The average was 2.6 errors per minute, with three in the last 60 seconds. The link stayed up. IDLE counts physical layer errors. Measure packet loss separately.')
page('TX   /   PoE','Powered pairs and PoE class','Open PoE and connect the line to the lower jack. Wait for Standard. Read Span and Protocol, then compare them with the history in the centre.')
screen('en_stock_poe',18,55,60)
block(87,54,'Yellow lines • pins','The numbers along the edges identify the conductors. Readings on the right are relative to the common minimum. Check Span for polarity.',107)
block(87,83,'Centre • changes','A and B are absolute voltage differences between pair groups. Min and Max track total voltage since Standard was detected.',107)
block(87,112,'Lower panel • first reading','The example shows A +12 −36, IEEE 802.3AT, class 4. The positive pins are 1 and 2. The negative pins are 3 and 6.',107)
for j,(n,p1,p2,read) in enumerate([('A','1, 2','3, 6','48.3 V'),('B','4, 5','7, 8','0.0 V')]):
 x=16+j*91;b(x,143,87,18,L,1.5);t(x+4,148.8,n,13,'B',T)
 line(x+21,152,x+47,152,G,.6)
 for dx,v in [(13,p1),(39,p2)]:
  b(x+dx,147,17,10,N,1);t(x+dx+8.5,150,v,10,'B',W,a='c')
 t(x+83,149,read,11,'B',T,a='r')
table(167,['Row','Reading the history'],[37,141],[
('Class  3>4','The first reading was 3 and the latest was 4. In the example above both were 4. The lower panel retains the initial classification.'),
('WAIT / OK','OK means eight identical samples in a row. WAIT means the sequence is incomplete. Earlier changes can still appear after OK.'),
('Changes / Trace','Changes counts up to 99 transitions. Trace holds up to eight codes, skipping consecutive duplicates. The newest is on the right. For example, 343 means a return to 3 after 4.'),
('Prev','Up to three completed connections, newest on the left. Each shows the initial and final codes.')],[16,16,17,16],10.4)

note(247,'When one port alternates between Class 3 and Class 4','Compare Trace and Prev after several connections with the same cable. The displayed class alone cannot establish available power under load. This mode does not measure current.',True)
page('TX   /   PoE Scope','Startup and voltage dips','Select PoE Scope on the second menu page or hold [M] inside PoE. Connect the line to the lower side jack. Hold [M] to change pages.')
trio(['live_scope','live_poe','live_dips'],['1/3  •  cursors','2/3  •  summary','3/3  •  log'])
step(16,136,1,'Measure the interval between points','Press [M] to select cursor A or B. Move it with ← → and zoom with ↑ ↓. DT MS gives elapsed time. DV is voltage B minus A. If timing is unavailable, STEPS gives the distance in samples.',178,28)
step(16,165,2,'Check the minimum and dip depth','After the first reading in the 40–62 V range, the tester tracks minimum, maximum and mean voltage. The example drops from 48.34 to 41.89 V. The difference of 6.45 V exceeds the 3 V threshold.',178,27)
step(16,194,3,'Check the duration','Dips lists the last six events. SEC gives the start time in seconds. FROM V and TO V show peak and minimum. MS measures recovery to within 3 V of the peak, here 15 ms. A dash means recovery is still pending.',178,31)
note(233,'Keep a record','Write down readings before reconnecting. Power returning starts a new capture. Unplugging can also register as a dip. [Power] returns to PoE when opened from there, or to the main menu when opened from the tile. Timing comes from software samples.',True)
page('TX   /   System','Language and calibration','Select System on menu page 3. Use ↑ ↓ to select a row and press [M]. Press [Power] to return to the row and again to return to the System tile.')
trio(['open11','en_stock_about','en_settings'],['Three System sections','Settings → About','AAP Settings'])
table(135,['Section','How to use it'],[44,134],[
('System Info','Press [M] to refresh. Use ← → to open the battery chart. See page 19 for details.'),
('Settings','Select English or Russian in Language. In About, check for 2.0.9-aap-015. The QR code opens the project on GitHub.'),
('AAP Settings','LANGUAGE sets the system language. WIRES chooses T568A/B. SCAN ANALOG sets frequency. Use ↑ ↓ to select a row and ← → to change its value.')],[15,16,19],10.3)
block(16,199,'Calibrate Cable Diag with a known length','Complete a 4/4 series. In AAP Settings enter the known length in REF M and the adapter length in ZERO M (0–2 m). Select APPLY REF and press [M]. For a reading of 20 m, a reference of 22 m and ZERO 0, NVP changes from 69 to 76%. Measure again. The calculation requires three valid pairs.',178,35)
note(240,'What survives normal shutdown','TX saves language, wire colour scheme, NVP, ZERO, Analog frequency, audible alerts and speed target. Logs, charts and the Flash pattern last for the current session. See page 7 for RX settings.')
page('TX   /   System Info','TX power and shutdown','Open System → System Info. Press [M] to refresh the readings, including PHY ID. Use ← → to switch between the overview and Battery.')
trio(['phy_retry','battery9','battery007'],['PHY details','Voltage history','Shutdown cancelled'],54,46)
table(133,['Row','Meaning'],[49,129],[
('PHY ID / UPTIME S','Network chip identifier and uptime in seconds. A dash means the value is currently unavailable.'),
('HEAP B','Free memory and the session minimum in bytes.'),
('BATTERY MV / MIN MV','Current and lowest session voltage in mV. In the right example, the minimum was 3000 mV and the voltage recovered to 3820 mV.'),
('OFF CANCELS','Number of times the tester cancelled an active countdown. A single low reading before a countdown does not count.')],[15,11,16,15],10.4)
t(16,202,'Battery gauge',11,'B',N)
para(55,202,'Ten voltage steps. The gauge is red at 20% or less, white above 20% and green while charging.',139,10.45,4.9,limit=214)
for i,(s,v) in enumerate([('3 readings in a row','below 3150 mV'),('30 seconds','until shutdown'),('Cancel','3250 mV or charging')]):
 x=16+i*62;b(x,216,54,21,Y if i==1 else P,1.4);t(x+27,219,s,11.8,'B',O if i==1 else T,a='c');t(x+27,228,v,10,'S',K,a='c')
 if i!=2:arr(x+55,226,6)
note(243,'How TX filters low readings','Of 12 samples, the tester discards the first two, then the highest and lowest. It averages the remaining eight. Confirmations are at least 0.9 s apart. Battery holds 64 points at intervals of at least 5 s.')

page('Reference   /   Checks','Troubleshooting','Check the jack and mode first. Change one condition at a time when repeating a test. Select a row to return to the tool description.')
rows=[
('Smart Scan is silent','Check for RUN on TX and Digital on RX. Choose Locate in RX item 1. Increase sensitivity.','05'),
('Entire bundle responds','Try Isolate. Keep the same distance from each cable. Stop other transmitters nearby.','05'),
('Pitch changes in Direct','Direct plays the live signal. Choose Analog on TX and compare 400 and 1000 Hz. Direct limits strong peaks gradually.','06'),
('RX menu numbers differ','RX 003 has eight items. Item 7 reports the build. Tap Power for three beeps. In item 8, NCV resets the settings.','07'),
('Contact recovered','Open Wiggle RX. Check ERR after several cycles, even if the current map looks correct.','09'),
('Dash instead of length','Repeat the series in Cable Diag. Check the valid reading count N and inspect the adapter.','11'),
('Link Quality chart blank','Check speed on page 3/4. The chart needs samples at 1000 Mbps. Target Mbps in Link Monitor sets an alert threshold.','15'),
('PoE chart blank','Wait for Standard. For a fresh capture, connect the cable after opening PoE Scope.','17'),
('Test the key sounds','Enable Volume in System → Settings. Return to System and tap an arrow. TX 015 also clicks on the main tiles. Press [M] in Link Monitor to toggle alerts.','18'),
('Dash instead of PHY ID','Press [M] in System Info. If the chip is still unavailable, open Speed and try again in System Info.','19')]
hh=[17,17,21,21,17,17,19,16,21,16]
table(54,['Symptom','What to check','Page'],[50,111,17],rows,hh,10.05,4.52)
for i,r in enumerate(rows):link(63+sum(hh[:i]),hh[i],int(r[2]))
note(251,'Limits','Readings depend on the line and hardware revision. Emulation cannot confirm bootloader compatibility. Never use NCV alone to establish that a circuit is safe to touch.',True)
assert pn==20
c.save()
pn='front'
start('02_Case_90x160mm.pdf',90,160,'Pocket card • 90 × 160 mm')
head('Transmitter','TX 015','1')
rich(4,15,'Arrow keys select.   |M| open.   |Power| back.',6.9,82)
t(4,19.3,'The green edge marker points to the jack for the selected tool.',6.55,'S',G,82)
cards=[
('Scan  •  trace','|↑ ↓| mode   |M| run / pause','Smart Scan → RX Digital'),
('Cable Test  •  wire map','|← →| RX / Switch   |M| test','|↑ ↓| Repeat RX / Wiggle RX'),
('QC Test  •  crimp','Check wire order against','the T568B diagram.'),
('Flash  •  identify port','|← →| blink pattern','Custom   |↑ ↓| pause 1–9 s'),
('Length  •  pair length','|← →| M / CM / IN   |M| test','|↑ ↓| last five readings'),
('Cable Diag  •  pairs','|M| run four   |↑| loop','|← →| view   |↓| pair spread'),
('PoE  •  power','Span shows powered pairs','Trace shows class changes'),
('PoE Scope  •  voltage','|M| pick A/B   |← →| move','|↑ ↓| zoom   Hold |M| next'),
('Speed  •  link rate','|M| test   |↑ ↓| PHY data','Peer shows advertised rates'),
('Link Monitor  •  events','|← →| pages    |M| sound','On 4/4   |↑ ↓| alert target'),
('Link Quality  •  IDLE','1 / 5 / 15 min chart','Hold |M| to reset'),
('System  •  settings','|↑ ↓| row   |M| open','See three sections below')]
for j,(name,tail) in enumerate([('1   Trace and test','Scan on top • Cable and QC upper • Flash lower'),('2   Length and PoE','Lower side jack'),('3   Link and system','Lower side jack • System needs no cable')]):
 y=24+32.1*j
 strip(y,name,tail)
 for k in range(4):minirow(j*4+k,3.8+42.55*(k%2),y+7.7+11.7*(k//2),*cards[j*4+k])
 line(4,y+18.1,86,y+18.1,D,.16);line(44.7,y+7.3,44.7,y+29.7,D,.16)
strip(120.5,'Inside System','Power returns to the previous level')
for i,(k,v) in enumerate([('System Info','|M| refresh PHY ID   |← →| battery history'),('Settings','Volume for sound. About for TX version.'),('AAP Settings','Language, T568A/B, NVP, ZERO and Analog Hz.')]):
 y=128.1+i*7.1;ico(12+i,4,y,5.5);t(11,y+1.4,k,6.6,'B',N,18)
 rich(29,y+1.5,v,6.5,57)
t(4,151.6,'Hold Power to shut down normally and save settings.',6.43,'S',T,82)
c.showPage()
pn='back'
head('Probe and Smart Scan','RX 003','2')
ico(0,4,15.2,7)
t(13,15,'Find a cable in a bundle',7.45,'B',N)

t(13,19,'Choose Smart Scan on TX and Digital on RX.',6.6,'S',G,73)
for i,s in enumerate(['On TX open Scan.  |↑ ↓| Smart Scan   |M| start. Check for RUN.',
'Sweep the bundle in Locate. Faster beeps mean a stronger signal.',
'If several cables respond, select Isolate in menu item 1.']):
 y=24.5+4.5*i;dot(5.65,y+1,1.58,T);t(5.65,y+.17,i+1,5.5,'B',W,a='c');rich(9,y,s,6.6,77)
t(4,38.2,'A low tone means Smart Scan lost lock. Direct plays live audio.',6.4,'B',O,82)
strip(43,'Probe controls','Outside the audio menu')
for i,(k,v) in enumerate([
('SCAN','Digital → Analog → Direct → Digital'),
('SCAN 0.6 s','Enter or leave WideScan. Tap to clear the lock.'),
('Power','Battery level from one to five green flashes.'),
('NCV','1 Normal · 2 Sensitive · 3 Stable · 4 Localization. SCAN exits.')]):
 y=51.35+i*4.25
 t(4,y,k,6.4,'B',N,17)
 t(21.3,y,v,6.38,'R',K,65)
b(3.2,68.6,83.6,10.8,L,1)
ico(15,4.4,70,7.5)
t(13.5,69.9,'Hold Light and immediately press the second key',6.55,'B',N,72)
rich(13.5,74.55,'|SCAN| louder     |NCV| quieter     |Power| change pitch',6.55,72)
strip(81,'RX menu','In Digital or Analog hold Light for 1.5 s')
rich(4,89.3,'|SCAN| next item     |NCV| change     |Power| read current value',6.35,82)
t(4,93.65,'Light exits. SCAN beeps the item number. Power beeps its value.',6.4,'S',G,82)

for i,(k,v) in enumerate([
('Sensitivity','1 Locate to search. 2 Isolate to narrow down.'),
('Auto search','1 off. 2 alternate Digital / Analog on loss.'),
('Auto off','1 → 5 min, 2 → 10, 3 → 15, 4 → 30, 5 → off.'),
('Startup','1 beep. 2 quiet.'),
('System sound','1 full. 2 half. 3 quarter.'),
('Mode beep','1 off. 2 on.'),
('Build','Tap Power. Three beeps mean RX 003.'),
('Reset','NCV resets immediately. Light exits safely.')]):
 y=98.3+i*5.88
 if i==7:b(3.2,y,83.6,5.84,Y,.65)
 else:colorrow(i,3.2,y,83.6,5.84)
 t(4.5,y+1.45,i+1,6.45,'B',T if i!=7 else O)
 t(9,y+1.45,k,6.4,'B',N,20)
 t(29.6,y+1.45,v,6.45,'S' if i==7 else 'R',O if i==7 else K,56)
t(4,147.4,'817 or 825 Hz → Analog. 400, 1000, 2000 or 3000 Hz → WideScan.',6.2,'S',T,82)
t(4,152.1,'A silent NCV reading does not rule out live voltage.',6.4,'B',O,82)
c.save()

pn='tx'
start('03_TX_47x118mm.pdf',47,118,'TX 015 transmitter • 12 tiles and System • 47 × 118 mm')
b(1.6,1.55,43.8,5.25,N,.85)
t(2.85,3.04,'TX 015',5.9,'B',C)
t(44.25,3.1,'Arrows select   M open   Power back',4.72,'S',W,34,'r')
def txrow(i,yy,name,subtitle,*rows):
 h=6.44+2.35*(len(rows)-1)
 x=7.82;side=4.75
 ico(i,1.95,yy+(h-side)*.5,side)
 t(x,yy+.7,name,5.22,'B',N,20)
 t(44.9,yy+.82,subtitle,4.76,'B',T,36.8-length(name,5.22,'B'),'r')
 for j,r in enumerate(rows):
  rich(x,yy+3.45+2.35*j,r,4.89,37.3,N,T,'S')
 if i not in (11,14):line(2,yy+h,45,yy+h,D,.13)
 return yy+h

y=7.15
y=txrow(0,y,'Scan','Trace • top','|↑ ↓| mode   |M| run   Hold |M| info','Smart Scan → RX Digital. Analog |← →| Hz')
y=txrow(1,y,'Cable Test','Map • upper','|← →| RX / Switch    |↑ ↓| Repeat / Wiggle RX','|M| run / pause   Hold |M| reset loop')
y=txrow(2,y,'QC Test','Crimp • upper','Check wire order against T568B.')
y=txrow(3,y,'Flash','Port • lower','|← →| pattern   Custom |↑ ↓| pause 1–9 s')
y=txrow(4,y,'Length','Length • lower','|← →| M/CM/IN   |M| test   |↑ ↓| last five')
y=txrow(5,y,'Cable Diag','Pairs • lower','|M| run four   |↑| loop   |↓| pair spread')
y=txrow(6,y,'PoE','Power • lower','Span shows pairs. Trace tracks class.')
y=txrow(7,y,'PoE Scope','Graph • lower','|M| A/B   |← →| move   |↑ ↓| zoom','Hold |M| graph → stats → dips')
y=txrow(8,y,'Speed','Rate • lower','|M| test    |↑ ↓| PHY details')
y=txrow(9,y,'Link Monitor','Events • lower','|← →| pages   4/4 |↑ ↓| target   |M| sound')
y=txrow(10,y,'Link Quality','Errors • lower','1 Gbps IDLE. Hold |M| to reset.')
y=txrow(11,y,'System','Settings','|↑ ↓| select   |M| open   |Power| back')
y+=.45
b(1.6,y,43.8,3.85,T,.6)
t(2.8,y+.95,'Inside System',5.1,'B',W)
t(44.25,y+.95,'No cable',4.85,'S',W,24,'r')
y+=4.2
y=txrow(12,y,'System Info','Battery and PHY','|M| refresh   |← →| battery chart')
y=txrow(13,y,'Settings','Device','Volume for sound. About for TX version.')
y=txrow(14,y,'AAP Settings','Language and NVP','|← →| language, T568A/B, ZERO, Analog')
print('TX end',y);assert y<=117
c.save()
pn='rx'
start('04_RX_120x20mm.pdf',120,20,'RX 003 probe • Search, controls and menu • 120 × 20 mm')
for f,fn in [('Cond','ARIALN'),('CB','ARIALNB')]:
 fm.registerFont(TTFont(f,'C:/Windows/Fonts/'+fn+'.TTF'))
h=1.955
def ry(i):return 1.43+i*h
def rxline(x,i,parts,w=38,z=5.1):
 x0=x
 for j,word in enumerate(parts.split('|')):
  f,cl=('Cond',N) if j%2==0 else ('CB',T)
  t(x,ry(i),word,z,f,cl)
  x+=length(word,z,f)
 if x-x0>w:issues.append(('RX',round(x-x0,2),round(x-x0-w,2),parts))
def rxhead(x,i,icon,headtxt,desc,w):
 ico(icon,x,ry(i)-.12,3.53)
 t(x+4.3,ry(i),headtxt,4.75,'B',N,w-4.3)
 rxline(x+4.3,i+1,desc,w-4.3)
line(40,1.35,40,18.65,D,.2)
line(76,1.35,76,18.65,D,.2)
rxhead(1.5,0,0,'RX 003   •   Smart Scan → Digital','|SCAN | Digital → Analog → Direct → Digital',37.8)
for j,s in enumerate([
'|SCAN 0.6 s | enter / exit WideScan. Tap to reset.',
'|NCV | 1 Normal, 2 Sensitive, 3 Stable, 4 Localization.',
'|SCAN | return. Silent NCV can miss live voltage.',
'|Power | 1–5 green flashes. Red below 3.55 V.',
'|Hold Power | off.   |Skipped flashes | poor code.',
'|Stronger signal | faster beeps, longer flashes.',
'|Low tone | Smart Scan lost. |Direct | live audio.']):
 rxline(1.5,j+2,s,37.8)
rxhead(41,0,15,'Hold Light, then press','|SCAN | louder   |NCV | quieter   |Power | pitch',34.1)
rxline(41,2,'|Light | bright → eco → flash → off.',34.1)
rxline(41,3,'After 5 s, tap to turn the light off.',34.1)
rxhead(41,4,14,'Menu  •  Digital or Analog','|Light 1.5 s | enter at item 1',34.1)
rxline(41,6,'|SCAN | next. Beeps give the item number.',34.1)
rxline(41,7,'|NCV | change    |Power | read current value',34.1)
rxline(41,8,'|Light | exit. Count beeps for values at right.',34.1)
for i,(k,v) in enumerate([
 ('RX MENU','BEEP COUNT'),
 ('Sensitivity','1 Locate, 2 Isolate'),
 ('Auto search','1 off, 2 Digital / Analog'),
 ('Auto off','1–5 → 5 / 10 / 15 / 30 min / off'),
 ('Startup','1 sound, 2 quiet'),
 ('System sound','1 full, 2 half, 3 quarter'),
 ('Mode beep','1 quiet, 2 sound'),
 ('Version','Power • 3 beeps = RX 003'),
 ('Reset','NCV resets all settings now!')]):
 if i%2==0:b(76.75,ry(i)-.21,41.9,h,L if i<8 else Y,.26)
 if not i:
  b(76.75,ry(i)-.25,41.9,h,N,.2);t(77.27,ry(i),k,4.7,'CB',C);t(91.4,ry(i),v,4.7,'CB',W);continue
 t(77.27,ry(i),i,5,'B',T if i<8 else O)
 t(79.4,ry(i),k,5.12,'CB',N,12)
 t(91.4,ry(i),v,5.05,'Cond' if i<8 else 'CB',K if i<8 else O,27)
c.save()

audit=[]
for path_pdf,(w,h,num) in zip(files,[(210,297,20),(90,160,2),(47,118,1),(120,20,1)]):
 rd=PdfReader(path_pdf)
 assert len(rd.pages)==num
 for i,p in enumerate(rd.pages):
  assert abs(float(p.mediabox.width)/mm-w)<.001 and abs(float(p.mediabox.height)/mm-h)<.001
  assert p.rotation==0 and len(p.extract_text())>80
 audit.append(dict(file=path_pdf.name,mm=[w,h],pages=num,bytes=path_pdf.stat().st_size))
print(audit,len(imgs),len(set(imgs)),issues)
if issues:raise ValueError(issues)
