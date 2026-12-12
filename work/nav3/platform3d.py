"""Navigator. The spindle points down the local Z axis.

The rear docking truss is a fixed backbone. Its flight corridor runs beside
the pressure spine. The outer frame is fixed, the bearing carries a moving
inner deck, and the forward transfer gantry turns on a separate bearing.
"""
from geo import *
import numpy as np

carbon=(.051,.068,.072,.61,.46,0)
rubber=(.091,.11,.108,.09,.68,0)
gun=(.187,.225,.227,.86,.34,0)
blu=(.128,.188,.201,.79,.42,0)
aqua=(.309,.397,.398,.83,.31,0)
inox=(.476,.538,.548,.91,.277,0)
foil=(.778,.801,.804,.94,.19,0)
rail=(.591,.643,.641,.87,.283,0)
alloy=(.356,.393,.407,.86,.36,0)
tile=(.653,.68,.665,.31,.494,0)
pearl=(.809,.821,.791,.22,.51,0)
brass=(.598,.466,.311,.89,.29,0)
gold=(.834,.601,.29,.89,.26,0)
heat=(.339,.235,.199,.86,.37,0)
cabin=(.7,.873,1,.08,.23,.65)
dome=(.679,.963,.954,.06,.23,1.61)
cold=(.725,.928,1,.09,.22,3.95)
spot=(1,.939,.756,.1,.17,6.5)
warm=(1,.719,.407,.1,.22,3.2)
apricot=(1,.525,.198,.13,.24,1.44)
beacon=(1,.03,.041,.06,.17,8)
rocket=(.56,.84,1,.05,.25,16)
coats=(gun,gun,alloy,alloy,carbon,aqua,blu,inox)
lights=(cabin,carbon,dome,dome,cold,carbon,warm,apricot,carbon)

# Thin ceramic finishes in a few ages, brushed titanium and oxidised skins.
chalk=(.83,.841,.818,.19,.573,0)
bone=(.68,.685,.641,.225,.53,0)
porcelain=(.888,.902,.904,.162,.61,0)
dust=(.517,.521,.498,.472,.48,0)
mica=(.434,.447,.425,.778,.337,0)
soot=(.094,.11,.115,.76,.39,0)
kevlar=(.083,.107,.118,.39,.579,0)
matte=(.235,.264,.26,.77,.456,0)
indigo=(.085,.142,.193,.862,.248,0)
marine=(.117,.2,.258,.803,.287,0)
panel=(.083,.131,.183,.799,.269,0)
cell=(.199,.29,.372,.781,.215,0)
glass=(.048,.089,.105,.432,.131,0)
bus=(.566,.64,.662,.925,.226,0)
oxide=(.386,.17,.105,.638,.43,0)
blaze=(.69,.27,.134,.42,.429,0)
scarlet=(.582,.129,.072,.33,.463,0)
ochre=(.757,.471,.153,.635,.385,0)
cloth=[(.426+.046*i,.286+.037*i,.119+.023*i,.887,.247+.043*(i%3),0) for i in range(10)]
enamel=[tile,bone,dust,alloy,mica,pearl,matte,aqua]
lit=[(1,.695+.026*i,.372+.048*i,.025,.22,.48+.39*i) for i in range(8)]


def p(a,r,z,x=0):
    c,s=cos(a),sin(a)
    return (r*c-x*s,r*s+x*c,z)


def zrot(a):
    c,s=cos(a),sin(a)
    return np.array(((c,-s,0),(s,c,0),(0,0,1)))


def blanket(D,a,r,x,z,h,w,facing='forward',rows=6,cols=7):
    # Loosely fitted gold foil. Uneven stitched seams and tiny triangular
    # creases produce highlights at different angles rather than one glint.
    v=[];faces=[[] for _ in cloth]
    for i in range(rows+1):
        for j in range(cols+1):
            s,t=i/rows-.5,j/cols-.5
            k=(0 if i*j==0 or i==rows or j==cols else
               min(h,w)*(.019+.043*D.u(0,1))*(.37 if i%3==0 else 1))
            if facing=='forward':v.append(p(a,r+h*s,z+k,x+w*t))
            elif facing=='aft':v.append(p(a,r-h*s,z-k,x+w*t))
            else:v.append(p(a,r+k,z-h*s,x+w*t))
            if not i*j:continue
            d=len(v)-1;c=d-1;b=d-cols-1;A=b-1
            pair=((A,c,d),(A,d,b)) if (i+j)%2 else ((A,c,b),(c,d,b))
            idx=D.rnd.randrange(0,8)
            faces[idx].append(pair[0]);faces[idx+2].append(pair[1])
    for group,m in zip(faces,cloth):
        if group:D.g.mesh(v,group,m)


def array(D,a,r,x,z,h,w,n=6,m=3):
    # Cell strings, common bus bars, matte guards and the stepped frames
    # around each individual photovoltaic cassette.
    B=D.box
    B(a,r,x,z,h+.34,w+.31,.51,kevlar,.081)
    B(a,r,x,z+.28,h,w,.15,panel)
    for j in range(n):
        q=r+(j-(n-1)/2)*h/n
        for k in range(m):
            y=x+(k-(m-1)/2)*w/m
            B(a,q,y,z+.384,h/n-.082,w/m-.08,.115,D.pick([marine,indigo,panel,cell]))
        for s in (-1,1):
            B(a,q+s*h/n*.205,x,z+.459,.028,w-.12,.042,bus)
    for k in range(m-1):
        B(a,r,x+((k+1)/m-.5)*w,z+.45,h,.057,.061,brass)
    for s in (-1,1):
        B(a,r,x+w*s*.51,z+.27,h+.24,.17,.44,alloy)
        B(a,r+h*s*.5,x,z+.36,.081,w,.29,rail)


def windows(D,a,r,x,z,w,n,rows=1,lit_fraction=.7):
    B=D.box
    B(a,r,x,z,rows*.71+.25,w+.23,.22,kevlar,.061)
    for i in range(n):
        y=x+(i-(n-1)*.5)*w/n
        if i%6==0:v=D.pick([0,1,3,4])
        for j in range(rows):
            m=lit[D.rnd.randint(v,v+3)] if D.u(0,1)<lit_fraction else glass
            B(a,r+.71*(j-(rows-1)*.5),y,z+.124,.42,w*.695/n,.061,m)
        if i%6==5 and i<n-1:
            B(a,r,y+w*.5/n,z+.15,rows*.73+.16,.13,.18,alloy)


class Detail:
    def __init__(self,g,seed):
        self.g=g
        rnd=random.Random(seed)
        self.u=rnd.uniform
        self.pick=rnd.choice
        self.rnd=rnd

    def box(self,a,r,x,z,h,w,d,m,b=0):
        self.g.box(p(a,r,z,x),(h,w,d),m,a,min(.38*b,.12*min(h,w,d)))

    def drum(self,r,z0,z1,mat,r2=None,n=56):
        self.g.cyl((0,0,z0),(0,0,z1),r,mat,n,r2)

    def ring(self,r,z,w,m,n=96):
        self.g.torus((0,0,z),r,w,m,n,6)

    def pipe(self,a,r,x,z,s,y,h,w,m,n=8,r2=None):
        self.g.cyl(p(a,r,z,x),p(a,s,h,y),w,m,n,r2)

    def line(self,a,r,x,z,s,y,h,w,m,d=None):
        self.g.beam(p(a,r,z,x),p(a,s,h,y),w,m,d)

    def arc(self,r,z,w,h,m,n=160,a=0,span=tau,bevel=0):
        # Watertight bent rectangular extrusion, with optional chamfer.
        x=w*.5;y=h*.5;f=min(x*.95,y*.95,bevel)
        loop=[(x,y),(-x,y),(-x,-y),(x,-y)] if f==0 else [
            (x,y-f),(x-f,y),(-x+f,y),(-x,y-f),(-x,-y+f),(-x+f,-y),(x-f,-y),(x,-y+f)]
        vs=[];fs=[];k=len(loop)
        for i in range(n+1):
            q=a-span/2+span*i/n
            for j,(dr,dz) in enumerate(loop):
                vs.append(p(q,r+dr,z+dz))
                if i<n:
                    u=i*k+j;v=i*k+(j+1)%k
                    fs.append((u,u+k,v+k,v))
        if span<tau-.0001:
            fs.extend([tuple(range(k)),tuple(reversed(range(n*k,n*k+k)))])
        self.g.mesh(vs,fs,m)

    def band(self,a,r,z,w,d,h,m,n=5,bevel=0):
        self.arc(r,z,d,h,m,n,a,w/r,bevel)

    def strip(self,a,r,x,z,h,w,d,mat):
        # A louvred instrument, area light or docking signal.
        self.box(a,r,x,z,h+.29,w+.35,d,carbon,.048)
        for i in range(3):
            self.box(a,r,x+(i-1)*w/3,z+d*.502,h,w*.262,.051,mat)

    def mast(self,a,r0,x0,z0,r1,x1,z1,w,h,m,n,web=.195):
        # Four rails with a structural web on all sides. Section dimensions
        # are measured across the tangential and in-plane directions.
        g=self.g
        start=p(a,r0,z0,x0);end=p(a,r1,z1,x1)
        axis=sub(end,start)
        u=normalize(cross(axis,p(a,0,0,1)))
        v=normalize(cross(u,axis))
        def corner(t,i):
            q,r=[(-1,-1),(-1,1),(1,1),(1,-1)][i%4]
            return add(add(add(start,mul(axis,t)),mul(u,q*h/2)),mul(v,r*w/2))
        for j in range(4):
            g.beam(corner(0,j),corner(1,j),web,m,web)
            for i in range(n):
                side=(i+j)%2
                g.beam(corner(i/n,j+side),corner((i+1)/n,j+1-side),web*.53,alloy)
                if i%2==0:g.beam(corner(i/n,j),corner(i/n,j+1),web*.64,gun)


def backbone(g):
    D=Detail(g,1024)
    box,pipe,line,drum,ring,U,P=D.box,D.pipe,D.line,D.drum,D.ring,D.u,D.pick
    # Aft blue service ports and a concentric, stepped propulsion housing.
    drum(5.6,-344,-334,carbon,8.1)
    drum(3.8,-344.25,-344,rocket)
    drum(8,-335,-311,gun)
    for z,r,w,m in [(-344,5.45,.42,alloy),(-343.72,4.27,.21,cabin),
                    (-344.25,3.4,.21,cold),(-340,6.55,.24,foil),
                    (-336,7.61,.49,rubber),(-332,8.18,.3,brass),
                    (-327,8.08,.76,inox),(-320,8.36,.26,rail),
                    (-314,8.26,.44,alloy)]:
        ring(r,z,w,m,64)
    for i in range(56):
        a=tau*i/56
        line(a,5.78,0,-343.66,7.74,0,-336.21,.27,P(coats),.34)
        box(a,8.21,0,-330.1,.31,.68,3.2,P(coats))
        box(a,8.33,0,-323.14,.53,.61,5.78,P(coats))
        if i%4==0:
            box(a,8.65,0,-323.7,.18,.33,2.36,cabin)
    # A precise ribbed pressure spine under every equipment rack.
    for z0,z1,r0,r1,mat in [
        (-312,-304,8,10.4,alloy),(-304,-284,10.4,10.4,carbon),(-284,-273,10.4,8.6,gun),
        (-273,-249,8.6,8.6,blu),(-249,-237,8.6,11.4,alloy),
        (-237,-227,11.4,10.2,gun),(-227,-179,9.9,9.9,carbon),
        (-179,-154,8.3,7.7,alloy),(-154,-140,7.7,7.7,gun),
        (-140,-129,7.7,6.37,carbon),(-129,-111,6.37,6.37,blu),
        (-111,-101,6.37,9.9,gun),(-101,-92,9.9,10.2,alloy),
        (-92,-82,10.2,9,gun),(-82,-72,9,11.8,'dark'),
        (-72,-61,11.8,11.8,carbon),(-61,-53,11.8,8.6,gun),
        (-53,-28,8.6,8.6,carbon),(-28,-17,8.6,12,blu),
        (-17,-8,12,11.4,gun),(-8,12,10.65,9.2,carbon),(12,28,9.2,5,blu)]:
        drum(r0,z0,z1,mat,r1)
        ring(r0+.05,z0,.29,foil if z0%2 else alloy,64)
        if z1-z0<14:continue
        for i in range(28):
            a=tau*i/28
            line(a,r0+.17,0,z0+.37,r1+.17,0,z1-.37,.52,P(coats),.33)
    for i in range(7):
        a=(i+.5)*tau/7
        # Aft bells mark out the seven-fold structure of the rear mast.
        pipe(a,10.4,0,-333,10.4,0,-326,2.78,gun,20,1.95)
        pipe(a,10.4,0,-333.07,10.4,0,-333,.95,rocket,16)
        pipe(a,10.4,0,-331.7,10.4,0,-331.2,2.8,foil,20)
        pipe(a,10.4,0,-327,10.4,0,-318,2.21,'steel',16)
        box(a,9.55,0,-312,5.58,5.55,15.4,blu,.76)
        box(a,12.24,0,-313,1,3.89,9.66,alloy,.22)
        for j in range(5):
            box(a,12.71,0,-315.9+j*1.34,.41,3.34,.78,gun)
        for s in (-1,1):
            pipe(a,10.35,3.1*s,-321,10.35,3.1*s,-299,.51,rail,9)
            box(a,11.77,3.64*s,-308,1.26,.77,13,pearl,.19)
            box(a,11.86,3.64*s,-310,1.41,.87,1.7,brass)
            pipe(a,9.45,2.31*s,-276,9.45,2.31*s,-249,.67,inox,12)
            pipe(a,9.45,2.31*s,-249,10.55,2.31*s,-245,.67,alloy,12)
        pipe(a,9.65,0,-277,9.65,0,-249,1.44,gun,16)
        for z in (-273,-269,-260,-256,-254):
            pipe(a,9.65,0,z,9.65,0,z+.42,1.51,foil)
        box(a,11.04,0,-266.36,.38,1.82,4.75,carbon)
        box(a,11.25,0,-266.36,.11,.37,3.44,cabin)
        # Antenna finger, white ceramic root, tapering triangulated mast.
        box(a,11.65,0,-290,5.37,6.97,16.7,gun,.82)
        box(a,13.97,0,-290,2.92,5.56,12.4,matte,.25)
        pipe(a,13.6,0,-290,21,0,-290,3.23,inox,16,2.14)
        pipe(a,20.62,0,-290,25.7,0,-290,2.45,gun,8,1.79)
        for s in (-1,1):
            line(a,12.4,s*1.68,-290+s*6.39,22.6,s*1.58,-290+s*1.32,.64,rail,.55)
            box(a,15.37,s*2.46,-290,.61,.78,3.8,carbon,.16)
            box(a,15.79,s*2.46,-290,.29,.47,.46,beacon)
            box(a,19.1,s*2.23,-290,4.14,.44,1.88,gun,.14)
            box(a,19.1,s*2.48,-290,3.84,.11,.48,carbon)
        D.mast(a,24,0,-290,48,0,-290,1.58,1.76,rail,10,.255)
        for j in range(11):
            r=34.38+j*1.25
            box(a,r,0,-290,.93,2.4,2.8,P([gun,blu,gun]),.19)
            box(a,r,-1.24,-290,.24,.25,2.07,inox)
            box(a,r,1.24,-290,.24,.25,2.07,inox)
        box(a,47.8,0,-290,1.14,2.3,2.5,gun,.26)
        box(a,48.36,0,-290,.27,1.48,1.45,beacon,.12)
        box(a,48.25,0,-288.68,.47,.61,.28,beacon)
    for z,r in [(-304,10.9),(-301.4,11.7),(-282,11.01),(-279.7,10.78),
                (-275,10.2),(-259.4,11.52),(-248,10.81),(-234,11.3)]:
        ring(r,z,.48,alloy,64)
        ring(r,z+.74,.142,rail,64)
        ring(r,z-.63,.13,brass,64)
    # The polygonal service bay seen in silhouette during the first eclipse.
    # The camera can pass between the central fittings and the outboard rack.
    for i in range(7):
        a=(i+.5)*tau/7
        b=a+tau/7
        for z in (-231,-205,-182):
            for dz in (-.62,.62):
                g.beam(p(a,37.2,z+dz),p(b,37.2,z+dz),.69,gun)
                g.beam(p(a,36.4,z+dz),p(b,36.4,z+dz),.18,rail)
            for j in range(8):
                q=(j-3.5)*4
                box(a+pi/7,33.33,q,z,1.22,3.98,1.64,P(coats))
                box(a+pi/7,32.7,q,z,.27,1.76,.29,P([carbon,cabin,alloy]))
        for s in (-1,1):
            D.mast(a,11.5,0,-205+s*28,37,0,-205+s*23,2.22,2.11,alloy,8,.35)
            line(a,12,0,-205+s*17,33,0,-205+s*23,.76,gun)
            D.mast(a,35.8,s*3.75,-231,35.8,s*3.75,-182,1.35,1.44,inox,10,.23)
            line(a,36,s*5.1,-231,36,s*5.1,-182,.15,rail)
        box(a,36.55,0,-206.4,2.89,6.6,49,carbon,.64)
        for j in range(7):
            z=-227+j*6.81
            box(a,34.63,0,z,2.79,6.21,6.23,P(coats),.31)
            for k in range(7):
                box(a,33.21,0,z+(.73*k-2.2),.23,4.93,.53,carbon)
            for s in (-1,1):
                box(a,33,2.62*s,z,.77,.46,6.28,brass if not j else alloy)
            box(a,32.99,-2,z,.14,.31,2.02,P([gun,carbon,cabin]))
        for j in range(3):
            z=-226+j*20
            for s in (-1,1):
                box(a,36.4,s*6.37,z,4.91,4.58,8.08,gun,.45)
                box(a,33.95,s*6.37,z,1.38,3.52,7.41,blu,.42)
                box(a,33.13,s*6.37,z,.28,.83,2.37,P([alloy,warm,cold]))
        for k in range(5):
            box(a,11.22,0,-229+k*10,3.62,6.6,9.5,P(coats),.49)
            box(a,13.05,0,-229+k*10,.62,5.1,8.2,alloy,.2)
            for x in (-2.7,2.7):
                box(a,12.39,x,-229+k*10,1.63,.72,5.96,carbon)
                box(a,13.37,x,-229+k*10,.45,.29,1.55,cabin if k%3==0 else brass)
        for s in (-1,1):
            pipe(a,10.22,s*3.72,-237,10.22,s*3.72,-173,.54,inox)
            pipe(a,10.65,s*4.21,-237,10.65,s*4.21,-173,.29,brass)
        # Seven rounded pressure caps. Concentric grooves are modelled so
        # their rim highlights survive the rolling flypast.
        pipe(a,10,0,-180,10,0,-159,4.25,alloy,28)
        pipe(a,10,0,-159,10,0,-157,4.25,inox,28,3.71)
        pipe(a,10,0,-157,10,0,-156.1,3.71,blu,28,2.21)
        pipe(a,10,0,-156.1,10,0,-155.71,2.21,tile,28,1.37)
        pipe(a,10,0,-155.71,10,0,-155.3,1.37,gun,24)
        pipe(a,10,0,-155.29,10,0,-155.2,.81,alloy,16)
        for z,r,w,m in [(-176,4.33,.26,gun),(-170,4.26,.18,inox),(-161,4.39,.46,carbon),
                        (-159.62,4.32,.16,rail),(-157,3.75,.21,gun),(-156.8,3.29,.12,foil),
                        (-156,2.13,.12,rail),(-155.5,1.4,.14,alloy)]:
            g.torus(p(a,10,z),r,w,m,28,6)
        for j in range(20):
            b=a+tau*j/20
            g.box(add(p(a,10,-157.2),p(b,4.04,0)),(.52,.24,.37),P([inox,gun,gun]),b)
        for s in (-1,1):
            line(a,13.46,s*2.48,-179,13.46,s*2.48,-158,.67,gun)
            box(a,13.68,s*2.48,-157.77,.41,.32,.34,beacon)
        for j in range(5):
            box(a,14.2,0,-175.69+j*3.28,.75,2.8,2.72,P(coats),.27)
    # Smooth bearing collars along the central trunk.
    for z,r in [(-154,8.14),(-148,8.55),(-141,8.55),(-135,7.7),(-117,7.16),(-105,9.29),
                (-96,10.58),(-89,10.53),(-80,10.5),(-72,12.13),(-66,12.2),
                (-60,11.81),(-52,9.3),(-32,9.3),(-18,12.32),(-11,12.45),
                (-6,11.42),(3,11.2),(8,10.84),(14,8.96),(20,7.21)]:
        drum(r,z-1,z+1,gun)
        ring(r,z-.76,.22,foil,72)
        ring(r,z+.64,.33,alloy,72)
        ring(r+.16,z-.21,.12,cabin if z in (-148,-66,3,14) else inox,72)
    for i in range(14):
        a=tau*i/14
        for r,z,w,h in [(7.78,-145,2.3,3.1),(6.82,-120,1.91,15.3),(10.19,-99,2.6,5.41),
                        (10.31,-92,2.7,4.21),(11.73,-69.18,2.86,4.23),(9.11,-42,2.37,16.31),
                        (10.51,-1.25,3.16,6.75),(10.17,5.76,3.12,3.36)]:
            box(a,r,0,z,.93,w,h,P(coats),.21)
            box(a,r+.51,0,z,.22,w*.64,h*.73,P([carbon,gun,inox]),.09)
            if i%2==0:
                box(a,r+.69,0,z,.16,.46,h*.57,P([cabin,dome,apricot,alloy]))
        for x in (-.72,.72):
            pipe(a,7.83,x,-133,7.83,x,-110,.136,inox,6)
            pipe(a,11.36,x,-95,11.36,x,-82,.255,alloy,6)
            pipe(a,9.63,x,-52,9.63,x,-29,.146,foil,6)
        if i%2==0:
            box(a,10.94,0,-87,1.79,2.2,5.11,gun,.19)
            box(a,11.86,0,-87,.43,1.21,3.57,cold)
    # Main structural flare. The black grooves between sloping panels are
    # crossed by real tubes that cast distinct diagonal shadows on flyby.
    for i in range(7):
        a=(i+.5)*tau/7
        box(a,12.26,0,-66,4.85,6.42,9.45,gun,.53)
        D.mast(a,12,0,-70,80,0,-7,3.96,3.2,rail,19,.46)
        for s in (-1,1):
            line(a,13,2.22*s,-70,80,2.22*s,-7,.32,inox,.49)
            line(a,14,2.05*s,-73,81,2.05*s,-10,.25,gun,.25)
            line(a,12,1.32*s,-67,79,1.32*s,-4,.16,rail)
        for j in range(14):
            t=j/14;s=(j+.976)/14
            line(a,12+68*t,0,-70+63*t,12+68*s,0,-70+63*s,2.77,P([blu,alloy,gun]),1.74)
            if j in (0,1,2,6,13):
                line(a,12+68*t,0,-70+63*t,12+68*s,0,-70+63*s,4.18,gun,3.14)
        for j in range(3):
            line(a,12,0,-64+j*1.76,22,0,-54.8+j*1.76,.56,inox,1.07)
        D.mast(a,11,0,-17,43,0,-5,2.21,2.66,alloy,8,.33)
        line(a,12,0,-26,74,0,-5,1.07,gun,.88)
        for s in (-1,1):
            line(a,12,.73*s,-31,80,4.23*s,-9,.13,rail)
            line(a,12,.73*s,-56,78,6.84*s,-10,.11,rail)
        box(a,23,0,-59.2,1.77,5.19,1.87,gun,.21)
        box(a,23,0,-58.16,1.37,4.08,.59,cold)
        line(a,72,0,-7,84,0,-12,2.36,gun)
        box(a,76,0,-10,8.6,5.44,3.25,alloy,.45)
        box(a,76,0,-11.76,3.94,3.84,.23,warm)
    service_lines(g)
    utility(g)
    fit_spine(g)


def utility(g):
    D=Detail(g,680)
    B,T,L,P=D.box,D.pipe,D.line,D.pick
    # Intermittent shock blankets on the spine. In the gaps the old
    # louvres, pressure lines and valve banks are left open for inspection.
    for i in range(7):
        a=(i+.5)*tau/7
        paint=P(enamel)
        for z,r,h,w in [(-320,12.33,4.35,5.14),(-304,13.56,6,7.15),
                        (-267,11.47,9,6.77),(-241,12.71,5.98,5.8),
                        (-219,13.78,8.29,5.62),(-198,13.79,7.18,6.88),(-168,14.47,7.76,5.94),
                        (-146,8.99,5.45,5.47),(-127,7.99,6.77,4.67),
                        (-115,8.12,4.33,4.85),(-91,11.57,5.58,7.11),
                        (-77,12,4.12,7.11),(-59,12.06,5.58,7.11),
                        (-48,10.5,8.74,5.65),(-33,10.46,6.25,5.43),
                        (-21,11.85,5.33,5.73),(-9,12.38,3.29,7.51),(8,11.38,3.44,5.03)]:
            if (int(z)+i)%5==0:continue
            m=(i+int(z))%4
            B(a,r-.41,0,z,1.28,w,h,kevlar,.22)
            B(a,r+.31,0,z,.29,w-.36,h-.39,P(enamel) if m==1 else matte,.046)
            if m==0:
                blanket(D,a,r+.5,0,z,h-.82,w-.84,'side',8,9)
                for j in (-1,1):
                    B(a,r+.81,j*w*.23,z,.14,.12,h-.64,gun)
            elif m==1:
                B(a,r+.51,0,z+.19*h,.14,w-.55,.24*h,carbon)
                for j in range(5):
                    B(a,r+.59,(j-2)*w*.129,z+.19*h,.143,w*.116,.216*h,P([inox,gun,alloy]))
                B(a,r+.51,0,z+.341*h,.13,w-.62,.088,brass)
                B(a,r+.51,0,z-.18*h,.11,w*.6,.26*h,carbon)
                for k in range(6):
                    B(a,r+.59,(k-2.5)*w*.084,z-.18*h,.09,w*.053,h*.17,
                      P([glass,glass,apricot,warm]))
            elif m==2:
                B(a,r+.52,0,z,.21,w*.48,h*.69,gun)
                for j in range(10):
                    B(a,r+.71,0,z+(j-4.5)*h*.06,.24,w*.41,h*.032,alloy)
            else:
                # A real pressure lock with a heat shield, black gasket,
                # inset glazing, handles and eight cam-lock dogs.
                u=min(w,h)*.343
                for rr,dx,k,coat in [(.44,.26,1.,carbon),(.69,.086,.943,inox),
                                    (.767,.061,.84,soot),(.82,.07,.708,alloy),
                                    (.88,.078,.395,rail),(.95,.052,.317,glass)]:
                    T(a,r+rr,0,z,r+rr+dx,0,z,u*k,coat,24)
                for j in range(8):
                    b=j*tau/8
                    x=u*cos(b);y=u*sin(b)
                    L(a,r+.814,.79*x,z+.79*y,r+.814,1.065*x,z+1.065*y,.139,rail,.148)
                    T(a,r+.853,x,z+y,r+.976,x,z+y,.084,gun,6)
                for s in (-1,1):
                    T(a,r+.994,.52*u*s,z-.26*u,r+.994,.52*u*s,z+.26*u,.047,brass,7)
                    for j in (-1,1):
                        B(a,r+.915,.52*u*s,z+.26*u*j,.211,.124,.11,rail)
                if h>w:
                    B(a,r+.51,0,z-.397*h,.13,w*.53,h*.087,kevlar)
                    for j in range(10):
                        B(a,r+.588,(j-4.5)*.05*w,z-.397*h,.111,.025*w,h*.073,alloy)
            for s in (-1,1):
                x=s*(w*.5-.42)
                B(a,r+.52,x,z,.14,.182,h-.78,carbon)
                T(a,r+.64,x,z-.5*h+.38,r+.64,x,z+.5*h-.38,.055,rail,7)
                for k in (-1,0,1):
                    B(a,r+.636,x,z+.305*h*k,.224,.276,.141,alloy)
                for k in (-1,1):
                    t=z+k*(h*.5-.49)
                    B(a,r+.595,x,t,.21,.39,.37,gun)
                    T(a,r+.693,x,t,r+.775,x,t,.115,foil,6)
                    B(a,r-.432,s*w*.497,z+k*h*.216,.856,.118,h*.39,P(coats))
                    for j in (-1,1):
                        B(a,r-.35,s*w*.514,z+k*h*.216+.141*h*j,1.06,.108,.063,inox)
        # Gangways and exposed one-person airlocks in the rear frame.
        for s in (-1,1):
            B(a,33.61,s*5.94,-204,3.16,3.78,34,gun,.49)
            for j in range(6):
                z=-218+j*5.38
                B(a,31.83,s*5.94,z,.81,3.32,4.95,paint if j!=3 else blaze,.21)
                B(a,31.31,s*5.94,z,.32,2.66,1.92,kevlar,.16)
                for k in range(4):
                    B(a,31.09,s*5.94+(k-1.5)*.53,z,.22,.32,1.16,
                      P([cabin,glass,apricot,glass]))
        # Large paired heat rejection fins run along the sides of the
        # service bay. Their outer face reads as blue bands in silhouette.
        for j in range(4):
            z=-225+12*j
            B(a,39,0,z,1.13,11.62,11.46,kevlar,.17)
            for k in range(3):
                B(a,39.61,(k-1)*3.76,z,.27,3.61,11.15,P([marine,panel,cell]))
                for m in range(8):
                    B(a,39.77,(k-1)*3.76,z+(m-3.5)*1.36,.12,3.61,.056,bus)
        for s in (-1,1):
            B(a,40,s*5.8,-207,.81,1.04,48.62,matte)
            B(a,40,s*5.8,-181.5,1.41,1.31,2.14,blaze)
            B(a,40,s*5.8,-180.26,.75,.58,.46,beacon)
            for j in range(3):
                B(a,23+j*2.06,s*1.34,-290,1.2,.44,3.23,oxide if j==1 else bone,.12)
        # Offset dish receivers on the far end of the seven antennas.
        if i%2==1:
            T(a,45,0,-290,45,0,-285.62,.63,rail,12)
            T(a,45,0,-285.62,45,0,-283.93,.91,bone,20,3.73)
            T(a,45,0,-283.93,45,0,-283.65,3.73,alloy,20)
            T(a,45,0,-283.65,45,0,-283.42,3.36,dust,20)
            T(a,45,0,-283.42,45,0,-281,.187,brass,8)
            for k in (-1,1):
                L(a,45,3*k,-283.45,45,0,-281,.12,rail)
            B(a,45,0,-280.96,.68,.83,.61,beacon)
        # Thermal cladding along the flaring buttresses.
        for j in (2,4,5,8,9,10,13):
            r,z=13+4.44*j,-69+4.13*j
            L(a,r,0,z,r+4.18,0,z+3.87,4.44,P([paint,gun,indigo,aqua,alloy]),3.27)
            if j in (2,8):L(a,r,0,z,r+.35,0,z+.323,4.57,rail,3.44)
            for s in (-1,1):
                L(a,r,s*2.43,z,r+4.18,s*2.43,z+3.87,.16,gun,2.15)
    for z,r in [(-312,12.7),(-241,12.6),(-138,8.36),(-99,11.18),
                (-72,12.55),(-49,10.59),(-31,10.19),(-10,12.87),(5,11.48)]:
        D.arc(r,z,.58,.55,gun,96)
        D.arc(r,z+.48,.51,.25,rail,96)


def fit_spine(g):
    """Interleaved lines, cryostat ends, feeder housings, gussets and fasteners."""
    D=Detail(g,341)
    B,T,L,P=D.box,D.pipe,D.line,D.pick
    for i in range(7):
        a=(i+.5)*tau/7
        # Flanged roots on the spoke aerials. The narrow bars run along
        # the cone generators, with tension clamps over the feeder cables.
        for r,h,w,m in [(15.4,3.09,.55,gun),(16.05,2.99,.15,foil),
                        (17.34,2.85,.34,carbon),(17.68,2.782,.087,brass),
                        (20.31,2.51,.45,gun),(20.71,2.56,.16,rail),
                        (21.31,2.49,.08,inox),(22.44,2.36,.43,matte),
                        (24.51,2.09,.19,rail)]:
            T(a,r,0,-290,r+w,0,-290,h,m,24,h-.14*w)
        for j in range(16):
            b=j*tau/16
            x=sin(b);h=cos(b)
            L(a,15.87,x*2.951,-290+h*2.951,20.35,x*2.285,-290+h*2.285,
              .152 if j%3 else .37,P([alloy,gun,soot,inox]),.109)
            T(a,15.8,x*3,-290+h*3,16.05,x*3,-290+h*3,.095,rail,6)
        for s in (-1,1):
            z=-290+4.55*s
            B(a,15.483,0,z,.162,4.91,2.51,carbon)
            for j in range(11):
                B(a,15.638,(j-5)*.392,z,.254,.251,2.13,P([alloy,alloy,gun]))
            for k in (-1,1):
                B(a,15.596,0,z+1.15*k,.274,4.78,.128,inox)
                x=3.544*k
                B(a,12.356,x,z,3.57,.229,6.31,carbon)
                for u in range(3):
                    B(a,11.285+u*1.07,x+.135*k,z,1.02,.173,5.85,P([gun,aqua,dust]))
                for j in (-2,-1,0,1,2):
                    B(a,12.325,x+.23*k,z+j*1.287,3.39,.19,.08,inox)
            for j in (-1,0,1):
                x=s*(3.14+j*.24)
                T(a,12.6,x,-298.43,12.6,x,-294.29,.093,inox,7)
                T(a,12.6,x,-294.29,15.35,x,-291.09,.093,inox,7)
                T(a,15.35,x,-291.09,19.7,x-.63*s,-291.09,.093,foil,7)
            for j in range(9):
                B(a,17.36+j*.373,2.61*s,-290,.156,.15,.817,alloy)
        # Access gutter between the pressure collars, with stepped returns
        # at each union. The camera first looks almost along this channel.
        b=i*tau/7
        for r,z,h in [(9.14,-324,11.5),(11.08,-293,24.87),(9.49,-264,23.82),
                      (11.098,-206,50.72),(9.25,-144,13.7),(7.72,-119,16.8),
                      (11.109,-91,16.73),(10.034,-41,19.71),(11.826,-3,21)]:
            B(b,r-.412,0,z,1.289,2.07,h,gun)
            for j in (-1,0,1):
                T(b,r+.32,.51*j,z-h*.499,r+.32,.51*j,z+h*.499,.142 if j else .246,
                  foil if j==1 else brass if j==-1 else matte,8)
            count=ceil(h/5.38)
            for k in range(count):
                u=z+h*((k+.5)/count-.5)
                y=h/count
                B(b,r+.509,0,u-.413*y,.354,2.14,.233,alloy)
                for s in (-1,1):
                    B(b,r+.639,s*.847,u-.413*y,.276,.258,.377,rail)
                if (i+k)%3:
                    w=.427 if k%2 else .23
                    B(b,r+.666,0,u,.19,1.991,.623*y,P([aqua,alloy,blu,gun,dust]))
                    B(b,r+.767,.712, u,.09,.163,.606*y,rail)
                    B(b,r+.782,-.46, u+.203*y,.068,.68,w,P([tile,carbon,oxide]))
                elif h>=16:
                    T(b,r+.32,0,u-.209*y,r+.32,0,u+.209*y,.31,alloy,10)
                    for s in (-1,1):
                        T(b,r+.32,0,u+.168*y*s-.061,r+.32,0,u+.168*y*s+.061,.37,inox,8)
        # Individually fastened cryostat lids. The offset service handle
        # arches over the dark optical port. Nested gaskets catch rim light.
        for z,h,w,m in [(-155.24,1.06,.09,rail),(-155.19,.835,.086,carbon),
                        (-156.213,2.753,.093,gun),(-156.507,3.123,.064,inox)]:
            g.torus(p(a,10,z),h,w,m,32,5)
        T(a,10,0,-155.206,10,0,-155.125,.788,glass,32)
        T(a,10,0,-155.125,10,0,-155.068,.364,indigo,16)
        for j in range(16):
            b=a+(j+.5)*tau/16
            def at(r,z,x=0):
                return add(p(a,10,z),p(b,r,0,x))
            g.beam(at(3.49,-156.68),at(2.23,-155.934),.556 if j%2 else .292,P(coats),.185)
            g.beam(at(2.076,-155.907),at(1.432,-155.594),.187,rail,.113)
            g.cyl(at(3.38,-156.72),at(3.38,-156.455),.096,foil,6)
            g.cyl(at(1.213,-155.344),at(1.213,-155.169),.072,foil,6)
            if j%4==1:
                g.box(at(3.89,-156.841),(.789,.616,.51),matte,b)
                g.box(at(3.87,-156.546),(.334,.364,.102),cabin,b)
        for s in (-1,1):
            T(a,10+.932*s,0,-155.45,10+.932*s,0,-154.842,.092,inox,8)
            T(a,13.891,1.618*s,-163.87,13.891,1.618*s,-158.419,.183,gun,9)
            T(a,13.891,1.618*s,-158.419,12.18,1.618*s,-156.141,.183,alloy,9)
            for k in range(3):
                T(a,13.891,1.618*s,-162+.951*k,13.891,1.618*s,-161.84+.951*k,.244,rail,8)
        T(a,9.068,0,-154.844,10.932,0,-154.844,.09,rail,8)
        # Continuous cleats on the raking support members, plus individual
        # overlapping heat panels and cross-ties along the return skin.
        for s in (-1,1):
            for j in range(3):
                dz=.54*(j-1)
                L(a,13,s*2.544,-69+dz,40,s*2.544,-43.986+dz,.167,P([alloy,inox,rail]))
            for j in range(10):
                r=13+2.47*j
                z=-70+(r-12)*63/68
                L(a,r,s*2.68,z-.937,r,s*2.68,z+1.13,.167,alloy,.212)
                L(a,r-1.24,s*1.12,z+1.488,r+1.116,s*1.12,z+3.676,
                  2.12,P([gun,alloy,aqua,mica,matte,rail]),.171)
                L(a,r+1.23,s*1.12,z-1.49,r+3.59,s*1.12,z+.691,
                  2.09,P(coats),.16)
                if j<6:
                    for k in (-1,1):
                        T(a,r,s*2.51,z+.755*k,r,s*2.83,z+.755*k,.095,foil,6)
                    L(a,r-1.11,s*1.857,z+1.727,r+.987,s*1.857,z+3.669,.119,rail)


def service_lines(g):
    D=Detail(g,7719)
    box,line,pipe,ring,P,U=D.box,D.line,D.pipe,D.ring,D.pick,D.u
    # Secondary scale: small bundles of wiring bridge panel breaks, while
    # insulated lines are held off the skin on metal brackets.
    for i in range(7):
        a=(i+.5)*tau/7
        for z,r,d in ((-314,12.79,7.9),(-296,14.17,3.88),(-284,14.17,3.71),
                      (-312.9,12.8,2.3),(-273,11.24,3.26),(-242,11.54,5.41),
                      (-172,14.92,5.86),(-163,14.92,4.81),(-67,14.84,3.92)):
            box(a,r,0,z,.24,2.56,d,gun,.08)
            box(a,r+.13,0,z,.11,2.18,d*.92,carbon)
            for j in range(9):
                box(a,r+.24,0,z+(j-4)*d*.093,.19,1.92,d*.04,P([alloy,inox,gun]))
            for s in (-1,1):
                box(a,r+.16,s*1.37,z,.22,.21,d-.14,inox)
                box(a,r+.22,s*1.65,z+d*.29,.26,.27,.54,brass)
                box(a,r+.39,s*1.65,z+d*.29,.16,.14,.32,P([cabin,carbon,apricot]))
        # Cabling visible across the swept-back strut roots.
        for s in (-1,1):
            for j in range(3):
                x=(1.17+.3*j)*s
                for r,z,z2 in [(11.58,-277,-250),(12.98,-319,-300),
                               (13.74,-232,-184),(14.94,-177,-159)]:
                    pipe(a,r,x,z,r,x,z2,.128,[alloy,inox,brass][j],7)
                    for f in (.11,.26,.73,.92):
                        q=z+f*(z2-z)
                        box(a,r,x,q,.38,.31,.26,P([gun,brass,alloy]))
                # Mast handrail and the bent hydraulic feeds on either side.
                z=-290+(j-1)*.45
                x0=s*(2.19+.19*j)
                path=[(10.58,x0,z-4.76),(14.11,x0,z-2.33),(16.55,x0,z),
                      (21.66,x0,z),(26.14,s*1.54,z),(31.44,s*1.54,z)]
                for (r,x,u),(r2,x2,v) in zip(path,path[1:]):
                    pipe(a,r,x,u,r2,x2,v,.119,[foil,alloy,brass][j],8)
                    box(a,r,x,u,.46,.48,.42,gun,.085)
            line(a,18.4,s*1.9,-287.66,29.6,s*1.22,-288.2,.22,rail)
            line(a,18.4,s*1.9,-292.34,29.6,s*1.22,-291.8,.22,rail)
            for j in range(5):
                box(a,26+j*1.75,s*1.16,-290,.33,.48,2.83,alloy)
                box(a,26+j*1.75,s*1.42,-290,.27,.14,1.04,cabin if j%2 else gun)
            for z in (-231,-205,-182):
                box(a,32.7,s*2.44,z,2,2.28,2.68,gun,.23)
                box(a,31.61,s*2.44,z,.43,1.53,1.91,alloy,.13)
                for j in range(3):
                    box(a,31.36,s*2.44,z+.44*(j-1),.11,1.02,.23,dome)
                pipe(a,32.16,s*4.83,z-3.11,32.16,s*4.83,z+3.11,.36,alloy,10)
        # Additional working faces on each tank's domed end. A ladder and
        # paired indicators make the pressure locks legible in silhouette.
        for j in range(8):
            t=a+tau*j/8
            u=p(a,10,-156.04)
            for r0,r1,z0,z1,c in [(1.46,2.19,.51,.051,gun),(2.19,3.74,.051,-.96,alloy)]:
                g.beam(add(u,p(t,r0,z0)),add(u,p(t,r1,z1)),.13,c,.11)
            m=warm if j==3 else dome if j%2 else cabin
            g.box(add(u,p(t,3.71,-.77)),(.48,.56,.23),carbon,t)
            g.box(add(u,p(t,3.71,-.62)),(.21,.38,.13),m,t)
        pipe(a,10,0,-155.25,10,0,-155.151,.77,carbon,24)
        pipe(a,10,0,-155.15,10,0,-155.07,.47,dome,24)
        for j in range(9):
            box(a,14.47,1.93,-171.6+j*1.11,.42,1.03,.15,foil)
        # Bundles running on the outside of the large sloping struts.
        for s in (-1,1):
            for j in range(3):
                x=s*(2.22+.186*j)
                line(a,13,x,-69+j*.49,79,x,-7.75+j*.49,.11,[alloy,foil,gun][j])
            for j in range(17):
                t=(j+.5)/17
                r,z=12.8+66*t,-69.1+61*t
                line(a,r-.5,s*2.42,z+.5,r+.5,s*2.42,z-.5,.49,gun,.22)
                if j%3==0:
                    box(a,r,s*2.68,z,.44,.21,.5,dome)
        # Lateral hatches and control strips outside the camera corridor.
        for j in range(5):
            z=-229+10*j
            box(a,13.47,0,z,.27,2.18,6.91,gun,.13)
            box(a,13.65,.54,z,.13,.61,6.18,alloy)
            for k in range(6):
                box(a,13.72,-.31,z+(k-2.5)*.73,.17,.55,.29,
                    P([carbon,alloy,cabin,apricot]))
    # Detailed ring couplings on the uninterrupted part of the spindle.
    for i in range(28):
        a=tau*i/28
        for z,r in [(-149,8.5),(-134,7.42),(-112,7.11),(-104.8,9.8),(-85,10.99),
                    (-76,11.45),(-62,12.2),(-51,9.4),(-31,9.57),(-13.7,12.28),
                    (-5.2,11.81),(1.63,11.47),(8.6,11.01),(14.4,9.34),(20.55,7.57)]:
            box(a,r,0,z,.52,.94,1.43,P(coats),.09)
            for s in (-1,1):
                box(a,r+.28,.31*s,z,.12,.11,1.14,rail)
            box(a,r+.34,0,z,.19,.33,.81,P([gun,carbon,gun,cabin,brass]))
        for z,r,d in [(-143.8,8.41,2.1),(-119,7.12,13.3),(-92.7,10.93,4.1),
                      (-41,9.91,13.1),(-.91,11.46,4.01),(6,10.92,2.76)]:
            tube=P([rail,alloy,foil])
            pipe(a,r,.29,z-d*.5,r,.29,z+d*.5,.105,tube,6)
            pipe(a,r,.61,z-d*.5,r,.61,z+d*.5,.089,gun,6)
            for s in (-1,1):
                box(a,r,.44,z+d*.32*s,.34,.79,.27,alloy)
            if (i+int(z))%4==0:
                box(a,r,-.36,z,.41,.69,d*.86,gun)
                for j in (-1,0,1):
                    box(a,r+.26,-.36,z+d*.23*j,.14,.34,d*.16,P([cabin,cold,dome,carbon]))
    for z,r in [(-120,7.56),(-97,10.89),(-88,11.42),(-54,10.65),(-37,10.39),
                (-28,9.78),(-21,11.99),(-14.8,12.96),(-2.78,11.41),
                (2.93,11.79),(6.88,11.49),(11.67,10.3),(18.11,8.21)]:
        ring(r,z,.12,rail)
        ring(r,z+.31,.107,gun)
        ring(r,z+.61,.084,brass if z<0 else inox)


def wheel(g):
    D=Detail(g,114)
    box,line,pipe,ring,U,P=D.box,D.line,D.pipe,D.ring,D.u,D.pick
    # The outer collision guard is a hollow triangular-section truss.
    # Its very thin silhouette is deliberately separated from the dense,
    # bright window bands of the pressure decks.
    for r,z,w,d,m in [(99.7,-9.5,.48,.51,kevlar),(99.7,9.5,.48,.51,gun),
                      (97,-12.95,.26,.32,gun),(97,12.95,.34,.43,matte),
                      (93,-9.5,.38,.42,alloy),(93,9.5,.41,.45,gun),
                      (99.69,0,.4,.38,gun),(90.4,0,.48,.51,rail),
                      (91.6,-6.21,.54,.84,alloy),(91.6,6.21,.54,.84,alloy)]:
            D.arc(r,z,w,d,m,192)
    for i in range(64):
        a=tau*i/64;b=a+pi/64;c=a+tau/64
        for s in (-1,1):
            for start,end,w,m in [
                (p(a,99.67,s*9.5),p(b,99.67,0),.22,alloy),
                (p(b,99.67,0),p(c,99.67,s*9.5),.22,rail),
                (p(a,99.67,s*9.5),p(b,93,s*9.5),.26,inox),
                (p(b,93,s*9.5),p(c,99.67,s*9.5),.28,rail),
                (p(a,99.67,s*9.5),p(a,97,s*12.96),.31,alloy),
                (p(a,97,s*12.96),p(a,93,s*9.5),.32,rail),
                (p(a,93,s*9.5),p(a,91.6,s*6.21),.35,alloy),
                (p(a,91.6,s*6.21),p(a,86.1,s*4.38),.49,gun),
                (p(a,93,s*9.5),p(b,90.4,0),.2,gun),
                (p(b,90.4,0),p(c,93,s*9.5),.2,inox)]:
                g.beam(start,end,w,kevlar if i%4==0 else matte if m==rail else gun)
            if i%2==0:
                box(a,96.83,0,12.96*s,.83,.87,.84,gun,.12)
            if i%4==0:
                box(a,95.5,0,9.5*s,6.11,1.29,1.1,gun,.14)
                box(a,96.85,0,13.44*s,.63,.38,.21,beacon if i%8==0 else cabin)
        if i%4==1:
            box(a,99.33,0,0,1.1,5.38,6.95,blu,.24)
            for j in range(8):
                box(a,99.91,0,(j-3.5)*.8,.14,4.91,.44,gun)
        if i%8==0:
            box(a,94.31,0,0,5.13,2.47,18.26,carbon,.34)
            box(a,97.21,0,0,2.4,3.47,9.54,alloy,.36)
            box(a,98.56,0,0,.35,1.39,2.69,'glass')
            box(a,98.8,0,0,.35,.42,1.86,cabin)
        else:
            line(a,94.4,0,-9.5,94.4,0,9.5,.14,rail)
    # The main toroidal pressure vessel has split decks fore and aft.
    D.arc(83.7,0,8.12,9.16,gun,192,bevel=1.14)
    D.arc(86.4,0,4.25,8.3,carbon,192)
    D.arc(80,0,2.14,12,blu,192,bevel=.55)
    for s in (-1,1):
        for r,z,w,h,m in [(88.5,3.21,.53,.55,inox),(87,4.68,.53,.41,rail),
                          (78.94,5.4,.53,.46,rail),(78.63,4.51,.36,.46,gun),
                          (78.77,1.62,.34,.66,gun),(82.83,5.81,.41,.48,aqua),
                          (86.42,5.2,.25,.33,brass),(87.96,4.94,.28,.36,inox)]:
            D.arc(r,z*s,w,h,m,192)
        ring(85.8,s*5.32,.24,alloy,144)
        ring(78.59,s*3.8,.12,inox,144)
    for i in range(72):
        a=tau*i/72
        box(a,85.8,0,0,5.52,7.04,10.08,P([gun,blu,aqua,'dark']),.41)
        box(a,88.56,0,0,.82,6.56,5.18,alloy,.21)
        box(a,89.04,0,0,.31,6.31,4.42,carbon)
        box(a,79.2,0,0,1.16,6.48,8.39,gun,.27)
        for s in (-1,1):
            # Separate illuminated windows with real metal mullions.
            D.band(a,80.67,6.24*s,6.81,2.24,.98,P([alloy,aqua,blu]),4,.23)
            D.band(a,83.43,5.62*s,6.96,3.29,1.49,P([gun,blu,gun]),4,.32)
            box(a,84.2,0,6.38*s,1.67,6.92,.62,P(coats),.14)
            box(a,85.37,0,5.53*s,.56,6.14,.44,inox)
            for j in range(8):
                x=(j-3.5)*.765
                box(a,80.52,x,6.81*s,.58,.53,.18,P(lights) if i%4 else glass)
                box(a,78.49,x,2.8*s,.29,.48,.87,P([carbon,apricot,cabin,carbon]))
                if s==1 or j%2:
                    box(a,81.28,x,6.83*s,.22,.48,.14,P([gun,dome,cabin]))
                box(a,89.24,x,1.23*s,.24,.47,.65,P([carbon,apricot,gun,warm]))
            for j in range(4):
                x=(j-1.5)*1.64
                box(a,83.62,x,6.89*s,1.89,1.53,U(.32,.77),P(coats))
                if s==1:
                    box(a,83.73,x,7.33,.46,.72,.15,P([carbon,apricot,aqua,dome]))
            for x in (-3.25,3.25):
                line(a,81.06,x,6.56*s,88.43,x,4.61*s,.16,rail)
        if i%3==0:
            box(a,86.33,0,5.72,4.67,5.44,3.32,alloy,.47)
            box(a,86.61,0,7.47,3.67,4.35,.64,blu,.21)
            for j in (-1,0,1):
                box(a,86.61,j*.98,7.85,3.34,.47,.33,gun,.09)
            for s in (-1,1):
                box(a,88.81,s*2.5,6.16,.53,.64,.53,beacon if i%9==0 else cabin)
        if i%6==0:
            # Lifeboat umbilicals interrupt the ring's repeated pattern.
            box(a,79.58,0,0,4.18,3.31,15.76,gun,.32)
            box(a,78.23,0,7.86,2.14,2.46,1.19,alloy,.21)
            D.strip(a,78.23,0,8.46,1.37,1.93,.13,cold)
            for s in (-1,1):
                pipe(a,76.75,s*1.2,-6,76.75,s*1.2,6,.71,alloy,10)
                pipe(a,76.75,s*1.2,6,76.75,s*1.2,6.77,.74,cabin,10,.46)
    # Deep, mostly open spoke field. A few very substantial paired lift
    # trunks carry the large machinery. Dozens of fine stays catch the sun.
    D.arc(44.61,-3.11,3.81,4.16,gun,144,bevel=.62)
    D.arc(43.2,-.82,.84,.72,inox,144)
    D.arc(46.2,-.91,.61,.68,rail,144)
    D.arc(45.12,-6.12,1.82,2.69,alloy,144)
    for i in range(48):
        a=tau*i/48
        b=a+pi/48
        box(a,45.52,0,-2.43,3.66,2.64,4.93,gun,.34)
        box(a,46.85,0,.24,2,1.66,.54,alloy)
        box(a,46.84,0,.59,.97,.88,.18,P(lights))
        if i%4==0:
            D.mast(a,46,0,-2,78.69,0,-2,2.16,3.48,inox,9,.25)
            line(a,45.6,0,-2,78,0,-2,1.28,gun,2.65)
            for s in (-1,1):
                line(a,46,s*.51,-.61,78,s*.51,-.61,.19,brass if i%3 else cabin)
                line(a,46,s*1.69,-.49,78,s*1.69,-.49,.16,rail)
            for j in range(4):
                box(a,50+j*7.3,0,-1.72,1.26,2.84,4.39,gun,.15)
                box(a,50+j*7.3,0,.56,.78,1.33,.23,dome)
        else:
            for s in (-1,1):
                line(a,46,s*.36,-1.27,78.75,s*.72,4.55,.144,rail)
                line(a,46,s*.36,-4.77,78.75,s*.72,-4.55,.133,inox)
                line(b,46,0,-2.42,78.75,s*2.52,2.2*s,.084,rail)
            if i%2==0:
                for j in range(6):
                    line(a,46+j*5.4,.41,-1.54+j*.93,46+(j+1)*5.4,-.47,.93*j-.61,.12,alloy)
        for s in (-1,1):
            g.beam(p(a,45.81,-3),p(b+s*pi/48,78.83,s*4.2),.085,inox)
        if i%3==0:
            box(a,77.37,0,0,3.52,2.95,9.15,alloy,.28)
            box(a,77.32,0,4.64,1.62,1.48,.43,cold)
    # Equipment rail on the forward face.
    for r,z,w,h,m in [(36.8,6,.46,.55,rail),(36.8,9,.36,.52,alloy),
                      (41.1,3,.78,.76,gun),(42,3,.18,.26,inox)]:
        D.arc(r,z,w,h,m,128)
    for i in range(48):
        a=tau*i/48;b=a+pi/48
        for u,v in [(a,b),(a+tau/48,b)]:
            g.beam(p(u,36.8,6),p(v,36.8,9),.23,rail)
        if i%2==0:
            line(a,36.8,0,6,43,0,-2,.45,alloy)
            line(a,41.1,0,3,43.42,0,-2,.55,gun)
    # A second, recessed row of hardware on the back makes the perimeter
    # read as a deep cage even while the station is still nearly face-on.
    for r,z,h,m in [(97.15,-18,.46,alloy),(92.54,-20.83,.43,rail),
                    (87.34,-19,.59,gun),(88.01,-15,.31,rail),
                    (85.18,-14.43,.48,inox)]:
        D.arc(r,z,h,h,m,192)
    for i in range(64):
        a=tau*i/64;b=a+pi/64;c=a+tau/64
        for u,v in [(a,b),(c,b)]:
            g.beam(p(u,97,-13),p(v,97.15,-18),.21,alloy)
            g.beam(p(u,92.54,-20.83),p(v,87.34,-19),.19,inox)
            g.beam(p(u,87,-19),p(v,86.3,-5),.27,gun)
        for r,z,r2,z2 in [(97,-13,97.15,-18),(97.15,-18,92.54,-20.83),
                         (92.54,-20.83,87.34,-19),(87.34,-19,85.18,-14.43),
                         (85.18,-14.43,86,-5),(85.18,-14.43,93,-9.5)]:
            line(a,r,0,z,r2,0,z2,.31,rail if i%2 else alloy)
        if i%4==0:
            box(a,91,0,-17,7.29,6.26,5.73,gun,.53)
            for j in range(3):
                box(a,94.71,(j-1)*1.84,-16.86,.57,1.54,4.28,P(coats))
                box(a,95.06,(j-1)*1.84,-16.92,.19,.28,3.21,cabin if j==1 else carbon)
            box(a,91,0,-20.46,5.7,4.07,1.81,alloy,.26)
            box(a,91,0,-21.5,.69,2.94,.25,apricot)
    # Periodic large service saddles span the small repeating cabins.
    for i in range(12):
        a=(i+.5)*tau/12
        if i%3==2:continue
        box(a,84,0,7.16,6.17,5.94,2.55,blu,.35)
        box(a,84.3,0,8.58,5.85,4.13,1.03,gun,.34)
        for k in range(9):
            box(a,84.3+(k-4)*.53,0,9.16,.25,3.76,.25,alloy)
        for s in (-1,1):
            box(a,84,3.12*s,8.41,4.25,.66,1.33,inox,.12)
            D.strip(a,81.58,3*s,8.51,1.14,.62,.22,dome)
            D.pipe(a,87.74,3*s,5,87.74,3*s,8.63,.66,gun,10)
            D.pipe(a,87.74,3*s,8.63,87.74,3*s,8.99,.41,beacon,10)
    decks(g)


def decks(g):
    D=Detail(g,9914)
    B,L,T,P=D.box,D.line,D.pipe,D.pick
    # Large discontinuous districts of the habitation ring. Blank spaces
    # between decks keep a clear through-view of the outer truss.
    for i in range(24):
        a=tau*(i+.31)/24
        base=(8.35,9.9,8.75,10.6,9.17)[i%5]
        if i in (1,5,8,16,20,22):
            # A glazed bay and an outward-facing bank of radiators.
            B(a,84,0,7.67,9.44,15.75,2.57,blu,.53)
            B(a,84,0,8.94,7.44,14.6,.75,carbon,.21)
            windows(D,a,80.85,0,9.45,14.3,18,2,.89)
            for s in (-1,1):
                array(D,a,85.55,3.62*s,9.51,5.25,6.91,4,3)
                B(a,84,7.96*s,8.41,8.04,.75,2.87,ochre if i%2 else bone,.18)
                B(a,83.22,8.49*s,9.5,2.07,.83,1.29,alloy,.23)
                B(a,83.2,8.52*s,10.31,.78,.56,.36,cold)
            continue
        D.band(a,84,base-1.54,20.48,11.82,6.22,kevlar,9,.85)
        D.band(a,83.32,base+1.61,19.97,11.11,.94,soot,7,.23)
        # Split plates on independent stand-offs. Vary size as well as
        # color between neighbouring decks, leaving the seams in shadow.
        widths=[8.7,4.86,5.42] if i%2 else [5.01,6.45,7.69]
        left=-9.85
        for j,w in enumerate(widths):
            q=a+(left+.5*w)/84
            left+=w+.31
            paint=P(enamel) if j!=1 or i%5 else gun
            top=base+2.63+D.u(-.18,.16)
            length=6.15+.66*((j+i)%3)
            B(q,85,0,top-.64,length,w,1.43,P([gun,alloy,matte]),.24)
            B(q,84.65,0,top+.083,length-1.21,w-.7,.13,paint,.043)
            for s in (-1,1):
                x=s*(w*.5-.285)
                T(q,82.134,x,top+.237,87.626,x,top+.237,.104,rail,7)
                for k in (-2,0,2):
                    B(q,84.77+k,x,top+.181,.314,.407,.431,alloy)
                    T(q,84.77+k,x,top+.379,84.77+k,x,top+.479,.084,foil,6)
                B(q,84.65,s*(w*.5-.49),top+.178,length-1.76,.074,.059,gun)
                for dx in (-1,1):
                    B(q,84.67+dx*(length*.5-1.26),s*(w*.5-.77),top+.192,.24,.24,.086,gun)
                    B(q,84.651+dx*(length*.5-.817),s*(w*.249),top+.232,.19,w*.353,.184,inox)
            for k in range(7):
                B(q,88.01,(k-3)*w*.119,top+.098,.75,w*.091,.219,P(coats))
            if (i+j)%4==0:
                B(q,84.724,0,top+.23,3.99,3.26,.185,carbon)
                for k in range(5):
                    B(q,84.73,(k-2)*.601,top+.372,3.791,.521,.214,P(coats))
                for k in (-1,1):
                    B(q,84.66+k*1.241,0,top+.51,.252,3.644,.199,rail if k<0 else scarlet)
            elif (i+j)%4==1:
                B(q,84.56,0,top+.21,3.64,w*.6,.17,matte)
                for k in range(9):
                    B(q,83.1+k*.36,0,top+.376,.21,w*.54,.19,P([gun,alloy,matte]))
            elif (i+j)%4==2:
                B(q,84.85,0,top+.25,3.97,w*.75,.24,gun)
                blanket(D,q,84.85,0,top+.39,3.72,w*.72)
            else:
                B(q,84.83,0,top+.26,3.12,3.26,.32,alloy,.11)
                T(q,84.83,0,top+.39,84.83,0,top+.84,1.38,kevlar,16,1.18)
                T(q,84.83,0,top+.85,84.83,0,top+.95,.96,inox,16)
                T(q,84.83,0,top+.95,84.83,0,top+1.036,.611,glass,16)
                for k in range(8):
                    u=k*pi/4
                    b=84.83+1.114*cos(u);x=1.114*sin(u)
                    T(q,b,x,top+.752,b,x,top+.963,.108,foil,6)
                B(q,84.83,0,top+1.073,.151,1.89,.113,rail)
            # The view from within the circle sees the illuminated facade.
            B(q,79.6,0,base+.51,3.26,w-.42,3.57,paint,.3)
            windows(D,q,79.48,0,base+2.35,w-.84,round(w*1.07),2,.74)
            for k in range(6):
                B(q,77.95,(k-2.5)*(w-.79)/6,base+.35,.21,(w-.91)/7,1.61,
                  P([glass,glass,apricot,cabin,glass]))
            B(q,89.7,0,base-.38,2.71,w*.96,4.41,paint,.44)
            B(q,91.11,0,base-.54,.23,w*.78,1.85,gun)
            for k in range(6):
                B(q,91.31,(k-2.5)*w*.122,base-.56,.17,w*.071,.96,
                  P([warm,glass,glass,lit[3],lit[5]]))
        for s in (-1,1):
            q=a+s*.1196
            B(q,84.63,0,base+.82,10.6,.71,2.76,matte,.142)
            B(q,84.63,0,base+2.38,9.61,.46,.68,brass)
            B(q,88.27,0,base+2.91,1.31,.78,.38,warm if i%2 else dome)
            B(q,80.92,0,base+2.82,.64,.77,.47,beacon)
    # Solar farms and radiator vanes occupy only a few of the radial bays.
    # The spacing is irregular so that stars remain visible through the hull.
    for i in (0,2,4,7,10):
        a=tau*i/12
        for s in (-1,1):
            L(a,48,s*1.3,1.16,77,s*1.3,4.9,.48,matte)
            L(a,48,s*1.3,2.36,77,s*1.3,6.17,.25,rail)
            for j in range(4):
                if i==4 and j<2:continue
                r=52.5+6.6*j;w=3.61+.37*j
                z=3.44+j*.71
                B(a,r,s*1.59,z-1.48,2.09,1.17,3.06,gun,.17)
                B(a,r,s*1.59,z+.23,1.26,1.12,.61,ochre if j==0 else dust,.14)
                array(D,a,r,s*(2.29+w*.5),z,5.78,w,4,3)
                B(a,r,s*(2.61+w),z,.91,.61,.89,pearl)
        D.mast(a,54,0,2.51,75,0,5.7,1.76,1.14,gun,8,.21)
    # Deep-blue thermal radiators alternate with shadowed lattice on the
    # OUTER edge, readable in profile when the camera peels away.
    for i in (1,3,4,6,9,11,13,17,18,20,21,23):
        a=i*tau/24+.018
        for j in (-1,0,1):
            q=a+j*.061
            B(q,99.98,0,-1.85,1.01,5.48,22.17,kevlar,.21)
            B(q,100.52,0,-1.82,.23,4.89,21.2,indigo)
            for k in range(13):
                B(q,100.73,0,-11.63+k*1.61,.21,4.36,1.42,P([indigo,panel,marine]))
                B(q,100.87,0,-10.92+k*1.61,.073,4.36,.071,bus)
            for s in (-1,1):
                B(q,100.59,s*2.5,-1.85,.71,.18,21.84,matte)
                B(q,100.22,0,-1.85+s*10.79,1.66,4.98,.76,dust)
            B(q,100.21,0,9.73,1.89,5.15,.83,gun if i%2 else mica)
            for k in range(5):
                B(q,100.21,(k-2)*.949,10.218,1.569,.87,.193,P([aqua,gun,matte,alloy]))
            for s in (-1,1):
                B(q,100.21+s*.66,0,10.39,.14,4.88,.19,rail)
        # Insulated service tank behind the top shield.
        B(a,94.33,0,8.5,4.54,11,3.78,carbon,.46)
        B(a,94,0,10.48,4.11,10.46,.57,brass,.17)
        blanket(D,a,94,0,10.8,3.96,10.13,'forward',9,21)
        for j in range(4):
            B(a,94,(j-1.5)*2.73,11.07,4.24,.19,.24,kevlar)
    workboat(g)


def workboat(g):
    """A small twin-pod orbital tug secured to the truss by two soft lines."""
    D=Detail(g,873)
    B,T,L,P=D.box,D.pipe,D.line,D.pick
    a=radians(148)
    # Tether reels and the access porch at the side of the lattice.
    B(a,95,0,3,9.18,12.56,10.72,kevlar,.61)
    B(a,98.9,0,3,3.41,11.18,9.67,bone,.61)
    B(a,100.71,0,3,.64,9.51,7.71,gun,.25)
    B(a,101.15,0,.2,5.72,12.73,.91,alloy,.17)
    B(a,101.15,0,.71,5.61,12.41,.22,ochre)
    for j in range(13):
        B(a,101.51,(j-6)*.87,.87,4.83,.66,.13,soot)
    for s in (-1,1):
        T(a,100.8,s*3,4,102.5,s*3,4,1.65,rail,16)
        T(a,102.5,s*3,4,103,s*3,4,1.41,blaze,16)
        T(a,103,s*3,4,103.4,s*3,4,.91,gun,12)
        for j in range(16):
            def point(t):
                return p(a,103.4+6.96*t,4+2.5*t-1.76*sin(t*pi),
                         s*(3+2*t+.47*sin(t*pi)))
            g.cyl(point(j/16),point((j+1)/16),.106 if s==1 else .068,ochre,7)
        B(a,101.18,s*6.48,.78,3.73,.3,1.89,matte)
        B(a,102.8,s*6.48,1.91,.54,.33,.49,beacon)
    # Tapered sections along the tangential keel. Hatch frames, segmented
    # cowlings and overlapping skirts preserve the hull silhouette at range.
    R=114.32
    def shell(x,r,z,w,h,X,W,H,Z,m):
        pts=[(1,-.56),(1,.48),(.634,1),(-.634,1),(-1,.48),(-1,-.56),(-.51,-1),(.51,-1)]
        v=[p(a,r+u*rr,zz+v*hh,xx) for xx,rr,hh,zz in ((x,w,h,z),(X,W,H,Z)) for u,v in pts]
        f=[(j,j+8,8+(j+1)%8,(j+1)%8) for j in range(8)]
        f.extend([tuple(range(8)),tuple(reversed(range(8,16)))])
        g.mesh(v,f,m)
    for x,z,w,h,X,W,H,Z,m in [
        (-9.95,6,1.63,1.393,-7.92,3.01,2.908,6.14,gun),
        (-7.99,6.14,3.121,3.035,-6.81,3.45,3.264,6.24,alloy),
        (-6.82,6.24,3.397,3.202,-1.8,3.42,3.263,6.24,gun),
        (-1.814,6.24,3.522,3.388,-.978,3.539,3.457,6.31,rail),
        (-.979,6.31,3.487,3.327,3.35,3.228,3.387,6.31,matte),
        (3.34,6.31,3.286,3.477,5.34,3.003,3.206,6.249,pearl),
        (5.325,6.249,2.933,3.119,8.82,2.233,2.189,5.833,gun),
        (8.79,5.833,2.277,2.246,10.266,1.67,1.693,5.72,tile),
        (10.245,5.72,1.691,1.738,11.373,1.487,1.57,5.721,carbon),
        (3.635,8.45,2.762,1.303,5.522,2.437,2.594,8.346,alloy),
        (5.482,8.345,2.332,2.529,8.68,1.978,1.163,7.263,glass),
        (8.537,7.263,1.985,1.149,9.64,1.862,.657,6.962,inox)]:
        shell(x,R,z,w,h,X,W,H,Z,m)
    for s in (-1,1):
        L(a,R+1.493*s,5.51,10.921,R+1.275*s,8.696,8.43,.149,rail)
        L(a,R+2.279*s,5.51,9.603,R+1.902*s,8.683,7.886,.133,rail)
        L(a,R+1.333*s,6.04,10.487,R+1.285*s,7.82,9.093,.131,cabin)
        L(a,R+2.81*s,4.484,7.396,R+2.019*s,9.447,6.666,.313,alloy)
        for j in range(4):
            B(a,R+s*3.46,-6.386+1.069*j,6.246,.234,.917,3.67,gun)
        # Twin propulsion pods, separated by an open gap from the aft keel.
        q=R+4.757*s
        for k in (-5.4,-1,2.37):
            B(a,R+3.722*s,k,6.304,3.981,.689,1.892,alloy)
        for u,v,r,t,m in [(-11.96,-9.673,1.613,.861,gun),
                          (-9.7,-8.046,1.304,1.653,inox),
                          (-8.069,-6.129,1.611,1.611,carbon),
                          (-6.19,.95,1.815,1.738,alloy),
                          (.94,2.05,1.799,1.588,gun),(2.023,4.871,1.576,.778,tile),
                          (4.859,5.315,.801,.517,soot)]:
            T(a,q,u,6.218,q,v,6.218,r,m,20,t)
        for k,t in [(-11.932,1.678),(-9.82,1.051),(-8.89,1.574),(-8.08,1.744),
                    (-6.148,1.879),(-5.582,1.938),(-3.147,1.907),(.67,1.898),
                    (1.857,1.734),(2.317,1.556)]:
            T(a,q,k,6.218,q,k+.138,6.218,t,rail,20)
        T(a,q,-11.989,6.218,q,-11.949,6.218,1.375,carbon,24)
        T(a,q,-12.004,6.218,q,-11.984,6.218,.939,blu,20)
        for j in range(12):
            b=tau*j/12
            u=q+1.848*cos(b)
            v=6.218+1.848*sin(b)
            T(a,u,-5.437,v,u,-3.101,v,.069,foil,7)
            T(a,u,-2.976,v,u,.731,v,.122,P([alloy,aqua,mica,bone]),7)
            T(a,q+1.621*cos(b),-11.906,6.218+1.621*sin(b),
              q+.947*cos(b),-9.806,6.218+.947*sin(b),.064,inox,6)
        B(a,q,-7.293,7.841,1.507,2.312,.622,gun)
        B(a,q,-7.52,8.245,.374,.547,.226,beacon if s<0 else cold)
        B(a,q,-.868,8.169,1.904,2.98,.308,carbon)
        for k in range(8):
            B(a,q,-2.014+k*.336,8.363,1.803,.173,.186,inox)
        L(a,q,-6.049,7.843,q,-8.31,10.584,.241,alloy,.129)
        L(a,q,-8.141,7.654,q,-8.31,10.584,.216,rail,.106)
        L(a,q,-8.141,7.654,q,-7.273,9.284,.927,mica,.124)
        T(a,q,5.294,6.219,q,5.387,6.219,.33,warm,12)
        T(a,R+s*3.014,10.641,5.916,R+s*3.011,10.641,5.915+1.329,.083,inox,8)
        L(a,R+s*1.423,9.113,6.507,R+s*3.014,10.641,6.316,.168,alloy)
        # Staggered heat shields and two arched lines over the cargo bay.
        for j in range(6):
            k=-6.308+j*1.004
            L(a,R+s*2.161,k,9.494,R+s*3.452,k,7.8,.931,P(enamel),.141)
            B(a,R+s*1.8,k,9.499,.519,.89,.225,P(coats))
        for j in range(3):
            x=R+s*(1.333+j*.296)
            T(a,x,-7.07,9.726,x,-2.21,9.726,.081,rail if j else brass,7)
        for j in (-7.05,-5.19,-2.211):
            B(a,R+s*1.67,j,9.626,1.113,.137,.518,gun)
        B(a,R+s*1.96,.981,9.784,.523,3.669,.343,gun)
        B(a,R+s*1.96,2.178,10.065,.29,.461,.297,cabin)
        L(a,R+s*1.1,5.391,10.757,R+s*1.46,3.281,12.353,.072,inox)
    L(a,R,5.493,10.911,R,8.68,8.464,.158,alloy)
    B(a,R,-4.293,9.747,2.472,4.852,.515,gun)
    blanket(D,a,R,-4.313,10.024,2.328,4.547,'forward',9,10)
    for k in (-6.578,-4.752,-3.047,-2.037):
        B(a,R,k,10.212,2.489,.145,.177,inox)
    for z,k,m in [(9.465,1.867,carbon),(9.831,1.804,rail),(10.056,1.609,gun),
                  (10.23,1.258,inox),(10.309,.998,alloy),(10.407,.486,glass)]:
        T(a,R,1.217,z,R,1.217,z+.319,k,m,24)
    for j in range(12):
        b=tau*j/12
        u=R+1.404*cos(b);v=1.217+1.404*sin(b)
        T(a,u,v,10.287,u,v,10.513,.099,foil,6)
    for x,k,m in [(11.307,1.439,alloy),(11.48,1.274,carbon),(11.625,.997,gun)]:
        T(a,R,x,5.719,R,x+.17,5.719,k,m,24)
    for k in (-5,5):
        T(a,R-3.197,k,6.494,R-4.022,k,6.494,.287,rail,12)


def centrifuge(g):
    D=Detail(g,157)
    box,ring,line,P=D.box,D.ring,D.line,D.pick
    # Mounted on the circular rail above the stationary truss.
    D.arc(44.8,10.13,5.11,10.71,carbon,160,bevel=1.2)
    D.arc(43.6,5.21,3.65,1.41,alloy,160,bevel=.37)
    D.arc(42.8,14.71,1.14,3.72,blu,160,bevel=.24)
    D.arc(46.49,15,2.78,2.66,gun,160,bevel=.61)
    for r,z,w,m in [(44.8,15.88,.34,inox),(46.62,16.37,.25,rail),(42.53,16.72,.18,inox),
                    (47.6,13.6,.24,foil),(47.64,11.2,.21,inox),(47.7,7.1,.26,rail),
                    (42.4,12,.26,gun),(42.24,11.1,.18,brass),(42.22,8.1,.2,alloy)]:
        ring(r,z,w,m,128)
    for i in range(60):
        a=tau*i/60
        D.band(a,44,16.2,4.36,1.49,1.37,P([blu,gun,'dark']),4,.19)
        box(a,44,0,16.94,.96,3.5,.19,carbon)
        box(a,44,0,17.04,.73,2.72,.17,P([warm,cabin,apricot,glass,glass,cabin]))
        D.band(a,45.86,16.3,4.61,1.27,1.14,P(coats),4,.18)
        box(a,47.58,0,9.29,1.01,4.72,3.36,gun,.14)
        for j in range(4):
            box(a,48.16,(j-1.5)*.98,9.35,.23,.65,.73,P([cabin,carbon,warm,carbon]))
        box(a,41.95,0,10.75,1.04,4.24,6.45,P(coats),.22)
        box(a,41.39,0,11.38,.16,2.66,.23,P([apricot,warm,carbon,gun]))
        if i%3==0:
            box(a,47.39,0,8.51,3.42,1.46,10.44,alloy,.36)
            for s in (-1,1):
                line(a,47.9,0,6,47.9,s*4.1,2.1,.45,inox)
                box(a,47.63,s*1.08,13.54,1.22,.49,1.74,brass)
        if i%5==0:
            box(a,44.61,0,16.1,6.21,3.14,2.4,gun,.42)
            box(a,44.5,0,17.44,4.18,2.71,.55,alloy,.22)
            D.strip(a,44.38,0,17.74,2.67,1.72,.26,warm if i%2 else cabin)
        if i%20==0:
            box(a,45,0,17.42,7.31,7.86,2.82,gun,.38)
            box(a,45.1,0,18.79,5.46,6.24,.87,alloy,.25)
            D.strip(a,45.1,0,19.31,3.73,4.36,.25,spot)
            for s in (-1,1):
                box(a,47.49,s*3.48,18.89,.42,.42,.52,beacon)
        for s in (-1,1):
            box(a,45.64,s*1.76,16.93,1.04,.31,.32,rail)
            box(a,45.21,s*1.76,17.11,.18,.11,.16,carbon)
        if i%4==2:
            box(a,47.81,0,14.31,2.34,4.69,5.84,blu,.34)
            for j in range(6):
                box(a,47.91,(j-2.5)*.63,17.37,1.64,.29,.27,gun)
            D.strip(a,47.64,0,17.6,.92,2.71,.16,cabin)
        if i%5:
            box(a,41.28,0,14.4,.43,3.31,2.12,gun,.16)
            for j in range(3):
                box(a,41.01,(j-1)*.89,14.45,.22,.54,.37,P([warm,gun,cabin,carbon]))
    # Pressure suites carried on the moving deck. These differ from the
    # outer fabrication bays in scale and in their warm, glazed galleries.
    for i in range(18):
        a=(i+.5)*tau/18
        color=P(enamel)
        if i%3==1:
            D.band(a,44.75,17.94,13.87,8.53,3.56,kevlar,8,.46)
            for s in (-1,1):
                q=a+s*.074
                box(q,44.88,0,20.17,7.89,5.94,1.37,color,.24)
                box(q,44.62,0,20.93,6.42,4.21,.24,alloy,.11)
                blanket(D,q,44.62,0,21.08,6.16,3.97)
                for k in (-1,1):
                    box(q,44.62,k*1.69,21.43,6.46,.12,.13,kevlar)
                box(q,48.06,0,20.91,.31,5.18,.18,brass)
            continue
        top=19.62+(.96 if i%2==0 else 0)
        D.band(a,44.85,top-1.5,13.28,8.43,4.61,matte,9,.39)
        for j in (-1,0,1):
            q=a+j*.093
            box(q,45.01,0,top-.56,7.84,3.93,1.25,P([blu,alloy,gun]) if j else color,.22)
            box(q,45.98,0,top+.16,4.81,3.34,.27,matte,.12)
            box(q,45.98,0,top+.33,4.53,3.12,.16,P(enamel))
            for s in (-1,1):
                x=1.676*s
                D.pipe(q,43.403,x,top+.451,48.579,x,top+.451,.109,inox,8)
                box(q,45.973,x,top+.217,4.958,.369,.326,carbon)
                for k in (-1,0,1):
                    box(q,45.952+k*2.113,x,top+.488,.275,.443,.451,alloy)
                    D.pipe(q,45.952+k*2.113,x,top+.701,45.952+k*2.113,x,top+.819,.087,rail,6)
                box(q,48.47,.745*s,top+.337,.59,1.352,.482,P(coats))
                box(q,48.461,.745*s,top+.594,.157,1.13,.093,rail)
            if j==0:
                box(q,45.91,0,top+.52,4.22,2.58,.29,carbon)
                for k in range(9):
                    box(q,44.13+k*.45,0,top+.79,.26,2.39,.32,alloy)
            elif j==1:
                box(q,45.82,0,top+.49,3.91,2.77,.15,gun)
                for k in range(5):
                    x=(k-2)*.49
                    D.pipe(q,44.035,x,top+.679,47.588,x,top+.679,.174,
                           P([alloy,rail,brass,gun]),8)
                for s in (-1,1):
                    box(q,45.82+s*1.194,0,top+.825,.228,2.73,.169,alloy if i%4 else blaze)
            else:
                D.pipe(q,45.72,0,top+.42,45.72,0,top+.67,1.32,kevlar,16)
                D.pipe(q,45.72,0,top+.67,45.72,0,top+.86,1.01,rail,16)
                D.pipe(q,45.72,0,top+.859,45.72,0,top+.918,.798,gun,16)
                D.pipe(q,45.72,0,top+.918,45.72,0,top+.987,.54,glass,16)
                for k in range(8):
                    u=k*pi/4
                    b=45.72+1.118*cos(u);x=1.118*sin(u)
                    D.pipe(q,b,x,top+.649,b,x,top+.827,.096,foil,6)
                box(q,45.72,0,top+1.033,1.91,.11,.105,rail)
            windows(D,q,42.41,0,top+.14,3.45,5,2,.82)
        if i%3==2:
            box(a,49.13,0,top-2,2.34,9.44,2.41,gun,.2)
            for k in range(9):
                box(a,50.18,(k-4)*.94,top-.51,.19,.13,1.21,ochre)
            box(a,50.18,0,top+.09,.16,8.11,.16,ochre)
            for s in (-1,1):
                box(a,50.18,s*4.11,top+.27,.31,.31,.46,warm)


def hub(g):
    D=Detail(g,1047)
    box,pipe,line,ring,U,P=D.box,D.pipe,D.line,D.ring,D.u,D.pick
    # Forward control ring. Dark graphite below, glazed sea-green ceramic
    # on the sunward plane and grouped lights at the access hatches.
    D.arc(28.2,26.6,5.9,5.94,gun,144,bevel=.77)
    D.arc(27.7,29.7,4.84,1.31,blu,144,bevel=.38)
    D.arc(27.57,22.98,4.88,1.63,carbon,144,bevel=.34)
    for r,z,w,m in [(25.39,29.86,.2,rail),(25.02,28.03,.18,inox),
                    (25.04,26.76,.117,aqua),(25.04,26.4,.146,alloy),(25.17,24.1,.13,foil),
                    (30.68,29.84,.18,aqua),(31.29,28.2,.28,inox),(31.3,25.06,.35,gun),
                    (30.19,23.2,.27,inox),(25.53,22,.27,alloy),(30.18,21.93,.34,gun),
                    (30.41,21.4,.21,brass),(26.18,30.52,.1,inox),(29.87,30.52,.09,rail)]:
        ring(r,z,w,m,128)
    for i in range(72):
        a=tau*i/72
        D.band(a,28,30.28,2.39,3.11,.55,P([blu,blu,aqua,blu,gun]),3,.08)
        D.band(a,30.43,28.75,2.58,1.42,2.41,P([alloy,blu,gun]),3,.15)
        D.band(a,25.43,25.41,2.12,.88,1.59,P([aqua,blu,gun]),3,.11)
        for x in (-.77,.77):
            for r in (26.69,29.27):
                box(a,r,x,30.58,.212,.09,.09,gun)
        if i%3==0:
            # Three vertical slits, the feature that gives the ring its
            # scale even when seen edge-on through the window of the truss.
            box(a,27.85,0,30.61,1.3,1.06,.21,gun,.09)
            for x in (-.26,0,.26):
                box(a,27.85,x,30.76,.81,.159,.113,cold)
            box(a,24.89,0,26.11,.41,1.25,3.84,alloy,.14)
            box(a,24.67,0,27.34,.211,.23,.79,P([cabin,beacon,apricot,carbon]))
        if i%6==0:
            for j in (-1,1):
                box(a,31.39,j*.8,26.71,1.29,.97,5.34,gun,.17)
                box(a,31.75,j*.8,26.71,.89,.47,4.2,alloy,.08)
            box(a,31.33,0,29.5,1.36,2.49,1.38,gun,.16)
            box(a,31.84,0,30.26,.27,.35,.29,beacon)
        box(a,27.6,0,22.14,2.66,2.28,.65,P(coats),.12)
        box(a,27.6,0,21.76,.56,1.97,.23,cabin if i%4==0 else gun)
        box(a,28,.99,30.66,2.84,.086,.09,gun)
        box(a,28,-.99,30.66,2.84,.086,.09,alloy)
        if i%3==1:
            box(a,28,0,30.67,2.1,1.22,.11,alloy,.03)
            for k in range(5):
                box(a,28+(k-2)*.33,0,30.76,.15,.97,.11,gun)
        if i%6==3:
            box(a,30.61,0,29.98,2.16,2.04,1.55,gun,.17)
            for s in (-1,1):
                box(a,30.56,s*.47,30.81,1.59,.43,.26,inox)
            box(a,31.69,0,30.12,.18,.9,.46,cabin)
        for j in (-1,1):
            box(a,25.02,.64*j,27.39,.17,.16,1.75,rail)
            box(a,25.03,.64*j,25.6,.12,.13,.68,gun)
    # Short, circumferential rail at the back of the wheel on two beams.
    D.arc(29.4,14.3,.87,1.93,gun,144,bevel=.13)
    D.arc(29.4,13.03,.65,.37,inox,144)
    D.arc(29.4,15.42,.65,.29,alloy,144)
    for i in range(36):
        a=tau*i/36
        line(a,29,0,14.6,29.1,0,22.2,.62,alloy,.69)
        if i%2:
            g.beam(p(a,29.1,21.9),p(a+tau/36,29.32,14.62),.22,rail)
        box(a,28.88,0,14.3,.56,2.86,.23,apricot if i%2 else cabin)
    for i in range(6):
        a=tau*i/6
        # Inner spokes, thicker where they join the central bearing.
        D.mast(a,4.87,0,28,25.59,0,28,1.52,2.71,inox,8,.23)
        line(a,5,0,28,25.55,0,28,1.3,gun,1.63)
        for s in (-1,1):
            box(a,15.5,s*.85,29.37,19.4,.19,.33,rail)
            line(a,6.82,s*.54,15.4,24.51,s*.54,27,.28,alloy)
            line(a,7.41,s*.55,16.3,26.58,s*.55,14.28,.33,inox)
        box(a,8.14,0,28.21,7.42,2.66,3.25,blu,.32)
        box(a,9.7,0,29.84,3.38,1.82,.43,alloy,.12)
        box(a,9.7,0,30.1,2.86,1.25,.23,gun)
        for j in range(8):
            box(a,8.61+.31*j,0,30.24,.12,1.16,.14,inox)
        for s in (-1,1):
            pipe(a,6.12,s*1.31,29.72,10.67,s*1.31,29.72,.11,inox,8)
            for j in range(4):
                box(a,13.65+j*2.37,.93*s,29.49,.42,.39,.31,gun)
                box(a,13.65+j*2.37,.93*s,29.69,.17,.22,.16,P([cabin,gun,alloy]))
        box(a,22.92,0,27.95,3,2.12,3.08,gun,.16)
        box(a,24.61,0,27.89,2.63,4.41,3.59,'dark',.38)
        box(a,24.7,0,29.66,2.91,3.31,.66,blu,.16)
        for s in (-1,1):
            line(a,21,0,27.4,25,3.39*s,27.4,.59,blu,.84)
            box(a,24.49,2.13*s,29.83,.76,.39,.32,inox)
        # Brace from the common spine to the second circular rail.
        D.mast(a,9.4,0,4,36.8,0,7.5,1.12,1.22,alloy,9,.184)
        line(a,30.19,0,22.1,36.66,0,8,.83,alloy,.76)
        line(a,30.72,.65,22.1,36.23,.65,8,.23,rail)
        line(a,30.72,-.65,22.1,36.23,-.65,8,.23,rail)
        box(a,36.8,0,8.37,1.8,2.3,2.3,gun,.33)
    # Dark radial fins around the recessed, segmented core light.
    D.drum(5.91,24.3,29.71,gun,6.13,96)
    D.drum(6.13,29.69,30.22,alloy,5.6,96)
    D.drum(5.61,30.22,31.21,carbon,5.39,96)
    D.drum(3.77,31.15,31.96,gun,3.59,96)
    D.drum(2.98,31.95,32.67,carbon,2.48,72)
    D.drum(2.12,32.61,32.84,gun,1.83,80)
    D.drum(1.72,32.84,33.009,glass,1.68,80)
    D.drum(.933,33.009,33.111,brass,.866,56)
    D.drum(.673,33.111,33.194,spot,.58,48)
    for r,z,w,m in [(5.92,28.64,.37,alloy),(6.12,29.48,.17,rail),(5.64,30.47,.37,aqua),
                    (5.23,31.14,.23,inox),(4.93,31.19,.16,gun),(3.96,31.35,.18,alloy),
                    (3.61,31.99,.19,blu),(3.36,32.11,.12,inox),(2.92,32.24,.17,gun),
                    (2.28,32.7,.09,brass),(1.82,32.86,.19,gun)]:
        ring(r,z,w,m,88)
    for i in range(120):
        a=tau*i/120
        box(a,4.47,0,31.45,.76,.088,.42,P([alloy,gun,blu,inox]))
        if i%3==0:
            box(a,3,0,32.16,.71,.23,.33,gun)
            box(a,5.83,0,30.65,.29,.22,.16,inox)
        if i%15==0:
            box(a,5.85,0,29.18,.96,.89,2.16,gun,.17)
    # Six isolated light wells under a rotating iris. Baffles and the two
    # staggered lips of the sunshade mask the lamps from grazing angles.
    D.arc(2.09,33.28,.252,1.29,soot,96)
    D.arc(2.08,33.91,.337,.09,rail,96)
    D.arc(2.06,33.567,.324,.089,alloy,96)
    D.arc(2.44,33.05,.61,.953,gun,96)
    D.arc(2.95,32.73,.46,.86,carbon,96)
    D.arc(4.77,31.99,.33,.71,alloy,96)
    for r,z,w,m in [(.782,33.17,.054,inox),(1.656,33.17,.074,brass),
                    (1.875,33.48,.061,gun),(2.784,33.171,.086,foil),
                    (3.151,33.079,.074,aqua),(3.823,32.24,.117,rail),
                    (4.353,32.026,.083,brass)]:
        ring(r,z,w,m,72)
    for i in range(6):
        a=(i+.5)*tau/6
        D.band(a,1.259,33.085,1.086,.602,.144,spot if i%2 else warm,9)
        D.band(a,1.261,33.173,1.035,.056,.095,apricot,9)
        box(a+pi/6,1.313,0,33.262,1.206,.145,.23,gun)
        box(a+pi/6,1.273,0,33.385,.94,.037,.045,foil)
    for j in range(36):
        a=j*tau/36
        box(a,2.44,0,33.588,.469,.324,.311,P([inox,alloy,aqua,gun]))
        pipe(a,2.443,0,33.739,2.443,0,33.822,.082,carbon,6)
        box(a,3.641,0,32.461,1.091,.473,.208,gun)
        line(a,2.969,0,33.21,4.267,.183,32.266,.177,P([gun,inox,alloy]),.19)
        line(a,4.515,.21,32.103,4.023,.079,32.43,.146,alloy)
        if j%3==0:
            D.band(a,3.477,32.777,1.04,.749,.518,blu,4)
            box(a,3.409,0,33.093,.468,.78,.185,P([aqua,alloy,gun,rail]))
            for k in (-1,1):
                pipe(a,3.407,k*.247,33.177,3.407,k*.247,33.268,.068,foil,6)
            box(a,4.391,0,32.485,.52,.49,.323,carbon)
            box(a,4.37,0,32.68,.17,.28,.093,cabin if j%9 else warm)
    # Grouped seam strips, inspection covers, coolant saddles and
    # short galleries follow the bend of the command wheel.
    for r,z,w,h,m in [(25.366,30.48,.33,.513,alloy),(25.31,30.739,.204,.095,rail),
                      (30.72,30.227,.63,.679,carbon),(30.927,30.612,.171,.228,inox),
                      (29.208,30.64,.163,.214,gun),(30.865,29.99,.696,.234,alloy)]:
        D.arc(r,z,w,h,m,144)
    for j in range(48):
        a=(j+.5)*tau/48
        # Each piece sits on its own raised shoulder. Adjacent access
        # covers follow the annulus with a dark joint between them.
        cover=P([blu,gun,alloy,aqua,gun,matte,gun,blu])
        D.band(a,28.013,30.654,3.526,4.822,.449,carbon,5)
        D.band(a,27.911,30.904,3.413,4.592,.237,cover,5)
        D.band(a,30.241,31.012,3.524,.403,.322,P([gun,alloy,rail]),5)
        D.band(a,25.909,31.047,3.173,.61,.443,P([aqua,gun,alloy]),5)
        for s in (-1,1):
            box(a,28.039,s*1.529,31.083,3.543,.092,.173,inox)
            for r in (26.643,29.563):
                box(a,r,s*1.457,31.136,.363,.304,.241,soot)
                pipe(a,r,s*1.457,31.241,r,s*1.457,31.327,.073,rail,6)
        if j%6 in (0,4):
            # Service grate with visible dark undercut, two handles and
            # protective bars over the paired status markers.
            box(a,28.031,0,31.085,2.99,2.273,.181,carbon)
            for k in range(8):
                line(a,26.792+.352*k,-1.041,31.245,26.849+.352*k,1.041,31.394,
                     .122,alloy if k%2 else inox,.177)
            for s in (-1,1):
                box(a,28.131,s*1.1,31.302,2.963,.133,.376,gun)
            for k in (-1,0,1):
                box(a,26.231,k*.325,31.365,.266,.183,.139,cold if j%6==0 else warm)
        elif j%6 in (1,2,5):
            for k in (-1,1):
                box(a,27.49,.647*k,31.079,2.285,1.194,.184,P([alloy,gun,aqua,dust]))
                box(a,27.49,.647*k,31.157,2.049,1.027,.137,P(coats))
                for s in (-1,1):
                    box(a,27.47+.739*s,.647*k,31.252,.068,.759,.068,rail)
            windows(D,a,29.259,0,31.147,2.626,5,1,.54)
            if j%5==0:
                box(a,27.752,0,31.276,.17,2.592,.061,ochre)
        else:
            D.band(a,28.06,31.239,2.69,3.12,.496,gun,5)
            for k in (-1,0,1):
                pipe(a,26.697,k*.57,31.499,29.594,k*.57,31.499,.199,
                     brass if not k else inox,10)
            for r in (27.028,29.151):
                box(a,r,0,31.647,.209,1.927,.262,matte)
                for s in (-1,1):
                    box(a,r,.968*s,31.527,.247,.226,.504,rail)
        if j%3==0:
            for s in (-1,1):
                box(a,31.289,.814*s,27.478,.867,1.47,4.657,gun)
                box(a,31.714,.814*s,27.478,.194,1.216,4.22,P([aqua,inox,alloy]))
                for k in range(4):
                    box(a,31.837,.814*s,26.204+k*.78,.126,.809,.46,
                        P([apricot,glass,glass,cabin]))
    for i in range(6):
        a=tau*i/6
        # The conduits form three continuous lines per spoke with floating
        # shields between the two forks of the lower triangular struts.
        for s in (-1,1):
            pipe(a,5.656,.992*s,29.995,24.974,.992*s,29.995,.096,inox,8)
            pipe(a,5.75,.678*s,29.941,24.056,.678*s,29.941,.123,rail,8)
            pipe(a,6.135,.385*s,29.721,23.744,.385*s,29.721,.084,brass,8)
            line(a,6.81,.758*s,29.12,23.99,.758*s,29.14,.168,aqua)
            for j in range(9):
                r=6.988+1.893*j
                box(a,r,.829*s,29.823,.189,.823,.823,gun)
                box(a,r,.829*s,30.257,.113,.912,.117,inox)
                pipe(a,r,1.179*s,30.276,r,1.179*s,30.374,.069,foil,6)
        for j,r in enumerate((6.902,11.708,14.1,20.728,23.526)):
            box(a,r,0,30.011,2.047,2.283,.694,carbon)
            box(a,r,0,30.38,1.879,2.11,.204,P([gun,alloy,aqua]))
            if j==4:
                for k in (-1,0,1):
                    box(a,r,k*.487,30.533,1.382,.286,.184,cabin if k else cold)
            elif j%2:
                for k in range(6):
                    box(a,r-.667+k*.275,0,30.527,.126,1.753,.16,inox)
            else:
                box(a,r,0,30.527,1.559,1.897,.151,P([gun,mica,alloy]))
                for k in (-1,1):
                    box(a,r,k*.793,30.639,1.259,.117,.105,rail)
                box(a,r,0,30.617,.551,.976,.096,soot)


def gantry(g):
    D=Detail(g,577)
    box,line,ring,P=D.box,D.line,D.ring,D.pick
    # Offset rotating bridge with an open inner section, an enclosed car
    # above the docking track and a pair of work pods near the outside.
    D.arc(5.6,31.7,1.56,1.23,gun,96,bevel=.19)
    ring(6.3,32.2,.15,rail)
    box(0,6.77,0,32.22,3.15,3.73,2.54,alloy,.29)
    box(0,6.81,0,33.71,1.87,2.63,.61,gun,.21)
    D.mast(0,6.47,0,32.93,87,0,33.44,1.88,2.08,inox,33,.26)
    for s in (-1,1):
        line(0,6.45,s*1.13,34,86,s*1.13,34.72,.185,rail)
        line(0,6.45,s*1.39,33.8,86,s*1.39,34.52,.11,gun)
        line(0,35,s*.49,33.25,86,s*.49,33.35,.28,alloy)
    for i in range(23):
        r=9.8+i*3.38
        box(0,r,0,33.31,3.21,1.41,1.4,P([carbon,blu,gun]),.12)
        box(0,r,0,34.04,2.73,.59,.091,P([gun,alloy,blu]))
        if i%3==0:
            box(0,r,0,33.41,.35,2.9,2.89,gun)
            box(0,r,0,34.96,.21,1.24,.16,P([alloy,cabin,dome]))
    for r in (27.72,45.12,82.72):
        box(0,r,0,32.9,6.06,4.19,2.73,gun,.17)
        box(0,r,0,34.44,4.69,3.45,1.29,blu,.31)
        for i in range(6):
            box(0,r+(i-2.5)*.6,0,35.18,.27,2.45,.22,inox)
        for s in (-1,1):
            box(0,r,s*2.18,33.11,2.94,.42,1.33,alloy)
            box(0,r,s*2.42,33.22,1.94,.14,.36,cabin)
            box(0,r+2.09,s*1.67,34.45,.33,.51,.44,beacon)
    # Two cylinders straddle the boom end. Their underside work lamps
    # sweep across the ring without intersecting the pressure vessel.
    for s in (-1,1):
        D.pipe(0,85.13,0,33.11,85.13,s*6.27,33.11,2.54,blu,20)
        D.pipe(0,85.13,s*5.64,33.11,85.13,s*6.86,33.11,2.31,gun,20,2.08)
        D.pipe(0,85.13,s*6.86,33.11,85.13,s*6.96,33.11,1.51,inox,16)
        D.pipe(0,85.13,s*3.88,29.4,85.13,s*3.88,37.57,2.65,gun,20,2.37)
        for z in (30.1,31.6,35.7,36.78):
            g.torus((85.13,s*3.88,z),2.64,.19,inox,24,6)
        D.pipe(0,85.13,s*3.88,37.57,85.13,s*3.88,38.19,2.37,alloy,20,1.66)
        box(0,85.13,s*3.88,38.32,1.54,1.31,.35,gun,.06)
        box(0,85.13,s*3.88,38.54,.46,.51,.26,beacon)
        box(0,80.38,s*3.33,34.98,4.21,4.27,3.12,alloy,.39)
        D.strip(0,80.4,s*3.33,36.58,3.21,3.15,.28,cold)
        box(0,88.96,s*3.16,33.79,2.8,3.35,5.41,blu,.4)
        for x in range(6):
            box(0,90.46,s*3.16,31.92+x*.69,.28,2.66,.36,gun)
        box(0,89.1,s*4.87,34.24,1.33,.24,1.36,gun)
        box(0,89.1,s*5.06,34.24,.5,.17,.36,beacon)
    box(0,85.1,0,33.7,9.4,3.04,3.61,gun,.46)
    box(0,88.4,0,35.83,4.44,2.4,1.64,alloy,.16)
    # Small opposed balancing head leaves the axial tracking path clear.
    box(pi,8.52,0,32.32,6.4,3.16,2.9,alloy,.37)
    box(pi,11.13,0,32.63,4.23,5.67,3.44,gun,.32)
    for i in range(6):
        box(pi,11.68,(i-2.5)*.75,34.57,2.6,.48,.41,alloy)
        box(pi,13.26,(i-2.5)*.75,32.84,.34,.49,1.94,inox)
    D.strip(pi,10.03,0,34.46,.73,3.27,.22,cabin)
    for s in (-1,1):
        box(pi,11.52,2.9*s,32.89,2.86,.39,2.13,alloy,.18)
        box(pi,11.52,3.12*s,32.89,1.65,.21,1.42,gun,.11)
        box(pi,11.52,3.22*s,33.17,1.14,.16,.16,warm)
        D.pipe(pi,8.44,1.87*s,33,9.56,2.37*s,33,.22,rail,8)
    # Exposed truss alternates with panels and the railcar carrying tools
    # from the outer berths to the forward passengers' transfer hatch.
    for j in (0,1,2,5,8,9,10,11,15,16,17,19,20):
        r=9.8+j*3.38
        box(0,r,0,34.78,3.16,2.73,.67,kevlar,.11)
        box(0,r,0,35.17,3.05,2.28,.39,P([gun,aqua,alloy,gun,matte]),.096)
        for s in (-1,1):
            x=.585*s
            box(0,r,x,35.418,2.77,.94,.139,P([mica,alloy,tile,inox,gun]))
            box(0,r,x,35.511,2.348,.731,.107,gun)
            for i in range(5):
                box(0,r-.911+i*.457,x,35.584,.229,.639,.132,P([alloy,inox,gun]))
            D.pipe(0,r-1.487,1.192*s,35.311,r+1.487,1.192*s,35.311,.094,rail,8)
            for i in (-1,1):
                box(0,r+1.211*i,s*1.161,35.222,.264,.289,.65,aqua)
                D.pipe(0,r+1.211*i,s*1.161,35.53,r+1.211*i,s*1.161,35.69,.084,foil,6)
        box(0,r,0,35.555,2.635,.173,.19,brass if j%3 else rail)
    for s in (-1,1):
        box(0,63,s*2.18,34.18,11.41,3.37,4.45,alloy,.25)
        box(0,63,s*2.18,36.47,9.96,2.91,.49,gun,.12)
        blanket(D,0,63,s*2.18,36.74,9.61,2.52,'forward',12,7)
        for j in range(6):
            r=58.323+j*1.863
            box(0,r,s*3.943,34.37,1.706,.213,3.661,P([alloy,aqua,gun,tile]))
            box(0,r,s*4.083,34.791,1.178,.16,1.948,gun)
            for k in range(3):
                box(0,r,s*4.187,34.163+k*.608,.849,.128,.377,P([glass,cabin,warm,glass]))
            box(0,r,s*2.18,37.227,.149,2.819,.176,rail)
        box(0,84.96,s*3.88,35.81,4.73,5.52,1.11,gun,.26)
        box(0,84.96,s*3.88,37.31,4.43,5.11,1.22,alloy,.3)
        box(0,84.96,s*3.88,37.96,3.39,3.41,.29,soot,.11)
        for z,w,m in [(38.08,1.514,gun),(38.32,1.279,inox),(38.53,.933,carbon),
                      (38.72,.697,glass),(38.82,.304,beacon)]:
            D.pipe(0,84.96,3.88*s,z,84.96,3.88*s,z+.229,w,m,24)
        for j in range(12):
            u=j*tau/12
            r=84.96+1.432*cos(u);x=3.88*s+1.432*sin(u)
            D.pipe(0,r,x,38.237,r,x,38.51,.104,rail,6)
        for x in (-1,1):
            D.pipe(0,83.274,3.88*s+2.162*x,38.071,86.753,3.88*s+2.162*x,38.071,.165,rail,10)
        D.pipe(pi,6.122,1.384*s,33.646,9.951,1.384*s,33.646,.146,inox,8)
        for k in range(4):
            box(pi,6.524+k*.808,1.384*s,33.739,.311,.431,.413,gun)
            D.pipe(pi,6.524+k*.808,1.384*s,33.919,6.524+k*.808,1.384*s,34.065,.088,rail,6)
    box(0,62.93,0,36.46,11.24,1.49,1.02,gun,.16)
    for k in range(3):
        D.pipe(0,57.48,(k-1)*.41,37.104,68.391,(k-1)*.41,37.104,.155,inox if k else brass,10)
    windows(D,pi,11.78,0,34.96,4.46,6,1,.84)
    # A shim at the bearing clears the new ceramic tiles on the hub.
    g.verts[:]=[(x,y,z+.86) for x,y,z in g.verts]


def models():
    return {'Navigator_Spine':backbone,'Navigator_Frame':wheel,
            'Navigator_Bearing':centrifuge,'Navigator_Control':hub,
            'Navigator_Transfer':gantry}


def instances(t):
    fixed=np.eye(3)
    shift=t-55.2
    bearing=zrot(radians(37.4-5.1*shift))
    bridge=zrot(radians(159.4+7.8*shift))
    return [(key,(0,0,0),mat) for key,mat in zip(models(),(fixed,fixed,bearing,fixed,bridge))]
