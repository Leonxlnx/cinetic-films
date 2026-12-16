in vec2 st;
out vec4 fragColor;
uniform sampler2D plate;
uniform float weight;
void main(){
 vec3 c=texture(plate,st).rgb;
 fragColor=vec4(c*c,1.)*weight;
}
