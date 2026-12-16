#version 430
in vec3 hue;
in vec2 q;
in float lum;
in float edge;
out vec4 fragColor;
void main(){
 vec2 d=vec2(max(0.,abs(q.x)-edge),q.y);
 float intensity=exp(-dot(d,d)*1.44)+.12*exp(-dot(d,d)*.33);
 fragColor=vec4(hue*(intensity*lum),0.);
}
