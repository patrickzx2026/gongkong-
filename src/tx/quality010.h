// 0x0A is read-clear. Only net_tick reads it. All three views use the same sample.
#define ERRORS X.store.errors
static U threshold(void){return X.threshold==1?20:X.threshold==2?1:5;}
static void qreset(U now){
 for(int i=0;i<60;i++)X.minute[i]=X.history5[i]=ERRORS.bins[i]=65535;
 X.qstart=X.qtime=now;X.qtotal=X.qvalid=X.qclean=X.qbest=X.qpeak=X.qcross=X.qprev=0;
 X.qside=X.qerr=0;X.qsignal=now-5000;X.qdrops=S.drops;X.qrx=X.rxDelta;
 X.bursts=X.inBurst=X.clipped=X.alert=X.scroll=X.qreset=0;
}
static void bucket(volatile H *h,U prev,U pos,int valid,U inc){
 U n=pos-prev;if(n>60)n=60;
 for(U i=0;i<n;i++)h[(pos-i)%60]=65535;
 if(valid){
  volatile H *v=h+pos%60;
  U total=(*v==65535?0:*v)+inc;
  *v=total>65534?65534:total;
 }
}
static void quality(U now,int ok,U inc){
 U sec=(now-X.qstart)/1000,prior=(X.qtime-X.qstart)/1000,dt=now-X.qtime;
 bucket(X.minute,prior,sec,ok,inc);
 bucket(X.history5,prior/5,sec/5,ok,inc);
 bucket(ERRORS.bins,prior/15,sec/15,ok,inc);
 X.qtime=now;
 if(!ok){X.qclean=X.qprev=X.inBurst=0;return;}
 if(!X.qprev||dt>1500){X.qclean=X.inBurst=0;dt=0;}
 U side=1+((X.phy>>6)&1);
 if(X.qside&&X.qside!=side)X.qcross++;
 X.qside=side;X.qprev=1;
 X.qvalid=sat(X.qvalid,dt);X.qtotal=sat(X.qtotal,inc);
 if(inc>X.qpeak)X.qpeak=inc;
 if(inc){
  if(inc==255)X.clipped=1;
  if(!X.inBurst){
   U pos=X.bursts%9;
   ERRORS.at[pos]=sec;ERRORS.sum[pos]=0;X.bursts++;X.inBurst=1;
  }
  volatile U *v=&ERRORS.sum[(X.bursts-1)%9];*v=sat(*v,inc);
  X.qerr=now;X.qclean=0;
  if(inc>=threshold()&&now-X.qsignal>=5000){X.qsignal=now;X.alert=1;}
 }else{
  X.inBurst=0;X.qclean=sat(X.qclean,dt);
  if(X.qclean>X.qbest)X.qbest=X.qclean;
 }
}
static void qview(void){
 U sec=(X.qtime-X.qstart)/1000;
 if(X.lp==7){
  t(14,61,"MII 11 / 0A",GRAY);
  if(S.id==0x11a&&S.live==2){
   hex4(131,61,X.phy);
   if(S.linked)hex4(176,61,X.gig);
  }
  t(14,84,"RX ER 15",GRAY);
  if(S.id==0x11a&&S.live==2&&S.linked)hex4(131,84,S.rx);
  row(2,L("Drops","Обрывы"),S.drops-X.qdrops);
  row(3,L("Bursts","Серии"),X.bursts);
  t(14,157,L("Start, s       IDLE","Старт, с       IDLE"),BLUE);
  for(U j=0;j<4;j++){
   U k=j+X.scroll,n=X.bursts;if(k>=n||k>=9)break;
   int y=180+23*j;U idx=(n-1-k)%9;
   num(14,y,ERRORS.at[idx],FG);num(135,y,ERRORS.sum[idx],YEL);
  }
  return;
 }
 const char *status=S.live==3?"MDIO ?":!S.linked?L("No link","Нет линка"):S.id!=0x11a?"PHY ?":X.qprev?"IDLE  1G":S.speed==100?"100 Mbps":S.speed==10?"10 Mbps":"0A ?";
 t(14,61,status,X.qprev?GREEN:YEL);
 if(X.lp==5){
  U step=X.scale==1?15:X.scale==2?1:5;
  volatile H *h=step==1?X.minute:step==5?X.history5:ERRORS.bins;
  U peak=1,sum=0;
  for(int j=0;j<60;j++){
   U v=h[j];if(v!=65535&&v>peak)peak=v;
   if(X.minute[j]!=65535)sum+=X.minute[j];
  }
  t(112,61,step==1?"1 MIN / 1S":step==5?"5 MIN / 5S":"15 MIN / 15S",FG);
  box(18,193,185,1,BORDER);
  for(int j=0;j<60;j++){
   U v=h[(sec/step+j+1)%60];
   if(v==65535)continue;
   int height=v?2+102*v/peak:2;
   box(19+3*j,193-height,2,height,v?YEL:GREEN);
  }
  if(!X.qprev&&!X.qvalid&&!X.qtotal)t(17,130,L("WAIT FOR 1000 MBPS","Жду линк 1000 Мбит/с"),YEL);
  if(!X.qprev&&!sum)t(14,205,"IDLE / 60s      --",GRAY);else row(6,"IDLE / 60s",sum);
  row(7,L("Peak / poll","Пик / опрос"),X.qpeak);
  row(8,L("Session, s","Сеанс, с"),sec);
  return;
 }
 t(109,61,X.qmute?L("[M] Sound OFF","[M] Звук выкл"):L("[M] Sound ON","[M] Звук вкл"),BLUE);
 U ms=X.qvalid,total=X.qtotal;
 if(!X.qprev&&!X.qtotal&&!ms)t(14,85,"IDLE            --",GRAY);else row(1,X.clipped?"IDLE >=":"IDLE",total);
 t(14,109,L("IDLE / min","IDLE / мин"),GRAY);
 if(ms>=1000){U div=total/7000+1,den=ms/div;if(den)val(139,109,((total/div)*600000+den/2)/den,1,FG);}
 else t(139,109,"--",GRAY);
 t(14,133,L("Last error, s","Посл.ошибка, с"),GRAY);
 if(total)num(139,133,(X.qtime-X.qerr)/1000,FG);else t(139,133,"--",GRAY);
 if(X.qprev)row(4,L("Clean, s","Без ошибок, с"),X.qclean/1000);else t(14,157,L("Clean, s        --","Без ошибок      --"),GRAY);
 row(5,L("Best, s","Рекорд, с"),X.qbest/1000);
 if(S.id!=0x11a||!X.haveRx)t(14,205,"RX ER +         --",GRAY);else row(6,S.rx==65535?"RX ER + SAT":"RX ER +",X.rxDelta-X.qrx);
 row(7,L("Alert / poll","Порог / опрос"),threshold());
 t(14,253,L("Hold [M] Reset quality","Долго [M] Сброс данных"),GRAY);
}
