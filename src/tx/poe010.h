static void poe_tick(U before){
 U now=ticks,mv=H16(0x200000c4),active=V(0x20002c0d);
 U diff=now-X.lastSample;
 if(!active&&!H16(0x200000c8)){X.history=0;X.hasTime=0;}
 X.lastSample=now;
 H delta=X.hasTime&&diff<65535?diff:65535;X.hasTime=1;
 X.pre[X.ringIndex]=delta;X.ringIndex=(X.ringIndex+1)%120;
 if(X.history<120)X.history++;
 if(!active){
  if(before){X.ledFault=1;X.elapsed=now-X.started;X.lastActive=0;}
  return;
 }
 if(!before){
  S.markAt=S.lastLow=S.lastHigh=S.point=S.peak=S.dipping=0;
  X.di=X.dh=X.dips=X.pcnt=X.psum=X.maxV=X.minV=0;
  X.started=now;X.elapsed=0;X.lastActive=1;
  if(X.held&&X.restarts<65535)X.restarts++;
  X.held=1;
  for(int j=0;j<120;j++)X.dt[j]=j<120-X.history?65535:X.pre[(X.ringIndex+j)%120];
  X.ppi=120;
 }else if(X.ppi<176){X.dt[X.ppi++]=delta;}
 X.lastV=mv;X.elapsed=now-X.started;
 if(S.point<65535)S.point++;
 if(!S.peak&&(mv<40000||mv>62000))return;
 if(mv>=40000&&mv<=62000&&mv>S.peak)S.peak=mv;
 if(!X.pcnt||mv<X.minV)X.minV=mv;
 if(mv>X.maxV)X.maxV=mv;
 if(X.pcnt>=60000){X.pcnt/=2;X.psum/=2;}
 X.pcnt++;X.psum+=mv;
 if(mv+3000<=S.peak){
  if(!S.dipping){
   X.ledFault=1;S.markAt=S.point;S.lastLow=mv;S.lastHigh=S.peak;S.dipping=1;
   if(X.dips<65535)X.dips++;
   X.dstart=now;X.di=(X.di+1)%6;if(X.dh<6)X.dh++;
   X.sag[X.di].time=now-X.started;X.sag[X.di].ms=~0u;X.sag[X.di].high=S.peak;
  }
  if(mv<S.lastLow)S.lastLow=mv;
  X.sag[X.di].low=S.lastLow;
 }else if(S.dipping){X.sag[X.di].ms=now-X.dstart;S.dipping=0;}
}
static void volts(int x,int y,U v,U c){val(x,y,(v+5)/10,2,c);}
static void poe_page(void){
 sheet(X.sp==1?L("PoE 2/3","POE 2/3"):L("Dips 3/3","Провалы 3/3"));ports(1);
 txt(123,16,X.lastActive?"LIVE":"HOLD",X.lastActive?GREEN:GRAY,0);
 foot(L("Hold [M]    [Power] Back","Долго [M] [Power] Назад"));
 if(!X.pcnt){t(14,86,L("NO POWER DATA","Нет данных"),GRAY);return;}
 if(X.sp==1){
  const char *names[]={L("LAST V","Посл. В"),L("MIN V","Мин В"),L("MAX V","Макс В"),L("MEAN V","Сред. В")};
  U v[]={X.lastV,X.minV,X.maxV,X.psum/(X.pcnt?X.pcnt:1)};
  for(int j=0;j<4;j++){t(14,61+24*j,names[j],GRAY);volts(140,61+24*j,v[j],j==1?YEL:FG);}
  row(4,L("DIPS >=3V","Провалы >=3В"),X.dips);
  row(5,L("RESTARTS","Повт.пуски"),X.restarts);
  row(6,L("SESSION MS","Сеанс, мс"),X.elapsed);
  if(S.markAt){t(14,229,L("LAST DROP V","Падение В"),GRAY);volts(140,229,S.lastHigh-S.lastLow,YEL);}
  t(14,253,L("AFTER FIRST 40-62 V","После первых 40-62 В"),BLUE);
 }else{
  t(14,61,L("SEC  FROM V  TO V   MS","Сек   До В  мин В   мс"),BLUE);
  for(int j=0;j<6&&j<X.dh;j++){
   volatile Dip *e=&X.sag[(X.di+6-j)%6];int y=87+j*24;
   num(14,y,e->time/1000,FG);volts(59,y,e->high,FG);volts(111,y,e->low,YEL);
   if(e->ms==~0u)t(164,y,"--",GRAY);else num(164,y,e->ms,FG);
  }
  if(!X.dh)t(14,103,L("NO DIPS","Нет провалов"),GREEN);
  t(14,242,L("LAST 6 / -- UNRESOLVED","Посл. 6 / -- нет возврата"),GRAY);
 }
}
