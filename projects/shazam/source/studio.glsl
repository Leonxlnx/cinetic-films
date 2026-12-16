uniform vec3 eye;
uniform mat3 stage;
uniform float lens;
uniform vec2 shift;
uniform vec2 size;
uniform sampler2D clouds;
uniform sampler2D fields;
uniform float warmth;
uniform float sec;
uniform float streak;
uniform vec4 feet[4];
uniform float flip;
uniform vec3 light;
const float PI=3.141592654;
const vec3 pearl=vec3(.69,.87,1.);
const vec3 mango=vec3(1.,.32,.08);
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
vec3 norm(vec3 n){return n*inversesqrt(max(1.e-10,dot(n,n)));}
float lum(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
vec2 rotated(vec2 x,float a){
    float c=cos(a),s=sin(a);
    return mat2(c,s,-s,c)*x;
}
vec4 project(vec3 p){
    vec3 cam=transpose(stage)*(p-eye);
    float d=-cam.z;
    vec2 xy=cam.xy*lens*vec2(1.,16./9.)-shift*d;
    return vec4(xy,1.00012*d-.030,d);
}
#ifndef VERTEX
vec3 gaze(){
    vec2 xy=gl_FragCoord.xy/size*2.-1.+shift;
    return norm(stage*vec3(xy*vec2(1.,9./16.),-lens));
}
#endif
vec3 heavens(vec3 r,float lod){
    float phi=atan(r.x,-r.z);
    float u=.602+(phi-.24)*.15915494;
    float v=.494-.31830989*asin(clamp(r.y,-.99999,.99999));
    vec3 src=textureLod(clouds,vec2(u,v),lod).rgb;
    float h=max(r.y,0.);
    float s=max(dot(r,light),0.);
    float w=warmth;
    float tint=lum(src);
    float mask=smoothstep(.86,3.8,tint)*.7;
    vec3 horizon=mix(vec3(.012,.093,.26),vec3(1.22,.60,.28),w);
    vec3 zenith=mix(vec3(.002,.012,.07),vec3(.012,.114,.334),w);
    vec3 blue=mix(horizon,zenith,1.-exp(-h*(4.5+w*1.7)));
    vec3 night=mix(vec3(.07,.17,.36),vec3(.97,.51,.36),w);
    vec3 c=blue*pow(max(src,vec3(.12)),vec3(.23))+.32*src*night*mask;
    float glare=pow(s,38.);
    c+=mix(vec3(.052,.15,.47),vec3(2.07,.426,.067),w)*glare;
    c+=mix(pearl,vec3(1.,.66,.25),w)*pow(s,520.)*1.47;
    c+=pow(s,7800.)*mix(pearl,vec3(1.,.76,.58),w)*5.;
    return c;
}
vec3 bath(vec3 r,float bias){
    float y=sat(r.y*2.+.55);
    vec3 dark=mix(vec3(.006,.036,.12),vec3(.002,.105,.174),warmth);
    vec3 clear=mix(vec3(.018,.285,.58),vec3(.019,.63,.63),warmth);
    vec3 water=mix(dark,clear,smoothstep(.02,.85,y));
    return mix(water,heavens(r,bias),smoothstep(-.05,.10,r.y));
}

