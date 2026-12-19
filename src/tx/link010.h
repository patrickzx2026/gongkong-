static int below(void){return X.target&&S.speed<(X.target==1?100:1000);}
static void link_event(U now,U speed,U delay){
 volatile LinkEvent *e=&X.log[X.head];
 e->time=now-S.start;e->delay=delay;e->speed=speed;e->prior=S.speed;
 X.head=(X.head+1)&15;if(X.events<16)X.events++;
}
static U mmd7(U reg){
 F(0xee64)(13,7);F(0xee64)(14,reg);F(0xee64)(13,0x4007);return mdio(14);
}
static void read_phy(int raised){
 U a=mdio(10);X.gig=a;
 if(S.speed==1000&&a!=65535)S.idle=sat(S.idle,a&255);
 U v=mdio(21);S.rx=v;
 if(X.haveRx&&v>=X.prevRx)X.rxDelta=sat(X.rxDelta,v-X.prevRx);
 X.prevRx=v;X.haveRx=1;
 if(raised||X.lp==3||X.lp==2){
  X.bmsr=mdio(1); X.ctrl=mdio(0); X.partner=mdio(5);X.local=mdio(4);X.gctrl=mdio(9);
  if(raised||X.eee==65535||!(X.bmsr&32)){
   X.eee=X.ours=65535;
   if(X.bmsr!=65535&&(X.bmsr&32)&&(X.ctrl&4096)){
    U prior=mdio(13);
    if(prior!=65535){X.ours=mmd7(60);X.eee=mmd7(61);F(0xee64)(13,prior);}
   }
  }
 }
}
static void word(int j,const char *label,const char *v,U col){
 t(14,61+24*j,label,GRAY);t(131,61+24*j,v,col);
}
static const char *onoff(U v){return v?L("YES","ДА"):L("NO","НЕТ");}
static const char *caps(U v){return ((const char*[]){"--","HD","FD","HD+FD"})[v&3];}
static const char *eee(U v){return v==65535?"?":((const char*[]){"--","100","1000","100+1000"})[(v>>1)&3];}
static void link_page(int redraw){
 U a=X.phy,b=X.gig,p=X.lp,an=X.bmsr!=65535&&(X.bmsr&32)&&X.ctrl!=65535&&(X.ctrl&4096);
 if(redraw){sheet(L("Monitor","МОНИТОР"));ports(1);txt(145,22,((const char*[]){"1/6","2/6","3/6","4/6","5/6"})[p],GRAY,0);}
 else box(12,59,211,213,BG);
 if(p==1){
  t(14,61,L("SEC    EVENT      WAIT MS","СЕК    СОБЫТИЕ    ЖДУ МС"),BLUE);
  for(int j=0;j<8&&j+X.scroll<X.events;j++){
   volatile LinkEvent *e=&X.log[(X.head+15-X.scroll-j)&15];int y=85+24*j;
   num(14,y,e->time/1000,FG);
   if(!e->speed)t(75,y,"DOWN",RED);
   else{t(75,y,e->delay?"UP":"<>",GREEN);num(99,y,e->speed,e->speed<e->prior?YEL:GREEN);num(158,y,e->delay,FG);}
  }
  foot(L("[<>] Page    [Up/Dn] Log","[<>] ВИД   [В/Н] ЖУРНАЛ"));
 }else if(p==4){
  U total=ticks-X.firstTime,down=sat(S.down,S.first&&!S.linked?ticks-S.edge:0);
  row(0,L("MIN WAIT MS","МИН ОЖИД МС"),X.shortest);row(1,L("MAX WAIT MS","МАКС ОЖИД МС"),X.longest);
  t(14,109,L("UPTIME %","СВЯЗЬ %"),GRAY);
  if(S.first&&total&&total>=down){U div=total/1000000+1;val(139,109,((total-down)/div)*1000/(total/div),1,GREEN);}
  else t(139,109,"--",GRAY);
  row(3,L("DROPS","ОБРЫВЫ"),S.drops);
  row(4,L("DOWN MS","ПРОСТОЙ МС"),down);
  word(5,L("TARGET MBPS","ЦЕЛЬ МБИТ/С"),X.target==2?"1000":X.target?"100":"AUTO",below()?YEL:GREEN);
  word(6,L("ALERT","СИГНАЛ"),onoff(!X.mute),FG);
  t(14,236,L("[Up/Dn] Target  [M] Sound","[В/Н] ЦЕЛЬ [M] ЗВУК"),BLUE);
  foot(L("[<>] Page   [Power] Back","[<>] ВИД   [Power] НАЗАД"));
 }else{
  foot(L("[<>] Page   [Power] Back","[<>] ВИД   [Power] НАЗАД"));
  if(!S.linked||S.live!=2||S.id!=0x11a){t(14,100,L("NO VALID PHY LINK","НЕТ ДАННЫХ PHY"),YEL);return;}
  if(p==2){
   word(0,L("DUPLEX","ДУПЛЕКС"),a&8192?"FULL":"HALF",GREEN);
   word(1,L("CROSSOVER","ЛИНИЯ"),a&64?"MDIX":"MDI",FG);
   word(2,L("POLARITY","ПОЛЯРНОСТЬ"),a&2?"REVERSE":"NORMAL",a&2?YEL:FG);
   word(3,L("DOWNGRADE","СНИЖЕНИЕ"),onoff(a&32),a&32?YEL:FG);
   word(4,"PAUSE",((const char*[]){"--","RX","TX","TX + RX"})[(a>>2)&3],FG);
   if(S.speed==1000&&b!=65535){
    word(5,L("CLOCK","ТАКТ"),b&32768?"FAULT":b&16384?"MASTER":"SLAVE",FG);
    word(6,"RX SELF/PEER",((const char*[]){"- / -","- / OK","OK / -","OK / OK"})[(b>>12)&3],FG);
   }
   row(7,"RX ER +",X.rxDelta);t(14,253,"MII 11 / 0A",GRAY);hex4(131,253,a);hex4(176,253,b);
  }else{
   word(0,"AUTO NEG",X.ctrl==65535||X.bmsr==65535?"?":!(X.ctrl&4096)?"OFF":an?"DONE":"WAIT",an?GREEN:YEL);
   t(14,87,L("MBPS   LOCAL     PEER","МБИТ   СВОЙ      ПОРТ"),BLUE);
   for(int j=0;j<3;j++){
    int y=114+j*25;num(14,y,j==0?10:j==1?100:1000,FG);
    U l=j==2?X.gctrl:X.local,r=j==2?b:X.partner;
    t(70,y,l==65535?"?":caps(l>>(j==2?8:5+j*2)),FG);
    // The vendor table and standard MII disagree on the order of gigabit
    // partner duplex bits. Report the union, with resolved duplex on page 3.
    t(150,y,!an||r==65535?"?":j==2?onoff(r&0xc00):caps(r>>(5+j*2)),YEL);
   }
   word(6,"EEE LOCAL",eee(X.ours),FG);word(7,"EEE PEER",an?eee(X.eee):"?",YEL);
   t(14,253,L("ADVERTISED MODES","ЗАЯВЛЕННЫЕ РЕЖИМЫ"),BLUE);
  }
 }
}
