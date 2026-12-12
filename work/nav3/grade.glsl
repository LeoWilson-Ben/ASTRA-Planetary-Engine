in vec2 uv;
out vec4 O;
uniform int titles;uniform int withPlate;uniform sampler2D sourcePlate;
uniform sampler2D film,legend;
void main(){
 vec2 q=uv*2.-1.;
 vec3 c=textureLod(film,uv,0.).rgb;
 vec2 ab=q*dot(q,q)*.000131;
 c.r=textureLod(film,uv+ab,0.).r;c.b=textureLod(film,uv-ab,0.).b;
 vec3 haze=vec3(0.);
 for(int i=0;i<6;i++){
 float l=1.8+float(i)+log2(res.y/1720.);
 vec3 m=textureLod(film,uv,max(l,.7)).rgb;
 haze+=min(vec3(13.),max(vec3(0.),m-(scene==3?.18:.83)))*mix(.068,.018,float(i)/5.);
 }
 c+=haze*(scene==3?.94:scene==1?.37:.44);
 c*=1.-.122*dot(q,q);
 vec3 y=pow(clamp(c/(1.+c),0.,1.),vec3(.454545));
 if(scene==0){
  vec3 original=y;
  y=clamp((y-.34)*1.172+.327,0.,1.);
  y*=vec3(.959,1.059,1.033);
  y=mix(y,original,smoothstep(22.4,24.,T));
 }
 if(scene==1)y=mix(y,(y-.38)*1.085+.38,smoothstep(25.,26.7,T)*(1.-smoothstep(29.,30.,T)));
 if(scene==3)y=mix(y,clamp((y-.18)*1.135+.166,0.,1.),smoothstep(43.15,43.8,T));
 if(scene==3&&T>49.22&&titles==1){
  vec2 tx=(uv-vec2(.011,.289))*vec2(1.86,-6.75);
  if(all(greaterThanEqual(tx,vec2(0.)))&&all(lessThan(tx,vec2(1.)))){
   vec4 title=texture(legend,tx);
   float a=smoothstep(49.22,49.47,T);
   y=mix(y,title.rgb,a*title.a);
  }
 }
 if(withPlate==1){
  vec3 ref=textureLod(sourcePlate,uv,0.).rgb;
  vec3 blur=vec3(0.);
  vec2 texel=vec2(1./1280.,1./720.);
  for(int i=0;i<8;i++){
   float phi=float(i)*.78539816;
   blur+=textureLod(sourcePlate,uv+texel*vec2(cos(phi),sin(phi))*1.39,0.).rgb*.125;
  }
  vec3 detail=y-pow(max(vec3(0.),textureLod(film,uv,3.57).rgb)/(1.+textureLod(film,uv,3.57).rgb),vec3(.4545));
  float small=1.-smoothstep(.18,.41,abs(y.g-ref.g));
  y=ref+.29*(ref-blur)+small*(.16*(y-ref)+.51*detail);
 }
 float grain=hash(gl_FragCoord.xy+fract(actual*1.75213)*371.);
 y+=(grain-.5)*.015*(.53+.47*smoothstep(.01,.3,y.g));
 O=vec4(clamp(y,0.,1.),1.);
}
