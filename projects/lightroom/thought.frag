#version 430
#include "dusk.glsl"
in vec2 uv;
uniform sampler2D letters;
uniform int proof;
out vec4 color;
void main(){
    vec3 ray=cameraRay(uv);
    float side=float(ray.y<0.);
    vec2 originalUV=capture(max(.0,ray.y)*origin+(1.-origin.y*(1.-side))*ray);
    vec2 p=originalUV;
    float onset=5.238+(1.-side)*.369+.319*(p.x*2.-.229);
    float reveal=smoothstep(onset+.411,onset+.872,time);
    float depart=smoothstep(.0,.553,time-(7.78+.091*(1.-side)+p.x*.614-.066*cos(p.y*11.)));
    if(fillKey>0){
        reveal=smoothstep(onset+.411,onset+.774,time);
        depart=smoothstep(.0,.486,time-(8.164+.03*(1.-side)+p.x*.439-.042*cos(p.y*11.)));
    }
    float visibility=reveal*(1.-depart);
    vec2 stepWind=vec2(.036+.096*side,-.014*side);
    vec2 flow=texture(current,p).rg*vec2(.068,.048);
    p-=mix(flow,stepWind,side)*depart*depart;
    p.y+=(1.-reveal)*.023*sin(p.x*45.+time*4.)*(.5-side);
    p.x+=(1.-reveal)*.059*(.5-side);
    float gain=fillKey==3?.94:1.877;
    float expansion=fillKey>0?mix(.328,gain,side):.0;
    if(proof==1)p=originalUV;
    float d=texture(letters,p).r+expansion;
    float width=max(.633,fwidth(d));
    float feather=1.+8.*square(depart)+2.33*square(1.-reveal);
    float alpha=smoothstep(-.61,.61,d/(width*feather));
    float rim=exp(-abs(d)/width*.532);
    vec3 base=mix(vec3(.002,.011,.029),vec3(.009,.017,.065),side);
    if(fillKey>0)base=mix(vec3(.00025,.0013,.008),vec3(.00021,.00071,.005),side);
    if(fillKey==2&&side>.5)base=vec3(1.,.959,.954);
    vec3 col=mix(base,vec3(.997,.912,.734),pow(1.-reveal,2.1));
    float edgeLight=bell(time-onset-.588,.139);
    col+=vec3(.841,.753,.557)*edgeLight*rim;
    color=vec4(col,visibility*max(alpha,rim*edgeLight*.64));
    if(proof==1)color=vec4(vec3(smoothstep(-.61,.61,d/width)),1.);
}
