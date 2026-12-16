// Camera conventions are y down, the working gate is 1920 × 1080.
in vec2 uv;
layout(location=0) out vec4 pixel;
uniform vec2 size;
uniform float time;
uniform int look;
const vec2 gate=vec2(1920.,1080.);
const vec2 centre=vec2(960.,540.);
const float PI=3.141592653589793;
const float TAU=6.283185307179586;
float sat(float v){return clamp(v,0.,1.);}
vec3 sat(vec3 v){return clamp(v,vec3(0.),vec3(1.));}
float age(float a,float b,float x){return sat((x-a)/(b-a));}
float smooth01(float t){return t*t*(3.-2.*t);}
float progress(float a,float b,float x){return smooth01(age(a,b,x));}
float settle(float a,float b,float t,float k){return 1.-pow(1.-age(a,b,t),k);}
float sq(float x){return x*x;}
vec2 turn(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(p.x*c-p.y*s,p.x*s+p.y*c);}
float random12(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
    vec2 i=floor(p);vec2 f=fract(p);f=f*f*(3.-2.*f);
    return mix(mix(random12(i),random12(i+vec2(1,0)),f.x),
        mix(random12(i+vec2(0,1)),random12(i+vec2(1)),f.x),f.y);
}
float gaussian(float a){return exp(-a*a);}
float ink(float d,float softness){return 1.-progress(-softness,softness,d);}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float rectangle(vec2 p,vec2 side){
    vec2 q=abs(p)-side;return min(max(q.x,q.y),0.)+length(max(q,vec2(0.)));
}
vec3 glassFlare(vec2 v,float radius){
    float angle=atan(v.y,v.x);
    float d=length(v);
    float spikes=pow(abs(cos(5.*angle+.08)),31.)/(1.+sq(d/radius));
    float glow=1./(1.+sq(d/(radius*.22)));
    float spread=exp(-abs(v.y)*61./radius)/(1.+sq(v.x/(radius*4.)));
    return vec3(1.,.84,.62)*(glow*4.8+spikes*.62)+vec3(.49,.65,1.)*.4*spread;
}
struct Eye{vec3 pos;vec3 ray;};
Eye camera(vec2 p,vec2 loc,float zoom,float yaw,float pitch,float roll,float lens){
    float dist=lens/zoom;
    vec3 dir=vec3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch));
    vec3 right=vec3(cos(yaw),0.,-sin(yaw));
    vec3 down=cross(dir,right);
    vec2 s=turn(p,roll)/lens;
    return Eye(vec3(loc,0.)-dir*dist,normalize(dir+s.x*right+s.y*down));
}
vec3 hit(Eye eye,float z){return eye.pos+eye.ray*((z-eye.pos.z)/eye.ray.z);}

