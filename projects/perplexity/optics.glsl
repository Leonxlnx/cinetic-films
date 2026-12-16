#version 330
// All optical quantities are linear unless explicitly transferred to display.
// The observer is in +Z. Positive Y projects toward the bottom of the frame.
uniform vec2 resolution, viewport, center, aim;
uniform float radius,time,pose,light,dark,shift,uniformity,pop,squeeze,grain,exposure,shutter,backdrop;
uniform vec4 control,extra,thrust;
uniform int style,quality,seed;
uniform sampler2D spectrum,field,rng;
out vec4 fragColor;

const float PI=3.14159265359;
const float TAU=6.28318530718;
const vec3 coal=vec3(8.,13.,15.)/255.;
const vec3 ivory=vec3(250.,248.,245.)/255.;
const vec3 paper=vec3(252.,251.,249.)/255.;
const vec3 teal=vec3(21.,117.,122.)/255.;
#define pixel (viewport.y/resolution.y)
#define world (gl_FragCoord.xy*viewport/resolution)
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float ramp(float a,float b,float x){return sat((x-a)/(b-a));}
float smooth01(float x){return x*x*(3.-2.*x);}
float stepSoft(float a,float b,float x){return smooth01(ramp(a,b,x));}
mat2 rotate(float ang){float c=cos(ang),s=sin(ang);return mat2(c,s,-s,c);}
float noise(vec2 p,float m){return textureLod(rng,p/512.,m).x-.5;}
float bell(float x){return exp(-x*x);}
float box1(float x,float edge,float blur){
    return 1.-smoothstep(edge-blur,edge+blur,abs(x));
}
float box2(vec2 xy,vec2 extent,float blur){
    return box1(xy.x,extent.x,blur)*box1(xy.y,extent.y,blur);
}
float luma(vec3 x){return dot(x,vec3(.2126,.7152,.0722));}
vec3 lut(float d,float c){
    // 1 nm sampling in film depth. c is the air-side incident cosine.
    return textureLod(spectrum,vec2((d+.5)/1408.,(c*95.+.5)/96.),0.).rgb;
}
vec4 flowSample(vec2 x){return textureLod(field,x*.29,0.);}
vec2 flowA(vec2 x){return flowSample(x).xy;}
vec2 flowB(vec2 x){return textureLod(field,x*.43,0.).zw;}
vec3 transfer(vec3 x){
    // Continuous toe for dark parts inside the black film. Filmic shoulder.
    x=max(vec3(.0),x)*exposure;
    x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);
    return mix(12.92*x,1.055*pow(clamp(x,vec3(0.),vec3(1.)),vec3(1./2.4))-.055,step(.0031308,x));
}
vec3 dither(vec3 c,vec2 xy){
    vec2 h=textureLod(rng,xy/512.,0.).zw;
    return clamp(c+(h.x-h.y)*grain/255.,0.,1.);
}
vec3 abyss(vec2 xy){
    vec2 p=(xy-viewport*.5)/viewport.y;
    float b=bell(length((p-vec2(.02,-.16))*vec2(1.22,1.63)));
    vec3 bg=vec3(5.,9.,12.)/255.+vec3(.010,.019,.022)*b;
    return mix(bg,coal,backdrop<0.?1.:0.);
}
float card(vec3 r,vec3 aim,vec2 extent,float angle,float blur){
    vec3 n=normalize(aim);
    float facing=dot(r,n);
    if(facing<=0.)return 0.;
    vec3 a=normalize(cross(vec3(0.,1.,0.),n));
    vec3 b=cross(n,a);
    vec2 UV=rotate(angle)*vec2(dot(r,a),dot(r,b))/max(.001,facing);
    return box2(UV,extent,blur);
}
// Surface follows a stream function. Midpoint integration suppresses volume
// gain in the smaller vortices. Smooth light motion comes from the same
// advected density field without dissolves between unrelated textures.
vec2 velocity(vec2 p,vec2 variant,vec2 bend,float f){
    float dir=(seed==3 || seed==5)?-1.:1.;
    vec2 a=flowA(p+variant+(.42-f)*bend);
    vec2 b=flowB(p-.187-variant+(.72-f)*bend.yx);
    return dir*(a*.093+b*.0227)+vec2(.014*sin(3.2*p.y+.4*f),.021+.014*cos(4.3*p.x-.21*f));
}
vec2 traceFlow(vec2 u,float t){
    vec2 p=u;
    vec2 variant=vec2(.258,.834)*float(seed);
    vec2 bend=vec2(.022*t,.012*t);
    const int steps=28;
    float dt=(5.4+.555*t)/float(steps);
    for(int i=0;i<steps;i++){
        float f=float(i)/float(steps);
        vec2 v=velocity(p,variant,bend,f);
        p-=dt*velocity(p-.5*dt*v,variant,bend,f+.5/float(steps));
    }
    return p;
}
vec2 body(vec2 u,float t){
    vec2 p=traceFlow(u,t);
    p+=.018*flowB(p*1.72+vec2(.01*t,0.))+.0036*flowB(p*4.15);
    p+=.00125*flowB(p*9.+float(seed)*.55);
    return p;
}
float depthNm(vec2 u,vec2 p){
    float d=501.+u.y*149.+p.y*179.+(p.x-u.x)*71.;
    d+=39.*sin(p.x*3.4+p.y*2.7+.2)+14.*sin(p.x*7.1+p.y*14.1+.3);
    d+=19.*flowA(p*1.2).x+6.*flowB(p*1.8).y;
    d+=2.8*flowB(p*3.7).x;
    d+=1.2*noise(p*960.,1.6)+.8*noise(p*2700.,0.);
    return d;
}
// A few micron-size pinholes form within the draining film. Each is evaluated
// in the local flow coordinates, so the spots neither jitter nor swim.
float spots(vec2 p,float freq,float density,float antialias){
    vec2 grid=p*freq;
    vec2 cell=floor(grid);
    vec4 r=textureLod(rng,(cell+.5)/512.,0.);
    if(r.a>density)return 0.;
    vec2 q=fract(grid)-(.12+.76*r.xy);
    float radius=.011+.098*pow(r.z,3.);
    float edge=max(.006,antialias*freq);
    return (1.-smoothstep(radius-edge,radius+edge,length(q)))*min(1.,sq(radius/edge));
}

