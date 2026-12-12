"""Seven-sector planetary exhaust chamber. The origin is at the mouth.
All the radiance painted here is anchored to solid surfaces. Flames, light
scatter and the steam around the sill are handled by the atmosphere pass.
"""
from geo import *


def build(g):
    rng = random.Random(761)
    U, pick = rng.uniform, rng.choice
    # Graphite, heat-darkened copper, warm ceramics and the hot faces.
    iron = (.185,.115,.105,.62,.36,.04)
    coal = (.087,.052,.059,.45,.55,0)
    brass = (.68,.355,.134,.81,.28,.3)
    bronze = (.49,.21,.113,.67,.37,.38)
    fired = (.92,.28,.07,.58,.38,.89)
    cherry = (.72,.122,.047,.32,.55,.6)
    copper = (.85,.49,.205,.7,.26,.55)
    orange = (1,.38,.057,.27,.38,2.2)
    straw = (1,.64,.245,.25,.32,3.5)
    yellow = (1,.77,.39,.19,.28,6.2)
    white = (1,.91,.65,.1,.27,9.0)
    hot = (1,.84,.56,.1,.22,15)
    shades = [iron,bronze,brass,bronze,cherry,fired,copper]
    burns = [(1,.19+.036*i,.057+.018*i,.31,.42,.62+.152*i) for i in range(15)]
    def p(a,r,z,x=0):
        c,s=cos(a),sin(a)
        return r*c-x*s,r*s+x*c,z
    def box(a,r,x,z,l,w,h,m,b=0):
        g.box(p(a,r,z,x),(l,w,h),m,a,b)
    def cyl(a,r,x,z0,z1,d,m,n=12,d2=None):
        g.cyl(p(a,r,z0,x),p(a,r,z1,x),d,m,n,d2)
    def ring(r,z,w,m,n=168):
        g.torus((0,0,z),r,w,m,n,6)
    def skin(a0,a1,n,profile,m,closed=False):
        # Revolve a cross-section in r,z. A downward edge faces inward.
        vs=[];fs=[];k=len(profile)
        for i in range(n+1):
            a=a0+(a1-a0)*i/n
            for j,(r,z) in enumerate(profile):
                vs.append(p(a,r,z))
                if i<n and (closed or j+1<k):
                    u=i*k+j;v=i*k+(j+1)%k
                    fs.append((u,u+k,v+k,v))
        g.mesh(vs,fs,m)
    def ann(r1,r2,z,h,m,n=168):
        skin(0,tau,n,[(r2,z),(r1,z),(r1,z-h),(r2,z-h)],m,True)
    def arc(a,r,z,w,h,angle,m,n=10):
        skin(a-angle/2,a+angle/2,n,[(r+w/2,z),(r-w/2,z),(r-w/2,z-h),(r+w/2,z-h)],m,True)
    ann(3.3,97,-42,4,iron)
    # Wide dark rim. The steep luminous lining is interrupted by expansion
    # joints, overhanging service bays and a succession of deeper galleries.
    skin(0,tau,196,[(100,-58),(100,-3),(98.8,-.45),(96,-.45),
                     (94,-2.2),(91,-28),(88,-35),(84,-42)],bronze)
    for z,r,w,m in [(-.6,96.1,.37,straw),(-1.2,94.6,.38,copper),(-1,99.1,.47,iron),
                    (-29,90,.7,coal),(-30.2,89.6,.38,orange),(-34,87,.7,brass),
                    (-35.5,86,.32,yellow),(-36,84,.47,straw),(-38.8,83,.83,iron),
                    (-40,80,.47,orange),(-40.3,78,.4,yellow),(-41.3,66,.53,copper),
                    (-41,50,.54,straw),(-41,35,.48,fired)]:
        ring(r,z,w,m)
    offset=radians(68)
    sectors=tau/7
    for i in range(28):
        a=offset+i*tau/28
        lip=U(-.20,.15)
        arc(a,97,lip,5.85,2.05,tau/28-.0025,brass if i%4 else iron,8)
        arc(a,96.4,lip+.15,2.4,.3,tau/28-.006,copper,8)
        arc(a,94.33,lip-.01,.49,.75,tau/28-.007,yellow,8)
        arc(a,99.,lip+.24,.19,.49,tau/28-.018,iron,8)
        box(a,96.8,0,lip+.2,2.1,10,.42,pick([iron,bronze,copper]),.09)
        for x in (-4.3,0,4.3):
            box(a,96.8,x,lip+.44,.32,3.4,.09,straw)
        q=a+pi/28
        g.beam(p(q,94,lip),p(q,88.8,-30),1,iron,.9)
        g.beam(p(q,93.53,lip),p(q,88,-31),.14,orange,.26)
        for j in range(23):
            q=a+(j-11)*tau/(28*23)
            z=U(-33,-27)
            x=U(-.24,.21)
            # Ribbed refractory lining, scored lengthwise with incandescent
            # seams. Light is strongest near the mouth.
            g.beam(p(q,94.09+x,-.26),p(q,89+x,z),.88,pick(burns[:8]),.65)
            g.beam(p(q,93.67+x,-.48),p(q,91.55+x,-12.4),.81,pick(burns[5:]),.44)
            g.beam(p(q,93.34+x,-.44),p(q,93.34+x-U(.42,1.04),-U(2.7,6.4)),
                   .73,pick([straw,copper,yellow,orange]),.3)
            if rng.random()<.78:
                g.beam(p(q,93.1+x,-.6,.29),p(q,87.9+x,z,.29),
                       U(.034,.18),pick([fired,brass,straw,yellow]),.1)
            for n in range(rng.randint(2,9)):
                h=U(2,28)
                box(q,92.95-h*.178,U(-.3,.3),-h,.08,U(.08,.41),
                    U(.07,.48),pick([hot,yellow,orange,straw]))
        for j in range(8):
            q=a+(j-3.5)*tau/224
            box(q,86,0,-34.2,4,2,3.5,iron,.16)
            box(q,85.1,0,-32.44,2.15,1.56,.43,pick([orange,brass,copper]),.08)
            for k in (-.43,.43):
                g.beam(p(q,88.39,-29,k),p(q,85.2,-32.35,k),.24,copper,.23)
    # Seven open sectors around the distribution head. At this scale it is
    # important to read both broad flooded channels and dark machinery.
    for i in range(7):
        a=offset+i*sectors
        b=a+sectors/2
        skin(b-.35,b+.35,15,[(83,-40),(28,-40),(28,-41),(83,-41)],orange,True)
        for r,z,span in [(44,-38,.42),(68,-38,.58),(78,-37,.63)]:
            arc(b,r,z,4,1.4,span,copper)
            arc(b,r,z+.12,1.6,.33,span,yellow)
        # A tapering triangular hot raceway frames each island.
        for sign in (-1,1):
            path=[(35,0),(44,5.3),(52,7.7),(60,12.3),(70,16.2),(74,20),(79,14)]
            for (r,x),(s,y) in zip(path,path[1:]):
                for k,h,w,m in [(0,-36.8,4.4,bronze),(0,-35.9,3.18,yellow),
                                (0,-35.64,1.05,white),(2.05,-36.02,.29,brass)]:
                    g.beam(p(b,r,h,sign*(x+k)),p(b,s,h,sign*(y+k)),w,m,.55)
            for r,x in [(52,11),(64,16),(73,21)]:
                cyl(b,r,x*sign,-40,-34.7,1.7,brass,12,1.34)
                cyl(b,r,x*sign,-34.7,-34.5,1.08,white)
        # Break up the sector with a multi-level island. Two larger volumes
        # bridge the service lines, a stepped crown and a slotted gallery.
        # Different elevations expose different amounts of each radial feed.
        side=1 if i%2 else -1
        height=U(-29.4,-26.8)
        for r,x,l,w,z in [(49,0,11,6,-33.3),(60.4,0,14,12.2,-31.2),
                          (69.6,0,9.4,22.6,-31.9),(72,-side*7.3,7,9.2,-30.4),
                          (77,side*9,5,8,-33.2)]:
            box(b,r,x,z-4,l,w,8,iron,.62)
            box(b,r,x,z-.28,l+.36,w+.2,1.41,pick([brass,bronze,copper]),.27)
            box(b,r,x,z+.48,l-.4,w-.5,.46,pick([cherry,bronze,iron]),.15)
            for k in range(6):
                box(b,r+(k-2.5)*l/7,x,z+.9,.67,w*.85,.66,pick(shades),.09)
            for s in (-1,1):
                box(b,r,x+s*w*.43,z+1.24,l-.54,.43,.39,pick([orange,straw,brass]))
        for r,x,R in [(68,side*5.5,3.7),(73.8,-side*13.3,2.11)]:
            x0=p(b,r,0,x)
            z=U(-30.4,-28.1) if R>3 else -32.85
            cyl(b,r,x,-41,z-1.16,R*1.2,pick([iron,bronze,brass]),20,R)
            cyl(b,r,x,z-1.2,z-.25,R*1.09,copper,20)
            cyl(b,r,x,z-.25,z,R,iron,20)
            g.torus((x0[0],x0[1],z),R*.84,R*.085,copper,20,6)
            cyl(b,r,x,z,z+.33,R*.66,pick([cherry,orange,bronze]),16,R*.51)
            cyl(b,r,x,z+.33,z+.65,R*.44,pick([yellow,iron,orange]),16)
            for j in range(8):
                c=b+j*tau/8
                g.box(add(x0,p(c,R*.99,z-.03)),(.38,.52,.55),iron,c)
        # A high wedge with its own transverse pipe galleries. Two large
        # bent pipes enter from the far wall and then branch toward the core.
        box(b,61,-side*1.44,height-2.92,12.65,6.01,5.82,bronze,.55)
        box(b,61,-side*1.44,height-.14,12.93,6.55,1.35,brass,.22)
        box(b,61,-side*1.44,height+.63,9.88,4.61,.29,iron)
        for j in range(9):
            box(b,57+j,-side*1.44,height+.91,.53,U(2.71,4.28),U(.57,1.21),
                pick([copper,brass,bronze,straw]),.13)
        for s in (-1,1):
            for k in range(3):
                x=(k-1)*1.32
                shape=[(84,12.5*s+x,-35),(79,12.5*s+x,-32),
                       (74,9*s+x,-27.6),(67,9*s+x,-27.6),
                       (61,6*s+x,-28.5),(54,6*s+x,-29.7),
                       (48,2.6*s+x,-30.6),(41,2.6*s+x,-34.31)]
                mat=pick([orange,straw,copper]) if k!=1 else pick([iron,brass])
                for j,((r,x,z),(r2,x2,z2)) in enumerate(zip(shape,shape[1:])):
                    u,v=p(b,r,z,x),p(b,r2,z2,x2)
                    g.cyl(u,v,.61,mat,8)
                    # A short sleeve covers each joint.
                    g.cyl(add(u,mul(sub(u,v),.046)),add(u,mul(sub(v,u),.13)),
                          .79,pick([brass,iron,bronze]),8)
                for j in range(3):
                    box(b,67.6+j*2.16,9*s+x,-27.32,.34,1.28,1.26,pick(shades))
            for r,x,z in [(49,4.66,-31.6),(60,7.16,-29.9),(71,9.1,-29)]:
                box(b,r,x*s,z-2.59,2.19,5.24,5.22,iron,.22)
                box(b,r,x*s,z-.11,2.42,5.66,.85,copper,.14)
            for j in range(7):
                r=56+j*3.1
                x=(8.6+j*1.38)*s
                z=U(-34.6,-31.4)
                box(b,r,x,z-1.82,2.3,3.18,3.64,pick(shades),.21)
                box(b,r,x,z+.16,1.66,2.31,.48,pick([iron,orange,yellow,copper]))
        # Three pipes rise out of ports in the forward end of the island.
        for j in (-1,0,1):
            x=.93*j
            path=[(39,x,-35),(46,x,-32),(51,x,-30),(54,x,height-2.55)]
            mat=pick([bronze,brass,orange])
            for (r,x,z),(r2,x2,z2) in zip(path,path[1:]):
                g.cyl(p(b,r,z,x),p(b,r2,z2,x2),.43,mat,8)
            cyl(b,54,x,height-2.55,height-.32,.43,mat,8)
            cyl(b,54,x,height-.32,height,.51,straw,8)
        for j in range(17):
            q=b+U(-.227,.227)
            z=U(-33.8,-30.5)
            box(q,79,0,z-1.55,U(1.1,3.14),U(.91,2.25),3.06,pick(shades),.18)
            box(q,79,0,z+.17,1.07,.75,.35,pick([orange,brass,straw,iron]))
        # Lower labyrinth, small service blocks, capillaries and bolts.
        for j in range(70):
            r=U(37,81);x=U(-1,1)*(r*.42-9.7);h=U(.7,3.4)
            box(b,r,x,-38+h*.5,U(1,4.5),U(.32,2),h,pick(shades))
            if j%3==0:
                box(b,r,x,-37.87+h,.23,1.15,.22,straw)
        for sign in (-1,1):
            for shift in range(5):
                q=(9+shift*.68)*sign
                g.cyl(p(a,30,-34.4,q),p(a,85,-34.4,q),.22,pick(shades),7)
        # Crown of the bright feeder runs. Broad beams continue down into
        # the lining so no spokes end in empty space.
        box(a,54,0,-34.85,73,14.5,12.35,iron,1.35)
        box(a,52.7,0,-29,69.8,12.2,4.05,bronze,.91)
        box(a,52.6,0,-26.99,65.3,9.1,1.27,orange,.58)
        box(a,52.4,0,-26.31,64.6,6.62,.51,yellow)
        box(a,52.3,0,-26.01,63.8,4.25,.31,white)
        box(a,52,0,-25.81,63.4,.58,.14,hot)
        for s in (-1,1):
            for x,w,z,mat in [(3.91,.38,-26.12,white),(4.64,.28,-26.32,copper),
                              (5.52,.98,-26.29,iron),(6.48,.38,-27.58,fired)]:
                box(a,53,s*x,z,67,w,.9,mat)
            g.cyl(p(a,18,-27.92,s*6.22),p(a,88,-27.92,s*6.22),.57,brass,10)
            for j in range(21):
                q=22.5+j*3
                box(a,q,s*6.19,-27.9,2.63,1.29,2.5,pick([bronze,iron,brass]),.19)
                box(a,q,s*5.4,-25.79,1.2,.59,.29,pick([fired,straw,bronze]))
                if j%3==0:
                    box(a,q,s*5.6,-25.82,.45,2,.48,copper)
                    box(a,q,s*7.3,-30.77,1.77,1.42,5.3,bronze)
            for x in (4.75,6.55):
                box(a,85.6,s*x,-26.84,7.26,1.57,4.31,brass,.2)
                box(a,85.6,s*x,-24.67,6.44,.5,.25,straw)
        box(a,86.4,0,-26.3,4,9,1,iron,.38)
        box(a,86.4,0,-25.7,3,7,.49,copper)
    # The throat is a deep bowl. Two staggered sets of petal-shaped
    # refractory cassettes meet a hollow sleeve well below its crown.
    graphite=(.095,.076,.073,.49,.62,0)
    scorched=(.36,.155,.086,.53,.49,.03)
    umber=(.267,.161,.114,.64,.44,.08)
    hematite=(.126,.136,.147,.77,.29,.008)
    rust=(.575,.276,.12,.47,.44,.34)
    foil=(.765,.654,.476,.86,.22,.19)
    rail=(.637,.471,.298,.78,.32,.09)
    clamp=(.337,.316,.298,.83,.28,.012)
    ceramic=(.805,.736,.65,.25,.37,.04)
    gold=(.897,.57,.267,.83,.24,.43)
    ochre=(.875,.418,.036,.14,.54,.16)
    ember=(.957,.114,.018,.25,.33,1.68)
    lava=(1,.224,.049,.09,.35,3.38)
    pale=(1,.714,.423,.22,.26,1.29)
    lamp=(.98,.94,.825,.1,.22,8.65)
    silver=(.623,.64,.607,.86,.19,.035)
    reds=[(.65+.025*j,.134+.027*j,.038+.006*j,.42,.36,.21+.13*j) for j in range(13)]
    steels=[graphite,rail,rust,bronze,clamp,iron,scorched,umber,brass,hematite]
    def swept(a,knots,radius,material,n=9,steps=4):
        # A continuous tube around a spline bend, with a transported
        # cross-section. No cut corners between successive cylinders.
        path=[p(a,r,z,x) for r,x,z in knots];vs=[];fs=[]
        path=[path[0]]+path+[path[-1]]
        axis=None
        for k in range(len(path)-3):
            A,B,C,D=path[k:k+4]
            for j in range(steps+int(k==len(path)-4)):
                t=j/steps
                pt=tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+
                          (-a+3*b-3*c+d)*t*t*t) for a,b,c,d in zip(A,B,C,D))
                tangent=normalize(tuple((c-a)+(2*a-5*b+4*c-d)*2*t+
                          (-a+3*b-3*c+d)*3*t*t for a,b,c,d in zip(A,B,C,D)))
                if axis is None:axis=p(a,0,0,1)
                ortho=normalize(cross(tangent,axis))
                axis=normalize(cross(ortho,tangent))
                base=len(vs)
                for l in range(n):
                    cs,sn=cos(tau*l/n)*radius,sin(tau*l/n)*radius
                    vs.append(add(pt,add(mul(axis,cs),mul(ortho,sn))))
                    if base:
                        q=base+l;s=base+(l+1)%n
                        fs.append((q-n,s-n,s,q))
        g.mesh(vs,fs,material,True)
    def divider(a,shape,halfangle,m):
        # Sloped wedge with planar caps along each radial seam.
        left=[p(a-halfangle,r,z) for r,z in shape]
        right=[p(a+halfangle,r,z) for r,z in shape]
        n=len(shape)
        fs=[(j,j+n,(j+1)%n+n,(j+1)%n) for j in range(n)]
        fs.extend([tuple(range(n)),tuple(reversed(range(n,2*n)))])
        g.mesh(left+right,fs,m)
    def bridge(a,ri,ro,x,z,w,m):
        # An open frame supporting closely spaced cross-ties. Two safety
        # rails and low work lights reveal the scale in a very close pass.
        l=ro-ri
        box(a,(ri+ro)*.5,x,z-.18,l,w,.26,iron,.055)
        for s in (-1,1):
            X=x+w*.48*s
            for h,c,d in [(-.23,clamp,.129),(-.97,iron,.154),(.3,m,.059),(.69,m,.061)]:
                box(a,(ro+ri)*.5,X,z+h,l,d,d,c)
            count=max(4,round(l/1.35))
            for j in range(count):
                r=ri+l*j/count
                g.beam(p(a,r,z-.97,X),p(a,r+l/count,z-.23,X),.067,rail)
                box(a,r,X,z+.14,.076,.076,1.13,m)
                if j%4==0:
                    box(a,r,X,z+.735,.148,.148,.16,lamp)
            box(a,ro,X,z+.14,.076,.076,1.13,m)
        for j in range(round(l/.31)):
            box(a,ri+.19+j*.31,x,z,.169,w*.85,.097,pick([clamp,rail,umber]))
    ann(5.4,21,-33,10,iron)
    skin(0,tau,168,[(21.75,-39),(22.42,-23),(21,-18.65),(18.9,-18),
                    (16.6,-20.2),(13.26,-26.2),(9.65,-29.6),(6.7,-31),
                    (5.29,-36.61),(5.29,-41)],graphite)
    g.cyl((0,0,-43),(0,0,-40.92),5.5,coal,84)
    for r,z,w,m in [(22.13,-25,.65,iron),(22,-23,.54,clamp),(21.4,-21,.53,rust),
                    (21.12,-18,.66,iron),(20.53,-16.4,.37,gold),(19.81,-15.65,.23,rail),
                    (18.55,-16.3,.43,iron),(16.97,-18.57,.36,fired),(9.77,-27.4,.58,clamp),
                    (8.65,-27.51,.51,brass),(7.92,-27.77,.18,orange),
                    (7.58,-28.2,.39,iron),(6.97,-28.75,.18,copper),
                    (6.42,-29.23,.23,brass),(6.01,-30.83,.11,ember),
                    (5.36,-34,.23,iron),(5.13,-36.43,.16,lava),(4.91,-38,.24,iron)]:
        ring(r,z,w,m,112)
    ann(6.07,9.68,-28.8,2.53,iron,112)
    ann(5.48,7.61,-30.7,3.29,scorched,112)
    ann(4.79,5.69,-34.6,6.55,graphite,112)
    # Vanes wind clockwise inside the recessed plenum. The deepest third
    # remains nearly black. Alternating surfaces break the radial symmetry.
    for j in range(84):
        q=offset+tau*j/84
        g.beam(p(q,7.75,-27.67),p(q+.097,6.14,-29.64),.27,pick(steels),.32)
        g.beam(p(q+.097,6.14,-29.64),p(q+.135,5.43,-33.89),
               .18,pick([iron,bronze,iron,clamp]),.18)
        if j%3==0:
            g.beam(p(q+.08,5.88,-30.3),p(q+.12,5.19,-33.8),.048,orange,.14)
        if j%2:
            box(q,8.76,0,-27.05,.87,.45,.55,iron,.08)
            cyl(q,8.76,0,-26.81,-26.66,.153,foil,6)
        g.beam(p(q,4.69,-35.2),p(q+.2,4.3,-40.9),.14,pick([ember,graphite,umber]),.15)
    for i in range(14):
        a=offset+sectors*i/2
        raised=i%2==1
        h=1.04 if raised else 0.
        arc(a,20.1,-16.23+h,3.73,7.44,.422,iron,11)
        arc(a,20.1,-15.88+h,3.04,.77,.389,pick([brass,bronze,scorched]),9)
        arc(a,21.44,-15.46+h,.38,.72,.364,foil,9)
        arc(a,18.76,-15.73+h,.26,.72,.377,copper,9)
        arc(a,20.1,-15.63+h,.96,.44,.345,graphite,9)
        for j in range(8):
            q=a+(j-3.5)*.04
            box(q,20.15,0,-15.56+h,.67,.57,.19,pick([bronze,rail,gold,iron]))
            for r in (19.25,21.01):
                cyl(q,r,0,-16+h,-15.69+h,.103,pick([rail,iron,copper]),6)
        # Recessed light wells in each sloping petal, with a step at its
        # narrow end and a heavy transverse retaining band at the lip.
        profile=[(19.93,-17+h),(17.5,-16+h),(15.9,-17.27+h),
                 (13.32,-23.48+h),(9.6,-26.14),(9.48,-30.5),(16,-27),(20,-23)]
        skin(a-.176,a+.176,9,profile,scorched,True)
        for s in (-1,1):
            q=a+s*.188
            divider(q,[(20.88,-17+h),(17.91,-14.93+h),(16.07,-15.46+h),
                       (12.65,-22.58),(9.2,-25.21),(9.06,-29.53),
                       (16.51,-24.74),(20.88,-22.02)],.0228,iron)
            for k in (0,1):
                c=q+(.013 if k else -.013)
                pts=[p(c,r,z) for r,z in [(20.7,-16.74+h),(17.8,-14.69+h),
                     (16,-15.29+h),(12.57,-22.49),(9.16,-25.18)]]
                for u,v in zip(pts,pts[1:]):
                    g.beam(u,v,.145,rail if k else gold,.167)
            # Return headers descend deep into the gaps between tiles.
            swept(q,[(20.83,0,-20),(20.54,0,-17.13+h),(18.27,0,-14.68+h),
                     (16.44,0,-14.91+h),(15.19,0,-16.81+h),
                     (12.64,0,-21.88),(10.76,0,-23.45),(8.78,0,-26.48)],
                  .232 if s>0 else .158,pick([rail,clamp,copper]),8)
        for j in range(11):
            q=a+(j-5)*.0292
            k=j in (0,1,5,9,10)
            mat=pick([iron,clamp,graphite]) if k else pick([pale,orange,straw,yellow])
            pts=[p(q,r,z) for r,z in [(18.03,-15.84+h),(16.24,-16.4+h),
                 (14.99,-18.12+h),(13.03,-22.81+h),(11.1,-24.46),(9.12,-25.96)]]
            for t,(u,v) in enumerate(zip(pts,pts[1:])):
                g.beam(u,v,.44-.037*t,mat if t<4 else pick([iron,brass,orange,ember]),.42)
            if not k:
                g.beam(pts[2],pts[3],.154,white if raised else yellow,.492)
        for j in range(10):
            t=j/9
            r=15.57-t*2.56;z=-16.82+h-5.53*t
            for s in (-1,1):
                q=a+s*.148
                box(q,r,0,z,.67,.79,.28,pick([bronze,iron,rust]),.043)
                box(q,r-.19,0,z+.18,.16,.31,.09,pick([rail,gold,orange]))
        for r,z in [(17.82,-15.6+h),(15.68,-16.58+h),(12.49,-22.97+h),(10.46,-24.42)]:
            arc(a,r,z,.29,.42,.34,brass,7)
            arc(a,r-.1,z+.09,.09,.11,.29,foil,7)
        for j in range(4):
            r=9.75+j*.48;z=-25.29+j*.34
            for s in (-1,1):
                box(a,r,s*1.21,z,.38,.72,.64,pick(steels),.06)
        # Dark radial gaps between the fluted sections are deep enough to
        # occlude the inner spill. Silver latches pick up the grazed light.
        q=a+sectors/4
        box(q,20.12,0,-18.93,4.33,1.05,7.72,graphite,.19)
        box(q,20.07,0,-15,3.32,.82,.87,clamp,.11)
        for k in range(6):
            box(q,18.84+.48*k,0,-14.49,.15,.64,.18,pick([brass,foil,rail]))
        for r,z in [(15.69,-15.82),(14.55,-18.02),(12.81,-21.71),(10.23,-24.83)]:
            box(q,r,0,z,1.38,1.15,1.61,iron,.14)
            box(q,r-.5,0,z+.83,.56,.71,.12,brass)
    # Overhead feed bundles split around each incandescent spoke. Their
    # saddles are at different levels to expose the dark negative space.
    for i in range(7):
        a=offset+i*sectors
        b=a+sectors/2
        for s in (-1,1):
            box(a,23.28,s*4.98,-22.57,5.84,3.21,8,iron,.48)
            box(a,23.49,s*5.07,-18.51,5.06,2.91,.93,clamp,.19)
            for j in range(7):
                box(a,21.63+j*.64,s*5.07,-17.96,.35,2.72,.31,brass)
            for k in range(4):
                X=s*(3.43+k*1.01)
                height=-12.34-.41*k
                swept(a,[(32.56+k*1.92,X+s*2.34,-27.1),
                         (31.86+k*1.3,X+s*2.21,-23.4),(29+k*.87,X+s*1.74,-21.87),
                         (26.21+k*.74,X+s*.46,-17.71),(24.81+k*.43,X,-14.52),
                         (22.05+k*.31,X*.82,height),(19.91,X*.72,height+.12),
                         (18.27,X*.61,-13.45-.33*k),(17.5,X*.58,-16.37)],
                       [.53,.358,.446,.305][k],[copper,iron,rail,brass][k],10)
                cyl(a,17.5,X*.58,-16.06,-14.93,.58,iron,12)
                cyl(a,17.5,X*.58,-15.05,-14.85,.599,foil,12)
            for r,x,z,w in [(30.65,7.25,-22.11,5.03),(26.76,5.53,-17.81,4.9),
                            (23.05,4.43,-13.04,4.24)]:
                for d in (-1,1):
                    box(a,r,x*s,z+d*1.4,.77,w,.36,clamp,.11)
                for d in (-1,1):
                    box(a,r,x*s+d*w*.48,z,.71,.24,3.01,iron)
                    cyl(a,r,x*s+d*w*.48,z+1.52,z+1.76,.13,foil,6)
            # Cantilevered maintenance deck alongside the spoke shield.
            X=7.76*s
            bridge(a,28.1,52.2,X,-23.6,1.34,ochre)
            for j in range(7):
                q=29.4+j*3.6
                g.beam(p(a,q,-27,X-.93*s),p(a,q,-24.56,X+.36*s),.36,clamp)
                box(a,q,X,-24.86,.64,1.86,.42,bronze)
            for k in range(3):
                X=s*(6.78+k*.43)
                swept(a,[(48.8,X,-29.86),(49,X,-26.46),(53.21,X,-25.59),
                         (74.9,X,-25.59),(78.12,X,-26.31),(78.61,X,-29.86)],
                         .174,[copper,clamp,rail][k],7)
                for j in range(7):
                    box(a,53.1+j*3.47,X,-25.59,.32,.47,.53,iron)
        # Narrow, bridge-like manifold over the base of each arm.
        for r,z in [(23.17,-18.87),(25.11,-20.19)]:
            for s in (-1,1):
                g.beam(p(a,r,z,s*5.71),p(a,r,z+1.21,s*3.48),.74,iron,.87)
            box(a,r,0,z+1.21,.72,7.24,.88,brass,.14)
            for j in range(11):
                box(a,r,(j-5)*.58,z+1.68,.61,.43,.12,pick(steels))
        # Vertical valve gallery between a pair of arm roots.
        for j in (-1,1):
            X=j*2.77
            cyl(b,23.45,X,-32.81,-19,1.68,iron,16)
            cyl(b,23.45,X,-19,-17.31,1.68,brass,16,1.05)
            cyl(b,23.45,X,-17.31,-16.38,1.07,clamp,16)
            for z in (-16.74,-19.3,-21.7,-25.2):
                g.torus(p(b,23.45,z,X),1.15 if z>-19 else 1.73,.128,foil,24,6)
            for k in range(7):
                x=j*(1.23+.46*k)
                swept(b,[(22.63,x,-17.2),(23.79,x,-15.79),(25.71,x,-16.78),
                          (26.48,x,-19.66),(26.52,x,-24.26),(29.6,x,-29.94),
                          (35,x,-34),(46,x,-35.28)],.181,
                          pick([rail,bronze,copper,clamp,brass]),7,3)
        bridge(b,21.61,47.71,0,-20.99,1.97,rail)
        for r in (24.7,32.1,41.6,46.66):
            for s in (-1,1):
                g.beam(p(b,r,-22,s*.89),p(b,r+1.89,-36,s*2.3),.47,iron)
                g.beam(p(b,r,-22,s*.89),p(b,r-1.89,-36,s*2.3),.42,clamp)
            box(b,r,0,-22.21,1.43,2.73,.52,brass)
    # Segmented liner. Low sills are safe to skim at low altitude.
    # A second row of slots alternates with dark outer plenum arches.
    burnished=(.87,.615,.354,.68,.28,.56)
    for i in range(28):
        a=offset+i*tau/28
        q=a+pi/28
        box(q,96.67,0,-.8,5.16,1.19,2.43,clamp,.17)
        box(q,96.67,0,.52,4.26,.96,.28,rail,.071)
        for j in range(6):
            box(q,95.01+j*.67,0,.69,.27,.88,.116,iron)
        for j in (-1,1):
            arc(a+j*.076,96.37,.42,2.21,.61,.045,scorched,5)
            for k in range(7):
                c=a+j*(.059+k*.00564)
                box(c,96.44,0,.51,1.93,.28,.26,pick([clamp,rail,bronze]))
                box(c,96.26,0,.67,.71,.119,.074,pick([straw,iron,ochre]))
            for r in (95.13,98.46):
                box(a,r,j*5.29,.49,.44,.76,.46,iron,.08)
                cyl(a,r,j*5.29,.69,.88,.153,foil,6)
        for r in (97.97,98.48,99.24):
            z=U(.19,.39)
            arc(a,r,z,.28,.39,.209,clamp,9)
            arc(a,r-.03,z+.06,.14,.16,.198,pick([rust,burnished,rail]),9)
            for j in range(-2,3):
                box(a+j*.044,r,0,z+.13,.47,.31,.264,iron)
        for j in range(11):
            c=a+(j-5)*.01849
            h=U(14,25)
            # Shielded cooling strips, with a slot and a diagonal brace.
            P=lambda z,x=0,off=0:p(c,92.77-z*.175+off,-z,x)
            g.beam(P(.92),P(h),.52,pick([iron,bronze,scorched]),.48)
            g.beam(P(1.36,0,-.31),P(h-.83,0,-.31),.21,graphite,.15)
            g.beam(P(1.17,.361,-.15),P(h+3,.361,-.15),.11,pick([yellow,orange,straw]),.16)
            if j%3==0:
                g.beam(P(4.21,-.2,-.24),P(h-1,-.2,-.24),.126,brass,.14)
            for k in range(6):
                z=1.28+k*(h-1.25)/6
                v=P(z,0,-.32)
                g.box(v,(.26,.7,.27),pick([foil,brass,clamp]),c)
                g.box(P(z,0,-.51),(.16,.184,.14),pick([yellow,white,iron]),c)
        # Heavy, almost black expansion joint and supporting frames.
        for s in (-1,1):
            x=s*.69
            g.beam(p(q,92.12,-1,x),p(q,87.63,-29,x),.38,iron,.61)
            g.cyl(p(q,91.66,-1.42,x),p(q,87.15,-28.94,x),.134,brass,8)
            g.cyl(p(q,91.51,-3,x+.22*s),p(q,87.14,-28.62,x+.22*s),.089,straw,7)
        for j in range(11):
            z=2+j*2.43
            r=92-z*.16
            box(q,r,0,-z,.73,2.49,.32,clamp,.05)
            g.beam(p(q,r,-z,.62),p(q,r-.36,-z-2.43,-.62),.24,bronze)
            if j%3==1:
                box(q,r-.46,0,-z,.31,.84,.67,graphite,.071)
                box(q,r-.66,0,-z,.12,.69,.33,orange)
        for j in (-1,0,1):
            c=q+j*.031
            cyl(c,86.95,0,-33.3,-27.87,.94,scorched,10)
            cyl(c,86.95,0,-28.24,-27.52,1.06,clamp,10,.91)
            cyl(c,86.95,0,-27.51,-27.31,.75,straw,10)
            cyl(c,86.95,0,-27.3,-27.24,.59,iron,10)
    # Layered bridgework above the root of each feed, broken up by
    # access hatches, inspection lights and sheathed cable trays.
    for i in range(7):
        a=offset+i*sectors
        for s in (-1,1):
            for j in range(15):
                r=30.91+j*3.52
                box(a,r,s*5.22,-25.47,3.28,.94,.57,pick([rail,scorched,bronze]),.118)
                box(a,r,s*5.22,-25.14,2.63,.58,.14,pick([iron,umber,brass]))
                for k in range(5):
                    box(a,r+(k-2)*.49,s*5.22,-25.02,.28,.45,.13,pick([rail,rust,iron]))
                for k in (-1,1):
                    box(a,r+k*1.49,s*5.22,-25.11,.14,.71,.25,foil)
                if j%4==0:
                    cyl(a,r,s*6.59,-27.39,-24.91,.55,clamp,8)
                    cyl(a,r,s*6.59,-24.91,-24.7,.34,lamp,8)
            for k in (0,1):
                X=s*(2.01+1.12*k)
                box(a,55,X,-25.78,57,.117,.13,straw if k else pale)
                for j in range(18):
                    box(a,29+j*3.06,X,-25.68,1.93,.07,.09,pick([hot,yellow,orange]))
        for j in range(20):
            q=a+(j+.5)*sectors/20
            r=U(18.8,21.2)
            box(q,r,0,-15.74,.54,.297,1.79,pick([rail,copper,iron]))
            box(q,r,0,-14.79,.23,.15,.12,pick([orange,brass,lamp]))
