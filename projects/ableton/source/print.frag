#version 430
in vec2 uv;
uniform sampler2D image;
uniform sampler2D art;
uniform vec2 u_gate;
uniform float u_time;
uniform float u_grain;
uniform float u_gain;
out vec4 fragColor;
float grain(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
vec3 gamma(vec3 k){return mix(12.92*k,1.055*pow(max(k,vec3(0)),vec3(1./2.4))-.055,step(.0031308,k));}
vec3 film(vec3 k){
  vec3 c=max(k*u_gain,0.);
  vec3 roll=max(vec3(0),c-.47);
  vec3 f=min(c,vec3(.47))+.53*(1.-exp(-roll*1.887));
  return gamma(f);
}
void main(){
 vec2 ix=vec2(uv.x,1.-uv.y);
 vec3 c=film(textureLod(image,ix,0.).rgb);
 float g=grain(gl_FragCoord.xy+fract(u_time*vec2(.15384,.94126))*123.)+
         grain(gl_FragCoord.yx+fract(u_time*vec2(.33912,.53128))*823.)-1.;
 c+=g*(.39+sqrt(max(.0,c.g)))*u_grain/255.;
 vec4 ui=textureLod(art,uv,0.).bgra;
 fragColor=vec4(ui.rgb+(1.-ui.a)*c,1.);
}
