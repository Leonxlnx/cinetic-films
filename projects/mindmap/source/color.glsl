uniform vec2 size;
uniform float time;
uniform vec2 jitter;
uniform float weight;
out vec4 Frag;
const vec3 ink=vec3(.038,.041,.046);
const vec3 red=vec3(1.,.092,.147),green=vec3(.053,.912,.429),gold=vec3(1.,.934,.074),blue=vec3(.08,.318,.996);
const vec3 ivory=vec3(.978,.982,.966);
const float pi=3.14159265359;
float sat(float x){return clamp(x,0.,1.);}
float ramp(float a,float b,float t){return sat((t-a)/(b-a));}
float soft(float a,float b,float t){
    float u=ramp(a,b,t);
    return u*u*(3.-2.*u);
}
float ease(float a,float b,float t){
    float u=ramp(a,b,t);
    return u*u*u*(10.-u*(15.-6.*u));
}
float pulse(float c,float s,float t){return exp(-pow(abs((t-c)/s),2.));}
float hash(vec2 p3){
    vec3 p=fract(vec3(p3.xyx)*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
vec2 rotate(vec2 p,float a){
    return mat2(cos(a),-sin(a),sin(a),cos(a))*p;
}
float line(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(d));}
vec2 paper(){return ((gl_FragCoord.xy+jitter)/size.xy-.5)*vec2(1920.,1080.);}
vec3 over(vec3 bg,vec4 fg){return bg*(1.-fg.a)+fg.rgb;}
void expose(vec3 rgb){Frag=vec4(pow(clamp(rgb,0.,1.),vec3(1.6)),1.)*weight;}
float rectDist(vec2 q,vec2 h,float r){
    vec2 d=abs(q)-h+vec2(r);
    return length(max(d,vec2(0.)))+min(max(d.x,d.y),0.)-r;
}

