#version 430
in vec2 uv;
uniform sampler2D plate;
uniform float gain;
out vec4 color;
void main(){
    vec3 screen=texture(plate,uv).rgb;
    color=vec4(gain*pow(max(screen,vec3(0.)),vec3(1.67)),gain);
}
