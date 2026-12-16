#version 430
#include "lens.glsl"
uniform vec2 dims;
uniform vec3 center;
uniform mat3 object;
uniform vec2 anchor;
in vec2 st;
out vec2 uv;
void main(){
    vec3 v=vec3((st-anchor)*dims,0.);
    v=object*v+center;
    uv=st;
    gl_Position=project(v);
}
