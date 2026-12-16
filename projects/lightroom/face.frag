#version 430
#include "view.glsl"
#include "film.glsl"
uniform sampler2D face;
uniform vec2 resolution;
uniform float rockExposure;
uniform vec2 crest;
uniform float contact;
in vec2 uv;in vec3 localPos;
out vec4 color;
void main(){
    vec4 chip=texture(face,uv);
    if(chip.a<.004)discard;
    vec2 screen=gl_FragCoord.xy/resolution;
    vec3 c=pow(chip.rgb,vec3(2.28));
    float l=grey(c);
    float snow=smoothstep(.24,.82,l);
    float ice=smoothstep(.015,.38,l)*(1.-snow);
    vec3 gain=mix(vec3(.61,.85,1.30),vec3(.96,1.06,1.12),snow);
    vec3 re=vec3(.003,.009,.029)+gain*pow(max(c,vec3(.0)),vec3(1.10))*.96;
    re+=vec3(.0,.011,.041)*ice;
    float x=localPos.x;
    float key=exp(-pow(abs((x+.41+.088*sin(now*.49))/1.08),2.));
    re*=mix(.91,1.16,key);
    float range=length((screen-solar)*vec2(1.,.5625));
    float scatter=pow(sat((localPos.z-4.)/4.2),2.);
    re+=scatter*vec3(.064,.102,.164)*exp(-range*5.5);
    re+=vec3(.81,.72,.68)*exp(-range*19.)*.38;
    re*=exp2(rockExposure);
    vec3 grade=developInk(re,screen,clamp((localPos.z-5.)/6.,.05,.60));
    float boundary=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
    if(contact>.0)grade=mix(grade,vec3(.001,.002,.006)+vec3(.0012,.0027,.0068)*l,contact);
    color=vec4(grade,chip.a*smoothstep(0.,.004,boundary));
    if(crest.x>.0)color.a*=1.-crest.x*smoothstep(crest.y-.007,crest.y+.007,screen.y);
}
