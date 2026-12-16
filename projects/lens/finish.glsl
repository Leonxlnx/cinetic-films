in vec2 st;
out vec4 fragColor;
uniform sampler2D image;
uniform vec4 optics;
uniform float weight;
uniform vec2 outputSize;
uniform float clock;
uniform vec3 film;
uniform float cleanPass;
vec3 blur(vec2 p,float m){
 vec2 u=vec2(.49*exp2(m))/outputSize;
 return .25*(textureLod(image,p+u,m).rgb+textureLod(image,p-u,m).rgb+
       textureLod(image,p+u*vec2(-1,1),m).rgb+textureLod(image,p+u*vec2(1,-1),m).rgb);
}
vec3 lightLeak(vec2 st){
 float l=clamp(log2(outputSize.x/960.),-1.,2.);
 vec3 radiance=.072*blur(st,1.4+l);
 radiance+=.096*blur(st,2.91+l);
 radiance+=.113*blur(st,4.2+l);
 radiance+=.07*blur(st,5.65+l);
 radiance+=.055*blur(st,7.+l);
 return radiance;
}
float streak(vec2 st,vec2 speed,float size,float intensity){
 vec2 u=st*vec2(1.7778,1.);
 u.x-=.208*u.y;
 u+=clock*speed;
 u*=vec2(1.,.083)*size;
 vec2 id=floor(u);
 vec2 p=(fract(u)-.5)-(rand2(id)-.5)*.61;
 float seed=hash(id+.83);
 float w=sat((seed-.79)*6.);
 return w*intensity*exp2(-sq(p.x*18.)-sq(p.y*8.6));
}
void main(){
 vec2 d=(st-.5)*vec2(1.778,1.);
 float r=dot(d,d);
 vec2 p=st;
 vec3 s=textureLod(image,p,0.).rgb;
 float luma=dot(s,vec3(.2126,.7152,.0722));
 vec3 radiance=lightLeak(p)*optics.y;
 vec3 hot=blur(p,5.2);
 float rain=0.;
 if(optics.z>.001){
    rain=streak(p,vec2(.005,-1.34),66.,.48)+streak(p,vec2(.03,-2.16),29.,.24);
    rain+=streak(p,vec2(.0,-.8),151.,.31);
    rain*=optics.z;
 }
 s+=rain*(vec3(.06,.104,.2)+hot*.34+sqrt(hot)*.1);
 s+=radiance;
 s*=1.-smoothstep(.13,1.7,r)*.37*(1.-cleanPass);
 fragColor=vec4(s*optics.x,1.)*weight;
}
