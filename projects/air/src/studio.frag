#version 330
// Seamless off-white paper with a soft overhead key and a localized bounce card.
uniform vec3 top;
uniform vec3 base;
uniform vec3 castA;
uniform vec3 castB;
uniform vec3 castC;
uniform float time;
uniform float ratio;
in vec2 uv;
out vec4 col;
float g(vec2 p){return exp(-dot(p,p));}
float castAt(vec3 set,vec2 p){
 float w=max(.001,set.z);
 vec2 a=(p-set.xy)/w;
 return g(a*vec2(1.38,1.81))*.7+.27*g((a+vec2(.09,.063))*vec2(.69,1.37));
}
void main(){
 vec2 p=vec2(uv.x-.5,(uv.y-.5)/ratio);
 float d=castAt(castA,p)+castAt(castB,p)+castAt(castC,p);
 vec3 c=mix(base,top,smoothstep(.072,.91,.72*uv.y+.21*(1.-uv.x)));
 c-=.217*d*vec3(1.,.841,.62);
 col=vec4(c,1.);
}
