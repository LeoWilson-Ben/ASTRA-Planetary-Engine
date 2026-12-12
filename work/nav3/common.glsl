uniform float H,T,fov,ignite;
uniform vec3 cam,L;
uniform vec2 shift,res;
uniform mat3 rot,solar;
uniform sampler3D weather;
const float aspect=1.7777777778;
const float PI=3.14159265;
const vec3 warm=vec3(1.0,.713,.394);
const vec3 ice=vec3(.39,.67,1.);
float sat(float a){return clamp(a,0.,1.);}
float sq(float a){return a*a;}
float hash(vec2 p){
 vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);
}
vec3 ray(vec2 tex){return normalize(rot*vec3((tex*2.-1.-shift)*vec2(aspect,1.)*fov,-1.));}
vec2 project(vec3 p){vec3 v=transpose(rot)*p;return (shift-v.xy/v.z/vec2(aspect,1.)/fov)*.5+.5;}
float rnd(vec2 p){return fract(52.982*fract(dot(p,vec2(.06711056,.00583715))));}
vec4 noise3(vec3 p){return textureLod(weather,p,0.);}
vec3 sunlight(){return mix(warm,vec3(1.,.966,.902),smoothstep(7000.,44000.,H));}
float precursor(float t){
 float first=smoothstep(30.32,32.56,t)*(.14+.86*exp(-sq((t-32.71)/.487)));
 float surge=exp(-sq((t-33.76)/.327))*.74+exp(-sq((t-34.92)/.511))*.59;
 return (first+surge+.91*smoothstep(38.57,41.26,t))*(1.-smoothstep(41.15,41.85,t));
}
float rangeFromDepth(float d){return .5/(1.-d*.999975);}
float air(){return exp(-H/9900.);}
vec3 mist(vec3 dir){
 float mu=sat(dot(dir,L));
 return mix(vec3(.324,.488,.663),vec3(.92,.831,.682),pow(mu,5.))+.42*warm*pow(mu,17.);
}
vec3 sky(vec3 dir){
 float mu=sat(dot(dir,L));
 float k=sat(dir.z+.00001);
 vec3 blue=mix(vec3(.105,.307,.606),vec3(.023,.119,.31),sqrt(k));
 vec3 h=mix(blue,mist(dir),exp(-k*5.6));
 float glow=.0028/pow(1.003-mu,1.15);
 return (h+warm*glow+vec3(.15,.21,.28)*pow(mu,4.))*air();
}

