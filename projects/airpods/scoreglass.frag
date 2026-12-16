#version 430
in vec3 local,N,T;
in vec2 surface;
uniform float clock,index,lift,drop,wrap,title,drum,low,tone,axisScale,gain;
uniform vec3 left,right;
#include "membrane.glsl"
out vec4 outColor;
const float tau=6.28318530718;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
float streak(vec3 r,vec3 aim,vec3 side,float w,float h,float blur){
    vec3 n=normalize(aim),u=normalize(cross(side,n)),v=cross(n,u);
    vec2 p=vec2(dot(r,u),dot(r,v))/max(.001,dot(r,n));
    vec2 delta=.38*clamp(fwidth(p),vec2(.0),vec2(.74));
    vec2 spread=vec2(w,h);
    vec2 footprint=sqrt(spread*spread+delta*delta+blur*blur);
    return w*h/(footprint.x*footprint.y)*exp(-dot(p/footprint,p/footprint))*smoothstep(.0,.13,dot(n,r));
}
vec3 environment(vec3 r,float blur,float rig){
    vec3 up=vec3(0.,1.,0.);
    vec3 horizontal=vec3(1.,0.,0.);
    float x=sin(clock*1.32+rig*.63)*.24;
    vec3 blue=vec3(.029,.36,.991);
    vec3 ice=vec3(.61,.91,1.);
    vec3 white=vec3(.92,.965,1.);
    vec3 deep=vec3(.142,.116,.73);
    vec3 sky=vec3(.004,.012,.047)*(.56+.42*r.y);
    sky+=blue*streak(r,vec3(-.69,.75,-1.),up,.82,.77,blur)*.41;
    sky+=deep*streak(r,vec3(.73,.38,.98),up,.56,1.1,blur)*1.71;
    sky+=ice*streak(r,vec3(-.71+x,.24,-1.),up,.036,.98,blur)*5.82;
    sky+=blue*streak(r,vec3(-.48+x,.34,-1.),up,.13,1.38,blur)*2.21;
    sky+=white*streak(r,vec3(.68,.69,-.23+x),horizontal,.046,1.9,blur)*6.73;
    sky+=ice*streak(r,vec3(.52,-.72,-.39+x),horizontal,.113,2.1,blur)*2.7;
    sky+=vec3(.56,.18,.89)*streak(r,vec3(-.46,.68,.85),vec3(.88,.16,.0),.054,1.8,blur)*2.63;
    sky+=blue*streak(r,vec3(-.69,-.57,.79),up,.13,1.4,blur)*3.76;
    sky+=white*streak(r,vec3(.07,.82,.77),vec3(1.,.12,.0),.016,1.28,blur)*5.84;
    sky+=ice*streak(r,vec3(.95,.11+x,.41),up,.029,1.57,blur)*5.68;
    return sky;
}
void main(){
    vec3 n=normalize(N),t=normalize(T);
    vec3 v=normalize(-local);
    float facing=abs(dot(v,n));
    if(dot(v,n)<.0)n=-n;
    vec3 r=reflect(-v,n);
    float lane=sin(surface.y*tau);
    float edge=abs(lane);
    float sheen=pow(1.-facing,3.8);
    float luster=.048+.952*sheen;
    float rim=pow(edge,32.);
    float phase=surface.x*tau;
    vec3 energy=mix(left,right,smoothstep(.35,.65,surface.x));
    float pan=.5+.5*cos(phase*1.4+clock*1.51+.7*lane);
    vec3 body=mix(vec3(.054,.048,.43),vec3(.038,.467,.73),pan);
    vec3 lights=environment(r,.012,phase);
    vec3 through=refract(-v,n,.696);
    vec3 sky=environment(through,.072,phase);
    float ridge=exp(-sq((edge-.87)*74.));
    float air=.37+.63*energy.z;
    float grain=.53+.47*sin(17.2*lane-2.03*clock+phase*.93);
    float caustic=(grain*.12+.88)*(.74+.26*cos(phase*2.-clock*1.63+lane*2.));
    vec3 base=body*(.17+.33*rim+.17*energy.x)*(.41+.59*caustic);
    vec3 film=base+body*sky*(.52+.16*air);
    film+=lights*(.112+.86*luster);
    film+=vec3(.45,.87,1.)*(.46*rim+.13*ridge+.11*sheen)*caustic;
    film*=gain*(.97+.16*drum);
    film*=.97-.32*title-.24*wrap;
    float taper=mix(smoothstep(.0,.073,surface.x)*(1.-smoothstep(.927,1.,surface.x)),1.,wrap);
    float alpha=taper*lift*drop*mix(.61,.96,min(1.,.53*rim+.72*sheen));
    if(index>1.5){
        alpha*=.89*(1.-actualSplit(surface.x,lane));
        film*=.87;
        film+=vec3(.11,.47,.71)*caustic*(.27*rim+.10*ridge)*drop;
        film+=prismatic(local,n,surface.x,lane)*.54;
    }
    outColor=vec4(clamp(film,vec3(.0),vec3(13.)),sat(alpha));
}
