// RAM reclaimed from the former 0x2600-byte ADC ring. Ring now ends at 0x20002441.
typedef struct {U time,delay; H speed,prior;} LinkEvent;
// Only one tile owns the network session. The PHY task resets its view on entry.
typedef union {
 LinkEvent log[16];
 struct { H bins[60]; U at[9],sum[9]; } errors;
} LinkStore;
_Static_assert(sizeof(LinkStore)==192,"link workspace");
typedef struct {U time,ms; H high,low;} Dip;
typedef struct {
 U bt,firstTime,longest,shortest,lastDrop,rxDelta,when,dstart,psum,pcnt,started,elapsed,lastSample,repeatAt,nextDiag;
 H cached,bmax,bevents,phy,gig,bmsr,partner,local,ctrl,gctrl,eee,ours,prevRx,tdr;
 H fail[9],tests,failed,dips,restarts,minV,maxV,lastV;
 B fresh,bi,bn,wasLow,infoPage,kind,running,base[9],pattern,pause,lp,scroll,events,head,alert,target,mute,haveRx;
 B autoDiag,raw,sp,di,dh,pni,held,hasTime,ringIndex,history,firstValid,lastActive,ppi,beepLatch;
 H bat[64];
 LinkStore store;
 Dip sag[6];
 H dt[176],pre[120];
 U qstart,qtime,qtotal,qvalid,qclean,qbest,qpeak,qcross,qerr,qsignal,qdrops,qrx;
 H minute[60],history5[60];
 B qside,qprev,qreset,system,direct,retry;
 U bursts;
 B inBurst,scale,threshold,qmute,clipped;
 B ledLast,ledHold,ledOwner,ledFault,diagLed,ledResult;
 U grid[14],seed;
 H shape;
 B col,line,next,kind15,score,best,paused;
} Extra;
_Static_assert(sizeof(Extra)<=1536,"ring reserve");
_Static_assert(sizeof(State)==196,"layout");
#define QMODE (X.lp>=4)
#define X (*(volatile Extra*)0x20002444)
U ram_size(void){return sizeof(Extra);}
U gauge_mv(void){U v=F(0x7ba8)();X.cached=v;X.fresh=1;return v;}
static U checksum(U n){
 U x=0x5d;for(int j=0;j<20;j++){x=(x<<1)^(((x>>7)^(n>>j))&1?7:0);x&=255;}return x;
}
// The native renderer stays in English. Its former language slot is only
// repurposed in the on-flash copy when a best score exists. Still 51 words.
void pack_settings(B *dst,B *src,U n){
 F(0x17b8)(dst,src,n); if(n!=200)return;
 U v=S.ru|(S.t568a<<1)|((S.nvp?S.nvp-50:19)<<2)|(S.zero<<8)|(S.alt<<13)|(X.mute<<16)|(X.target<<17);
 // Tags A (legacy default), C and F differ in at least two bits.
 v|=X.qmute<<19;
 U tag=X.threshold==1?12:X.threshold==2?15:10;
 U best=X.best;
 if(best){dst[165]=best;tag=X.threshold==1?5:X.threshold==2?9:3;}
 W(dst+200)=(tag<<28)|((checksum(v)^best)<<20)|v;
}
void read_settings(B *dst,B *src,U n){
 F(0x17b8)(dst,src,n);if(n!=200)return;
 U x=W(src+200),v=x&0xfffff;
 U tag=x>>28,best=0;
 dst[165]=1;
 if(tag==3||tag==5||tag==9){
  best=src[165];if(!best)return;
  tag=tag==5?12:tag==9?15:10;
 }
 if((tag!=10&&tag!=12&&tag!=15)||((x>>20)&255)!=(checksum(v)^best)||((v>>2)&63)>49||((v>>8)&31)>20||((v>>13)&7)>5||((v>>17)&3)>2)return;
 X.best=best;S.ru=v&1;S.t568a=(v>>1)&1;S.nvp=50+((v>>2)&63);S.zero=(v>>8)&31;S.alt=(v>>13)&7;
 X.qmute=v>>19;X.threshold=tag==12?1:tag==15?2:0;
 X.mute=(v>>16)&1;X.target=(v>>17)&3;S.known=100;
}
U tdr_status(U reg,H *p){U v=F(0xfe40)(reg,p);if(!(v&0x8000))X.tdr=v;return v;}
static void alarm(void){if(!X.mute)F(0x8998)(2);}
