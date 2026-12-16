#version 430
uniform sampler2D pic;uniform float weight;
in vec2 uv;out vec4 color;
void main(){color=vec4(texture(pic,uv).rgb*weight,1.);}
