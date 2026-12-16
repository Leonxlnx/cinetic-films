in vec2 uv;
out vec4 outPixel;
uniform sampler2D img;
uniform float strength;
void main(){
 vec3 a=max(vec3(0.),texture(img,uv).rgb);
 outPixel=vec4(a*strength,strength);
}
