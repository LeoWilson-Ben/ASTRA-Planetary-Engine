// World-space flurries, spray, and ejecta. Distances in metres.
// The flakes occupy advected world planes. A plane fades on entry and exit
// from the near field, independent of where it crosses the screen.
vec3 mfHash(vec3 p){
    p=fract(p*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yxz+33.33);
    return fract((p.xxy+p.yxx)*p.zyx);
}
float mfPoint(vec2 p,vec2 trail,float radius){
    float t=clamp(dot(p,trail)/max(dot(trail,trail),.000001),-.5,.5);
    vec2 q=(p-trail*t)/radius;
    return exp(-1.36*dot(q,q));
}
float mfAir(vec3 D,float dist,vec2 normal,float gap,float rate,float seed){
    vec2 across=normal.yx*vec2(1.,-1.);
    float z=dot(D.xy,normal);
    if(z<.115)return 0.;
    float slide=T*(rate-.47);
    float eye=(dot(cam.xy,normal)-slide)/gap;
    float row=floor(eye);
    float fall=0.;
    float u=dot(cam.xy,across);
    float du=dot(D.xy,across);
    float capture=1./(.25+z);
    vec2 velocity=vec2(2.664-.89*rate,-1.225-.314*rate);
    vec2 drift=velocity*T;
    float sideways=16.-12.*smoothstep(2.03,3.32,T)-7.*smoothstep(6.,10.,T)+8.*smoothstep(12.9,15.9,T);
    sideways+=-28.*exp(-sq((T-16.72)/.644))+23.*exp(-sq((T-18.55)/.664))-54.*exp(-sq((T-20.06)/.467));
    float upward=9.*smoothstep(2.39,3.9,T)+21.*exp(-sq((T-6.7)/1.21));
    upward+=58.*exp(-sq((T-17.24)/.907))+26.*smoothstep(20.4,22.1,T);
    float backward=15.*smoothstep(.23,3.11,T)+50.*smoothstep(4.4,7.,T);
    backward+=16.*smoothstep(11.2,14.7,T)+39.*exp(-sq((T-16.74)/.697))+113.*smoothstep(18.15,20.5,T);
    vec2 cameraSpeed=vec2(sideways,-backward);
    float advance=(rate-.47-dot(cameraSpeed,normal))/z;
    vec2 blur=velocity-vec2(dot(cameraSpeed,across),upward)-advance*vec2(du,D.z);
    for(int i=1;i<=5;i++){
        float index=row+float(i);
        float depth=(index-eye)*gap;
        float d=depth/z;
        if(d>dist+.077)break;
        float cell=gap*.212;
        vec2 P=vec2(u+du*d,cam.z+D.z*d);
        vec2 f=(P-drift)/cell;
        f+=vec2(.136*sin(.69*P.y+T*1.916+index),.154*cos(.26*P.x-.94*T+seed));
        vec3 R=mfHash(vec3(floor(f),index+seed));
        vec2 delta=fract(f)-.18-.64*R.xy;
        float size=.017+.018*R.z*R.z+.005*exp(-depth/gap);
        vec2 tail=clamp(blur*(.0052/cell),vec2(-.201),vec2(.201));
        float visible=smoothstep(.16,1.21,depth/gap)*(1.-smoothstep(4.03,5.,depth/gap));
        visible*=smoothstep(-.028,.036,dist-d)*smoothstep(.01,.68,P.y);
        float flicker=1.+.33*sin(T*3.54+R.y*31.76);
        float weight=smoothstep(.59,.967,R.z)*(.41+.59*R.x);
        fall+=mfPoint(delta,tail,size)*weight*visible*flicker;
    }
    return fall*smoothstep(.12,.54,z)*(.8+.2*capture);
}

// Warm headlight cones in cold suspended dust; the camera can move through
// the light. Integrate a closed-form Gaussian across the unobstructed ray.
vec3 mfHeadlight(vec3 D,float dist,float side){
    vec3 P=cam-vec3(T*16.+19.21,side*2.92,1.69);
    vec3 Q=P*vec3(.156,.781,.983);
    vec3 V=D*vec3(.156,.781,.983);
    float k=-dot(Q,V)/max(.001,dot(V,V));
    float t=clamp(k,.05,dist);
    vec3 hit=P+D*t;
    float x=hit.x+3.91;
    float width=.512+.201*max(0.,x);
    float fog=smoothstep(-.58,.69,x)*exp(-dot(hit.yz,hit.yz)/(width*width)-sq(hit.x*.143));
    if(fog<.001)return vec3(0.);
    vec3 wp=cam+D*t;
    float textureA=noise3(wp*.066-vec3(T*.117,0.,0.)).r;
    float textureB=noise3(wp*.323+textureA*.078).b;
    float f=clamp(t,.0,1.)*(.39+.83*textureA+.21*textureB);
    float forward=.16+1.06*pow(sat(-D.x),7.);
    return vec3(.621,.53,.312)*fog*f*forward;
}

// Advected wavefront behind each tyre. The inverse ballistic transform
// maps a point in a spray back to its launch time and vertical speed.
vec3 mfSpray(vec3 D,float dist){
    float start=smoothstep(1.12,2.1,T)*(1.-smoothstep(5.32,7.83,T));
    if(start<.003||D.y<.091)return vec3(0.);
    vec3 rgb=vec3(0.);
    for(int j=0;j<3;j++){
        float id=float(j);
        float t=(-3.72-id*.612-cam.y)/D.y;
        if(t<=.12||t>dist+.08)continue;
        vec3 p=cam+t*D;
        float x=p.x-16.*T;
        if(x< -28.||x>12.3||p.z<.0||p.z>4.72)continue;
        float axle=x>6.08?11.98:(x>3.41?5.88:(x>-.36?3.38:(x> -6.54?-.42:(x> -9.?-6.66:(x> -11.4?-9.06:-11.46)))));
        float age=(axle-x)/12.78;
        float seam=smoothstep(-.031,.046,age);
        float crest=.49+5.39*age-4.905*age*age;
        float spray=exp(-sq((p.z-crest)/(.389+.63*age)))*seam;
        float low=exp(-sq((p.z-.51)/.747)-.073*abs(x+6.6));
        float area=(.85*spray+.49*low)*smoothstep(-.016,.278,p.z);
        float uvz=p.z-5.39*age+4.905*age*age;
        vec2 flow=vec2(x+12.78*T,uvz);
        float mist=noise3(vec3(flow*.081,.31*id+.016*T)).b;
        float brightness=0.;
        for(int j2=0;j2<2;j2++){
            float r=float(j2);
            vec2 F=flow*(2.91+4.83*r)+vec2(.218*r,.131*T-.179*id);
            vec3 seed=mfHash(vec3(floor(F),id+16.881*r));
            vec2 q=fract(F)-.215-.57*seed.xy;
            float leg=mfPoint(q,vec2(-.163,.06-.12*age),(.033+.079*seed.y)*(1.+r*.19));
            brightness+=leg*(.13+1.72*seed.z)*smoothstep(.17,.66,seed.x);
        }
        float glint=(.233+.872*mist)*brightness;
        vec3 fleck=vec3(.654,1.47,2.97)*glint;
        vec3 powder=vec3(.071,.216,.379)*mist*mist;
        rgb+=(fleck+powder)*area*(.96-id*.16)*smoothstep(.13,1.41,t)*smoothstep(-.03,.22,dist-t);
    }
    return start*rgb;
}

// Fine dark chips and blue specular ice leave the working side of the
// last cutting drum. Each stream has a distinct release height and speed.
vec3 mfEjecta(vec3 D,float dist,vec3 color){
    if(D.y<.082)return color;
    float onset=smoothstep(15.49,16.07,T)*(1.-smoothstep(17.81,18.74,T));
    for(int j=0;j<6;j++){
        float id=float(j);
        float Y=-785.63-id*8.46;
        float t=(Y-cam.y)/D.y;
        if(t<.39||t>dist+.27)continue;
        vec3 p=cam+D*t;
        if(p.x<61.||p.x>132.||p.z<165.2||p.z>219.)continue;
        float speed=10.18+mod(id*5.22,6.91);
        float x0=id<3.?103.78:128.31-id*.626;
        float z0=id<3.?208.-id*6.8:170.+(id-3.)*2.28;
        float launch=id<3.?1.9:15.61;
        float age=(x0-p.x)/speed;
        if(age<0.||age>3.61)continue;
        float z=z0+age*(launch-4.905*age);
        float off=p.z-z;
        float density=exp(-sq(off/(2.73+2.18*age)))*smoothstep(.0,.235,age)*(1.-smoothstep(2.17,3.42,age));
        density*=smoothstep(165.6,168.62,p.z)*smoothstep(.4,4.68,t)*smoothstep(-.137,.201,dist-t);
        if(density<.012)continue;
        float lift=launch-9.81*age;
        vec2 flow=vec2(p.x+speed*T,off);
        vec3 hue=vec3(0.);
        float opacity=0.;
        for(int k=0;k<2;k++){
            float grain=float(k);
            vec2 uv=flow*(.74+2.3*grain);
            vec3 r=mfHash(vec3(floor(uv),id*3.42+grain*17.89));
            vec2 delta=fract(uv)-.208-.584*r.xy;
            float tumble=age*(5.+r.y*4.49)+6.28*r.x;
            vec2 axis=vec2(cos(tumble),sin(tumble));
            vec2 q=vec2(dot(axis,delta),dot(vec2(-axis.y,axis.x),delta));
            float size=.041+.146*sq(r.y);
            float shape=max(abs(q.x)*.82,abs(q.y)*1.27+.26*abs(q.x));
            float edge=1.-smoothstep(size*.63,size+.019,shape);
            float lit=smoothstep(.24,.49,.54*q.y/size+.21*axis.x);
            float white=smoothstep(.52,.77,r.z);
            vec3 iceColor=vec3(.39,.72,1.091)+vec3(2.69,3.91,4.21)*lit;
            vec3 rockColor=vec3(.013,.043,.055)+lit*vec3(.146,.222,.279);
            vec3 lead=mix(rockColor,iceColor,white);
            float blink=mfPoint(delta,vec2(-.096,.009*lift),.047)*white;
            float gain=(edge+.48*blink)*smoothstep(.13,.57,r.x);
            gain*=density*(1.-.39*grain);
            hue+=lead*gain;
            opacity+=gain;
        }
        color=color*(1.-sat(opacity*onset))+onset*hue;
    }
    return color;
}

vec3 mineFX(vec2 st,vec3 D,float dist,vec3 color){
    if(T>23.1)return color;
    if(T<5.2){
        color+=(mfHeadlight(D,dist,-1.)+mfHeadlight(D,dist,1.))*(1.-smoothstep(2.9,5.1,T));
    }
    if(T<7.9)color+=mfSpray(D,dist);
    if(T>15.49&&T<18.74)color=mfEjecta(D,dist,color);
    // Orient layers to the approach and the reverse crane independently.
    float crane=smoothstep(1.71,3.14,T);
    float lift=smoothstep(3.71,8.37,T);
    float high=smoothstep(17.24,20.51,T);
    float flakes=0.;
    if(crane<.998)flakes+=mfAir(D,dist,vec2(-.959,.28344),2.045,1.44,3.98)*(1.-crane);
    if(crane>.002){
        flakes+=mfAir(D,dist,vec2(0.,1.),5.17,1.33,12.87)*crane;
        flakes+=mfAir(D,dist,vec2(0.,1.),13.931,2.32,44.17)*crane*.46;
    }
    float lamp=smoothstep(.35,.96,-D.x)*(1.-crane);
    float gust=.431+.674*noise3(vec3(st*.317,T*.037)).r;
    float blizzard=.71+.39*lift+.15*high;
    color+=mix(vec3(.961,1.66,2.54),vec3(2.51,2.31,1.82),lamp)*flakes*gust*blizzard;
    return color;
}

