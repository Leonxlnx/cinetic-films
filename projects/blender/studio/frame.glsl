// APERTURE | Shared physical coordinates. Screen Y grows downward so a
// framebuffer read is directly aligned to an unflipped video raster.
uniform vec2 res, origin;
uniform float sx, focal, dist, phase, shade, pitch, floorZ, uiScale;
uniform vec3 target, eye, ex, ey, ez;
uniform vec4 action;   // outer stage, inner stage, focus rotation and shutter depth
uniform vec4 timing;   // iris angle, mode selector, array count and live bevel
uniform vec4 surface;  // key, fill, rim, material edit
uniform vec3 grip;
uniform vec4 workflow; // solid to rendered, edit overlay, contact, lamp travel
uniform int selected;
uniform float extend;
uniform vec4 photo;
uniform vec4 operation; // Bevel segments, Cylinder edit, Inset, Extrude
const float TAU=6.28318530718;
const float PI=3.14159265359;
const float NEAR=2.0;
const float FAR=30000.0;
const vec2 MOUNT=vec2(8.5,-1.45);
float sq(float t){return t*t;}
float sat(float v){return clamp(v,0.,1.);}
vec3 sat(vec3 v){return clamp(v,vec3(0.),vec3(1.));}
vec2 rotate2(vec2 v,float a){
    float c=cos(a), s=sin(a);
    return vec2(v.x*c-v.y*s,v.x*s+v.y*c);
}
float luminance(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
float hash(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
float noise(vec2 p){
    vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f);
    return mix(mix(hash(a),hash(a+vec2(1,0)),f.x),
               mix(hash(a+vec2(0,1)),hash(a+vec2(1,1)),f.x),f.y);
}
float tile(vec2 q){
    return hash(floor(q))*.57+noise(q*.46)*.43;
}
float boxSDF(vec2 p,vec2 h,float r){
    vec2 d=abs(p)-(h-r);
    return length(max(d,vec2(0)))+min(max(d.x,d.y),0.)-r;
}
float inside(float x,float edge,float aa){return 1.-smoothstep(edge-aa,edge+aa,x);}
float satline(float x,float w,float aa){return inside(abs(x),w,aa);}

vec3 toDisplay(vec3 c){
    // Compact shoulder with a near-linear middle. Neutral key is display white.
    c=max(vec3(0.),c);
    if(photo.x>.001)c=mix(c,1.017*c*c/(c+.0027),photo.x);
    const float shoulder=.61;
    c=min(c,vec3(shoulder))+(.385-.385*exp(-max(vec3(0.),c-shoulder)/.385));
    return mix(12.92*c,1.055*pow(c,vec3(1./2.4))-.055,step(vec3(.0031308),c));
}
float sceneDepth(float raw){
    return (FAR*NEAR)/(FAR-raw*(FAR-NEAR));
}
vec3 worldRay(vec2 texel){
    vec2 v=(texel-origin)/focal;
    return ex*v.x-ey*v.y-ez;
}

