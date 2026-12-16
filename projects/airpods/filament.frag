#version 430
in vec3 flux;
in float edge;
in float radius;
out vec4 outColor;
void main(){
    float wave=exp(-edge*edge*14.75);
    float aura=exp(-edge*edge*3.49);
    outColor=vec4(clamp(flux*(wave+.108*aura),vec3(.0),vec3(12.)),0.);
}
