in vec2 uv;
out vec4 outPixel;
uniform sampler2D img;
uniform float clipHeight;
float hash(vec2 p){return fract(52.982*.967*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){
 vec3 a=max(vec3(0.),texture(img,uv).rgb);
 vec3 c=pow(a,vec3(1./2.2));
 c+=.0033*(hash(gl_FragCoord.xy)-.5);
 outPixel=vec4(c,1.);
}
