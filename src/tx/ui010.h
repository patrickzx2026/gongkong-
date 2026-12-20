static void hex4(int x,int y,U v){
 char b[5];b[4]=0;for(int i=3;i>=0;i--){b[i]="0123456789ABCDEF"[v&15];v>>=4;}
 t(x,y,b,FG);
}
static void battery_graph(void){
 sheet(L("Battery  2/2","АКБ  2/2"));
 U v=S.batSeen?S.latestMV:F(0x7ba8)();
 t(15,61,L("NOW MV","Сейчас мВ"),GRAY);num(113,61,v,GREEN);num(164,61,S.gaugeInit?S.gauge:0,FG);t(192,61,"%",FG);
 t(15,84,L("MIN / MAX","Мин / макс"),GRAY);
 if(S.batSeen){num(113,84,S.minMV,FG);num(166,84,X.bmax,FG);}
 t(15,107,L("SPAN MV","Размах мВ"),GRAY);num(113,107,X.bmax-S.minMV,YEL);
 for(int j=0;j<3;j++){val(15,131+j*35,42-j*6,1,GRAY);box(46,138+j*35,169,1,BORDER);}
 int prev=0;
 for(int i=0;i<X.bn;i++){
  int y=208-clamp(((int)X.bat[(64+X.bi-X.bn+i)%64]-3000)*70/1200,0,70);
  if(!i)prev=y;
  box(46+i*168/64,y<prev?y:prev,3,1+(prev<y?y-prev:prev-y),y>199?RED:GREEN);prev=y;
 }
 t(15,214,L("LOW / CANCEL","Низк / отмен"),GRAY);num(123,214,X.bevents,FG);num(176,214,S.cancelled,FG);
 t(15,237,L("UPTIME S","Работа с"),GRAY);num(123,237,ticks/1000,FG);
 t(15,257,L("64 POINTS / >=5S","64 Точки / >=5с"),BLUE);
 foot(L("[<>] Info     [M] Update","[<>] Инфо [M] Обновить"));
}
