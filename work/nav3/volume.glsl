in vec2 uv;
out vec4 O;
uniform sampler2D zmap;
float density(vec3 p){
 float r=length(p.xy);
 vec3 adv=p+vec3(1.9*(actual-12.),.5*(actual-12.),-(actual-40.)*7.);
 vec4 n=noise3(adv*.00225);
 vec4 n2=noise3(adv*.0093+n.xyz*.096);
 float d=n.x+.43*(n2.x-.5)+.21*(n2.b-.45);
 float a=atan(p.y,p.x);
 float cell=sin(9.*a+1.41*n.x)+.61*cos(17.*a+2.15*n2.g);
 float puff=8.*cell+4.*n.b;
 float bulge=exp(-sq((r-112.)/22.));
 float z=abs(p.z-2.-.69*puff-11.*n2.z)*.014;
 float ring=length(vec2((r-101.-6.*cell)*.051,(p.z-10.-puff)*.063));
 float edge=smoothstep(79.,109.,r+16.*(n.b-.5)+7.2*cell+5.*sin(a*5.));
 float detail=noise3(adv*.037+n2.x*.124).z;
 float fb=d+.243*(detail-.5);
 float banks=fb-.615+edge*.47-.7*(1.-edge)-z*.67;
 float shape=fb+.34*(n2.b-.5)-.28*ring-.172;
 float cut= .28*smoothstep(.33,1.,-p.y/99.)*smoothstep(12.,31.,p.z);
 float ring2=length(vec2((r-86.+cell*4.)*.066,(p.z-23.-puff*.72)*.056));
 float front=fb-.23-.39*ring2-.6*smoothstep(-50.,-16.,p.y);
 return max(max(shape-.199,banks)-cut,front)*2.86;
}
vec4 crucible(vec3 D,float dist,float j){
 vec3 rgb=vec3(0.);float tr=1.;
 float entry=max(0.,(cam.z-157.)/max(.034,-D.z));float exitZ=min(dist,(cam.z+59.)/max(.034,-D.z));
 exitZ=min(exitZ,235.);
 float dl=max(0.,exitZ-entry)/116.;
 for(int k=0;k<116;k++){
   if(tr<.008)break;
   float z=entry+(float(k)+j)*dl;
   vec3 p=cam+D*z;
   float r=length(p.xy);
   if(r>51.&&p.z<84.){
    float clear=mix(smoothstep(14.,64.,z)*.51,1.,smoothstep(35.9,38.95,actual));
    float den=density(p)*clear;
    if(den>0.){
     float depth=max(0.,density(p+L*8.))*.9+max(0.,density(p+L*19.))*.74+max(0.,density(p+L*31.))*.42;
     float light=exp(-3.82*depth);
     float slope=clamp(den*.8-density(p+L*3.5),-.3,.3);
     float sun=sat(.58+.41*dot(D,L));
     float a=1.-exp(-dl*den*.39);
     vec3 c=mix(vec3(.006,.031,.085),vec3(.109,.255,.57),sat(.54+p.z*.015-.45*den));
     vec3 hotDir=normalize(vec3(-p.xy,49.-p.z));
     float back=max(0.,density(p+hotDir*3.47))+.62*max(0.,density(p+hotDir*7.47))+.41*max(0.,density(p+hotDir*14.));
     c+=vec3(1.69,2.77,4.31)*max(0.,light+.28*slope)*(.64+sun);
     c+=vec3(4.72,1.88,.79)*exp(-.072*abs(r-77.)-.72*depth-.012*abs(p.z))*sat(1.-den*.7);
     c*=.094+.64*smoothstep(-135.,106.,p.y);
     c*=mix(vec3(.15,.37,.68),vec3(1.,1.,1.),sat(.38+light+max(0.,p.z)*.011));
     c+=vec3(.028,.199,.41)*smoothstep(-5.,64.,p.z);
     c+=vec3(.001,.025,.058)+vec3(.38,.91,2.15)*exp(-3.88*back)*(.63+.48*light);
     c+=vec3(.001,.204,.235)*sat(-p.y*.01)*sat(.7-p.z*.021);
     float backlight=smoothstep(36.39,38.82,actual);
     c*=mix(vec3(1.),vec3(.61,.938,1.069),backlight);
     c+=backlight*vec3(.117,.311,.437)*(.36+1.26*light)*sat(1.-back);
     rgb+=tr*a*c;tr*=1.-a;
    }
   }
   if(r<101.&&p.z>-38.){
    float h=max(0.,p.z+24.);
    float tau=actual-38.;
    vec3 co=vec3(p.xy*.015,(p.z*.004-tau*.55));
    float n=noise3(co).r;float b=noise3(co*2.31+n*.032).z;
    float rim=r+3.*n+h*.071;
    float theta=atan(p.y,p.x);
    float star=pow(sat(.5+.5*cos((theta-radians(68.))*7.)),20.);
    float rimFire=exp(-sq((rim-91.)/3.8));
    float veil=exp(-sq((rim-76.)/16.8));
    float high=pow(sat(n*.58+b*.74),4.);
    float line=pow(sat(sin(theta*197.+n*1.2)*.35+.56),3.);
    float flame=(1.8*rimFire+.22*veil+.042*star)*(.13+high*2.56+.56*line);
    float bands=pow(sat(sin(64.*theta+.3*n)*.42+.55),7.);
    float lanes=pow(sat(sin(theta*39.+2.*n+.007*h)*.53+.47),3.);
    flame+=.27*star*high+.35*lanes*high*veil+bands*.26*veil+.006*pow(n+.2,4.)*smoothstep(22.,45.,r);
    flame*=exp(-h*.009)*(1.3+.3*sin(9.*actual+n*3.));
    vec3 col=mix(vec3(9.0,.126,.29),vec3(16.,4.3,1.79),sat(high*.95+line*.55+rimFire*.18));
    float finger=max(0.,cos(theta*4.0-.65))*.6+max(0.,sin(theta*7.0+.45))*.56;
    flame+=.41*exp(-sq((r-57.)/22.))*finger*(.5+2.*high)*smoothstep(5.,32.,p.z);
    flame*=smoothstep(-68.,23.,p.y)*smoothstep(14.,49.,z);
    flame*=1.-.83*smoothstep(35.82,38.41,actual)*smoothstep(5.,62.,p.z);
    float fac=1.-exp(-.015*dl*flame);
    float jet=abs(sin(theta*5.+.37+.28*n));
    fac+=.017*dl*(1.-.89*smoothstep(36.25,38.93,actual)*smoothstep(12.,65.,p.z))*exp(-sq((r-52.)/11.))*exp(-sq(jet/.35))*(.61+1.86*b)*smoothstep(-42.,28.,p.y)*smoothstep(32.,60.,z);
    float close=(1.-smoothstep(35.47,38.21,actual));
    float jets=exp(-sq((r-90.)/2.3))+.194*exp(-sq((r-18.)/1.7));
    fac+=close*jets*.035*dl*(.09+line+2.34*high)*smoothstep(1.,6.,z);
    float sparks=pow(sat(.6*noise3(vec3(p.xy*.47,(p.z-tau*131.)*.04)).b+.43*b),16.);
    col+=vec3(87.,49.,14.)*sparks;
    rgb+=tr*col*fac;tr*=1.-fac*.49;
    if(actual>35.17 && r>23. && r<88. && p.z>-24.){
      float thrust=smoothstep(35.17,38.96,actual);
      float rr=r+.22*p.z+3.6*(b-.5);
      float PH=theta-1.1868+.052*(n-.5)+.008*(b-.5);
      float arc=sin(PH*3.5);
      float curtain=exp(-sq(arc/.344))*exp(-sq((rr-54.)/18.));
      float filament=pow(sat(.5+.5*cos(171.*theta+.63*n+.34*b)),5.);
      float lift=exp(-sq((p.z-17.)/79.));
      float winds=noise3(vec3(p.x*.042,p.y*.042,p.z*.008-.921*actual)).g;
      float lightSector=smoothstep(-38.,17.,p.y)*(.92+.12*cos(5.*theta+actual));
      float fall=mix(.66,1.,smoothstep(.09,.83,sin(3.*theta-2.83)));
      float gate=lightSector*thrust*lift*fall*smoothstep(8.,36.,z);
      float plume=gate*curtain*(.26+.37*n+.78*sq(winds)+.51*filament);
      vec3 fuel=mix(vec3(6.53,.36,1.63),vec3(12.31,6.37,1.83),sat(.31+.52*winds+.26*filament));
      rgb+=tr*fuel*plume*dl*.074;
      tr*=exp(-.012*dl*plume);
    }
    if(r<19. && p.z<35. && actual>30.32){
      float load=precursor(actual);
      float heat=load*(.72+.34*b+.16*n);
      float dz=p.z+33.;
      vec3 wind=vec3(p.xy*.081,dz*.019-actual*.69);
      vec4 flame1=noise3(wind+.063*n);
      vec4 flame2=noise3(wind*2.84+.079*flame1.b);
      float rr=r+.78*(flame1.r-.5)+.31*(flame2.b-.5);
      float core=exp(-sq(rr/(1.61+1.11*heat)))*exp(-sq(dz/(7.6+9.4*heat)));
      float front0=dz-(actual-32.37)*42.;
      float front1=dz-(actual-33.54)*45.;
      float front2=dz-(actual-34.57)*37.;
      float front=exp(-sq(front0/4.8))+exp(-sq(front1/4.2))+exp(-sq(front2/5.7));
      float density=.63*flame1.r+.55*flame2.z+.19*n;
      float shock=exp(-sq((rr-4.21-.21*dz)/1.1));
      float curtain=exp(-sq((rr-4.17-.065*dz)/2.61))*exp(-sq(dz/19.81));
      float filament=pow(sat(.52+.49*cos(29.*theta+flame2.g*2.82-.185*dz+actual*2.7)),7.);
      float column=curtain*(.091*density*density+.533*filament*smoothstep(.43,.919,density));
      float wave=(.46+filament)*shock*front*(.17+1.09*density)*exp(-sq(dz/29.));
      float strand=pow(sat(1.-abs(density-.75)*4.6),2.);
      float ignition=core*(.34+1.08*density)+column*(.22+strand*1.64)+.81*wave;
      float haze=exp(-sq(rr/9.7)-sq(dz/14.65));
      vec3 src=vec3(1.31,7.41,15.32)*ignition+vec3(7.11,4.91,2.51)*core*heat;
      src+=vec3(.081,.274,.73)*haze*(.52+.48*density);
      src=mix(src,src*vec3(3.42,.95,.61),smoothstep(35.1,39.72,actual));
      rgb+=tr*src*heat*dl*.138;
      tr*=exp(-dl*heat*.087*ignition);
    }
   }
 }
 return vec4(rgb,tr);
}
vec4 drift(vec3 D,float dist,float j){
 vec3 rgb=vec3(0.);float tr=1.;
 float start=19.;
 float total=min(dist,mix(88.,330.,smoothstep(4.,13.,T)));
 float dt=total/32.;
 for(int k=0;k<32;k++){
  vec3 p=cam+D*(float(k)+j)*dt;
  if(p.z>80.&&T<16.)continue;
  float dx=16.*T-p.x;
  float wind=mod(p.y+7.,14.)-7.;
  float wake=exp(-sq(wind*.207)-.037*abs(dx-13.)-.67*abs(p.z-1.))*(1.-smoothstep(7.,11.,T));
  float low=exp(-.21*abs(p.z-1.));
  vec3 q=p+vec3(-T*4.1,-T*.8,-T*.29);
  vec4 n=noise3(q*.0093);float m=noise3(q*.044+n.g*.163).r;
  float field=smoothstep(.37,.85,n.r+.39*(m-.47));
  float mist=low*(.001+.007*field);
  mist+=  .133*wake*(.27+m+field);
  float cool=smoothstep(7.5,10.2,T);
  mist+=cool*.0034*field*field;
  mist+=.015*smoothstep(20.6,23.4,T)*field;
  float drill=0.;
  if(T>8.5&&T<21.){
   vec3 so=vec3(.038,.034,.043);vec3 pp=p+vec3(n.r-.5,m-.5,field-.4)*15.;
   drill=exp(-dot((pp-vec3(117,-809,171))*so,(pp-vec3(117,-809,171))*so));
   vec3 b=so*(pp-vec3(41,-292,94));
   vec3 e=so*(pp-vec3(184,-452,127));
   vec3 f=so*(pp-vec3(-8,-587,169));
   drill+=exp(-dot(b,b))+exp(-dot(e,e))+exp(-dot(f,f));
   float contact=drill*(.019+.388*field*field+.099*m);
   mist+=contact;
  }
  float powder=exp(-sq((abs(p.y)-3.16)*.69)-sq((p.z-1.)*.739)-sq((dx-9.)/17.))*(1.-smoothstep(5.4,8.6,T));
  mist+=.52*powder*(.1+m*field*2.);
  float crossSnow=exp(-sq((p.y+10.91)*.23)-sq((p.z-1.)*.66)-sq((p.x-158.6+25.1*T-12.)/23.));
  mist+=.18*crossSnow*(.17+m*field);
  float a=1.-exp(-dt*mist);
  vec3 c=mix(vec3(.014,.155,.23),vec3(.32,.82,1.14),.16+.16*field+.24*cool);
  c+=vec3(.022,.27,.74)*wake;
  c+=vec3(.36,.58,.69)*(powder+crossSnow*.61)*m;
  c=mix(c,vec3(.025,.087,.152)+vec3(.18,.28,.42)*n.b,sat(drill*2.18));
  rgb+=tr*a*c;tr*=1.-a;
 }
 return vec4(rgb,tr);
}
void main(){
 vec3 d=ray(uv);float v=textureLod(zmap,uv,0.).r;
 float dist=.12/max(.000006,1.-v*.999994)/dot(d,-rot[2]);
 float j=rnd(gl_FragCoord.xy+shift*res*176.);
 O=scene==1?crucible(d,dist,j):drift(d,dist,j);
}
