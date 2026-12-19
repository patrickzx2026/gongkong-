// RAM reclaimed from the former 0x2600-byte ADC ring. Ring now ends at 0x20002441.
typedef struct {U time,delay; H speed,prior;} LinkEvent;
typedef struct {U time,ms; H high,low;} Dip;
typedef struct {
 U bt,firstTime,longest,shortest,lastDrop,rxDelta,when,dstart,psum,pcnt,started,elapsed,lastSample,repeatAt,nextDiag;
 H cached,bmax,bevents,phy,gig,bmsr,partner,local,ctrl,gctrl,eee,ours,prevRx,tdr;
 H fail[9],tests,failed,dips,restarts,minV,maxV,lastV;
 B fresh,bi,bn,wasLow,infoPage,kind,running,base[9],pattern,pause,lp,scroll,events,head,alert,target,mute,haveRx;
 B autoDiag,raw,sp,di,dh,pni,held,hasTime,ringIndex,history,firstValid,lastActive,ppi,beepLatch;
 H bat[64];
 LinkEvent log[16];
 Dip sag[6];
 H dt[176],pre[120];
 U qstart,qtime,qtotal,qvalid,qclean,qbest,qpeak,qcross,qerr,qsignal,qdrops,qrx;
 H minute[60],history5[60];
 B qside,qprev,qreset,system,direct,retry;
} Extra;
_Static_assert(sizeof(Extra)<=1536,"ring reserve");
_Static_assert(sizeof(State)==196,"layout");
#define X (*(volatile Extra*)0x20002444)
U ram_size(void){return sizeof(Extra);}
U gauge_mv(void){U v=F(0x7ba8)();X.cached=v;X.fresh=1;return v;}
static U checksum(U n){
 U x=0x5d;for(int j=0;j<20;j++){x=(x<<1)^(((x>>7)^(n>>j))&1?7:0);x&=255;}return x;
}
// Preserve all 200 settings bytes and the original 51-word transaction.
void pack_settings(B *dst,B *src,U n){
 F(0x17b8)(dst,src,n); if(n!=200)return;
 U v=S.ru|(S.t568a<<1)|((S.nvp?S.nvp-50:19)<<2)|(S.zero<<8)|(S.alt<<13)|(X.mute<<16)|(X.target<<17);
 W(dst+200)=0xa0000000u|(checksum(v)<<20)|v;
}
void read_settings(B *dst,B *src,U n){
 F(0x17b8)(dst,src,n);if(n!=200)return;
 U x=W(src+200),v=x&0xfffff;
 if(x>>28!=10||((x>>20)&255)!=checksum(v)||(v>>19)||((v>>2)&63)>49||((v>>8)&31)>20||((v>>13)&7)>5||((v>>17)&3)>2)return;
 S.ru=v&1;S.t568a=(v>>1)&1;S.nvp=50+((v>>2)&63);S.zero=(v>>8)&31;S.alt=(v>>13)&7;
 X.mute=(v>>16)&1;X.target=(v>>17)&3;S.known=100;
}
U tdr_status(U reg,H *p){U v=F(0xfe40)(reg,p);if(!(v&0x8000))X.tdr=v;return v;}
static void alarm(void){if(!X.mute)F(0x8998)(2);}
