typedef unsigned int U;
typedef unsigned char B;
typedef unsigned short H;
#define F(a) ((U(*)())(0x8009001u+(a)))
#define V(a) (*(volatile B*)(a))
#define W(a) (*(volatile U*)(a))
#define H16(a) (*(volatile H*)(a))
#define mode V(0x20000140)
#define ticks W(0x20000184)
#define page4 V(0x20002a44)
#define net V(0x20000298)
#define count V(0x20002a54)
#define wave ((volatile B*)0x20002a84)
#define samples V(0x20002a80)
#define generation V(0x20002a82)
#define LCD H16(0x60020000)
#define enter() F(0x13ae4)()
#define leave() F(0x13b08)()
#define post(x) F(0x5654)(x,0,0)
#define event(x) F(0xa26c)(x,0,0)
#define mdio(r) ((H)F(0xec58)(r))
#define busy() F(0x5638)()
#define awake() F(0x6bf8)()
#define old_commit 0x80687ad
#define old_sample 0x8068709
typedef struct {
 U id,start,edge,down,nego,rx,idle,drops,ups,change,stamp,flashTime;
 H speed,ref,known,adc[9];
 B screen,choice,ru,t568a,nvp,zero,select,zoom,ca,cb,cursor,off,gen,drop,low,mark;
 B live,linked,first,phase,limit,previous,armed,runs,ready,details,err,lock;
 H series[4][4],peak,point,lastLow,lastHigh,markAt;
 B dipping,gauge,priorPct,gaugeInit,epoch;
 B fromTools;
 U batStamp,scanStart,scanTime,flashStart,flashLink,cycles;
 H minMV,latestMV,cancelled,toneStep;
 B lows,alt,carrier,pattern,runTone,gotLink,batSeen,smart,reserved,scopeTX; U codePhase;
} State;
_Static_assert(sizeof(State)<=204,"RAM");
#define S (*(volatile State*)0x20002b34)
#define L(a,b) (S.ru?(b):(a))
#include "state010.h"
void image(U x,U y,U w,U h,const H *p){
 if((U)p!=0x803c2f5&&(U)p!=0x804535d){ F(0xde4c)(x,y,w,h,p); return; }
 H save=H16(0x20000190);
 U left=0,c=0;
 for(U i=0;i<h;i++)for(U j=0;j<w;j++){
  if(!left){left=*p++; c=*p++;}
  left--;
  if(c!=0x31a7){H16(0x20000190)=c; F(0xdeb0)(x+j,y+i);}
 }
 H16(0x20000190)=save;
}
// The original GUI reads message id at SP+8. Run its dispatcher with an unchanged SP.
__attribute__((naked)) void gui_entry(void){
 __asm volatile("push {r4,lr}\n ldrb r0,[sp,#16]\n ldr r1,[sp,#20]\n bl handle\n strb r0,[sp,#16]\n pop {r4,lr}\n ldr r3,=0x8068ecd\n bx r3\n .ltorg");
}
enum { MENU=1,INFO,LINK,DIAG,SCOPE,SET,WIRES };
void new_cable(U m){
 S.lock=0;S.epoch=(S.epoch+1)&63;X.running=X.kind=X.autoDiag=0;
 F(0x69b4)(m);
}
// Only accepted custom short presses bypass the original 0x44e6 click.
// Timers and repeat events still refresh idle time without making a sound.
static void acknowledge(U ev){
 if(ev==3 && V(0x20002cec)) F(0x8974)(100);
 awake();
}
void keys(B *k){
 U b=k[0],ev=k[1];
 if(b==0 && ev==6)goto stock;
 if(busy())goto stock;
 if(mode==6&&ev==3&&b>=1&&b<=5&&b!=4){post(0xd0+b);acknowledge(ev);return;}
 if(S.screen==SCOPE&&b==4&&ev==6){post(0xd6);acknowledge(ev);return;}
 if(mode==4&&X.kind&&ev==6&&b==4){post(0xd7);acknowledge(ev);return;}
 if(mode==4&&X.kind&&ev==3&&(b==1||b==5)){post(0xdc);acknowledge(ev);return;}
 if(mode==4&&ev==3&&(b==2||b==3)){post(0xd8+b);acknowledge(ev);return;}
 if(mode==4&&ev==3&&b==4&&X.kind){post(0xd9);acknowledge(ev);return;}
 if(mode==5 && (b==1||b==2||b==3||b==5) && ev==3){
  post(0x80+64+b);acknowledge(ev);return;
 }
 if(mode==5 && b==4 && ev==6){post(0xc4);acknowledge(ev);return;}
 if(mode==2&&!S.screen&&b>=1&&b<=5){
  if(ev==3){post(0xe0+b);acknowledge(ev);}
  return;
 }
 if(S.screen==LINK&&X.lp==5&&b==4&&ev==6){post(0xdf);acknowledge(ev);return;}
 if(mode==10&&!S.screen&&ev==6&&b==4){post(0x7a);acknowledge(ev);return;}
 if(mode==4&&ev==3){
  if(!b)X.running=0;
  if(V(0x20000011)&&b!=0)return;
  if(b&&S.lock&&ticks-S.stamp<1800)return;
  S.lock=0;S.stamp=ticks;
  if(b==4){S.lock=1;post(128+S.epoch);acknowledge(ev);return;}
 }
 if(S.screen && (mode==2||mode==7||mode==10)){
  if((ev==3||((ev==6||ev==12)&&(b==1||b==5)&&(S.screen==SET||S.screen==SCOPE))) && b<6){post(0x71+b);acknowledge(ev);}
  return;
 }
stock: ((void(*)(B*))0x80687f1)(k);
}
// 2.0.9 stock palette. Frame and bevels come directly from the factory GUI.
#define BG 0x2105
#define PANEL 0x31a7
#define BORDER 0x4a69
#define GOLD 0x7304
#define FG 0xffff
#define BLUE 0x7fff
#define GRAY 0xbdf7
#define GREEN 0x87f0
#define YEL 0xfe60
#define RED 0xfa49
static void box(int x,int y,int w,int h,U c){
 if(w>0 && h>0 && x>=0 && y>=0 && x+w<=240 && y+h<=320)
  F(0xdfc8)(x,y,x+w-1,y+h-1,c);
}
static void panel(int x,int y,int w,int h,U fill,U edge){
 H b[8]={x,y,w-1,h-1,fill,edge,3,0};
 U old=W(0x20000190);F(0x53e0)(b);W(0x20000190)=old;
}
#include "font010.h"
static void txt(int x,int y,const char *s,U c,U bg){
 if(y<0 || y>304 || x<0 || x>232)return;
 if(!S.ru){
  U old=W(0x20000190);W(0x20000190)=c|(bg<<16);
  F(0xe7a8)(x,y,(240-x)&~7,16,16,s);W(0x20000190)=old;return;
 }
 for(;*s && x<=232;s++,x+=8){
  U k=(B)*s;
  if(k==208||k==209)k=((k&1)*64+((B)*++s&63))-16+128;
  if(k>=97&&k<=122)k-=32;
  if(k>=160||k<32)k='?';
  for(U i=0;i<16;i++){
   F(0xe448)(x,y+i);F(0xea5c)();
   U row=i==0||i==15?0:font[k-32][(i-1)/2];
   row|=((row&32)<<1)|((row&2)>>1);
   for(U j=0;j<8;j++)LCD=(row&(64>>j))?c:bg;
  }
 }
}
#define t(x,y,s,c) txt(x,y,s,c,BG)
static void head(const char *s){
 // Keep the original status cell (battery), erase the menu shortcut and the old body.
 box(0,0,196,21,0);box(0,21,240,299,0);
 U old=W(0x20000190);
 F(0x5b94)();
 W(0x20000190)=old;
 txt(13,21,s,FG,0);
}
static void sheet(const char *s){
 head(s);panel(7,54,220,255,BG,BORDER);
}
static void foot(const char *s){
 box(15,280,204,1,BORDER);txt(16,287,s,BLUE,BG);
}
void stock_frame(void){
 F(0x5b80)();
 if(mode>=4 && mode<=10 && !busy()){
  U saved=W(0x20000190);
  F(0x1098c)();
  W(0x20000190)=saved;
 }
}
// AAP menu pages can run in HOME mode. Select the same pair of factory calls
// as 0x1098c for the equivalent task, without writing the system mode byte.
static void ports(U lower){
 U saved=W(0x20000190);
 F(0x5104)(0,!lower);
 F(0x5104)(1,lower);
 W(0x20000190)=saved;
}
#include "home010.h"
// The display filter is independent of the shutdown guard.
U gauge(void){
 X.fresh=0;U now=F(0x7a70)();
 if(!S.gaugeInit||F(0x7bc8)()||now>=S.gauge){S.gaugeInit=1;S.gauge=now;}
 else if(S.priorPct<S.gauge)S.gauge=now>S.priorPct?now:S.priorPct;
 S.priorPct=now;return S.gauge;
}
static int clamp(int x,int lo,int hi){return x<lo?lo:x>hi?hi:x;}
static void val(int x,int y,U v,U places,U c){
 char str[14]; int n=13;
 str[n]=0;
 for(U i=0;;i++){
  if(i && i==places)str[--n]='.';
  str[--n]='0'+v%10; v/=10;
  if(!v&&i>=places)break;
 }
 t(x,y,str+n,c);
}
#define num(x,y,v,c) val(x,y,v,0,c)
static void row(int i,const char *s,U v){
 int y=61+24*i;
 t(14,y,s,GRAY);num(139,y,v,FG);
}
static U phyid(void){
 U a=mdio(2);
 return (a<<16)|mdio(3);
}
static int read_id(void){
 U id=phyid();
 if(!id||id>>16==65535||(id&65535)==65535)return 0;
 S.id=id;return 1;
}
void initial(U state){for(int i=0;i<3&&!read_id();i++){} F(0x145a8)(state);}

#include "ui010.h"
static void info(void){
 if(X.infoPage){battery_graph();return;}
 sheet(L("System","СИСТЕМА"));
 t(14,61,"LPM-10A TX / 2.0.9-AAP-012",BLUE);
 t(14,85,"V2.1.0 / N32G45X / M4",FG);
 t(14,109,"PHY ID",GRAY);
 char hex[9];hex[8]=0;
 U id=S.id;
 for(int i=7;i>=0;i--){hex[i]="0123456789ABCDEF"[id&15];id>>=4;}
 t(139,109,S.id && S.id!=~0u?hex:"--------",FG);
 row(3,L("UPTIME S","РАБОТА С"),ticks/1000);
 t(14,157,L("HEAP B","КУЧА Б"),GRAY);num(91,157,W(0x200001e4),FG);
 t(139,157,"/",GRAY);num(155,157,W(0x200001e8),FG);
 U pct=F(0x7a70)(),mv=X.cached,ch=F(0x7bc8)();X.fresh=0;
 row(5,L("BATTERY MV","АККУМУЛЯТОР МВ"),mv);
 row(6,L("MIN MV","МИН МВ"),S.batSeen?S.minMV:mv);
 row(7,L("OFF CANCELS","ОТМЕН ВЫКЛ"),S.cancelled);
 t(14,253,ch&1?L("CHARGING","ИДЕТ ЗАРЯДКА"):ch&16?L("CHARGE FLAG 10","СИГНАЛ ЗАРЯДА 10"):L("ON BATTERY","ОТ БАТАРЕИ"),GREEN);
 num(161,253,pct,FG);t(191,253,"%",GRAY);
 foot(L("[<>] Battery  [M] Update","[<>] АКБ  [M] ОБНОВИТЬ"));
}
static void defaults(void){
 if(!S.nvp){S.nvp=69;S.known=100;}
}
static const char *const analogNames[]={"825 Hz","817 Hz","400 Hz","1 kHz","2 kHz","3 kHz"};
enum { SMART_WORD=0x8b74 };
static const H rates[]={825,817,400,1000,2000,3000};
// Same acquisition sequence as TX 2.0.10. Only selector 5 uses this hook.
U battery_adc(U ch,U ignored){
 U dev=0x40020c00,sum=0,lo=65535,hi=0;
 enter(); F(0x28f0)(dev,ch,1,7);
 for(int j=0;j<2;j++){
  F(0x287c)(dev,2);F(0x29dc)(dev,1);
  while(!F(0x2a14)(dev,2)){}
  F(0x2a0c)(dev);
 }
 leave();
 for(int j=0;j<10;j++){
  U v=F(0xfef8)(ch,7);sum+=v;
  if(v<lo)lo=v;
  if(v>hi)hi=v;
 }
 return (sum-lo-hi)>>3;
}
static void settings(int key){
 int i=S.select,d=(key==1)-(key==5);
 if(key==2||key==3)i=S.select=(i+(key==3?6:1))%7;
 if(key==4 && (i<2||i==6))d=1;
 if(d){
  if(i==0)S.ru^=1;
  if(i==1)S.t568a^=1;
  if(i==6)S.alt=(S.alt+(d>0?1:5))%6;
  if(i==2)S.nvp=clamp(S.nvp+d,50,99);
  if(i==3)S.zero=clamp(S.zero+d,0,20);
  if(i==4)S.known=clamp(S.known+d*(S.known>=100&&d>0?10:S.known>100&&d<0?10:1),1,1500);
  S.err=0;
 }
 if(i==5&&key==4){
  U n=(S.ref>S.zero*10)?(690*S.known+(S.ref-S.zero*10)/2)/(S.ref-S.zero*10):0;
  S.err=2;
  if(n>=50&&n<=99){S.nvp=n;S.err=1;}
 }
 sheet(L("Settings","НАСТРОЙКИ"));txt(140,20,L("SAVE","ЗАП."),GRAY,0);
 static const char *const labels[][2]={{"LANGUAGE","ЯЗЫК"},{"WIRES","ЖИЛЫ"},{"NVP %","NVP %"},{"ZERO M","НОЛЬ М"},{"REF M","ЭТАЛОН М"},{"[M] APPLY REF","[M] ПО ЭТАЛОНУ"},{"SCAN ANALOG","ПОИСК АНАЛОГ"}};
 for(int j=0;j<7;j++){
  int y=61+j*27;U c=j==i?YEL:FG;
  if(j==i)t(13,y,">",YEL);
  t(24,y,labels[j][S.ru],c);
  if(j==0)t(160,y,L("ENGLISH","РУССКИЙ"),c);
  if(j==1)t(160,y,S.t568a?"T568A":"T568B",c);
  if(j==2)num(160,y,S.nvp,c);
  if(j==3)val(160,y,S.zero,1,c);
  if(j==4)val(160,y,S.known,1,c);
  if(j==5){if(S.ref)val(160,y,S.ref,2,c);else t(160,y,"--",GRAY);}
  if(j==6)t(160,y,analogNames[S.alt%6],c);
 }
 t(15,253,S.err==2?L("CHECK REF OR RUN DIAG","ПРОВЕРЬ ЭТАЛОН И ТЕСТ"):S.err?L("NVP UPDATED","NVP ОБНОВЛЕН"):L("SAVE ON POWER OFF","ЗАПИСЬ ПРИ ВЫКЛ."),S.err==2?RED:GREEN);
 foot(L("[<>] Edit   [Power] Back","[<>] ВЫБОР [Power] НАЗАД"));
}
// Called by the original 1 ms task only at the net scheduler interval.
U tick_mode(void){return S.live||S.screen==LINK||(S.screen==INFO&&X.retry)?6:mode;}
void idle_task(void){
 if(mode==5||mode==6||S.screen==LINK||(mode==4&&X.running)||(mode==7&&X.autoDiag))awake();
 else F(0x6ba0)();
}
// GUI samples ADC. The 1 Hz interrupt only consumes the most recent reading.
// Never access the shared ADC or draw from the tick interrupt.
U battery_sample(void){
 U v=X.fresh?X.cached:F(0x7ba8)(),now=ticks;X.fresh=0;
 if(v>X.bmax)X.bmax=v;
 if(v<3150&&!X.wasLow&&X.bevents<65535)X.bevents++;
 X.wasLow=v<3150;
 if(!X.bn||now-X.bt>=5000){
  X.bt=now;X.bat[X.bi]=v;X.bi=(X.bi+1)%64;if(X.bn<64)X.bn++;
 }
 if(!S.batSeen||v<S.minMV)S.minMV=v;
 S.batSeen=1;S.latestMV=v;
 if(v>=3150||F(0x7bc8)()||busy()){S.lows=0;return v;}
 if(!S.lows||now-S.batStamp>=900){
  S.batStamp=now;
  if(S.lows<3)S.lows++;
 }
 return S.lows>=3?v:3150;
}
U cancel_battery(void){
 if(!F(0x7bc8)()&&(!S.batSeen||S.latestMV<3250))return 0;
 S.lows=0;
 if(S.cancelled<65535)S.cancelled++;
 return 1;
}
#define unit V(0x200002a4)
static const char *unit_name(U i){return i==0?"IN":i==1?"CM":"M";}
void units(void){
 if(mode!=7||busy())return;
 for(int j=0;j<3;j++){
  int x=11+j*75;U k=2-j,sel=unit==k,b=sel?GOLD:BG;
  panel(x,130,69,29,b,sel?YEL:BORDER);
  txt(x+(k==2?31:27),137,unit_name(k),FG,b);
 }
}
void unit_change(U dir){F(0xa144)(!dir);}
U convert(U cm){
 if(!cm||cm>=65535)return 0;
 return unit==2?(cm+5)/10:unit==1?cm:(cm*100+127)/254;
}
void suffix(U x,U y,U bg,U fg,U size,const char *unused){
 F(0x61a8)(x,y,bg,fg,16,unit_name(unit));
}
void detail_length(U raw,U x,U y,U unused){
 F(0x5f9f0)(convert(raw),x,y,unit==2);
}
U length_format(char *dst,const char *fmt,const char *pairname,U v){
 if(!v)return F(0x138c)(dst,"%s = --",pairname);
 if(unit==2)return F(0x138c)(dst,"%s = %d.%d",pairname,v/10,v%10);
 return F(0x138c)(dst,fmt,pairname,v);
}
#define tone V(0x200000d4)
#define cadence V(0x200000d5)
// TIM2 remains at the stock period. Touch only the PB13 and PA8 nibbles.
static void carrier(U on){
 if(S.carrier==on+1)return;
 U cfg=on?11:3;
 W(0x40010c04)=(W(0x40010c04)&~(15u<<20))|(cfg<<20);
 W(0x40010804)=(W(0x40010804)&~15u)|cfg;
 if(!on)F(0x11b30)();
 S.carrier=on+1;
}
void tone_tick(void){
 if(mode!=5||!tone){
  if(S.pattern){carrier(0);S.pattern=0;S.carrier=0;}
  return;
 }
 U k=cadence;
 if(k!=1&&k!=2){cadence=1;k=1;}
 U pattern=S.smart?16:(k==1?1:2+S.alt);
 if(S.pattern!=pattern){S.pattern=pattern;S.toneStep=0;S.codePhase=0;S.carrier=0;}
 U n=S.toneStep;
 if(k==1){
  U word=S.smart?SMART_WORD:0xb6b6;
  if(S.smart){
   // 101 us per tick, target 200 RX ticks of 25.015625 us per symbol.
   U phase=S.codePhase; carrier((word>>(15-phase/80050u))&1);
   phase+=1616; S.codePhase=phase>=1280800?phase-1280800:phase;
   return;
  }
  carrier((word>>(15-n/50))&1);
  S.toneStep=n==799?0:n+1;
 }else{
  U mod=S.alt>1?9900:S.alt?400:12;
  carrier(n<mod/2);
  n+=S.alt>1?rates[S.alt%6]:S.alt?33:1;
  S.toneStep=n>=mod?n-mod:n;
 }
}
// RIGHT invokes stock PA8 configuration. Force re-application even if the
// current chip is unchanged. Disable timer preemption only for that GPIO write.
void tone_right(void){
 U mask;
 __asm volatile("mrs %0, primask\n cpsid i":"=r"(mask)::"memory");
 F(0x139c0)();S.carrier=0;
 __asm volatile("msr primask,%0"::"r"(mask):"memory");
}
static void scan_time(void){
 if(mode!=5||busy())return;
 U sec=(S.scanTime+(S.runTone?ticks-S.scanStart:0))/1000;
 char clock[12];F(0x138c)(clock,"%02d:%02d",(sec/60)%100,sec%60);
 txt(136,20,clock,tone?GREEN:GRAY,0);
}
void scan_options(void){
 if(mode!=5||busy())return;
 if(!cadence)cadence=1;
 if(tone&&!S.runTone){S.runTone=1;S.scanStart=ticks;}
 if(!tone&&S.runTone){S.runTone=0;S.scanTime+=ticks-S.scanStart;}
 U a=S.alt%6;
 box(14,195,210,111,PANEL);
 for(int j=0;j<3;j++){
  U sel=j==(S.smart?2:cadence-1),b=sel&&tone?GOLD:BG;int y=196+29*j;
  panel(21,y,194,26,b,sel?YEL:BORDER);
  txt(29,y+5,j==2?"Smart Scan":j?"Analog":"Digital",sel?YEL:FG,b);
  txt(145,y+5,j==2?L("Auto","АВТО"):j?analogNames[a]:"454 kHz",sel?YEL:BLUE,b);
 }
 txt(21,286,tone?L("RUN","АКТ"):L("STOP","СТОП"),tone?GREEN:GRAY,PANEL);
 txt(74,286,S.scopeTX?L("Hold [M] Back","ДОЛГО [M] НАЗАД"):L("Hold [M] Info","ДОЛГО [M] ИНФО"),BLUE,PANEL);
 scan_time();
}
static void generator(void){
 if(!S.scopeTX)return;
 char str[24];
 panel(18,54,200,137,BG,BORDER);
 t(28,62,L("GENERATOR","ГЕНЕРАТОР"),YEL);
 t(28,84,L("CARRIER","НЕСУЩАЯ"),GRAY);t(140,84,"454 kHz",FG);
 if(S.smart||cadence==1){
  F(0x138c)(str,"0x%04X",S.smart?SMART_WORD:0xb6b6);
  t(28,106,L("CODE","КОД"),GRAY);t(140,106,str,BLUE);
  t(28,128,L("FRAME","КАДР"),GRAY);t(125,128,S.smart?"80.05 ms":"80.8 ms",FG);
  t(28,155,S.smart?L("RX MODE   Digital","ЩУП       DIGITAL"):L("16 X 5 ms","16 X 5 мс"),GREEN);
 }else{
  t(28,106,L("MODULATION","МОДУЛЯЦИЯ"),GRAY);t(140,106,analogNames[S.alt%6],BLUE);
  t(28,128,L("RX MODE","РЕЖИМ RX"),GRAY);t(129,128,S.alt<2?"Analog":"WideScan",FG);
  t(28,155,L("[<>] FREQUENCY","[<>] ЧАСТОТА"),GREEN);
 }
}
void scan_frame(void){
 if(S.scopeTX){scan_time();return;}
 F(0xb380)();scan_time();
}
void scan_entry(void){
 S.scopeTX=S.smart=S.runTone=0;S.scanTime=0;
 if(cadence!=2)cadence=1;
 scan_options();
}
static void scan_change(U k){
 U j=S.smart?2:cadence-1;
 if(k==4)S.scopeTX^=1;
 else if(k==2||k==3){
  j=(j+(k==2?1:2))%3;
  enter();S.smart=j==2;cadence=j==1?2:1;leave();
 } else if(j==1)S.alt=(S.alt+(k==1?1:5))%6;
 else S.scopeTX^=1;
 if(!S.scopeTX){box(18,54,200,137,PANEL);F(0xb380)();}
 scan_options();generator();
}
void flash_init(U e,U p,U z){
 S.phase=S.cycles=S.gotLink=S.flashLink=0;S.flashStart=ticks;
 F(0xa26c)(e,p,z);
}
static const char *const patterns[]={"Normal","Double","Triple","Slow","Custom"};
void flash_ui(void){
 if(mode!=6||busy()||V(0x20000299)!=2)return;
 U ph=S.phase,col=ph==2?0x07e0:ph==3?0x0000:YEL;
 panel(15,61,202,119,BG,BORDER);
 for(int y=-23;y<=23;y++){
  int x=23;while(x*x+y*y>529)x--;
  box(116-x,105+y,x*2+1,1,col);
 }
 const char *label=ph==2?"LINK UP ":ph==3?"LINK OFF":"WAITING ";
 txt(85,145,label,ph==3?GRAY:col,BG);
 panel(15,191,202,99,BG,BORDER);
 t(26,199,L("CYCLES","ЦИКЛЫ"),GRAY);num(152,199,S.cycles,FG);
 t(26,222,L("LINK MS","ЛИНК МС"),GRAY);
 if(S.gotLink)num(152,222,S.flashLink,BLUE);else t(152,222,"--",GRAY);
 t(22,246,"[<]",BLUE);t(65,246,patterns[X.pattern],YEL);t(180,246,"[>]",BLUE);
 if(X.pattern==4){t(23,266,L("[Up/Dn] PAUSE S","[В/Н] ПАУЗА С"),GRAY);val(150,266,100+X.pause*50,2,FG);}
 else t(23,266,L("[<>] Pattern","[<>] РИТМ"),GRAY);
}
// Old secondary task still handles the physical indicator. LCD belongs to GUI.
void flash_refresh(void){if(mode==6)post(0x7b);}
static void flash(U now){
 int up=F(0xcdb2)(0x40010c00,32)!=0;
 U age=now-S.flashTime;
 if(!S.phase){S.phase=1;S.limit=4;S.flashTime=now;age=0;}
 if(S.phase==3){
  U n=X.pattern,rest=n==4?1000+500*X.pause:n==3?3000:
  ((n==1||n==2)&&S.cycles&&!(S.cycles%(n+1)))?4000:1000;
  if(age>=rest){F(0x145a8)(0);S.phase=1;S.flashTime=S.flashStart=now;}
  return;
 }
 if(S.phase==1&&up){S.phase=2;S.flashTime=now;S.gotLink=1;S.flashLink=now-S.flashStart;return;}
 if(S.phase==2&&!up){S.phase=1;S.flashTime=S.flashStart=now;return;}
 if((S.phase==1&&age>=1000u*S.limit)||(S.phase==2&&age>=(X.pattern==3?3500:X.pattern==1||X.pattern==2?1000:1500))){
  if(S.phase==1&&S.limit<16)S.limit*=2;
  if(S.phase==2&&S.cycles<999999)S.cycles++;
  F(0x145a8)(1);S.phase=3;S.flashTime=now;
 }
}
void endflash(void){S.phase=0;F(0x4dbc)();}
static U sat(U a,U b){return a+b<a?~0u:a+b;}
#include "quality010.h"
#include "link010.h"
U net_tick(void){
 U now=ticks;
 if(S.screen!=LINK||mode!=2||busy()){
  if(S.live){F(0x145a8)(1);S.live=0;}
  if(S.screen==INFO&&mode==2&&!busy()&&X.retry){
   X.retry--;
   if(read_id()){X.retry=0;post(0xde);}
  }
  if(!busy()&&mode==6&&V(0x20000299)==2){
   B prev=S.phase;flash(now);if(prev!=S.phase)post(0x7b);
  }else S.phase=0;
  return 0;
 }
 if(!S.live||S.live==4){
  X.events=X.head=X.scroll=X.alert=0;X.longest=X.shortest=X.firstTime=X.lastDrop=0;X.haveRx=X.rxDelta=0;S.start=S.edge=now;S.first=S.linked=S.speed=0;
  S.down=S.nego=S.drops=S.ups=S.change=S.rx=S.idle=0;
  qreset(now);F(0x145a8)(0);read_id();S.live=1;
  return 0;
 }
 if(X.qreset)qreset(now);
 if(!S.id||S.id==~0u)read_id();
 U a=mdio(17),sp=a>>14;
 if(a==65535||!S.id||S.id==~0u){quality(now,0,0);S.live=3;post(0x79);return 0;}
 S.live=2;
 int up=(a&0xc00)==0xc00&&sp<3;
 X.phy=a;
 if(up){
  U speed=sp==2?1000:sp?100:10;
  U raised=!S.linked;
  if(raised){
   S.nego=now-S.edge;
   if(S.first){S.down=sat(S.down,S.nego);S.ups++;}
   if(!S.first)X.firstTime=now;
   if(!S.first||S.nego<X.shortest)X.shortest=S.nego;
   if(S.nego>X.longest)X.longest=S.nego;
   S.first=1;S.linked=1;
  }
  if(raised||S.speed!=speed){
   if(S.speed&&S.speed!=speed)S.change++;
   link_event(now,speed,raised?S.nego:0);
   if((S.speed&&speed<S.speed)||(X.target&&speed<(X.target==1?100:1000)))X.alert=1;
  }
  S.speed=speed;
  if(S.id==0x11a)read_phy(raised);
 }else if(S.linked){S.drops++;S.edge=now;S.linked=0;link_event(now,0,0);X.alert=1;}
 quality(now,up&&S.id==0x11a&&S.speed==1000&&X.gig!=65535,X.gig&255);
 post(0x79);return 0;
}
static void monitor(int redraw){
 if(X.alert){X.alert=0;alarm();}
 if(X.lp==5){qview(redraw);return;}
 if(X.lp){link_page(redraw);return;}
 if(redraw){sheet(L("Monitor","МОНИТОР"));foot(L("[<>] Page    [M] Sound","[<>] ВИД     [M] ЗВУК"));}
 else box(12,59,211,213,BG);
 if(redraw)ports(1);
 t(14,61,S.live==3?"MDIO ?":S.linked?L("LINK MBPS","ЛИНК МБИТ/С"):L("WAIT LINK","ЖДУ ЛИНК"),S.linked?GREEN:YEL);
 if(redraw)txt(145,22,"1/6",GRAY,0);
 if(S.linked&&S.live==2){num(139,61,S.speed,below()?YEL:GREEN);t(182,61,X.phy&8192?"FD":"HD",FG);}
 row(1,L("NEGOTIATE MS","СОГЛАСОВАНИЕ МС"),S.first?S.nego:S.live?ticks-S.start:0);
 row(2,L("DROPS","ОБРЫВЫ"),S.drops);
 row(3,L("RECONNECTS","ВОЗВРАТЫ"),S.ups);
 row(4,L("DOWN MS","ПРОСТОЙ МС"),sat(S.down,S.first&&!S.linked?ticks-S.edge:0));
 row(5,L("SPEED CHANGES","СМЕНА СКОРОСТИ"),S.change);
 if(S.id==0x11a){row(6,"IDLE ERR",S.idle);row(7,"RX ER RAW",S.rx);}
 else t(12,211,"IDLE / RX ER   --",GRAY);
 row(8,L("SESSION S","СЕАНС С"),S.live?(ticks-S.start)/1000:0);
}

static void insert(H *a,int n,U v){
 while(n&&a[n-1]>v){a[n]=a[n-1];n--;}
 a[n]=v;
}
static U median(H *a,int n){return (a[n/2]+a[(n-1)/2]+1)/2;}
static U adjust(U raw){
 U z=10*S.zero;
 return raw>z?((raw-z)*S.nvp+34)/69:0;
}
static const char *pair(U i){return (const char *[]){"1-2","3-6","4-5","7-8"}[i];}
#include "tdr010.h"
static void diagnostic(void){
 if(X.raw){tdr_page();return;}
 sheet(L("Cable Diag","КАБЕЛЬ"));ports(1);txt(131,21,"TDR / m",GRAY,0);box(99,36,125,1,BORDER);
 t(14,62,"NVP",GRAY);num(51,62,S.nvp,FG);
 t(96,62,L("Zero","НОЛЬ"),GRAY);val(150,62,S.zero,1,FG);
 t(14,90,S.details?L("PAIR   MIN     MAX     N","ПАРА   МИН     МАКС    N"):L("PAIR   MED     SPAN    N","ПАРА   МЕД     РАЗМ    N"),BLUE);
 U valid=0;H refs[4];
 for(int j=0;j<4;j++){
  H a[4];int n=0,y=118+j*29;
  U total=S.runs;
  for(U i=0;i<total&&i<4;i++){
   U r=S.series[i][j];if(r&&r!=65535){insert(a,n,r);n++;}
  }
  t(10,y,pair(j),FG);
  num(198,y,n,GRAY);
  if(!n){t(66,y,"--      --",GRAY);continue;}
  U raw=median(a,n),lo=adjust(a[0]),hi=adjust(a[n-1]),diff=hi-lo;
  U color=diff>50||n<total?YEL:GREEN;
  val(66,y,S.details?lo:adjust(raw),2,color);
  if(S.details||n>1)val(130,y,S.details?hi:diff,2,color);else t(130,y,"--",GRAY);
  if(color==YEL)t(211,y,"!",YEL);
  if(n>=3)insert(refs,valid++,raw);
 }
 if(S.runs==4)S.ref=valid>=3?median(refs,valid):0;
 box(15,236,204,4,BORDER);
 box(15,236,51*S.runs,4,GREEN);
 t(14,253,S.armed?L("MEASURING","ИЗМЕРЯЮ"):X.autoDiag?L("Loop [M] Stop","ЦИКЛ [M] СТОП"):L("[M] Run [Up] Loop","[M] ТЕСТ [ВВЕРХ] ЦИКЛ"),FG);
 num(190,253,S.runs,BLUE);t(198,253,"/4",BLUE);
 foot(L("[<>] View    [Down] TDR","[<>] ВИД     [ВНИЗ] TDR"));
}
void commit(U m,U p,U z){
 if(mode!=7)return;
 if(S.screen!=DIAG){((void(*)(U,U,U))old_commit)(m,p,z);return;}
 if(S.armed&&S.runs<4){
  U n=S.runs;
  for(int j=0;j<4;j++)S.series[n][j]=H16(0x20002a4c+j*2);
  S.runs=n+1;
 }
}
void measure(void){
 if(mode!=7)return;
 if(S.screen!=DIAG){F(0x8c9c)();return;}
 if(S.armed!=1)return;
 S.armed=2;
 for(U i=0;i<4&&S.screen==DIAG&&mode==7&&!busy();i++){
  if(S.armed!=2)break;
  F(0x8c9c)();
  if(S.armed!=2)break;
  if(S.runs==i){
   for(int j=0;j<4;j++)S.series[i][j]=0;
   S.runs=i+1;
  }
  post(0x78);
 }
 X.nextDiag=ticks;S.armed=0;post(0x78);
}
static U stripe(int j){
 int k=j;
 if(S.t568a&&j<8)k=(const B[]){2,5,0,3,4,1,6,7}[j];
 return ((const H[]){0xfc20,0xfc20,0x3667,0x249f,0x249f,0x3667,0xb32a,0xb32a,0xad55})[k];
}
#define pins V(0x20000010)
#define testing V(0x20000011)
#define done V(0x20000012)
#define map(i) V(0x20000222+i)
#include "wire010.h"
static void wires(int status){
 if(X.kind){wiggle();return;}
 U rx=pins&1;
 sheet(L("Cable Test","РАСПИНОВКА"));
 ports(0);
 txt(105,21,rx?"RX":L("Switch","ПОРТ"),FG,0);txt(165,21,S.t568a?"T568A":"T568B",BLUE,0);
 box(99,36,125,1,BORDER);
 t(14,61,L("Pin            End   ADC","ЖИЛА           КОН   АЦП"),GRAY);
 for(int j=0;j<9;j++){
  int y=80+j*20; U col=stripe(j);
  if(j==8)t(14,y,"S",FG);else num(14,y,j+1,FG);
  box(35,y+4,79,8,col);
  if(j<8&&!(j&1))for(int x=36;x<108;x+=14)box(x,y+5,7,6,FG);
  if(status>0){
   U v=map(j);
   if(v>0&&v<=9){
    U c=rx&&v!=j+1?YEL:GREEN;
    if(v==9)t(135,y,"S",c);else num(135,y,v,c);
   }else t(135,y,v==10?"?":v==11?"SC":"X",RED);
   num(182,y,S.adc[j],FG);
  }else t(135,y,"-     ----",GRAY);
 }
 const char *msg=status<0?L("TESTING...","ИЗМЕРЯЮ..."):status==0?L("[<>] Switch / RX","[<>] ПОРТ / RX"):
  status==2?L("NO CONNECTION","НЕТ СОЕДИНЕНИЯ"):status==3?L("CHECK MAP","ПРОВЕРЬ ЖИЛЫ"):
  rx?L("MAP COMPLETE","КАРТА ГОТОВА"):L("LOWEST PATH / PORT","МИН. СИГНАЛ / ПОРТ");
 t(14,260,msg,status>1?YEL:BLUE);
 foot(L("[M] Test    [Up/Dn] Mode","[M] ТЕСТ    [В/Н] РЕЖИМ"));
}
static int read_cable(void){
 U rx=pins&1,seen=0,ok=1;
 static const H ladder[]={1655,1975,2319,2607,2935,3183,3391,3679,3900};
 for(int j=0;j<9;j++){
  if(mode!=4||busy())return 0;
  F(0xf460)(j,0);
  U low=65535,to=0;H med[8];int n=0;
  for(int k=0;k<9;k++)if(j!=k){
   F(0xf460)(k,1);F(0x13b8c)(2);
   H slot[11];
   for(int i=0;i<11;i++){
    if(i)F(0x13b8c)(1);
    insert(slot,i,F(0x79dc)(4));
   }
   U v=slot[5];
   if(v<low){low=v;to=k+1;}
   if(v<=4000)insert(med,n++,v);
  }
  if(n==0){to=0;}
  else if(rx){
   if(low<=1240)to=11;
   else{
    low=median(med,n);
    U best=65535;
    for(int k=0;k<9;k++){
     U distance=low>ladder[k]?low-ladder[k]:ladder[k]-low;
     if(distance<best){best=distance;to=k+1;}
    }
    if(best>155||n<3||(j<8&&to==9))to=10;
   }
  }
  S.adc[j]=low;map(j)=to;
  if(j<8&&(!to||to>9||(rx&&to!=j+1)))ok=0;
  if(to)seen++;
 }
 if(rx)for(int j=0;j<9;j++)for(int k=j+1;k<9;k++)
  if(map(j)>0&&map(j)<=9&&map(j)==map(k)){
   U v=map(j);
   for(int z=0;z<9;z++)if(map(z)==v)map(z)=10;
   ok=0;
  }
 return !seen?2:ok?1:3;
}
void cable(void){
 if(mode!=4||testing||busy())return;
 testing=1;done=0;wires(-1);
 int st=read_cable();
 F(0x10128)();
 if(st&&mode==4&&!busy()){
  done=1;if(X.kind)record_test();wires(st);F(0x8244)(st==1?2:1);
 }
 testing=0;
}

#include "poe010.h"
void sample(void){
 U before=V(0x20002c0d),prior=generation;
 ((void(*)(void))old_sample)();
 poe_tick(before);
 if(S.screen==SCOPE&&prior!=generation&&page4!=10)post(0x14);
}
static void scope(int key){
 if(X.sp){poe_page();return;}
 int n=clamp(samples,0,176);
 if(S.gen!=generation||key==-1){
  S.gen=generation;S.zoom=S.off=S.cursor=0;
  S.ca=n>119?119:0;S.cb=n?n-1:0;
 }
 if(key==4)S.cursor^=1;
 if(key==2||key==3)S.zoom=clamp(S.zoom+(key==3?1:-1),0,2);
 int pos=S.cursor?S.cb:S.ca;
 if(n){
  pos=clamp(pos+(key==1)-(key==5),0,n-1);
  if(S.cursor)S.cb=pos;else S.ca=pos;
 }
 int span=176>>S.zoom,base=clamp(pos-span/2,0,176-span);
 sheet(L("PoE Scope","ГРАФИК POE"));ports(1);
 txt(140,20,S.zoom==2?"X4":S.zoom?"X2":"X1",BLUE,0);
 if(n){
  for(int j=0;j<=4;j++){
   int y=59+j*25;num(13,y,64-j*16,GRAY);box(34,y+7,185,1,BORDER);
  }
  int prev=0;
  for(int i=base;i<base+span&&i<n;i++){
   int x=34+(i-base)*185/span,y=166-clamp(wave[i]*100/250,0,100);
   if(i==S.ca||i==S.cb)box(x,63,1,107,i==pos?YEL:GRAY);
   if(i==base)prev=y;
   box(x,y<prev?y:prev,34+(i+1-base)*185/span-x,1+(prev<y?y-prev:prev-y),GREEN);
   prev=y;
  }
  for(int j=0;j<2;j++){
   U i=j?S.cb:S.ca,c=S.cursor==j?YEL:FG;
   int x=13+j*107;
   t(x,181,j?"B":"A",c);num(x+14,181,i,c);
   val(x+48,181,(wave[i]*256+5)/10,2,c);t(x+91,181,"V",c);
  }
  int a=S.ca,b=S.cb;
  U period=0;
  for(int j=(a<b?a:b)+1;j<=(a>b?a:b);j++){if(X.dt[j]==65535){period=~0u;break;}period+=X.dt[j];}
  if(period==~0u){t(14,203,L("STEPS","ШАГИ"),GRAY);num(67,203,a>b?a-b:b-a,FG);}
  else{t(14,203,"DT MS",GRAY);num(64,203,period,FG);}
  t(128,203,"DV",GRAY);int dv=wave[b]-wave[a];
  if(dv<0)t(157,203,"-",YEL);
  val(166,203,((dv<0?-dv:dv)*256+5)/10,2,FG);
 }else t(14,101,L("NO STANDARD POE CAPTURE","НЕТ ЗАПИСИ STANDARD POE"),GRAY);
 t(14,227,L("LAST DIP","ПРОСАДКА"),GRAY);
 if(S.markAt){
  num(85,227,S.markAt,YEL);val(137,227,S.lastHigh/100,1,FG);
  t(173,227,">",GRAY);val(187,227,S.lastLow/100,1,YEL);
 }else t(85,227,"--",GRAY);
 t(14,257,L("[M] A/B   [Up/Dn] Zoom","[M] A/B  [В/Н] МАСШТАБ"),BLUE);
 foot(L("[<>] Move  Hold [M] Page","[<>] СДВИГ ДОЛГО [M] СТР"));
}

static void clean(void){
 box(0,0,240,320,0);H16(0x20000190)=FG;H16(0x20000192)=0;
}
static U back(void){
 if(S.screen==MENU){S.screen=0;return 2;}
 if(S.screen==SET||S.screen==INFO){X.retry=0;S.screen=MENU;menu();return 255;}
 if(S.screen==DIAG){
  X.autoDiag=0;if(S.armed==2)return 255;
  S.armed=0;S.screen=0;event(6);net=0;F(0x69b4)(2);return 255;
 }
 S.screen=0;
 if(mode==10){
  page4=0;
  if(X.direct){X.direct=0;F(0x69b4)(2);return 255;}
  clean();post(0x13);return 0x36;
 }
 if(S.live)event(8);
 return 2;
}

// Keep the stock 12px font and service text. Intercept known labels at the 16px blitter.
__attribute__((naked)) static void original_text(U x,U y,U w,U h,U size,const char *s){
 __asm volatile("push.w {r3-r10,lr}\n ldr r12,=0x80177ad\n bx r12\n .ltorg");
}
static int prefix(const char *p,const char *q){
 while(*q)if(*p++!=*q++)return 0;
 return 1;
}
static int match(const char *p,const char *q){
 while(*q)if(*p++!=*q++)return 0;
 while(*p==' ')p++;
 return !*p;
}
void localize(U x,U y,U w,U h,U size,const char *s){
 if(s&&size==16&&!S.ru){
  if(match(s,"SCAN"))s="Scan";
  else if(match(s,"FLASH"))s="Flash";
  else if(match(s,"POE"))s="PoE";
  else if(match(s,"SPEED"))s="Speed";
  else if(match(s,"Test Start"))s="[M] Start";
  else if(match(s,"Test Retry"))s="[M] Retry";
  else if(match(s,"Then long press 'Right'"))s="Then long press [Right]";
 }
 if(s&&size==16&&y==284){
  if(w<192&&x<=32)w=192;
  if(match(s,"M Test  UP/DN Back"))s=L("[M] Test [Up/Dn] Back","[M] ТЕСТ [В/Н] НАЗАД");
  else if(match(s,"M Test  UP/DN Details"))s=L("[M] Test [Up/Dn] Data","[M] ТЕСТ [В/Н] ДАННЫЕ");
  else if(match(s,"UP/DN Back"))s=L("[Up/Dn] Back","[В/Н] НАЗАД");
  if(*s=='['&&S.ru){txt(x,y,s,H16(0x20000190),H16(0x20000192));return;}
 }
 if(mode==7&&s&&size==16&&y==239&&x==17&&match(s,"Metres")){
  original_text(x,y,w,h,size,unit_name(unit));return;
 }
 if(S.ru&&s&&size==16&&y<=304&&x<=232){
  if(mode==10&&x<=100){
   static const char *const dyn[][2]={{"Min ","МИН "},{"Max ","МАКС "},{"Trace ","СЛЕД  "},{"Prev ","ПРЕД "},{"Class ","КЛАСС "},{"Changes ","СМЕНЫ   "}};
   for(U i=0;i<6;i++)if(prefix(s,dyn[i][0])&&s[4]&&x<80){
    const char *q=dyn[i][0];int n=0;while(q[n])n++;
    U fg=H16(0x20000190),bg=H16(0x20000192);
    txt(x,y,dyn[i][1],fg,bg);
    const char *tail=s+n;
    // The class code and history still come from 003.
    txt(x+8*n,y,tail,fg,bg);return;
   }
  }
  static const char *const dict[][2]={
   {"Cable Test","РАСПИНОВКА"},{"SCAN","ПОИСК"},{"FLASH","ПОРТ"},{"Length","ДЛИНА"},
   {"QC Test","КОНТРОЛЬ"},{"SPEED","ЛИНК"},{"SETTING","ОПЦИИ"},{"Settings","ОПЦИИ"},
   {"Language","ЯЗЫК"},{"Volume","ЗВУК"},{"Auto Off","АВТООТКЛ"},{"Light","СВЕТ"},{"About","ИНФО"},
   {"Test Start","[M] СТАРТ"},{"Test Retry","[M] ПОВТОР"},{"Then long press 'Right'","УДЕРЖАТЬ [ВПРАВО]"},{"Testing","ЗАМЕР"},{"Out of range.","ВНЕ ДИАПАЗОНА"},
   {"Awaiting PoE","ОЖИДАНИЕ POE"},{"Standard Type","ТИП ПИТАНИЯ"},{"Span Type","ПАРЫ"},
   {"Protocol","ПРОТОКОЛ"},{"Power Level","МОЩНОСТЬ"},{"Standard","СТАНДАРТ"},{"UnStandar","НЕСТАНД."},
   {"Class","КЛАСС"},{"Unit","ЕД."},{"Meter","МЕТР"},{"Yard","ЯРД"},{"Inch","ДЮЙМ"},
   {"Speed","ЛИНК"},{"Link Type","ТИП ЛИНКА"},{"LINK DETAILS","ПАРАМЕТРЫ"},{"LINK TEST","ТЕСТ ЛИНКА"},
   {"Clock role","РОЛЬ"},{"Local RX","СВОЙ RX"},{"Remote RX","ДАЛЬНИЙ RX"},{"Pause receive","ПАУЗА RX"},{"Pause send","ПАУЗА TX"},
   {"Full duplex","ДУПЛЕКС"},{"Half duplex","ПОЛУДУПЛЕКС"},{"Peer (Mbps)","ПОРТ МБИТ/С"},
   {"Crossover","КРОСС"},{"Downshift","ПОНИЖЕНИЕ"},{"Idle errors","ОШИБКИ IDLE"},
   {"On","ВКЛ"},{"Off","ВЫКЛ"},{"Unknown","НЕИЗВ."},{"Fault","СБОЙ"},{"Yes","ДА"},{"No","НЕТ"},
   {"Master","ВЕДУЩИЙ"},{"Slave","ВЕДОМЫЙ"},{"PAIR LENGTHS","ДЛИНА ПАР"},{"Median","МЕД."},{"Range","РАЗМ."},
   {"Metres","МЕТРЫ"},{"Pair","ПАРА"},{"Tests","ТЕСТЫ"},{"samples","ОТСЧ."},{"STARTUP VOLTAGE","ПУСК POE"},
   {"M Test  UP/DN Back","М ТЕСТ   ВВЕРХ НАЗАД"},{"M Test  UP/DN Details","М ТЕСТ   ВВЕРХ ДАЛЕЕ"},
   {"UP/DN Back","ВВЕРХ НАЗАД"},{"Connect timeout","НЕТ ЛИНКА"},{"Normal","НОРМА"},{"Noiseless","ТИХИЙ"},
   {"Please note LED","СМОТРИ НА ПОРТ"},{"It will start blinking","МИГАНИЕ ПОСЛЕ"},{"when connection successful","СОГЛАСОВАНИЯ ЛИНКА"},
   {"Factory Reset","СБРОС НАСТР."},{"Shutting down soon","ВЫКЛЮЧЕНИЕ"},
   {"Right","ВПРАВО"},{"Please remove cable","ОТСОЕДИНИ КАБЕЛЬ"},{"Test exception!!","ОШИБКА ТЕСТА"},{"To Initialize","ДЛЯ НАСТРОЙКИ"}
  };
  const char *p=s;while(*p==' ')p++;
  for(U i=0;i<sizeof(dict)/sizeof(dict[0]);i++)if(match(p,dict[i][0])){
   const char *q=dict[i][1];U len=0,n=0;
   for(const char *r=q;*r;r++)if(((B)*r&192)!=128)len++;
   while(s[n])n++;
   U width=n*8;if(width>w)width=w;
   if(x+width>240)width=240-x;
   if(len*8>width&&x+len*8<=240)width=len*8;
   if(len*8>width)break;
   U bg=H16(0x20000192),fg=H16(0x20000190);
   box(x,y,width,16,bg);txt(x+(width-len*8)/2,y,q,fg,bg);return;
  }
 }
 original_text(x,y,w,h,size,s);
}
// 0x71ac allocates a 204 byte staging buffer, last read at 0x7238.
// Same stock flash operations. Adapt only the final padding word.
__attribute__((naked)) void saved(void){
 __asm volatile("push {r4,lr}\n ldr r3,=0x8015951\n blx r3\n mov r0,r5\n ldr r3,=0x801cb29\n blx r3\n pop {r4,pc}\n .ltorg");
}
__attribute__((naked)) void loaded(void){
 __asm volatile("mov r0,r4\n ldr r3,=0x801cb29\n blx r3\n mov r0,r5\n pop {r3-r7,pc}\n .ltorg");
}

U handle(U m,U *payload){
 if(busy()){S.lock=0;S.screen=0;S.fromTools=X.direct=0;return m;}
 if(mode==5&&m>=0xc1&&m<=0xc5){scan_change(m-0xc0);return 255;}
 if(m==0x7b){flash_ui();return 255;}
 if(m==0xde){if(S.screen==INFO&&mode==2&&!X.infoPage)info();return 255;}
 if(m==0xdf){if(S.screen==LINK&&X.lp==5)X.qreset=1;return 255;}
 if(m==2&&mode==2&&S.fromTools){S.fromTools=0;S.screen=MENU;}
 if(mode!=4)S.lock=0;
 if(mode!=4)X.running=0;
 if(m==4){
  if(mode==4&&X.running&&!testing&&ticks-X.repeatAt>=250){awake();cable();}
  if(mode==7&&S.screen==DIAG&&X.autoDiag&&S.armed==1&&ticks-S.stamp>2500)S.armed=0;
  if(mode==7&&S.screen==DIAG&&X.autoDiag&&!S.armed&&ticks-X.nextDiag>=500&&net!=1)launch_diag();
  if(S.screen==SCOPE&&X.sp&&mode==10)poe_page();
  if(S.screen==INFO&&X.infoPage&&mode==2)battery_graph();
  return 4;
 }
 if(m>=0xd1&&m<=0xd5){
  if(mode==6){
   if(m==0xd1||m==0xd5)X.pattern=(X.pattern+(m==0xd1?1:4))%5;
   else if(X.pattern==4)X.pause=clamp(X.pause+(m==0xd3?1:-1),0,16);
   flash_ui();
  }
  return 255;
 }
 if(m==0xd6){if(S.screen==SCOPE){X.sp=(X.sp+1)%3;scope(0);}return 255;}
 if(m==0xdc){if(mode==4&&X.kind){X.mute^=1;if(!X.mute)alarm();wiggle();}return 255;}
 if(m>=0xd7&&m<=0xdb){
  if(mode!=4||testing)return 255;
  if(m==0xd9){
   if(X.kind&&X.tests<65535){X.running^=1;if(X.running){pins|=17;cable();}else wiggle();}
  }else if(m==0xd7||!X.running){
   if(m!=0xd7)X.kind=(X.kind+(m==0xda?1:2))%3;
   X.running=0;clear_tests();pins=(pins&~16u)|(X.kind!=0);done=0;wires(0);
  }
  return 255;
 }
 if(m==0x7a&&mode==10){S.screen=SCOPE;X.sp=0;scope(-1);return 255;}
 if(m==0x36&&(mode<4||mode>11))return 255;
 if(m>=128&&m<192){
  if(mode!=4||!S.lock||m!=128u+S.epoch)return 255;
  m=17;
 }else if(m==17)return 255;
 if(m>=15&&m<=18){
  if(mode!=4)return 255;
  defaults();
  if(m==17){
   if(!S.lock)return 255;
   pins|=16;cable();S.lock=0;
  }else if(!done)wires(0);
  return 255;
 }
 if(S.screen&&mode!=2&&!(mode==7&&S.screen==DIAG)&&!(mode==10&&S.screen==SCOPE))S.screen=0;
 if(m>=0xe1&&m<=0xe5){
  if(mode!=2||S.screen)return 255;
  U b=m-0xe0,i=S.choice;
  if(i>=12)i=S.choice=0;
  if(b!=4){
   U pos=i;
   if(b==1)pos=(i+((i&1)?3:1))%12;
   if(b==5)pos=(i+((i&1)?11:9))%12;
   if(b==2)pos=i|2;
   if(b==3)pos=i&~2u;
   if(pos!=i){S.choice=pos;paint(i);}
   return 255;
  }
  defaults();X.direct=0;
  static const B native[]={5,4,8,6,7,0,10,10,9,0,0,0};
  U n=native[i];
  if(n){
   V(0x20000141)=n;
   if(n==4)F(0x3394)();
   else if(n==5)F(0xb342)();
   else if(n==8)F(0x2ac8)();
   else if(n==10){X.direct=i==7;F(0xa50c)();if(X.direct)post(0x7a);}
   else F(0xa194)(n);
   return 255;
  }
  if(i==11){S.screen=MENU;menu();return 255;}
  if(i==5){S.screen=DIAG;X.raw=X.autoDiag=0;S.runs=S.details=S.armed=0;F(0xa194)(7);diagnostic();return 255;}
  X.lp=i==10?5:0;X.events=X.scroll=X.alert=0;S.start=ticks;S.first=S.linked=S.speed=S.drops=S.down=S.ups=S.rx=S.idle=S.change=0;
  S.live=4;S.screen=LINK;event(8);monitor(1);return 255;
 }
 if(!S.screen)return m;
 if(m==0x38&&payload&&payload[4])F(0x13b28)(payload[4]);
 if(m==0x79&&S.screen==LINK){monitor(0);return 255;}
 if(m==0x78&&S.screen==DIAG){diagnostic();return 255;}
 if(m==0x14&&S.screen==SCOPE&&S.gen!=generation)scope(0);
 if(m==2&&S.screen==MENU){menu();return 255;}
 if(m<0x70||m>0x76)return 255;
 int k=(int)m-0x71;
 if(k==0)return back();
 if(S.screen==MENU){
  if(k==2||k==3){
   U old=X.system;X.system=(old+(k==3?2:1))%3;
   sysitem(old);sysitem(X.system);return 255;
  }
  if(k!=4)return 255;
  if(X.system==1){S.screen=0;S.fromTools=1;V(0x20000143)=0;V(0x20000141)=11;F(0x73c0)();return 255;}
  S.screen=X.system?SET:INFO;X.infoPage=S.err=S.select=0;k=-1;
 }
 switch(S.screen){
 case SET:settings(k);break;
 case INFO:if((k<0||k==4)&&(!S.id||S.id==~0u)){X.retry=3;event(8);}if(k==1||k==5)X.infoPage^=1;info();break;
 case LINK:
  if(k==1||k==5)X.lp=(X.lp+(k==1?1:5))%6;
  if(k==4){X.mute^=1;if(!X.mute)alarm();}
  if(k==2||k==3){
   if(X.lp==1)X.scroll=clamp(X.scroll+(k==2?1:-1),0,X.events>8?X.events-8:0);
   if(X.lp==4)X.target=(X.target+(k==2?1:2))%3;
  }
  monitor(1);break;
 case SCOPE:scope(k);break;
 case DIAG:
  if(k==1||k==5){X.raw=0;S.details^=1;}
  if(k==2)X.raw^=1;
  if(k==3){X.autoDiag^=1;if(X.autoDiag&&!S.armed&&net!=1)launch_diag();}
  if(k==4&&X.autoDiag){X.autoDiag=0;diagnostic();break;}
  if(k==4&&S.armed==1&&ticks-S.stamp>2500)S.armed=0;
  if(k==4&&!S.armed&&net!=1){
   launch_diag();
  }
  diagnostic();break;
 }
 return 255;
}
