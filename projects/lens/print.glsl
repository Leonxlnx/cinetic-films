in vec2 st;
out vec4 fragColor;
uniform sampler2D image;
uniform vec3 film;
uniform float cleanPass;
uniform vec2 outputSize;
uniform float clock;
vec3 curve(vec3 x){
 return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);
}
void main(){
 vec3 linear=texture(image,st).rgb;
 vec3 x=pow(curve(linear),vec3(.4545));
 float luma=dot(x,vec3(.213,.715,.072));
 float g=hash(gl_FragCoord.xy+fract(clock*3.1)*90.)-.5;
 vec3 low=vec3(.009,.013,.028)*(1.-x);
 x+=low*(1.-cleanPass)+film.x*g*(.006+.012*sqrt(max(0.,luma)));
 fragColor=vec4(x*film.z,1.);
}
