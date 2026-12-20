static void diag_led(void){
 H med[4];
 for(int j=0;j<4;j++){
  H a[4];
  for(int n=0;n<4;n++){
   H v=S.series[n][j];if(!v||v==65535){X.diagLed=1;return;}
   insert(a,n,v);
  }
  if(adjust(a[3])-adjust(a[0])>50){X.diagLed=1;return;}
  insert(med,j,adjust(median(a,4)));
 }
 U mid=median(med,4);
 U d=mid-med[0];if(med[3]-mid>d)d=med[3]-mid;
 X.diagLed=d>200&&d*10>mid?1:2;
}
static void launch_diag(void){S.stamp=ticks;S.runs=0;S.armed=1;S.ref=0;X.tdr=65535;event(0);}
static void tdr_page(void){
 sheet(L("Pair spread","Разброс пар"));ports(1);
 t(14,61,"EXT 84 RAW",GRAY);if(X.tdr!=65535&&S.runs)hex4(154,61,X.tdr);else t(154,61,"----",GRAY);
 H pairs[4]={0};H tmp[4];int ok=0;
 for(int j=0;j<4;j++){
  H v[4];int n=0;for(U i=0;i<S.runs&&i<4;i++){H r=S.series[i][j];if(r&&r!=65535)insert(v,n++,r);}
  if(n>=3){pairs[j]=adjust(median(v,n));if(pairs[j])insert(tmp,ok++,pairs[j]);}
 }
 U mid=ok?median(tmp,ok):0;
 t(14,86,L("PAIR   MED M    DELTA M","Пара   Мед м    Разн м"),BLUE);
 for(int j=0;j<4;j++){
  int y=110+23*j; t(14,y,pair(j),FG);
  if(!pairs[j]){t(74,y,"--",GRAY);continue;}
  val(70,y,pairs[j],2,FG);
  if(ok>=3){
   int v=pairs[j]-mid,dist=v<0?-v:v;U c=dist>200&&dist*10>(int)mid?YEL:FG;
   t(139,y,v<0?"-":"+",c);val(148,y,dist,2,c);
  }
 }
 if(ok>=3){t(14,207,L("MAX-MIN M","Размах м"),GRAY);val(144,207,tmp[ok-1]-tmp[0],2,YEL);}
 t(14,232,L("DELTA VS PAIR MEDIAN","Разн. с медианой пар"),GRAY);
 t(14,255,X.autoDiag?L("Loop [M] Stop","Цикл [M] Стоп"):L("[M] Run   [Up] Loop","[M] Тест [ВВЕРХ] Цикл"),GREEN);
 foot(L("[Down] View [Power] Back","[ВНИЗ] Вид [Power] Назад"));
}
