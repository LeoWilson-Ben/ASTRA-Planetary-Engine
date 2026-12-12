"""A tileable 20.48 m × 20.48 m hull material. All channels store linear data.

R = relative value (0.5 is neutral); G = local relief (0.5 is datum)
B = perceptual roughness; A = sparse paint coverage, never opacity.
The sheet stock runs parallel to U. Nominal texel pitch is 5 mm.
"""
from pathlib import Path
from math import cos, sin, pi, sqrt, floor
import random
import cv2 as cv
import numpy as np
from PIL import Image

N = 4096
seed = 877320
prng = random.Random(seed)
rng = np.random.default_rng(seed)
ri, pick, rand = prng.randint, prng.choice, prng.random
cv.setNumThreads(4)
AA = cv.LINE_AA
JOINT = (48,48,178,0)
GASKET = (73,73,157,0)
SOCKET = (57,57,126,0)
EDGE = (148,138,95,0)
INOX = (152,160,79,0)
STEEL = (103,115,98,0)
SLOT = (66,75,152,0)
SILVER = (159,144,101,0)

def path(x,y,w,h,k):
    k=min(k,(w-2)//2,(h-2)//2)
    X=x+w-1;Y=y+h-1
    return np.array([(x+k,y),(X-k,y),(X,y+k),(X,Y-k),(X-k,Y),(x+k,Y),(x,Y-k),(x,y+k)],np.int32)

def plate(a,x,y,w,h,k,color):
    cv.fillConvexPoly(a,path(x,y,w,h,k),color,AA)

def stroke(a,p,q,color,w=1):
    cv.line(a,p,q,color,w,AA)

def box(a,x,y,w,h,color):
    cv.rectangle(a,(x,y),(x+w-1,y+h-1),color,-1)

def disk(a,x,y,r,color):
    cv.circle(a,(x,y),r,color,-1,AA)

def bolt(a,x,y,big=False,flush=False):
    # A dark counterbore, machined shoulder, and slot. A normal-sized
    # retaining screw is 20 mm across; larger captive fasteners are 40 mm.
    r=4 if big else 2
    disk(a,x,y,r,(74,85,115,0) if not flush else (107,99,115,0))
    if big:
        disk(a,x,y,3,STEEL)
        disk(a,x,y,2,pick([EDGE,INOX,SILVER]))
        dx,dy=pick([(1,0),(1,1),(0,1),(1,-1)])
        stroke(a,(x-dx,y-dy),(x+dx,y+dy),(76,105,113,0))
    else:
        disk(a,x,y,1,pick([EDGE,STEEL,INOX]))
        a[y,x]=(93,109,133,0) if rand()<.82 else (136,146,94,0)

def pad(a,x,y,w,h,tone):
    # Stencilled plate and laser serial; the lighter markings are supplied
    # in a dedicated coverage channel to be dyed independently in the shader.
    dark=rand()<.51
    if dark:plate(a,x-3,y-3,w+6,h+6,4,(84,123,113,0))
    light=(tone,132,161,ri(159,231))
    letters=light if dark or rand()<.58 else (74,131,153,0)
    if w>90 and rand()<.66:
        msg=pick(["NO STEP","SERVICE","LIFT","VENT","BOND","ACCESS","LOCK"])
        sub=pick("ABCDKT")+str(ri(11,98))+"-"+str(ri(102,997))
    else:
        msg=pick("ABKPW")+str(ri(3,9))+"-"+str(ri(10,99))
        sub=''
    size=min((h-2)/31,w/(20*len(msg)+4),.587)
    y0=y+int(size*22)
    cv.putText(a,msg,(x,y0),cv.FONT_HERSHEY_SIMPLEX,size,letters,1,AA)
    if sub and h>26:
        cv.putText(a,sub,(x,y0+13),cv.FONT_HERSHEY_SIMPLEX,.336,letters,1,AA)
        for j in range(24):
            f=x+w-1-j
            if rand()<.58: stroke(a,(f,y+h-9),(f,y+h-2),letters)
    if w>68 and rand()<.4:
        stroke(a,(x,y+h-1),(x+w-1,y+h-1),light)

def latch(a,x,y,vert):
    X,Y=(11,24) if vert else (24,11)
    x0=x-X//2;y0=y-Y//2
    plate(a,x0,y0,X,Y,3,JOINT)
    plate(a,x0+2,y0+2,X-4,Y-4,2,STEEL)
    plate(a,x0+3,y0+3,X-6,Y-6,1,EDGE)
    if vert:
        stroke(a,(x,y-3),(x,y+5),SOCKET,2)
        stroke(a,(x-2,y-5),(x+2,y-5),INOX,1)
    else:
        stroke(a,(x-3,y),(x+5,y),SOCKET,2)
        stroke(a,(x-5,y-2),(x-5,y+2),INOX,1)

def service(a,x,y,w,h,tone,rough):
    # Removable avionics cover with overlapping metal shims, compressed
    # weather seal, captive D-ring locks and hinge knuckles.
    c=min(ri(9,22),w//6,h//6)
    val=round(tone*pick([1.,1.021,.936,.88,1.123]))
    for i,m in [(0,(tone-13,112,rough+10,0)),(2,STEEL),(3,EDGE),
                (5,JOINT),(9,STEEL),(10,(val-8,122,rough+6,0)),
                (12,(val,143,rough-7,0))]:
        plate(a,x+i,y+i,w-2*i,h-2*i,max(3,c-i//2),m)
    for j in [y+21,y+h-22]:
        for i in [x+21,x+w-22]:bolt(a,i,j,True)
    if w>114 and h>89:
        for i in [x+w//3,x+w*2//3]:
            plate(a,i-14,y-2,28,20,3,STEEL)
            plate(a,i-11,y-1,22,17,3,(tone-12,161,rough-18,0))
            box(a,i-13,y+5,26,5,INOX)
            for d in [-6,5]:stroke(a,(i+d,y+4),(i+d,y+10),SOCKET)
        for i in [x+w//3,x+w*2//3]:
            latch(a,i,y+h-22,False)
        if h>103 and rand()<.61:
            pad(a,x+w//2-34,y+h//2-11,68,22,val)
    else:
        latch(a,x+w//2,y+h-22,False)
    if rand()<.38:
        for i in [x,x+w-1]:
            for j in [y,y+h-1]:
                dx=-1 if i==x else 1
                dy=-1 if j==y else 1
                stroke(a,(i+dx*3,j+dy*2),(i-dx*15,j+dy*2),(tone,131,151,192),2)
                stroke(a,(i+dx*3,j+dy*2),(i+dx*3,j-dy*12),(tone,131,151,192),2)

def purge(a,x,y,r):
    # Recessed circular purge port. Fasteners are outside the gasket.
    for rad,m in [(r+3,STEEL),(r+1,EDGE),(r-1,JOINT),(r-5,INOX),
                  (r-7,STEEL),(r-11,JOINT),(r-12,(83,96,126,0))]:
        disk(a,x,y,rad,m)
    for i in range(6):
        az=i*pi/3
        bolt(a,x+round(cos(az)*(r-8)),y+round(sin(az)*(r-8)),False)
    k=(r-14)*2//3
    box(a,x-k,y-3,2*k,7,SOCKET)
    box(a,x-k+2,y-1,2*k-4,3,INOX)
    if rand()<.69:
        cv.ellipse(a,(x,y),(r+7,r+7),0,204,305,(132,132,145,198),2,AA)

def radiator(a,x,y,w,h):
    # Slender thermal slots separated by raised longitudinal ribs.
    plate(a,x,y,w,h,7,GASKET)
    plate(a,x+3,y+3,w-6,h-6,5,(117,144,98,0))
    plate(a,x+6,y+6,w-12,h-12,4,SOCKET)
    steps=max(3,(w-19)//8)
    for n in range(steps+1):
        i=x+9+round((w-19)*n/steps)
        box(a,i-1,y+8,4,h-16,(102,127,131,0))
        box(a,i,y+9,2,h-18,(135,143,97,0))
    for i in [x+4,x+w-5]:
        for j in [y+6,y+h-7]:bolt(a,i,j)
    if h>=58:
        box(a,x+5,y+h//2-2,w-10,5,STEEL)
        box(a,x+6,y+h//2-1,w-12,2,EDGE)


def sheet(w,h,band,heavy=False):
    trim = h<=156
    tone = round(max(114,min(151,prng.gauss(135+band,7))))
    if rand()<.066:tone=pick([93,102,106,159,164])
    rough = int(max(89,min(165,prng.gauss(128+(133-tone)*.51,14))))
    level = ri(121,136)
    y,x=np.ogrid[:h,:w]
    dx=np.minimum(x,w-1-x).astype('f')
    dy=np.minimum(y,h-1-y).astype('f')
    c=ri(3,9) if not trim else ri(3,5)
    d=np.minimum(np.minimum(dx,dy),(dx+dy-c)*.7071)
    gap=pick([.47,.67,.9,1.13]) if heavy else pick([.13,.29,.48,.62])
    z=np.clip((d-gap+.57)/2.3,0,1)
    foot=z*z*(3-2*z)
    rim=np.exp(-((d-3.41)/1.24)**2)
    # Rolled stock flexes slightly between mounting points. No baked
    # illumination is in the height map; the roughness has its own wear.
    curl=(np.sin(x*pi/(w-1))*np.sin(y*pi/(h-1))).astype('f')
    stain=np.exp(-d/11.77)
    a=np.empty((h,w,4),np.uint8)
    a[:,:,0]=59+foot*(tone-59)+7*rim+curl*ri(-3,2)-10*stain
    a[:,:,1]=61+foot*(level-61)+12*rim+curl*ri(-6,11)
    a[:,:,2]=169+(rough-169)*foot-14*rim+15*stain-curl*ri(-5,5)
    a[:,:,3]=0
    # Wire brushing changes direction locally around service panels.
    if heavy or rand()<.17:
        yj=pick([7,h-8])
        box(a,9,yj-3,w-18,7,(tone-12,119,rough+6,0))
        stroke(a,(8,yj-3),(w-9,yj-3),(tone-23,104,rough-7,0))
        stroke(a,(8,yj+3),(w-9,yj+3),(tone-24,115,rough+1,0))
        stroke(a,(10,yj-1),(w-11,yj-1),(tone+7,149,rough-24,0))
    # Recessed seams, not a universal rivet pattern. Most joints are bonded
    # and only the cutouts and service runs have captive fasteners.
    spacing=pick([37,42,51,61,74])
    for j in [12,h-13]:
        if rand()<(.67 if trim else .37):
            count=max(2,round((w-34)/spacing))
            for i in range(count+1):
                bolt(a,16+round(i*(w-33)/count),j,False,True)
    for i in [11,w-12]:
        if rand()<.41:
            count=max(2,round((h-34)/spacing))
            for j in range(1,count):
                bolt(a,i,16+round(j*(h-33)/count),False,True)
    if rand()<.73:
        for i in [14,w-15]:
            for j in [13,h-14]:
                bolt(a,i,j,rand()<.12)
    if w>140 and h>=105:
        # Alternating blank bays preserve long unbroken reflections.
        r=rand()
        if r<.244 and w>=206 and h>=151:
            W=min(w-83,ri(116,197))
            H=min(h-63,ri(92,156))
            X=pick([38,w-39-W,(w-W)//2])
            Y=pick([33,h-33-H,(h-H)//2])
            service(a,X,Y,W,H,tone,rough)
            extra=max(X,w-X-W)
            if extra>163 and rand()<.43:
                cx=X+W+51 if X<64 else X-55
                purge(a,cx,Y+H//2,26)
        elif r<.351 and w>165:
            X=pick([59,w-60])
            Y=ri(51,h-52)
            purge(a,X,Y,ri(21,26))
            if rand()<.33 and w>237:
                purge(a,X+(76 if X==59 else -76),Y,22)
        elif r<.462 and w>238:
            W=min(w-83,ri(114,216))
            H=min(h-60,ri(42,84))
            X=pick([38,w-39-W])
            Y=pick([28,h-28-H])
            radiator(a,X,Y,W,H)
            if h>196 and rand()<.53:
                radiator(a,X,Y+H+10 if Y<31 else Y-H-10,W,H)
        elif r<.632:
            n=pick([2,3])
            for i in range(n):
                X=round((w-72)*i/(n-1))+36
                latch(a,X,h-36,False)
                if rand()<.54:
                    box(a,X-8,h-53,17,2,(tone,129,127,184))
        elif w>=224 and rand()<.49:
            # Small patch splice with fasteners around its edge
            X=ri(27,w-156);Y=ri(25,h-75)
            plate(a,X,Y,117,47,6,STEEL)
            plate(a,X+2,Y+2,113,43,5,(tone+ri(-17,15),level+6,rough+6,0))
            for j in [7,40]:
                for i in [8,34,59,83,109]:bolt(a,X+i,Y+j)
        if w>304 and h>208 and rand()<.42 and r>.444:
            H=ri(25,34)
            X=pick([37,w-158])
            pad(a,X,35,116,H,tone)
        if w>384 and rand()<.153 and r>.631:
            length=ri(124,min(w//2,263));y0=h-27
            x0=pick([24,w-length-24])
            box(a,x0,y0,length,4,(tone,132,144,184))
            box(a,x0,y0-5,length,2,(tone,132,138,204))
            for i in range(4):
                x1=x0+i*14
                stroke(a,(x1,y0-11),(x1+6,y0-21),(tone,134,152,194),4)
    return a

def stock():
    # A hierarchy of frame bays, stringer covers, and occasional short
    # replacement pieces. Individual rows wrap around to the opposite edge.
    out=np.empty((N,N,4),np.uint8)
    y0=0
    for units in [22,25,9,27,16,23,8,32,18,24,21,9,22]:
        height=units*16
        strip=np.empty((height,N,4),np.uint8)
        band=ri(-5,1) if units<11 else ri(-3,4)
        x=0
        while x<N:
            W=min(N-x,pick([16,17,21,23,27,28,32,32,36,41,44])*16)
            if N-x-W<212:W=N-x
            if height>291 and rand()<.263:
                yy=(units//2+ri(-2,2))*16
                strip[:yy,x:x+W]=sheet(W,yy,band,False)
                strip[yy:,x:x+W]=sheet(W,height-yy,band,False)
            elif W>400 and height>271 and rand()<.145:
                strip[:,x:x+136]=sheet(136,height,band,True)
                strip[:,x+136:x+W]=sheet(W-136,height,band,False)
            else:
                strip[:,x:x+W]=sheet(W,height,band,units<11)
            x+=W
        out[y0:y0+height]=np.roll(strip,ri(0,127)*32,axis=1)
        y0+=height
    assert y0==N
    return out

def field(nu,nv):
    # Catmull-like filtering of a periodic lattice. Endpoint samples are
    # distinct adjacent texels; the interpolation footprint wraps as well.
    source=rng.standard_normal((nv,nu),dtype='f')
    u=np.arange(N,dtype='f')*(nu/N)
    v=np.arange(N,dtype='f')*(nv/N)
    out=np.empty((N,N),'f')
    for i in range(0,N,256):
        us=np.tile(u,(256,1))
        vs=np.repeat(v[i:i+256,None],N,axis=1)
        cv.remap(source,us,vs,cv.INTER_CUBIC,out[i:i+256],borderMode=cv.BORDER_WRAP)
    return out

def abrasions():
    # Parallel score groups from handling, isolated chips and old sealant.
    # Drawing into an overscan of 128 px makes marks wrap exactly at edges.
    a=np.full((N+256,N+256),128,np.uint8)
    for i in range(5000):
        x=ri(128,N+127);y=ri(128,N+127)
        angle=prng.gauss(.07,.177) if rand()<.66 else prng.uniform(0,pi)
        n=1+int(rand()**4*8)
        for j in range(n):
            dist=1+int(98*rand()**5)
            slope=angle+prng.gauss(0,.031)
            dx,dy=round(dist*cos(slope)),round(dist*sin(slope))
            u=x+ri(-7,7);v=y+ri(-8,8)
            cv.line(a,(u,v),(u+dx,v+dy),pick([64,92,111,104,155,176]),1,AA)
    for j in range(11464):
        u=ri(128,N+127);v=ri(128,N+127)
        cv.circle(a,(u,v),int(rand()**3*2.3),pick([66,86,116,153,187]),-1,AA)
    a=a.astype('f')-128
    a[128:256]+=a[N+128:]
    a[N:N+128]+=a[:128]
    a[:,128:256]+=a[:,N+128:]
    a[:,N:N+128]+=a[:,:128]
    return a[128:N+128,128:N+128].copy()

def build():
    image=stock()
    v=image[:,:,0].astype('f')
    h=image[:,:,1].astype('f')
    r=image[:,:,2].astype('f')
    # Different finish batches share weathering, but their grain, patches
    # of polish and shallow scoring are decorrelated at finer wavelengths.
    broad=field(10,13)*2.37+field(37,27)*1.73
    brush=field(58,1640)*1.72+field(176,714)*1.14
    spall=field(340,295)*.44+field(117,98)*.64+field(22,19)*.64
    wear=abrasions()
    # Fine deposits following the edge of a gasket, not generic brown rust.
    kernel=cv.getGaussianKernel(55,8)
    seal=np.clip((111-h)/35.,0,1)
    ext=np.pad(seal,32,mode='wrap')
    seal=cv.sepFilter2D(ext,-1,kernel,kernel)[32:-32,32:-32]
    soil=np.maximum(0,spall+.71)*seal
    v+=broad+brush*.769+spall*1.94-soil*35.1+.38*wear
    v+=rng.standard_normal((N,N),dtype='f')*1.53
    r+=broad*1.44+brush*2.1+spall*5.26+soil*26.-wear*.59
    r+=rng.standard_normal((N,N),dtype='f')*3.08
    h+=.42*broad+.21*brush-.26*abs(wear)
    h+=rng.standard_normal((N,N),dtype='f')*.519
    # Softening relief at the 1-texel scale avoids single-pixel normal spikes.
    h=cv.GaussianBlur(np.pad(h,4,mode='wrap'),(5,5),.64)[4:-4,4:-4]
    image[:,:,0]=np.clip(np.rint(v),24,196).astype('uint8')
    image[:,:,1]=np.clip(np.rint(h),26,204).astype('uint8')
    image[:,:,2]=np.clip(np.rint(r),47,214).astype('uint8')
    mask=image[:,:,3].astype('f')*(1.-np.minimum(.78,np.maximum(0.,spall-1.)*.21+abs(wear)*.012))
    image[:,:,3]=np.clip(np.rint(mask),0,255).astype('uint8')
    return np.roll(image,(-194,-165),axis=(0,1))

if __name__=='__main__':
    Image.fromarray(build(),mode='RGBA').save(Path(__file__).with_name('hull.png'),compress_level=5)

