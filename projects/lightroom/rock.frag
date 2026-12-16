#version 430
#include "dusk.glsl"
in vec2 uv;
flat in int kind;
out vec4 color;
void main(){
    vec2 shift=uv;
    float grass=smoothstep(.77,.85,uv.y)*(1.-smoothstep(.85,.89,uv.x));
    shift.x+=.0014*grass*energy*sin(4.5*time+uv.x*76.+uv.y*6.16);
    float coverage=texture(actors,shift)[kind];
    if(coverage<.012)discard;
    vec3 src=light(texture(original,shift).rgb);
    src*=mix(vec3(1.),vec3(.76,.83,1.05),energy);
    color=vec4(src,coverage);
}
