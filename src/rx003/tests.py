from verify import *
def test_inputs():
 e=Board();e.call('startup')
 assert (e.b(S+8),e.b(0x139),e.h(0x12e),e.b(0x10c))==(2,2,0,42)
 assert set(e.sound(400))=={780,820}
 e.keys(n=55,full=True)
 assert not e.h(S+2) and not e.b(0x10c)
 # Hold the light first, release the other key first, then release the light
 for pc,pd,vol,pitch in [(32768,0,3,2),(8192,0,3,3),(0,32768,2,3)]:
  e.keys(0,16384,35,True);e.keys(pc,pd|16384,65,True)
  e.keys(0,16384,25,True);e.keys(n=22,full=True)
  assert (e.b(0x139),e.b(S+8),e.b(0x130),e.b(0x48),e.h(0x12e))==(vol,pitch,0,0,0)
 for j in range(5):e.press(8192,16384)
 assert e.b(S+8)==3
 for j in range(7):e.press(32768,16384)
 assert e.b(0x139)==5
 for j in range(7):e.press(0,49152)
 assert e.b(0x139)==0 and not e.b(0x130)
 for mode,spec in [(1,0),(1,2),(0,0)]:
  e.press(32768)
  assert (e.b(0x48),e.b(0x174))==(mode,spec)
  if spec==2:
   assert e.r(0x40000c2c,2)==2666
   e.b(0x177,1);e.w(0x40020834,1);e.w(0x40020800,32);e.w(0x4002084c,1999)
   e.call(0x77e8)
   assert e.r(PWM,2)==1333
 for state in [1,2,3,0,1]:
  e.press(0,16384);assert e.b(0x130)==state
 e.w(RAM+0x120,e.r(RAM+0x120)+5001)
 e.press(0,16384);assert not e.b(0x130)
 e.press(0,32768);assert e.b(0x48)==2 and not e.b(0x138)
 for p in (1,2,3,0):
  e.keys(n=960);e.press(0,32768);assert e.b(0x48)==2 and e.b(0x138)==p
 e.press(32768);assert e.b(0x48)==0
 assert not e.writes
 result["keys"]="startup, volume, pitch, releases, clamping, SCAN, direct, NCV, lamp+timeout"
def test_feedback():
 e=Board();e.b(0x10c,200);e.b(8,0)
 e.w(0x40000c0c,1);e.w(0x40000c10,1)
 e.call(0x77e8)
 assert e.r(RAM+0x100)==1 and e.r(PWM,2)==840
 v={}
 for j,f in enumerate((600,1000,1500,2000,2500)):
  e.b(S+8,j);e.b(S+29,j)
  for k,amp in enumerate([10,20,40,60,80,100]):
   e.h(S,0);e.b(0x139,k);a=e.sound(400)
   assert set(a)=={800-amp,800+amp}
   assert sum(a[i-1]<800<=a[i] for i in range(len(a)))==f//100
   assert e.call('direct',100)==1333+amp and e.call('direct',-100)==1333-amp
  v[f]='6 amplitudes'
 e.b(0x48,2);e.b(0x139,0);e.w(RAM+0x100,8)
 assert set(e.sound(10))=={700,900}
 result['audio']=v
 periods=[]
 for mode in [0,1]:
  e=Board();e.b(0x48,mode);e.b(S+10,mode)
  e.b(S+9,10);e.h(S+6,500)
  starts=[];old=0
  for i in range(300):
   e.keys(full=True);x=e.b(0x10c)
   if x>old:starts.append((i,x))
   old=x
  assert starts[0][1]==[26,48][mode] and starts[1][0]==[70,110][mode]
  periods.append(starts)
 result["fastest_ms"]=periods
def test_detect():
 rng=random.Random(301001)
 runs={}
 for mode in [0,1]:
  e=Board()
  data=dig() if not mode else sig(825)
  assert e.signals(mode,data)>0
  e.keys(full=True)
  assert e.b(0x10c)==[26,48][mode]
  e.keys(n=360,full=True)
  assert e.b(S+9)==e.b(0x10c)==0
  data=[dig(90),sig(825,90)][mode]
  e.h(0x6a,35)
  assert not e.signals(mode,data)
  e.h(0x6a,4095)
  assert e.signals(mode,data)
  e.h(0x6a,0);assert not e.signals(mode,data)
  levels=[]
  for a in [9,15,23,36,60,100,170,220,290,480,800,1400,2000]:
   e.b(S+9,0);e.h(S+6,0);e.h(0x6a,4095)
   levels.append(e.signals(mode,[dig(a),sig(825,a)][mode]))
  print("levels",mode,levels)
  assert levels==sorted(levels) and len(set(levels))==10
  runs['levels_'+str(mode)]=levels
  for j in range(80):
   e.b(S+9,0);e.h(S+6,0)
   data=[rng.randrange(1500,2500) for _ in range((48,64)[mode])]
   assert e.signals(mode,data)==0
  for j in range(16):
   e.b(S+9,0);e.h(S+6,0)
   data=dig(300,j) if not mode else sig([817,825][j%2],300,j*0.25)
   data=[x+rng.randint(-25,25) for x in data]
   data[7]=3500
   assert e.signals(mode,data)>0,(mode,j)
  for j in range(16):
   data=[1000]*64;data[j]=4000
   e.b(S+9,0);e.h(S+6,0)
   assert not e.signals(mode,data)
  for f in [440,1200,1000,50,60]:
   if mode:
    e.b(S+9,0);e.h(S+6,0)
    assert not e.signals(mode,sig(f))
 for j in range(8):
  e=Board();assert e.signals(0,dig(400,j,24),True)
  assert e.b(8)==1 and e.signals(0,dig(400,j))
 for mode in [0,1]:
  e=Board(stock);e.b(0x48,mode);e.adc(sig(825) if mode else dig());e.b(8,0);e.call([0x4730,0x4880][mode])
  assert e.b(0x10c)>0
  runs['stock_pulse_ms_'+str(mode)]=e.b(0x10c)
 result['detection']=dict(**runs,noise_rejected=160,isolated_spikes_rejected=32,noisy_frames=32,early_phases=8)
def test_wide():
 locks={}
 for mode in [0,1]:
  e=Board();e.call('startup')
  if mode:e.press(32768)
  e.press(32768,0,650);assert e.b(0x174)==1
  e.keys(n=450)
  assert e.r(0x40000c2c,2)==2666
  for f in (0,100,440,817,825,850,1000,2000,4000,8000,10000):
   for j in range(2):
    block=sig(f,600,2*math.pi*f*512*j/24000,512,24000)
    e.u.mem_write(RAM+0x17c,struct.pack('<512H',*block));e.h(0x160,512)
    e.call(0x7958)
   lock=e.h(0x168);locks[f]=lock
   if f:
    assert lock>0 and abs(lock-f)<=200
    e.call(0x77e8);assert e.r(PWM,2) in (1253,1413)
   else:assert not lock
   e.press(32768);assert e.b(0x174)==1 and not e.h(0x168)
  e.press(32768,0,650)
  assert (e.b(0x174),e.b(0x48))==(0,mode)
 result['wide_lock_hz']=locks
def test_ram():
 e=Board()
 e.u.mem_write(RAM,bytes([0xa5])*0x1618)
 e.u.reg_write(UC_ARM_REG_SP,RAM+0x1618)
 e.u.emu_start(0x8006949,0x800b85c,count=30000)
 assert e.u.reg_read(UC_ARM_REG_PC)==0x800b85c and e.r(RAM+4)==64000000
 assert not any(e.u.mem_read(RAM+24,0x1600))
 e.call('startup');assert e.b(S+8)==2
 result['scatter_to_main']=True
def test_storage():
 def mock_status(u,a,n,d):u.mem_write(0x4002200c,b'\0'*4)
 def fresh():
  e=Board();e.u.hook_add(UC_HOOK_CODE,mock_status,begin=BASE+0x23c4,end=BASE+0x23c4)
  e.call('startup');e.h(0x10a,1200);return e
 e=fresh()
 e.call('save');assert not e.writes
 for i in list(range(1,30))+[0]:
  e.b(0x139,i%6);e.b(S+8,i//6)
  e.call('save')
  assert len(e.writes)==(i or 30) and e.writes[-1][:2]==(log+4*((i or 30)-1),4)
  e.b(0x139,99);e.b(S+8,99)
  e.call('startup');assert e.b(S+8)*6+e.b(0x139)==i
  e.call('save');assert len(e.writes)==(i or 30)
 for bad in ['foreign','low','full','partial','tail','idle']:
  e=fresh();e.b(S+8,4)
  if bad=='foreign':e.w(log,0xcccccccc)
  if bad=='low':e.b(0x56,1)
  if bad=='full':e.u.mem_write(log,struct.pack('<I',0x564f4c0c)*256);e.w(log+1024,24)
  if bad=='partial':e.w(log,0x415000ff)
  if bad=='tail':e.w(log+10000,0x98765432)
  if bad=='idle':e.h(0x10a,0)
  e.call('save');assert not e.writes,bad
 e=fresh();e.b(S+8,4);e.w(RAM+0xfc,501);e.b(9,0);e.h(0x10a,1199);e.keys(8192,0,1,True)
 assert e.b(0x135) and len(e.writes)==1 and e.writes[0][0]==log
 result['flash_model']={'all_combinations':30,'guards':6,'manual_off':True,'erase':False}
def test_battery():
 seen=[]
 for expected,mv in enumerate((3460,3600,3730,3830,3950,4150)):
  e=Board();e.call('startup')
  value=round(mv*4096/6600)
  def adc(u,a,n,d):
   ptr=u.reg_read(UC_ARM_REG_R1)
   u.mem_write(ptr,struct.pack('<5H',0,value,value,value,4095))
   u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
  e.u.hook_add(UC_HOOK_CODE,adc,begin=BASE+0x1b20,end=BASE+0x1b20)
  leds=[]
  def gpio(u,op,a,n,v,d):
   if v==32768:leds.append(a==0x40010818)
  e.u.hook_add(UC_HOOK_MEM_WRITE,gpio,begin=0x40010818,end=0x40010828)
  e.press(8192,0,70)
  assert e.b(S+14)==expected and e.b(0x132)==expected and e.h(S+18)>0
  e.keys(n=e.h(S+18)+2)
  assert not e.h(S+18) and not e.h(0x12e)
  flashes=sum(not x and y for x,y in zip([False]+leds,leds[:-1]))
  assert flashes==expected,(mv,flashes)
  seen.append([mv,flashes])
  assert not e.writes
 result['battery_mv_green_flashes']=seen
def test_ncv():
 for f in [0,50,60]:
  values=sig(f,1100,0,64,40000/62)
  statuses=[]
  for img in [stock,fw]:
   e=Board(img);e.b(0x48,2);e.b(8,0);e.adc(values);e.call(0x2f1c)
   statuses.append((e.b(0x10c),e.h(0x5a),e.b(8)))
  assert statuses[0]==statuses[1] and statuses[1][2]==1
  if f:assert statuses[1][0]>0
  else:assert statuses[1][0]==0
 result['ncv_stock_comparison_Hz']=[0,50,60]
def test_stream():
 # Feed simulated ADC channel 1 while executing the final interrupt vectors.
 times={}
 for f in (0,817,825):
  e=Board();e.call('startup');e.b(0x10c,0);e.h(S+2,0)
  e.b(0x48,int(f!=0));e.b(S+10,int(f!=0))
  e.w(0x40000c0c,1)
  samples=0;first=0
  def adc(u,a,n,d):
   nonlocal samples
   assert u.reg_read(UC_ARM_REG_R1)==1
   t=e.r(RAM+0x100)-1
   v=round(2048+500*math.sin(2*math.pi*f*t/40000)) if f else 300+650*((0xb6b6>>((15-t//200)%16))&1)
   samples+=1
   u.reg_write(UC_ARM_REG_R0,v)
   u.reg_write(UC_ARM_REG_PC,u.reg_read(UC_ARM_REG_LR))
  e.u.hook_add(UC_HOOK_CODE,adc,begin=BASE+0x1aa4,end=BASE+0x1aa4)
  audio=[]
  for j in range(260 if not f else 72):
   for i in range(40):
    e.w(0x40000c10,1)
    e.call((e.r(0x8006800+66*4)&~1)-BASE)
    audio.append(e.r(PWM,2))
   e.call(0x7958)
   e.keys(full=True)
   if e.b(0x10c) and not first:first=j+1
  print(f,first,samples,min(audio),max(audio))
  assert first and first<=(130 if not f else 23)
  assert min(audio)==760 and max(audio)==840 and not e.writes
  times['digital' if f==0 else str(f)]=dict(first_ms=first,samples=samples)
 result['irq_adc_model']=times
def verify_all():
 for fn in (package,test_ram,test_inputs,test_feedback,test_detect,test_wide,test_storage,test_battery,test_ncv,test_stream):
  fn();print(fn.__name__,'ok')
 (here/'results.json').write_text(json.dumps(result,indent=2)+'\n')
 print('Verified',sha(fw))
if __name__=='__main__':verify_all()
