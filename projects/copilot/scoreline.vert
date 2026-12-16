#version 430
#include "lens.glsl"
uniform vec2 dims;
uniform vec3 corner;
uniform float seam,opening,radius,drift,bank;
in vec2 st;
out vec2 uv;
out vec3 where;
out vec4 local;

void main(){
    // The active line is the axis. Pixels behind each half travel round
    // a finite bend before reaching precisely their normal editor position.
    float s=gl_InstanceID==0?1.:-1.;
    float h=(s>0.?dims.y-seam:seam)*st.y;
    uv=vec2(st.x,(seam+s*h)/dims.y);
    float travel=opening+drift*(st.x-.5)*s;
    float curl=max(0.,h-travel);
    float t=min(1.57079633,curl/radius);
    float y=h-curl+radius*sin(t);
    float z=-radius*(1.-cos(t))-max(0.,curl-radius*1.57079633);
    vec3 surface=corner+vec3(st.x*dims.x,seam+s*y,z);
    surface.x+=s*.047*z+bank*st.y*st.y;
    local=vec4(s,t,curl/radius,h/radius);
    where=surface;
    gl_Position=project(surface);
}
