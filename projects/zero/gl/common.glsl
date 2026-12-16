// The site and the native film share all object-space geometry.
const float PI = 3.141592653589793;
const float TAU = 6.283185307179586;
const float GOLD = 2.399963229728653; // 137.50776 degrees
const float SILK = .83;
// Dishing of the receptacle and the reflex in the pollen filaments.
const float CORE = .901;
float filamentTime(float t){
    return mix(t,1.-pow(max(0.,1.-t),1.436),min(CORE,1.));
}
const vec3 UP = vec3(0.,1.,0.);

uniform vec4 pose;       // opening 0..1, yaw, elevation, time
uniform vec4 lens;       // vertical half-field, aim height, distance, aspect
uniform vec4 shift;      // anchor offset in viewport fractions, differential focus, aperture
uniform vec4 sheet;      // world view box in buffer pixels
uniform vec2 size;       // render target in pixels
uniform float sunTurn;
uniform vec4 reveal;     // pigment front, ivory, paper backdrop, extract foreground matte
uniform vec4 exhibit;    // single petal, gap, bend, turn
uniform vec4 ink;        // text presence, wet front, engraving, layout
uniform vec4 develop;    // position, velocity, develop negative, intensity of the plate
uniform vec4 windowBox;  // substrate width, leading edge, registration, reserved

float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float h1(float p){
    p=fract(p*.1031);p*=p+33.33;p*=p+p;
    return fract(p);
}
float h2(vec2 p){
    vec3 a=fract(vec3(p.xyx)*vec3(.1031,.11369,.13787));
    a+=dot(a,a.yzx+19.19);
    return fract((a.x+a.y)*a.z);
}
float fog2(vec2 p){
    vec2 i=floor(p),f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y);
}
mat2 turn(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec3 radial(float a){return vec3(cos(a),0.,sin(a));}
vec3 rightVec(){return vec3(cos(pose.y),0.,-sin(pose.y));}
vec3 towardEye(){
    return vec3(sin(pose.y)*cos(pose.z),sin(pose.z),cos(pose.y)*cos(pose.z));
}
vec3 eyeAt(){return vec3(0.,lens.y,0.)+towardEye()*lens.z;}
vec3 sunAt(){
    vec3 l=normalize(vec3(-.72,.87,-.46));
    if(exhibit.x>.5&&exhibit.x<2.5)l=normalize(vec3(-.57,.79,.34));
    l.xz=turn(sunTurn)*l.xz;
    return l;
}
vec3 toLight(vec3 p){
    vec3 l=sunAt();
    vec3 r=normalize(cross(UP,l));
    float width=exhibit.x>2.5?1.78:exhibit.x>1.5?3.96:exhibit.x>.5?1.83:1.38;
    return vec3(dot(p,r)/width,dot(p,cross(l,r))/width,-dot(p,l)/max(2.4,width));
}
vec4 project(vec3 p){
    vec3 v=towardEye(),r=rightVec(),u=cross(v,r);
    vec3 q=p-vec3(0.,lens.y,0.);
    float d=lens.z-dot(q,v);
    vec2 proj=vec2(dot(q,r)/lens.w,dot(q,u))*lens.z/lens.x;
    return vec4(proj+shift.xy*d*2.,(d-lens.z)*lens.z/3.5,d);
}
vec3 lean(vec3 p){
    float sway=.029*sin(.91*pose.w)+.013*sin(.47*pose.w);
    p.xy=turn((.079+sway)*smoothstep(-2.,-.05,p.y))*p.xy;
    p.yz=turn(-.076+.015*cos(.69*pose.w))*p.yz;
    return p;
}
#ifdef FRAGMENT_STAGE
vec2 uvBox(){return (gl_FragCoord.xy-sheet.xy)/sheet.zw;}
#endif
