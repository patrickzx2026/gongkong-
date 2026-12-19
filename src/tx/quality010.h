// Single writer: the network task. One read-clear sample per existing monitor poll.
static void qreset(U now){
 for(int i=0;i<60;i++){X.minute[i]=0;X.history5[i]=65535;}
 X.qstart=X.qtime=now;X.qtotal=X.qvalid=X.qclean=X.qbest=X.qpeak=X.qcross=X.qprev=0;
 X.qside=X.qerr=0;X.qsignal=now-5000;X.qdrops=S.drops;X.qrx=X.rxDelta;X.qreset=0;
}
static void quality(U now,int ok,U inc){
 U sec=(now-X.qstart)/1000,prior=(X.qtime-X.qstart)/1000,dt=now-X.qtime;
 for(U i=prior; i<sec&&i-prior<60;i++)X.minute[(i+1)%60]=0;
 for(U i=prior/5; i<sec/5&&i-prior/5<60;i++)X.history5[(i+1)%60]=65535;
 X.qtime=now;
 if(!ok){X.qclean=0;X.qprev=0;return;}
 if(!X.qprev||dt>1500){X.qclean=0;dt=0;}
 U side=1+((X.phy>>6)&1);
 if(X.qside&&X.qside!=side)X.qcross++;
 X.qside=side;X.qprev=1;
 X.qvalid=sat(X.qvalid,dt);X.qtotal=sat(X.qtotal,inc);
 if(inc>X.qpeak)X.qpeak=inc;
 X.minute[sec%60]+=inc;
 volatile H *bar=&X.history5[(sec/5)%60];
 *bar=(*bar==65535?0:*bar)+inc;
 if(inc){
  X.qerr=now;X.qclean=0;
  if(inc>=5&&now-X.qsignal>=5000){X.qsignal=now;X.alert=1;}
 }else{
  X.qclean=sat(X.qclean,dt);
  if(X.qclean>X.qbest)X.qbest=X.qclean;
 }
}
static void qview(int redraw){
 if(redraw){sheet(L("Link Quality","КАЧЕСТВО"));ports(1);txt(145,22,"6/6",GRAY,0);}
 else box(12,58,212,220,BG);
 if(S.live==4){t(14,86,L("STARTING...","ЗАПУСК..."),GRAY);return;}
 U sec=(X.qtime-X.qstart)/1000,peak=1,sum=0;
 for(int i=0;i<60;i++){
  sum+=X.minute[i];U v=X.history5[i];if(v!=65535&&v>peak)peak=v;
 }
 t(14,60,X.qprev?"IDLE  1G":L("NO 1G","НЕТ 1G"),X.qprev?GREEN:YEL);
 t(114,60,L("5 MIN / 5S","5 МИН / 5С"),GRAY);
 for(int j=0;j<60;j++){
  U v=X.history5[(sec/5+j+1)%60];
  if(v!=65535){int h=v?2+v*34/peak:1;box(15+j*3,115-h,2,h,v?YEL:GREEN);}
 }
 if(!X.qprev&&!X.qvalid&&!X.qtotal)t(17,89,L("WAIT FOR 1000 MBPS","ЖДУ ЛИНК 1000 МБИТ/С"),YEL);
 t(14,119,"IDLE",GRAY);num(61,119,X.qtotal,FG);
 t(130,119,"60s",GRAY);num(166,119,sum,YEL);
 t(14,139,L("/MIN","/МИН"),GRAY);
 U ms=X.qvalid,total=X.qtotal;
 if(ms>=1000){U div=total/7000+1,den=ms/div;if(den)val(61,139,((total/div)*600000+den/2)/den,1,FG);}
 else t(61,139,"--",GRAY);
 t(130,139,L("PEAK","ПИК"),GRAY);num(173,139,X.qpeak,FG);
 t(14,159,L("AGO S","ПРОШЛО"),GRAY);
 if(total)num(70,159,(X.qtime-X.qerr)/1000,FG);else t(70,159,"--",GRAY);
 t(130,159,L("BEST","МАКС"),GRAY);num(170,159,X.qbest/1000,GREEN);
 t(14,179,"RX +",GRAY);num(61,179,X.rxDelta-X.qrx,FG);
 t(130,179,L("DROPS","СБОИ"),GRAY);num(178,179,S.drops-X.qdrops,FG);
 t(14,199,"MDI/X",GRAY);num(70,199,X.qcross,FG);
 t(130,199,L("TIME","СЕК"),GRAY);num(173,199,sec,FG);
 t(14,224,X.mute?L("[M] Sound OFF","[M] ЗВУК ВЫКЛ"):L("[M] Sound ON","[M] ЗВУК ВКЛ"),BLUE);
 t(14,249,L("Hold [M] Reset quality","ДОЛГО [M] СБРОС ДАННЫХ"),GRAY);
 foot(L("[<>] Page   [Power] Back","[<>] ВИД   [Power] НАЗАД"));
}
