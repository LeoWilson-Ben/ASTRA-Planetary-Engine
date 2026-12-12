// Orbital photography. Positions in screen heights unless a source-camera
// pixel grid is explicitly specified. Light values are linear radiance.
float og(float x){return exp(-x*x);}
float oo(vec2 v){return dot(v,v);}
float ow(vec3 p){return noise3(p).r;}
mat2 orot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
const vec2 ofmt=vec2(1.77777778,1.);
const vec3 frost=vec3(.48,.747,1.);
const vec3 argon=vec3(.093,.506,1.);
const vec3 plasma=vec3(.014,.622,1.);
vec2 oll(vec3 n){
 return vec2(.675+atan(n.x,n.z)/6.2831853,.5-asin(clamp(n.y,-1.,1.))/PI);
}
float ospecks(vec2 u,float threshold,float size){
 vec2 c=floor(u);
 float h=hash(c);
 vec2 d=fract(u)-.18-.64*vec2(hash(c+417.),hash(c-731.));
 return smoothstep(threshold,1.,h)*exp(-oo(d)/(size*size));
}
vec3 onebula(vec2 p,float fac){
 vec3 q=vec3(p*.41,3.26);
 vec4 a=noise3(q+.17);
 vec4 b=noise3(q*1.73+a.r*.131);
 float h=ow(q*6.85+b.b*.132);
 float m=exp(-sq((p.x-.65*p.y+.22*(a.r-.5))*.91));
 float v=m*(.81*a.x+.59*b.x+.28*h);
 float den=pow(max(0.,v-.46),2.);
 vec3 dust=mix(vec3(.023,.058,.045),vec3(.077,.046,.014),b.g)*den*(.17+h);
 float amp=max(.92,sqrt(1060./res.y));
 float s1=ospecks(p*149.,.916,.084*amp)*(.188+den);
 float s2=ospecks(p*46.,.958,.049*amp)*(.82+den);
 float s3=ospecks(p*10.,.975,.024*amp)*3.3+ospecks(p*10.,.975,.135)*.032;
 float milky=ospecks(p*354.,.781,.151*amp)*den;
 return vec3(.0004,.00061,.00093)+dust*1.41+vec3(.94,.984,1.)*(.26*s1+.7*s2+.78*s3+.47*milky)*fac;
}
vec3 osolar(vec2 p, float flare){
 float r=length(p);
 vec3 l=vec3(1.,.965,.407);
 vec3 c=l*(116.*og(r/.012)+3.7*og(r/.036)+.29*og(r/.093)+.011*og(r/.228));
 c+=l*1.63*og(p.y/.00143)*og(p.x/.135);
 c+=vec3(.054,.18,.62)*exp(-sq((abs(p.x)-.202)*20.)-sq(p.y*125.));
 c+=vec3(.048,.119,.065)*og(p.y/.023)*og(p.x/.198);
 return c*flare;
}

// Delicate frost veil advected from the night-side hemisphere. Layer
// velocities and vertical shear differ so the stream has actual parallax.
vec3 ostream(vec2 p,float t,float rho){
 if(p.x<-.15||abs(p.y)>1.23)return vec3(0.);
 float y=p.y;
 float k=max(0.,p.x);
 float taper=1.-.55*smoothstep(.17,2.31,k);
 float reach=exp(-.92*max(k-.82,0.));
 float amp=0.;
 float wisps=0.;
 float strands=0.;
 for(int j=0;j<4;j++){
  float a=float(j);
  float rate=.074+.042*a;
  vec3 v=vec3(.34*(k-rate*t),y*.77/taper,4.21+a*.71+t*.002);
  vec4 n=noise3(v*.67);
  float shape=y/taper+.242*(n.x-.51)+.071*sin(6.83*k+a+3.*y-.81*t); shape+=.057*sin(14.1*k-1.114*t+9.7*y+4.12*n.b);
  float band=exp(-sq((abs(shape)-.57)*8.12))+.37*exp(-sq(shape*12.));
  vec3 r=vec3(k*.561-rate*t,shape*4.3,a*.781+t*.017)+n.g*.088;
  vec4 f=noise3(r);
  float b=ow(r*vec3(1.9,4.96,1.3)+.258*f.b);
  float l=ow(r*vec3(4.7,13.07,2.)+.16*b);
  float fiber=pow(max(0.,1.-abs(f.x+.32*b+.09*l-.685)*5.17),3.);
  amp+=(.38+band)*f.r*.51*og(shape*1.39);
  wisps+=band*smoothstep(.395,.94,f.r)*(.33+b+l);
  strands+=fiber*(.37+band)*(.6*l+.39*b)*og(shape*1.37);
 }
 float show=mix(smoothstep(.31,.897,k)*.24,1.,smoothstep(.894,1.06,rho));
 float alpha=reach*show*min(1.,k*2.73); float lane=y/taper+.08*sin(7.*k-t)+.116*(ow(vec3(k*.41-t*.054,y*1.27,t*.011))-.5); float erode=1.-.91*og((lane-.236)/.167)-.831*og((lane+.364)/.163); alpha*=erode*(.391+1.22*og((abs(lane)-.627)*3.3)+.59*og(lane*8.));
 return vec3(.409,.637,.961)*(.004*amp+.059*wisps+.178*strands)*alpha;
}


// A sheared sheet of fine condensate passes in front of the edge of the disk.
// Each depth slice has its own phase, twist, and falloff.
vec3 spunIce(vec2 p,float t,float rho){
 if(p.x<.04 || abs(p.y)>1.158)return vec3(0.);
 float downstream=max(0.,p.x-.62);
 vec3 radiance=vec3(0.);
 float edge=og((rho-1.)/.179);
 for(int i=0;i<3;i++){
  float id=float(i),speed=.137+.047*id;
  float x=p.x-speed*t;
  float y=p.y*(1.+.18*downstream);
  vec3 origin=vec3(x*.68,y*1.16,1.61*id+.014*t);
  vec4 wind=noise3(origin*.304+id);
  float l=y+.161*(wind.x-.5)+.043*sin(5.76*x+3.41*id+5.73*y);
  vec4 shear=noise3(vec3(x*.313,l*.711,id*.513+.019*t));
  l+=.043*(shear.b-.5)+.059*(shear.r-.5)+.022*sin(14.9*x+12.73*l+2.17*wind.b);
  float corr=ow(vec3(.841*x,l*3.425,id*.876+.046*t));
  float fwd=l+.027*(corr-.5);
  float u=fwd*(24.4+4.4*id)+.271*sin(x*7.+id*1.61);
  float cell=floor(u+.5);
  float jitter=hash(vec2(cell,47.83+id));
  float w=fract(u+.5)-.5;
  float core=og((w-(jitter-.5)*.512)/(.041+.086*jitter));
  float support=og(w/.31);
  float taper=max(0.,1.-.18*downstream);
  float bands=og((abs(l)-(.63-.074*id))/.176)+.411*og(l/.249);
  float broken=smoothstep(.316,.913,corr+.26*shear.r+.15*(wind.a-.6));
  float tint=(.13+bands)*(.27+wind.b)*(edge+.691*smoothstep(.76,1.47,p.x));
  float shimmer=(core*.81+support*.187)*jitter*broken*tint*taper;
  radiance+=mix(vec3(.103,.422,.616),vec3(.497,.782,.966),wind.x)*shimmer;
 }
 return radiance*.157*smoothstep(.35,.91,p.x)*(1.-smoothstep(.79,1.145,abs(p.y)))*exp(-.87*downstream);
}

vec3 oside(vec2 u,float t){
 vec2 px=u*vec2(1280.,720.);
 float cx=649.35-5.14*t-.720*t*t;
 vec2 p=(px-vec2(cx,353.))/266.;
 float rho=length(p);
 float z=sqrt(max(.00001,1.-rho*rho));
 vec3 n=vec3(p,z);
 float mark=(813.42-11.37*t-.989*t*t-cx)/266.;
 float d=rho-1.;
 float a=max(0.,-p.x);
 float sink=smoothstep(1.,10.42,t);
 vec3 c=vec3(.00053,.00063,.00115);
 c+=vec3(.34,.51,.73)*ospecks((u*ofmt+vec2(t*.002,0.))*42.,.987,.081)*.087;
 if(rho<1.16){
  if(rho<=1.){
   float al=asin(clamp(mark,-1.,1.));
   vec3 nn=n;nn.xz=orot(al)*n.xz;
   vec2 uv=oll(nn);
   float cl=textureLod(cloudmap,uv,1.).r;
   vec3 albedo=textureLod(daymap,uv,1.).rgb;
   float water=textureLod(watermap,uv,1.).r;
   float graze=smoothstep(.03,.43,-n.x*(.69-.26*sink)-z);
   float ns=ow(nn*12.31+3.);
   c=vec3(.0011,.00164,.0038)+albedo*albedo*.011+cl*vec3(.002,.002,.0031)*ns;
   c+=frost*graze*(.043+.08*cl+.026*ns);
   c+=frost*water*.039*pow(1.-z,5.);
   // Alternating engine banks track the same rotating meridian.
   float lat=asin(clamp(n.y,-1.,1.));
   float row=lat/.077;
   float glitter=0.;
   for(int j=0;j<2;j++){
    float id=floor(row-.5*float(j)+.5);
    float b=(id+.5*float(j))*.077;
    float rnd1=hash(vec2(id,17.+float(j)))-.5;
    b+=.013*rnd1;
    vec2 e=vec2(sin(al-.041+.083*float(j)+.014*rnd1)*cos(b),sin(b));
    vec2 q=p-e;
    float r=length(q);
    float power=.19+1.09*hash(vec2(id,float(j)));
    glitter+=power*(.63*og(r/.0094)+.093*og(r/.021)+.013*og(r/.046));
   }
   c+=glitter*vec3(.387,.723,1.508);
   float stri=ow(nn*7.4+1.37);
   c*=mix(.82,1.26,stri);
   float glow=exp(-sq((p.x-mark*z/sqrt(1.-mark*mark))/.155));
   c+=vec3(.01,.026,.045)*glow*(.35+ns);
  }
  vec3 tur=vec3(atan(p.y,p.x)*.64,d*4.,5.71+t*.029);
  float veil=ow(tur*.95)+.41*ow(tur*4.)+.21*ow(tur*14.);
  float edge=exp(-abs(d)*42.)*(.088+.17*veil);
  edge*=1.-.68*smoothstep(.24,.83,p.x)*smoothstep(.37,.82,veil);
  edge+=.039*og((d+.021*(veil-.68))/.0091);
  c+=frost*edge*(.69+.56*a);
  c+=vec3(1.,.94,.882)*exp(-abs(d)*116.)*pow(sat(a),4.)*1.95;
  c+=vec3(.412,.623,.846)*exp(-sq(d*25.))*smoothstep(.77,1.32,veil)
       *smoothstep(-.51,-.08,p.x);
 }
 c+=(ostream(p,t,rho)*vec3(.747,.894,1.06)+spunIce(p,t,rho))*(1.-.62*og((rho-.809)/.193));
 // Multiple lines of ionised condensate join the atmospheric bow from
 // distinct rows of emitters. Their projected spacing falls towards the poles.
 float lat0=asin(clamp(p.y,-.99999,.99999));
 float cs=cos(lat0);
 float aft=p.x-mark*cs;
 if(aft>-.07&&cs>.01&&p.x<1.75){
  vec3 drift=vec3(.63*p.x-.17*t,p.y*1.87,.097*t);
  vec3 shear=noise3(drift).rgb;
  float lane=lat0+(.182*shear.g-.058)*aft+.024*sin(9.*p.x-1.8*t+p.y*7.1)*aft;
  float q=lane/.0385;
  float sep=fract(q+.5)-.5;
  float wake=og(sep/.093)+.276*og(sep/.31);
  float along=smoothstep(-.05,.09,aft)*(1.-smoothstep(.984,1.143,rho));
  float erosion=ow(vec3(drift.x*2.04,lane*8.1,1.09)+.13*shear.x);
  float needle=ow(vec3(drift.x*3.19,lane*37.6,1.04)+.079*shear.b);
  float streak=smoothstep(.35,.91,erosion+.35*needle);
  float shimmer=.074+1.08*hash(vec2(floor(q+.5),479.1));
  float cloudveil=smoothstep(.23,.81,erosion+.13*shear.g);
  c*=1.-.56*along*cloudveil;
  c+=vec3(.173,.512,.868)*along*shimmer*(.043*wake+.018)*streak;
  // Diverging jets cross over one another toward the observer.
  for(int i=0;i<3;i++){
   float id=float(i);
   float delta=lat0+aft*(.157*(id-.8)+.245*(shear[i]-.51));
   delta+=aft*.061*sin(21.7*lat0+3.8*id+t*.374+4.*aft);
   float coord=delta/.077-.5*mod(id,2.);
   float ix=floor(.5+coord);
   float seed=hash(vec2(ix,29.47+id));
   float f=fract(coord+.5)-.5;
   float h=og((f+.075*(seed-.5))/(.046+.061*needle));
   float h2=og((f-.19*(seed-.5))/.193);
   float ice=ow(vec3(drift.x*(1.72+id),delta*19.61,t*.04+id)+.139*shear.b);
   float decay=smoothstep(-.04,.02,aft)*(1.-smoothstep(.01,.62+.41*seed,aft));
   float erosion2=smoothstep(.212,.76,.54*needle+.51*ice);
   vec3 hue=mix(vec3(.054,.249,.539),vec3(.343,.64,.98),ice);
   c+=hue*decay*along*(.024+.122*seed)*erosion2*(h+.31*h2);
  }
  float dust=ospecks(vec2(p.x*82.-t*19.,lane*157.),.39,.143);
  c+=frost*dust*(.064+.20*wake)*along;
 }
 // The leading plume breaks into grains, then sweeps across the terminator.
 vec2 flow=vec2(p.x-.166*t,p.y);
 float bow=og((p.x+.941+.012*t)/(.211-.009*t))*og(p.y/.331);
 float trail=og((p.x+.64)/.589)*og(p.y/.25);
 if(bow+trail>.0004){
  vec3 stream=vec3(flow*vec2(.83,3.4),.52+.046*t);
  vec4 n1=noise3(stream);
  vec4 n2=noise3(stream*3.03+n1.b*.07);
  float f=n1.r+.39*n2.r;
  float mass=smoothstep(.41,.95,f);
  float grains=ospecks(flow*114.,.57,.168)+ospecks(flow*63.,.76,.12);
  float spray=(.084*mass+grains*1.95)*trail+(.111*mass+1.55*grains)*bow;
  float puff=ow(vec3(flow*.83,1.76+t*.071)+n2.r*.067);
  float cliff=1.-smoothstep(-.042,.046,length((p-vec2(-.793-.033*t,0.))*vec2(1.,.58))-.173+.072*(f-.62)+.101*(puff-.5));
  float edgeFall=1.-smoothstep(.99,1.135+.1*og((t-6.)*.59),rho);
  float breakup=1.-smoothstep(.992,1.031+.062*grains,rho);
  c+=vec3(.884,.876,.904)*(spray*(1.-.64*sink)*edgeFall+cliff*(.17+.48*f*f+.44*grains)*(.44+.83*mass)*(1.-smoothstep(2.8,8.21,t))*breakup);
  float stray=og((rho-1.017+.121*(puff-.51))/.044)*og(p.y/.211);
  c+=vec3(.829,.857,.901)*stray*(.077+.32*mass+1.08*grains)*og((t-5.21)/3.99);
 }
 // Remote body is well behind the drifting stream.
 vec2 m=(px-vec2(1156.+4.41*t-.203*t*t,353.))/14.93;
 if(length(m)<1.36){
  vec3 v=vec3(m,sqrt(max(0.,1.-oo(m))));
  float shade=pow(sat(dot(v,vec3(-.912,.18,-.46))),.78);
  vec4 maria=noise3(v*.51+3.67);
  float top=.36+.68*maria.r+.42*ow(v*2.16);
  float pit=0.,wall=0.;
  for(int j=0;j<3;j++){
   float k=1.87+float(j)*2.87;
   vec2 grid=m*k+vec2(13.58,37.44);
   vec2 cell=floor(grid);
   float size=.164+.152*hash(cell);
   vec2 off=vec2(hash(cell+41.688),hash(cell-2.638))-.5;
   vec2 q=(fract(grid)-.5-off*.312)/size;
   pit+=og(length(q)/.62)/(1.+float(j));
   wall+=og((length(q)-.88)/.195)*q.x/(1.+float(j));
  }
  top*=clamp(1.-.59*pit+.49*wall,.26,1.5);
  shade=pow(sat(dot(v,vec3(-.926,.22,-.38))+.096*(maria.g-.213)-.114*wall),.83);
  if(oo(m)<1.)c=c*.081+vec3(.0042,.0036,.0033)*top+vec3(.748,.703,.684)*shade*top;
 }
 vec2 l=(px-vec2(44.+49.5*(t-8.)+.55*sq(t-8.),353.))/720.;
 float r=length(l);
 float spikes=pow(abs(cos(6.*atan(l.y,l.x)+.16)),11.);
 c+=vec3(.686,.779,1.057)*(.031*og(r/.309)+.173*og(r/.17)+1.86*og(r/.068)
     +16.*og(r/.031)+.26*spikes*og(r/.084));
 return c;
}

// Master tracking markers. Horizon height, projected radius, axial roll
// offset, ignition latitude in the frame. Uniform half-second spacing.
const vec4 otrack[21]=vec4[](
 vec4(1.06,19.,-.146,-2.),vec4(.465,17.,-.127,-1.7),
 vec4(.047,16.,-.064,-1.44),vec4(-.038,15.,-.025,-1.1),
 vec4(.039,14.,.011,-.86),vec4(.237,13.,.033,-.643),
 vec4(.356,12.,.061,-.48),vec4(.575,11.,.09,-.224),
 vec4(.959,10.,.124,-.041),vec4(1.572,9.42,.137,.141),
 vec4(2.11,8.33,.139,.264),vec4(2.43,7.21,.143,.361),
 vec4(2.35,6.18,.161,.414),vec4(2.09,5.13,.18,.442),
 vec4(1.61,4.15,.219,.481),vec4(1.139,3.35,.244,.51),
 vec4(.978,2.73,.247,.548),vec4(.893,2.04,.183,.49),
 vec4(.776,1.463,.12,.36),vec4(.678,1.01,.065,.21),
 vec4(.635,.475,0.,.08));
vec4 oparam(float t){
 float r=clamp((t-30.)*2.,0.,19.99999);
 int i=int(r);
 vec4 a=otrack[max(0,i-1)],b=otrack[i],c=otrack[i+1],d=otrack[min(20,i+2)];
 float s=fract(r);
 vec4 v=b+.5*s*(c-a+s*(2.*a-5.*b+4.*c-d+s*(3.*(b-c)+d-a)));
 if(t>=39.6){
  float h=min(t-40.,3.3);
  float rad=.475*exp(-h*1.40+.391*h*h/(1.+.275*h));
  rad=max(.045,rad);
  float y=.631-.012*h-.073*smoothstep(.25,2.7,h);
  v=mix(v,vec4(y,rad,0.,.04),smoothstep(39.6,40.12,t));
 }
 return v;
}
vec2 orbSun(float t){
 if(t>=55.3){
  float a=t-63.3;return vec2((44.+49.5*a+.55*a*a)/1280.,353./720.);
 }
 float a=max(-1.45,t-40.);
 vec2 pos=vec2(.49+.142*exp(-.783*a),.479+.472*exp(-1.90*a));
 pos+=vec2(-.048,-.068)*smoothstep(43.7,46.1,t);
 pos+=vec2(-.047,-.039)*smoothstep(46.,49.6,t);
 pos+=vec2(-.272,-.031)*smoothstep(49.6,54.96,t);
 return pos;
}
float ocloud(vec3 n,float depth){
 vec2 uv=oll(n);
 vec2 v=(uv-vec2(.675,.5))*vec2(22.5,11.25);
 float a=1.-smoothstep(.32,.493,max(abs(v.x),abs(v.y)));
 float b=textureLod(cloudmap,uv,max(0.,depth)).r;
 if(a>.001)b=mix(b,textureLod(cloud63map,.5+v,max(0.,depth+3.47)).r,a);
 return b;
}

// Two-scale maritime cells. Use a softened density for the distant sun
// samples, retaining smaller billows for the eye ray and nearby occluders.
float ocondense(vec3 p,float h,float field,float detail){
 if(h<=.01||h>=.995)return 0.;
 vec4 a=noise3(p*.609);
 vec4 b=noise3(p*1.679+.064*a.b-.058*a.g);
 vec4 c=noise3(p*4.124+.058*b.b+.071*a.g);
 float base=.58*a.r+.455*b.r+.281*c.r+.29*(1.-a.g);
 float erosion=.118*b.g+.088*c.g+.068*(1.-c.a);
 if(detail>.01){
  vec4 edge=noise3(9.11*p+.048*c.r+.023*b.b);
  erosion+=detail*(.075*(edge.g-.313)+.065*(edge.b-.49));
 }
 float body=base+.503*(field-.494)-erosion;
 float lift=body-.17*abs(h-.324)-.477*h*h;
 return smoothstep(.68,.81,lift)*smoothstep(.031,.172,h)*(1.-smoothstep(.846,.991,h));
}
vec3 oshell(vec3 world,vec3 eye,vec3 light,float sec,float day,vec3 below,float weather0,float t,vec2 pp){
 float gain=smoothstep(32.9,34.16,t)*(1.-smoothstep(37.77,39.42,t));
 if(gain<.001)return below;
 vec3 E=normalize(world);
 vec3 S=normalize(light-E*dot(light,E)+E*.391);
 vec3 v=world*12.89;
 vec3 stepX=eye*min(3.26,sec)*.104;
 vec3 up=E*.104;
 vec3 sunstep=S*.104;
 vec4 cirrus=noise3(v*.119+1.04);
 vec4 cell=noise3(v*.394+.079*cirrus.b);
 float fissure=world.x-.026+.018*sin(world.y*59.)+.041*(cirrus.b-.41)+.021*(cell.a-.46);
 float lee=og(fissure/.031);
 float field=.226*weather0+.587*cirrus.r+.373*cell.r-.145-.417*lee;
 float oblique=smoothstep(-.138,.148,world.x+.413*world.y+.071*(cirrus.b-.47));
 float edge=pow(max(.0,dot(-eye,S)),4.);
 float jitter=.37+.34*rnd(gl_FragCoord.xy);
 vec3 accum=vec3(0.);
 float vis=1.;
 const int STEPS=24;
 float rayStep=min(2.8,sec)*8./float(STEPS);
 for(int k=0;k<STEPS;k++){
  float h=1.-(float(k)+jitter)/float(STEPS);
  vec3 p=v+stepX*h;
  float den=ocondense(p,h,field,1.);
  if(den<.007)continue;
  float d0=ocondense(p+sunstep*.087,h+.032,field,.82);
  float d1=ocondense(p+sunstep*.238,h+.087,field,.42);
  float d2=ocondense(p+sunstep*.482,h+.176,field,0.);
  float d3=ocondense(p+sunstep*.889,h+.324,field,0.);
  float d4=ocondense(p+sunstep*1.521,h+.553,field,0.);
  float dtau=1.21*d0+2.13*d1+3.67*d2+4.83*d3+4.74*d4;
  float direct=exp(-dtau);
  float spread=.262*exp(-.51*dtau)+.136*exp(-.139*dtau);
  float sky=exp(-1.24*ocondense(p+up*.231,h+.231,field,0.));
  float upper=smoothstep(.146,.865,h);
  float shell=sat(.22+.66*upper+1.55*(den-d0));
  float opacity=1.-exp(-den*rayStep);
  float core=direct*shell*(.501+.807*upper+.224*edge);
  vec3 golden=vec3(5.48,3.03,.637)*core+vec3(1.682,1.147,.511)*spread*(.33+.91*upper);
  vec3 skyLight=vec3(.004,.029,.064)+vec3(.017,.124,.298)*sky*(.24+upper);
  vec3 boundary=vec3(.013,.131,.213)*exp(-.84*(d0+d1))*(1.-oblique);
  vec3 scattered=skyLight+golden*(.231+.942*oblique)+boundary;
  accum+=vis*scattered*opacity;
  vis*=1.-opacity;
  if(vis<.008)break;
 }
 // Clouds cast extended, displaced penumbras onto the layer below.
 float projected=ocondense(v+sunstep*.533,.194,field,.11)
   +ocondense(v+sunstep*1.045,.381,field,0.)
   +ocondense(v+sunstep*1.631,.594,field,0.);
 vec3 lit=below*(.14+.79*exp(-1.483*projected));
 lit*=mix(vec3(.33,.674,.749),vec3(.968,.955,.777),oblique);
 vec3 base=lit+vec3(.001,.008,.012);
 return mix(below,base*vis+accum,gain*day);
}
vec3 oterrain(vec3 n, vec3 world,mat3 frame,float t,float rad){
 float opening=1.-smoothstep(36.3,39.9,t);
 float footprint=1./(res.y*rad*sqrt(max(.06,n.z)));
 float lv=clamp(log2(footprint*1304.),-5.,5.);
 vec3 key=normalize(mix(vec3(.88,.52,-.211),vec3(.206,.37,-1.),smoothstep(36.82,39.92,t)));
 key=normalize(mix(key,vec3(-.445,.08,-1.),smoothstep(44.,49.,t)));
 float angle=dot(n,key);
 float ndl=sat(angle);
 float day=smoothstep(-.116,.132,angle);
 vec2 uv=oll(world);
 vec3 alb=textureLod(daymap,uv,max(0.,lv)).rgb;
 float water=textureLod(watermap,uv,max(0.,lv)).r;
 float elev=textureLod(heightmap,uv,max(0.,lv)).r-.502;
 float cities=textureLod(lightmap,uv,max(0.,lv-.65)).r;
 vec3 gr=alb*alb;
 vec3 light=transpose(frame)*key;
 vec3 eye=transpose(frame)*vec3(0,0,1);
 float sec=1./max(.08,n.z);
 float h=.00125;
 vec3 shell=normalize(world+h*eye*sec);
 float top=ocloud(shell,lv);
 float lo=ocloud(normalize(world+h*.26*eye*sec),lv);
 vec3 delta=(light-world*angle)*(.0012/max(.125,ndl));
 float shadow=ocloud(normalize(world+delta),lv);
 float rim=ocloud(normalize(shell+.29*delta),lv);
 float local=0.;float high=0.;
 if(opening>.001){
  vec3 seed=shell*27.23;
  vec4 v=noise3(seed);
  vec4 b=noise3(seed*3.02+v.r*.076);
  vec4 c=noise3(seed*12.63+b.g*.043);
  local=.49*(v.r-.5)+.39*(b.r-.5)+.218*(c.r-.5);
  high=b.g-.22+.5*(c.r-.5);
  vec3 w=light*.017;
  rim+=opening*(.48*(ow(seed+w)-.5)+.32*(ow((seed+w)*3.02)-.5));
 }
 float thickness=sat(mix(lo,top,.53)+opening*(.053+local+.165*high));
 float cover=smoothstep(.093,.806,thickness);
 float sunlit=clamp(1.+1.89*(top+local*opening-rim)+.57*high,.095,1.8);
 float shelf=exp(-abs(elev)*94.);
 float grazing=pow(sat(dot(n,normalize(key+vec3(0,0,1)))),74.);
 vec3 ocean=vec3(.006,.038,.051)+.22*gr+vec3(.021,.073,.047)*shelf;
 ocean+=vec3(2.99,1.91,.768)*grazing;
 vec3 ground=mix(gr,ocean,water);
 ground*=vec3(.095,.19,.21)+vec3(1.46,1.21,.986)*sqrt(ndl);
 ground*=1.-smoothstep(.21,.95,shadow)*.78;
 vec3 sunColor=mix(vec3(1.67,1.07,.507),vec3(1.,.95,.86),sat(ndl*1.28));
 vec3 cloud=vec3(.081,.123,.168)+sunColor*sunlit*(.278+1.86*sqrt(ndl));
 vec3 c=mix(ground,cloud,cover*(1.-.839*opening)); c=oshell(world,eye,light,sec,1.,c,top,t,n.xy);
 float mist=(1.-exp(-.024*sec))*(1.-.22*cover);
 c=mix(c,vec3(.132,.321,.53),mist);
 c+=vec3(1.65,.91,.342)*grazing*(.24+.76*cover);
 vec3 night=vec3(.00083,.00116,.00203)+cover*vec3(.0012,.00241,.004);
 night+=vec3(1.08,.55,.203)*pow(cities,1.65)*(.92-.79*cover);
 float afterglow=(1.-smoothstep(36.84,39.07,t))*(.186+.657*day);
 float golden=smoothstep(33.31,34.7,t)*(1.-smoothstep(37.13,39.31,t));
 c*=mix(vec3(1.),vec3(.64,.87,.93),golden*(1.-smoothstep(-.03,.23,angle)));
 c=mix(night,c,max(day,afterglow));
 c+=vec3(.025,.114,.211)*exp(-n.z*6.)*(.14+.86*day);
 return c;
}

// Perspective expansion of parallel launch columns around the near plinth.
// Blue corona and scatter have a wider footprint than the arc's white core.
vec3 opillars(inout vec3 under,vec2 p,vec2 center,mat3 frame,float r,float t){
 if(t<33.2||t>39.86)return vec3(0.);
 vec2 q=(p-center)/r;
 if(length(q)>1.123)return vec3(0.);
 float dr=.048;
 vec2 b=q-vec2(0.,dr*.66);
 vec3 c=vec3(b,sqrt(max(.006,1.-dot(b,b))));
 vec2 seed=(transpose(frame)*c).xy/dr;
 vec2 base=floor(seed+.5);
 vec2 flux=vec2(0.);float hollow=0.;
 vec3 sampled=transpose(frame)*vec3(q,sqrt(max(.001,1.-dot(q,q))));
 vec4 cumulus=noise3(sampled*28.11);
 float texture1=ow(sampled*198.+cumulus.r*.18);
 float groundMist=smoothstep(.27,1.03,cumulus.r+.5*texture1);
 
 float wave=smoothstep(36.43,38.95,t);
 for(int j=-3;j<=3;j++)for(int k=-2;k<=2;k++){
   vec2 id=base+vec2(k,j);
   float power=hash(id+37.7);
   bool hero=dot(id,id)<.5;
   if(power<.29&&!hero)continue;
   vec2 offset=.77*(vec2(hash(id-313.),hash(id+243.))-.5);
   vec2 xy=(id+(hero?vec2(0.):offset))*dr;
   float dd=dot(xy,xy);
   if(dd>.43)continue;
   vec3 root=frame*vec3(xy,sqrt(1.-dd));
   if(root.z<.034)continue;
   vec2 delta=(q-root.xy)/dr;
   float intensity=hero?1.:.08+.92*power;
   float size=(.62+1.37*hash(id+101.))*mix(.57,1.08,intensity);
   if(hero)size=2.28;
   size*=mix(1.11,.682,smoothstep(35.7,38.51,t))*mix(.42,1.,smoothstep(.22,.99,root.z));
   vec2 vec=normalize(vec2(1.07*(root.x-frame[2].x),.21+root.y));
   float ypos=dot(delta,vec);
   float sx=dot(delta,vec2(vec.y,-vec.x));
   float dist=length(delta-vec*clamp(ypos,0.,size));
   if(dist>.59)continue;
   float hh=clamp(ypos/size,0.,1.);
   float fade=intensity*smoothstep(.14,.62,root.z)*mix(1.,.55+.45*power,smoothstep(35.3,37.98,t));
   fade*=(1.-smoothstep(2.17,3.42,abs(seed.y-id.y)))*(1.-smoothstep(1.24,2.45,abs(seed.x-id.x)));
   fade*=1.-smoothstep(.044,.28,dd);
   fade*=1.-wave*smoothstep(-.38,.2,xy.x+.33*xy.y);
   float sw=power*7.928;
   float exposure=hero?1.:smoothstep(.11,.88,hash(id+505.));
   float veilCloud=groundMist*(1.-exposure);
   float softness=hero?1.:.064+.936*exposure;
   float visible=1.-.81*veilCloud;
   float jet=pow(1.-smoothstep(.072+.095*power,1.,hh),1.68);
   float aspectX=.5+.72*intensity;
   float px=.00041/(dr*r);
   if(abs(sx)<.276&&ypos>-.07&&hh<.999){
    vec3 u=vec3(sx*1.55,ypos*.59-t*.47,sw+.074*t);
    vec4 eddy=noise3(u);
    float wobble=(eddy.b-.52)*.006*hh+(.003+.023*hh*hh)*(eddy.r-.49);
    float x=sx+wobble;
    float l=ow(vec3(x*12.6,(ypos-t*1.95)*1.45,sw)+eddy.g*.111);
    float spread=aspectX*(.0103-.0053*hh+.0017*(eddy.r-.46));
    float width=sqrt(sq(spread)+sq(px));
    float roll=smoothstep(-.004+.063*veilCloud,.032+.239*veilCloud+.046*(1.-exposure),ypos);
    float mos=mix(.15+1.19*pow(1.-groundMist,2.),1.,smoothstep(.012,.17,ypos));
    float col=og(x/width)*spread/width;
    float steam=og((x+.028*hh*(l-.54))/(.021+.026*hh));
    float knots=smoothstep(.33,.96,eddy.b*.65+.83*l);
    float density=roll*jet*fade*mos*mix(visible,1.,smoothstep(.012,.34,ypos));
    flux.x+=density*col*(.61+.61*eddy.r+.31*l)*(1.-.841*hh);
    flux.y+=density*(.34*steam*(.42+.8*knots)+.08*og(x/.071)+.016*og(x/.158))*(1.1-.39*hh);
    float wick=og((abs(x)-.022-.018*hh)/(.004+px+.009*hh));
    flux.y+=density*.056*wick*knots;
   }
   // Recessed cylindrical lip inside a wind-scoured patch of cloud.
   vec2 ell=vec2(sx,ypos/(.34+.68*root.z));
   float radius=length(ell)/aspectX;
   if(radius<.52){
    float a=atan(ell.y,ell.x);
    float v=ow(sampled*107.+.14*texture1);
    float crater=radius*(1.+.18*(v-.5)+.059*cos(7.*a));
    float transmission=.28+.72*sq(1.-groundMist);
    float footprint=exp(-sq(crater/.094));
    float weight=fade*transmission;
    float surface=.85+.15*cos(a*14.)*cos(62.*crater);
    float clearance=exposure*mix(1.,.22,smoothstep(35.4,37.91,t));
    float openLip=1.-smoothstep(.033,.049+px,crater);
    hollow+=surface*fade*(.35+.63*clearance)*(.972*openLip*softness*mix(transmission,1.,exposure)+transmission*(.39*footprint+.239*og((crater-.064)/.016)));
    float road=og(sin(a*3.5+.51*power+.087*(v-.5))/(.051+.008/max(.01,crater)));
    float industrial=road*(.11+.71*texture1)*og(crater/.22)*(1.-openLip);
    under+=vec3(.361,.485,.478)*industrial*weight;
    float led=og((crater-.045)/(.0018+px))*sq(sin(14.*a))*transmission;
    under+=vec3(.611,.332,.074)*led*fade;
    float rim=og((crater-.059)/(.0028+px));
    float blowout=visible*og((crater-.103)/.091)*(.09+.73*texture1*texture1)*(.24+.88*groundMist);
    float mist=og(crater/.265)*(.012+.19*v*v);
    flux.y+=fade*(.099*rim*exposure*transmission+(.76*blowout+mist)*smoothstep(.011+.032*clearance,.07,crater)*(.42+.58*clearance+.23*groundMist)+(.047+.23*transmission)*og(crater/.023)*visible);
    flux.x+=weight*og(crater/.01)*.29*visible;
   }
 }
 float mask=smoothstep(33.35,34.25,t)*(1.-smoothstep(37.3,39.67,t));
 under*=1.-.944*min(hollow,1.)*mask;
 vec3 beam=flux.x*vec3(1.19,24.1,44.8)+flux.y*vec3(.009,3.72,10.32);
 return beam*mask;
}
vec3 oarc(vec2 u,float t,float edge){
 vec2 p=u*ofmt;
 float d=t-31.;
 float center=.886-.045*smoothstep(30.74,31.7,t)+.145*(1.-smoothstep(30.,31.1,t))+.046*smoothstep(32.,34.4,t);
 center=mix(center,.887,smoothstep(32.47,33.65,t));
 float x=p.x-center+.031*(u.y-.5)*cos(d*1.96)*(1.-smoothstep(32.,34.,t));
 float width=.086*exp(-1.045*d);
 float a=x/width;
 vec3 coord=vec3(a*.064,.273*edge-t*.57,.181*t);
 vec4 swirl=noise3(coord);
 vec4 fray=noise3(coord*2.86+.128*swirl.b);
 float ns=.57*swirl.r+.27*fray.r+.16*ow(coord*vec3(22.,4.11,1.)+.086*fray.r);
 a+=.134*(swirl.g-.5)+.038*(fray.r-.5);
 float shock=1.+.119*cos(15.*edge-9.*t)*og(edge/1.4);
 float f=.46+1.15*ns;
 vec3 glow=vec3(10.,34.,57.)*og(a/.79)*shock;
 glow+=vec3(.009,7.82,18.2)*og(a/1.54)*f;
 glow+=vec3(.0001,.026,3.99)*og(a/(2.1+.91*swirl.b))*f;
 glow+=vec3(.002,.034,.322)*exp(-abs(a)/2.61)*ns;
 float fil=og((abs(a+.32*(fray.b-.5))-1.73)/.132)+.5*og((abs(a)-2.54)/.261);
 glow+=vec3(.006,1.29,2.63)*fil*pow(ns,2.);
 glow*=1.-smoothstep(.07+.68*smoothstep(32.3,33.32,t),.35+.83*smoothstep(32.3,33.32,t),-edge);
 float fog=0.;
 for(int j=0;j<4;j++){
  float fj=float(j);
  float rate=(.63+.51*fj)*exp(.47*(t-31.44));
  float k=(p.x-.876)*rate+fj*64.;
  float id=floor(k);
  float arc=.055*hash(vec2(id,21.))+.029;
  float beam=fract(k)-.17-.66*hash(vec2(id,121.));
  float h=hash(vec2(id,-2.));
  vec4 turb=noise3(vec3(beam*.88,edge*.25-t*.33,id*.799+.038*t));
  beam+=arc*(turb.b-.5)*.315*abs(edge);
  float hot=og(beam/(arc*.21))*(.27+1.65*h);
  float diminish=smoothstep(30.83,32.63,t);
  float cloudJet=mix(.27+.843*h,.14+.94*h*h,diminish);
  fog+=((.64-.09*diminish)*og(beam/arc)+(2.73-.47*diminish)*hot)*og(max(edge,0.)/cloudJet)*(.266+1.61*turb.r);
 }
 float flow=ow(vec3(p.x*1.68,edge*.331-.211*t,t*.12));
 fog*=1.-smoothstep(.018,.151-.044*smoothstep(30.9,32.7,t),-edge);
 glow+=vec3(.001,.48,1.35)*fog*smoothstep(30.27,31.22,t);
 float fogmix=(1.-smoothstep(31.86,33.69,t))*og(edge/.127);
 glow+=vec3(.065,3.8,7.67)*fogmix;
 glow+=vec3(.13,2.64,4.67)*og(edge/.088);
 glow+=vec3(.002,.464,1.57)*og(edge/(.242-.056*smoothstep(32.8,34.1,t)))*(.29+1.423*flow);
 return glow*(1.-smoothstep(33.52,34.39,t));
}

// Thrust seen over the pole as the camera moves into eclipse. The flowing
// component lifts over the tangent while the blue cores stay on the sphere.
vec3 owakes(vec2 v,float t,float rad){
 float rho=length(v);
 if(v.y<.046||rho>1.89)return vec3(0.);
 float longitude=atan(v.x,v.y);
 float d=rho-1.;
 float mask=.72*og((longitude+.24)/.94)+.54*og((longitude-1.08)/.392);
 float strength=smoothstep(38.38,39.62,t)*(1.-smoothstep(40.14,41.38,t))*mask;
 strength*=smoothstep(.046,.32,v.y)*(1.-smoothstep(1.48,1.88,rho));
 float f=t-39.;
 vec3 c=vec3(0.);
 if(d<=0.){
  float latitude=asin(clamp(rho,0.,1.));
  float energy=0.;
  for(int k=0;k<2;k++){
   float j=float(k);
   float a=(longitude-.14*f)/.124;
   float b=(latitude-.086*f)/.137;
   vec2 uv=vec2(a+.51*j,b+.42*j);
   vec2 row=floor(uv+.5);
   float r=hash(row+31.317*j);
   vec2 loc=uv-row-.42*(vec2(hash(row+30.),r)-.5);
   float w=max(.029,.00071/max(.01,rad*.124));
   vec2 q=vec2(loc.x,loc.y*.86);
   float jet=og(q.x/w)*og((q.y-.029)/(w*1.73));
   jet+=.083*exp(-oo(q)*73.);
   energy+=jet*(.45+1.38*r)*smoothstep(.16,.47,r);
  }
  energy*=og((latitude-1.11)/.19);
  c+=vec3(.092,.617,1.53)*energy;
 }
 if(d>-.36){
  float mist=0.;
  for(int j=0;j<3;j++){
   float i=float(j);
   vec2 base=vec2(longitude-.25*d-.14*f,d-.178*f);
   vec3 p=vec3(base*vec2(1.19,.429),i*2.99+t*.021);
   vec4 q=noise3(p);
   vec4 b=noise3(p*2.67+.183*q.g);
   float plume=ow(p*6.34+.129*b.r);
   float fil=ow(p*vec3(22.,6.38,1.)+.33*b.b);
   float veil=smoothstep(.35,1.08,.63*q.r+.466*b.r+.381*plume+.139*fil);
   float strand=og((longitude-.26*d-.221*f+.167*(q.b-.5)+.239*i-.199)/.138);
   float depth=(1.-smoothstep(-.111,.076,-d))*exp(-max(0.,d)*5.52);
   mist+=veil*depth*(.008+.295*strand+.017*plume)*(.07+.72*fil+b.g);
  }
  vec3 iceWind=vec3(longitude*.373-.046*f,d*.586-.091*f,2.3+.027*f);
  vec4 surge=noise3(iceWind);
  float drift=longitude+.197*(surge.r-.52)+.057*(surge.g-.27)-.37*d;
  float curl=ow(iceWind*2.39+vec3(0.,drift*.091,.164*surge.b));
  float channel=drift+.11*(curl-.52);
  float crest=og((channel+.332)/.247)+.937*og((channel-.843)/.176)+.381*og((channel+.762)/.124);
  float stream=ow(vec3(channel*2.67-.13*f,d*.613-.16*f,6.01)+.152*surge.b);
  float filament=ow(vec3(channel*8.8-.221*f,d*2.5-.396*f,3.47)+.121*stream);
  float branch=og((stream+.24*filament-.512)/.132);
  float chimney=smoothstep(-.061,.029,d)*exp(-max(d,0.)*3.7);
  float plume=chimney*(.111+crest)*(.31+filament)*smoothstep(.359,.82,curl+.41*stream);
  c+=vec3(.009,.692,1.146)*mist*(.276+crest);
  c+=vec3(.009,.473,.763)*plume*(.046+branch*.642+.521*filament*filament);
 }
 return c*strength;
}

vec3 orbit(vec2 u,float t){
 if(t>=55.30)return oside(u,t-55.30);
 vec4 track=oparam(t);
 float rad=track.y;
 vec2 center=vec2(.5*aspect+rad*track.z,track.x-rad);
 float a=smoothstep(39.2,41.1,t);
 center.x-=.081*a;
 center.x+=.027*smoothstep(41.6,44.,t);
 center.x-=.086*smoothstep(43.04,45.35,t)*(1.-smoothstep(45.91,48.18,t));
 center+=vec2(-.037,-.029)*smoothstep(44.,47.,t);
 center+=vec2(-.062,-.041)*smoothstep(47.,51.5,t);
 center+=vec2(-.243,.002)*smoothstep(51.,54.9,t);
 vec2 p=u*ofmt;
 vec2 pos=(p-center)/rad;
 float rho=length(pos);
 float edge=(rho-1.)*rad;
 vec2 anchor=vec2(.887-.39*smoothstep(36.2,38.6,t)-.263*smoothstep(38.5,40.,t),track.w);
 vec2 ax=(anchor-center)/rad;
 float zz=sqrt(max(.004,1.-oo(ax)));
 ax=mix(ax,vec2(-.52,-.26),smoothstep(39.,40.03,t)); zz=sqrt(max(.004,1.-oo(ax))); vec3 east=normalize(vec3(zz,0.,-ax.x));
 vec3 face=normalize(vec3(ax,zz));
 vec3 north=cross(face,east);
 mat3 basis=mat3(east,north,face);
 vec3 n=vec3(pos,sqrt(max(0.,1.-oo(pos))));
 vec3 world=transpose(basis)*n;
 vec3 c=vec3(.00071,.00118,.003);
 float farFade=smoothstep(36.8,40.48,t);
 vec2 lamp=orbSun(t);
 if(rho<=1.){
  c=oterrain(n,world,basis,t,rad);
  float cyan=(1.-smoothstep(32.93,34.49,t))*smoothstep(30.6,33.,t);
  c+=vec3(.52,.811,1.041)*cyan*1.53;
  c+=vec3(.006,.038,.071)*og((t-34.1)*1.21);
  float left=1.-smoothstep(.4,1.45,p.x);
  c+=vec3(.002,.038,.103)*left*og((t-37.)*.96);
  c+=vec3(.414,.215,.039)*(1.-left)*og((t-36.8)*.94)*smoothstep(.05,.9,p.y);
  float closeup=smoothstep(33.71,34.87,t)*(1.-smoothstep(37.61,39.05,t));
  float border=ow(world*6.475+1.14);
  float eastLight=smoothstep(.17,1.21,u.x+.45*u.y+.37*(border-.58));
  vec3 twilight=mix(vec3(.162,.721,1.036),vec3(1.79,1.302,.744),eastLight);
  c=mix(c,c*twilight,closeup);
  c+=closeup*vec3(.001,.012,.049)*(1.-eastLight);
  c+=closeup*vec3(.129,.081,.008)*sq(eastLight);
  c*=1.-.56*og((t-39.82)/.659)*(1.-smoothstep(.71,.97,rho));
 }else if(t>36.8){
  vec2 look=(u-vec2(.557,.463))*ofmt;
  float roll=smoothstep(40.,47.,t)*.71-smoothstep(47.,54.9,t)*.49;
  look=orot(roll)*look;
  vec2 travel=vec2(.49,-.09)*smoothstep(43.,53.,t);
  c=onebula(look-vec2(.18,.026)+travel,1.)*farFade;
 }
 if(t>33.9&&t<40.02){
  float h=max(0.,edge);
  vec2 v=normalize(pos+vec2(.0001,0.));
  float upper=smoothstep(-.6,.96,v.y);
  float haze=exp(-abs(edge)/(.019*rad+.008));
  vec3 plume=vec3(.001,.124,.244)*haze;
  vec3 f=vec3((u.x+t*.0066),h*2.13,t*.023);
  vec3 flow=noise3(f*.72).rgb;
  float fil=ow(f*3.05+.133*flow.b);
  plume+=vec3(.012,.253,.485)*smoothstep(.315,.943,flow.r+.34*fil)
         *exp(-h/(.049*rad+.044))*smoothstep(-.017,.023,edge);
  c+=plume*og((t-38.44)/1.24)*(.37+.63*upper)*(1.-smoothstep(39.63,40.02,t));
 }
 if(t>36.7){
  vec2 rimdir=normalize(pos+vec2(.0001));
  float lit=sat(.45+dot(rimdir,normalize((lamp-center/ofmt)*ofmt))*.58);
  float w=max(.00136,rad*.0118);
  float glow=exp(-abs(edge)/w);
  c+=vec3(.114,.634,1.26)*glow*lit;
  c+=vec3(.011,.133,.271)*exp(-abs(edge)/(w*4.37))*lit*lit;
  c+=vec3(.96,.613,.234)*exp(-abs(edge+.62*w)/(.41*w))*pow(lit,8.);
 }
 if(t<34.75){
  float f=1.-smoothstep(30.05,30.98,t);
  vec3 cloudbase=vec3(.85,1.66,1.86)*(.31+.71*ow(vec3(u*1.61,t*.153)));
  c=mix(c,cloudbase,f);
  c+=oarc(u,t,edge);
 }
 if(t<40.06){vec3 jets=opillars(c,p,center,basis,rad,t); c+=jets;}
 if(t>38.38&&t<41.38)c+=owakes(pos,t,rad);
 if(t>39.2){
  float through=smoothstep(.62,1.28,length((lamp*ofmt-center)/rad));
  float eclipse=mix(through,through*.24,smoothstep(-.0001,.0001,-edge));
  c+=osolar((u-lamp)*ofmt,smoothstep(39.28,40.,t)*eclipse);
 }
 return max(c,vec3(0.));
}


