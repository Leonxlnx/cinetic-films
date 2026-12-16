#version 430
#include "film.glsl"
in vec2 uv;out vec4 color;
void main(){
    vec3 c=atmosphere(uv,0.);
    color=vec4(c,1.);
}
