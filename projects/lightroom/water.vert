#version 430
#include "dusk.glsl"
#include "ripples.glsl"
in vec2 st;
out vec3 localPos;
out vec2 surface;
out vec2 source;
void main(){
    float x=st.x*1.28-.14;
    vec3 a=cameraRay(vec2(x,.0)),b=cameraRay(vec2(x,1.));
    float horizon=clamp(-a.y/(b.y-a.y)+.0017,-.31,1.04);
    vec2 ray=vec2(x,mix(horizon,1.27,st.y));
    vec3 look=cameraRay(ray);
    float depth=(1.-origin.y)/max(look.y,.0021);
    vec3 p=origin+depth*look;
    surface=p.xz;
    source=capture(p);
    localPos=movingSurface(surface);
    gl_Position=emitPosition(localPos);
}
