in vec2 st;
out vec4 fragColor;
uniform float frame;
uniform vec2 size;
uniform float quick;
uniform sampler2D salt;
const float HPI=1.570796327,PI=3.141592654,TAU=6.283185307;
const vec2 gate=vec2(1.7777778,1.);
const vec3 one=vec3(1.);
const vec3 ice=vec3(.5,.8,1.);
const vec3 opal=vec3(.32,.93,.84);
float sat(float v){return clamp(v,0.,1.);}
float lin(float a,float b,float t){return sat((t-a)/(b-a));}
float ss(float a,float b,float t){float u=lin(a,b,t);return u*u*(3.-2.*u);}
float sm(float a,float b,float t){float u=lin(a,b,t);return u*u*u*(10.+u*(6.*u-15.));}
float win(float a,float b,float c,float d,float t){return ss(a,b,t)*ss(d,c,t);}
float go(float a,float b,float t,float p){return pow(lin(a,b,t),p);}
float land(float a,float b,float t,float p){return 1.-go(b,a,t,p);}
float curve(float a,float b,float t,float p){float u=go(a,b,t,p);return u/(u+go(b,a,t,p));}
float sq(float t){return t*t;}
float bell(float x,float width){return exp(-.5*sq(x/width));}
float airy(float x,float width){return 1./(1.+sq(x/width));}
float bloom(float x,float width){return exp(-abs(x)/width);}
float gauss(vec2 x){return exp(-.5*dot(x,x));}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float unpackD(vec2 v){return dot(v,vec2(512.,2.)/257.)-1.;}
float sdBox(vec2 p,vec2 dim){
    vec2 d=abs(p)-dim;
    return min(max(d.x,d.y),0.)+length(max(d,vec2(0)));
}
float hash21(vec2 p){vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float grain(vec2 p){return fract(52.982256*fract(dot(p,vec2(.06711056,.00583715))));}
vec2 noise2(vec2 uv){return textureLod(salt,(uv+.5)/256.,0.).xy;}
float noise(vec2 uv){return textureLod(salt,(uv+.5)/256.,0.).r;}
float nv(vec2 p){vec2 f=fract(p);return noise(floor(p)+f*f*(3.-2.*f));}
vec3 xyz(vec2 p,float a,float b,float z){
    vec2 q=rot(a)*p;return vec3(q.x,q.y*cos(b),q.y*sin(b)+z);
}
float cover(float dist,float aa){return ss(aa,-aa,dist);}
vec3 baseLayer(vec3 col,vec4 lay){
    return col*(1.-lay.a)+lay.rgb;
}
// Rectilinear film camera. At zero yaw/pitch the field seen at z=0 equals 1920 / mag.
struct Sight{vec3 eye;vec3 ray;};
Sight viewOn(vec2 p,vec2 aim,float mag,float yaw,float pitch,float roll,float lens) {
    vec2 g=rot(roll)*p;
    vec3 n=vec3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch));
    vec3 right=vec3(cos(yaw),0.,-sin(yaw));
    vec3 down=cross(n,right);
    return Sight(vec3(aim,0.)+lens/mag*n,g.x*right+g.y*down-n*lens);
}
vec2 atZ(Sight cam,float z){
    return cam.eye.xy+cam.ray.xy*((z-cam.eye.z)/cam.ray.z);
}
float rr(vec2 p,vec2 halfsize,float r){
    return sdBox(p,halfsize-r)-r;
}

