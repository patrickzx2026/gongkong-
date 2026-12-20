static int below(void){return X.target&&S.speed<(X.target==1?100:1000);}
static void link_event(U now,U speed,U delay){
 volatile LinkEvent *e=&X.store.log[X.head];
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
 if(raised||X.lp==6||X.lp==2){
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
 t(14,61+24*j,label,GRAY);t(X.lp?131:145,61+24*j,v,col);
}
static const char *onoff(U v){return v?L("Yes","Да"):L("No","Нет");}
static const char *caps(U v){return ((const char*[]){"--","HD","FD","HD+FD"})[v&3];}
static const char *eee(U v){return v==65535?"?":((const char*[]){"--","100","1000","100+1000"})[(v>>1)&3];}
static void uptime(int j){
 U total=ticks-X.firstTime,down=sat(S.down,S.first&&!S.linked?ticks-S.edge:0);
  t(14,61+24*j,L("Uptime, %","Связь, %"),GRAY);
  if(S.first&&total&&total>=down){U div=total/1000000+1;val(X.lp?139:145,61+24*j,((total-down)/div)*1000/(total/div),1,GREEN);}
  else t(X.lp?139:145,61+24*j,"--",GRAY);
}
static void link_page(void){
 U a=X.phy,b=X.gig,p=X.lp,an=X.bmsr!=65535&&(X.bmsr&32)&&X.ctrl!=65535&&(X.ctrl&4096);
 if(p==1){
  t(14,61,L("SEC    EVENT      WAIT MS","Сек    Событие    Жду мс"),BLUE);
  for(int j=0;j<8&&j+X.scroll<X.events;j++){
   volatile LinkEvent *e=&X.store.log[(X.head+15-X.scroll-j)&15];int y=85+24*j;
   num(14,y,e->time/1000,FG);
   if(!e->speed)t(75,y,"DOWN",RED);
   else{t(75,y,e->delay?"UP":"<>",GREEN);num(99,y,e->speed,e->speed<e->prior?YEL:GREEN);num(158,y,e->delay,FG);}
  }
 }else if(p==3){
  U down=sat(S.down,S.first&&!S.linked?ticks-S.edge:0);
  row(0,L("Min wait, ms","Мин. ожид., мс"),X.shortest);row(1,L("Max wait, ms","Макс. ожид., мс"),X.longest);
  uptime(2);
  row(3,L("Drops","Обрывы"),S.drops);
  row(4,L("Downtime, ms","Простой, мс"),down);
  word(5,L("Target Mbps","Цель Мбит/с"),X.target==2?"1000":X.target?"100":"AUTO",below()?YEL:GREEN);
  word(6,L("Alert","Сигнал"),onoff(!X.mute),FG);
  t(14,236,L("[Up/Dn] Target  [M] Sound","[В/Н] Цель [M] Звук"),BLUE);
 }else{
  if(!S.linked||S.live!=2||S.id!=0x11a){t(14,100,L("No valid PHY link","Нет данных PHY"),YEL);return;}
  if(p==6){
   word(0,L("Duplex","Дуплекс"),a&8192?L("Full","Полный"):L("Half","Полу"),GREEN);
   word(1,L("Crossover","Линия"),a&64?"MDIX":"MDI",FG);
   word(2,L("Polarity","Полярность"),a&2?L("Reverse","Обратная"):L("Normal","Прямая"),a&2?YEL:FG);
   word(3,L("Downgrade","Снижение"),onoff(a&32),a&32?YEL:FG);
   row(4,L("Mbps","Мбит/с"),S.speed);
   if(S.speed==1000&&b!=65535){
    word(5,L("Clock","Такт"),b&32768?L("Fault","Сбой"):!an?"--":b&16384?L("Master","Ведущий"):L("Slave","Ведомый"),FG);
    word(6,L("RX self/peer","RX свой/порт"),((const char*[]){"ERR / ERR","ERR / OK","OK / ERR","OK / OK"})[(b>>12)&3],FG);
   }
   else word(6,L("RX self/peer","RX свой/порт"),"--",GRAY);
   row(7,"MDI/X +",X.qcross);row(8,L("Drops","Обрывы"),S.drops-X.qdrops);
  }else{
   word(0,L("Auto neg","Согласование"),X.ctrl==65535||X.bmsr==65535?"?":!(X.ctrl&4096)?L("Off","Выкл"):an?L("Done","Готово"):L("Wait","Жду"),an?GREEN:YEL);
   t(14,87,L("MBPS   LOCAL     PEER","Мбит   Свой      Порт"),BLUE);
   for(int j=0;j<3;j++){
    int y=114+j*25;num(14,y,j==0?10:j==1?100:1000,FG);
    U l=j==2?X.gctrl:X.local,r=j==2?b:X.partner;
    t(70,y,l==65535?"?":caps(l>>(j==2?8:5+j*2)),FG);
    // The vendor table and standard MII disagree on the order of gigabit
    // partner duplex bits. Report the union, with resolved duplex on the connection page.
    t(150,y,!an||r==65535?"?":j==2?onoff(r&0xc00):caps(r>>(5+j*2)),YEL);
   }
   word(5,L("Pause","Пауза"),((const char*[]){"--","RX","TX","TX + RX"})[(a>>2)&3],FG);
   word(6,L("EEE local","EEE свой"),eee(X.ours),FG);word(7,L("EEE peer","EEE порт"),an?eee(X.eee):"?",YEL);
   t(14,253,L("Advertised modes","Заявленные режимы"),BLUE);
  }
 }
}
