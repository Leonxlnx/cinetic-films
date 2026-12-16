#version 430
#include "lens.glsl"
uniform vec2 dims;
uniform vec3 center;
uniform float unfold,delay,run,wave,thick,signRoll;
uniform mat3 object;
in vec2 st;
out vec2 uv;
out vec3 where;
out vec4 local;

void main(){
    float u=st.x, v=st.y;
    float p=smoothstep(.0,1.,unfold-u*delay);
    float h=(v-.5)*dims.y;
    float a=signRoll*(1.-p)*1.570796327;
    a+=signRoll*sin(3.14159*p)*.63*(.5-v);
    a+=.025*wave*sin(6.2831*u+run*1.7);
    float w=(u-.5)*dims.x;
    float speed=sin(p*3.14159265);
    float c=cos(a), s=sin(a);
    vec3 shell=vec3(w+speed*h*.07,h*c,h*s);
    shell.y+=wave*4.*sin(4.4*u+run)+speed*32.*signRoll;
    shell.z+=wave*28.*cos(4.4*u+run)+speed*99.-thick;
    shell.z-=speed*.162*abs(w);
    where=object*shell+center;
    uv=st;
    local=vec4(p,a,speed,u);
    gl_Position=project(where);
}
