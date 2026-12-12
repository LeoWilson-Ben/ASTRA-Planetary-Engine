in vec3 point,localNormal,col,metal,raw;
uniform mat4 sunM;
uniform float extent;
uniform sampler2DShadow shadowTex;
out vec4 O;
uniform sampler2D hull;
uniform mat3 model;
// Three orthogonal projections in object space keep seams attached to rotating decks.
vec4 sheetData(vec3 pos,vec3 N){
 vec3 w=pow(abs(transpose(model)*N),vec3(7.));w/=max(.001,dot(w,vec3(1.)));
 vec3 t=pos/20.48;
 vec4 yz=texture(hull,t.zy+vec2(.38,.71));
 vec4 zx=texture(hull,t.zx+vec2(.52,.016));
 vec4 xy=texture(hull,t.xy);
 return yz*w.x+zx*w.y+xy*w.z;
}
// Derivative map for pressure plates and fasteners, attenuated at distance.
vec3 emboss(vec3 P,vec3 N,float height){
 vec3 dx=dFdx(P),dy=dFdy(P);
 vec3 a=cross(dy,N),b=cross(N,dx);
 float D=dot(dx,a);
 vec3 grad=(a*dFdx(height)+b*dFdy(height))*sign(D)/max(.000001,abs(D));
 return normalize(N-grad/(1.+1.65*length(grad)));
}
float specD(vec3 N,vec3 H,vec3 Tn,vec3 B,float roughness,float metalness){
 float alpha=max(.035,roughness*roughness);
 float s=mix(1.,1.78,metalness);
 float tx=alpha*s,ty=alpha/s;
 float value=sq(dot(H,Tn)/tx)+sq(dot(H,B)/ty)+sq(max(.0001,dot(N,H)));
 return 1./(PI*tx*ty*sq(value)+.0000001);
}
float softStrip(float a,float width,float rough){
 float s=width+rough*rough*.455;
 return exp(-sq(a/s))*width/s;
}
// Broad reflection from the limb, plus light reflected by adjacent bays.
vec3 metalField(vec3 R,vec3 P,float rough){
 vec3 d=normalize(vec3(-.71,-.28,-.648));
 float edge=dot(d,R);
 float y=dot(normalize(vec3(.539,.323,-.778)),R);
 float ra=length(P.xy);
 vec3 env=vec3(.002,.004,.009);
 env+=vec3(.021,.082,.147)*smoothstep(.44,.79,edge);
 env+=vec3(1.08,2.28,2.56)*softStrip(edge-.728,.024,rough)*(.21+.79*smoothstep(-.92,.03,R.y));
 env+=vec3(.164,.276,.331)*softStrip(y-.104,.063,rough)*smoothstep(-.23,.91,R.y);
 vec2 n=normalize(P.xy+vec2(.001));
 float r=dot(R.xy,n);
 float h=R.z;
 float azi=atan(R.y,R.x);
 float slot=pow(sat(.5+.5*cos(12.*azi+.012*P.z)),6.);
 float rail=softStrip(r+.612,.036,rough)*(.26+.74*slot);
 float bay=softStrip(h+.337,.041,rough)*(.067+.93*slot);
 env+=vec3(2.12,2.98,3.22)*rail*(.41+.59*smoothstep(-.45,.4,R.y));
 env+=vec3(1.46,1.01,.539)*bay*smoothstep(25.,87.,ra);
 env+=vec3(.07,.152,.183)*softStrip(r+.72,.164,rough)*(.4+.58*slot);
 float specwidth=mix(.148,.058,smoothstep(8.,77.,ra));
 float profile=dot(R,normalize(vec3(.596,-.799,.14)));
 float strip=softStrip(profile-.182,specwidth,rough);
 float sail=softStrip(dot(R,normalize(vec3(.78,.53,-.308)))-.176,.048,rough);
 float edgeTint=softStrip(h-.343,.061,rough);
 float forward=softStrip(edge+.652,.046,rough);
 float transmission=pow(sat(.44+.56*R.z),2.);
 env+=vec3(1.731,2.57,2.69)*strip*(.06+1.16*sat(R.x-.114*r))*smoothstep(-.123,.45,R.y);
 env+=vec3(1.28,1.91,1.83)*sail*(.21+.84*smoothstep(-.491,.422,h))*sat(.14+.91*R.x);
 env+=vec3(.29,.93,1.38)*edgeTint*sat(.63-R.x)*(.64+.36*slot);
 env+=vec3(1.249,1.84,1.81)*forward*transmission;
 // Light strips from the long spine cross the forward port at grazing incidence.
 env+=vec3(1.61,2.46,2.52)*softStrip(h+.183,.018,rough)*smoothstep(.22,.76,cos(4.*azi));
 float slotSweep=.41+.59*pow(sat(.5+.5*cos(7.*azi+.018*P.z)),2.);
 env*=.34+.42*slotSweep;
 // Reflected navigation lights create sharp broken lines on rolled rims.
 float ringStrip=softStrip(dot(R,normalize(vec3(-.298,.905,.303)))-.536,.008,rough*.59);
 float pin=softStrip(dot(R,normalize(vec3(.742,.092,-.665)))+.318,.014,rough*.71);
 float cut=softStrip(R.z-.782,.012,rough*.61);
 float glint=ringStrip*sat(.45-.961*R.x)+.76*pin*sat(.843*R.z+.22)+.316*cut;
 float facet=.043+1.6*pow(sat(cos(10.*azi+P.z*.022)),4.);
 env+=vec3(3.46,5.66,6.03)*glint*facet;
 return env;
}
float shadow(vec3 p,float n){
 vec3 st=(sunM*vec4(p,1.)).xyz*.5+.5;
 float edge=2.*max(abs(st.x-.5),abs(st.y-.5));
 if(edge>1.)return .87;
 vec2 size=1./vec2(textureSize(shadowTex,0));
 float bias=(.14+1.16*sqrt(max(0.,1.-n*n)))*size.x*extent/(2.*max(600.,extent));
 float a=0.;
 for(int i=0;i<6;i++){
 float h=float(i)*2.39996;
 a+=texture(shadowTex,vec3(st.xy+size*vec2(cos(h),sin(h))*1.77*sqrt((float(i)+.3)/6.),st.z-bias));}
 return mix(a/6.,.87,smoothstep(.91,1.,edge));
}
float pow5(float x){return x*x*x*x*x;}
void main(){
 vec3 V=normalize(cam-point);vec3 N=normalize(localNormal);if(dot(V,N)<0.)N=-N;
 vec3 base=pow(max(vec3(.001),col),vec3(2.2));
 float m=metal.x,r=metal.y,e=metal.z;
 vec4 g=noise3(raw*.0721);vec4 grit=noise3(raw*.4);
 float f=.81+.29*g.r+.128*(grit.z-.5);
 r=clamp(r+.139*(g.z-.5)+.083*(grit.w-.5),.1,.99);
 base*=f;
 if(scene==0&&metal.x>.26&&e<.01){
   float grime=noise3(raw*vec3(.182,.223,.041)).b;
   float pit=noise3(raw*1.917).a;
   float scratch=smoothstep(.77,.85,pit*.61+grime*.48);
   base=base*(.57+.68*grime+.14*pit)+scratch*vec3(.065,.061,.054);
   r+=.11*scratch;
 }
 bool land=scene==0;
 bool rockface=land && abs(m-.017)<.0001;
 bool snow=land && abs(m-.01)<.0001 && metal.y>.87;
 if(rockface){
   vec3 uv=point*vec3(.00195,.0023,.0054);
   vec4 n=noise3(uv),d=noise3(uv*6.92+.14*n.g),v=noise3(uv*37.34+.081*d.g);
   float ridge=.38*n.z+.53*d.z+.29*v.r+.12*n.x;
   float snowCap=smoothstep(.41,.82,N.z*.65+.67*ridge-.21);
   float slant=point.z+2.4*sin(point.x*.044)+1.9*cos(point.y*.095)+1.32*n.g+.21*d.z+.127*v.z;
   float grain=abs(cos(slant*1.47));
   vec3 cliff=mix(vec3(.028,.055,.074),vec3(.25,.31,.33),sat(.65*grain+ridge*.69-.26));
   base=mix(cliff,base*1.11,snowCap)*(.44+.67*d.z+.27*v.x);
   N=normalize(N+(.45*(d.rbg-.42)+.42*(v.grb-.38))*(1.-.6*snowCap));r=.88;
 }else if(snow){
   vec2 v=point.xy;
   vec4 a=noise3(vec3(v*vec2(.0013,.0045),.22));
   vec4 b=noise3(vec3(v*vec2(.023,.115),.52+a.x*.022));
   vec4 c=noise3(vec3(v*.348,.104));
   float side=mod(v.y+7.+.32*(a.z-.5)+.076*sin(v.x*.147),14.)-7.;
   float groove=abs(abs(side)-2.83);
   float track=(1.-smoothstep(.35,.95,groove))*(.64+.36*b.r);
   float treads=smoothstep(.0,.74,cos(11.8*v.x+abs(side)*4.6));
   float rib=exp(-abs(groove-.79)*11.);
   float bed=(1.-smoothstep(28.,48.,abs(v.y)))*float(metal.y<.874);
   float scar=0.;
   for(int i=0;i<5;i++){
    float a=float(i)*1.354+.14;
    float d=dot(v,vec2(cos(a),sin(a)))+.7*sin(v.x*.03+float(i)*8.)+.22*b.y;
    float off=abs(mod(d+16.1,32.2)-16.1);
    scar+=.33*(1.-smoothstep(.31,.89,abs(off-3.03)))*(.6+b.b*.45);
   }
   float streak=noise3(vec3(v*vec2(.0027,.135),.42+a.g*.08)).b;
   base*=max(.14,1.06-.21*streak-scar*(1.-.66*bed));
   float tire=track*(.65+treads*.24)+.14*rib;
   float scrub=noise3(vec3((v.x-v.y*.95)*.008,(v.x+v.y)*.081,.23)).r;
   float scrape=.65*smoothstep(.63,.98,scrub)*smoothstep(24.,47.,abs(v.y));
   float stains=.4+.43*a.r+.37*b.r+.17*c.r+.27*a.z;
   base*=max(.12,stains-tire*bed-scrape);
   N=normalize(N+.1*(c.xyz-.5)+vec3(.04*(b.g-.45),.124*(b.b-.32)+.16*bed*rib*sign(side),0.));
   r=.61-.23*track*bed+.07*c.b;
 }else{
   vec3 vec=grit.rgb-.5;
   N=normalize(N+vec*(.032+abs(g.g-.32)*.064));
   if(land&&e<.01){
    float frost=smoothstep(.4,.91,N.z)*smoothstep(.45,.82,.68*g.z+.22*g.r+.1*grit.w);
    base=mix(base,vec3(.77,.82,.91),frost*.74);
   }
 }
 vec4 skin=vec4(.5,.5,.5,0.);
 vec3 Tn=vec3(1,0,0),B=vec3(0,1,0);
 float emiss=1.,brushed=0.,ao=1.;
 if(scene==3){
   // Suppress isotropic speckle on small, bright bevels.
   N=normalize(localNormal);if(dot(V,N)<0.)N=-N;
   skin=sheetData(raw,N);
   float flags=1.-smoothstep(.35,.46,e);
   float mark=skin.a*.78*flags;
   float lum=dot(col,vec3(.2126,.7152,.0722));
   float neutral=1.-smoothstep(.15,.26,max(abs(col.r-col.b),abs(col.r-col.g)));
   float gold=smoothstep(.176,.439,col.r-col.b)*smoothstep(.56,.82,m);
   float enamel=neutral*smoothstep(.55,.87,lum)*(1.-smoothstep(.26,.54,m));
   float dark=1.-smoothstep(.087,.171,lum);
   brushed=smoothstep(.24,.78,m)*neutral*(1.-dark)*flags;
   float machining=.53*grit.r+.47*g.r;
   float age=1.-smoothstep(.207,.471,skin.r);
   float gleam=smoothstep(.532,.68,skin.g);
   float ptch=skin.r*2.;
   if(e<.4){
     base=mix(base,(base*.84+(.047+.185*lum)*vec3(.738,.93,1.)),brushed);
     base=mix(base,base*vec3(.46,.583,.613),enamel);
     base*=clamp(ptch*ptch,.058,1.62);
     base*=mix(vec3(.798,.884,.94),vec3(1.132,1.056,1.),machining);
     base=mix(base,lum<.59?vec3(.55,.601,.61):vec3(.018,.029,.036),mark);
     m=mix(max(m,.51*enamel),.224,mark);
     r=clamp(mix(r,.37,enamel)+.873*(skin.b-.5)+.166*age-.114*gleam,.168,.732);
     ao=1.-.84*age;
     float h=(skin.g-.5)*.027+.00031*(grit.z-.5);
     N=emboss(point,N,h);
     vec3 coarse=noise3(raw*.069).rgb;
     N=normalize(N+.022*(coarse-.5)+gold*.402*(grit.grb-.5));
     emiss=.083;
   }
   vec3 tangent=abs(N.z)<.933?vec3(0.,0.,1.):normalize(vec3(-point.y,point.x,.00001));
   Tn=normalize(tangent-dot(tangent,N)*N);
   B=normalize(cross(N,Tn));
 }
 float nl=sat(dot(N,L));float nv=max(.001,dot(V,N));float occ=shadow(point,nl);
 vec3 Hs=normalize(L+V);float nh=sat(dot(N,Hs));float hv=sat(dot(Hs,V));
 vec3 F0=mix(vec3(.04),base,m);vec3 F=F0+(1.-F0)*pow5(1.-hv);
 float a2=sq(r*r);float D=a2/(PI*sq(1.+nh*nh*(a2-1.))+.0000001);
 float k=sq(r+1.)*.125;
 float G=.25/((nv*(1.-k)+k)*(nl*(1.-k)+k));
 if(scene==3)D=specD(N,Hs,Tn,B,r,brushed);
 vec3 spec=F*D*G;
 vec3 refl=reflect(-V,N);
 vec3 diff=base*(1.-m*.75);
 vec3 color;
 if(land){
   float ao=.38+.62*smoothstep(.02,.97,point.z);
   float top=sat(N.z*.43+.57);
   vec3 amb=mix(vec3(.083,.209,.396),vec3(.206,.419,.685),top);
   vec3 skyRefl=mix(vec3(.048,.113,.194),vec3(.47,.81,1.14),smoothstep(-.21,.4,refl.z));
   color=ao*(diff*amb+skyRefl*(F0+(1.-F0)*pow5(1.-nv))*(1.-.52*r));
   color+=vec3(4.21,4.66,4.11)*nl*occ*(diff+2.65*spec);
   if(snow){
     color*=.82+.43*noise3(vec3(point.xy*.0016,.34)).r;
     float wheel=abs(abs(point.y)-3.1);
     float trail=point.x-16.*T;
     color*=1.-.72*(1.-smoothstep(.36,1.83,wheel))*(1.-smoothstep(13.,17.,abs(trail)));
   }
   vec3 p=point-vec3(T*16.+15.1,0.,1.6);
   color+=(vec3(1.,.66,.23)*sq(sat(1.-length(vec3(p.x-3.,abs(p.y)-2.9,p.z)*vec3(.14,.33,.35))))*5.+vec3(.04,.59,1.)*exp(-.085*length(p))*max(0.,-N.z))*(base+.08)*(1.-smoothstep(4.,8.,T));
 }else if(scene==1){
   float rr=length(point.xy);
   vec3 rad=normalize(vec3(-point.xy,0.1));
   color=diff*vec3(4.7,.93,.23)+base*vec3(2.5,1.41,.46)*sat(dot(rad,N));
   color+=vec3(3.4,2.,1.26)*occ*nl*(spec+diff);
   color+=vec3(1.,.38,.11)*(.36+.75*m)*pow5(1.-nv);
   color+=vec3(1.69,.44,.05)*(.18+abs(sin(atan(refl.x,refl.y)*7.)))*pow(abs(refl.z),2.)*(F0+.12);
   color*=.49+.53*smoothstep(15.,64.,rr);
   color*=vec3(1.,.76,.89);
   float buildup=precursor(actual);
   vec3 source=vec3(0.,0.,-27.)-point;
   vec3 J=normalize(source);
   float halo=exp(-length(source)*.097);
   float mirror=pow(sat(dot(refl,J)),7.);
   vec3 flare=mix(vec3(.211,1.183,3.75),vec3(2.55,1.16,.32),smoothstep(36.,40.,actual));
   color+=flare*buildup*halo*(.16+sat(dot(N,J))*(1.211*diff+.17)+mirror*(.74+F0));
   color*=mix(.87,1.04,smoothstep(.21,.71,g.z));
   color*=.95+.05*sin(6.2*actual+.21*rr);
 }else{
   vec3 reflected=metalField(refl,point,r);
   vec3 fr=F0+(1.-F0)*pow5(1.-nv);
   vec3 key=vec3(8.58,10.67,10.53)*occ;
   color=key*nl*(.51*diff+spec*1.18);
   color+=reflected*fr*(1.-r*.51)*(.42+.58*smoothstep(-.67,.52,N.y+.45*N.x));
   vec3 cold=normalize(vec3(.392,-.793,.449));
   vec3 sun2=normalize(vec3(-.317,.863,.248));
   vec3 fill=vec3(0.);
   for(int idx=0;idx<2;idx++){
      vec3 light=idx==0?cold:sun2;
      vec3 tint=idx==0?vec3(.213,.574,.686):vec3(1.17,1.731,1.63);
      vec3 H=normalize(light+V);
      float noL=sat(dot(N,light));
      float d=specD(N,H,Tn,B,max(r,.319),brushed);
      float den=.25/((nv*(1.-k)+k)*(noL*(1.-k)+k));
      float fade=(idx==0 ? .53 : .37+.38*occ);
      fill+=tint*noL*fade*(min(20.,d*den)*fr+diff*.31);
   }
   color+=fill*.91;
   float edge=pow5(1.-nv);
   float radius=length(point.xy);
   color+=vec3(.021,.059,.093)*diff*(.48+.52*N.y);
   color+=vec3(.027,.089,.103)*edge*sat(.73+N.y);
   float frontal=smoothstep(11.,26.,point.z);
   float capsule=exp(-sq((point.z+151.)/161.));
   // Warm cavity bounce near the port and cold bounce from the opposing habitat.
   vec3 lock=normalize(vec3(-point.xy,32.91-point.z));
   vec3 incident=normalize(vec3(-.62,.44,.792));
   float lip=frontal*exp(-sq(radius/6.32));
   float iris=sat(dot(lock,N))*(.21+.79*pow(sat(dot(refl,lock)),4.));
   color+=lip*vec3(3.71,2.19,1.12)*iris*(F0+.018);
   float lathe=pow(sat(.5+.5*cos(atan(N.y,N.x)-2.61)),9.);
   float roll=pow(sat(dot(refl,incident)),16.)+pow(sat(dot(refl,normalize(vec3(.52,.03,.871)))),38.);
   float lightRing=exp(-sq((radius-27.98)/3.21));
   float mid=exp(-sq((radius-45.)/5.41));
   vec3 rim=vec3(.54,.949,1.01)*fr*(1.43-.91*r);
   color+=rim*frontal*(.22+.78*lathe+.52*roll)*(1.56*lip+.74*lightRing+.44*mid);
   float radial=pow(sat(dot(normalize(vec3(N.xy,.004)),vec3(-.762,.648,0.))),9.);
   color+=rim*capsule*(.118+radial*.63+pow(sat(dot(refl,normalize(vec3(-.771,.51,-.41)))),27.)*2.38);
   color*=ao;
   // Pool of light cast by the two pods, travelling with the outboard gantry.
   float travel=radians(159.4+7.8*(T-55.2));
   vec2 arm=vec2(cos(travel),sin(travel));
   vec2 tangent=vec2(-arm.y,arm.x);
   if(point.z<31.8 && point.z>-22.){
     for(int side=-1;side<=1;side+=2){
       float j=float(side);
       vec3 pos=vec3(arm*85.13+tangent*j*3.88,30.26);
       vec3 w=pos-point;
       float height=max(2.,w.z);
       vec3 beam=normalize(w);
       vec3 axis=normalize(vec3(arm*.08-tangent*.194*j,1.));
       float cosine=sat(dot(beam,axis));
       float lamp=pow(cosine,19.)*375./(dot(w,w)+61.);
       color+=vec3(.46,.911,1.22)*lamp*(diff+.076+F0*pow(sat(dot(refl,beam)),9.))*sat(dot(N,beam))*1.97;
     }
   }
   float coupled=smoothstep(-3.,18.,point.z)*exp(-sq((radius-44.)/8.));
   float zone=pow(sat(cos(6.*atan(point.y,point.x)-radians(6.*(37.4-5.1*(T-55.2))))),8.);
   color+=vec3(.146,.481,.62)*coupled*zone*(.037+diff);
   color+=vec3(.5,.67,.82)*(.04+diff)*exp(-sq((point.z+341.)/19.))*4.5;
 }
 float blink=(col.r>.75&&col.g<.32&&e>3.)?.15+(scene==3?.64:1.35)*pow(sat(cos(5.1*T+floor(point.z*.062)*.43)),7.):1.;
 color+=base*e*blink*emiss*(land?1.8:scene==1?1.64:1.08);
 O=vec4(min(color,vec3(90.)),1.);
}
