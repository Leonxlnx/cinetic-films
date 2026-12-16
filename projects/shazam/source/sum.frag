in vec2 q;
uniform sampler2D frame;
uniform float weight;
out vec4 color;
void main(){
    color=textureLod(frame,q,0.)*weight;
}
