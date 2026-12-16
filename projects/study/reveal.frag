#version 430
in vec2 uv;
uniform sampler2D exposed;
out vec4 color;
void main(){
    vec4 weighted=texture(exposed,vec2(uv.x,1.-uv.y));
    vec3 area=max(vec3(.0),weighted.rgb/max(.000001,weighted.a));
    color=vec4(pow(area,vec3(1./1.67)),1.);
}
