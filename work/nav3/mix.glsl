in vec2 uv;
out vec4 O;
uniform sampler2D objects,plume,zmap;
uniform float weight;
uniform vec3 head1,head2;
uniform sampler2D pathLit;
uniform int withPT;
vec3 transport(vec2 p,vec3 src,float alpha){
 if(withPT==0||alpha<.05)return src;
 vec4 a=textureLod(pathLit,p,0.);
 if(a.a<.02)return src;
 vec3 pt=max(a.rgb,vec3(0.))/max(.11,a.a);
 vec3 gain=(scene==0?vec3(1.39,1.47,1.59):scene==1?vec3(1.04,.82,.903):vec3(1.421,1.77,1.69));
 pt*=gain;
 vec3 fine=src/max(alpha,.15);
 vec3 rgb=min(pt,vec3(.072)+fine*3.5);
 vec3 luma=vec3(.2126,.7152,.0722);
 float x=dot(fine,luma),y=dot(rgb,luma);
 float ratio=(y+.036)/(x+.036);
 float edge=1.-smoothstep(.46,1.29,abs(log(max(.002,ratio))));
 if(scene==3) {
    // Keep sharp Fresnel reflections and borrow secondary illumination from Cycles.
    vec3 relay=min(pt, .213+fine*4.6);
    float k=clamp((dot(relay,luma)+.009)/(x+.009),.14,3.);
    vec3 blend=mix(fine*pow(k,.314),relay,.411);
    float ptWeight=(1.-smoothstep(.49,2.31,x))*.782;
    return mix(src,blend*alpha,alpha*sat(a.a)*ptWeight);
 }
 vec3 lit=mix(fine*clamp(ratio,.53,1.6),rgb,.73);
 float k=scene==0?.38:scene==1?.59:.57;
 float mask=alpha*a.a*(.34+.66*edge)*(1.-.81*smoothstep(2.,7.,x));
 return mix(src,lit*alpha,k*mask);
}
vec3 lampglow(vec2 st,vec3 pos){
 vec3 v=pos-cam;
 float d=length(v);vec2 lamp=project(v);
 vec2 p=(st-lamp)*vec2(aspect,1.);
 float facing=sat(-v.x/d+.11);
 float width=.014+1.1/(d+3.);
 float halo=exp(-length(p)/width)*.78+exp(-dot(p,p)/sq(width*.38))*3.;
 halo+=exp(-abs(p.x)*5.-abs(p.y)*162.)*1.4;
 return vec3(1.,.87,.58)*halo*facing*min(4.9,28./d)*smoothstep(.1,.3,dot(v/d,-rot[2]));
}
vec3 barrier(vec2 st){
 float t=T-24.;
 vec3 p=vec3(st*vec2(1.29,.82)+vec2(t*.03,-t*.21),t*.119);
 vec4 a=noise3(p*.48);vec4 b=noise3(p+a.xyz*.1);
 float d=.54*a.r+.31*b.r+.15*a.b;
 return mix(vec3(.046,.315,.473),vec3(2.11,3.61,3.64),smoothstep(-.03,1.09,d+.19*(st.y-.52)+.195*(T-24.43)));
}
float cavity(vec2 st,float dist){
 float a=0.;
 float farFade=(1.-smoothstep(160.,684.,dist));
 float jitter=rnd(gl_FragCoord.xy);
 for(int i=0;i<12;i++){
  float k=(float(i)+jitter)*.0833;
  float th=float(i)*2.39996+jitter;
  vec2 d=vec2(cos(th)/aspect,sin(th))*(.0013+.017*k*k);
  float z=.12/max(.000006,1.-textureLod(zmap,st+d,0.).r*.999994);
  float delta=dist-z;
  float size=dist*length(d)*fov*3.;
  a+=smoothstep(.13,.97,delta/size)*(1.-smoothstep(size*1.5,size*5.+.31,delta));
 }
 return 1.-a*.075*farFade;
}
float flurries(vec2 p,float t,float z){
 float f=0.;
 for(int i=0;i<4;i++){
  float r=float(i);
  vec2 v=p*vec2(aspect,1.)*(41.+8.*r);
  v+=vec2(.26*t*t+t*(1.22+r*.54),t*(2.71+r*1.11));
  vec2 id=floor(v);float fi=hash(id+78.6*r);
  vec2 offset=vec2(hash(id+18.11),hash(id+3.19))*.76+.12;
  vec2 c=(fract(v)-offset);
  c.x-=.38*c.y;
  f+=exp(-dot(c,c*vec2(1772.,392.)))*smoothstep(.92,1.,fi)*smoothstep(1.,6.+r*3.,z);
 }
 return f;
}
void main(){
 vec3 color=vec3(0.);
 vec3 D=ray(uv);
 if(scene<2){
  vec2 p=uv;
  if(scene==1){
   vec4 warp=noise3(vec3(uv*vec2(1.73,.71),actual*.39));
   vec3 warp2=noise3(vec3(uv*3.11-vec2(0.,actual*.33),warp.r)).rgb;
   p+=vec2(.00269,.00121)*(warp.rb-.5+.35*(warp2.bg-.5))*smoothstep(25.7,27.6,actual)*(1.-smoothstep(41.,41.55,actual));
  }
  vec4 g=texture(objects,p);g.rgb=transport(p,g.rgb,g.a);vec4 vol=texture(plume,p);
  float dist=.12/max(.000006,1.-texture(zmap,uv).r*.999994)/dot(D,-rot[2]);
  if(scene==0){
   float a=sat(dot(D,L));
   vec3 skyColor=mix(vec3(.29,.89,1.34),vec3(4.3,5.49,5.32),pow(a,3.));
   skyColor+=vec3(1.8,2.45,2.72)*exp(-pow(abs(D.z)*2.5,2.));
   vec3 c=g.rgb*cavity(uv,dist*dot(D,-rot[2]))+(1.-g.a)*skyColor;
   float fog=1.-exp(-min(dist,2500.)*mix(.00115,.00092,smoothstep(3.,10.,T)));
   color=mix(c,mix(vec3(.086,.255,.43),skyColor,smoothstep(.018,.73,fog)),fog*.85)*vol.a+vol.rgb;
   vec3 veil=vec3(.042,.17,.227)*exp(-sq((uv.x+.154*uv.y-.18)/.44));
   color+=veil*(.67+.36*noise3(vec3(uv*.61,.07*T)).x)*(.32+.61*exp(-sq((T-1.)/2.5)));
   color+=vec3(.77,1.24,1.67)*flurries(uv,T,dist)*(.3+.64*exp(-T*.25));
   if(T<6.)color+=(lampglow(uv,head1)+lampglow(uv,head2))*(1.-smoothstep(3.,5.,T));
   color=mineFX(uv,D,dist,color);
   if(T>21.)color=mix(color,barrier(uv),smoothstep(21.75,23.87,T+.43*(noise3(vec3(uv*.54,T*.05)).r-.5)));
  }else{
   vec3 c=g.rgb+(1.-g.a)*vec3(.78,1.41,2.3);
   color=(c*vol.a+vol.rgb)*vec3(.72,.53,.63);
   vec2 path0=(uv-vec2(.5,.39))*vec2(aspect,1.);
   float heat=sat(1.-dot(path0,path0)*1.97)*sat(uv.y*1.6);
   vec3 hot=noise3(vec3(uv.x*1.63,uv.y*.18-2.29*actual,actual*.46)).rgb;
   float filaments=hot.z*.72+.22*hot.g;
   color+=vec3(1.37,.271,.193)*heat*mix(.115,1.,smoothstep(35.,39.,actual))*vol.a*max(0.,(hot.x+filaments*.25-.22))*(.67+.3*hot.z);
   float a=noise3(vec3(uv*vec2(1.21,.83),.34*T)).r;
   float b=noise3(vec3(uv*.46,T*.25)).r;
   color=mix(barrier(uv),color,smoothstep(25.23,26.53,actual+.44*a+.64*(b-.5)-.38*length(uv-.5)));
   float flare=smoothstep(29.12,29.69,T);
   float path=abs(uv.x-.5)*2.;
   color+=flare*vec3(7.5,5.,3.66)*(.71+.61*b)*exp(-sq(path/.84));
   float cap=smoothstep(29.24,29.76,T);
   vec3 c2=barrier(uv)*.9+vec3(.76,1.32,1.48)*1.36*(.29+a);
   float w=mix(.297,.111,smoothstep(29.55,30.6,T));
   c2+=vec3(14.,26.,32.)*(.86+.15*b)*exp(-pow(abs((uv.x-.5)/w),3.42));
   color=mix(color,c2,cap);
   if(T>=30.02)color=mix(color,orbit(uv,T),smoothstep(30.02,30.56,T));
  }
 }else{
  color=orbit(uv,T);
  if(scene==3){
   vec4 g=texture(objects,uv);
   g.rgb=transport(uv,g.rgb,g.a);
   vec2 ls=orbSun(T);
   float cover=0.;
   for(int i=0;i<9;i++){
    float f=float(i);cover+=texture(objects,ls+.007*vec2(.5625*cos(f*2.4),sin(f*2.4))*sqrt(f/9.)).a/9.;
   }
   vec2 loc=(uv-ls)*vec2(aspect,1.);
   color*=1.-cover*.96*exp(-dot(loc,loc)*25.);
   float eyeZ=.12/max(.000006,1.-texture(zmap,uv).r*.999994);
   float nearAo=cavity(uv,eyeZ);
   g.rgb*=mix(vec3(1.),vec3(1.,1.048,.944),smoothstep(43.15,44.03,T));
   g.rgb*=mix(1.,nearAo,.842);
   g.rgb*=mix(vec3(.61,.71,.79),vec3(1.47,1.54,1.67),smoothstep(.052,.464,dot(g.rgb,vec3(.2126,.7152,.0722))));
   color=color*(1.-g.a)+g.rgb;
   color+=vec3(1.,.87,.34)*exp(-abs(loc.x)*5.-abs(loc.y)*354.)*(1.-cover)*.55;
   color+=vec3(.88,.87,.33)*exp(-length(loc)*13.)*(1.-cover)*.22;
   float b=exp(-sq((T-43.45)/.16))*smoothstep(43.15,43.38,T);
   color+=vec3(.08,.5,1.)*b*.67*exp(-sq((uv.x-.046)/.125)-sq((uv.y-.55)/.21));
  }
 }
 O=vec4(max(color,vec3(0.))*weight,weight);
}
