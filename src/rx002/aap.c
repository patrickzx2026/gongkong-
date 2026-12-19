// LPM-10RX V3.0.1 AAP002. Cortex-M4. File offsets are relative to the update container.
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned u32;
#define REG(t,a) (*(volatile t *)(a))
#define B(i) REG(u8,0x20000000u+(i))
#define H(i) REG(u16,0x20000000u+(i))
#define W(i) REG(u32,0x20000000u+(i))
#define F0(o) ((void(*)(void))(0x08005801u+(o)))
#define F1(o) ((u32(*)(u32))(0x08005801u+(o)))
#define F2(o) ((u32(*)(u32,u32))(0x08005801u+(o)))
#define MODE B(0x48)
#define AUX H(0x12e)
#define SPECIAL B(0x174)
#define VOLUME B(0x139)
#define PWM REG(u16,0x40000c40u)
#define KEY_PORT REG(u32,0x40011410u)
#define ADC_KNOB H(0x6a)
#define KEEP B(0x10c)
#define SAMPLES ((volatile u16*)0x20000070u)
#define COUNT B(0x5d)
// Above R3's 64 x int16 analysis scratch, uses the bottom 26 bytes of the reserved stack area.
typedef struct {
 u16 phase, preview, gap, hold;
 u8 pitch, level, mode, check, press, key, led, strength, widePrev, ready;
 u16 flashTime, silent;
 u8 cfg[10], menu, locked, found, quality, miss, peak, notify, warning;
 u16 lamp, edge, peak_ms, lost, noise, alien;
} State;
_Static_assert(sizeof(State)<=64,"state");
#define S (*(volatile State*)0x200005fcu)
static const u16 freq[]={600,1000,1500,2000,2500};
static const u8 gain[]={10,20,40,60,80,100};
static inline u32 mask(void) {
 u32 v; __asm volatile("mrs %0, primask\n cpsid i":"=r"(v)::"memory"); return v;
}
static inline void restore(u32 v){__asm volatile("msr primask,%0"::"r"(v):"memory");}

// Key menu indexes: id, sensitivity, automatic search, idle, greeting, system gain, mode chirps.
#define TARGET S.cfg[0]
#define ISO S.cfg[1]
#define AUTO S.cfg[2]
#define LIMIT S.cfg[3]
#define QUIET S.cfg[4]
#define SYS S.cfg[5]
#define CHIRP S.cfg[6]
#define ANALOG_PITCH S.cfg[7]
#define LAST S.cfg[8]
#define LAMP S.cfg[9]
#define PITCH (MODE==1 ? ANALOG_PITCH : S.pitch)
#define START 0x0801c000u
#define COLD 14u
static const u8 radix[]={9,2,2,5,2,3,2,5,3,4};
static void decode(u32 n){
 VOLUME=n%6;S.pitch=n/6%5;n/=30;
 for(unsigned i=0;i<10;i++){S.cfg[i]=n%radix[i];n/=radix[i];}
}
static u32 pack(void){
 u32 n=0;
 for(int i=9;i>=0;i--)n=n*radix[i]+S.cfg[i];
 return (n*5+S.pitch)*6+VOLUME;
}
static u32 record(u32 n){
 u32 c=(n^(n>>8)^(n>>16)^0x5b)&127;
 return n|((128|c)<<24);
}
static u32 scanlog(u32 *last){
 *last=0;
 for(u32 p=START;p<START+1024;p+=4){
  u32 v=REG(u32,p);
  if(v==0xffffffffu)return p;
  S.warning=!(v>>31);
  u32 r=v^0x564f4c0cu, n=v&0xffffff;
  if(r<=25 && !(r%5))*last=1+r/5+12;
  else if((v>>16)==0x4150 && ((v^(v>>8))&255)==255 && (v&255)<30)*last=1+(v&255);
  else if(n<3888000 && v==record(n))*last=1+n;
  else return 0;
 }
 return START+1024;
}
void startup(void){
 F0(0x2d58)();
 u32 last;
 scanlog(&last);
 decode(last?last-1:COLD);
 // Older journal records predate the separate analog pitch.
 if(!last || S.warning) ANALOG_PITCH=S.pitch; S.warning=0;
 S.mode=255; S.ready=1;
 AUX=0; B(0x131)=0; B(0x133)=0; B(0x172)=0;
 KEEP=S.preview=QUIET?0:42;
}
void savedMode(void){
 if(LAST==2){MODE=1;F1(0x5ff2)(2);}
 else MODE=LAST;
 B(0x130)=LAMP; F0(0x2014)();
}
void save(void){
 if(B(0x56)||H(0x10a)!=1200 || !S.ready || VOLUME>=6 || S.pitch>=5)return;
 LAMP=B(0x130);
 u32 last, pos=scanlog(&last), n=pack();
 if(!pos || last==n+1 || (!last && n==129614))return;
 if(!F1(0x2510)(pos))return;
 u32 m=mask();
 if(REG(u32,pos)==0xffffffffu && !B(0x56)){
  F0(0x2528)();
  if(pos==START+1024){
   pos=START;
   if(F1(0x2358)(pos)!=6 || !F1(0x2510)(pos))pos=0;
  }
  if(pos)F2(0x2478)(pos,record(n));
  F0(0x2464)();
 }
 restore(m);
}
static void beep(u32 n){
 if(!AUX && MODE!=2)F1(0x1afc)(n);
}
u32 timeout(u32 age){
 const static u8 minutes[]={5,10,15,30,0};
 u32 stop=minutes[LIMIT]*60000u;
 if(!stop)return 0;
 if(age==stop-10000)beep(3);
 return age>=stop;
}
u32 sysgain(u32 x){
 return (MODE==2||!SYS)?x:SYS==1?x/2:x/4;
}
// PWM output ticks independently of the recognition frequency.
void tone(void){
 if(AUX)return;
 if(MODE==2){
  if(!(W(0x100)&7)){
   B(0x55)^=1; PWM=KEEP?(B(0x55)?900:700):800;
  }
  return;
 }
 if(!KEEP && !S.preview && !S.lost){PWM=800;return;}
 u32 f=S.phase+freq[S.lost?0:PITCH];
 if(f>=40000)f-=40000;
 S.phase=f;
 int amp=gain[VOLUME];
 if(!S.ready || (W(0xfc)<43 && S.preview && amp>20))amp=20;
 PWM=f<20000?800+amp:800-amp;
}
// R3 WideScan uses a second timer period. Same pitch selection, different sample rate.
u32 wideTone(void){
 u32 f=S.phase+freq[S.lost?0:PITCH];
 if(f>=24000)f-=24000;
 S.phase=f;
 return f<12000?1333+2*gain[VOLUME]:1333-2*gain[VOLUME];
}
int direct(int sample){return 1333+sample*gain[VOLUME]/100;}
static void reset_feedback(void){
 S.locked=S.peak=S.miss=0;S.noise=S.peak_ms=S.lost=S.alien=0;
 S.level=0; S.gap=0; S.strength=0; S.hold=0; S.check=0; S.phase=0;
 H(0x6e)=0; B(0x5c)=0;
}
// Timer1 dispatch. Command lock also covers the release debounce of the two buttons.
void buttons(u32 pc){
 u32 pd=KEY_PORT;
 u32 light=!(pd&0x4000), up=!(pc&0x8000), down=!(pd&0x8000), power=!(pc&0x2000);
 if(light||up||down||power)W(0x104)=0;
 if(!S.menu && light && !up && !down && !power && !S.silent && MODE<2 && !SPECIAL){
  if(++S.lamp==1500){S.menu=1;S.edge=1000;S.silent=15;beep(1);}
 }else S.lamp=0;
 if(S.menu){
  B(0x13a)=1;B(0x131)=1;H(0x12c)=0;H(0x170)=0;
  if(!(up||down||light||power)){S.edge=0;return;}
  if(++S.edge!=35)return;
  unsigned i=S.menu-1;
  if(light){S.menu=0;S.silent=16;beep(1);return;}
  if(up){S.menu=S.menu%9+1;beep(S.menu);return;}
  if(i==7){beep(2);return;}
  if(i==8){
   if(down){decode(COLD);ANALOG_PITCH=2;B(0x130)=0;S.menu=0;S.silent=16;beep(2);}
   return;
  }
  if(down)S.cfg[i]=(S.cfg[i]+1)%radix[i];
  beep(i?S.cfg[i]+1:(TARGET?TARGET:9));return;
 }
 if(MODE!=2 && light && (up||down||power)){
  u8 key=power?3:up?1:2;
  S.silent=15; B(0x13a)=1; B(0x131)=1; H(0x12c)=0; H(0x170)=0;
  if(key!=S.key){S.key=key; S.press=0;}
  if(S.press<24 && ++S.press==24){
   if(key==3){if(MODE)ANALOG_PITCH=(ANALOG_PITCH+1)%5;else S.pitch=(S.pitch+1)%5;}
   if(key==1 && VOLUME<5) VOLUME++;
   if(key==2 && VOLUME) VOLUME--;
   W(0x104)=0;
   if(!SPECIAL){S.preview=160; S.phase=0;}
   else F1(0x1afc)(1);
  }
 }else{
  if(!up&&!down&&!power){S.key=0;S.press=0;}
  if(!light && !up && !down && !power && S.silent)S.silent--;
  if(S.silent){B(0x13a)=1; B(0x131)=1; H(0x12c)=0; H(0x170)=0;}
  else {B(0x13a)=0;B(0x131)=0;}
 }
}
static void led(u32 port,u32 pin,u32 on){
 REG(u32,port+(on?0x18:0x28))=pin;
}
u32 battery(u32 buf,u32 n){
 u32 mv=F2(0x5f80)(buf,n)*6600u/4096u;
 u32 cnt=mv<3550?0:mv<3690?1:mv<3790?2:mv<3910?3:mv<4050?4:5;
 S.led=cnt; S.flashTime=cnt?cnt*220:650;
 return cnt;
}
void tick(u32 tim){
 u8 prior=MODE, special=SPECIAL;
 F1(0x7c18)(tim);
 if(SPECIAL==1 && !special && prior<2)B(0x172)=prior;
 if(B(0x135))return;
 if(S.mode!=MODE || S.widePrev!=SPECIAL){
  if(S.mode!=255){S.preview=0; if(MODE!=2)KEEP=0;}
  if(S.mode!=255 && !S.notify && CHIRP && SPECIAL!=1)beep(1);
  if(S.mode!=255 && MODE<2 && SPECIAL!=1 && !S.notify)LAST=SPECIAL==2?2:MODE;
  S.notify=0;
  reset_feedback(); S.mode=MODE; S.widePrev=SPECIAL;
 }
 if(S.menu){KEEP=0;S.hold=0;return;}
 if(S.flashTime){
  u32 t=--S.flashTime;
  u32 green=(!B(0x56)),red=!green;
  if(t && MODE!=2){
   green=S.led && (t%220>=120);
   red=!S.led && (t%220>=110);
  }else S.flashTime=0;
  led(0x40010800,0x8000,green);led(0x40010c00,16,red);
 }
 if(S.preview)S.preview--;
 if(MODE>=2||SPECIAL||AUX)return;
 if(S.peak_ms)S.peak_ms--;else S.peak=0;
 if(S.lost)S.lost--;
 if(S.alien)S.alien--;
 if(S.hold || S.alien || S.lost){
  unsigned t=W(0xfc);
  unsigned active=S.alien?((t%400)<60 || ((t%400)>=110 && (t%400)<170)):S.lost?0:
   ((t%200)<(10+S.level*16) && (S.quality>=2 || (t/200)%2));
  led(0x40010800,256,!active);
  if(S.hold==1 || S.alien==1 || S.lost==1)F0(0x2014)();
 }
 if(S.hold==1 && S.locked){S.locked=0;S.lost=145;}
 if(S.hold){
  --S.hold;
  if(!S.gap){
   KEEP=MODE?48:26;
   S.gap=(MODE?340:300)-23*S.level;
  }
  if(S.gap)S.gap--;
 }else{S.level=0; S.strength=0; S.gap=0;}
}
static unsigned median(unsigned a,unsigned b,unsigned c){
 if(a>b){unsigned t=a;a=b;b=t;}
 if(b>c)b=c;
 return a>b?a:b;
}
// Lock to the 8-chip period of 0xb6b6 at any cyclic shift.
// Median of three repetitions discards a single impulse in each column.
static const u16 codes[]={0xb6b6,0x8b74,0x8d33,0x93aa,0x9273,0x8e66,0x94d9,0x8dca,0x92e5};
__attribute__((section(".reuse"),noinline)) static unsigned digital(unsigned stride){
 S.found=0;
 unsigned x[16],lo=4096,hi=0;
 for(unsigned i=0;i<stride;i++){
  unsigned v=median(SAMPLES[i],SAMPLES[i+stride],SAMPLES[i+stride*2]);
  x[i]=v;
  if(v<lo)lo=v;
  if(v>hi)hi=v;
 }
 if(hi-lo<6)return 0;
 unsigned mid=lo+(hi-lo)*3/8, word=0,high=0,low=0,edges=0;
 for(unsigned i=0;i<stride;i++){
  unsigned v=x[i];
  unsigned margin=(hi-lo)/5;
  edges=(edges<<1)|(v>lo+margin && v<hi-margin);
  word=(word<<1)|(v>mid);
  if(v>mid)high+=v;else low+=v;
 }
 const unsigned m=stride==8?255:65535;
 for(unsigned j=0;j<(stride==8?1u:9u);j++){
  unsigned v=codes[j]*65537u;
  for(unsigned r=0;r<16;r++){
   u32 ref=(v>>r)&m;
   int edgeMatch=j && edges && !((word^ref)&~edges) &&
       (((ref^(ref<<1 | ref>>15))&65535)==edges);
   if(ref==word || edgeMatch){
    if(j){
     S.found=j;
     if(edgeMatch && ref!=word){ S.quality=1;return hi-lo; }
     unsigned err=0;
     for(unsigned k=0;k<48;k++)err+=((SAMPLES[k]>mid)!=((word>>(15-(k&15)))&1));
     S.quality=err>4?1:err?2:3;
     if(err>8 && !edgeMatch)return 0;
     return (high-low)/8;
    }
    S.quality=3;
    if(stride==8){
     if(edgeMatch && ref!=word){ S.quality=1;return hi-lo; }
     unsigned err=0;
     for(unsigned k=0;k<24;k++)err+=((SAMPLES[k]>mid)!=((word>>(7-(k&7)))&1));
     if(err>1)return 0;
    }
    unsigned units=stride/8;
    return high/(5*units)-low/(3*units);
   }
  }
 }
 return 0;
}
// RX sampling is 40 kHz / 13. Both 817 and 825 Hz fall near bin 17.
static unsigned analog(void){
 const int *lut=(const int*)0x0800cd54;
 int x=0,y=0;
 unsigned mean=0,energy=0,lo=4095,hi=0;
 for(unsigned i=0;i<64;i++){
  unsigned a=SAMPLES[i]; mean+=a;
  if(a<lo)lo=a;
  if(a>hi)hi=a;
 }
 mean=(mean-lo-hi+31)/62;
 // A single large asymmetric spike must not drown out an otherwise clean tone.
 unsigned lim=2*((hi-mean)<(mean-lo)?(hi-mean):(mean-lo))+2;
 for(unsigned i=0;i<64;i++){
  int v=(int)SAMPLES[i]-(int)mean;
  if((unsigned)(v+lim)>2*lim)v=0;
  unsigned j=((i*17)&63)*2;
  x+=v*lut[j];y+=v*lut[j+1];energy+=v*v;
 }
 x>>=16;y>>=16;
 unsigned p=x*x+y*y;
 if(p<100 || p*16<energy)return 0;
 unsigned root=0;
 for(unsigned bit=4096;bit;bit>>=1){
  unsigned v=root|bit;
  if(v*v<=p)root=v;
 }
 return root/2;
}
void analyse(void){
 unsigned mode=MODE;
 if(mode>=2||SPECIAL||S.menu)return;
 unsigned partial=B(8);
 if(partial){
  if(mode || COUNT<24 || S.check)return;
  S.check=1;
 }else S.check=0;
 S.found=0;if(!partial)S.quality=3;
 unsigned k=ADC_KNOB, score=mode?analog():digital(partial?8:16);
 unsigned m=mask();
 if(MODE==mode && !SPECIAL){
  if(!partial)B(8)=1;
  unsigned floor=6+((4095-(k&4095))>>5);
  if(!score && !partial){
   unsigned q=0;
   for(unsigned i=1;i<32;i++){
    int t=SAMPLES[i]-SAMPLES[i-1];
    q+=t<0?-t:t;
   }
   q>>=5;if(q>180)q=180;S.noise=(S.noise*7+q)/8;
  }
  floor+=S.noise/2;
  if(ISO){floor+=36;if(floor<S.peak*6)floor=S.peak*6;}
  if(!mode && score && ((TARGET && TARGET!=S.found)||(S.locked && S.found!=S.locked))){
   if(!partial && score>=floor)S.alien=420;
   score=0;
  }
  if(!score && !partial && AUTO && !S.hold && !TARGET && ++S.miss>=(mode?8:2)){
    S.notify=1;MODE=mode^1;COUNT=0;B(0x5e)=0;B(0xf0)=0;
    S.miss=0;F0(0x2014)();
  }
  if(!k || k<32){S.locked=0;S.hold=0;S.level=0;KEEP=0;}
  else if(score>=floor-(S.hold?floor/4:0)){
   // Compress to ten steps. Full-scale spike cannot increase an established
   // reading by more than two steps in one frame.
   unsigned l=1;
   while(score>12 && l<10){score=score*3/5;l++;}
   unsigned old=S.level;
   if(old && l>old+2)l=old+2;
   if(old && l+2<old)l=old-2;
   if(old && l!=old)l=(l+old+(l>old))/2;
   if(S.found)S.locked=S.found;
   S.miss=0;S.lost=0;
   if(l>S.peak){S.peak=l;S.peak_ms=600;}
   S.level=ISO&&S.peak>l?S.peak:l;
   S.hold=mode?76:S.locked?530:295;
   H(0x6e)=S.hold;
   W(0x104)=0;
  }
 }
 restore(m);
}
__attribute__((used)) const char build_id[]="RX 3.0.1-aap-002";

__attribute__((naked)) void scaleAux(void){
 __asm volatile("push {r0,r1,r3,lr}\n mov r0,r2\n bl sysgain\n mov r2,r0\n pop {r0,r1,r3,pc}");
}

// Refine a spectral peak with rising edges over the entire 512-point capture.
// Keep the two matching coarse decisions for lock, measure outside the IRQ mask.
#define FINE H(0x630)
void refine(u32 bin){
 FINE=bin;
 if(!bin||H(0x168)||H(0x166)!=bin)return;
 volatile u16 *v=(volatile u16*)0x2000017c;
 u32 lo=4095,hi=0;
 for(unsigned i=0;i<512;i++){unsigned a=v[i];if(a<lo)lo=a;if(a>hi)hi=a;}
 unsigned first=0,last=0,armed=0,n=0;
 for(unsigned i=0;i<512;i++){
  unsigned a=v[i];
  if(a<lo+(hi-lo)*3/8)armed=1;
  if(armed && a>hi-(hi-lo)*3/8){
   if(!n)first=i;
   last=i;n++;armed=0;
  }
 }
 if(n<3||last<=first)return;
 u32 hz=((n-1)*24000+(last-first)/2)/(last-first);
 if(hz>=100 && hz<=10000 && hz+190>=bin && hz<=bin+190)FINE=hz;
}
__attribute__((naked)) void prelock(void){
 __asm volatile("push {r3,lr}\n mov r0,r4\n bl refine\n mrs r0,primask\n pop {r3,pc}");
}
__attribute__((naked)) void finelock(void){
 __asm volatile("ldr r1,=0x20000630\n ldrh r4,[r1]\n lsls r1,r4,#16\n movw r2,#0x19f1\n bx lr\n .ltorg");
}
