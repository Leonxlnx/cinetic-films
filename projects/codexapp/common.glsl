const float pi=3.14159265359;
const float tau=6.28318530718;
uniform float time;
uniform vec2 size;
uniform vec2 jitter;
uniform vec4 crop;
uniform vec4 pos;
uniform vec4 act;
uniform vec4 feel;
uniform vec4 opts;
uniform vec4 tint;
uniform vec4 touchAt;
uniform mat3 turn;
uniform sampler2D castMap;
uniform int model;
uniform int finish;
float sat(float x){return clamp(x,0.,1.);}
float sq(float a){return a*a;}
float bell(float x){return exp(-x*x);}
float cube(float x){return x*x*x;}
vec2 rot(vec2 xy,float a){vec2 k=vec2(cos(a),sin(a));return mat2(k.x,k.y,-k.y,k.x)*xy;}
vec3 rgb(vec3 c){return pow(max(vec3(.0),c),vec3(2.2));}
float hash(vec2 p){return fract(52.982*.967*fract(dot(p,vec2(.06711056,.00583715))));}
vec2 sun(){return rot(vec2(.29,.48),opts.x);}
vec3 ortho(vec3 p){
    vec2 l=p.xy+sun()*p.z;
    return vec3(l*.235+.5,.5-p.z*.235);
}
vec3 exposure(vec3 c){
    // Soft shoulder above the tone of uncoated paper.
    vec3 high=max(c-.77,vec3(0.));
    return min(c,vec3(.77))+high/(1.+high*4.25);
}
vec3 adaptiveSky(vec3 pale,vec3 dark,float k){
    if(k<.00001)return pale;
    if(k>.99999)return dark;
    vec3 profile=mix(sqrt(pale),sqrt(dark),k);
    float mid=sin(k*pi);
    vec3 glass=vec3(.37,.68,1.08);
    return profile*profile*mix(vec3(1.),glass,mid);
}
vec2 plane(vec2 frag){return (frag+vec2(.0))/size*vec2(1920.,1080.)-jitter;}
float clipDistance(vec2 xy){vec2 d=max(crop.xy-xy,xy-crop.zw);return max(d.x,d.y);}
