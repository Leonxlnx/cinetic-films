#version 430
#include "dusk.glsl"
in vec2 st;
out vec2 uv;
flat out int kind;
void main(){
    kind=gl_InstanceID;uv=st;
    vec4 touches=vec4(.548,.532,.626,.818);
    float contact=touches[kind];
    vec3 central=skyRay(vec2(.5,contact));
    float range=1./central.y;
    float slope=.0;
    if(kind==3)slope=.51*max(.0,st.y-contact);
    vec3 p=skyRay(st)*range*(1.-slope);
    gl_Position=emitPosition(p);
}
