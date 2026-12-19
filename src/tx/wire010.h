static void clear_tests(void){
 X.tests=X.failed=0;for(int j=0;j<9;j++){X.fail[j]=0;X.base[j]=0;}
}
static void record_test(void){
 U bad=0;pins|=1;
 for(U i=0;i<9;i++){
  U v=map(i);if(!X.tests)X.base[i]=v;
  if((i<8?v!=i+1:v&&v!=9)||(X.kind==2&&X.base[i]!=v)){
   bad=1;if(X.fail[i]<65535)X.fail[i]++;
  }
 }
 if(bad){X.failed++;alarm();}
 if(++X.tests==65535)X.running=0;
 X.repeatAt=ticks;
}
static void wiggle(void){
 sheet(X.kind==2?L("Wiggle RX","КОНТАКТ RX"):L("Repeat RX","ПОВТОР RX"));ports(0);
 txt(145,21,X.running?"RUN":"STOP",X.running?GREEN:YEL,0);
 t(14,59,L("PIN   END    ERR    FIRST","ЖИЛА  КОН    ОШ     СТАРТ"),BLUE);
 for(U j=0;j<9;j++){
  int y=78+j*18;
  if(j==8)t(14,y,"S",FG);else num(14,y,j+1,FG);
  box(32,y+4,18,8,stripe(j));
  if(!X.tests)continue;
  U v=map(j),f=X.fail[j],c=f?YEL:GREEN;
  if(v&&v<=9)num(69,y,v,c);else t(69,y,v==11?"SC":v==10?"?":"X",j==8&&!v?GRAY:RED);
  num(114,y,f,c);
  v=X.base[j];if(v&&v<=9)num(184,y,v,FG);else t(184,y,v==11?"SC":v==10?"?":"X",GRAY);
 }
 t(14,242,L("ALL","ВСЕ"),GRAY);num(46,242,X.tests,FG);t(113,242,L("FAIL","СБОЙ"),GRAY);num(159,242,X.failed,X.failed?RED:FG);
 t(14,260,X.running?L("[M] Pause Hold [M] Reset","[M] ПАУЗА ДОЛГО [M] СБРОС"):L("[M] Run   Hold [M] Reset","[M] ПУСК ДОЛГО [M] СБРОС"),FG);
 foot(X.mute?L("[Up/Dn] Mode   [<>] Mute","[В/Н] РЕЖИМ [<>] БЕЗ ЗВ."):L("[Up/Dn] Mode  [<>] Sound","[В/Н] РЕЖИМ [<>] ЗВУК"));
}
