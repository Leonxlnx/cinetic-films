#version 430
in vec2 uv;
uniform sampler2D cursor;
uniform float alpha;
out vec4 color;
void main(){
    if(max(uv.x,uv.y)>1.)discard;
    color=texture(cursor,uv)*alpha;
}
