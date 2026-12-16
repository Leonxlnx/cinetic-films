#version 430
in vec2 uv;
in vec4 paper;
flat in int which;
uniform sampler2DArray pages;
uniform sampler2D stone;
uniform float time,spine;
out vec4 color;
float ease(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
void main(){
    float u=paper.x,k=paper.y,a=paper.z;
    vec2 q=uv;
    float turn=ease((time-.53)/.60);
    float dist=abs(q.x-spine);
    float wider=mix(.1235,.64,turn);
    vec3 base=texture(pages,vec3(q,0)).rgb;
    float shape=texture(pages,vec3(q,4)).r;
    vec3 cover=texture(pages,vec3(q,1)).rgb;
    vec3 crop=texture(pages,vec3(q,2)).rgb;
    float outside=smoothstep(wider-.002,wider+.002,dist);
    vec3 ink=mix(mix(crop,cover,ease(turn*3.)),base,outside);
    if(which>0){
        float id=mod(float(which),7.);
        vec3 clay=vec3(.69,.051,.003);
        vec3 shadow=vec3(.26,.021,.006);
        vec3 vellum=vec3(1.,.823,.53);
        ink=mix(shadow,clay,mod(float(which),3.)*.52);
        ink=mix(ink,vellum,id>4.?1.:.0);
        ink=mix(ink,id>4.?clay:vellum,.36*shape);
    }
    vec4 fibres=texture(stone,q*vec2(1.7,1.03))-.5;
    float light=cos(a-.19);
    float edge=pow(1.-paper.w,19.);
    float band=(q.x-.43*uv.y-1.8*time+2.99)*8.;
    float sunglow=exp(-band*band)*.19;
    ink*=.34+.67*max(0.,light);
    ink+=vec3(.69,.30,.078)*pow(max(0.,sin(a)),1.78)*(.21+.55*edge);
    ink+=(.058*fibres.b+.025*fibres.g)+vec3(1.,.74,.44)*sunglow;
    color=vec4(ink,1.);
}
