#version 430
#include "view.glsl"
in vec3 localPos;
in vec3 faceNormal;
in vec2 slot;
in float blade;
in float viewZ;
flat in int idx;
out vec4 color;
uniform sampler2D title;
uniform sampler2D summit;
uniform sampler2D etched;
uniform float time;
uniform float gap,action,wake,launch,bend,flash,stroke,plane;
uniform vec2 res;
uniform int direction;
const float divider=-2.375;
const float H=3.251;
const float tau=6.28318530718;
float sat(float v){return clamp(v,.0,1.);}
float square(float v){return v*v;}
float bell(float x,float s){return exp(-square(x/s));}
vec3 skybox(vec3 r,float q){
    float angle=atan(r.x,-r.z);
    float elevation=asin(clamp(r.y,-1.,1.));
    float l=angle+.67*q-.18*elevation;
    vec2 uv=vec2(.5+angle*.43,.46+elevation*.85);
    vec3 plate=textureLod(summit,uv,5.1).rgb;
    float overhead=bell(elevation+.74,.46)*(.22+.78*bell(l,.72));
    float ground=bell(elevation-.08,.7);
    vec3 sky=vec3(.008,.025,.069)*overhead+vec3(.002,.003,.008)*ground;
    sky+=plate*plate*.039;
    return sky;
}
vec3 plated(vec3 n,vec3 v,vec2 at,float k,float rib,float seed,float edge){
    vec3 r=reflect(-v,n);
    float nv=abs(dot(v,n));
    float x=at.x;
    float y=at.y;
    float a=atan(r.x,-r.z);
    float b=asin(clamp(r.y,-1.,1.));
    float beam=a+.026*x+.081*y;
    float turn=.24+.92*sin(time*1.52-.93);
    float shadow=1.-.75*exp(-abs(rib)*4.8);
    float width=.075+.073*seed+.053*edge;
    float soft=bell(beam-.27*b-turn-.38,.46);
    float key=bell(beam-.32*b-turn,width);
    float narrow=bell(beam-.16*b+.329-.26*cos(time*2.9),.041);
    float rim=bell(beam+.06*b+1.153,.125);
    float secondary=bell(beam+.24*b+2.17,.155);
    float flare=bell(b+.26+.49*beam,.3)*bell(beam-.13,.46);
    float side=bell(beam*.41+b+.6,.061);
    float grain=.31+.89*seed;
    vec3 metal=vec3(.012,.017,.031)*(.71+.53*seed);
    vec3 sky=skybox(r,turn);
    vec3 reflected=vec3(.13,.35,.87)*soft+vec3(.51,.91,1.18)*key;
    reflected+=vec3(.82,.71,.67)*narrow+vec3(.17,.61,1.21)*rim;
    reflected+=vec3(1.,.43,.13)*secondary;
    reflected+=vec3(.43,.64,.98)*flare+vec3(.63,.98,1.17)*side;
    float fresnel=.018+.982*pow(1.-nv,3.8);
    float mic=grain*(.018+.25*fresnel+.55*edge);
    vec3 coat=metal+sky*(.25+.64*edge)+reflected*mic;
    coat+=vec3(.007,.009,.014)*k*.063;
    return coat*shadow;
}
vec2 rivet(vec2 p,float dx){
    vec2 q=vec2(abs(p.x)-dx,p.y);
    float d=length(q);
    float bezel=bell(d-.392,.042)+bell(d-.341,.013);
    float crest=bell(d-.271,.023);
    float dome=1.-smoothstep(.2,.324,d);
    return vec2(crest+.66*bezel+.2*dome,dome);
}
