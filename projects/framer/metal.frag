#version 430
in vec3 P;
in vec3 N;
in vec3 local;
uniform vec3 eye,origin;
uniform vec2 offset;
uniform float clock,deep;
uniform int word;
uniform sampler2D pulp,field;
out vec4 color;
vec3 profile(vec2 q){
    return textureLod(field,.5+q*vec2(.5,-.88888889),0.).rgb;
}
vec3 contourNormal(vec2 q){
    return textureLod(field,.5+q*vec2(.5,-.88888889),1.136).rgb;
}
#include "copper.glsl"
void main(){
    vec3 view=normalize(P-eye);
    vec2 st=P.xy-offset;
    vec3 n=normalize(N);
    vec2 stepper=vec2(.0018,0.);
    float face=abs(n.z);
    float plane=profile(st)[word];
    float bevel=1.-smoothstep(.0001,.0085,plane);
    vec2 norm=vec2(contourNormal(st-stepper.xy)[word]-contourNormal(st+stepper.xy)[word],
                   contourNormal(st-stepper.yx)[word]-contourNormal(st+stepper.yx)[word])*.5/stepper.x;
    vec2 uv=st+vec2(.017,.84)*local.z;
    vec4 raw=texture(pulp,uv*vec2(1.48,2.74))-.5;
    vec4 detail=texture(pulp,uv*vec2(3.1,7.13))-.5;
    vec4 patina=texture(pulp,uv*.43)-.5;
    float rolled=1.-smoothstep(.0,.009,local.z);
    n=normalize(n+vec3(norm,0.)*bevel*1.95*face-vec3(0.,0.,1.)*rolled*.78*(1.-face));
    n=normalize(n+vec3(.031*raw.b+.01*detail.r,.035*raw.a+.008*detail.g,.023*patina.r));
    vec3 r=reflect(view,n);
    float light=dot(n,normalize(vec3(-.61,.585,-1.)));
    float edge=pow(1.-clamp(dot(n,-view),0.,1.),4.);
    float band=r.x-.46*r.y+.28*r.z+.46*P.x-.25*P.y+clock*.45;
    float wear=raw.a*.146+detail.a*.077+raw.b*.052+patina.b*.068;
    vec3 copper=polishedCopper(r,light,edge,band,wear,detail.b);
    float rim=smoothstep(deep-.014,deep-.002,local.z);
    vec3 stain=word==0?vec3(.67,.043,.005):vec3(.097,.024,.004);
    copper=mix(copper,stain*(1.+wear),rim*(.78+.22*raw.r));
    copper*=mix(.45,1.,smoothstep(-.005,.074,-P.z));
    color=vec4(copper,1.);
}
