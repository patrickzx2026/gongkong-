// The menu cursor is independent of the stock mode and never indexes factory tables.
#include "atlas010.h"
static U blend(U c,U bg,U a){
 U out=0;
 for(U i=0;i<16;i+=i==5?6:5){
  U mask=i==5?63:31;
  out|=((((c>>i)&mask)*a+((bg>>i)&mask)*(255-a)+127)/255)<<i;
 }
 return out;
}
static void sprite(int id,int x,int y,U bg){
 if(id==2){F(0x6116)(x,y,4,1);return;}
 const B *p=art;
 for(int k=0;k<id-(id>2);k++)p+=2+p[0]+256*p[1];
 int size=p[2],colors=p[3];p+=4;
 H pal[64];
 for(int i=0;i<colors;i++,p+=3)pal[i]=blend(p[0]+256*p[1],bg,p[2]);
 U left=0,c=0;
 for(int j=0;j<size;j++){
  F(0xe448)(x-size/2,y-size/2+j);F(0xea5c)();
  for(int i=0;i<size;i++){
   if(!left){U d=*p++;left=1+(d>>6);if(left==4)left+=*p++;c=pal[d&63];}
   --left;LCD=c;
  }
 }
}
static void mark(int kind,int x,int y){
 static const B letters[][7]={{17,17,10,4,10,17,17},{31,4,4,4,4,4,4},{14,17,17,31,17,17,17},{30,17,17,30,16,16,16}};
 int n=kind?3:2,w=n*7-2;x-=w/2;
 box(x-4,y-3,w+8,13,0x10e4);box(x-6,y-1,w+12,9,0x10e4);
 for(int j=0;j<7;j++){
  F(0xe448)(x,y+j);F(0xea5c)();
  for(int i=0;i<n;i++){
   int mask=letters[kind?2+(i==2):i][j];
   for(int k=0;k<7;k++)LCD=mask&(16>>k)?kind?0x65ff:0xfe68:0x10e4;
  }
 }
}
static const char *const titles[][2]={
 {"Scan","ПОИСК"},{"Cable Test","РАСПИНОВКА"},{"QC Test","ОБЖИМ"},{"Flash","ПОРТ"},
 {"Length","ДЛИНА"},{"Cable Diag","ДИАГНОСТИКА"},{"PoE","POE"},{"PoE Scope","ГРАФИК POE"},
 {"Speed","СКОРОСТЬ"},{"Link Monitor","МОНИТОР"},{"Link Quality","КАЧЕСТВО"},{"System","СИСТЕМА"},
 {"System Info","СВЕДЕНИЯ"},{"Settings","НАСТРОЙКИ"},{"AAP Settings","ОПЦИИ AAP"}};
static void tile(int i){
 U j=i%4,sel=S.choice==i,b=sel?GOLD:PANEL;
 int x=61+(j%2)*118,y=(j/2)*137;
 F(0x10184)(j,sel);
 const char *name=titles[i][S.ru];int n=0;
 for(const char *p=name;*p;p++)if(((B)*p&192)!=128)n++;
 txt(x-4*n,50+140*(j/2),name,FG,b);
 sprite(i,x,106+y,b);
 if(i!=2&&i!=11)mark(i==5||i==7||i==9||i==10,x,148+y);
}
void top_port(U unused,U on){
 for(int i=0;i<5;i++)box(104+i,3+i,33-2*i,1,on?0x7e0:0);
}
static U port(U i){return i==0?3:i<3?0:i<11?1:2;}
// HOME only. The physical connector sits on the top or right edge of the LCD.
static void outer_corners(void){
 // Parallel to the clipped corners on the four tiles.
 for(int y=0;y<12;y++){
  int n=12-y;
  box(0,25+y,n,1,0);box(240-n,25+y,n,1,0);
  box(0,319-y,n,1,0);box(240-n,319-y,n,1,0);
 }
}
static void home_slot(U top, int center){
 // Cross section from the edge of the display inwards.
 static const B span[]={20,21,21,21,20,19,18,17,16,15,14,13};
 static const B gap[] ={0,0,18,18,17,16,15,14,13,12,0,0};
 // A two-pixel black keyline separates the bezel from either tile fill.
 if(!top){
  box(236,center-23,4,47,0);
  for(int t=4;t<14;t++){
   int half=27-t;
   box(239-t,center-half,1,2*half+1,0);
  }
 }
 for(int t=top?0:1;t<12;t++){
  int r=span[t],w=gap[t];
  int x=top?center-r:239-t,y=top?t+3:center-r;
  U c= t==(top?0:1)||t==11?BORDER:PANEL;
  box(x,y,top?2*r+1:1,top?1:2*r+1,c);
  if(t>0 && t<11){
   box(x,y,1,1,BORDER);box(top?x+2*r:x,top?y:y+2*r,1,1,BORDER);
  }
  if(w)box(top?center-w:x,top?y:center-w,top?2*w+1:1,top?1:2*w+1,0);
 }
}
static void paint(int old){
 int i=S.choice;
 U save=W(0x20000190);
 if(old<0||i/4!=old/4){
  for(int k=0;k<3;k++){
   H16(0x20000190)=k==i/4?0x7e0:0;F(0xe608)(93+23*k,28,0);
   if(k!=i/4){H16(0x20000190)=BORDER;F(0xe608)(93+23*k,28,1);}
  }
  for(int k=0;k<4;k++)tile((i&~3)+k);
 }else{
  tile(old);tile(i);
  if(port(old)<2&&port(old)!=port(i))tile((i&~3)+port(old)*2+1);
 }
 if(old<0)outer_corners();
 if(old<0 || port(old)!=port(i)){
  if(i==0){home_slot(1,120);for(int j=0;j<5;j++)box(104+j,6+j,33-2*j,1,0x7e0);}
  else box(98,3,45,12,0);
  for(int n=0;n<2;n++){
   int center=86+116*n;
   if(port(i)!=n){
    box(236,center-23,3,47,0);
    box(239,center-23,1,47,PANEL);
   }
  }
 }
 if(port(i)<2){
  home_slot(0,86+116*port(i));
  F(0x5104)(port(i),1);
 }
 W(0x20000190)=save;
}
void home_tiles(U update){
 if(mode!=2||S.screen||busy())return;
 if(S.choice>=12)S.choice=0;
 paint(-1);
}
static void sysitem(int j){
 int y=55+j*76;U sel=X.system==j,b=sel?GOLD:PANEL;
 panel(9,y,219,68,b,sel?0xffe0:BORDER);
 sprite(j+12,43,y+34,b);
 txt(81,y+26,titles[j+12][S.ru],FG,b);
 txt(208,y+26,">",sel?0xffe0:GRAY,b);
}
static void menu(void){
 head(titles[11][S.ru]);F(0x62fc)();
 for(int j=0;j<3;j++)sysitem(j);
 txt(16,288,L("[M] Open    [Power] Back","[M] ВЫБОР  [Power] НАЗАД"),FG,PANEL);
}
