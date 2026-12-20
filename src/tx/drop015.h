// Private UI state. Updates are serialized in the GUI task.
static const H pieces[]={3,7,11,15,23,58,79,31,27,19};
static const H colors[]={0x0000,0xfd20,0x4ea8,0x353f,0xf96d,0x9bdf};
static U pick(void){
 X.seed=X.seed*1664525u+1013904223u;
 return (X.seed>>16)%10;
}
U fits(H shape,int x,int y){
 for(U i=0;i<9;i++)if(shape&(1u<<i)){
  int xx=x+(int)(i%3),yy=y+(int)(i/3);
  if((U)xx>=8||(U)yy>=14||((X.grid[yy]>>(4*xx))&15))return 0;
 }
 return 1;
}
static void spawn(void){
 X.kind15=X.next;X.next=pick();X.shape=pieces[X.kind15];
 X.col=2;X.line=0;
 if(!fits(X.shape,2,0))X.paused=2;
}
void settle(void){
 for(int i=0;i<9;i++)if(X.shape&(1u<<i))
  X.grid[X.line+i/3]|=(1u+X.kind15%5)<<(4*(X.col+i%3));
 int to=14;
 for(int y=13;y>=0;y--){
  U v=X.grid[y],occupied=v|(v>>1)|(v>>2);
  if((occupied&0x11111111)==0x11111111){
   if(X.score<255)X.score++;
   if(X.score>X.best)X.best=X.score;
  }else X.grid[--to]=v;
 }
 while(to)X.grid[--to]=0;
 spawn();if(X.score==255)X.paused=3;
}
static void part(int x,int y,U color){
 box(x,y,15,14,color);
 if(color){box(x+1,y+1,13,1,FG);box(x+2,y+5,11,7,PANEL);for(int i=0;i<4;i++)box(x+4+i*2,y+6,1,4,0xff69);}
}
static void board(void){
 U shape=X.shape,col=1+X.kind15%5;
 int end=X.line;
 while(fits(shape,X.col,end+1))end++;
 for(int j=0;j<14;j++){
  U row=X.grid[j];
  for(int i=0;i<8;i++){
   U v=row&15;row>>=4;
   int x=14+i*16,y=63+j*15;
   int dx=i-X.col,dy=j-X.line;
   if(!X.paused&&(U)dx<3&&(U)dy<3&&(shape&(1u<<(dy*3+dx))))v=col;
   part(x,y,colors[v]);
   dy=j-end;
   if(!X.paused&&!v&&(U)dx<3&&(U)dy<3&&(shape&(1u<<(dy*3+dx))))
    box(x+1,y+11,13,2,colors[col]);
  }
 }
 box(144,60,78,217,BG);
 t(153,63,L("Next","Далее"),GRAY);
 for(int j=0;j<9;j++)if(pieces[X.next]&(1u<<j))
  part(157+16*(j%3),85+15*(j/3),colors[1+X.next%5]);
 t(153,139,L("Lines","Ряды"),GRAY);num(153,159,X.score,BLUE);
 t(153,186,L("Best","Рекорд"),GRAY);num(153,206,X.best,YEL);
 t(153,235,"[M]",GRAY);
 t(153,254,X.paused>1?L("Restart","Заново"):X.paused?L("Resume","Дальше"):L("Pause","Пауза"),GREEN);
 if(X.paused){
  panel(17,140,120,40,BG,BORDER);
  t(28,152,X.paused==1?L("Paused","Пауза"):X.paused==2?L("Grid full","Поле полно"):L("All clear","Победа"),YEL);
 }
}
static void play(int k){
 if(k==-1||(k==4&&X.paused>=2)){
  for(int j=0;j<14;j++)X.grid[j]=0;
  X.score=X.paused=0;X.seed=ticks^X.seed;X.next=pick();spawn();
  sheet("Wire Drop");
  foot(L("[Up] Turn  [Down] Drop","[В] Поворот  [Н] Сброс"));
 }else if(k==4&&X.paused<2)X.paused^=1;
 else if(X.paused)return;
 else if(k==1||k==5){
  int x=X.col+(k==1?1:-1);
  if(fits(X.shape,x,X.line))X.col=x;
 }else if(k==3){
  U n=0;
  for(int j=0;j<9;j++)if(X.shape&(1u<<j))n|=1u<<(3*(j%3)+2-j/3);
  while(n&&!(n&73))n>>=1;
  while(n&&!(n&7))n>>=3;
  for(int j=0;j<4;j++){
   int x=X.col+((int[]){0,-1,1,-2})[j];
   if(fits(n,x,X.line)){X.shape=n;X.col=x;break;}
  }
 }else if(k==2||k==6){
  if(k==2)while(fits(X.shape,X.col,X.line+1))X.line++;
  if(!fits(X.shape,X.col,X.line+1))settle();
  else X.line++;
 }else return;
 board();
}
