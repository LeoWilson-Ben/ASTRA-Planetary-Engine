"""Analytic world-space incandescent spray, ion filaments and drifting ice.

Draw into an active floating-point colour target after the opaque depth pass.
Set Sparks.weight to the subframe's exposure if drawing into an accumulator.
Renders are random-access. No buffers of simulated particles or frame history.
"""
import moderngl as gl
import numpy as np


VERT = r"""#version 450
uniform vec3 cam;
uniform mat3 rot;
uniform vec2 shift,res;
uniform float time,fov,weight;
uniform int scene;
out vec2 xy;
flat out vec4 line;
flat out vec3 radiance;
flat out float kind;

const float TAU=6.28318530718;
const float ZERO=1.18682389136; // First feed at 68 degrees, reactor.py
float sq(float x){return x*x;}
float sat(float x){return clamp(x,0.,1.);}
vec2 axis(float a){return vec2(cos(a),sin(a));}
vec2 turn(vec2 v){return vec2(-v.y,v.x);}

// PCG hash. Stable across views, projection jitter and temporal samples.
vec3 hash3(uint i){
    uvec3 v=uvec3(i,i^0x7464a1efu,i+0x5e1cc21du);
    v=v*1664525u+1013904223u;
    v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;
    v^=v>>16u;
    v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;
    return vec3(v>>8u)*(1./16777216.);
}

// A tapered, round-ended stroke between two actual points in space.
// Rasterize across both ends to preserve subpixel coverage during motion.
void streak(vec3 tail,vec3 head,vec3 rgb,float radius,float type){
    vec3 a=(tail-cam)*rot,b=(head-cam)*rot;
    float d=-b.z;
    if(d<.8 || -a.z<.6 || max(max(rgb.x,rgb.y),rgb.z)<.003)return;
    float lens=.5*res.y/fov;
    vec2 p=-a.xy*(lens/a.z),q=b.xy*(lens/d);
    vec2 delta=q-p;
    float len=length(delta);
    vec2 tangent=len>.0001?delta/len:vec2(0.,1.);
    float limit=(type==2.? .006 : type==1.? .098 : .053)*res.y;
    float l=min(len,limit);
    float size=radius*lens/d;
    float w=min(size,max(1.,res.y*(type==2.? .00099:.00182)));
    float sigma=sqrt(sq(w)+.27);
    float coverage=min(1.,size/sigma);
    float atten=smoothstep(1.1,4.1,d)*sqrt(min(1.,limit/max(.01,len)));
    if(type==2.)atten*=coverage;
    if(type!=1.)atten*=mix(.38,1.,smoothstep(3.,12.,d));
    if(type!=2.)atten*=1.-.72*smoothstep(164.,320.,d);
    vec2 corner=vec2(gl_VertexID&1,gl_VertexID>>1);
    float pad=(type==2.? 3.3 : 4.3)*sigma;
    xy=vec2(mix(-pad,l+pad,corner.x),mix(-pad,pad,corner.y));
    line=vec4(l,sigma,mix(d,-a.z,l/max(.0001,len)),d);
    kind=type;
    radiance=rgb*(coverage*atten*weight);
    vec2 pix=q+tangent*(xy.x-l)+turn(tangent)*xy.y;
    gl_Position=vec4(2.*pix/res+shift,0.,1.);
}

void crystal(uint id){
    // A loose, inertial field concentrated near the station's cold spine.
    // Angular facets catch the sun for a moment during a slow tumble.
    vec3 s=hash3(id+38671u),r=hash3(id+91001u),v=hash3(id+63001u);
    float t=time-46.;
    float z=mix(-366.,218.,s.z);
    vec2 pos=axis(TAU*s.x)*(6.+pow(s.y,1.2)*87.);
    vec3 vel=(v-.5)*vec3(.78,.78,.43);
    vec3 p=vec3(pos,z)+t*vel;
    float d=length(cam-p);
    float visibility=smoothstep(43.15,43.55,time)*(1.-smoothstep(49.23,51.9,time));
    visibility*=smoothstep(6.,14.,d)*(1.-smoothstep(64.,154.,d));
    float tilt=sin(TAU*r.y+(1.1+1.7*v.y)*t+.46*dot(normalize(cam-p),v));
    float spec=exp(-47.*sq(tilt))*(.25+2.8*sq(r.z));
    float size=.008+.034*sq(r.x);
    vec3 c=mix(vec3(.43,.69,1.),vec3(1.,.94,.8),v.x*v.x);
    streak(p-vel*.032,p,c*(.096+.16*r.x+spec)*visibility,size,2.);
}

// Discrete discharges anchored to the fourteen injector separators. Adjacent
// segments evaluate the same continuous, multi-frequency displacement field.
vec3 coronaPoint(vec2 n,float start,float x,float scale,float phase,float age){
    float t=phase+age*2.1;
    vec2 warp=vec2(sin(7.*x+t),cos(6.*x-t))*.21+
              vec2(sin(20.*x-1.3*t),cos(24.*x+t))*.073+
              vec2(cos(43.*x+t),sin(49.*x-2.*t))*.037;
    vec2 p=vec2(start-3.1*x+1.42*x*x,3.*x+.41*sin(8.*x+t));
    p+=warp*(.3+x)*scale;
    return vec3(n*p.x+turn(n)*p.y,-17.2+x*scale+age*3.9);
}
void corona(uint id,float fire){
    uint group=id/22u;
    float step0=float(id%22u)/22.;
    vec3 s=hash3(group+10073u);
    float cycle=(time-24.)*(2.+1.6*s.y)+s.z;
    float age=fract(cycle);
    vec3 rnd=hash3(group+581u*uint(floor(cycle)));
    float live=smoothstep(.04,.22,age)*(1.-smoothstep(.36,.69,age));
    live*=smoothstep(.44,.99,rnd.x)*(.57+.43*sq(sin(time*39.+s.y*68.)));
    if(live<.001)return;
    vec2 n=axis(ZERO+TAU/14.*float(group%14u)+.173+.035*s.x);
    float start=15.66+.58*rnd.y;
    float scale=2.7+3.63*rnd.y+age*2.2;
    float phi=rnd.z*TAU;
    vec3 a=coronaPoint(n,start,step0,scale,phi,age);
    vec3 b=coronaPoint(n,start,step0+1./22.,scale,phi,age);
    vec3 c=vec3(1.28,4.55,9.86)*live*fire*(1.-step0*.79);
    streak(a,b,c,.039-.021*step0,1.);
}

// Parametric packet motion in a local radial / tangential basis.
vec3 flow(float u,vec3 origin,vec3 launch,vec3 oscillation,float phase,float lift){
    float d=u*(1.-.38*u);
    vec3 pos=origin+launch*vec3(d,d,u)+vec3(0.,0.,lift*u*u);
    pos.xy+=u*oscillation.xy*vec2(sin(phase+u*6.12),cos(u*6.8-phase));
    pos.y+=u*u*oscillation.z;
    return pos;
}
void spray(uint id,float fire){
    // Six main families, each packet sharing an origin, clock and launch
    // direction. Variations within the packet produce splitting embers.
    uint group=id/8u;
    vec3 root=hash3(group+7463u);
    vec3 lane=hash3(group+37689u);
    vec3 seed=hash3(id+92821u);
    uint band=group%32u;
    bool rim=band<12u,arm=band>=12u&&band<20u;
    bool hot=band>=20u&&band<25u;
    bool pillar=band>=25u&&band<29u;
    bool ion=band>=29u;
    float a=TAU*root.x;
    float spread=1.;
    float period=(.72+.68*lane.z)*(pillar?1.16:hot?.81:ion?.85:1.);
    float x=(time-24.)/period+root.z+.19*(seed.y-.5);
    float age=fract(x);
    vec3 bunch=hash3(group+97333u*uint(floor(x)+2.));
    vec3 r=hash3(id+78199u*uint(floor(x)+1.));
    vec3 v=hash3(id+22921u*uint(floor(x)+1.));
    float h=sat(age/(.6+.38*v.z));
    float power=smoothstep(.0,.072,h)*(1.-smoothstep(.49,1.,h));
    power*=.071+.93*sq(bunch.z);
    if(power<.008)return;
    float e=2.*bunch.x-1.;
    float f=2.*bunch.y-1.;
    float radial=0.,tangential=0.,z=0.,lift=0.;
    vec3 launch;
    if(rim){
        // Between the expansion ribs and the double sill of the hot liner.
        z=-27.14+24.*root.y;
        radial=91.75+.17*z-2.*lane.x;
        launch=vec3(-5.4+4.*e,3.8*f,14.+24.*lane.y);
        lift=7.+11.*bunch.z;
    }else if(arm){
        a=ZERO+TAU*floor(root.x*7.)/7.;
        radial=25.+59.*root.y;
        tangential=(lane.x<.5?-1.:1.)*(1.74+2.48*lane.y);
        z=-25.53;
        launch=vec3(-6.+8.*e,2.72*f,6.9+15.*lane.x);
        lift=5.4*lane.y;
        spread=.71;
    }else if(hot){
        radial=9.+9.2*root.y;
        z=-24.9+9.9*smoothstep(8.2,16.6,radial);
        launch=vec3(-2.1+4.*e,2.4+3.*f,9.+10.*lane.y);
        lift=4.*bunch.z;
        spread=.54;
    }else if(pillar){
        radial=68.+22.*root.y;
        z=-22.+17.*lane.y;
        launch=vec3(-9.2+6.8*e,7.*f,36.+34.*lane.y);
        lift=18.+27.*bunch.z;
        spread=1.43;
    }else{
        radial=5.35+10.36*root.y;
        z=-27.+12.*root.y;
        launch=vec3(-4.25+2.3*e,4.3+3.3*f,14.+26.*lane.y);
        lift=18.+35.*bunch.z;
        spread=.71;
    }
    vec3 base=vec3(radial,tangential,z)+spread*(r-.5)*vec3(.89,1.15,.7);
    launch.xy+=spread*(v.xy-.5)*vec2(6.5,5.2);
    launch.z*=.75+.57*seed.z;
    float phase=TAU*lane.x+1.2*seed.z;
    vec3 swirl=spread*vec3(.57+1.46*bunch.y,.69+1.47*root.z,2.64*e);
    float lag=(.0047+.021*sq(seed.x)+.019*pow(r.y,7.))*(ion?1.32:1.);
    vec3 p=flow(age,base,launch,swirl,phase,lift);
    vec3 q=flow(max(0.,age-lag),base,launch,swirl,phase,lift);
    vec2 n=axis(a);
    mat2 spin=mat2(n,turn(n));
    p.xy=spin*p.xy;q.xy=spin*q.xy;
    float grade=sat(.21+v.x*.63+.32*seed.z-.51*h);
    vec3 col=mix(vec3(1.,.061,.009),vec3(1.,.49,.104),grade);
    col=mix(col,vec3(1.,.812,.408),smoothstep(.73,1.,grade));
    float boost=smoothstep(39.8,41.39,time);
    if(ion){
        col=mix(vec3(.11,.46,1.),vec3(.78,.966,1.),v.x);
        power*=mix(.42,1.69,boost);
    }
    float rare=pow(v.y,5.);
    float radius=(.017+.054*sq(seed.z)+.041*rare)*(hot?.72:ion?.87:1.);
    float sparkle=.76+.24*sin(37.*time+29.*r.x+6.*age*age);
    power*=fire*sparkle*(1.05+6.2*r.z*r.z+12.1*rare);
    if(pillar)power*=1.58;
    if(rim)power*=1.79;
    if(hot)power*=1.84;
    if(arm)power*=1.67;
    if(ion)power*=1.41;
    radius*=1.19;
    // Distant near-side spray is largely veiled by the lower vapour bank.
    float front=(1.-smoothstep(-81.,-38.,p.y))*smoothstep(32.,69.,cam.z);
    power*=1.-.87*front*(1.-smoothstep(9.,51.,p.z));
    streak(q,p,col*power,radius,0.);
}

void main(){
    gl_Position=vec4(2.,2.,0.,1.);
    uint id=uint(gl_InstanceID);
    if(scene==3){crystal(id);return;}
    float fire=smoothstep(24.98,25.76,time)*(1.-smoothstep(41.31,41.83,time));
    if(id<1232u)corona(id,fire);
    else spray(id-1232u,fire);
}
"""


FRAG = r"""#version 450
uniform sampler2D ztex;
uniform vec2 res;
in vec2 xy;
flat in vec4 line;
flat in vec3 radiance;
flat in float kind;
out vec4 colour;
void main(){
    float u=clamp(xy.x/max(.0001,line.x),0.,1.);
    vec2 offset=vec2(xy.x-line.x*u,xy.y)/line.y;
    float r2=dot(offset,offset);
    if(r2>17.9)discard;
    float z=textureLod(ztex,gl_FragCoord.xy/res,0.).r;
    float solid=.12/(1.-z*.999994);
    float gap=solid-mix(line.z,line.w,u);
    float vis=smoothstep(-.013,.13,gap);
    float head=kind==0.?mix(.069+u*u*.931,1.,1.-smoothstep(.05,2.7,line.x)):1.;
    float core=exp(-r2*(kind==1.?1.26:.82));
    float flare=exp(-r2*.198)*(kind==1.?.114:kind==2.?.043:.058);
    vec3 c=radiance*vis*(core+flare)*head;
    if(kind==0.)c.gb*=vec2(.43,.21)+head*vec2(.57,.79);
    colour=vec4(c,0.);
}
"""


class Sparks:
    """World camera basis vectors are columns of rot. fov is tan(vfov / 2)."""
    def __init__(self,ctx):
        self.ctx=ctx
        self.weight=1.
        self.program=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.vao=ctx.vertex_array(self.program,[])
        self.program['ztex'].value=15

    def draw(self,stage,t,cam,rot,fov,shift,size,ztex):
        if stage==1:
            if t<=24.98 or t>=41.83:return
            count=1232+8*6144
        elif stage==3:
            if t<=43.15 or t>=51.9:return
            count=1320
        else:
            return
        p=self.program
        p['scene'].value=int(stage)
        p['cam'].value=tuple(cam)
        p['rot'].write(np.ascontiguousarray(np.asarray(rot).T,dtype='f').tobytes())
        p['time'].value=float(t)
        p['fov'].value=float(fov)
        p['res'].value=tuple(size)
        p['shift'].value=tuple(shift)
        p['weight'].value=float(self.weight)
        ztex.use(15)
        self.ctx.enable(gl.BLEND)
        try:
            self.ctx.blend_func=gl.ONE,gl.ONE
            self.vao.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=count)
        finally:
            self.ctx.disable(gl.BLEND)
