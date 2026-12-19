"""Original procedural LCD sprites for TX010. Coordinates expressed on a 64-unit grid."""
import math, struct, itertools
from PIL import Image, ImageDraw
from collections import Counter
import numpy as np
from math import cos,sin,pi
# 0 is transparent. Original drawings are rendered straight into a palette atlas.
ink='#071829'; dark='#102842'; steel='#446485'; edge='#789abd'
snow='#f5fbff'; ice='#bfdaec'; silver='#89accb'; shade='#51799e'
cyan='#47f8ff'; sea='#0fbad9'; blue='#1681e2'; deep='#13468b'; navy='#0a3456'
glow='#a4ffeb'; mint='#35ffac'; lime='#b8ff52'; yellow='#ffeb5d'; orange='#ffac19'; fire='#f06022'
def sprite(name,size=64):
    ss=4
    canvas=Image.new('RGBA',(size*ss,size*ss))
    draw=ImageDraw.Draw(canvas)
    s=size*ss/64
    def q(n):return round(s*n)
    def xy(p):return tuple(q(a) for a in p)
    def rect(x,y,r,b,c,k=0):
        draw.rounded_rectangle((q(x),q(y),q(r)-1,q(b)-1),q(k),fill=c)
    def disk(x,y,r,c):
        draw.ellipse((q(x-r),q(y-r),q(x+r)-1,q(y+r)-1),fill=c)
    def line(c,w,*p):
        draw.line([xy(a) for a in p],fill=c,width=q(w),joint='curve')
        for x,y in p:disk(x,y,w/2,c)
    def poly(c,*p):draw.polygon([xy(a) for a in p],fill=c)
    def arc(x,y,r,f,t,c,w):
        def pt(d):return x+r*cos(d*pi/180),y+r*sin(d*pi/180)
        line(c,w,*[pt(f+(t-f)*i/60) for i in range(61)])
    def ring(x,y,r):
        disk(x,y,r,ink);disk(x,y,r-1.6,silver);disk(x,y-.8,r-2.4,snow)
        disk(x,y,r-5.3,ink);disk(x,y,r-6.4,navy)
        arc(x,y,r-7.5,194,284,steel,1.3)
    def magnifier(x,y,r):
        for c,w in [(ink,12),(silver,8.5),(snow,5.5)]:line(c,w,(x+r*.62,y+r*.62),(57,57))
        ring(x,y,r)
    def socket(y):
        rect(4,y,57,y+44,ink,6)
        rect(5.5,y+1.5,55.5,y+42.5,silver,5)
        rect(5.5,y+1.5,55.5,y+37,snow,4)
        rect(9,y+6,52,y+34,ink,2)
        rect(18,y+28,43,y+38,ink,1)
        rect(23,y+32,38,y+41,ink,1)
        for k in range(8):
            x=12+k*5
            rect(x,y+7,x+2.6,y+16,orange)
            rect(x,y+7,x+2.6,y+11,yellow)
    def bolt(x,y,f):
        for c,dy,dx in [(ink,1,1),(fire,1,0),(yellow,0,0)]:
            poly(c,*[(x+dx+f*a,y+dy+f*b) for a,b in [(14,0),(28,0),(17,16),(28,16),(4,43),(11,24),(0,24)]])
        line(snow,1.4,(x+14*f,y+3*f),(x+8*f,y+14*f))
    def screen(left,top,right,bottom):
        rect(left,top,right,bottom,ink,6)
        rect(left+1.5,top+1.5,right-1.5,bottom-1.5,blue,4.5)
        rect(left+1.5,top+1.5,right-1.5,bottom-4,cyan,4)
        rect(left+4.5,top+4.5,right-4.5,bottom-5,ink,2.4)
    if name=='SCAN':
        magnifier(26.5,26.5,24)
        for r,c in [(8,yellow),(14,orange)]:arc(19,26.5,r,-50,50,c,3.2)
        disk(19,26.5,3,snow)
        line(orange,2.6,(49,54),(53,50))
    if name=='Cable Test':
        rect(19,31,45,63,ink,4)
        rect(21,34,43,62,silver,2)
        rect(25,34,39,62,ice,1)
        rect(8,2,56,46,ink,5)
        rect(9.5,3.5,54.5,44,silver,3)
        rect(10,4,54,39,snow,3)
        rect(12,7,52,36,ink,1)
        for i,col in enumerate([snow,orange,snow,blue,snow,mint,snow,fire]):
            x=14+4.7*i
            rect(x,8,x+2.8,17,orange,0.5)
            rect(x,8,x+2.8,12,yellow)
            line(col,2.7,(x+1.4,21),(x+1.4,27),(22+2.9*i,34))
        for y in [40,46,52]:rect(17,y,47,y+4,ink,1);rect(18,y,46,y+2,ice,1)
    if name=='FLASH':
        socket(17)
        for a,b in [((39,11),(36,5)),((49,9),(51,2)),((57,14),(62,9))]:
            line(ink,5.8,a,b);line(yellow,3.6,a,b)
        disk(47,22,10,ink);disk(47,22,8,fire);disk(47,22,6,yellow);disk(46,21,3.5,snow)
        rect(10,51,17,55,mint,1)
    if name=='Length':
        line(ink,6,(6,17),(58,17))
        line(yellow,3,(6,17),(58,17))
        for x,f in [(5,1),(59,-1)]:
            line(orange,4,(x+7*f,10),(x,17),(x+7*f,24))
        rect(1,28,63,55,ink,4);rect(2.5,29.5,61.5,53.5,silver,3)
        rect(3,30,61,50,snow,2)
        for j in range(9):rect(7+j*6,30,9.5+j*6,43 if j%2==0 else 37,navy)
        rect(4,47,60,51,orange,1)
    if name=='POE':
        socket(10)
        poly(ink,(45,14),(63,14),(53,30),(64,30),(32,64),(38,41),(26,41))
        bolt(31,16,1.03)
    if name=='SPEED':
        disk(32,34,29,ink)
        for a,b,c in [(140,193,snow),(202,255,snow),(264,309,yellow),(318,400,orange)]:
            arc(32,34,24,a,b,c,6)
        for a in range(150,391,30):
            co,si=cos(a*pi/180),sin(a*pi/180)
            line(ice,1.8,(32+15*co,34+15*si),(32+17.5*co,34+17.5*si))
        poly(ink,(25,32),(54,14),(34,41))
        poly(orange,(28,32),(53,15),(35,38))
        disk(32,34,6,orange);disk(32,34,2.8,snow)
        rect(20,49,44,55,steel,2);rect(20,48,44,53,snow,2)
    if name=='Cable Diag':
        for c,w in ((ink,10),(sea,6),(cyan,3)):
            line(c,w,(16,24),(16,44))
            arc(25,44,9,0,180,c,w);line(c,w,(34,44),(34,31))
        rect(9,22,23,35,ink,3);rect(11,21,21,33,sea,1)
        rect(3,1,29,27,ink,3);rect(4.5,2.5,27.5,25.5,cyan,2)
        rect(7,5,25,20,navy,1)
        for x in range(9,25,4):rect(x,6,x+2.3,15,yellow)
        rect(10,22,22,24,blue,1)
        magnifier(40,29,19.5)
        line(mint,3.4,(31,30),(35,30),(38,23),(42,35),(45,28),(49,28))
        line(sea,3,(49,55),(55,51))
    if name=='PoE Scope':
        screen(1,7,59,54)
        for j in range(14,55,9):line(navy,1,(j,12),(j,48))
        for j in range(18,47,8):line(navy,1,(6,j),(53,j))
        line(mint,3,(8,39),(14,39),(20,18),(26,31),(30,24),(36,24),(44,24))
        poly(ink,(48,17),(63,17),(54,33),(64,33),(35,64),(40,43),(30,43))
        bolt(34,20,.96)
    if name=='Link Monitor':
        rect(24,43,40,58,ink,2);rect(26,46,38,56,silver,1)
        rect(14,54,50,61,ink,3);rect(16,55,48,59,snow,2)
        screen(1,5,63,49)
        for j in range(13,54,9):line(navy,1,(j,11),(j,42))
        for j in range(16,40,8):line(navy,1,(6,j),(57,j))
        line(mint,3.4,(8,28),(17,28),(21,22),(25,33),(31,15),(37,38),(43,25),(47,28),(55,28))
    if name=='Link Quality':
        for k in range(4):
            x=4+k*13;y=39-k*11
            rect(x-1,y-1,x+12,57,ink,3)
            rect(x+1,y+1,x+10,55,[blue,sea,cyan,glow][k],1)
            rect(x+1,y+1,x+10,y+4,snow,1)
        disk(45,43,18.5,ink);disk(45,43,16.5,mint);disk(45,43,13.3,navy)
        line(snow,4,(37,43),(43,49),(54,37))
    if name=='System':
        for r1,r2,c in [(31,24,ink),(29.2,22.3,silver),(28,21,snow)]:
            pts=[]
            for k in range(8):
                for a,r in [(-22.5,r2),(-14,r2),(-9,r1),(9,r1),(14,r2)]:
                    a=(k*45+a)*pi/180
                    pts.append((32+r*cos(a),32+r*sin(a)))
            poly(c,*pts)
        disk(32,32,17,steel);disk(32,32,15.5,ink)
        disk(32,32,11.5,blue);disk(32,31,10,cyan);disk(32,32,6.4,navy)
        disk(28,27,2.6,snow)
    if name=='System Info':
        for k in range(4):
            p=16+k*10
            rect(1,p,63,p+4,ice,1);rect(p,1,p+4,63,ice,1)
        screen(7,7,57,57)
        disk(32,32,16,navy);disk(32,23,3.3,snow)
        rect(26,30,35,34,snow,1);rect(30,31,35,44,snow,1);rect(26,41,39,45,snow,1)
    if name=='Settings':
        for c,w in [(ink,11),(ice,7)]:line(c,w,(10,9),(48,47))
        line(ink,18,(38,37),(54,53));line(orange,13,(38,37),(54,53));line(yellow,3,(38,35),(55,52))
        line(ink,18,(11,53),(41,23));line(silver,13,(11,53),(41,23));line(snow,9,(10,52),(41,21))
        disk(11,52,4,ink)
        for r,c in [(16,ink),(14,snow)]:disk(46,18,r,c)
        poly(ink,(48,1),(39,16),(48,25),(63,15),(63,0))
        poly((0,0,0,0),(51,0),(42,16),(48,22),(64,12),(64,0))
    if name=='AAP Settings':
        for j,x in enumerate([42,20,38]):
            y=13+j*19
            rect(3,y-4,61,y+4,ink,4);rect(5,y-2,59,y+2,ice,2)
            rect(5,y-2,x,y+2,cyan,2);disk(x,y,10,ink);disk(x,y,8,cyan);disk(x,y,5,deep);disk(x-1,y-1,2.7,snow)
    return canvas,ss

def encode(name,size):
    source,ss=sprite(name,size)
    # Multisample into a small palette. Preserve alpha on the silhouette.
    v=np.asarray(source,dtype='int32').reshape(size,ss,size,ss,4).transpose(0,2,1,3,4).reshape(-1,ss*ss,4)
    a=v[:,:,3]//255
    n=a.sum(axis=1)
    rgb=((v[:,:,:3]*a[:,:,None]).sum(axis=1)/np.maximum(1,n[:,None])).round().astype('int32')
    rgb[n==0]=0
    rgba=np.column_stack([rgb,n*255//(ss*ss)])
    hist=Counter(map(tuple,rgba[n>0]))
    pal=[(0,0,0,0)]+[p for p,c in hist.most_common(45)]
    def feature(a):
        return np.column_stack([a[:,:3]*a[:,3:]/255,a[:,3]*1.3]).astype('int32')
    rgba=feature(rgba)
    diff=((rgba[:,None]-feature(np.array(pal))[None])**2).sum(axis=2)
    for k in range(63-len(pal)+1):
        err=diff.min(axis=1)
        if err.max()<1200:break
        j=np.argmax(err)
        pal.append(tuple([*rgb[j],n[j]*255//(ss*ss)]))
        diff=np.column_stack([diff,((rgba-rgba[j])**2).sum(axis=1)])
    pixels=diff.argmin(axis=1)
    buf=bytearray([size,len(pal)])
    for r,g,b,a in pal:buf.extend(struct.pack('<HB',int((r>>3)*2048+(g>>2)*32+(b>>3)),int(a)))
    for i,run in itertools.groupby(pixels):
        left=len(list(run))
        while left:
            k=min(left,259)
            if k<=3:buf.append(int(i)+(k-1)*64)
            else:buf.extend([192+int(i),k-4])
            left-=k
    return bytes(buf)
def unpack(buf,bg):
    size,n=buf[:2]
    pal=[]
    for c,a in struct.iter_unpack('<HB',buf[2:2+3*n]):
        out=0
        for bit,mask in [(11,31),(5,63),(0,31)]:
            out+=((((c>>bit)&mask)*a+((bg>>bit)&mask)*(255-a)+127)//255)<<bit
        pal.append(out if a else 0x31a7)
    stream=iter(buf[2+3*n:])
    pixels=[]
    for token in stream:
        k=(token>>6)+1
        pixels.extend([pal[token&63]]*(k if k<4 else 4+next(stream)))
    assert len(pixels)==size*size
    return struct.pack('<%dH'%len(pixels),*pixels)
