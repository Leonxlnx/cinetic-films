#version 330
in vec2 uv;
out vec4 col;
uniform sampler2D plate;
uniform sampler2D distances;
uniform vec2 texel;
uniform vec4 focus;
uniform float exposure;
uniform float grain;
float depth(vec2 p) {
 float z=texture(distances,p).r;
 return (focus.x*focus.y)/(focus.y+z*(focus.x-focus.y));
}
float coc(float z) {
 return clamp(focus.w*(1.-focus.z/z),-16.,16.);
}
float rand(vec2 c){return fract(52.982*.01*fract(.06711*c.x+.005837*c.y)*100.);}
void main(){
 vec3 c=texture(plate,uv).rgb;
 if(focus.w>.0){
  float z=depth(uv), radius=abs(coc(z));
  float noise=rand(gl_FragCoord.xy);
  if(radius>.51){
   vec3 light=c*c;
   float count=1.;
   vec2 r=vec2(cos(6.283*noise),sin(6.283*noise));
   for(int i=1;i<=27;i++){
    r=mat2(-.73737,.67549,-.67549,-.73737)*r;
    float w=sqrt(float(i)/27.);
    vec2 p=uv+r*radius*w*texel;
    float near=depth(p);
    float weight=near<z?smoothstep(-.8,.85,abs(coc(near))-radius*w):1.;
    vec3 other=texture(plate,p).rgb;
    light+=other*other*weight;
    count+=weight;
   }
   c=mix(c,sqrt(light/count),smoothstep(.51,1.43,radius));
  }
 }
 c=clamp(c*exposure+grain*(rand(uv/texel)-.5),0.,1.);
 col=vec4(c,1.);
}
