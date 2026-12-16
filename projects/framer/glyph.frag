#version 430
in vec3 P;
in vec3 N;
in vec3 local;
uniform vec3 eye,sun_vector,localZ,localX,localY;
uniform sampler2D edgeMap;
uniform vec2 extent,pad;
uniform float clock;
uniform sampler2D stone,portal;
uniform float stone_tone;
#include "shade.glsl"
out vec4 outColor;
void main(){
    vec3 n=normalize(N);
    vec2 uv=vec2(.5+local.x/extent.x,1.-local.y/extent.y);
    vec3 profile=texture(edgeMap,mix(pad,1.-pad,uv)).rgb;
    float face=abs(dot(n,localZ));
    float thickness=extent.y>1.?.0068:.0038;
    float plane=(profile.r*255.-128.)/(868.*5.);
    float edgeLight=1.-smoothstep(-.0001,thickness,plane);
    vec2 grad=(profile.gb*255.-128.)/120.;
    vec3 rim=localX*grad.x+localY*grad.y;
    n=normalize(n+rim*1.72*edgeLight*face);
    vec3 v=P-eye;
    vec3 ray=normalize(v);
    float shadow=occluded(P+.011*n)*smoothstep(.07,.22,dot(n,sunshine));
    vec2 st=local.xy+local.z*vec2(.3,1.);
    vec4 raw=texture(stone,st*vec2(.60,.78))-.5;
    vec4 fines=texture(stone,st*2.35)-.5;
    float detail=raw.g*.29+raw.a*.26+fines.b*.21+.10*raw.r;
    float direct=max(0.,dot(n,sunshine));
    float white=abs(dot(n,localZ));
    if(face<.2)white*=.2;
    float ambient=smoothstep(.0,.32,local.y+.018);
    float back=pow(max(0.,1.-abs(dot(n,ray))),2.);
    float warm=(.117+.28*ambient+.428*white+.119*dot(n,normalize(vec3(.48,.49,-.82))))*(1.-shadow*.46);
    // A diagonal break in the overhang sends light down the arch and
    // across each upright of the inscription at the next musical accent.
    float intercept=1.68-1.896*(clock-2.90)+.56*(P.x+.69);
    float dy=P.y-intercept;
    float beam=exp(-dy*dy*8.6);
    float hit=exp(-dy*dy*75.);
    float afterglow=smoothstep(-.14,.36,dy);
    float onFace=face*(1.-shadow);
    warm+=onFace*(.113*afterglow+.226*beam);
    vec3 shade=vec3(.40,.078,.018);
    vec3 front=vec3(1.,.913,.73);
    vec3 base=mix(shade,front,pow(clamp(warm,0.,1.),1.24));
    base*=1.+detail*.33;
    base+=max(0.,n.y)*vec3(.11,.07,.045);
    base+=direct*(1.-shadow)*vec3(.78,.68,.38);
    base+=mix(vec3(.133,.025,.004),vec3(.30,.081,.008),beam)*(1.-face)*(.5+.32*ambient);
    base+=vec3(.38,.17,.015)*beam*(1.-white)*(.55+.35*ambient);
    base+=vec3(.48,.49,.39)*edgeLight*face*(.09+.64*beam+.45*hit)*(.25+.75*direct);
    base+=vec3(.07,.08,.08)*hit*onFace;
    base+=back*vec3(.28,.11,.027);
    base*=mix(vec3(1.),vec3(.94,.31,.11),stone_tone);
    vec3 mist=vec3(1.,.46,.08);
    base=mix(base,mist,(1.-exp(-.04*length(v)))*.69);
    outColor=vec4(base,1.);
}
