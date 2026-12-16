#version 430
#include "view.glsl"
in vec2 st;
out vec2 uv;
out vec3 localPos;
uniform sampler2D relief;
uniform float detachment,rollInk;
void main(){
    uv=st;
    float depth=textureLod(relief,st,0.).x;
    localPos=world(st,depth);
    gl_Position=project(localPos);
}
