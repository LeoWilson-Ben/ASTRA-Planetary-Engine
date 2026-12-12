"""The excavation terraces. Coordinates in metres and seconds, +Z up.
Forward on the haul road is +X. The camera retreats towards -Y.
"""
from geo import *
import numpy as np
from bisect import bisect_right

SNOW=(.894,.918,.946,.01,.875,0)
ROAD=(.832,.867,.902,.01,.873,0)
CLOUD=(.752,.787,.82,.027,.824,0)
SLATE=(.244,.269,.284,.11,.754,0)
ORE=(.139,.162,.18,.214,.689,0)
FLINT=(.399,.428,.431,.087,.721,0)
RUBBER=(.092,.099,.11,.03,.792,0)
TREAD=(.147,.161,.172,.09,.69,0)
CHASSIS=(.153,.173,.192,.687,.414,0)
TAR=(.065,.073,.083,.128,.627,0)
COBALT=(.11,.18,.265,.473,.357,0)
MARINE=(.19,.294,.354,.492,.342,0)
BRASS=(.601,.445,.231,.63,.422,0)
SUNFLOWER=(.842,.561,.158,.354,.419,0)
OXIDE=(.436,.294,.16,.573,.432,0)
BONE=(.827,.803,.745,.307,.346,0)
PAINT=(.664,.672,.659,.314,.448,0)
TINT=(.036,.107,.14,.57,.081,0)
SEA=(.026,.915,.535,.04,.16,6.)
ARC=(.94,.893,.717,.047,.098,23.)
WORK=(.981,.792,.47,.089,.136,3.57)
RED=(.986,.14,.022,.098,.15,6.1)
FRONT=(.068,.11,.127,.467,.322,0)
S=(-1,1)
I=np.eye(3)
O=(0.,0.,0.)

def rz(a):
    return np.array(((cos(a),-sin(a),0),(sin(a),cos(a),0),(0,0,1.)))
def ry(a):
    return np.array(((cos(a),0,sin(a)),(0,1,0),(-sin(a),0,cos(a))))
def rx(a):
    return np.array(((1.,0,0),(0,cos(a),-sin(a)),(0,sin(a),cos(a))))

def spline(t,keys):
    j=max(0,min(bisect_right([k[0] for k in keys],t)-1,len(keys)-2))
    a,b=keys[j:j+2]
    l=keys[max(j-1,0)];r=keys[min(len(keys)-1,j+2)]
    d=b[0]-a[0];s=max(0,min(1,(t-a[0])/d))
    return np.array([(1-s)**2*((1+2*s)*x+s*d*(y-u)/(b[0]-l[0]))+
                     s*s*((3-2*s)*y+(s-1)*d*(v-x)/(r[0]-a[0]))
                     for u,x,y,v in zip(l[1:],a[1:],b[1:],r[1:])])

# time, camera xyz, forward azimuth from +Y, elevation, bank, vertical FOV
_PATH=[
    (0,23.3,-1.42,1.71,-80.2,5.7,-.17,35),
    (.74,35.94,-2.73,1.77,-74,5.9,.08,34.5),
    (1.52,49.16,-5.38,2.18,-65.1,5.28,.25,34),
    (2.32,61.54,-9.63,3.26,-54.5,1.83,-.25,33.2),
    (2.98,68.71,-16.35,5.21,-39,-5.61,-.53,32.8),
    (3.74,72.04,-25.74,8.83,-21.5,-11.3,.2,32.6),
    (4.54,77.41,-37.87,15.39,-6.48,-16.8,.53,32.7),
    (5.62,88.03,-69.61,32.73,1.3,-22.3,.84,33.4),
    (6.84,96.63,-133.36,70.34,4.5,-26.3,.3,34),
    (7.88,99.95,-198.14,100.24,5.78,-26.4,-1.53,34.4),
    (9.29,100.38,-288.5,119.27,5.88,-25.42,-2.2,35.7),
    (10.6,97.2,-388.11,125.2,4.79,-22.62,.57,36.1),
    (12.1,92.36,-484.2,141.3,4.17,-20.3,1.16,36.3),
    (13.38,86.26,-577.1,169,5.27,-22.1,.17,36.8),
    (14.71,86.1,-686.11,185.3,8.18,-22.2,-3.42,37.6),
    (15.68,92.2,-768.7,193.5,8.7,-19.47,-4.36,38.7),
    (16.49,94.4,-830.4,200.32,9.7,-17.16,-2.46,39.4),
    (17.47,95.16,-909.32,236.37,9.9,-21.07,-.2,39.3),
    (18.56,99.76,-1022.31,295.7,5.2,-22.3,.87,38.7),
    (19.62,102.25,-1173.6,322.4,1.1,-19.1,2.46,37.8),
    (20.87,100.3,-1397.8,344.9,.71,-16.4,4.47,37.5),
    (22.12,89.,-1649.,396.2,1.16,-13.55,4.56,38),
    (23.32,60.,-1956.,510.3,2.1,-16.46,2.,40),
    (25.41,0.,-2636.,997.4,4.,-24.44,-1.1,43)]
def camera(t):
    x,y,z,a,b,c,f=spline(t,_PATH)
    # Damp the vibration as the camera gains altitude.
    h=exp(-.324*max(0,t-.7))
    x+=.017*h*sin(t*22)
    y+=.013*h*cos(t*25)
    z+=.021*h*sin(t*17)+.029*h*cos(t*7)
    a=radians(a+h*.064*cos(t*17));b=radians(b+h*.073*sin(t*13))
    eye=np.array((x,y,z))
    target=eye+np.array((sin(a)*cos(b),cos(a)*cos(b),sin(b)))*max(8.,abs(y)*.86)
    return eye,target,radians(c+.08*h*sin(11*t)),f
def sun(t):
    return np.array(normalize((-.66,.91,.857)))
def focus(t):
    x,y,z,w=spline(t,[(0,12,0,2,48),(4,68,0,3,75),(6,96,0,2,198),
                       (8,106,-36,7,468),(10,109,-205,50,512),(12,115,-327,62,513),
                       (14,120,-479,110,520),(16,112,-657,148,443),(17,109,-770,153,380),
                       (18.6,98,-908,194,522),(20,99,-1090,250,646),(22,100,-1356,282,992),
                       (26,100,-2280,400,3211)])
    return np.array((x,y,z)),float(w)
def headlights(t):
    return [(16*t+15.25,2.92*s,1.71) for s in S]

def panel(g,girth,mat):
    """Closed clipped-corner plate, girth=(x,y,z,width,depth,clip) at each level."""
    vs=[];fs=[]
    for x,y,z,u,v,k in girth:
        a=u/2;b=v/2;k=min(k,.93*a,.93*b)
        vs.extend([(x+i,y+j,z) for i,j in ((-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),
                    (a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k))])
    for j in range(0,len(vs)-8,8):
        fs.extend([(j+i,j+(i+1)%8,j+(i+1)%8+8,j+i+8) for i in range(8)])
    fs.extend([tuple(reversed(range(8))),tuple(range(len(vs)-8,len(vs)))])
    g.mesh(vs,fs,mat)

def cable(g,p,q,sag,r=.064,mat=RUBBER,n=12):
    a=p
    for i in range(1,n+1):
        u=i/n;b=add(add(mul(p,1-u),mul(q,u)),(0,0,-4*sag*u*(1-u)))
        g.cyl(a,b,r,mat,6)
        a=b

def tire(g):
    # Axle along +Y; one instance per wheel. Handed tread and hub details on both faces.
    c=g.cyl;b=g.box
    def drum(w,e,r,m,r2=None):
        c((0,w,0),(0,e,0),r,m,36,r2)
    drum(-.452,.452,.994,RUBBER)
    for s in S:
        drum(s*.45,s*.53,.981,RUBBER,.834)
        drum(s*.53,s*.56,.813,TREAD,.72)
        drum(s*.56,s*.57,.659,RUBBER)
        drum(s*.563,s*.579,.601,'steel')
        drum(s*.574,s*.586,.547,CHASSIS)
        drum(s*.571,s*.625,.38,'dark',.316)
        drum(s*.6,s*.635,.255,'steel')
        drum(s*.631,s*.642,.203,'black')
        for i in range(12):
            x=sin(tau*i/12);z=cos(tau*i/12)
            c((.456*x,s*.58,.456*z),(.456*x,s*.61,.456*z),.064,TAR,8)
            c((.287*x,s*.614,.287*z),(.287*x,s*.669,.287*z),.041,PAINT,6)
        for i in range(30):
            a=tau*i/30
            def p(w,d,r):return (sin(w)*r,d*s,cos(w)*r)
            g.beam(p(a,.042,1.001),p(a+.079,.356,1.001),.112,TREAD,.111)
            g.beam(p(a+.079,.356,1.001),p(a+.079,.494,.967),.132,TREAD,.113)
    drum(-.502,.502,.474,'dark')


AXLES=(-11.46,-9.06,-6.66,-.42,3.38,5.88,11.98)
def truck(g,lod=False,load=False):
    b=g.box;c=g.cyl;k=g.beam
    def box(x,y,z,X,Y,Z,m,bevel=0):
        b((x,y,z),(X,Y,Z),m,0,bevel if not lod else 0)
    # Articulated dump semi-trailer. An open ballast bin with a deep shadowed liner.
    box(-6.07,0,2.35,16.67,6.34,.508,CHASSIS,.161)
    box(6.77,0,2.255,12.51,5.82,.773,'dark',.153)
    c((.83,0,2.18),(.83,0,3.826),1.774,'black',12)
    panel(g,[(-5.98,0,2.64,14.23,5.18,.37),(-6.33,0,3.41,15.66,6.031,.49)],OXIDE)
    box(-6.36,0,3.548,15.65,6.126,.319,TAR)
    box(-6.36,0,3.742,15.62,6.063,.145,SLATE)
    for s in S:
        k((-6.354,3.15*s,3.41),(-6.354,3.786*s,7.435),15.67,OXIDE,.257)
        box(-6.357,3.893*s,7.49,17.633,.373,.282,SUNFLOWER,.065)
        box(-6.357,3.894*s,7.65,17.684,.289,.078,CLOUD,.023)
        box(-6.21,3.369*s,3.52,15.85,.4,.37,CHASSIS,.057)
        box(-6.21,3.376*s,3.731,15.9,.394,.08,BRASS)
        box(-6.25,3.054*s,2.643,16.62,1.357,.337,'dark',.072)
        box(-6.25,3.584*s,2.818,16.66,.317,.092,CLOUD)
        box(4.68,3.223*s,2.641,5.94,1.356,.379,'dark',.092)
        box(4.68,3.646*s,2.849,5.94,.33,.081,PAINT)
        for j in range(6):
            x=-13.93+j*3.021
            k((x,3.412*s,3.61),(x,3.954*s,7.395),.466,BRASS,.436)
            k((x,3.689*s,3.804),(x,4.134*s,7.304),.226,SUNFLOWER,.132)
            box(x,s*4.083,7.434,.266,.148,.104,'amber')
            box(x,s*3.78,2.593,.243,.061,.092,RED)
            if j==5 or lod:continue
            # welded diagonal ribs, rectangular stiffeners, stock limit marks
            x+=1.511
            k((x,3.331*s,3.705),(x,3.86*s,7.333),2.391,BRASS,.69)
            k((x,3.628*s,3.865),(x,4.098*s,7.201),1.936,OXIDE,.425)
            for u in [-.739,.739]:
                k((x+u,3.875*s,4.134),(x+u,4.205*s,6.874),.156,SUNFLOWER,.151)
            for z in [4.21,4.53,5.83,6.78]:
                box(x,(3.837+.132*(z-4))*s,z,1.415,.187,.176,BRASS,.032)
            box(x,4.111*s,5.651,1.27,.046,.079,PAINT)
        c((-2.831,3.819*s,4.613),(1.06,3.737*s,2.575),.165,'steel',10)
        c((-2.831,3.819*s,4.613),(-.252,3.766*s,3.263),.255,CHASSIS,10)
        k((1.068,3.384*s,2.521),(3.54,2.031*s,4.905),.782,'black',.666)
    k((-14.059,0,3.375),(-15.126,0,7.518),7.99,BRASS,.312)
    k((1.338,0,3.348),(2.423,0,7.47),7.886,BRASS,.379)
    box(-15.12,0,7.518,.417,8.129,.303,SUNFLOWER,.071)
    box(-15.12,0,7.684,.313,8.129,.061,SNOW)
    panel(g,[(3.725,0,7.23,3.17,7.64,.776),(3.745,0,7.54,3.28,8.092,.766),
             (3.717,0,7.659,3.18,8.01,.769)],BRASS)
    if load:
        rr=random.Random(86)
        box(-6.272,0,6.71,16.489,6.837,1.387,SLATE)
        for j in range(54):
            x=rr.uniform(-14.26,1.918);y=rr.uniform(-2.97,2.97)
            b((x,y,7.381),(.971,1.774,rr.uniform(.26,1.724)),rr.choice([FLINT,ORE,SLATE]),x)
    # Broad low cab in three independently armored layers.
    panel(g,[(9.469,0,2.452,9.411,6.119,.751),(9.827,0,3.19,10.333,7.28,.809),
             (9.857,0,3.822,10.346,7.276,.86)],COBALT)
    panel(g,[(10.64,0,3.778,8.12,7.312,.684),(10.84,0,5.582,8.318,7.571,.762)],CHASSIS)
    panel(g,[(10.94,0,5.567,8.56,7.89,.801),(10.79,0,5.876,8.548,7.868,.778)],COBALT)
    box(9.431,0,5.998,4.114,6.25,.345,'dark',.124)
    box(8.177,0,6.342,1.223,3.532,.518,COBALT,.146)
    box(5.552,0,4.075,2.552,5.645,2.02,CHASSIS,.273)
    # Split screens with individually inclined panes and armored mullions
    for j in range(4):
        y=(j-1.5)*1.427
        k((14.717,y,3.845),(15.062,y,5.555),1.408,FRONT,.278)
        k((14.897,y,4.011),(15.19,y,5.456),1.245,TINT,.085)
        if lod:continue
        k((14.958,y-.269,4.033),(15.177,y+.414,5.168),.04,TAR)
        k((14.994,y-.481,4.212),(15.041,y+.281,4.435),.048,'dark')
        box(14.992,y,4.069,.111,.573,.05,MARINE)
        for h in S:
            k((14.935,y+h*.672,3.918),(15.219,y+h*.672,5.534),.099,COBALT,.139)
            box(15.145,y+h*.46,5.586,.143,.16,.079,'amber')
    box(14.625,0,3.411,.836,6.447,.776,COBALT,.187)
    box(14.357,0,2.625,.887,6.739,.794,'black',.107)
    box(14.196,0,1.688,1.271,6.713,.912,'dark',.145)
    c((14.876,-2.238,1.786),(14.876,2.238,1.786),.404,TAR,16)
    if not lod:
        for j in range(61):
            y=(j-30)*.066
            c((14.876,y-.021,1.786),(14.876,y+.022,1.786),.413,'steel' if j%7 else PAINT,16)
        for j in range(19):
            box(14.873,(j-9)*.218,2.625,.146,.101,.721,'steel',.022)
        for j in range(3):
            box(15.047,0,3.24+j*.149,.163,4.117,.098,FRONT)
        for j in range(8):
            box(13.657,(j-3.5)*.753,5.896,2.246,.614,.121,MARINE,.03)
        for j in range(12):
            box(9.436+(j-5.5)*.24,0,6.203,.144,5.786,.157,'black')
    for s in S:
        box(14.775,2.92*s,1.713,.781,1.259,.927,TAR,.118)
        box(15.159,2.92*s,1.714,.156,1.077,.729,'steel',.071)
        box(15.234,2.92*s,1.713,.067,.946,.555,ARC,.029)
        box(14.803,3.112*s,2.951,.57,.574,1.609,'dark',.095)
        box(15.096,3.112*s,3.015,.161,.413,.896,WORK,.034)
        box(15.121,3.112*s,2.406,.169,.35,.19,'amber')
        box(15.046,2.19*s,1.74,.732,.269,1.087,CHASSIS,.075)
        box(14.304,3.201*s,1.036,1.255,.752,.474,CHASSIS,.115)
        box(14.779,3.23*s,1.006,.368,.395,.116,'blue')
        box(11.327,3.744*s,4.717,5.671,.235,1.461,TINT,.086)
        box(11.266,3.784*s,3.538,6.531,.338,.591,COBALT,.086)
        box(8.757,3.956*s,3.581,.253,.1,.112,'amber')
        box(13.952,3.903*s,5.4,.193,.155,.144,RED)
        box(7.486,3.256*s,4.265,1.523,1.195,3.468,COBALT,.144)
        for j in [0,1]:
            box(4.16+j*1.977,3.993*s,2.657,.246,.101,.089,RED)
        if lod:continue
        for j in range(4):
            x=8.611+j*1.805
            k((x,3.893*s,3.946),(x+.231,3.972*s,5.508),.136,COBALT,.173)
            box(x,3.939*s,3.698,.174,.071,.184,'steel',.024)
            box(x,3.946*s,3.42,.563,.061,.16,CHASSIS)
            for dz in [3.424,5.639]:
                c((x,3.922*s,dz),(x,4.004*s,dz),.061,PAINT,8)
        for i in range(12):
            box(7.435,3.854*s,3.284+i*.175,1.261,.149,.101,'dark')
        for j in range(4):
            x=5.095+j*.354
            c((x,2.991*s,2.516),(x,2.991*s,5.25),.132,'steel',10)
            c((x,2.991*s,5.25),(x,2.316*s,5.595),.134,CHASSIS,10)
            for z in [3.07,4.571,4.952]:
                c((x,2.991*s,z),(x,2.991*s,z+.109),.174,BRASS,10)
        for j in range(6):
            c((3.319,1.77*s,4.478+j*.097),(5.02,2.821*s,4.372+j*.101),.047,RUBBER,6)
        for j in [3.94,5.52]:
            box(11.481,3.955*s,j,5.787,.164,.128,'dark',.038)
        box(12.635,3.355*s,5.992,3.875,.183,.157,'steel',.028)
        box(8.187,3.254*s,6.097,1.781,.357,.348,CHASSIS,.08)
        box(8.187,3.438*s,6.096,1.579,.071,.14,'amber')
        k((13.914,3.718*s,5.398),(14.671,4.136*s,5.471),.063,'steel')
        box(14.659,4.128*s,5.233,.171,.294,.608,FRONT,.063)
        box(10.032,3.029*s,2.625,5.131,.884,.342,'dark',.082)
        c((14.291,3.225*s,.815),(14.291,3.225*s,1.542),.229,'steel',12)
        box(14.961,2.034*s,1.295,.316,.259,.453,'gold',.08)
        # Ladder, catwalk at fifth wheel and suspension
        for i in range(4):
            box(8.114,3.593*s,1.207+i*.55,1.173,.783,.093,'steel')
        for j in (-.604,.604):
            c((8.122+j,3.944*s,1.107),(8.122+j,3.949*s,3.562),.051,SUNFLOWER,8)
        for i in AXLES:
            for d in [-.528,.528]:
                k((i,2.36*s,1.137),(i+d,2.189*s,2.341),.215,CHASSIS)
            c((i,2.386*s,1.136),(i,2.386*s,2.392),.189,'steel',10)
            c((i,2.386*s,1.78),(i,2.386*s,2.418),.269,CHASSIS,12)
    for i in AXLES:
        c((i,-3.031,1.056),(i,3.031,1.056),.314,'black',10)
        if lod:
            for s in S:
                c((i,2.436*s,1.052),(i,3.61*s,1.052),1.053,RUBBER,12)
                c((i,3.594*s,1.052),(i,3.711*s,1.052),.603,'dark',10)
    for i in range(4):
        box(-14.47,(i-1.5)*2.152,2.518,.619,.346,.168,RED)
    if lod:return
    cab(g)
    markings(g)
    for i in range(9):
        k((-14.246,(i-4)*.91,3.578),(-15.287,(i-4)*.91,7.481),.174,BRASS,.213)
    for z in [4.002,6.51]:
        box(-14.482-(z-4)*.264,0,z,.248,7.823,.191,SUNFLOWER)
    for i in range(22):
        c((14.247,(i-10.5)*.264,1.274),(14.601,(i-10.5)*.264,.846),.079,'dark',6)


# Bench heights. Roads and machine pads stay flat and terrain rises in
# fractured benches below the higher roads.
BENCH=[(-3100.,251.),(-1015.,238.),(-965.,206.),(-906.,166.),
       (-721.,166.),(-672.,90.),(-545.,90.),(-504.,49.),(-390.,49.),
       (-343.,16.),(-232.,16.),(-193.,0.),(106.,0.),(153.,36.),
       (218.,36.),(283.,88.),(325.,88.),(387.,171.),(450.,171.),
       (541.,291.),(570.,291.),(657.,387.),(1132.,554.),(1899.,474.)]
def height(y):
    j=max(0,min(len(BENCH)-2,bisect_right([x[0] for x in BENCH],y)-1))
    l,h=BENCH[j];r,v=BENCH[j+1]
    return h+(v-h)*(y-l)/(r-l)
def terrain(g):
    rr=random.Random(47110)
    mountain(g)
    rubble(g)
    # low windrows on both sides of the haul route
    for s in S:
        for j in range(112):
            x=j*6-277;y=s*rr.uniform(40.47,42.162)
            g.box((x,y,.05),(rr.uniform(4,9),rr.uniform(1.,3.),rr.uniform(.199,.855)),SNOW,rr.uniform(-.14,.14),.216)

def pipes(g):
    b=g.box;c=g.cyl;k=g.beam
    rr=random.Random(26)
    def tower(x,y,h,m):
        z=height(y)-1.4
        b((x,y,z+1.38),(4.13,4.13,2.784),'concrete')
        for s in S:
            for u in S:
                k((x+s*1.37,y+u*1.37,z),(x+s*.623,y+u*.623,h),.166,'dark')
        for i in range(7):
            w0=1.37-i*.107;w1=w0-.107
            r=z+(h-z)*i/7;l=z+(h-z)*(i+1)/7
            for s in S:
                k((x+s*w0,y-w0,r),(x-s*w1,y-w1,l),.109,'steel')
                k((x-s*w0,y+w0,r),(x-s*w1,y-w1,l),.091,'dark')
            b((x,y,l),(2*w1+.103,2*w1+.103,.108),BRASS)
        b((x,y,h),(2.566,2.251,1.238),CHASSIS)
        b((x,y,h+.635),(2.581,2.27,.104),SNOW)
        b((x,y-1.155,h+.116),(1.82,.224,.406),m)
        b((x+.155,y,h+.922),(.412,.412,.634),m)
    for i in range(-6,8):
        x=44+51*i
        points=[(x-15,-273,45),(x-7,-179,26),(x,-113,20),
                (x,-46,28.46),(x+2,47,19.84),(x+14,112,23),(x+37,193,62)]
        for j,p in enumerate(points):
            tower(*p,rr.choice([SEA,RED,'amber']))
            if j:
                for dx in [-.42,.42]:
                    c(add(points[j-1],(dx,0,0)),add(p,(dx,0,0)),.357,PAINT,8)
                cable(g,add(points[j-1],(-.7,0,-.671)),add(p,(-.7,0,-.671)),2.531,.086,CHASSIS,7)
        if i%3==2:continue
        for j in [1,3,4,6]:
            p=points[j]
            c(p,add(p,(51,0,0)),.183,'steel',8)
            cable(g,p,add(p,(51,0,0)),2.713,.078,CHASSIS,6)
    for j in range(8):
        y=rr.choice([-160,-324,-466,-598,76,98,172,228])
        x=rr.choice([-1,1])*rr.uniform(124,285)+100
        z=height(y)
        for k0 in range(6):
            q=x+k0*10
            b((q,y,z+4),(9.45,13.09,9.28),rr.choice([FLINT,'dark',MARINE]))
            b((q,y,z+8.75),(9.73,13.34,.55),SNOW)
            b((q,y-6.655,z+6),(7.211,.314,.528),WORK)
            c((q,y,z+9),(q,y,z+rr.uniform(11,26)),1.296,'grey',9)
        c((x,y,z+8),(x+52,y,z+8),.88,BRASS,8)


# Open-truss excavator with a twin gallows and counterweighted discharge arm.
# Local +X is the cutting boom, +/-Y are the walkway sides.
CENTER=(145.,0.,105.)
def truss(g,p,q,w,h,n,r=.47,links=True):
    k=g.beam
    def at(t,y=0,z=0):return add(add(mul(p,1-t),mul(q,t)),(0,w*y*.5,h*z*.5))
    for s in S:
        for t in S:k(at(0,s,t),at(1,s,t),1.728*r,CHASSIS)
        k(at(0,s*.77,.57),at(1,s*.77,.57),r*.87,BRASS)
        k(at(0,s,1.065),at(1,s,1.065),r*.778,CLOUD)
        if links:
            for i in range(3):
                k(at(0,s*(.72-i*.102),-.44),at(1,s*(.72-i*.102),-.44),.389,COBALT)
    for i in range(n):
        a=i/n;b=(i+1)/n
        for s in S:
            k(at(a,s,-1),at(b,s,1),r,'dark')
            k(at(a,s,1),at(b,s,-1),.89*r,FLINT)
            k(at(a,s,-1),at(a,s,1),r*1.167,MARINE)
            k(at(a,s,-1),at(a,-s,-1),r*.896,CHASSIS)
        k(at(a,1,1),at(a,-1,1),.86*r,'grey')
        if links:
            k(at(a,.629,.14),at(a,-.629,.14),r*1.54,BRASS)
            k(at(a,1.264,1.36),at(a,1.264,1),.13,'grey')
            k(at(a,1.264,1.36),at(b,1.264,1.36),.134,SUNFLOWER)
        if i%3==0:g.box(at(a,-1,1.13),(.567,.544,.592),'amber')
    k(at(0,0,.291),at(1,0,.291),w*.693,TAR,.454)
    k(at(0,0,-.79),at(1,0,-.79),w*.539,RUBBER,.317)
def excavator(g):
    cables(g)
    b=g.box;c=g.cyl;k=g.beam
    for i in [-2,0,2]:
        for s in S:
            x=i*9.447;y=s*14.769
            b((x,y,5.048),(16.435,10.34,9.924),CHASSIS,0,1.924)
            b((x,y,5.124),(14.73,10.829,5.42),'dark',0,.73)
            for j in range(5):
                u=x+(j-2)*2.816
                c((u,y,4.724),(u,y+s*5.57,4.724),1.33,BRASS,10)
            for j in range(14):
                u=x+(j-6.5)*1.118
                b((u,y,9.358),(1.017,10.676,1.259),TREAD)
                b((u,y,.489),(1.017,10.676,1.259),TREAD)
    b((0,0,11.6),(51.65,34.247,6.722),COBALT,0,2.521)
    for z,depth,rad,m in [(14.4,4,16.89,CHASSIS),(17.8,1.87,19.71,'steel'),(18.8,1.731,18,OXIDE),
                          (20.117,2.21,19.,'dark'),(21.648,1.646,23.998,'steel'),(22,8,22.26,MARINE)]:
        c((0,0,z),(0,0,z+depth),rad,m,32)
    for i in range(40):
        a=i*tau/40
        def pt(R,z,da=0):return (R*cos(a+da),R*sin(a+da),z)
        b(pt(22.612,25.716),(1.149,2.876,6.106),CHASSIS,a)
        b(pt(24.297,22.754),(3.637,3.964,.396),'dark',a)
        b(pt(25.908,22.887),(.227,3.991,.418),SUNFLOWER,a)
        k(pt(25.896,22.869),pt(25.896,24.481),.152,'grey')
        k(pt(25.896,24.481),pt(25.896,24.481,tau/40),.146,SUNFLOWER)
        if i%2==0:b(pt(26.096,22.507),(.475,1.682,.362),WORK,a)
    b((1,0,31.44),(64.694,40.337,5.937),CHASSIS,0,1.914)
    b((1,0,34.235),(65.137,40.853,.702),FLINT)
    for s in S:
        for i in range(5):
            x=(i-2)*12.42;y=s*16
            b((x,y,38.537),(12.22,8.167,8.619),[COBALT,OXIDE,'dark',MARINE,BRASS][i],0,.342)
            b((x,y,42.913),(12.402,8.427,.531),SNOW)
            b((x,20.15*s,39.934),(10.967,.553,2.866),CHASSIS)
            for j in range(9):
                b((x+(j-4)*1.179,20.469*s,40.187),(.934,.21,1.173),WORK if (j+i)%4==0 else TINT)
            for j in range(6):
                b((x+(j-2.5)*1.947,20.51*s,36.45),(.224,.579,3.798),'steel')
            c((x,y,42.847),(x,y,45.812),1.088,'steel',10)
            b((x,20.525*s,34.26),(1.728,.605,.463),RED if i==2 else 'light')
        for j in range(5):
            z=9.827+5.015*j
            k((-25.238,17.384*s,z),(-31.7,17.384*s,z+5.08),1.847,'steel',.512)
            for n in range(9):
                b((-25.238-.722*n,17.384*s,z+n*.568),(.761,2.174,.178),BRASS)
    # Twin elevated lattice masts and bracing, cables physically attached to boom.
    for s in S:
        def mast(t,v=0,u=0):
            return (-.91+8.613*v+(4.841-5.601*v)*t,s*(12.241-4.263*t)+u*2.572,34.247+t*127.75)
        for j in S:
            for m in S:k(mast(0,j,m),mast(1,j,m),1.34,CHASSIS)
            for i in range(12):
                a=i/12;e=(i+1)/12
                k(mast(a,j,-1),mast(e,j,1),.688,'dark')
                k(mast(a,-1,j),mast(e,1,j),.703,'steel')
                k(mast(a,1,j),mast(e,-1,j),.484,'dark')
                k(mast(a,1,j),mast(a,-1,j),.517,BRASS)
            c(mast(1,j,-1.57),mast(1,j,1.57),3.82,OXIDE,16)
        b(mast(1),(15.47,9.6,2.35),CHASSIS)
        b(add(mast(1),(0,0,5.171)),(1.263,1.263,2.481),RED)
        for i in range(4):
            x=68+i*21.8
            p=(x,s*7.966,46.+x*.46)
            cable(g,mast(.989,1,.671-i*.412),p,.684,.249 if i%2 else .419,CHASSIS,6)
            cable(g,mast(.996,-1,.832-i*.52),(-69.-i*9.6,s*8.,46.9),1.101,.286,'dark',6)
            c(add(p,(-1.,0,-6)),add(p,(.76,0,3.3)),1.039,MARINE,8)
    for z in [.4,.75,.975]:
        for s in S:
            k((3.81+4*s,-11,34+z*128),(3.81+4*s,11,34+z*128),1.146,CHASSIS)
    truss(g,(-4.,0,35.17),CENTER,16.618,15.148,19,.814)
    truss(g,(-5.,0,36.57),(-109.,0.,39.18),16.241,14.231,14,.711)
    truss(g,(2.,0,21.67),(-136.,0.,20.46),10.372,7.791,19,.431)
    for s in S:
        for j in range(24):
            x=j*5.78+3
            z=45.974+x*.466
            k((x,8.384*s,z),(x,10.432*s,z),.277,BRASS)
            k((x,10.432*s,z),(x,10.432*s,z+1.472),.132,'steel')
            k((x,10.432*s,z+1.472),(x+5.78,10.432*s,z+4.165),.162,SUNFLOWER)
            k((x,10.432*s,z),(x+5.78,10.432*s,z+2.693),1.892,FLINT,.276)
    for j in range(9):
        x=-116+j*3.424
        b((x,0,35),(3.148,26.91,14.84),CHASSIS if j%2 else OXIDE,0,.669)
        b((x,0,42.432),(3.13,26.925,.423),CLOUD)
        for s in S:
            b((x,13.681*s,35),(.612,.741,12.792),SUNFLOWER)
    for j in [-1,1]:
        c((-105.431,j*2,45.96),(-105.431,j*9.231,45.96),4.99,'steel',20)
        for k0 in range(6):
            c((-105.431,j*(2+k0*1.37),45.96),(-105.431,j*(2.481+k0*1.37),45.96),5.382,RUBBER,20)
    c((-116,0,41),(-116,0,61),.397,'dark',10)
    c((-116,0,61),(-116,0,64),.923,'signal',10)
    c((145,-19.,105),(145,19.,105),4.136,BRASS,24)
    for s in S:
        b((121.786,10.85*s,96.53),(17.152,11.173,16.92),CHASSIS,0,.952)
        b((121.786,10.85*s,105.109),(17.145,11.391,.921),CLOUD)
        b((120.849,16.447*s,100.786),(10.334,.497,3.23),TINT)
        for n in range(8):
            b((116.186+n*1.34,16.777*s,100.83),(.203,.583,3.591),BRASS)
            b((116.186+n*1.34,16.816*s,95.45),(.834,.604,.268),WORK)
        for n in range(13):
            b((115.274+n,16.419*s,90.964),(.752,.72,4.628),OXIDE)
        b((122.116,17.916*s,97.),(19.628,3.172,.358),'steel')
        for j in range(11):
            k((112.411+j*1.921,19.169*s,97.),(112.411+j*1.921,19.169*s,98.59),.174,'steel')
        k((112.411,19.169*s,98.59),(131.63,19.169*s,98.59),.188,SUNFLOWER)

def rotor(g):
    bearing(g)
    # Triple digging wheels on one shaft. Bucket mouths lead the rotation.
    k=g.beam;c=g.cyl
    for y in (-12.,0.,12.):
        def P(a,r,u=0):return (r*cos(a),y+u,r*sin(a))
        c((0,y-4.54,0),(0,y+4.54,0),9.375,COBALT,32)
        for s in S:
            c((0,y+s*4.48,0),(0,y+s*5.135,0),7.87,'dark',28)
            c((0,y+s*5.04,0),(0,y+s*5.576,0),6.43,CHASSIS,24)
        for j in range(17):
            a=tau*j/17;b=tau*(j+1)/17
            k(P(a,6),P(a+.082,23.881),3.911,CHASSIS,7.714)
            k(P(a,21.33),P(b,21.33),8.181,COBALT,4.676)
            k(P(a,23.491),P(b,23.491),8.811,FLINT,1.373)
            k(P(a,23.615),P(a+.116,28.831),9.294,OXIDE,1.616)
            k(P(a+.116,28.831),P(a+.263,30.135),9.614,'dark',1.159)
            for s in S:
                k(P(a,22.62,4.36*s),P(a+.183,28.84,4.36*s),1.039,CHASSIS,4.18)
                k(P(a+.156,27.76,4.36*s),P(a+.261,30.01,4.36*s),.892,BRASS,1.362)
                k(P(a,23.178,4.54*s),P(b,23.178,4.54*s),.477,'steel',.987)
                k(P(a,7.628,4.283*s),P(a+.094,20.128,4.382*s),.616,MARINE,.862)
                c(P(a,6.851,5.057*s),P(a,6.851,5.338*s),.495,'steel',8)
            for t in range(5):
                u=(t-2)*1.965
                k(P(a+.214,29.323,u),P(a+.305,30.731,u),1.121,PAINT,.961)


def foundry(g):
    # At the upper lip of the quarry the cut is bridged by utility galleries.
    # One snow-clad machine portal centered on the flight path.
    b=g.box;c=g.cyl;k=g.beam
    rr=random.Random(4328)
    def box(x,y,z,X,Y,Z,m,bevel=0):
        b((x+100,y,z),(X,Y,Z),m,0,bevel)
    def pipe(x,y,z,d,r,m):
        c((100+x,y,z),(100+x,y-d,z),r,m,10)
    box(0,-1018,239,1224,46,70,CHASSIS,3.14)
    box(0,-1018,274.34,1224,46,.88,CLOUD)
    for j in range(-25,26):
        x=j*22
        H=rr.uniform(277,295) if abs(x)>40 else 277.
        box(x,-1018,264.5,21,53.4,23,'dark',1.72)
        box(x,-1018,(H+264)*.5,18.5,50,H-264,FLINT,1.78)
        box(x,-1018,H,16.3,48,1.14,SNOW)
        box(x,-1045,246,19,1.31,49,COBALT,.51)
        for n in range(6):
            box(x,-1045.72,234+n*6.45,14,.94,1.61,'black')
            if n%2==0:box(x,-1046.16,234+n*6.45,7.4,.61,.533,'light')
        for u in S:
            box(x+u*10,-1046,251,1.66,6.93,49.28,CHASSIS)
            pipe(x+u*5,-991,H+.569,54,.814,'steel')
    for s in S:
        # Towers and apron roofs flank the transfer runs
        for i in range(7):
            x=s*(127+i*58)
            box(x,-1146,248,54,187,49,FLINT,4.11)
            box(x,-1146,272.62,52,187,1.11,SNOW)
            for u in range(5):
                pipe(x+8.12*(u-2),-1054,272.885,178,2.449,rr.choice([CLOUD,FLINT,CHASSIS]))
                box(x+8.12*(u-2),-1142,275,3.6,179,1.07,SNOW)
            for j in range(18):
                box(x+rr.uniform(-23,23),-1234,251+j,2.442,12,.75,WORK)
        # Supported trussed catwalk
        for i in range(19):
            x=s*26;y=-1042-i*13.745;z=261.+i*1.137
            k((x+100,y,z),(x+100,y-13.745,z+1.137),3.96,CHASSIS,5.133)
            k((x+100,y,z-15),(x+100,y-13.745,z-13.863),3.716,COBALT,2.97)
            k((x+100,y,z-15),(x+100,y-13.745,z),2.176,'steel')
            k((x+100,y,z),(x+100,y-13.745,z-15),1.476,'dark')
            box(x,y,z+2.73,4.26,1.71,1.26,BRASS)
            box(x,y,z+3.46,3.277,.767,.376,'amber')
            if i%4==1:
                box(x,y,249,8,9,46,'dark',.471)
                box(x,y,272,9,10,2,CLOUD)
        box(29*s,-1047,261,8.89,15.58,36.73,FLINT,2.617)
        box(30*s,-1052,256,6.78,8.14,34.31,CHASSIS,1.74)
        box(28.4*s,-1057,268,5.214,1.32,1.74,WORK)
        box(32.4*s,-1045,276,5.38,8.52,6.48,PAINT)
        box(32.4*s,-1045,281,2.38,2.52,4.48,RED)
    box(0,-1045,258,54,13,36,TAR,2.316)
    for j in range(21):
        box((j-10)*2.274,-1052,265,2.044,1.663,15,SLATE)
    box(0,-1043,277,62,21,5,'steel',2.327)
    box(0,-1043,279.623,58,19,1.443,SNOW)
    for i in range(92):
        y=-1048-i*2.88;z=260+i*.264
        box(0,y,z-3.63,51,2.946,5.23,CHASSIS)
        box(0,y,z,44,2.638,2.31,CLOUD if i%9 else CHASSIS,.412)
        for x in [-18,-16,16,18,-5,5]:
            box(x,y,z+1.285,.514,2.803,.589,'steel')
        if i%6==0:
            box(0,y,z+1.74,38,.438,.352,'dark')
            for s in S:
                box(13*s,y,z+2.264,1.728,1.993,1.194,BRASS)
                box(13*s,y,z+3.09,1.041,1.431,.652,RED)
    # Foreground transfer stations alternate across the route
    for i in range(10):
        y=-1282-i*63.;z=303+i*6.38
        box(0,y,z-59,978,64,88,CHASSIS)
        box(0,y,z-14,978,65,2,SLATE)
        for j in range(-7,8):
            x=j*55
            h=z+rr.uniform(-7,1)
            if abs(j)>=2:h+=rr.uniform(0,19)
            box(x,y,h-10,53,57,20,rr.choice([COBALT,'dark',FLINT,ORE]),2.693)
            box(x,y,h+.29,50.123,54,1.1,CLOUD)
            for n in range(6):
                X=x+7.941*(n-2.5)
                R=rr.uniform(1.374,3.128)
                pipe(X,y+28,h+.5,56,R,rr.choice(['steel',BRASS,CHASSIS,COBALT]))
                if abs(x)>124:continue
                for l in range(4):
                    pipe(X,y+25-l*14,h+.5,.861,R+.422,OXIDE if n%2 else 'dark')
                box(X,y,h+R+.541,R*.894,52,.678,SNOW)
            box(x,y-26,h+4.286,51,3.199,2.016,CHASSIS)
            box(x,y-26,h+5.336,47.621,2.919,.548,CLOUD)
            box(x,y-27.673,h+4.378,5.463,.412,.793,RED)
            if abs(j)==1 and j%2+i%2==1:
                box(x,y-17,h+7.165,24.136,15.67,14.121,COBALT,1.665)
                box(x,y-17,h+14.232,22.023,14.316,.661,SNOW)
                box(x,y-24.83,h+10.49,18.555,1.669,2.011,TINT)
                for s in S:
                    box(x+s*9,y-17,h+17.746,1.158,1.244,7.822,BRASS)
                    box(x+s*9,y-17,h+22.7,1.712,1.77,2.763,RED)
                    for n in range(7):
                        box(x+s*(.776+n*1.286),y-25.72,h+10.488,.379,.511,1.256,WORK)
        # Service galleries on the snow between paired trunk lines
        for n in range(-7,8):
            x=n*3.72;h=z+7.38
            pipe(x,y+32,h,65,1.348,[BRASS,CHASSIS,'steel',SUNFLOWER,'dark'][n%5])
            for j in range(3):pipe(x,y-20+j*19,h,1.371,1.653,CHASSIS)
        for j in range(4):
            box(0,y-24+j*16,z+5.195,67,1.978,1.945,'dark')
            for s in S:box(s*32,y-24+j*16,z+1,1.918,2.08,14.263,BRASS)

# wheel heading is local +X transformed to world coordinates
RIGS=[(186.,-286.,16.,pi+.039,1),
      (39.,-445.,49.,-.05,1),
      (136.,-573.,90.,pi+.098,1),
      (117.,-655.,90.,-pi/2,1),
      (-204.,-380.,27.,-1.067,1),
      (447.,-366.,31.,3.88,1)]
def diggers(t):
    return [np.array((x,y,z))+rz(a)@np.asarray(CENTER) for x,y,z,a,_ in RIGS]
def models():
    return {'M_hauler':truck,'M_tyres':tire,'M_pass':lambda g:truck(g,False,True),
            'M_empty':lambda g:truck(g,True),'M_loaded':lambda g:truck(g,True,True),
            'M_terrain':terrain,'M_grid':pipes,'M_bucket':rotor,
            'M_digger':excavator,'M_works':foundry}
def traffic(t):
    # Time offsets produce distinct relative velocities for the crossing traffic.
    rows=[(-10.91,-25.1,158.6),(-28,13,-53),(14,-14.88,142),
          (28,16.1,68),(0,16,124),(0,16,-82)]
    for i,(y,v,start) in enumerate(rows):
        for j in ([0] if i>3 else [-2,-1,0,1,2]):
            x=start+v*t+j*(91+7*i)
            yield (x,y,0.),v
    for i,y in enumerate([-81,-158,-248,-309,-414,-486,-542,-605,-773,-863]):
        v=13.6*(-1)**i
        for j in [-1,0,1]:
            x=95+j*129+42*sin(i*4.711)+v*(t-11)
            if y==-773 and j==0:continue
            yield (x,y,height(y)+.25),v

def instances(t):
    out=[('M_terrain',O,I)]
    out.append(('M_grid',O,I))
    if t>17.7:out.append(('M_works',O,I))
    if t<19.8:
        out.append(('M_hauler',(16*t,0.,0.),I))
        for x in AXLES:
            for s in S:out.append(('M_tyres',(16*t+x,3.099*s,1.056),ry(t*16/1.056)))

    if t<19.8:
        for p,v in traffic(t):
            if p[1]<-292 and t<8.:continue
            if p[1]<-628 and t<11.:continue
            if v<-20. and abs(p[0]-(158.6+v*t))<1. and t<6.5:
                out.append(('M_pass',p,rz(pi)))
                for x in AXLES:
                    for s in S:
                        out.append(('M_tyres',(p[0]-x,p[1]+3.099*s,1.056),ry(t*v/1.056)))
            else:
                out.append(('M_empty' if v>0 else 'M_loaded',p,rz(0 if v>0 else pi)))
    for i,(x,y,z,a,size) in enumerate(RIGS):
        if t<[7.58,9.95,11.83,13.01,8.6,8.6][i]:continue
        p=np.array([x,y,z]);m=rz(a)
        out.append(('M_digger',p,m))
        out.append(('M_bucket',p+m@np.asarray(CENTER),m@ry(-.246*t+i*.69)))
    return out






def cab(g):
    b=g.box;c=g.cyl;k=g.beam
    rr=random.Random(406)
    rub=(.073,.086,.093,.08,.572,0)
    iron=(.297,.316,.335,.75,.281,0)
    brushed=(.519,.559,.598,.807,.246,0)
    faded=(.298,.403,.465,.484,.417,0)
    slate=(.139,.215,.266,.492,.384,0)
    moss=(.223,.264,.234,.56,.37,0)
    glow=(.31,.583,.675,.24,.161,.773)
    ember=(.964,.425,.093,.113,.203,2.1)
    def box(x,y,z,X,Y,Z,m,d=0):b((x,y,z),(X,Y,Z),m,0,d)
    def fast(x,y,z,r=.033):
        c((x-.053,y,z),(x+.031,y,z),r*1.46,rub,8)
        c((x+.022,y,z),(x+.048,y,z),r,brushed,6)
    def pipe(points,r,m):
        for a,u in zip(points,points[1:]):c(a,u,r,m,8)
    # Cooling pack, snow guards, headlamp hoods and split-service bumper
    for s in S:
        box(15.034,2.924*s,2.164,1.277,1.487,.165,iron,.051)
        box(15.195,2.924*s,2.259,.744,1.427,.064,CLOUD,.018)
        box(15.054,2.924*s,1.26,1.209,1.468,.152,CHASSIS,.044)
        for u in S:
            y=2.924*s+.602*u
            box(15.242,y,1.713,.381,.111,.869,iron,.043)
            for v in S:
                fast(15.422,y,1.712+.32*v,.041)
                box(15.304,2.92*s+.162*v,1.713,.096,.039,.598,CHASSIS)
            box(15.176,3.108*s+.257*u,2.941,.202,.082,1.227,iron,.033)
            box(15.213,3.111*s+.134*u,3.035,.061,.028,.946,FRONT)
        for z in [2.668,2.996,3.316]:
            box(15.222,3.109*s,z,.095,.461,.047,RUBBER)
        box(15.095,3.108*s,3.586,.628,.874,.185,COBALT,.045)
        box(15.148,3.108*s,3.701,.474,.863,.059,CLOUD,.027)
        for j in range(5):
            box(14.991,2.595*s,2.446+.212*j,.289,.258,.082,brushed,.021)
        box(14.633,3.717*s,2.312,.772,.242,2.475,CHASSIS,.071)
        for j in range(4):
            box(15.041,3.718*s,1.432+.472*j,.156,.227,.317,BRASS if j%2 else PAINT,.042)
        for j in [-.337,.337]:
            fast(15.357,2.904*s+j,2.16,.048)
        # Tow hook, jacking points and articulated winch cradle
        c((15.139,s*2.255,1.189),(15.139,s*2.595,1.189),.193,iron,14)
        c((15.139,s*2.553,1.189),(15.139,s*2.676,1.189),.104,'gold',6)
        for u in [-.117,.117]:
            k((14.994,s*(2.425+u),1.196),(15.392,s*(2.425+u),.821),.121,SUNFLOWER)
        c((15.392,s*2.227,.821),(15.392,s*2.613,.821),.094,SUNFLOWER,10)
        c((14.88,s*1.956,1.784),(14.88,s*2.147,1.784),.511,CHASSIS,22)
        c((14.88,s*2.016,1.784),(14.88,s*2.089,1.784),.538,brushed,22)
        for z in [2.292,2.967]:
            box(15.024,1.141*s,z,.314,2.185,.144,iron,.043)
            box(15.174,1.141*s,z+.019,.081,2.196,.043,brushed)
            for i in range(7):fast(15.207,s*(.284+i*.284),z,.026)
        for n in range(5):
            z=2.387+n*.115
            box(14.992,1.144*s,z,.144,2.049,.037,CHASSIS)
        box(15.018,2.206*s,2.552,.367,.179,.733,CHASSIS,.039)
        box(15.104,1.834*s,3.346,.317,.953,.461,slate,.068)
        box(15.281,1.834*s,3.349,.128,.773,.296,TAR,.033)
        for i in range(4):
            box(15.372,(1.568+i*.179)*s,3.382,.133,.119,.134,ember if i==1 else brushed,.024)
        for i in range(3):
            box(15.256,s*(.62+i*.234),3.351,.193,.153,.518,iron,.021)
        for i in range(15):
            box(15.193,s*(.076+i*.134),3.78,.662,.119,.101,'grey',.023)
    box(15.043,0,2.699,.472,.329,.732,CHASSIS,.06)
    box(15.102,0,3.394,.498,1.012,.58,iron,.074)
    box(15.362,0,3.411,.132,.843,.469,TAR,.041)
    for j in range(7):
        box(15.437,-.324+j*.107,3.428,.034,.073,.312,faded if j%3 else OXIDE)
    # Visor overlays. Each windshield gets a deep reveal, recessed fastener
    # strip, powered wipers, dimly visible lower instrumentation and a roof lip.
    for j in range(4):
        y=(j-1.5)*1.427
        box(15.223,y,5.542,.793,1.436,.145,iron,.043)
        box(15.261,y,5.659,.691,1.393,.113,COBALT,.033)
        box(15.214,y,5.716,.429,1.255,.047,CLOUD,.014)
        box(15.129,y,3.898,.413,1.447,.187,slate,.044)
        for s in S:
            yy=y+s*.648
            k((15.035,yy,3.936),(15.341,yy,5.477),.162,rub,.218)
            k((15.16,yy,3.969),(15.461,yy,5.442),.081,faded,.119)
            for z in [4.046,4.954,5.339]:
                fast(15.21+.198*(z-3.966),yy,z,.025)
            box(15.641,y+s*.47,5.542,.119,.274,.102,ember,.026)
        # The lower edge and split windshield wiper remain in silhouette
        box(15.116,y,4.118,.153,1.116,.114,CHASSIS,.025)
        for w in range(5):
            box(15.195,y-.428+w*.206,4.131,.034,.164,.032,glow if (j+w)%3==0 else iron)
        c((15.113,y-.36,3.949),(15.336,y-.36,3.949),.084,iron,10)
        pipe([(15.321,y-.36,3.942),(15.341,y-.196,4.23),(15.399,y+.237,4.923)],.029,iron)
        k((15.306,y-.26,4.173),(15.451,y+.457,5.143),.036,TAR,.054)
    for s in S:
        # Reinforced corners with a triangular windshield protector
        y=3.06*s
        box(14.704,y,4.682,.653,.714,1.758,slate,.123)
        box(14.732,3.467*s,4.728,.537,.394,1.892,iron,.087)
        for j in range(8):
            box(15.073,y,4.126+j*.157,.127,.531,.084,CHASSIS,.026)
        k((15.174,2.814*s,3.898),(14.174,3.932*s,5.616),.196,COBALT,.225)
        k((15.142,2.823*s,4.072),(14.651,3.551*s,5.519),.103,brushed,.089)
        k((15.175,2.771*s,5.517),(14.406,3.836*s,5.517),.207,iron)
        pipe([(15.011,3.619*s,3.774),(14.857,3.909*s,4.071),(14.217,4.043*s,5.429),
              (13.828,4.043*s,5.62),(12.641,4.043*s,5.62)],.079,iron)
        box(14.383,3.739*s,5.669,.673,.767,.356,CHASSIS,.079)
        for i in range(3):
            box(14.543+i*.16,3.937*s,5.675,.11,.204,.107,RED)
        for x in [8.717,10.541,12.334,14.121]:
            k((x,3.925*s,4.071),(x+.192,4.01*s,5.504),.191,iron,.136)
            box(x,3.954*s,3.385,.118,.138,.781,brushed,.035)
            for i in [-.24,.24]:
                c((x,3.981*s,3.363+i),(x,4.076*s,3.363+i),.054,'steel',6)
        for j in range(3):
            x=9.609+j*1.788
            box(x,3.895*s,3.288,1.641,.207,.869,slate,.089)
            box(x,4.036*s,3.292,1.492,.147,.757,COBALT,.049)
            box(x-.466,4.117*s,3.443,.37,.081,.124,rub,.032)
            box(x-.466,4.168*s,3.473,.311,.075,.061,brushed)
            box(x,4.126*s,3.038,1.248,.051,.071,moss)
            for i in range(8):
                box(x+(i-3.5)*.155,4.11*s,5.77,.097,.157,.22,iron,.018)
        # Deep sides of the cooling modules and hydraulic-vacuum accumulators
        for i in range(3):
            x=3.546+i*.417
            c((x,2.89*s,3.428),(x,2.89*s,4.944),.219,iron,10)
            c((x,2.89*s,4.788),(x,2.89*s,5.125),.161,brushed,10)
            for u in [3.59,4.326,4.714]:
                c((x,2.89*s,u),(x,2.89*s,u+.074),.232,BRASS,10)
            pipe([(x,2.89*s,5.101),(x,2.89*s,5.31+i*.13),(x+.26,2.89*s,5.541+i*.13),
                  (6.048,2.69*s,5.57+i*.13),(6.486,2.416*s,5.293)],.059,rub)
        for i in range(6):
            y=(2.566+i*.165)*s
            cable(g,(.122,y,3.236),(4.581,y,4.314),.431+i*.077,.054,RUBBER,9)
        for x,y,z in [(-2.831,3.819*s,4.613),(1.06,3.737*s,2.575),(3.61,2.312*s,4.794)]:
            c((x,y-.386*s,z),(x,y+.328*s,z),.373,iron,12)
            c((x,y+.311*s,z),(x,y+.389*s,z),.251,OXIDE,12)
            c((x,y+.373*s,z),(x,y+.436*s,z),.137,brushed,6)
        # Roof air intakes, frosted rim, individual access hatches and heater grids
        box(9.773,2.511*s,6.33,3.078,1.368,.649,CHASSIS,.123)
        box(9.753,2.511*s,6.626,2.947,1.281,.178,iron,.051)
        box(9.753,2.511*s,6.728,2.793,1.094,.087,rub,.043)
        for i in range(14):
            box(8.496+i*.19,2.511*s,6.816,.123,1.152,.116,brushed,.029)
        for i in range(3):
            x=11.873+i*.966
            box(x,2.57*s,6.035,.893,2.004,.252,slate,.065)
            box(x,2.55*s,6.197,.698,1.826,.093,faded,.03)
            for dy in [-.642,.64]:
                box(x,2.55*s+dy,6.291,.374,.103,.164,iron,.021)
        for i in range(4):
            y=s*(.386+i*.264)
            pipe([(7.246,y,5.942),(7.246,y,6.708),(7.808,y,6.924),
                  (10.441,y,6.924),(11.187,y,6.065)],.11,iron if i%2 else MARINE)
        for i in range(7):
            x=6.977+i*1.174
            box(x,3.519*s,6.152,.199,.493,.522,CHASSIS,.076)
            if i%2==0:box(x,3.701*s,6.342,.123,.304,.242,WORK)
        for off,mat in [(0,iron),(.189,'steel'),(.326,CHASSIS)]:
            c((6.97,(3.211+off)*s,6.308),(14.194,(3.211+off)*s,6.308),.093,mat,8)
        for i in range(34):
            x=rr.uniform(-14.67,1.641)
            box(x,3.914*s,7.68,rr.uniform(.16,1.22),rr.uniform(.128,.442),rr.uniform(.032,.141),SNOW,.019)
        for i in range(5):
            x=-12.421+i*3.021
            for t in S:
                for j in range(4):
                    z=4.176+j*.831
                    c((x+t*.739,s*(3.792+.123*(z-4)),z),(x+t*.739,s*(4.009+.123*(z-4)),z),.061,brushed,6)
            box(x,4.141*s,6.16,.71,.051,.234,OXIDE)
            for j in range(3):
                box(x,4.187*s,6.089+j*.069,.431-j*.091,.033,.034,CLOUD)
    box(10.087,0,6.913,.268,2.91,.293,CHASSIS,.071)
    box(9.121,0,7.101,1.646,.767,.373,COBALT,.097)
    box(9.162,0,7.319,1.344,.443,.095,CLOUD,.037)


def rubble(g):
    rr=random.Random(73)
    shard=(.309,.338,.351,.083,.788,0)
    frost=(.575,.625,.675,.086,.781,0)
    mud=(.238,.209,.166,.104,.767,0)
    stone=[SLATE,FLINT,ORE,shard,FLINT,SLATE,ORE,mud,shard]
    glaze=[frost,CLOUD,SNOW,FLINT,shard,frost]
    # Spoil bank follows a meandering ridge below each cutting face.
    # Lateral edges feather into the snow. Truck routes stay below the berm.
    def h(x,y,y0,w,H):
        q=abs((y-y0-3.1*sin(.041*x)-2.43*cos(.083*x))/w)
        r=1.25+.288*sin(.097*x-.176*y)+.169*cos(.31*x+.146*y)
        return height(y)+H*r*max(0,1-q)**1.49-.137
    def chip(x,y,z,r):
        a=rr.random()*tau
        T=rr.uniform(.356,.929)
        n=rr.choice([3,4,4,5])
        p=[];v=[]
        for j in range(n):
            t=a+(j+rr.uniform(-.194,.194))*tau/n
            c=cos(t)*r;d=sin(t)*r
            p.append((x+c,y+d,z-r*.538))
            v.append((x+c*rr.uniform(.307,1.186),y+d*rr.uniform(.336,1.046),z+r*T*rr.uniform(.228,1.178)))
        g.mesh(p+v,[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)],rr.choice(stone))
        g.mesh(v,[(0,j,j+1) for j in range(1,n-1)],rr.choice(glaze if rr.random()<.382 else stone))
    for y0,w,H,x0,L,nx,ny,num in [
        (-58,6,.663,70,219,114,10,960),(-131,13,1.96,73,261,125,12,1320),
        (-204,14,2.626,81,306,146,14,1730),(-278,17,3.1,61,303,134,16,1490),
        (-373,13,2.2,22,211,87,10,570),(-508,13,2.16,119,252,96,16,580),
        (-592,12,2.612,69,203,123,17,1860),(-748,14,3.24,72,217,170,18,2900),
        (-805,23,3.245,105,149,242,56,17640),(-839,9,2.655,54,197,133,17,2620),
        (-897,13,1.611,34,178,132,12,2110),(-935,12,2.719,146,297,91,13,866)]:
        prev=None
        for j in range(ny+1):
            row=[]
            for i in range(nx+1):
                x=x0+L*((i+rr.uniform(-.34,.34))*2/nx-1)
                y=y0+w*((j+rr.uniform(-.35,.35))*2.83/ny-1.415)
                z=h(x,y,y0,w,H)+rr.uniform(-.431,.534)
                if i==0 or i==nx or j==0 or j==ny:z-=2.631
                row.append((x,y,z))
                if i*j:
                    g.mesh([prev[i-1],prev[i],row[i],row[i-1]],[(0,1,2),(0,2,3)],rr.choice(stone if rr.random()<.8 else glaze))
            prev=row
        for j in range(num):
            x=rr.uniform(x0-L,x0+L);y=rr.uniform(y0-w*1.29,y0+w*1.29)
            if y0==-805 and j%2:
                x=rr.gauss(94,46);y=rr.gauss(-805,17)
            z=h(x,y,y0,w,H)
            r=.121+rr.random()**1.54*(1.034 if y0<-700 else 1.28)
            chip(x,y,z,r)



def bearing(g):
    # Coaxial service plates and pinned inspection hatches turn with the shaft.
    b=g.box;c=g.cyl;k=g.beam
    for s in S:
        def p(a,r,y):return (r*cos(a),s*y,r*sin(a))
        def drum(d,e,r,col,n=44):
            c((0,s*d,0),(0,s*e,0),r,col,n)
        drum(17.157,18.46,5.897,CHASSIS)
        drum(18.409,18.619,5.718,'steel')
        drum(18.618,18.824,5.38,MARINE)
        drum(18.704,19.145,4.513,CHASSIS)
        drum(19.121,19.218,4.338,'steel')
        drum(19.213,19.279,3.903,RUBBER)
        drum(19.273,19.357,3.748,COBALT)
        drum(19.315,19.621,2.812,'dark')
        drum(19.584,19.692,2.032,BRASS)
        drum(19.664,19.772,1.923,CHASSIS)
        drum(19.714,19.832,1.342,COBALT)
        drum(19.802,19.853,.743,'steel')
        drum(19.838,19.931,.614,RUBBER)
        drum(19.891,19.994,.436,OXIDE,8)
        for i in range(36):
            a=tau*i/36
            c(p(a,4.97,18.743),p(a,4.97,18.976),.231,'black',10)
            c(p(a,4.97,18.942),p(a,4.97,19.026),.149,'steel',6)
            k(p(a-.038,3.282,19.354),p(a+.038,3.282,19.354),.163,FLINT,.857)
            if i%2==0:
                c(p(a,2.383,19.601),p(a,2.383,19.754),.113,'steel',6)
            if i%6==0:
                c(p(a,5.427,18.592),p(a,5.427,18.907),.233,OXIDE,10)
                c(p(a,5.427,18.897),p(a,5.427,19.047),.198,'signal',10)
        for i in range(17):
            a=tau*i/17
            k(p(a,8.836,16.918),p(a+.056,18.736,16.996),.339,'steel',.524)
            k(p(a+.135,20.671,16.963),p(a+.259,20.671,16.963),.414,MARINE,1.756)
            for r in [10.271,14.673,18.055]:
                t=a+(r-7.63)*.006
                c(p(t,r,16.481),p(t,r,17.319),.326,CHASSIS,12)
                c(p(t,r,17.282),p(t,r,17.411),.238,PAINT,6)
            for j in range(4):
                k(p(a+.13,20.103+j*.388,17.261),p(a+.263,20.103+j*.388,17.261),.118,OXIDE,.18)
            k(p(a+.227,24.702,16.536),p(a+.271,25.491,16.536),.587,BRASS,.886)
            k(p(a+.227,24.891,16.84),p(a+.266,25.441,16.84),.216,PAINT,.191)
            if i%4==1:c(p(a+.101,21.813,16.771),p(a+.101,21.813,17.296),.366,RED,8)

def cables(g):
    b=g.box;c=g.cyl;k=g.beam
    for s in S:
        # Slacken the dark drag-chains beneath the power carrier.
        for j in range(3):
            y=s*(10.198+j*.462)
            for x,z,X,Z,h in [(-109,41,-62,38,6),(-62,38,-24,37,5.6),
                              (22,44,52,58,4.2),(52,58,92,78.6,7.1),(92,78.6,121,97,6.8)]:
                cable(g,(x,y,z),(X,y,Z),h+j*.566,.155 if j!=1 else .226,CHASSIS,10)
        for j in range(17):
            x=2+j*6.57;z=39+x*.459
            b((x,8.674*s,z),(.836,.86,9.825),COBALT)
            b((x,9.171*s,z+3.71),(.974,.369,1.132),OXIDE)
            b((x,9.413*s,z+3.74),(.511,.293,.667),RED if j%4==1 else WORK)
        for j in range(3):
            x=106.146+5.918*j
            c((x,11.197*s,95.36),(x,11.197*s,113+.75*j),.223,CHASSIS,8)
            c((x,11.197*s,112+.75*j),(x,11.197*s,113+.75*j),.572,'signal',8)
            for n in [0,1]:
                cable(g,(x,11.197*s,111+.75*j-n),(x+5.918,11.197*s,111.75+.75*j-n),1.821,.085,RUBBER,8)
        for i in range(5):
            x=115.14+i*2.832
            c((x,16.356*s,97.644),(x,16.419*s,102.113),.176,'steel',8)
            c((x,16.437*s,102.2),(x,16.437*s,102.9),.318,RED if i%2==0 else WORK,8)
            b((x,15.294*s,105.94),(2.334,2.767,1.727),COBALT,0,.351)
            for j in range(6):
                b((x+(j-2.5)*.301,15.363*s,106.758),(.166,2.213,.289),FLINT)
        for j in range(4):
            y=s*(9.831+j*.91)
            k((85.,y,84.7),(115.,y,100.79),.265,'steel')
            cable(g,(85.,y,84.7),(115.,y,100.79),4+.74*j,.236,RUBBER,11)



# The same material tag is used by the slope shader for all snow and rock
# of the terraced walls. The road and the ice floor keep separate finishes.
WALL=(.752,.808,.85,.017,.866,0)
LEDGE=(.582,.634,.668,.017,.866,0)
SHALE=(.351,.396,.423,.017,.866,0)
BASALT=(.262,.288,.311,.017,.866,0)
BLUESTONE=(.439,.492,.514,.017,.866,0)
RIME=(.849,.894,.928,.017,.866,0)
ICE=(.675,.798,.858,.017,.866,0)
def _ease(u):
    if u<=0:return 0.
    if u>=1:return 1.
    return u*u*(3-2*u)

def escarpment(x,y):
    # Contour lines are warped at several wavelengths. The broad corries and
    # the fluted ice walls follow the same drainage down to the bench lip.
    u=x-90.
    s=abs(u)
    distance=s-335+46*sin(.008*y+.3)+29*cos(.014*y+.012*x)+21*sin(.031*y-.012*x)
    margin=_ease(distance/583)
    side=max(0,distance)
    q=y+22*sin(.009*y-.023*x)+6*sin(.073*x+.011*y)
    grade=1.-.31*sin(.0075*q+.445)-.17*cos(.025*q+.005*x)
    shoulders=margin*(378+109*sin(.013*x+.003*y)+78*cos(.011*x+.027*y)+66*sin(.023*x-.013*q))
    if side:
        # Erosion grooves converge as the ridge steepens, cutting through
        # distinct benches rather than independent noise at each vertex.
        contour=side+29*sin(.007*q+.002*x)+13*cos(.034*q+.0018*x)
        flute=abs(sin(.033*q+.106*cos(.016*x)+.34*sin(.081*q)))
        edge=_ease(side/74)
        relief=.65*(1.-flute)**2+.26*abs(sin(.078*q-.013*x))+.14*cos(.157*q+.038*x)
        shoulders+=edge*(1.2+min(1,side/335)*26)*(relief-.146)
        shoulders+=edge*(3.2*sin(.101*contour)+1.84*cos(.205*contour)+.75*sin(.47*contour))
        shoulders*=grade
    if y<88:
        return height(y)+shoulders
    # North quarry face. Five exposed strata run underneath irregular caps of
    # compacted ice. The service pads remain level on the terraces.
    rear=_ease((y-89)/38)
    f=_ease((y-126)/372)
    v=x+6.7*sin(y*.031+x*.008)+2.91*cos(y*.077-x*.059)
    Y=y+rear*(7.3*sin(.032*v-.011*y)+2.24*cos(.127*v)+1.03*sin(.29*v-.037*y))
    groove=abs(sin(.084*v-.027*y+.39*sin(.127*v)))
    mask=_ease((Y-102.)/32)*(1-_ease((Y-142.)/22))
    close=mask*(3.457*(.72-groove)+.867*sin(.39*v-.076*y)+.421*cos(.716*v+.086*y))
    stepY=Y+.62*sin(.124*v+.017*Y)+.27*cos(.61*v)
    # Broad reclining apron and steeper quarry cuts with ice ledges
    base=0.
    for a,w,d in [(102,11,2.5),(111,6.2,3.85),(118,9.2,8.79),
                  (127,4.87,6.24),(133.21,10.72,9.18),(145.,7.,5.44)]:
        base+=d*_ease((stepY-a)/w)
    base+=max(0,height(Y)-36.)
    veins=cos(.53*stepY+.099*v)*.448+sin(.923*stepY-.085*v)*.207
    rearwall=f*(81*sin(.013*v+.0061*y)+52*cos(.027*v+.013*y)+27*sin(.058*v-.016*y)
               +9.1*cos(.094*v+.023*y)+5*sin(.125*v-.083*y)+2.2*cos(.16*v+.081*y))
    return max(-.19,base+close+mask*veins+rearwall)+shoulders

def mountain(g):
    rr=random.Random(665084)
    xs=sorted(set(list(range(-1890,-1080,45))+list(range(-1080,1170,9))+list(range(1170,1981,45))))
    fine=sorted(set(xs+list(range(-297,477,3))))
    ys=sorted(set([y for y,_ in BENCH]+[-40.,40.,-1560,-1310]+list(range(-1002,90,9))
                  +[90+1.25*i for i in range(68)]+list(range(176,310,3))+list(range(312,748,9))
                  +list(range(750,1291,27))+[1391,1501,1631,1751]))
    verts=[];fs=[];mats=[];prev=None
    for row,y in enumerate(ys):
        arow=fine if 90<=y<=283 else xs
        wd=1. if arow is fine else 3.
        rowps=[]
        for j,x in enumerate(arow):
            X=x+rr.uniform(-.74,.74)*wd if j and j+1<len(arow) else x
            z=escarpment(X,y)
            if 102<=y<=153:z+=rr.uniform(-.224,.224)
            if -1070<y<-40 or 40<y<88:
                z+=rr.uniform(-.241,.218)
            rowps.append(len(verts))
            verts.append((X,y,z))
        if prev is not None:
            l=r=0
            while l<len(prev)-1 or r<len(rowps)-1:
                a=prev[l];b=rowps[r]
                if r>=len(rowps)-1 or l+1<len(prev) and verts[prev[l+1]][0]<verts[rowps[r+1]][0]:
                    f=(a,prev[l+1],b);l+=1
                else:
                    f=(a,rowps[r+1],b);r+=1
                mid=abs(.5*(verts[a][0]+verts[b][0])-90.)
                if mid>364. or y>96. or -996<y<-196 and (height(y)-height(ys[row-1])<-.32):
                    mat=WALL
                elif y<=40 and ys[row-1]>=-40:mat=ROAD
                else:mat=SNOW
                fs.append(f);mats.append(mat)
        prev=rowps
    start=len(g.faces)
    g.mesh(verts,fs,WALL,True)
    g.mats[start:]=mats

    # Fault blocks, broken shelves and scree fans along the backslope.
    # Long narrow bands are continuous meshes with thin ledges and a top lip.
    for band in range(78):
        x0=rr.uniform(-224,399)
        y0=rr.choice((113.1,118.6,122.4,126.2,132.4,136.7,140.7,148.2))+rr.uniform(-1.9,1.9)
        length=rr.uniform(8,44);n=int(length/1.32)+2
        h=rr.uniform(.347,2.48)
        color=rr.choice((SHALE,LEDGE,BASALT,BLUESTONE,BLUESTONE))
        cap=rr.choice((RIME,ICE,LEDGE))
        strip=[];u=[];m=[]
        for i in range(n):
            w=sin(pi*i/(n-1))
            x=x0+length*i/(n-1)
            y=y0+1.616*sin(x*.135)+.507*sin(x*.36)+rr.uniform(-.266,.266)
            z=escarpment(x,y)+h*w*.58
            ice=h*w*rr.uniform(.65,1.21)
            strip.extend([(x,y-1.174-ice*.77,z-ice*1.816-3.36),
                          (x,y-.317-ice*.82,z-.513*ice),
                          (x-.069,y-.119-ice*.19,z+.061),
                          (x+.106,y+.357,z+.315+ice*.353),
                          (x,y+1.316+ice*.654,z-1.856)])
            if i:
                p=(i-1)*5
                for j in range(4):
                    a=p+j
                    u.extend([(a,a+5,a+6),(a,a+6,a+1)])
                    m.extend([color if j<2 else cap]*2)
        start=len(g.faces)
        g.mesh(strip,u,WALL,True);g.mats[start:]=m
    for fan in range(64):
        x0=rr.uniform(-176,324);y0=rr.uniform(100,123)
        drift=rr.uniform(-.395,.434)
        for j in range(43):
            y=y0+rr.gauss(0,3.248)
            x=x0+drift*(y-y0)+rr.gauss(0,6.341)
            r=.119+rr.random()**1.71*1.746
            z=escarpment(x,y)-.281
            a=rr.random()*tau
            v=[]
            for i in range(4):
                t=a+i*.5*pi+rr.uniform(-.22,.22)
                v.append((x+r*cos(t),y+.781*r*sin(t),z-r*.653))
            for i in range(3):
                t=a+i*tau/3+.288
                v.append((x+r*rr.uniform(.345,.934)*cos(t),y+.526*r*sin(t),z+r*rr.uniform(.411,1.219)))
            g.mesh(v,[(0,1,4),(1,5,4),(1,2,5),(2,3,5),(3,6,5),(3,0,6),(0,4,6)],
                   rr.choice([BLUESTONE,LEDGE,SHALE,BASALT]))
            g.mesh(v[4:],[(0,1,2)],rr.choice([LEDGE,ICE,RIME,BLUESTONE]))




def markings(g):
    # Serial plates, access labels and the driver's external locker.
    b=g.box;c=g.cyl;k=g.beam
    rub=(.083,.098,.117,.22,.528,0)
    worn=(.621,.566,.405,.351,.379,0)
    stencil=(.778,.793,.752,.108,.499,0)
    redlead=(.642,.256,.117,.271,.452,0)
    rail=(.369,.425,.452,.722,.29,0)
    for s in S:
        def box(x,y,z,X,Y,Z,m,d=0):
            b((x,s*y,z),(X,Y,Z),m,0,d)
        def p(x,y,z):return (x,y*s,z)
        def serial(x,y,z,size,ch):
            seg={'2':'abdeg','4':'bcfg','1':'bc','7':'abc'}
            paths={'a':(0,2,1,2),'b':(1,2,1,1),'c':(1,1,1,0),'d':(0,0,1,0),
                   'e':(0,0,0,1),'f':(0,1,0,2),'g':(0,1,1,1)}
            for i in seg[ch]:
                x0,z0,x1,z1=paths[i]
                box(x-s*size*(x0+x1)*.5,y,z+size*(z0+z1)*.5,
                    (abs(x1-x0)+.19)*size,.021,(abs(z1-z0)+.19)*size,stencil)
        box(11.46,4.104,3.401,1.127,.093,.491,rub,.039)
        box(11.46,4.157,3.408,1.014,.048,.413,rail,.027)
        box(11.46,4.185,3.416,.956,.024,.387,FRONT)
        serial(11.46+s*.412,4.214,3.294,.127,'4')
        serial(11.46+s*.204,4.214,3.294,.127,'2')
        for i,w in enumerate([.315,.258,.366]):
            box(11.46-s*.226,4.218,3.498-i*.086,w,.026,.032,stencil)
        for i in range(4):
            k(p(12.725+i*.218,4.204,3.205),p(12.851+i*.218,4.204,3.489),.083,worn,.044)
        for x in [9.507,11.383,13.144]:
            for z in [3.071,3.618]:
                c(p(x+.516,4.017,z),p(x+.516,4.182,z),.032,'steel',6)
        box(9.711,3.683,2.548,1.622,.763,.843,CHASSIS,.088)
        box(9.711,4.039,2.548,1.427,.137,.691,COBALT,.034)
        box(9.711,4.128,2.548,1.202,.091,.556,FRONT,.047)
        for j in range(6):
            box(9.711,4.193,2.341+j*.084,1.142,.074,.041,rail)
        for t in S:
            box(9.711+t*.696,4.139,2.599,.087,.085,.485,'steel')
        for j in range(2):
            box(7.302,4.003,3.852+j*1.254,1.361,.139,.136,CHASSIS,.019)
            box(7.302,4.077,3.852+j*1.254,.759,.026,.074,redlead)
        box(10.642,4.115,4.547,.103,.154,1.432,'dark',.039)
        k(p(10.653,4.154,4.103),p(12.327,4.134,5.471),.102,rail,.073)
        k(p(10.658,4.211,4.139),p(12.311,4.192,5.493),.044,COBALT,.082)
        for j in range(5):
            x=-12.419+j*3.021
            box(x,4.247,6.612,1.213,.054,.072,worn)
            box(x,3.977,4.748,.779,.112,.286,CHASSIS,.024)
            for i in range(2):
                box(x,4.046,4.802-.099*i,.571-.171*i,.026,.038,PAINT)
            for t in S:
                c(p(x+t*.529,3.847,4.389),p(x+t*.529,4.087,4.389),.079,rail,8)
                c(p(x+t*.529,4.023,4.389),p(x+t*.529,4.107,4.389),.042,'steel',6)
            for i in range(4):
                box(x-.473+i*.309,4.129,7.224,.208,.023,.045,stencil if i%3 else redlead)
        # Sole plate and hydraulic pressure cutouts
        for j in range(4):
            x=-4.726+j*.719
            box(x,2.908,1.792,.588,.524,.898,'dark',.044)
            c(p(x,3.148,1.749),p(x,3.223,1.749),.119,BRASS,10)
            c(p(x,3.219,1.749),p(x,3.244,1.749),.094,rub,10)
        for j in range(3):
            c(p(-5.591,3.242,1.462+j*.108),p(-1.459,3.242,1.462+j*.108),.061,rail,8)




