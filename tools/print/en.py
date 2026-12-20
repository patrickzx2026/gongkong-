"""Build the EN print set with ReportLab. Run on Windows with local font files."""
lang='en'
pages=12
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

start(f'01_LPM-10A_AAP_015_003_{lang.upper()}.pdf',210,297,'TX 015 and RX 003   /   '+lang.upper())
def tr(en,ru):return en if lang=='en' else ru
page('',tr('Field guide','Полевое руководство'),'')
b(0,0,210,297,N)
b(16,14,5,5,A,.6);b(17.5,15.5,2,2,N)
t(26,14.4,tr('AAP    /    FIELD GUIDE','AAP    /    ПОЛЕВОЕ РУКОВОДСТВО'),11,'B',W)
t(194,14.4,'TX 015    +    RX 003     /     '+lang.upper(),11,'B',C,a='r')
line(16,27,194,27,'#385768')
t(15,41,'LPM-10A',50,'B',W)
t(16,66,tr('Cable tracing and network diagnostics','Поиск и диагностика кабеля'),20,'S',C)
for j,(im,lab) in enumerate(zip(['tile00','live_scope','quality301'],['01   /   Scan','02   /   PoE Scope','03   /   Link Quality'])):
 x=16+j*62
 b(x,96,54,76,'#396071',2)
 screen(im,x+2,100,50,False)
 t(x+27,178,lab,11,'B',W,54,'c')
line(16,200,194,200,'#385768')
for x,k,v in [(16,'TRANSMITTER   /   TX','2.0.9-aap-015'),(109,'RECEIVER   /   RX','3.0.1-aap-003')]:
 t(x,212,k,10,'B',C)
 t(x,221,v,19,'B',W)
t(16,256,'A.A. Penkovskiy     /     @tlk888',12,'S',W)
line(16,268,194,268,'#385768')
t(16,276,tr('Independent firmware project','Независимый проект прошивки'),10,'S',C)
t(194,276,'FNIRSI LPM-10A',10,'B',W,a='r')
def field(section,name,intro,images,caps,rows,tip,more,warn=False):
 page(section,name,intro)
 trio(images.split(),caps.split('|'),54,46)
 table(133,['Control or field','How to use it'],[45,133],rows,[20]*len(rows),10.65,4.9)
 note(229,tip,more,warn)
page('Overview   /   Contents','What AAP adds','TX 015 builds on the LPM-10A 2.0.9 transmitter. RX 003 uses the 3.0.1 receiver base. Select a row to jump to a task. All displays in this guide are emulator examples.')
items=[
('Find the right jack','Twelve tiles, three pages, a green port marker and a single System menu.'),
('Trace a cable','Smart Scan uses one code. Digital and six Analog frequencies remain available.'),
('Control the probe','Use Direct for live audio, adjust volume and pitch or switch to WideScan.'),
('Set up RX','Count beeps to set sensitivity, automatic search, power and sound.'),
('Check terminations','Read the wire map. Catch intermittent connections with Repeat RX or Wiggle RX.'),
('Measure pair lengths','Choose units, check repeatability, compare pair spread and calibrate NVP.'),
('Find a switch port','Select a Flash pattern or read speed, duplex and link events.'),
('Assess link quality','Choose a 1, 5 or 15 minute chart and inspect IDLE error bursts.'),
('Inspect PoE','Check polarity and class changes, measure the startup interval and inspect dips.'),
('Configure TX','Select the interface language, check firmware and monitor battery voltage.')]
table(55,['Task','What to look for','Page'],[48,111,19],[(k,v,str(i+3)) for i,(k,v) in enumerate(items)],17,10.45)
for i in range(len(items)):link(64+i*17,17,i+3)
note(242,'Before using this guide','This is an independent project. Check your hardware revision and installed versions. USB recovery has not been verified. A software model cannot establish electrical accuracy or compatibility with a specific device.',True)
field('TX   /   Navigation','Find the right jack','Select a tile with the arrow keys. Press [M] to open it and [Power] to return. During Scan, the first press of [Power] stops transmission.',
 'tile00 tile05 tile10','1   /   Trace and test|2   /   Length and PoE|3   /   Link and system',[
 ('Top edge','Use the top end jack for Scan. The green bar at the top points to it before the test starts.'),
 ('Upper side','Cable Test and QC Test use the upper side jack. Look for the upper green marker on the right.'),
 ('Lower side','Use the lower side jack for Flash, Length, Cable Diag, PoE, PoE Scope, Speed, Link Monitor and Link Quality.'),
 ('System','No cable is needed. Open System Info, Settings or AAP Settings. Press [Power] to go up one level.')],
 'Tile labels and status LED','XT marks extended stock tools. AAP marks new tools. The LED below the screen is blue while waiting, green for success and red for faults. It blinks during continuous tests. In Flash it follows the dot on the screen.')
field('TX + RX   /   Scan','Trace a cable in a bundle','Open Scan. Connect the cable to the top end jack. Use ↑ ↓ to select the signal and [M] to start or pause. Check for RUN. Hold [M] to view generator details.',
 'smart_auto generator analogdiag','Smart Scan running|Digital receiver mode|400 Hz for WideScan',[
 ('Digital','Choose Digital on the probe for an initial check on a known cable.'),
 ('Smart Scan','Keep RX in Digital. The transmitter uses one fixed code. Auto on this screen requires no pairing and does not enable automatic search on the probe.'),
 ('Analog','Use ← → to change the modulation frequency. Use Analog on the probe for 817 or 825 Hz. For 400, 1000, 2000 or 3000 Hz use WideScan.'),
 ('Locate → Isolate','Sweep the bundle in Locate. If nearby cables also respond, change RX menu item 1 to Isolate and compare the cables at the same distance.')],
 'How to narrow down the signal','Isolate raises its threshold after a strong signal. The peak is held for up to 0.6 s. Move away for about a second to start again. A low tone indicates lost Smart Scan lock. Nearby TX 015 units share the same code. Run one at a time.')
page('RX   /   Controls','Listen to the line','Press [SCAN] briefly to change mode. In Direct the pitch follows the actual signal. In Digital and Analog you choose the pitch of the alert.')
for j,(name,desc) in enumerate([('Digital','Digital + Smart Scan'),('Analog','817 or 825 Hz'),('Direct','Live line audio')]):
 x=16+j*62;b(x,55,54,24,N,1.8);t(x+27,59,name,13,'B',C,a='c');t(x+27,69,desc,10,'S',W,a='c')
 if j<2:arr(x+55,67,6)
table(91,['Key','Action outside the menu'],[49,129],[
 ('Hold SCAN','Hold for at least 0.6 s to enter or leave WideScan. Tap SCAN in WideScan to clear the lock.'),
 ('Light + SCAN / NCV','Hold Light, then immediately press SCAN for louder or NCV for quieter. Six gain levels are available.'),
 ('Light + Power','Cycle 600, 1000, 1500, 2000 and 2500 Hz. Digital and Analog store separate tones.'),
 ('Light','Cycle bright, economy, flashing and off. After five seconds the next tap turns the light off.'),
 ('Power','Tap to see battery level. One to five green flashes indicate increasing voltage. Red indicates below about 3.55 V. Hold to shut down.'),
 ('NCV','Press to cycle Normal, Sensitive, Stable and Localization, indicated by one to four beeps. Press SCAN to return.')],19)
block(16,220,'Signal feedback','A stronger signal gives faster beeps and longer SCAN flashes. Skipped flashes indicate a less reliable code. Direct applies gradual limiting to strong peaks while retaining weak audio.',178,26)
note(249,'NCV limitation','A silent probe cannot establish that a conductor is free of voltage. Treat NCV as an indication only.',True)
page('RX   /   Settings','Use the eight-item audio menu','In Digital or Analog, hold Light alone for 1.5 s, then release. One beep means item 1. Let each sequence finish before pressing another key.')
for j,(k,v) in enumerate([('SCAN','Next item'),('NCV','Change value'),('Power','Read value'),('Light','Leave menu')]):
 x=16+45*j;b(x,55,43,18,P,1);t(x+21.5,58,k,12,'B',T,a='c');t(x+21.5,65,v,10,'S',N,a='c')
table(81,['Item','Count the beeps after NCV or Power'],[48,130],[
 ('1   Sensitivity','1 Locate for general tracing. 2 Isolate for closer selection in a bundle.'),
 ('2   Auto search','1 off. 2 alternate between Digital and Analog while no signal is detected.'),
 ('3   Auto off','1 to 5 select 5, 10, 15, 30 minutes or disabled. Three beeps give a ten-second warning.'),
 ('4   Startup','1 audible greeting. 2 quiet startup.'),
 ('5   System sound','1 full, 2 half, 3 quarter volume. NCV retains its own alert level.'),
 ('6   Mode beep','1 off. 2 on.'),
 ('7   Build','Tap Power. Three beeps identify RX 003.'),
 ('8   Reset','NCV resets the settings immediately and closes the menu. Use Light to leave without resetting.')],17)
note(234,'Example • switch from Locate to Isolate','Enter the menu at item 1 and tap Power. If you hear one beep, press NCV and wait for two. If you hear two already, keep that selection. Press Light to exit. Hold Power for normal shutdown to save settings when the battery is sufficiently charged.')
field('TX   /   Cable Test','Find intermittent contacts','Disconnect both ends from network equipment. Connect the upper side jack to one end and RX to the far end. Select RX with ← → and press [M].',
 'en_rx wiggle open02','Straight-through wiring|Recovered pin 3|T568B orientation',[
 ('Pin / End / ADC','Pin is the local pin. End is the detected remote contact. Green matches, yellow indicates a different number. ADC is the median of 11 readings.'),
 ('X / S / ? / SC','X means no contact. Missing shield S is normal on unshielded cable. A question mark flags ambiguity. SC suggests a possible short. Recheck with RX.'),
 ('Repeat RX','When stopped use ↑ ↓ to select a loop. [M] starts or pauses it. Repeat checks against straight-through wiring. Hold [M] to clear the counters.'),
 ('Wiggle RX','Gently move one plug at a time. This test also compares against the first map. Here pin 3 recovered, but ERR still records one fault in three cycles.')],
 'Before replacing a plug','Use QC Test to check the wire order against the displayed T568B orientation. A crossover cable will produce consistent differences. Switch mode is affected by the electronics at the far end. Confirm the map with RX.')
field('TX   /   Length and Cable Diag','Measure and compare pairs','Use the lower side jack. Length shows individual tests. Cable Diag collects independent sets of four readings and applies the NVP and ZERO corrections.',
 'unit_CM2 en_diag tdr','Last five tests|Four readings per pair|Pair spread',[
 ('Length','Select M, CM or IN with ← →. Metres are the default. Press [M] to test and ↑ ↓ to see Median and Range. Changing units does not improve accuracy.'),
 ('Cable Diag','Press [M] and wait for 4/4. Use ↑ for looping and [M] to stop after the set. Use ← → for median and span or minimum and maximum.'),
 ('Pair spread','Press ↓. DELTA M compares a pair with the median of usable pairs. A difference greater than both 2 m and 10% is highlighted. It cannot identify a fault type.'),
 ('Calibration','Use a known cable with three or more good readings on at least three pairs. In System → AAP Settings set REF M and adapter offset ZERO M, then select APPLY REF and press [M].')],
 'Read the example','The middle screen flags a 1.20 m spread on pair 1–2 and only two valid readings on pair 4–5. In a separate test on the right, pair 4–5 is 11.50 m below the median. Check both terminations before drawing conclusions.')
field('TX   /   Ethernet','Find a port and check the link','Use the lower side jack. Flash helps identify the switch port. Speed shows a single negotiation. Link Monitor keeps watching while you inspect its pages.',
 'pulse en_stock_speed link9_1','Flash • custom pause|Negotiated link|Most recent events first',[
 ('Flash','Use ← → for Normal, Double, Triple, Slow or Custom. In Custom, ↑ ↓ sets the pause from 1 to 9 s. The dot shows local link state. The switch LED may lag.'),
 ('Speed','Press [M] to measure. Use ↑ ↓ for PHY details. Peer lists advertised modes. The negotiated rate is not a file transfer benchmark.'),
 ('Monitor 1/4 and 2/4','Use ← → for pages. Drops counts outages. Downtime shows total time offline. Use ↑ ↓ on page 2 to scroll through the last 16 events.'),
 ('Monitor 3/4 and 4/4','Compare advertised modes. On 4/4 use ↑ ↓ to set the alert target to Auto, 100 or 1000 Mbps. Press [M] for sound. Hold [M] to reset. The ports negotiate speed.')],
 'Read events from the bottom up','In this example the link went from 1000 to 100 Mbps, then went down. The next UP event shows a 1000 ms wait for the gigabit link to return. Brief outages between polls may go undetected.')
field('TX   /   Link Quality','Read the gigabit error chart','Open Link Quality from its own tile. Use the lower side jack and a gigabit link. Press ← → to change pages, [M] to toggle sound and [Power] to end the session. Hold [M] to reset statistics.',
 'quality_summary quality301 quality_log','1/4   Summary|2/4   Chart|4/4   Burst log',[
 ('1/4   Summary','Clean and Best show the current and longest error-free intervals in seconds. RX ER + is a separate counter. Use ↑ ↓ to set the alert to 1, 5 or 20 IDLE errors per 500 ms poll.'),
 ('2/4   Chart','Use ↑ ↓ for 1, 5 or 15 minutes. Each column spans 1, 5 or 15 seconds. Green means zero errors, yellow shows errors and gaps mark missing data.'),
 ('3/4   PHY','Check speed, duplex, MDI/MDIX, polarity and receiver status at both ends of the line.'),
 ('4/4   Burst log','Read the raw PHY registers and drop count. Scroll with ↑ ↓ to see when each burst started and how many IDLE errors it contained.')],
 'What 13 IDLE errors mean','The example shows 13 errors in 301 seconds, an average of 2.6 per minute. Three occurred in the last minute. The link stayed up. Measure packet loss separately. Compare the same port with another cable for the same duration.')
field('TX   /   PoE and PoE Scope','Read PoE startup and dips','Use the lower side jack. Open PoE to check polarity and class. Hold [M] to open the scope or start directly from PoE Scope. Hold [M] to cycle its three pages.',
 'en_stock_poe live_scope live_dips','First class reading|Voltage over time|Dip history',[
 ('Span / Protocol','A uses pins 1,2 and 3,6. B uses 4,5 and 7,8. In the example A +12 −36 identifies positive pins 1 and 2 and negative pins 3 and 6.'),
 ('Class / Trace / Prev','Class shows initial and latest codes. OK needs eight identical samples. Trace lists up to eight changes with newest on the right. Prev lists earlier connections.'),
 ('Graph 1/3','[M] selects cursor A or B. Move with ← → and zoom with ↑ ↓. DT MS is elapsed time, STEPS is sample distance and DV is voltage B minus A.'),
 ('Summary and dips','Page 2 tracks voltage after the first 40–62 V reading. Page 3 logs six dips of at least 3 V. MS shows recovery time. A dash means recovery is pending.')],
 'Capture before reconnecting','The example falls from 48.34 to 41.89 V and recovers within 15 ms. Unplugging can itself cause a dip. A new power session clears the log. The displayed class does not establish available power under load. This mode does not measure current.',True)
field('TX   /   System','Settings and battery history','Open System on the third page. Select a row with ↑ ↓ and press [M]. Press [Power] once to return to that row, then again for the main menu.',
 'open11 en_settings battery9','System|AAP Settings|Battery history',[
 ('System Info','Press [M] to refresh PHY ID and uptime. If the ID is unavailable, try Speed and check again. Use ← → to view up to 64 battery samples at intervals of at least 5 s.'),
 ('Settings','Select English or Russian in Language. Set brightness, volume and auto off. About shows 2.0.9-aap-015 and a QR code for the GitHub repository.'),
 ('AAP Settings','Set the same system language, T568A/B colours, NVP, ZERO and Analog frequency. These settings, the alert toggle and speed target survive normal shutdown. Logs and Flash pattern are temporary.'),
 ('Battery','Three readings below 3150 mV at least 0.9 s apart start a 30 s shutdown countdown. Charging or recovery to 3250 mV cancels it. One low sample is insufficient.')],
 'Field notes and feedback','For a useful report include the hardware revision, TX and RX versions, exact button sequence, cable and switch model. Mark emulator results separately from device observations. Remove personal data and never attach firmware files. Project contact • A.A. Penkovskiy / @tlk888.')
assert pn==12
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
for path_pdf,(w,h,num) in zip(files,[(210,297,12),(90,160,2),(47,118,1),(120,20,1)]):
 rd=PdfReader(path_pdf)
 assert len(rd.pages)==num
 for i,p in enumerate(rd.pages):
  assert abs(float(p.mediabox.width)/mm-w)<.001 and abs(float(p.mediabox.height)/mm-h)<.001
  assert p.rotation==0 and len(p.extract_text())>80
 audit.append(dict(file=path_pdf.name,mm=[w,h],pages=num,bytes=path_pdf.stat().st_size))
print(audit,len(imgs),len(set(imgs)),issues)
if issues:raise ValueError(issues)
